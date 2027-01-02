"""Packaged study, rollback and browser checks using only synthetic workspaces."""
import os,sys,json,time,zipfile,tempfile,io,hashlib,subprocess
from pathlib import Path
import workflow,run35,run35_combined
from assembly_check import Server,invoke,setup,asset
from playwright.sync_api import sync_playwright

OUT=Path(os.environ.get("XEL_EVIDENCE",workflow.OUT/"Run36")).resolve()
OUT.mkdir(parents=True,exist_ok=True)
original=workflow.extract_plugin
def start(previous=False):
    def old(root):
        with zipfile.ZipFile(os.environ["XEL_PREVIOUS"]) as z:
            z.extractall(root)
            if os.name!="nt":
                (root/"xel").chmod(0o755)
    workflow.extract_plugin=old if previous else original
    return Server()

def call(s,action="invent",**args):
    return invoke(s,action=action,**args)["structuredContent"]

def record(s,name,r):
    folder=OUT/name
    folder.mkdir(exist_ok=True)
    (folder/"study.json").write_text(json.dumps(r))
    if not r["passed"]:
        assert not r.get("project")
        return
    run35.reopen(s,r)
    (folder/"view.png").write_bytes(asset(s,r["concept"]))
    for i,c in enumerate(r["candidates"]):
        data=b"".join(asset(s,key) for key in c["archive"])
        assert hashlib.sha256(data).hexdigest()==c["archiveHash"]
        with zipfile.ZipFile(io.BytesIO(data)) as z:
            assert not z.testzip() and z.read("Product.step")==asset(s,c["stepHash"])
            assert c["slicing"]["filamentMM"]>0
            for j,stats in enumerate(c["slicing"]["plates"],1):
                f=z.read(f"Plates/Plate-{j:02d}.3mf")
                assert hashlib.sha256(f).hexdigest()==stats["sha256"]
                assert stats["layers"]>1 and stats["supportMM3"]<.01
        (folder/f"{i}.zip").write_bytes(data)
    if "comparison" not in r:return
    m=r["comparison"]
    a=dict(proposal=r["proposal"],image=r["concept"],inputHash=m["inputHash"])
    rows=[]
    while len(rows)<m["total"]:
        items=call(s,"catalogue",offset=len(rows),**a)["items"]
        assert items
        rows.extend(items)
    assert len(rows)==len(set(c["id"] for c in rows))==m["total"]
    (folder/"catalogue.json").write_text(json.dumps(rows))
    if "visual" in m:
        v=m["visual"]
        log=asset(s,v["rounds"])
        assert len(json.loads(log))==45
        (folder/"rounds.json").write_bytes(log)
        assert not set(v["edits"]).intersection(v["locked"])
        if v["status"]=="reverified":
            assert v["proposed"]>v["initial"]
            (folder/"changes.png").write_bytes(asset(s,v["changes"]))
        else:
            assert len(r["candidates"])==1
    return a

def browser(exe,r,art,arm):
    win=os.name=="nt"
    p=subprocess.Popen([exe,"web","--no-open"],cwd=Path(exe).parent,stdout=subprocess.PIPE,text=True)
    try:
        link=p.stdout.readline().strip()
        assert link.startswith("http://127.0.0.1:")
        with sync_playwright() as pw:
            app=pw.chromium.launch(channel="msedge") if win else pw.chromium.launch(executable_path=os.getenv("XEL_TEST_CHROMIUM"))
            page=app.new_page(viewport={"width":1360,"height":1200})
            errors=[]
            page.on("pageerror",lambda e:errors.append(str(e)))
            page.goto(link)
            ui=page.frame_locator("iframe")
            ui.locator("#plateMode").wait_for()
            if not ui.locator("#ideaStart").is_visible():ui.locator("#homeMode").click()
            def item(key):return ui.locator("#idea"+key)
            item("Start").click()
            item("Key").fill(r["proposal"])
            item("Load").click()
            item("Cards").locator("button").nth(4).wait_for()
            assert item("Pick").input_value()=="4"
            item("Rank").select_option("material")
            item("Summary").click()
            item("List").locator("option").first.wait_for(state="attached")
            item("Compare").evaluate("p=>p.scrollIntoView({block:'end'})")
            page.screenshot(path=OUT/"Compare.png")
            item("Zip").click()
            with page.expect_download() as dl:ui.locator("#saveHost").click(timeout=60000)
            assert hashlib.sha256(dl.value.path().read_bytes()).hexdigest()==r["candidates"][4]["archiveHash"]
            ui.locator("#saveClose").click()
            item("Key").fill(arm["proposal"])
            item("Load").click()
            item("Why").filter(has_text="Vertical / lateral").wait_for()
            item("Why").evaluate("p=>p.scrollIntoView({block:'end'})")
            page.screenshot(path=OUT/"Section.png")
            item("Key").fill(art["proposal"])
            item("Load").click()
            item("Changes").wait_for()
            item("Changes").evaluate("async p=>{await p.decode();p.scrollIntoView({block:'center'})}")
            page.screenshot(path=OUT/"Silhouette.png")
            item("Save").click()
            item("Dialog").wait_for(state="hidden",timeout=60000)
            ui.locator("#modelTag").wait_for()
            assert not errors,errors
            app.close()
    finally:
        if win and p.poll() is None:subprocess.run(["taskkill","/PID",str(p.pid),"/T","/F"],check=True)
        else:p.terminate()
        p.wait(timeout=20)

