"""Install Xel's Linux engines under the current user, without changing system libraries."""
import fcntl
import hashlib
import os
from pathlib import Path
import platform
import shutil
import subprocess
import sys
import tarfile
import tempfile
import urllib.request
import venv

ROOT = Path(os.environ.get("XEL_ENGINE_DIR", Path.home()/".local/share/xel-3d-studio/engines-32"))
GITHUB = "https://github.com/"
PACKAGES = [
    ("parcad", GITHUB+"ierehon1905/parcad/releases/download/v0.0.95/parcad-cli-x86_64-unknown-linux-gnu.tar.gz",
     "355561639391a19c12451da64d2e54207fc243d96051f615c8afb3b9b3c252e2"),
    ("squashfs-root", GITHUB+"prusa3d/PrusaSlicer/releases/download/version_2.8.1/PrusaSlicer-2.8.1%2Blinux-x64-newer-distros-GTK3-202409181416.AppImage",
     "565f2f4bd4dbb05904a459d54db1916b6932124709c1d17b5aacfe9f5f2f1b03"),
    ("blender-4.5.18-linux-x64", "https://download.blender.org/release/Blender4.5/blender-4.5.18-linux-x64.tar.xz",
     "1109ac2261edee8d1074283ddefc6f150a7590e1d6c73ac00144ce64cc81ffad"),
    ("surfacecraft-0.4.0-linux-x86_64", GITHUB+"d0pawlus/SurfaceCraft/releases/download/v0.4.0/surfacecraft-0.4.0-linux-x86_64.tar.gz",
     "4df088976cc0d4efcae6f144e04b281e449432161708cd4bc5e98509da040d97"),
    ("runtime", "https://deb.debian.org/debian/pool/main/g/glibc/libc6_2.44-7_amd64.deb",
     "cc840db481ca03b3f9f124e099248c39ffc77355b81fffc194f9a8333badc0a0")
]

def run(*args, **kw):
    subprocess.run(args, check=True, **kw)

def unpack(name, url, expected):
    print("Installing", name, flush=True)
    with tempfile.TemporaryDirectory(dir=ROOT) as folder:
        stage = Path(folder)
        archive = stage/"download"
        try:
            urllib.request.urlretrieve(url, archive)
        except OSError:
            if name != "runtime":
                raise
            urllib.request.urlretrieve("https://snapshot.debian.org/file/a4073da1021b237291f91513e2ad724626cc6859", archive)
        with archive.open("rb") as f:
            if hashlib.file_digest(f, "sha256").hexdigest() != expected:
                raise ValueError(f"{name} download failed SHA-256 verification")
        if name == "squashfs-root":
            archive.chmod(0o700)
            run(archive, "--appimage-extract", cwd=stage, stdout=subprocess.DEVNULL)
        elif name == "runtime":
            # The upstream SurfaceCraft CLI needs glibc >= 2.43. Only its wrapper uses this loader.
            run("dpkg-deb", "-x", archive, stage/name)
        else:
            with tarfile.open(archive) as f:
                f.extractall(stage, filter="data")
        new = stage/name
        if name == "parcad":
            new, = [p.parent for p in stage.rglob("parcad") if p.is_file()]
            if new == stage:
                raise ValueError("Unexpected ParCAD layout")
        if not new.is_dir():
            raise ValueError(f"Unexpected {name} layout")
        if (ROOT/name).exists():
            (ROOT/name).rename(stage/"old")
        new.rename(ROOT/name)

def install():
    if sys.version_info[:2] != (3,12) or sys.platform != "linux" or platform.machine() != "x86_64":
        sys.exit("Use Python 3.12 on Linux x86-64.")
    if not ROOT.is_absolute():
        sys.exit("XEL_ENGINE_DIR must be absolute")
    ROOT.mkdir(mode=0o700, parents=True, exist_ok=True)
    with (ROOT/".install.lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        venv.create(ROOT/"py", with_pip=True, symlinks=True)
        py = ROOT/"py/bin/python"
        pip = [py, "-I", "-m", "pip", "install", "--only-binary=:all:", "--no-cache-dir"]
        run(*pip, "cadquery==2.7.0", "cadquery-ocp==7.8.1.1.post1", "numpy==2.3.5",
            "scikit-fem==12.0.2", "scipy==1.17.0", "shapely==2.1.2", "python-fcl==0.7.0.11",
            "opencv-python-headless==4.13.0.92", "scikit-image==0.26.0", "ezdxf==1.4.5", "pillow")
        run(*pip, "--no-deps", "--upgrade", "--target", ROOT/"recognition",
            "quiddity==0.7.7", "mesh2cad==0.44.0", "rtree==1.4.1", "trimesh==5.2.6")
        for package in PACKAGES:
            unpack(*package)
        shutil.copyfile(Path(__file__).with_name("surface"), ROOT/"surface")
        (ROOT/"surface").chmod(0o700)
        run(ROOT/"surface", "describe", "scan.to_solid", stdout=subprocess.DEVNULL)
        run(ROOT/"parcad/parcad", "--version")
        run(py, "-I", "-c", "import sys; sys.path.insert(0,sys.argv[1]); import cadquery, cv2, fcl, skfem, quiddity, mesh2cad.cli", ROOT/"recognition")
    print("Installed in", ROOT, "Start with ./xel web")

if __name__ == "__main__":
    install()
