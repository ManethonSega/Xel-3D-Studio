"""Cross-section model. Geometry inference receives only sampled STL triangles."""

from pathlib import Path
import math, json, re, subprocess, sys
import numpy as np
import cv2 as cv
from PIL import Image, ImageFont, ImageDraw
from vtkmodules.vtkCommonCore import reference, VTK_UNSIGNED_CHAR
from vtkmodules.vtkCommonDataModel import vtkStaticCellLocator, vtkGenericCell
from vtkmodules.vtkIOGeometry import vtkSTLReader
from vtkmodules.vtkImagingStencil import (
    vtkPolyDataToImageStencil,
    vtkImageStencilToImage,
)
from vtkmodules.util.numpy_support import vtk_to_numpy
from skimage.measure import marching_cubes

cv.setNumThreads(1)


def check(ok, why):
    if not ok:
        raise ValueError(why)


def load(filename):
    r = vtkSTLReader()
    r.SetFileName(str(filename))
    r.Update()
    poly = r.GetOutput()
    check(
        0 < poly.GetNumberOfCells() <= 4000000,
        "Expected a non-empty triangular surface, up to 4M triangles",
    )
    return poly


def triangles(poly):
    pts = vtk_to_numpy(poly.GetPoints().GetData())
    cells = vtk_to_numpy(poly.GetPolys().GetConnectivityArray()).reshape(-1, 3)
    return pts[cells]


def bounds(p):
    return np.array(p.GetBounds(), dtype=float).reshape(3, 2).T


def sections(poly, n):
    lo, hi = bounds(poly)
    check(np.min(hi - lo) > 0 and np.isfinite(hi - lo).all(), "Expected a 3D reference")
    # Sample staggered interior planes, with two empty border cells at each end.
    dims = np.maximum(16, np.ceil((hi - lo) / max(hi - lo) * n)).astype(int)
    step = (hi - lo) / dims
    origin = lo - step * 1.5
    scan = vtkPolyDataToImageStencil()
    scan.SetInputData(poly)
    scan.SetOutputOrigin(*origin)
    scan.SetOutputSpacing(*step)
    scan.SetOutputWholeExtent(0, dims[0] + 3, 0, dims[1] + 3, 0, dims[2] + 3)
    img = vtkImageStencilToImage()
    img.SetInputConnection(scan.GetOutputPort())
    img.SetInsideValue(1)
    img.SetOutsideValue(0)
    img.SetOutputScalarType(VTK_UNSIGNED_CHAR)
    img.Update()
    grid = vtk_to_numpy(img.GetOutput().GetPointData().GetScalars()).reshape(
        tuple(dims[::-1] + 4)
    )
    # Recover editable closed outlines. No reference triangles or part names enter the model.
    layers = []
    for plane in grid:
        cs, _ = cv.findContours(plane, cv.RETR_LIST, cv.CHAIN_APPROX_SIMPLE)
        layers.append(
            [cv.approxPolyDP(c, 0.55, True).reshape(-1, 2).tolist() for c in cs]
        )
    return dict(
        format="xel-sections-1",
        origin=origin.tolist(),
        pitch=step.tolist(),
        size=(dims + 4).tolist(),
        scale=[1.0, 1.0, 1.0],
        twistDegrees=0.0,
        profiles=layers,
    )