def run():
    old=bool(os.getenv("XEL_PREVIOUS"))
    s=start(old)
    try:
        setup(s)
        legacy=call(s,brief="Hold 65 mL")
        assert len(legacy["candidates"])==3 and "comparison" not in legacy
        record(s,"baseline",legacy)
    finally:s.close()
    s=start()
    try:
        run35.reopen(s,legacy)
        for n in (False,0,6,2.4,"3",None):
            s.call("assembly",bad=True,action="invent",brief="Hold 85 mL",compareCount=n)
        print("PASS original study, malformed input")
        t=time.perf_counter()
        r=call(s,brief="Contain 85 mL with a 32 mm mouth under 95 mm",compareCount=5,fill=[83,87,.1,.1])
        print("Five-way seconds",time.perf_counter()-t,r.get("reason"))
        a=record(s,"five",r)
        assert len(set(c["id"] for c in r["candidates"]))==5
        for c in r["candidates"]:
            run35.verify(s,c,["capacity",85,32,95])
            assert 83<=c["sensitivity"][0]["minML"]<=c["sensitivity"][0]["maxML"]<=87
        page=call(s,"catalogue",priority="material",frontier=True,**a)
        best=page["ranking"]["order"][0]
        assert r["candidates"][best]["metrics"]["material"]==min(c["metrics"]["material"] for c in r["candidates"])
        sel=dict(proposal=r["proposal"],image=r["concept"],pick=4)
        for key,val in (("pick",5),("image","0"*64),("proposal","0"*64)):
            s.call("assembly",bad=True,action="select",**{**sel,key:val})
        s.call("assembly",bad=True,action="catalogue",**{**a,"inputHash":"0"*64})
        call(s,"select",**sel)
        t=time.perf_counter()
        model=call(s,"adopt",title="Fifth",**sel)
        assert model["asset"]==r["candidates"][4]["stepHash"]
        print("PASS re-rank, guards, fifth export and adoption",time.perf_counter()-t)
        promoted=call(s,"promote",candidateId=page["items"][0]["id"],**a)
        assert promoted["parentProposal"]==r["proposal"] and len(promoted["candidates"])==1
        record(s,"promoted",promoted)
        for n in [1,3]:
            one=call(s,brief="Grip a tag 16 mm with 2.2 N per side",compareCount=n)
            assert len(one["candidates"])==n
            record(s,"count"+str(n),one)
        invalid=call(s,brief="Hold 85 mL",fill=[85,85,.5,.5])
        assert not invalid["passed"] and "No radial bias" in invalid["reason"]
        t=time.perf_counter()
        art=call(s,brief="Hold 85 mL",visual={"axis":"mid-height","locked":["neck"]})
        print("Visual seconds",time.perf_counter()-t,art.get("reason"))
        record(s,"art",art)
        assert art["comparison"]["visual"]["status"]=="reverified"
        retain=call(s,brief="Hold 85 mL",visual={"axis":"mid-height","allowed":[]})
        record(s,"retained",retain)
        assert retain["comparison"]["visual"]["status"]=="original retained"
        arm=call(s,brief="Compare 80 mm straight arms 18 x 16 mm wall 2 mm",compareCount=5)
        record(s,"arm",arm)
        assert len(arm["candidates"])==5
        print("PASS counts, sensitivity, protected shape, five sections")
        pending=s.call("assembly",action="invent",brief=run35_combined.CASES[0][0],compareCount=5)["structuredContent"]
        assert pending.get("ready") is False
        s.call("assembly",bad=True,action="invent",brief="Hold 15 mL")
        s.call("assembly",action="cancel",job=pending["job"])
        stopped=call(s,"status",job=pending["job"])
        assert not stopped["passed"] and "cancel" in stopped["reason"].lower() and "project" not in stopped
        print("PASS concurrent request rejected and cancellation acknowledged")
    finally:s.close()
    os.environ["XEL_DISABLE"]="all"
    s=start(old)
    try:
        run35.reopen(s,legacy)
        for c in legacy["candidates"]:assert asset(s,c["stepHash"])
        if old:print("PASS rollback to 0.41.0")
    finally:
        s.close()
        del os.environ["XEL_DISABLE"]
    s=start()
    try:
        assert call(s,"recall",proposal=r["proposal"])==dict(r,selected=4)
        browser(s.cmd,r,art,arm)
        print("PASS restart, browser comparison, download and open")
    finally:s.close()

if __name__=="__main__":
    with tempfile.TemporaryDirectory() as work:
        os.environ["LOCALAPPDATA"]=work
        run()
