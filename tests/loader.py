"""Verify the ZIP with Codex plugin discovery. No account, thread or model request."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import zipfile

OUT = Path(__file__).resolve().parents[1] / "build"
NAME = "xel-3d-studio"


def inspect_install(codex, cwd, env):
    manifest = cwd / "market/.agents/plugins/marketplace.json"
    manifest.parent.mkdir(parents=True)
    manifest.write_text(json.dumps({
        "name":"xel-lab", "interface":{"displayName":"Xel local checks"},
        "plugins":[{"name":NAME, "source":{"source":"local","path":"./plugin"},
                    "policy":{"installation":"AVAILABLE","authentication":"ON_INSTALL"},
                    "category":"Productivity"}]}),encoding="utf-8")
    def cli(*args):
        subprocess.run([codex,"plugin",*args],cwd=cwd,env=env,check=True,timeout=45)
    cli("marketplace","add",str(cwd/"market"))
    cli("add", NAME+"@xel-lab")
    server = subprocess.Popen([codex,"app-server"],cwd=cwd,env=env,stdin=subprocess.PIPE,
                              stdout=subprocess.PIPE,text=True,encoding="utf-8")
    def rpc(i,method,params):
        server.stdin.write(json.dumps({"id":i,"method":method,"params":params})+"\n")
        server.stdin.flush()
        for line in server.stdout:
            response=json.loads(line)
            if response.get("id")==i:
                assert "error" not in response, response
                return response["result"]
        raise RuntimeError("App server closed during "+method)
    try:
        rpc(1,"initialize",{"clientInfo":{"name":"xel_test","title":"Xel","version":"1.0.0"},
                            "capabilities":{"experimentalApi":True}})
        server.stdin.write('{"method":"initialized"}\n')
        rpc(2,"plugin/read",{"pluginName":NAME,"marketplacePath":str(manifest)})
        inventory=rpc(3,"mcpServerStatus/list",{})["data"]
        return next((row for row in inventory if row["name"]==NAME),None)
    finally:
        server.stdin.close()
        try:
            server.wait(timeout=5)
        except subprocess.TimeoutExpired:
            server.kill()
            server.wait()


def check(codex, broken):
    # Codex may still hold a file handle in its private test home on Windows.
    with tempfile.TemporaryDirectory(prefix="Xel loader ",ignore_cleanup_errors=True) as temp:
        cwd=Path(temp).resolve()
        home=cwd/"home"
        (home/".codex").mkdir(parents=True)
        env={k:v for k,v in os.environ.items() if not k.startswith(("CODEX_","OPENAI_"))}
        env.update(HOME=str(home),USERPROFILE=str(home),CODEX_HOME=str(home/".codex"),
                   XDG_CONFIG_HOME=str(home/".config"))
        plugin=cwd/"market/plugin"
        with zipfile.ZipFile(OUT/"xel-3d-studio.zip") as z:
            z.extractall(plugin)
        if os.name!="nt":
            shutil.copy2(OUT/"xel-test",plugin/"xel.exe")
        if broken:
            path=plugin/"mcp.json"
            path.write_text(path.read_text().replace("./xel.exe","${PLUGIN_ROOT}/xel.exe"))
        found=inspect_install(codex,cwd,env)
        if broken:
            print("Old command registered:",bool(found),flush=True)
            return
        assert found, "Xel is missing from the app-server tool list"
        tools=found["tools"]
        assert not found.get("toolsError"), found.get("toolsError")
        assert {"show_plate","plate_job","plate_file","reopen_plate","save_revision","open_revision","project_list","design_model","design_asset","cad_part","cad_setup","open_studio","assembly","structural","improve"} <= set(tools)
        meta=tools["open_studio"]["_meta"]
        assert {e["type"] for e in meta["openai/ui"]["entrypoints"]}=={"global","thread"}
        assert any(r["uri"]==meta["ui"]["resourceUri"] and r["mimeType"]=="text/html;profile=mcp-app"
                   for r in found["resources"])
        print("PASS Codex loaded",sorted(tools),meta["ui"]["resourceUri"],flush=True)


if __name__=="__main__":
    codex=sys.argv[1] if len(sys.argv)>1 else shutil.which("codex")
    check(codex,True)
    check(codex,False)
