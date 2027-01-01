"""Acceptance checks on mixed briefs against the real packaged server."""
import subprocess
import io
import hashlib
import json
import os
from pathlib import Path
import tempfile
import zipfile
import lib3mf
import numpy as np
from playwright.sync_api import expect, sync_playwright
from assembly_check import Server, asset, invoke, setup
from workflow import OUT
from run34 import surface
from run35 import displacement, gauge, reopen

DEST = OUT / "Run35" / "Combined"


def volume(tri,center,p):
    # Recover the inner wall from the actual STL, using the approximate
    # position only to separate adjacent chambers. Fit every ring afresh.
    normals = np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0])
    radial = tri.mean(axis=1)[:,:2]-center
    radius = max(r for r,z in p["profile"])+.2
    mask = ((tri[:,:,2].min(axis=1)>2.99) &
            (np.linalg.norm(radial,axis=1)<radius) &
            (np.einsum("ij,ij->i",radial,normals[:,:2])<0))
    x,y,z = tri[mask].reshape(-1,3).T
    levels = np.unique(z)
    assert np.isclose(levels[0],3) and np.isclose(levels[-1],p["height"])
    rings = []
    for h in levels:
        u,v = x[z==h],y[z==h]
        matrix = np.column_stack((2*u,2*v,np.ones_like(u)))
        cx,cy,r2 = np.linalg.lstsq(matrix,u*u+v*v,rcond=None)[0]
        assert np.linalg.norm([cx-center[0],cy-center[1]])<.08
        rings.append(np.sqrt(r2+cx**2+cy**2))
    ml = sum(np.pi*h*(r*r+r*s+s*s)/3000 for h,r,s in zip(np.diff(levels),rings,rings[1:]))
    return ml,rings[-1]*2


def features(mesh,proof,goals):
    height = surface(mesh)
    values = []
    assert len(goals)==len(proof["features"])
    for f,g in zip(proof["features"],goals):
        assert f["verified"]
        origin = np.add(f["origin"],proof["printOrigin"])
        angle = np.deg2rad(f["rotation"])
        u,v = np.cos(angle),np.sin(angle)
        def probe(x,y):
            return height(*(origin+[x*u-y*v,x*v+y*u]))
        p = f["proof"]
        if g["domain"]=="capacity":
            ml,diameter = volume(mesh,origin,p)
            assert abs(ml-g["volumeML"])<.01 and abs(diameter-g["opening"])<.01
            assert np.isclose(probe(0,0),3) and p["height"]<g["maxHeight"]
            values.append(round(ml,3))
        elif g["domain"]=="fitting":
            n = g["need"]
            pin = n["mode"]=="locate"
            assert len(p["centers"])==n["count"]
            if n["pitch"]:
                assert np.allclose(np.diff(p["centers"]),n["pitch"])
            for x in p["centers"]:
                for dx,dy in [(1,0),(-1,0),(0,1),(0,-1)]:
                    for side in (-1,1):
                        margin = (-.35 if pin else .35)+side*.12
                        z = probe(x+dx*(n["width"]/2+margin),dy*(n["depth"]/2+margin))
                        assert np.isclose(z,3.2+(n["height"] if (side<0)==pin else 0),atol=.01)
            values.append(n["count"])
        else:
            d = displacement(p,g["load"],g["modulus"])
            assert np.isclose(d,g["travel"],rtol=.015) and p["peakStrain"]<=.012
            sides = (-1,1) if g["domain"]=="grip" else (1,)
            for sign in sides:
                for path in p["paths"]:
                    for x,y in path:
                        assert np.isclose(probe(x,sign*(y+p.get("offset",0))),p["depth"])
                if g["domain"]=="grip":
                    x = p["span"]+5
                    edge = p["freeGap"]/2
                    assert probe(x,sign*(edge-.12))<0
                    assert np.isclose(probe(x,sign*(edge+.12)),p["depth"])
                    assert abs(2*(edge+d)-g["stock"])<.1
            values.append(round(d,3))
    return values


