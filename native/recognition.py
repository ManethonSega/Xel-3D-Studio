"""Local reverse engineering. All inputs are geometric, no catalog or reference IDs."""

from pathlib import Path
import json, time, math, os, re, shutil, subprocess, sys
import numpy as np


def write(name, data):
    Path(name).write_text(json.dumps(data, indent=2, allow_nan=False), encoding="utf-8")


def child(kind, timeout):
    """Bound native calls separately so a failed candidate cannot erase another."""
    cmd = [sys.executable, "-I", "-B", str(Path(__file__).resolve()), kind]
    try:
        job = subprocess.run(cmd, capture_output=True, timeout=timeout)
    except subprocess.TimeoutExpired as exc:
        raise ValueError(f"{kind} exceeded {timeout} seconds") from exc
    if job.returncode:
        raise ValueError(
            job.stderr.decode(errors="replace").strip().splitlines()[-1][:190]
            if job.stderr
            else f"{kind} exited {job.returncode}"
        )


def specialist(kind):
    sys.path.insert(0, os.environ["XEL_RECOGNITION"])
    if kind == "features":
        import quiddity as q

        data = q.recognise("Input.step")["document"]
        write("Features.json", data)
        if Path("Other.step").exists():
            write("Correspondence.json", q.correspond("Input.step", "Other.step"))
        return
    if kind != "script":
        raise ValueError("Unknown worker")
    from mesh2cad.convert import cadquery_file
    import cadquery as cq

    # Only use a fresh, locally generated program with a fixed, neutral filename.
    info = cadquery_file("Input.stl", "Parameters.py")
    src = Path("Parameters.py").read_text()

    def model(code, name):
        scope = {"__name__": "generated"}
        exec(compile(code, "Parameters.py", "exec"), scope)
        solid = scope["result"].val()
        if len(solid.Solids()) != 1 or not solid.isValid():
            raise ValueError("Invalid generated solid")
        solid.exportStep(name + ".step")
        return solid

    body = model(src, "Script")
    tests = []
    for field, v in sorted(
        info["parameters"].items(), key=lambda x: (not x[0].endswith("_d"), x[0])
    ):
        if v <= 0 or not re.search(
            r"(_d|_h|length|_len|diameter|thickness|width|height|depth|base_[xyz])$",
            field,
        ):
            continue
        new = round(v + min(0.5, v * 0.05), 6)
        edit, n = re.subn(
            r"(?m)^(" + re.escape(field) + r"\s*=\s*)[-+.0-9eE]+",
            lambda m: m[1] + str(new),
            src,
            count=1,
        )
        if not n:
            continue
        try:
            changed = model(edit, "Edit")
            if abs(changed.Volume() - body.Volume()) < 1.0e-6:
                continue
            if field.endswith("_d"):

                def cylinders(s):
                    return [
                        2 * f._geomAdaptor().Cylinder().Radius()
                        for f in s.Faces()
                        if f.geomType() == "CYLINDER"
                    ]

                if not any(abs(x - new) < 1e-5 for x in cylinders(changed)):
                    continue
            tests.append(
                dict(
                    parameter=field,
                    before=v,
                    after=new,
                    deltaVolume=changed.Volume() - body.Volume(),
                )
            )
            break
        except Exception:
            continue
    if not tests:
        raise ValueError("No verified independent edit")
    write(
        "Edits.json",
        dict(
            parameters=info["parameters"],
            tests=tests,
            units="mm",
            bounds="Positive sizes. Recheck fit after each edit.",
        ),
    )


