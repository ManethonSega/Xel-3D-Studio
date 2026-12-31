"""Cross-section model. Geometry inference receives only sampled STL triangles."""

from pathlib import Path
import math, json, re, subprocess, sys, os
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
        meanMM=float(np.r_[a, b].mean()),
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
    env = dict(os.environ, PARCAD_OCCT_TIMEOUT="500")
    host = env.get("XEL_GEOMETRY_HOST")
    geometry = (
        dict(env, PARCAD_OCCT_WORKER=host, XEL_REPLAY_GEOMETRY="1") if host else env
    )
    with open("parcad.log", "wb") as w:
        subprocess.run(
            args,
            env=geometry,
            stdout=w,
            stderr=subprocess.STDOUT,
            check=True,
            timeout=1400,
        )
    check(
        Path("part.stl").is_file() and Path("Reference.step").stat().st_size > 100,
        "Missing source geometry",
    )
    probe = subprocess.run(
        [pc, "--probe-step", "Reference.step"],
        capture_output=True,
        env=env,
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
        pairClearance="deferred" if host else "see ParCAD log",
    )


def features(s):
    # STEP boundary vertices include trimmed edges. Centroids of faces provide
    # more landmarks on periodic faces with only one or two distinct vertices.
    return np.array([v.Center().toTuple() for v in s.Vertices() + s.Faces()], float)


def register(a, b):
    from scipy.spatial import cKDTree
    from scipy.spatial.transform import Rotation

    p, q = features(a), features(b)
    fixed = dict(rotation=[0.0, 0.0, 0.0], shift=[0.0, 0.0, 0.0], scale=1.0)
    if not len(p) or not len(q):
        return dict(**fixed, mode="unresolved")
    # Keep body order. Never force a correspondence when a translation,
    # rotation or uniform scaling cannot account for the change.
    A, B = cKDTree(p), cKDTree(q)

    def loss(r, s, d):
        moved = s * (p @ r.T) + d
        back = ((q - d) @ r) / s
        return float(max(np.max(B.query(moved)[0]), s * np.max(A.query(back)[0])))

    eye = np.eye(3)
    raw = loss(eye, 1.0, np.zeros(3))
    if raw < 1e-5:
        return dict(**fixed, mode="stationary", error=raw)
    x, y = p.mean(0), q.mean(0)
    candidates = [(raw, eye, 1.0, np.zeros(3))]

    def consider(r, s):
        if 0.1 < s < 10:
            d = y - s * (r @ x)
            candidates.append((loss(r, s, d), r, s, d))

    consider(eye, 1.0)
    if len(p) == len(q) and np.linalg.norm(p - x) > 1e-8:
        scale = np.linalg.norm(q - y) / np.linalg.norm(p - x)
        consider(eye, scale)
        if np.linalg.matrix_rank(p - x, tol=1e-7) >= 2:
            u, _, v = np.linalg.svd((p - x).T @ (q - y))
            if np.linalg.det(v.T @ u.T) < 0:
                v[-1] *= -1
            r = v.T @ u.T
            consider(r, 1.0)
            consider(r, scale)
    err, r, s, d = min(candidates, key=lambda k: k[0])
    if err > max(0.005, 0.0001 * np.max(np.ptp(p, axis=0))):
        return dict(**fixed, mode="unresolved", error=err)
    return dict(
        rotation=Rotation.from_matrix(r).as_rotvec().tolist(),
        scale=float(s),
        shift=d.tolist(),
        mode="fitted",
        error=err,
    )


def interpolate(body, op, t):
    from scipy.spatial.transform import Rotation

    v, d = map(lambda a: np.array(a, float), [op["rotation"], op["shift"]])
    s = float(op["scale"])
    check(
        v.shape == d.shape == (3,)
        and np.isfinite(v).all()
        and np.linalg.norm(v) <= 3.142
        and np.max(np.abs(d)) < 1e6
        and 0.1 < s < 10,
        "Invalid body transform",
    )
    # Model a constant rotation axis with screw translation. Use linear
    # interpolation for size so a linearly dimensioned part stays linear.
    angle = np.linalg.norm(v)
    offset = t * d
    if angle > 1e-7:
        axis = v / angle
        rot = Rotation.from_rotvec(v).as_matrix()
        along = (d @ axis) * axis
        center = np.linalg.lstsq(np.eye(3) - rot, d - along, rcond=1e-8)[0]
        offset = center - Rotation.from_rotvec(t * v).apply(center) + t * along
        body = body.rotate((0, 0, 0), tuple(axis), math.degrees(t * angle))
    if abs(s - 1) > 1.0e-9:
        body = body.scale(1.0 + t * (s - 1.0))
    if np.linalg.norm(offset) > 1.0e-9:
        body = body.translate(tuple(offset))
    return body


