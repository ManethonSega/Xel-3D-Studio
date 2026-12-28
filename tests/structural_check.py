"""Run 9 acceptance. Only Xel creates the CAD, mesh, motion, corrections and result fields."""

import json, tempfile, os, math, zipfile, io, base64, hashlib, struct
from assembly_check import Server, asset, invoke, setup, start as vise, OUT
import lib3mf
from playwright.sync_api import expect

PARAMS = dict(
    material="Custom", E=2000, nu=0.3, layers="Z", ratio=1, allowable=25, layerLimit=12, newtons=10
)


def study(server, case, model=None, **change):
    args = dict(PARAMS, case=case)
    if model:
        args.update(project=model["project"], base=model["revision"])
    args.update(change)
    r = server.call("structural", action="solve", **args)
    while r["structuredContent"].get("ready") is False:
        r = server.call("structural", action="status", job=r["structuredContent"]["job"])
    data = r["structuredContent"]
    a = data.get("structural", data)
    if a["status"] == "screening":
        f = a["fine"]
        assert f["residual"] < 1e-6 and f["elements"] > a["coarse"]["elements"]
        assert f["displacement"] > 0 and f["peak"] >= f["p95"] > 0
        if f["factor"] is not None:
            assert f["eigenResidual"] < 1e-4 and f["factor"] > 0
        print("PASS", case, f["elements"], f["peak"], f["displacement"], f["factor"], flush=True)
        if model:
            assert a["stepHash"] == model["asset"] and a["revision"] == model["revision"]
            field = json.loads(asset(server, a["field"]))
            assert len(base64.b64decode(field["vertices"])) == 4 * f["dofs"]
            assert len(base64.b64decode(field["faces"])) == 3 * len(base64.b64decode(field["stress"]))
            assert len(base64.b64decode(field["mode"])) == 4 * f["dofs"]
            assert len(base64.b64decode(field["amplitude"])) == len(base64.b64decode(field["stress"]))
    return a, r


def cases(s):
    setup(s)
    data = {}
    for name in ("beam", "column", "panel", "joined"):
        data[name] = study(s, name, **({"seamRatio": 0.1} if name == "joined" else {}))[0]
    I = 10 * 8**3 / 12
    beam = data["beam"]["fine"]
    col = data["column"]["fine"]
    close = lambda v, ref, tol: abs(v / ref - 1) < tol
    assert close(beam["loadDisplacement"], 10 * 100**3 / (3 * 2000 * I), 0.06)
    probe = beam["probe"]
    theory = 10 * (100 - probe["x"]) * (probe["z"] - 4) / I
    print("Bending stress probe", probe, "analytical", theory, flush=True)
    assert close(probe["sigmaXX"], theory, 0.08)
    assert close(col["criticalN"], math.pi**2 * 2000 * I / (2 * 100) ** 2, 0.06)
    assert close(col["loadDisplacement"], 10 * 100 / (80 * 2000), 0.02)
    assert data["joined"]["fine"]["displacement"] > 1.1 * data["panel"]["fine"]["displacement"]
    assert data["joined"]["connections"][0]["status"] == "inconclusive"
    assert study(s, "joined")[0]["status"] == "inconclusive"
    for extra in [dict(newtons=0), dict(nu=0.5), dict(ratio=-1), dict(E=0)]:
        assert study(s, "beam", **extra)[0]["status"] == "rejected"
    p = s.call(
        "cad_part",
        action="build",
        engine="cadquery",
        title="Test bar",
        program='part = cq.Workplane("XY").box(50,12,10)',
        checks=[dict(metric="height", target=10)],
    )["structuredContent"]

    def bar(**kw):
        return study(s, "solid", p, **dict(dict(fixed="-X", loaded="+X", direction="-X"), **kw))[0]

    simple = bar()
    double = bar(newtons=20)
    assert close(double["fine"]["displacement"], simple["fine"]["displacement"] * 2, 1e-5)
    assert close(double["fine"]["peak"], simple["fine"]["peak"] * 2, 1e-5)
    assert close(double["fine"]["factor"] * 2, simple["fine"]["factor"], 1e-5)
    weak = bar(layers="X", ratio=0.6, allowable=0.05)
    assert weak["fine"]["displacement"] > simple["fine"]["displacement"] * 1.35
    assert "Assumed stress threshold exceeded." in weak["limits"]
    assert bar(loaded="-X")["status"] == "rejected"
    s.call("structural", action="solve", case="solid", project=p["project"], base=99, bad=True, **PARAMS)
    s.call("structural", action="open", project=p["project"], base=1, study="f" * 64, bad=True)
    s.call("structural", action="status", job="none", bad=True)
    (OUT / "References.json").write_text(json.dumps(data, indent=2))
    print(
        "PASS beam, column, intact and joined panels, force scaling, orientation, limits and rejected inputs",
        flush=True,
    )
    return simple