def relationships(regions):
    """Pattern hypotheses from distinct parallel cylinders of the same radius."""
    from collections import defaultdict
    from scipy.spatial import cKDTree

    groups = defaultdict(list)
    for r in regions:
        if r["type"] != "CYLINDER":
            continue
        axis = np.array(r["axis"])
        if axis[np.argmax(abs(axis))] < 0:
            axis = -axis
        groups[(r["body"], round(r["Radius"], 4), *axis.round(5).tolist())].append(
            r["origin"]
        )
    patterns = []
    for group, points in groups.items():
        axis = np.array(group[2:])
        axis /= np.linalg.norm(axis)
        x = np.cross(axis, np.eye(3)[np.argmin(abs(axis))])
        x /= np.linalg.norm(x)
        xy = np.unique(
            (np.array(points) @ np.column_stack((x, np.cross(axis, x)))).round(4),
            axis=0,
        )
        if len(xy) < 2:
            continue
        p = xy - xy.mean(axis=0)
        _, _, axes = np.linalg.svd(p, full_matrices=False)
        coords = p @ axes.T
        tree = cKDTree(coords)
        mirrors = [
            i
            for i in [0, 1]
            if tree.query(coords * ([1, -1] if i else [-1, 1]))[0].max() < 0.015
        ]
        row = dict(
            body=group[0],
            radiusMM=group[1],
            axis=axis.tolist(),
            members=len(p),
            mirrorNormals=[
                (axes[i] @ np.array([x, np.cross(axis, x)])).tolist() for i in mirrors
            ],
            type="cluster",
        )
        if abs(coords[:, 1]).max() < 0.015:
            steps = np.diff(np.sort(coords[:, 0]))
            row.update(
                type="linear",
                pitchMM=float(np.median(steps)),
                intervalsMM=steps.tolist(),
                irregular=bool(np.ptp(steps) > 0.02),
            )
        elif len(p) >= 3:
            center = np.linalg.lstsq(
                np.c_[2 * p, np.ones(len(p))], np.sum(p * p, axis=1), rcond=None
            )[0][:2]
            delta = p - center
            radii = np.linalg.norm(delta, axis=1)
            if np.ptp(radii) < 0.025:
                theta = np.sort(np.arctan2(delta[:, 1], delta[:, 0]))
                steps = np.diff(np.r_[theta, theta[0] + math.tau])
                pitch = float(np.median(steps))
                row.update(
                    type="circular",
                    pitchRad=pitch,
                    phaseRad=float(theta[0]),
                    radiusOfArrayMM=float(np.mean(radii)),
                    irregular=bool(np.ptp(steps) > 0.002),
                    possibleMissing=(
                        max(0, round(math.tau / pitch) - len(p))
                        if pitch > 1e-5
                        else None
                    ),
                )
        patterns.append(row)
    return patterns


def diagnostics(body):
    """Measure tangent mismatch along sampled shared patch boundaries."""
    from OCP.BRep import BRep_Tool

    faces = body.Faces()
    owners = {}
    poles = patches = 0
    for face in faces:
        if face.geomType() in ("BEZIER", "BSPLINE"):
            patches += 1
            surf = face._geomAdaptor()
            if hasattr(surf, "NbUPoles"):
                poles += surf.NbUPoles() * surf.NbVPoles()
        for edge in face.Edges():
            owners.setdefault(edge, []).append(face)
    angles = []
    gaps = []
    skipped = 0
    for edge, pair in list(owners.items())[:4096]:
        if len(pair) != 2:
            continue
        try:
            pt = edge.positionAt(0.5)
            n, m = [face.normalAt(pt).toTuple() for face in pair]
            angles.append(math.degrees(math.acos(np.clip(abs(np.dot(n, m)), 0, 1))))
            gaps.append(BRep_Tool.Tolerance_s(edge.wrapped))
        except Exception:
            skipped += 1
    return dict(
        controlPoints=poles,
        freeformFaces=patches,
        checkedSeams=len(angles),
        skipped=skipped,
        edgeToleranceMM=max(gaps, default=None),
        tangentBreaks=sum(a > 5 for a in angles),
        maxNormalAngleDeg=max(angles, default=None),
    )


