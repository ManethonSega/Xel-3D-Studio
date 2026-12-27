"""Simulate MCP Apps host messages in a sandboxed iframe, never the Desktop client."""
import base64
import math
import os
from pathlib import Path
from playwright.sync_api import sync_playwright
from workflow import OUT, ROOT, Server

source = ROOT / "xel-3d-studio"
server = Server() if os.name == "nt" else None
if server:
    initial = server.call("show_plate")
    view = server.request("resources/read", {"uri":"ui://xel-3d-studio/plate-v22.html"})["contents"][0]["text"]
else:
    # UI-only fixture on developer systems without a Windows executable.
    view = (source / "workspace.html").read_text(encoding="utf-8")
    initial = {"structuredContent":{"diameter":8,"id":"8"}}
    fixture = dict(id="8", diameter=8, percent=0, state="running", stage="Ready")
saved = OUT / "saved.step"


def host(request):
    method, p = request["method"], request["params"]
    if method == "ui/initialize":
        return {"hostCapabilities":{"serverTools":{}, "downloadFile":{}, "updateModelContext":{}}}
    if method == "ui/download-file":
        saved.write_bytes(base64.b64decode(p["contents"][0]["resource"]["blob"]))
        return {}
    if method == "ui/update-model-context":
        return {}
    assert method == "tools/call", method
    if server:
        return server.request(method,p)
    name, args = p["name"], p["arguments"]
    if name == "plate_file":
        return {"_meta":{"filename":"test.step","blob":base64.b64encode((OUT / "plate-12.step").read_bytes()).decode()}}
    if name == "show_plate":
        fixture.update(diameter=args["diameter"], percent=0, state="running",id="12")
    elif name == "reopen_plate":
        assert base64.b64decode(args["blob"]) == saved.read_bytes()
        fixture.update(reopened={"hole":12})
    elif args["action"] == "advance":
        fixture["percent"] += 25
        if fixture["percent"] == 100:
            fixture.update(state="complete", stage="STEP checked",
                           readback={"hole":fixture["diameter"],"volume":23321.416})
    elif args["action"] in ("pause","resume"):
        fixture.update(state="paused" if args["action"]=="pause" else "running")
    return {"structuredContent":fixture}


def check():
    with sync_playwright() as pw:
        browser = pw.chromium.launch(channel="msedge") if server else pw.chromium.launch()
        page = browser.new_page(viewport={"width":740,"height":700})
        errors = []
        page.on("pageerror", lambda e:errors.append(str(e)))
        page.on("console", lambda m: print("UI error:",m.text) if m.type=="error" else None)
        page.expose_function("host",host)
        # Give Edge a real origin for sandboxed srcdoc isolation, served entirely in memory.
        url = "https://xel-host.invalid/"
        page.route("**/*", lambda route: route.fulfill(
            status=200, content_type="text/html",
            body='<iframe sandbox="allow-scripts" style="border:0;width:100%;height:650px"></iframe>'
        ) if route.request.url == url else route.abort())
        page.goto(url)
        page.evaluate("""([html,initial])=>{
          const frame=document.querySelector('iframe');
          window.onmessage=async e=>{
            const m=e.data;
            const respond=body=>frame.contentWindow.postMessage({jsonrpc:'2.0',...body},'*');
            if(m.method==='ui/notifications/initialized')
              respond({method:'ui/notifications/tool-result',params:initial});
            if(m.id)respond({id:m.id,result:await window.host(m)});
          };
          frame.srcdoc=html;
        }""", [view, initial])
        ui=page.frame_locator("iframe")
        ui.locator("#pause").click()
        ui.get_by_text("Resume", exact=True).wait_for(timeout=5000)
        ui.locator("#pause").click()
        ui.get_by_text("STEP ready", exact=False).wait_for(timeout=9000)
        ui.locator("#dia").fill("12")
        ui.locator("#build").click()
        try:
            ui.get_by_text("STEP ready · 1 solid · Ø 12 mm", exact=True).wait_for(timeout=9000)
        except Exception:
            print(ui.locator("body").inner_text(), errors)
            raise
        img = ui.locator("#model").screenshot()
        box = ui.locator("#model").bounding_box()
        x,y = box["x"]+box["width"]/2, box["y"]+box["height"]/2
        canvas = ui.locator("#model")
        # From Isometric, drag up towards edge-on and down towards Top.
        # Both input methods keep the horizontal direction from 0.2.1.
        for key,dx,dy in (("Up",0,-10),("Down",0,10),("Left",-10,0),("Right",10,0)):
            ui.locator("#iso").click()
            page.mouse.move(x, y)
            page.mouse.down()
            page.mouse.move(x+dx, y+dy, steps=2)
            page.mouse.up()
            azimuth,elevation = canvas.evaluate("() => [az,el]")
            assert math.isclose(azimuth, -.53+dx*.012, abs_tol=.001), key
            assert math.isclose(elevation, .82+dy*.012, abs_tol=.001), key
            assert canvas.screenshot() != img, key
            ui.locator("#iso").click()
            canvas.press("Arrow"+key)
            a,e = canvas.evaluate("() => [az,el]")
            assert math.isclose(a,azimuth,abs_tol=.001) and math.isclose(e,elevation,abs_tol=.001), key
        print("PASS vertical reversal and unchanged horizontal controls for drag and arrow keys")
        ui.locator("#topView").click()
        assert ui.locator("#model").screenshot() != img
        ui.locator("#iso").click()
        ui.locator("#save").click()
        ui.get_by_text("Download accepted",exact=False).wait_for(timeout=4000)
        assert saved.read_bytes().startswith(b"ISO-10303-21;")
        ui.locator("#file").set_input_files(saved)
        ui.get_by_text("Reopened · 1 solid",exact=False).wait_for(timeout=4000)
        page.screenshot(path=str(OUT/"view.png"))
        page.set_viewport_size({"width":375,"height":800})
        assert ui.locator("body").evaluate("el=>el.scrollWidth <= el.clientWidth")
        assert not errors, errors
        print("PASS simulated host", "Windows server" if server else "UI fixture")
        browser.close()


try:
    check()
finally:
    if server:
        server.close()