def car(s):
    setup(s)
    reject = invoke(s, action="test", kind="car", clearance=0.05)["structuredContent"]
    assert not reject["passed"] and "clearance" in reject["reason"]
    small = invoke(s, action="test", kind="car", bed=[60, 80, 150])["structuredContent"]
    assert not small["passed"] and "one plate" in small["reason"]
    r = invoke(s, action="correct", kind="car", clearance=0.05)
    m = r["structuredContent"]
    assert m.get("saved"), str(m)[:300]
    a = m["mechanism"]
    assert len(a["components"]) == 3 and len(a["joints"]) == 2 and len(a["pairs"]) == 3
    assert a["radialMin"] == 0.7 and a["axialGap"] == 0.8 and a["printInPlace"]
    assert all(v["degrees"] == 360 for v in a["motions"].values())
    assert len(a["corrections"]) == 1
    data = b"".join(asset(s, key) for key in a["archive"])
    assert hashlib.sha256(data).hexdigest() == a["archiveHash"]
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        assert z.testzip() is None and z.read("Assembly.step") == asset(s, m["asset"])
        assert len([n for n in z.namelist() if n.endswith(".stl")]) == 1
        model = lib3mf.get_wrapper().CreateModel()
        reader = model.QueryReader("3mf")
        reader.SetStrictModeActive(True)
        reader.ReadFromBuffer(z.read("Plates/Print-in-place.3mf"))
        it = model.GetMeshObjects()
        assert not reader.GetWarningCount() and it.MoveNext()
        obj = it.GetCurrentMeshObject()
        assert obj.IsManifoldAndOriented() and not it.MoveNext()
        triangles = list(struct.iter_unpack("<12fH", z.read("STL/Rover.stl")[84:]))
        parent = {}

        def root(p):
            while parent.setdefault(p, p) != p:
                parent[p] = parent[parent[p]]
                p = parent[p]
            return p

        for t in triangles:
            for j in (6, 9):
                parent[root(t[j : j + 3])] = root(t[3:6])
        shells = {root(p) for p in list(parent)}
        assert len(shells) == 3 and all(
            abs(min(p[2] for p in parent if root(p) == key)) < 1e-4 for key in shells
        )
    (OUT / "Xel-Rover.zip").write_bytes(data)
    print(
        "PASS two captive axles, clearance correction, bed rejection, grouped 3MF and three grounded STL shells",
        flush=True,
    )
    return r


