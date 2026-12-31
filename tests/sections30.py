from pathlib import Path
import numpy as np
from zipfile import ZipFile
from io import BytesIO
import json, tempfile
import cadquery as cq
import sys

CASES = {
    "Coast": ("Canopy", 127.6),
    "Lamp": ("Shade", 101.0),
    "Iris": ("Vessel", -87.9),
    "Clock": ("Dial", -4.9),
    "Driver": ("Grip", 59.0),
}


def measure(p, name):
    part, z = CASES[name]
    a = ZipFile(p)
    if "Envelope.json" not in a.namelist():
        a = ZipFile(
            BytesIO(a.read(next(k for k in a.namelist() if k.endswith(".zip"))))
        )
    with tempfile.TemporaryDirectory() as work:
        file = a.extract("STEP/" + part + ".step", work)
        obj = cq.importers.importStep(file)
        wires = obj.section(z).val().Wires()
        pts = [
            np.array([v.toTuple()[:2] for v in w.positions(np.arange(512) / 512)])
            for w in wires
        ]
        if name == "Lamp":
            left = min(pts, key=lambda p: p[:, 0].mean())
            # Minor section extent via projection on the short principal axis.
            vals, vec = np.linalg.eigh(np.cov(left.T))
            return np.ptp(left @ vec[:, 0])
        body = max(pts, key=lambda p: np.ptp(p[:, 0]))
        if name == "Coast":
            return np.ptp(body[:, 1])
        radial = np.linalg.norm(body, axis=1)
        if name == "Driver":
            return np.percentile(radial, 97) - np.percentile(radial, 3)
        if name == "Iris":
            return np.ptp(body[:, 0])
        if name == "Clock":
            return np.percentile(radial[body[:, 0] < -50], 50) - 74


if __name__ == "__main__":
    for p in sys.argv[1:]:
        name = Path(p).stem.replace("Run30-", "").split("-")[0]
        print(Path(p).stem, measure(p, name), flush=True)