def step_features(path, other=None):
    import cadquery as cq
    from collections import Counter
    from OCP.BRepAdaptor import BRepAdaptor_Surface

    shutil.copyfile(path, "Input.step")
    if other:
        shutil.copyfile(other, "Other.step")
    solids = cq.importers.importStep("Input.step").solids().vals()
    if not solids:
        raise ValueError("Expected STEP solids")
    groups = Counter()
    regions = []
    for i, body in enumerate(solids):
        for j, f in enumerate(body.Faces()):
            k = f.geomType()
            groups[k] += 1
            r = dict(body=i, face=j, type=k)
            method = {
                "CYLINDER": "Cylinder",
                "CONE": "Cone",
                "SPHERE": "Sphere",
                "TORUS": "Torus",
                "PLANE": "Plane",
            }.get(k)
            if method:
                obj = getattr(BRepAdaptor_Surface(f.wrapped), method)()
                r["origin"] = list(obj.Location().Coord())
                if hasattr(obj, "Axis"):
                    r["axis"] = list(obj.Axis().Direction().Coord())
                for key in (
                    "Radius",
                    "RefRadius",
                    "SemiAngle",
                    "MajorRadius",
                    "MinorRadius",
                ):
                    if hasattr(obj, key):
                        r[key] = getattr(obj, key)()
            regions.append(r)
    write("Surfaces.json", regions)
    write("Relations.json", relationships(regions))
    write("Continuity.json", [diagnostics(s) for s in solids[:32]])
    report = dict(
        mode="STEP features",
        solids=len(solids),
        faces=dict(groups),
        source="Open CASCADE",
        status="Review",
    )
    try:
        child("features", 120)
        features = json.loads(Path("Features.json").read_text())["records"]
        report.update(
            source="Quiddity + Open CASCADE",
            families=dict(Counter(f["family"] for f in features)),
        )
        bores = []
        for f in features:
            if f["family"] != "holes":
                continue
            q = f["parameters"]
            if "diameter" not in q or "axis" not in q:
                continue
            axis = np.array(q["axis"])
            hits = [
                r
                for r in regions
                if r["type"] == "CYLINDER"
                and abs(2 * r["Radius"] - q["diameter"]) < 1e-4
                and abs(np.dot(axis, r["axis"])) > 0.99999
                and np.linalg.norm(
                    np.cross(axis, np.array(r["origin"]) - q["location"])
                )
                < 1e-4
            ]
            bores.append(
                dict(
                    diameter=q["diameter"],
                    depth=q.get("depth"),
                    location=q["location"],
                    axis=q["axis"],
                    matched=bool(hits),
                )
            )
        report["bores"] = bores
        report["correspondence"] = Path("Correspondence.json").exists()
        report["status"] = "Measured" if all(h["matched"] for h in bores) else "Review"
    except Exception as e:
        report["issue"] = str(e)[:190]
    return report


def surface(tolerance, method, timeout):
    cli = os.environ.get("XEL_SURFACE", "")
    if not Path(cli).is_file():
        raise ValueError("SurfaceCraft unavailable. Retry engine repair.")
    params = dict(scan=1, method=method, tolerance=tolerance)
    write(
        "Fit.json",
        dict(
            commands=[
                dict(command="mesh.import", params=dict(path="Input.stl")),
                dict(command="scan.to_solid", params=params),
            ]
        ),
    )
    run = subprocess.run(
        [cli, "run", "Fit.json", "--save", "Surface.sc"],
        capture_output=True,
        timeout=timeout,
    )
    if run.returncode:
        raise ValueError("SurfaceCraft: " + run.stderr.decode(errors="replace")[-140:])
    data = json.loads(run.stdout)["steps"][-1]["result"]
    write("Surface.json", data)
    if not data.get("body") or data["verdict"] == "fail":
        raise ValueError("No accepted body. See Surface.json")
    subprocess.run(
        [
            cli,
            "exec",
            "export.step",
            json.dumps(dict(objects=[data["body"]["id"]], path="Surface.step")),
            "--open",
            "Surface.sc",
        ],
        check=True,
        capture_output=True,
        timeout=120,
    )
    return dict(
        strategy=data["method"],
        verdict=data["verdict"],
        coverage=data["deviation"]["coverage"],
        patches=data.get("patches", 0),
    )


