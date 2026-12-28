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


def speedster(top, web):
    # A flat landing on the roof and the two pairs of tyres share one bed plane.
    outline = [(-44, 6), (44, 6), (44, 15), (39, 19), (25, 20), (13, top), (-18, top), (-29, 21), (-44, 19)]
    body = prism(outline, -12, 24).edges("|Y").fillet(2.6).faces("|Y").edges().fillet(2.1)
    # Larger internal roof haunches shorten the unsupported window headers.
    for left, right in [(-21, -3), (0, 18)]:
        window = prism(
            [
                (left, 16),
                (right, 16),
                (right - 1, 20),
                (right - 6 - web * 0.4, top - 3 - web),
                (left + 6 + web * 0.4, top - 3 - web),
                (left + 1, 20),
            ],
            -14,
            28,
        )
        body = body.cut(window.edges("|Y").fillet(1.05))
    for y in (-6.6, 6.6):
        lamp = cq.Workplane("YZ", origin=(42.8, y, 12.6)).circle(2.7).extrude(2.5).edges(">X").fillet(0.7)
        body = body.union(lamp)
    # Smiling recessed grille with a raised lower lip.
    grin = (
        cq.Workplane("YZ", origin=(42.7, 0, 0))
        .moveTo(-4.4, 11.3)
        .threePointArc((0, 10.45), (4.4, 11.3))
        .threePointArc((0, 8.35), (-4.4, 11.3))
        .close()
        .extrude(3)
    )
    body = body.cut(grin)
    for x in (-43.8, 43.8):
        bumper = cq.Workplane("XY").box(3.2, 21, 2.4).edges().fillet(0.92).translate((x, 0, 7.3))
        body = body.union(bumper)
    return body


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
    toy = q.get("style") == "speedster"
    radius = 15 if toy else 13
    top = radius * (1 + math.cos(math.pi / 24))
    web = q.get("reinforcement", 0)
    if toy:
        body = speedster(top, web)
    else:
        body = prism([(-42, 6), (42, 6), (42, 12), (37, 17), (26, TOP), (-32, TOP), (-42, 16)], -12, 24)
        for x in (-9, 8):
            body = body.cut(
                prism(
                    [
                        (x - 6, 14),
                        (x + 6, 14),
                        (x + 6, 18),
                        (x + 2, 22 - web),
                        (x - 2, 22 - web),
                        (x - 6, 18),
                    ],
                    -13,
                    26,
                )
            )
    for x in (-27, 27):
        body = body.cut(cylinder(x, -13, radius, R + gap, 26))
    require(len(body.solids().vals()) == 1, "Detached body feature")
    body = body.val().Solids()[0]
    solids = {"Chassis": body}
    motions = {}
    joints = []
    pairs = []
    for name, x in [("RearAxle", -27), ("FrontAxle", 27)]:
        rotor = prism(polygon(x, radius, R, 8), -14, 28)
        for y in (-20.8, 12.8):
            disc = prism(polygon(x, radius, radius, 24), y, 8)
            if toy:
                # The shallow recess leaves a thick outer tyre and a central hub.
                recess = cylinder(x, y - 1 if y < 0 else y + 6.6, radius, 10.8, 2.4)
                core = cylinder(x, y - 2 if y < 0 else y + 6, radius, 4.2, 5)
                disc = disc.cut(recess.cut(core))
            for i in range(6):
                a = math.pi * i / 3
                disc = disc.cut(cylinder(x + 8 * math.cos(a), y - 1, radius + 8 * math.sin(a), 2.15, 10))
            rotor = rotor.union(disc)
        require(len(rotor.solids().vals()) == 1, "Wheel detached")
        rotor = rotor.val().Solids()[0]
        solids[name] = rotor
        # The complete shaft and tyre sweeps are contained in these cylinders.
        for y, r, w in [(-12.8, R, 25.6), (-20.8, radius, 8), (12.8, radius, 8)]:
            envelope = cylinder(x, y, radius, r, w)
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
        motions[name] = move([0, 1, 0], [x, 0, radius], 360)
        pairs.append(dict(pair=["Chassis", name], method="full swept cylinders", gap=min(0.8, gap)))
    require(solids["RearAxle"].distance(solids["FrontAxle"]) >= 54 - 2 * radius - 1e-5, "Wheels interfere")
    pairs.append(
        dict(pair=["RearAxle", "FrontAxle"], method="separate rotation envelopes", gap=54 - 2 * radius)
    )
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
    top = tri["Chassis"][:, :, 2].max()
    # Rotate the complete set once. Never independently centre or pack a rotor.
    all_parts = np.concatenate(list(tri.values())) * [1, -1, -1] + [0, 0, top]
    for part in tri.values():
        require(abs(part[:, :, 2].max() - top) < 1.0e-4, "Floating print shell")
    xyz = np.ptp(all_parts, axis=(0, 1))
    require(np.all(xyz + [10, 10, 0] <= bed), "The complete car must fit on one plate")
    name = "Rover"
    group = printable(name, all_parts, False)
    layout = [(name, bed[0] / 2, bed[1] / 2)]
    write_plate("Plates/Print-in-place.3mf", layout, {name: group})
    return [layout]
