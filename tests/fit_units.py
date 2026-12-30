"""Run with Xel's installed Python on Windows, or the development CAD environment."""

from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "native"))
sys.argv.append("unused")
import numpy as np
from itertools import product
import artfit, surfaces


def refuses(f):
    try:
        f()
    except ValueError:
        return
    raise AssertionError("Expected refusal")


xyz = np.array(list(product([-2, 2], repeat=3)), float)
uv = 150 * xyz[:, :2] / (xyz[:, 2:] + 10) + 100
data = dict(xyz=xyz, pixels=uv, focalPx=150)
cal = artfit.calibrate(dict(camera=data), (200, 200))
assert cal["rmsPx"] < 0.001
assert np.max(abs(artfit.project(xyz[None], cal)[0, :, :2] + 100 - uv)) < 1e-4
uv[0, 0] += 45
refuses(lambda: artfit.calibrate(dict(camera=data), (200, 200)))
controls = np.array([[0, 0, z, 12, 11, 0] for z in range(0, 35, 5)], float)
samples = surfaces.sections(controls, "bezierC2")
assert np.allclose(samples[:, 2], np.linspace(0, 30, 13))
controls[5, 3] += 1
refuses(lambda: surfaces.sections(controls, "bezierC2"))
op = dict(
    type="skin",
    sections=controls.tolist(),
    curve="bspline",
    frame="XY",
    walls=[1.6, 1.8, 2, 2.4, 2, 1.6, 1.5],
)
shell = surfaces.skin(op, {})
for h in (0.45, -0.4):
    variant = surfaces.skin(
        dict(
            op,
            cage=[[1, 3, 2, 0.8, 0.2]],
            relief=[dict(height=h, width=0.24, repeat=4, turns=0.12)],
        ),
        {},
    )
    assert variant.isValid() and (variant.Volume() - shell.Volume()) * h > 0
refuses(
    lambda: surfaces.skin(dict(op, relief=[dict(height=-4, width=0.22, repeat=6)]), {})
)
print(
    "PASS calibrated projection, bad correspondences, C2 joins, B-spline shell, cage, relief and engraving"
)