def choose(rows, tolerance):
    ok = [r for r in rows if r.get("eligible")]
    if not ok:
        return None
    best = min(r["p95mm"] for r in ok)
    return min(
        (r for r in ok if r["p95mm"] <= best + tolerance * 0.20),
        key=lambda r: (r["complexity"], r["meanMM"]),
    )


def recover(path, section, options=None):
    import cadquery as cq, trimesh

    opts = options or {}
    tolerance = float(opts.get("tolerance", 0.1))
    budget = int(opts.get("seconds", 300))
    mode = opts.get("method", "auto")
    if (
        mode not in ("auto", "hybrid", "freeform", "primitives")
        or not 0.001 <= tolerance <= 2
        or not 1 <= budget <= 420
    ):
        raise ValueError("Invalid method, time or mm tolerance")
    shutil.copyfile(path, "Input.stl")
    scan = section.load(path)
    mesh = trimesh.load_mesh("Input.stl")
    rows = []
    report = dict(
        mode="construction search",
        status="Review",
        tolerance=tolerance,
        attempts=rows,
        triangles=len(mesh.faces),
        closed=bool(mesh.is_volume),
        components=int(mesh.body_count),
    )
    if mesh.body_count != 1 or not mesh.is_volume:
        report["issue"] = (
            "Separate disconnected parts or repair the open mesh before solid recovery"
        )
        return report
    # Distinguish concentrated planar normals from curved scans before fitting.
    planar = float(sum(a for a in mesh.facets_area if a > mesh.area * 0.01) / mesh.area)
    report["planarShare"] = planar
    for name in ["Script", "Surface"]:
        row = dict(method=name, eligible=False)
        rows.append(row)
        start = time.monotonic()
        try:
            if name == "Script":
                if planar < 0.08 or len(mesh.faces) > 14000:
                    raise ValueError(
                        "Insufficient planar area or too dense for editable primitives"
                    )
                child("script", min(budget, 90))
                row.update(json.loads(Path("Edits.json").read_text()))
            else:
                row.update(surface(tolerance, mode, budget))
            solids = cq.importers.importStep(name + ".step").solids().vals()
            if len(solids) != 1 or not solids[0].isValid():
                raise ValueError("Invalid STEP after reopening")
            body = solids[0]
            body.exportStl(
                name + ".stl",
                min(0.02, tolerance / 4),
                0.10,
                relative=False,
                parallel=False,
            )
            check = section.load(name + ".stl")
            a, b = section.distances(scan, check), section.distances(check, scan)
            ds = np.r_[a, b]
            faces = len(body.Faces())
            row.update(diagnostics(body))
            count = len(row.get("parameters", {}))
            row.update(
                faces=faces,
                complexity=faces
                + count
                + row.get("patches", 0)
                + row["controlPoints"] / 32,
                meanMM=float(ds.mean()),
                maxMM=float(ds.max()),
                p95mm=float(np.percentile(ds, 95)),
                within=float(np.mean(ds <= tolerance)),
                volumeError=abs(float(body.Volume() / abs(mesh.volume)) - 1),
                boundsError=float(
                    abs(section.bounds(scan) - section.bounds(check)).max()
                ),
            )
            row["eligible"] = bool(
                row["p95mm"] <= tolerance
                and row["maxMM"] <= 2 * tolerance
                and row["boundsError"] <= tolerance
                and row["volumeError"] <= 0.01
                and row.get("verdict", "pass") == "pass"
                and row.get("coverage", 1) >= 0.99
            )
            if not row["eligible"]:
                row["reason"] = "Outside surface, volume, coverage or bounds tolerance"
        except Exception as exc:
            row["reason"] = str(exc)[:220]
        row["seconds"] = round(time.monotonic() - start, 3)
    best = choose(rows, tolerance)
    if best:
        name = best["method"]
        shutil.copyfile(name + ".step", "Recovered.step")
        metrics = section.compare(
            scan,
            section.load(name + ".stl"),
            dict(pitch=None, label="Selected " + name.lower()),
        )
        report.update(
            selected=name,
            status="Measured",
            comparison=metrics,
            editable=name == "Script",
        )
    return report


if __name__ == "__main__":
    specialist(sys.argv[1])