def generate(plan, filename):
    size = np.array(plan["size"])
    check(
        plan["format"] == "xel-sections-1"
        and size.shape == (3,)
        and size.dtype.kind == "i"
        and min(size) >= 8
        and max(size) <= 420
        and len(plan["profiles"]) == size[2],
        "Invalid section grid",
    )
    pitch = np.array(plan["pitch"]) * np.array(plan["scale"])
    off = np.array(plan["origin"])
    turn = plan["twistDegrees"]
    check(
        pitch.shape == off.shape == (3,)
        and min(pitch) > 0
        and max(pitch) < 1e4
        and np.isfinite(off).all()
        and abs(turn) <= 720,
        "Invalid section controls",
    )
    g = np.zeros(tuple(size[::-1]), np.uint8)
    for i, loops in enumerate(plan["profiles"]):
        if not loops:
            continue
        contours = [np.array(loop, np.int32).reshape(-1, 2) for loop in loops]
        check(
            all(len(c) and c.min() >= 1 and (c < size[:2] - 1).all() for c in contours),
            "Invalid contour",
        )
        cv.fillPoly(g[i], contours, 1)
    check(g.any() and not (g[0].any() or g[-1].any()), "Open end section")
    pts, faces, _, _ = marching_cubes(g, 0.5, allow_degenerate=False)
    pts = pts[:, ::-1] * pitch + off
    if turn:
        center = off + (size - 1) * pitch / 2
        a = np.radians(turn) * (pts[:, 2] - off[2]) / (size[2] * pitch[2])
        x, y = (pts[:, :2] - center[:2]).T
        pts[:, :2] = (
            np.stack((x * np.cos(a) - y * np.sin(a), x * np.sin(a) + y * np.cos(a)), 1)
            + center[:2]
        )
    faces = faces.copy()
    # Write a compact binary STL in batches.
    tri = pts[faces]
    normals = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
    if (tri[:, 0] * normals).sum() < 0:
        tri = tri[:, ::-1]
        normals = -normals
    records = np.zeros(
        len(faces), dtype=[("normal", "<3f4"), ("xyz", "<9f4"), ("tag", "<u2")]
    )
    records["normal"] = normals / np.maximum(
        np.linalg.norm(normals, axis=1)[:, None], 1e-12
    )
    records["xyz"] = tri.reshape(-1, 9)
    with Path(filename).open("wb") as w:
        w.write(
            b"Xel profile reconstruction".ljust(80, b" ")
            + len(faces).to_bytes(4, "little")
        )
        records.tofile(w)
    return load(filename)


def distances(src, dst):
    t = triangles(src).astype(float)
    area = np.linalg.norm(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]), axis=1)
    rng = np.random.default_rng(606)
    few = t[rng.choice(len(t), 4096, p=area / area.sum())]
    pts = (few * rng.dirichlet([1.0, 1.0, 1.0], len(few))[:, :, None]).sum(1)
    locator = vtkStaticCellLocator()
    locator.SetDataSet(dst)
    locator.BuildLocator()
    d2, cell, sub = reference(0.0), reference(0), reference(0)
    closest = [0.0, 0.0, 0.0]
    generic = vtkGenericCell()
    ds = []
    for p in pts:
        locator.FindClosestPoint(p, closest, generic, cell, sub, d2)
        ds.append(math.sqrt(float(d2)))
    return np.array(ds)


def draw(poly, frame, eye):
    # A common physical frame, fixed camera and depth-ordered facets.
    v = np.asarray(eye, float)
    v /= np.linalg.norm(v)
    u = np.cross([0, 0, 1], v)
    if np.linalg.norm(u) < 0.01:
        u = np.array([1.0, 0.0, 0.0])
    u /= np.linalg.norm(u)
    axes = np.stack([u, np.cross(u, v), v], axis=1)
    src = triangles(poly)
    lo, hi = frame
    p = ((src - (lo + hi) / 2) @ axes).astype(np.float32)
    a = np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0])
    sel = a[:, 2] < 0
    p = p[sel]
    a = a[sel]
    a /= np.maximum(np.linalg.norm(a, axis=1)[:, None], 1e-10)
    l = 0.49 + 0.49 * np.clip(a @ [-0.4, -0.54, -0.74], 0, 1)
    colors = np.clip(
        l[:, None] * [52, 162, 162] + np.maximum(0, -a[:, 2:]) ** 24 * 23, 2, 240
    ).astype(np.uint8)
    half = abs(axes[:, :2]).T @ (hi - lo) * 0.5
    f = 300 / max(half)
    pixels = np.rint(p[:, :, :2] * f + 320).astype(np.int32)
    im = np.zeros((640, 640, 3), np.uint8)
    for i in np.argsort(p[:, :, 2].mean(1)):
        cv.fillConvexPoly(im, pixels[i], colors[i].tolist())
    return im