def verify_package(s,c,expectation):
    data = b"".join(asset(s,h) for h in c["archive"])
    assert hashlib.sha256(data).hexdigest()==c["archiveHash"]
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        assert not z.testzip() and z.read("Instructions.txt")
        assert z.read("Product.step")==asset(s,c["stepHash"])
        record = json.loads(z.read("Checks.json"))
        p = record["proof"]
        goals = record["objective"]["targets"]
        count = 0
        for i,stats in enumerate(c["slicing"]["plates"],1):
            plate = z.read(f"Plates/Plate-{i:02d}.3mf")
            assert hashlib.sha256(plate).hexdigest()==stats["sha256"]
            assert stats["layers"]>1 and stats["filamentMM"]>0 and stats["supportMM3"]<.01
            model = lib3mf.get_wrapper().CreateModel()
            reader = model.QueryReader("3mf")
            reader.SetStrictModeActive(True)
            reader.ReadFromBuffer(plate)
            itr = model.GetMeshObjects()
            assert not reader.GetWarningCount()
            while itr.MoveNext():
                assert itr.GetCurrentMeshObject().IsManifoldAndOriented()
                count += 1
        assert count==len(c["parts"])>0
        meshes = {}
        for name in c["parts"]:
            stl = z.read(f"STL/{name}.stl")
            tri = np.frombuffer(stl,offset=84,dtype=[("n","<3f4"),("f","<9f4"),("t","<u2")])
            meshes[name] = tri["f"].astype(float).reshape(-1,3,3)
            assert np.isfinite(meshes[name]).all()
        assert p["clearance"] is None or p["clearance"]>2.99
        if record["objective"]["limit"]:
            assert np.all(np.array(p["sweptSize"])<=record["objective"]["limit"])
        if expectation:
            d = p["drive"]
            assert d["bondInterfaces"]==2 and d["footClearance"]>0
            assert np.allclose(np.ptp(meshes["Foot"],axis=(0,1)),[8.5,8.5,5],atol=.02)
            assert np.isclose(p["home"][2],4+4.5*len(d["bars"])+3.3+5,atol=.0001)
            assert np.isclose(p["sweptSize"][2],p["home"][2]+meshes["Carrier"][:,:,2].max(),atol=.01)
            gauge(d,[meshes[n] for n in d["order"]],["motion",*expectation])
            assert len(d["turnDegrees"])==len(d["frames"])
            assert len(d["order"])+2==count
        else:
            assert count==1 and "drive" not in p
        return features(meshes["Carrier"],p,goals)


# Goal text is the only solver input. Checks specify independent expected
# capacity, stock, force, deflection, pitch and displacement values.
CASES = [
    ("Move a sorting head 21 mm right in 32 degrees within 2 mm; grip a tag 16 mm with 2.2 N per side; hold 55 mL with a 34 mm opening under 80 mm",
     ([21,0],32,2), [("grip",16,2.2),("capacity",55,34)]),
    ("Shift an indexer 18 mm up in 36 degrees within 2 mm; locate 2 bores 5 mm 6 mm high on 26 mm centers; flex a tongue 1.5 mm under 1.1 N",
     ([0,18],36,2), [("locate",2,5,6,26),("elastic",1.5,1.1)]),
    ("Move a tray 25 mm left in 40 degrees within 2 mm; hold 3 plugs 11 mm 9 mm deep on 21 mm centers",
     ([-25,0],40,2), [("hold",3,11,9,21)]),
    ("Grip a swatch 20 mm thick with 1.8 N per side and hold 125 mL with a 45 mm mouth below 105 mm",
     None,[("grip",20,1.8),("capacity",125,45)]),
    ("Hold 65 mL with a 36 mm opening under 70 mm; hold 135 mL with a 48 mm opening under 90 mm; fit within 180 x 160 x 95 mm",
     None,[("capacity",65,36),("capacity",135,48)]),
    ("Bend a key 2.6 mm under 2.4 N; grip a rail 24 mm with 3.5 N per side using 2200 MPa",
     None,[("elastic",2.6,2.4),("grip",24,3.5)]),
    ("Hold 1 blade 26 x 4 mm 11 mm deep\nDeflect a latch 3.3 mm under 1.8 N\nLocate 2 holes 7 mm 9 mm high on 33 mm centers",
     None,[("hold",1,26,11,0),("elastic",3.3,1.8),("locate",2,7,9,33)]),
    ("Grip a card 8 mm with 1 N per side; clamp a token 25 mm with 2 N per side",
     None,[("grip",8,1),("grip",25,2)]),
    ("Hold 95 mL with a 41 mm mouth below 100 mm; hold 2 brushes 8 mm 18 mm deep; deflect a wiper 2.2 mm under 1.2 N",
     None,[("capacity",95,41),("hold",2,8,18,0),("elastic",2.2,1.2)]),
    ("Flex a stop 1.4 mm under 1.6 N; bend a tab 3.5 mm under 2.8 N; hold 1 bit 9 mm 12 mm deep; fit within 205 x 205 x 38 mm",
     None,[("elastic",1.4,1.6),("elastic",3.5,2.8),("hold",1,9,12,0)]),
]


def validate(goals, expected):
    actual = []
    for g in goals:
        kind = g["domain"]
        if kind=="fitting":
            n = g["need"]
            actual.append((n["mode"],n["count"],n["width"],n["height"],n["pitch"]))
        elif kind=="capacity":
            actual.append((kind,g["volumeML"],g["opening"]))
        else:
            actual.append((kind,g.get("stock",g["travel"]),g["load"]))
    assert actual==expected,(actual,expected)


