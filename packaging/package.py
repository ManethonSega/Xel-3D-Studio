"""Build the standalone distribution from the same validated plugin files."""
import json
import os
from pathlib import Path
import shutil
import sys
import tarfile
import tempfile
import zipfile

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/"tests"))
from workflow import OUT, package

def bundle():
    with tempfile.TemporaryDirectory() as d:
        folder = Path(d)/"Xel"
        with zipfile.ZipFile(package()) as z:
            z.extractall(folder)
        shutil.copyfile(HERE/"connect.py",folder/"connect.py")
        if os.name == "nt":
            (folder/"Start Xel.cmd").write_bytes(b'@echo off\r\n"%~dp0xel.exe" web\r\nif errorlevel 1 pause\r\n')
            return Path(shutil.make_archive(str(OUT/"Xel-Windows-x64"),"zip",d,"Xel"))
        (folder/"xel.exe").unlink()
        shutil.copy2(OUT/"xel-test", folder/"xel")
        for name in ("surface","install.py"):
            shutil.copyfile(HERE/name,folder/name)
        manifest=folder/"mcp.json"
        m=json.loads(manifest.read_text())
        m["mcpServers"]["xel-3d-studio"]["command"]="./xel"
        manifest.write_text(json.dumps(m,indent=2)+"\n")
        meta=folder/"plugin.json"
        meta.write_text(meta.read_text().replace("in ChatGPT on Windows","on Linux"))
        target=OUT/"Xel-Linux-x64.tar.gz"
        with tarfile.open(target,"w:gz") as t:
            t.add(folder,arcname="Xel")
        return target

if __name__=="__main__":
    print(bundle())