def example(s, case):
    m = (vise(s) if case == "jaw" else car(s))["structuredContent"]
    a, r = study(
        s,
        case,
        m,
        material="PETG",
        newtons=100 if case == "jaw" else 20,
        layers="X" if case == "jaw" else "Z",
        ratio=0.7,
    )
    assert (
        a["status"] == "screening"
        and a["fine"]["factor"]
        and a["strength"] == "inconclusive"
        and a["connections"]
    ), str(a)[:350]
    assert len(a["fine"]["supportCenters"]) == (2 if case == "roof" else 1)
    assert a["initial"]["elements"] < a["coarse"]["elements"]
    assert a["fine"]["factor"] > a["stressThresholdMultiplier"]
    assert any("stress threshold precedes" in msg for msg in a["limits"])
    (OUT / (case + ".json")).write_text(json.dumps(a, indent=2))
    (OUT / (case + "-field.json")).write_bytes(asset(s, a["field"]))
    return r


def reopen(s, a):
    r = s.call("structural", action="open", project=a["project"], base=a["revision"], study=a["id"])[
        "structuredContent"
    ]
    assert r["structural"] == a
    print("PASS checked study recovered after restart", flush=True)


if __name__ == "__main__":
    with tempfile.TemporaryDirectory(prefix="Xel structure ") as d:
        os.environ["LOCALAPPDATA"] = d
        s = Server()
        try:
            a = cases(s)
        finally:
            s.close()
        s = Server()
        try:
            reopen(s, a)
        finally:
            s.close()


def start(s):
    return example(s, "roof")


def exercise(page, ui, initial, server, saved):
    expect.set_options(timeout=30000)
    page.set_default_timeout(120000)
    page.set_viewport_size({"width": 1240, "height": 920})

    def loc(q):
        return ui.locator("#studioHost " + q)

    def act(key):
        loc('[data-act="' + key + '"]').click()

    def snap(label):
        page.wait_for_timeout(600)
        loc(".page").screenshot(path=OUT / (label + ".png"))
        return loc("#world").screenshot()

    def plots(label):
        expect(loc("#feaNumbers")).to_contain_text("Peak von Mises")
        expect(loc("#feaNumbers")).to_contain_text("Buckling factor")
        stress = snap(label + "-stress")
        act("plot:travel")
        loc("#mag").fill("25")
        expect(loc("#magValue")).to_have_text("×25")
        travel = snap(label + "-travel")
        act("plot:mode")
        expect(loc(".page")).to_contain_text("Normalized mode")
        mode = snap(label + "-mode")
        assert stress != travel and mode != travel and mode != stress

    expect(loc("#feaSource")).to_contain_text("Chassis", timeout=120000)
    plots("roof")
    act("trial:drive")
    expect(loc(".page")).to_contain_text("Wheel rotation")
    loc("#travel").fill("90")
    expect(loc("#angle")).to_contain_text("90")
    snap("Rover")
    act("trial:stress")
    loc("#fea-newtons").fill("40")
    act("solve")
    expect(loc("#feaSource")).to_contain_text("40 N", timeout=170000)
    act("studyFile")
    for i in range(120):
        if saved.exists():
            break
        page.wait_for_timeout(250)
    result = json.loads(saved.read_bytes())
    original = initial["structuredContent"]["structural"]
    assert abs(result["fine"]["peak"] / original["fine"]["peak"] - 2) < 1e-4
    page.set_viewport_size({"width": 375, "height": 750})
    assert loc(".page").evaluate("e=>e.scrollWidth<=e.clientWidth+1")
    page.set_viewport_size({"width": 1240, "height": 920})
    print(
        "PASS interactive rover rotation, 3 result maps, load change, narrow layout and report", flush=True
    )
    jaw = example(server, "jaw")
    page.evaluate(
        """params=>document.querySelector("iframe").contentWindow.postMessage(
            {jsonrpc:"2.0",method:"ui/notifications/tool-result",params},'*')""",
        jaw,
    )
    expect(loc("#feaSource")).to_contain_text("RightJaw", timeout=120000)
    plots("jaw")
    act("trial:drive")
    expect(loc(".page")).to_contain_text("Jaw opening")
    loc("#travel").fill("56")
    expect(loc("#angle")).to_have_text("56 mm")
    print("PASS vise stress, displacement and buckling maps and return to motion", flush=True)