def browser(exe, studies):
    win = os.name=="nt"
    proc = subprocess.Popen([exe,"web","--no-open"],cwd=Path(exe).parent,
                            stdout=subprocess.PIPE,text=True)
    try:
        link = proc.stdout.readline().strip()
        assert link.startswith("http://127.0.0.1:")
        with sync_playwright() as pw:
            app = (pw.chromium.launch(channel="msedge") if win else
                   pw.chromium.launch(executable_path=os.getenv("XEL_TEST_CHROMIUM")))
            page = app.new_page(viewport={"width":1280,"height":1460})
            errors = []
            page.on("pageerror",lambda e: errors.append(str(e)))
            page.goto(link)
            ui = page.frame_locator("iframe")
            ui.locator("#plateMode").wait_for()
            if not ui.locator("#ideaStart").is_visible():
                ui.locator("#homeMode").click()
            ui.locator("#ideaStart").click()
            def item(key):
                return ui.locator("#idea"+key)
            item("Method").select_option("invent")
            item("Brief").fill("Hold 1 rod 12 mm 8 mm deep; grip 10 mm with 2 N per side")
            item("Run").click()
            item("Combined").wait_for(timeout=480000)
            expect(item("Load")).to_be_enabled()
            assert "saved" in item("Status").inner_text() and item("Key").input_value()
            for index in (6,8,0):
                r = studies[index]
                item("Key").fill(r["proposal"])
                item("Load").click()
                expect(item("Brief")).to_have_value(r["brief"],timeout=60000)
                expect(item("Save")).to_be_enabled()
                item("Photo").evaluate("(img) => img.decode()")
                assert "Swept space" in item("Envelope").inner_text()
                goals = r["objective"]["targets"]
                if r["objective"]["drive"]:
                    goals = [r["objective"]["drive"]]+goals
                assert item("Feature").locator("option").count()==len(goals)
                for j,goal in reversed(list(enumerate(goals))):
                    item("Feature").select_option(str(j))
                    end = item("Measure").inner_text()
                    assert end and "NaN" not in end
                    if goal["domain"]!="fitting":
                        item("Phase").press("Home")
                        assert item("Measure").inner_text()!=end
                        item("Phase").press("End")
                        assert item("Measure").inner_text()==end
                item("Proof").evaluate("(p)=>p.scrollIntoView({block:'end'})")
                page.screenshot(path=DEST/f"Editor-{index+1:02d}.png")
            item("Zip").click()
            ui.locator("#saveHost").wait_for(timeout=60000)
            with page.expect_download() as dl:
                ui.locator("#saveHost").click()
            data = dl.value.path().read_bytes()
            assert hashlib.sha256(data).hexdigest()==r["candidates"][r["preferred"]]["archiveHash"]
            ui.locator("#saveClose").click()
            item("Save").click()
            item("Dialog").wait_for(state="hidden",timeout=60000)
            ui.locator("#modelTag").wait_for()
            assert not errors,errors
            print("PASS browser invention, recall, combined diagrams, bundle download and opening saved STEP")
            app.close()
    finally:
        if win and proc.poll() is None:
            subprocess.run(["taskkill","/PID",str(proc.pid),"/T","/F"],check=True)
        else:
            proc.terminate()
        proc.wait(timeout=20)


def run():
    DEST.mkdir(parents=True,exist_ok=True)
    s = Server()
    studies = []
    try:
        setup(s)
        for brief in ("Hold 80 mL; pass 1 pin 6 mm 8 mm through",
                      "Deflect 3 mm under 2 N; also waterproof the grip",
                      "Move 18 mm up; move 19 mm down; hold 65 ml",
                      "Hold 85 mL; hold 250 mL; fit within 15 x 15 x 15 mm"):
            r = invoke(s,action="invent",brief=brief)["structuredContent"]
            assert not r["passed"] and "project" not in r and "proposal" not in r
        assert not s.call("design_model",action="list")["structuredContent"]["designs"]
        print("PASS four unsupported or infeasible combinations left no projects")
        for i,(brief,drive,expected) in enumerate(CASES,1):
            print("Testing",i,brief,flush=True)
            result = invoke(s,action="invent",brief=brief)
            r = result["structuredContent"]
            assert r["passed"],r.get("reason")
            assert r["brief"]==brief and r["objective"]["domain"]=="product"
            validate(r["objective"]["targets"],expected)
            assert result["content"][-1]["type"]=="image"
            assert 1<=len(r["candidates"])<=3
            assert len({c["stepHash"] for c in r["candidates"]})==len(r["candidates"])
            assert r["preferred"]==int(np.argmin([c["rankCost"] for c in r["candidates"]]))
            (DEST/f"{i:02d}.png").write_bytes(asset(s,r["concept"]))
            (DEST/f"{i:02d}.json").write_text(json.dumps(r,indent=2),encoding="utf-8")
            measured = [verify_package(s,c,drive) for c in r["candidates"]]
            reopen(s,r)
            studies.append(r)
            print("PASS combined",i,len(measured),"verified exports",measured,flush=True)
        assert len({r["project"] for r in studies})==10
    finally:
        s.close()
    s = Server()
    try:
        for r in studies:
            reopen(s,r)
        browser(s.cmd,studies)
        print("PASS ten combined products, export measurements, project and study recovery")
    finally:
        s.close()


if __name__=="__main__":
    with tempfile.TemporaryDirectory(prefix="Xel composite ") as local:
        os.environ["LOCALAPPDATA"]=local
        run()
