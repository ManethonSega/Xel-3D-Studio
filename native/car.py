"""Roof-down print-in-place rover. A fixed wheel pair and shaft form each captive rotor."""

import math
from pathlib import Path
import numpy as np
import cadquery as cq
from mechanics import move, overlap, require
from manufacture import printable, write_plate

TOP = 13 + 13 * math.cos(math.pi / 24)
R = 3.25
STEPS = [
    "Use the single assembled 3MF or combined STL, roof down. Keep the three shells together at 100%.",
    "Inspect the 25.6 mm axle bridges in your slicer. Keep support and brim out of wheel and bearing gaps.",
    "Let the part cool. Check both axles for free rotation before testing on a flat surface. Do not force a fused axle.",
    "Prototype only. No toy safety, retention under impact or child-use qualification.",
]


def prism(points, y, width):
    return cq.Workplane("XZ", origin=(0, y, 0)).polyline(points).close().extrude(-width)


def polygon(x, z, r, n):
    return [
        (x + r * math.cos((2 * i + 1) * math.pi / n), z + r * math.sin((2 * i + 1) * math.pi / n))
        for i in range(n)
    ]


def cylinder(x, y, z, r, length):
    return cq.Solid.makeCylinder(r, length, (x, y, z), (0, 1, 0))


def design(q, auto):
    tol = q["tolerance"]
    gap = q["clearance"]
    require(type(gap) in (float, int) and 0.0 <= gap <= 1, "Invalid radial gap")
    fixes = []
    if gap < 2 * tol + 0.25:
        require(auto and tol <= 0.2, "Insufficient print clearance")
        fixes.append(
            dict(
                field="clearance",
                before=gap,
                after=0.7,
                reason="Increase radial allowance",
                measurement=gap - 2 * tol,
            )
        )
        q["clearance"] = gap = 0.7
    require(0.8 > 2 * tol, "No lateral play")
    body = prism([(-42, 6), (42, 6), (42, 12), (37, 17), (26, TOP), (-32, TOP), (-42, 16)], -12, 24)
    for x in (-9, 8):
        body = body.cut(
            prism([(x - 6, 14), (x + 6, 14), (x + 6, 18), (x + 2, 22), (x - 2, 22), (x - 6, 18)], -13, 26)
        )
    for x in (-27, 27):
        body = body.cut(cylinder(x, -13, 13, R + gap, 26))
    body = body.val().Solids()[0]
    solids = {"Chassis": body}
    motions = {}
    joints = []
    pairs = []
    for name, x in [("RearAxle", -27), ("FrontAxle", 27)]:
        rotor = prism(polygon(x, 13, R, 8), -14, 28)
        for y in (-20.8, 12.8):
            disc = prism(polygon(x, 13, 13, 24), y, 8)
            for i in range(6):
                a = math.pi * i / 3
                disc = disc.cut(cylinder(x + 8 * math.cos(a), y - 1, 13 + 8 * math.sin(a), 2.15, 10))
            rotor = rotor.union(disc)
        require(len(rotor.solids().vals()) == 1, "Wheel detached")
        rotor = rotor.val().Solids()[0]
        solids[name] = rotor
        # The complete shaft and tyre sweeps are contained in these cylinders.
        for y, r, w in [(-12.8, R, 25.6), (-20.8, 13, 8), (12.8, 13, 8)]:
            envelope = cylinder(x, y, 13, r, w)
            require(
                overlap(body, envelope) < 1.0e-5 and body.distance(envelope) + 1.0e-5 >= min(gap, 0.8),
                "Wheel sweep blocked",
            )
        require(
            overlap(body, rotor.translate((0, 1.2, 0))) > 1
            and overlap(body, rotor.translate((0, -1.2, 0))) > 1,
            "Axle can escape",
        )
        joints.append(dict(kind="revolute", parts=["Chassis", name], clearance=gap, axialPlay=1.6))
        motions[name] = move([0, 1, 0], [x, 0, 13], 360)
        pairs.append(dict(pair=["Chassis", name], method="full swept cylinders", gap=min(0.8, gap)))
    require(54 > 26 and solids["RearAxle"].distance(solids["FrontAxle"]) > 27, "Wheels interfere")
    pairs.append(dict(pair=["RearAxle", "FrontAxle"], method="separate rotation envelopes", gap=28))
    return solids, dict(
        motions=motions,
        joints=joints,
        pairs=pairs,
        sequence=STEPS,
        corrections=fixes,
        mates=[dict(kind="captive axle", parts=j["parts"]) for j in joints],
        radialMin=gap,
        axialGap=0.8,
        bridge=25.6,
        rotation=360,
        printInPlace=True,
        driver=dict(label="Wheel rotation", unit="°", span=360, initial=0, seconds=4, loop=True),
    )


def plate(tri, bed):
    # Rotate the complete set once. Never independently centre or pack a rotor.
    all_parts = np.concatenate(list(tri.values())) * [1, -1, -1] + [0, 0, TOP]
    for part in tri.values():
        require(abs(part[:, :, 2].max() - TOP) < 1.0e-4, "Floating print shell")
    xyz = np.ptp(all_parts, axis=(0, 1))
    require(np.all(xyz + [10, 10, 0] <= bed), "The complete car must fit on one plate")
    name = "Rover"
    group = printable(name, all_parts, False)
    layout = [(name, bed[0] / 2, bed[1] / 2)]
    write_plate("Plates/Print-in-place.3mf", layout, {name: group})
    return [layout]