def motion(path, plan):
    import cadquery as cq

    def bodies(name):
        p = path.with_name(name + ".step")
        check(p.stat().st_size <= 256 * 1024 * 1024, "Oversized STEP")
        solids = cq.importers.importStep(str(p)).solids().vals()
        check(0 < len(solids) <= 2500, "Expected a solid assembly")
        return solids

    a = bodies("Start")
    t = float(plan.get("fraction", 0.5))
    check(0 <= t <= 1, "Use a fraction from zero to one")
    if plan["format"] == "xel-pair-1":
        b = bodies("End")
        plan = dict(
            format="xel-drive-1",
            fraction=t,
            endpointBodies=len(b),
            bodies=(
                [register(x, y) for x, y in zip(a, b)]
                if len(a) == len(b)
                else [
                    dict(mode="unresolved", shift=[0] * 3, rotation=[0] * 3, scale=1.0)
                    for x in a
                ]
            ),
        )
    ops = plan["bodies"]
    check(len(a) == len(ops), "Body count changed")
    result = cq.Compound.makeCompound([interpolate(x, y, t) for x, y in zip(a, ops)])
    result.exportStep("Predicted.step")
    # Use the same tessellator and tolerances for the baseline and prediction.
    from OCP.BRepTools import BRepTools

    surfaces = [(cq.Compound.makeCompound(a), "Initial.stl"), (result, "Predicted.stl")]
    # Only comparison meshes are adaptive. Exact STEP solids remain untouched.
    levels = [(0.035, 0.12), (0.075, 0.38), (0.1, 0.55)]
    if sum(len(body.Faces()) for body in a) > 6000:
        levels = levels[1:]
    for tol, angle in levels:
        counts = []
        for shape, output in surfaces:
            BRepTools.Clean_s(shape.wrapped)
            check(
                shape.exportStl(
                    output,
                    tolerance=tol,
                    angularTolerance=angle,
                    relative=False,
                    parallel=False,
                ),
                "STL prediction failed",
            )
            with Path(output).open("rb") as reader:
                reader.seek(80)
                count = int.from_bytes(reader.read(4), "little")
            check(
                count and Path(output).stat().st_size == 84 + count * 50,
                "Invalid comparison mesh",
            )
            counts.append(count)
            if count > 4000000:
                break
        if max(counts) <= 4000000:
            break
    else:
        raise ValueError("Comparison too dense after adaptive meshing")
    Path("Motion.json").write_text(json.dumps(plan, indent=2, allow_nan=False))
    return dict(
        mode="STEP interpolation",
        meshing=dict(deflectionMM=tol, angularRadians=angle, triangles=counts),
        fraction=t,
        solids=len(a),
        fitted=sum(o["mode"] == "fitted" for o in ops),
        unresolved=sum(o["mode"] == "unresolved" for o in ops),
        endpointBodies=plan["endpointBodies"],
    )


def audit(path):
    ref, base, pred = [
        load(path.with_name(n + ".stl")) for n in ("Target", "Start", "Predicted")
    ]
    result = compare(ref, pred, dict(pitch=None))
    before = np.r_[distances(ref, base), distances(base, ref)]
    result.update(
        mode="held out",
        baseline95=float(np.percentile(before, 95)),
        baselineMean=float(before.mean()),
    )
    return result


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
        plan = json.loads(path.read_text())
        if plan["format"] in ("xel-pair-1", "xel-drive-1"):
            result = motion(path, plan)
        elif plan["format"] == "xel-audit-1":
            result = audit(path)
        else:
            mesh = generate(plan, "Recovered.stl")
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