def compare(ref, res, plan):
    a = distances(ref, res)
    b = distances(res, ref)
    extent = bounds(ref)
    delta = np.abs(bounds(res) - extent)
    canvas = Image.new("RGB", (1074, 870), "#f5f8f8")
    pen = ImageDraw.Draw(canvas)
    for i, name in enumerate(
        ["Reference surface", "Xel from sections", "Missing / excess"]
    ):
        pen.text(
            (20 + i * 354, 14),
            name,
            font=ImageFont.load_default(size=20),
            fill="#19353a",
        )
    scores = []
    for row, eye in enumerate(([1.55, -2, 1.3], [0, -1, 0], [0, 0, 1])):
        x, y = [draw(p, extent, eye) for p in (ref, res)]
        m, n = x[:, :, 0] > 0, y[:, :, 0] > 0
        scores.append(round(float((m & n).sum() / (m | n).sum()), 6))
        diff = np.zeros_like(x)
        diff[m & n] = [62, 123, 128]
        diff[m & ~n] = [234, 102, 36]
        diff[n & ~m] = [57, 103, 230]
        for j, t in enumerate((x, y, diff)):
            t[t[:, :, 0] == 0] = [236, 242, 242]
            tile = Image.fromarray(t).resize((346, 346), Image.Resampling.LANCZOS)
            box = (
                Image.fromarray(((m | n) * 255).astype("uint8"))
                .resize((346, 346))
                .getbbox()
            )
            dy = max(0, min(110, (box[1] + box[3]) // 2 - 122))
            if box[1] < dy or box[3] > dy + 244:
                tile = tile.resize((244, 244), Image.Resampling.LANCZOS)
            else:
                tile = tile.crop((0, dy, 346, dy + 244))
            canvas.paste(tile, (16 + 354 * j + (346 - tile.width) // 2, 52 + 248 * row))
    report = dict(
        pitch=plan["pitch"],
        bounds=extent.tolist(),
        maxBoundError=float(delta.max()),
        overlap=scores,
        p95mm=float(np.percentile(np.r_[a, b], 95)),
        forward95=float(np.percentile(a, 95)),
        reverse95=float(np.percentile(b, 95)),
        recoveredBounds=bounds(res).tolist(),
        triangles=res.GetNumberOfCells(),
    )
    pen.text(
        (20, 816),
        "View overlap   "
        + "   /   ".join(f"{100*s:.1f}%" for s in scores)
        + f"       Sampled surface P95   {report['p95mm']:.3f} mm",
        font=ImageFont.load_default(size=19),
        fill="#173333",
    )
    canvas.save("Comparison.png")
    return report


def replay(pc, path):
    source = path.read_text(encoding="utf-8")
    Path("source.js").write_text(source, encoding="utf-8")
    args = [
        pc,
        "source.js",
        "--out",
        ".",
        "--step",
        "Reference.step",
        "--size",
        "384",
        "--timeout",
        "900",
        "--deflection",
        "0.1",
    ]
    with open("parcad.log", "wb") as w:
        subprocess.run(
            args, stdout=w, stderr=subprocess.STDOUT, check=True, timeout=1400
        )
    check(
        Path("part.stl").is_file() and Path("Reference.step").stat().st_size > 100,
        "Missing source geometry",
    )
    probe = subprocess.run(
        [pc, "--probe-step", "Reference.step"],
        capture_output=True,
        check=True,
        timeout=540,
    )
    solids = json.loads(probe.stdout)["solids"]
    check(len(solids) > 0, "Empty reference STEP")
    params = {
        k: float(v)
        for k, v in re.findall(
            r"^const\s+(\w+)\s*=\s*(-?\d+(?:\.\d+)?)\s*;", source, re.M
        )
    }
    return dict(
        solids=len(solids),
        stepVolume=sum(s["volume_mm3"] for s in solids),
        parameters=params,
        mode="source replay",
    )


def main(pc, path):
    path = Path(path)
    check(path.stat().st_size <= 256 * 1024 * 1024, "Use a smaller reference")
    if path.suffix.lower() == ".js":
        result = replay(pc, path)
    elif path.suffix.lower() == ".stl":
        p = load(path)
        plan = sections(p, 288)
        Path("Sections.json").write_text(json.dumps(plan, separators=(",", ":")))
        mesh = generate(plan, "Recovered.stl")
        result = compare(p, mesh, plan)
        result["mode"] = "STL only"
    elif path.suffix.lower() == ".json":
        mesh = generate(json.loads(path.read_text()), "Recovered.stl")
        result = dict(
            mode="profile rebuild",
            triangles=mesh.GetNumberOfCells(),
            bounds=bounds(mesh).tolist(),
        )
    else:
        raise ValueError("Supply a ParCAD JS, binary STL or Xel section model")
    Path("Measurements.json").write_text(json.dumps(result, indent=2, allow_nan=False))
    print(json.dumps(result, allow_nan=False))


if __name__ == "__main__":
    main(*sys.argv[1:])
