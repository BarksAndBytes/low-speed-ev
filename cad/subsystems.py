#!/usr/bin/env python3
"""Space model of every subsystem: position, size, weight. Inches, pounds.

Bought parts are envelopes (boxes and cylinders), not exact copies. Measure
the real part before making brackets. Run: python3 cad/subsystems.py
"""
import json
import math
import sys
from pathlib import Path

import numpy as np

import frame as F

ROOT = Path(__file__).resolve().parent.parent
PULL = 0
WB, YW, R = F.WHEELBASE, F.TRACK / 2, F.TIRE_D / 2
# front suspension hard points, left side
LOW_IN, LOW_OUT = (10.7, 6.8), (16.6, 6.8)      # (y, z) lower arm inner, outer
UP_IN, UP_OUT = (10.7, 14.2), (16.6, 14.2)
SHOCK_LOW, SHOCK_UP = (14.4, 7.6), (11.8, 20.9)
# steering hard points
RACK_X, RACK_Z, RACK_Y = 77.8, 11.0, 10.7
ARM_BACK, ARM_IN = 5.2, 1.08                    # tie rod end behind and inboard of the kingpin

GROUPS = [
    # id, name, color
    ("frame", "Frame and rollover", (.62, .64, .67)),
    ("body", "Body panels", (.42, .50, .57)),
    ("glass", "Glass, wiper, doors", (.45, .65, .78)),
    ("fsusp", "Front suspension", (.10, .60, .58)),
    ("rsusp", "Rear axle and springs", (.48, .32, .68)),
    ("steer", "Steering", (.93, .74, .12)),
    ("brake", "Brakes", (.82, .13, .14)),
    ("wheel", "Wheels and tires", (.16, .16, .17)),
    ("motor", "Motor and controller", (.13, .38, .80)),
    ("batt", "Battery", (.48, .70, .12)),
    ("power", "36 V power", (.95, .48, .08)),
    ("aux", "12 V, lights, horn", (.96, .88, .50)),
    ("ctrl", "Pedals and instruments", (.86, .35, .60)),
    ("seat", "Seats and belts", (.27, .27, .31)),
    ("alert", "Camera and alert sounder", (.10, .75, .88)),
    ("heat", "Heat and defrost", (.70, .45, .30)),
]
COLOR = {g: c for g, _, c in GROUPS}
PARTS = []      # (group, name, mass, center, [(T, N, color)])


def part(g, name, mass, *meshes, color=None, at=None):
    ms = [(T, N, color or COLOR[g]) for T, N in meshes]
    P = np.concatenate([T.reshape(-1, 3) for T, _, _ in ms])
    PARTS.append((g, name, mass, np.array(at, float) if at else (P.min(0) + P.max(0)) / 2, ms))


def rod(d, *pts, r=None):
    pts = [np.array(p, float) for p in pts]
    path = F.fillet(pts, r) if r and len(pts) > 2 else pts
    if len(path) > 2 and not r:
        out = [rod(d, a, b) for a, b in zip(path, path[1:])]
        return np.concatenate([o[0] for o in out]), np.concatenate([o[1] for o in out])
    return F.sweep(path, "round", d, d / 2 - .02)


def box(c, s):
    c, s = np.array(c, float), np.array(s, float)
    return F.box(c - s / 2, c + s / 2)


def cyl(c, ax, d, L):
    a = np.array(ax, float)
    a /= np.linalg.norm(a)
    c = np.array(c, float)
    return rod(d, c - a * L / 2, c + a * L / 2)


def ring(c, normal, d, t):
    n = np.array(normal, float)
    n /= np.linalg.norm(n)
    u = np.cross(n, (0, 1, 0))
    u /= np.linalg.norm(u)
    v = np.cross(n, u)
    a = np.linspace(0, 2 * np.pi, 41)
    return F.sweep([np.array(c) + d / 2 * (math.cos(t_) * u + math.sin(t_) * v) for t_ in a], "round", t, t / 2 - .02)


def build():
    PARTS.clear()
    F.MEMBERS.clear()
    F.build()
    for name, stock, pts, rad in F.MEMBERS:
        shape, size, wall = F.STOCK[stock]
        path = F.fillet(pts, rad) if len(pts) > 2 else pts
        A = size**2 - (size - 2 * wall) ** 2
        A *= math.pi / 4 if shape == "round" else 1
        L = F.length(path)
        c = sum((np.array(a) + b) / 2 * np.linalg.norm(b - a) for a, b in zip(path, path[1:])) / L
        PARTS.append(("frame", name, L * A * .2836, c, [(*F.sweep(path, shape, size, wall), COLOR["frame"])]))
    part("frame", "Brackets, gussets, floor sheet", 45, F.box((14, -22.4, 7.05), (66, 22.4, 7.12)), color=(.52, .54, .57))

    for s, side in ((1, "L"), (-1, "R")):
        Y = lambda y: s * y
        # ---- front suspension
        for nm, (yi, zi), (yo, zo) in (("Lower arm", LOW_IN, LOW_OUT), ("Upper arm", UP_IN, UP_OUT)):
            x0 = 5 if nm[0] == "L" else 4
            part("fsusp", f"{nm} {side}", 2.4, rod(1, (WB - x0, Y(yi), zi), (WB, Y(yo), zo)), rod(1, (WB + x0, Y(yi), zi), (WB, Y(yo), zo)),
                 cyl((WB - x0, Y(yi), zi), (1, 0, 0), 1.3, 1.4), cyl((WB + x0, Y(yi), zi), (1, 0, 0), 1.3, 1.4), cyl((WB, Y(yo), zo), (0, 0, 1), 1.4, 1.1))
        part("fsusp", f"Knuckle carrier and spindle {side}", 9, box((WB, Y(16.7), 10.5), (1.6, 1.0, 8.4)), cyl((WB, Y(19.2), R), (0, 1, 0), 1.2, 5))
        lo, up = (F.X_SHOCK, Y(SHOCK_LOW[0]), SHOCK_LOW[1]), (F.X_SHOCK, Y(SHOCK_UP[0]), SHOCK_UP[1])
        d = np.array(up) - lo
        part("fsusp", f"Coilover {side}", 5, rod(2.2, np.array(lo) + d * .18, np.array(lo) + d * .85), rod(.7, lo, up))
        part("fsusp", f"Shock tower plate {side}", 1.5, box((F.X_SHOCK + 1.35, Y(11.2), 20.4), (.25, 3.6, 3)), cyl((F.X_SHOCK + .6, Y(11.8), 20.9), (1, 0, 0), .6, 2))
        # ---- steering
        part("steer", f"Tie rod {side}", 1, rod(.55, (RACK_X, Y(RACK_Y), RACK_Z), (WB - ARM_BACK, Y(LOW_OUT[0] - ARM_IN), RACK_Z)))
        part("steer", f"Steering arm {side}", 1.2, rod(.9, (WB - ARM_BACK, Y(LOW_OUT[0] - ARM_IN), RACK_Z), (WB, Y(16.7), RACK_Z)))
        # ---- brakes
        part("brake", f"Front hub and disc {side}", 9, cyl((WB, Y(18.3), R), (0, 1, 0), 7.4, .25), cyl((WB, Y(20), R), (0, 1, 0), 5, 2.4))
        part("brake", f"Front caliper {side}", 3, box((WB - 3.1, Y(18.2), R + 1.6), (2, 1.8, 3)), color=(.95, .3, .2))
        part("brake", f"Rear drum {side}", 6, cyl((0, Y(16.4), R), (0, 1, 0), 6.6, 2.4))
        part("brake", f"Front brake line {side}", .4, rod(.25, (64, 11.5, 22.6), (69, 6, 20), (76, Y(6.6), 13), (WB - 3.6, Y(17), R + 3), r=1.2))
        part("brake", f"Rear parking cable {side}", 1, rod(.3, (36, 3.8, 17), (28, 3.8, 9), (20, 3.4, 8), (15.5, Y(11), 7.7), (8, Y(12.6), 8), (1, Y(15), 9.4), r=1.5))
        # ---- wheels
        for x, w in ((0, "rear"), (WB, "front")):
            HW, c = F.TIRE_W / 2, (x, Y(YW), R)
            part("wheel", f"Tire {w} {side}", 14, F.lathe(c, [(5.1, -HW), (R - .9, -HW), (R, -HW + 1), (R, HW - 1), (R - .9, HW), (5.1, HW)]))
            part("wheel", f"Wheel {w} {side}", 11, F.lathe(c, [(2, s * 1.2), (4.4, s * .6), (5.1, s * 3.2)]), F.lathe(c, [(5.1, -3.4), (5.1, 3.4)]), color=(.62, .64, .67))
        # ---- rear springs
        part("rsusp", f"Leaf spring {side}", 9, *[F.sweep([np.array((x, Y(13), z - .28 * k)) for x, z in ((11 - 2.6 * k, 13.3 - .28 * k), (5, 12.35), (0, 12.0), (-6, 12.6), (-12.6 + 3 * k, 14.1 - .3 * k))], "square", .27, .12) for k in range(3)])
        part("rsusp", f"Shackle and mounts {side}", 2.5, rod(.7, (-12.6, Y(13), 14.1), (-13.4, Y(13), 17.6)), cyl((11, Y(13), 13.3), (0, 1, 0), 1.4, 2), box((0, Y(13), 12.1), (3, 2.2, .4)))
        lo, up = np.array((-1.6, Y(10.5), 11)), np.array((1.8, Y(10.5), 24.4))
        part("rsusp", f"Rear shock {side}", 3, rod(1.8, lo + (up - lo) * .1, lo + (up - lo) * .55), rod(.6, lo, up))
        # ---- seats
        T, N = F.seat(Y(13))
        part("seat", f"Seat {side}", 18, (T, N))
        belt = [(10.6, Y(13), 32.6), (16.5, Y(12), 33), (20.5, Y(9.5), 26), (29.5, Y(5.2), 13.5), (29, Y(4.6), 8)]
        lap = [(29.5, Y(5.2), 13.5), (33.5, Y(13), 16), (29.5, Y(21), 13.5), (27, Y(21.8), 7.5)]
        part("seat", f"3-point belt {side}", 3, rod(.5, *belt, r=1.5), rod(.5, *lap, r=2), color=(.92, .42, .12))
        # ---- lights
        part("aux", f"Headlamp 4x6 {side}", 1.6, box((83.3, Y(20.3), 27), (3, 6.4, 4.2)), color=(.98, .97, .85))
        part("aux", f"Front signal {side}", .4, box((102.6, Y(9.5), 12.2), (.8, 5, 1)), color=(1, .6, .1))
        part("aux", f"Tail, brake, signal lamp {side}", .8, box((-23.6, Y(12.5), 30.4), (.8, 7, 1.8)), color=(.9, .1, .1))
        part("aux", f"Side reflector {side}", .1, box((-10, Y(21.2), 26), (3, .3, 1)), color=(.9, .1, .1))
        part("ctrl", f"Mirror {side}", 1, box((58, Y(27.5), 33), (1.4, 5, 3)), rod(.5, (58, Y(25.4), 33), (60, Y(23), 31.5)))
        part("heat", f"Defrost outlet {side}", .5, box((66, Y(10), 30.4), (1.4, 12, .8)))

    # ---- steering, center
    part("steer", "Rack", 7, cyl((RACK_X, 0, RACK_Z), (0, 1, 0), .9, 2 * RACK_Y), cyl((RACK_X, 1.5, RACK_Z), (0, 1, 0), 1.9, 13))
    part("steer", "Column and two joints", 5, rod(.8, (46, 13, 25.2), (57, 13, 20.9), (70.5, 4.6, 13), (RACK_X, 4, 11.4)),
         *[cyl(c, (1, 0, 0), 1.5, 1.8) for c in ((57, 13, 20.9), (70.5, 4.6, 13))])
    part("steer", "Steering wheel", 3, ring((45, 13, 25.6), (1, 0, -.387), 12, 1.0), *[rod(.6, (45, 13, 25.6), (45 + dx, 13 + dy, 25.6 + dz)) for dx, dy, dz in ((0, 5.8, 0), (0, -5.8, 0), (-2.1, 0, -5.4))])
    # ---- brakes, center
    part("brake", "Twin master cylinders", 4, cyl((61.6, 13, 22.2), (1, 0, 0), 1.6, 4.6), cyl((61.6, 11, 22.2), (1, 0, 0), 1.6, 4.6))
    part("brake", "Parking brake lever", 2.5, rod(.9, (36, 3.9, 18.4), (30, 3.9, 22.4), (27, 3.9, 23.5)), box((36, 3.2, 18.6), (3, 1.6, .8)))
    # ---- rear axle
    part("rsusp", "Axle and differential", 62, cyl((0, 0, R), (0, 1, 0), 2.4, 30.5), box((0, 1.5, R), (8.5, 4.5, 8)), box((5, 1.5, 11.2), (6, 4.2, 6.5)))
    # ---- drive
    part("motor", "36 V series motor", 60, cyl((6.4, -5.6, 11.6), (0, 1, 0), 6.7, 10.8))
    part("motor", "Controller", 8, box((40, 0, 12.4), (7, 3, 8)))
    part("motor", "Forward/reverse contactors", 4, box((47.5, 0, 10.4), (5, 3, 6)))
    part("motor", "Motor cables, 1/0", 3, rod(.7, (44, 1, 16), (31, 1, 9.5), (18, 1, 9.5), (11, 0, 15.5), (6.4, -1, 15.6), r=3))
    # ---- battery
    # rear bay: steel box, open at the back under the hatch; packs slide rearward off their docks
    for lay in range(2):
        for i in range(4):
            out = PULL if lay * 4 + i == 0 else 0
            x, y, z = -9.6 - out, -7.5 + 5 * i, 23.05 + 5 * lay
            part("batt", f"Pack {lay * 4 + i + 1}", 6.5, box((x, y, z), (7.6, 4.45, 3.9)), color=(.72, .85, .10) if (i + lay) % 2 else (.60, .76, .10))
            part("batt", f"Dock {lay * 4 + i + 1}", .5, box((-9.6, y, z + 2.35), (7, 4.2, .8)), color=(.25, .35, .2))
    wall = lambda c, s: box(c, s)
    part("batt", "Bay box, 16 ga steel, rear hatch, lock", 22, wall((-9.75, 0, 21.0), (10.5, 23.2, .2)), wall((-9.75, 0, 31.6), (10.5, 23.2, .2)),
         wall((-9.75, 11.6, 26.3), (10.5, .2, 10.6)), wall((-9.75, -11.6, 26.3), (10.5, .2, 10.6)), wall((-4.5, 0, 26.3), (.2, 23.2, 10.6)), color=(.40, .44, .40))
    part("batt", "Diode board and pack fuses", 3, box((-9.75, 0, 32.2), (8, 14, .8)), color=(.25, .35, .2))
    # ---- power
    part("power", "Disconnect switch", 1.2, box((27.6, 0, 15), (1.6, 4, 4)), cyl((26.2, 0, 15), (1, 0, 0), 2, 1.4))
    part("power", "Main fuse", .8, box((-9.75, 9.6, 33.0), (2.2, 3.6, 1.4)))
    part("power", "Main contactor", 2, box((52.5, 0, 9.6), (3.4, 3.4, 3.4)))
    part("power", "36 to 12 V converter", 2.5, box((58, 0, 9.6), (6, 2.4, 4.5)))
    for y in (.8, -.8):
        part("power", "Main cable", 3, rod(.6, (28, y, 9.5), (18, y, 9.5), (12, y, 17.4), (2, y, 20.4), (-4.4, y, 21.5), r=2))
    # ---- 12 V
    part("aux", "12 V battery", 13, box((32.6, 0, 10.3), (6.5, 4.5, 6)), color=(.3, .3, .33))
    part("aux", "Fuse and relay box", 2, box((64.6, -15.6, 22), (2.4, 7, 5)))
    part("aux", "Horn", 1, cyl((97, 5, 14), (1, 0, 0), 3.4, 2))
    part("aux", "Wiring harness", 12, rod(.5, (65, -14, 21), (62, -21.5, 9), (14, -21.5, 8.6), (12, -12.4, 17), (-18, -12.4, 24), r=3), rod(.35, (65, -15, 24), (68, -18, 28), (80, -20, 26), (98, -10, 15), r=2))
    # ---- controls
    part("ctrl", "Brake pedal", 3, rod(.7, (65, 12, 23.5), (64.4, 12, 14), (63.5, 12, 10)), box((62.9, 12, 9.6), (.5, 2.6, 2.4)))
    part("ctrl", "Accelerator pedal", 1.5, box((63.8, 17.5, 10), (.6, 2.2, 5)))
    part("ctrl", "Speedometer and battery meter", 1.5, box((60.5, 13, 30.6), (1.6, 6, 3)))
    part("ctrl", "Key, direction, light and signal switches", 1.5, box((63.5, 4, 27.6), (1.4, 7, 2)))
    part("ctrl", "Interior mirror", .6, box((41, 0, 42.6), (.8, 7, 2)))
    # ---- alert
    part("alert", "Backup camera", .4, box((-24, 0, 27.6), (1.6, 1.6, 1.4)))
    part("alert", "Backup screen", 1, box((60, -3.5, 31), (.8, 6, 3.4)))
    part("alert", "Pedestrian alert sounder", 1.2, cyl((96, -5, 14), (1, 0, 0), 4, 2.2))
    # ---- heat
    part("heat", "Heater and fan box", 7, box((66.5, -3, 23.2), (5, 9, 5)))
    part("heat", "Defrost duct", 1.5, rod(1.8, (66.5, -3, 25.6), (66, -8, 29.6), (66, -12, 29.9), r=1.5), rod(1.8, (66.5, -3, 25.6), (66, 4, 29.6), (66, 12, 29.9), r=1.5))
    # ---- glass and doors
    solid, glass = F.body()
    part("glass", "Laminated windshield", 24, (glass[1][0], glass[1][1]))
    side = [g for i, g in enumerate(glass) if i != 1]
    part("glass", "Rear and side windows, polycarbonate", 12, *[(T, N) for T, N, _ in side], at=(18, 0, 38))
    part("glass", "Wiper motor and arm", 3, box((65.5, 0, 33.4), (3, 4, 2.2)), rod(.4, (65, 0, 34), (51, 9, 42)), color=(.2, .2, .22))
    part("glass", "Door frames, hinges, latches", 30, *[rod(.9, (63, s * 25.3, 9), (16, s * 25.3, 9), (14, s * 25.6, 28), (64, s * 24.6, 29), (63, s * 25.3, 9)) for s in (1, -1)], color=(.35, .45, .52))
    body = [(T, N, c) for T, N, c in solid]
    area = sum(.5 * np.linalg.norm(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]), axis=1).sum() for T, _, _ in body) / 144
    P = np.concatenate([T.reshape(-1, 3) for T, _, _ in body])
    PARTS.append(("body", "Flat panels, 3 mm", area * .79 + 12, np.array((38, 0, 24.0)), body))      # .79 lb/ft2 sheet, 12 lb fasteners
    return area


def summary(people=2, rider=170, cargo=30):
    rows = {}
    for g, name, m, c, _ in PARTS:
        a = rows.setdefault(g, [0, np.zeros(3)])
        a[0] += m
        a[1] = a[1] + m * c
    M = sum(a[0] for a in rows.values())
    C = sum(a[1] for a in rows.values())
    out = dict(groups={g: round(a[0], 1) for g, a in rows.items()}, empty_lb=round(M), empty_cg=[round(v, 1) for v in C / M])
    load = [(rider, (23, s * 13, 20.5)) for s in ((1,), (1, -1))[people - 1]] + [(cargo, (-19, 0, 24))]
    M2 = M + sum(w for w, _ in load)
    C2 = (C + sum(w * np.array(p) for w, p in load)) / M2
    out.update(loaded_lb=round(M2), loaded_cg=[round(v, 1) for v in C2],
               front_axle_lb=round(M2 * C2[0] / WB), rear_axle_lb=round(M2 * (1 - C2[0] / WB)))
    return out


def stl(path, tris):
    T = np.concatenate(tris).astype("<f4")
    n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])
    n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-12
    rec = np.zeros(len(T), dtype=[("n", "<f4", 3), ("v", "<f4", (3, 3)), ("a", "<u2")])
    rec["n"], rec["v"] = n, T
    path.write_bytes(b"low-speed-ev, inches".ljust(80) + np.uint32(len(T)).tobytes() + rec.tobytes())


def bay_view():
    """Close rear view of the bay with pack 1 pulled out and the hatch frame shown."""
    global PULL
    PULL = 7.5
    build()
    keep = ("frame", "batt", "power", "rsusp", "wheel", "brake", "motor", "alert", "aux")
    ms = [m for g, n, _, _, mm in PARTS if g in keep and not n.startswith(("Wiring", "Main cable")) for m in mm]
    F.render(ms, (-112, -62, 60), (-8, 0, 22), "battery-bay.png", fov=30,
             title="Rear battery bay, hatch and body removed", labels=[
                 ("Pack slides out to the rear", (-18, -7.5, 23.5), (60, 900)), ("Docks and diode board", (-9.75, 2, 32.6), (1080, 150)),
                 ("16 ga steel box, vented underneath", (-4.5, -9, 28), (1050, 240)), ("Main fuse", (-9.75, 9.6, 33.6), (60, 200)),
                 ("Tail crosses carry the box", (-15, -13, 19.3), (1060, 1000)), ("Backup camera on hatch", (-24, 0, 27.6), (60, 300))])
    PULL = 0
    build()


def main():
    area = build()
    s2, s1 = summary(2), summary(1)
    out = dict(two_up=s2, driver_only=s1, body_area_ft2=round(area, 1))
    (ROOT / "analysis").mkdir(exist_ok=True)
    (ROOT / "analysis" / "mass.json").write_text(json.dumps(out, indent=2))
    print(json.dumps(out))
    d = ROOT / "cad" / "stl"
    d.mkdir(exist_ok=True)
    for g, _, _ in GROUPS:
        stl(d / f"{g}.stl", [T for a, _, _, _, ms in PARTS if a == g for T, _, _ in ms])
    if "--no-render" in sys.argv:
        return
    mech = [m for g, _, _, _, ms in PARTS if g not in ("body", "glass", "seat") for m in ms]
    seats = [m for g, _, _, _, ms in PARTS if g == "seat" for m in ms]
    L = [("Coilover", (80.2, 13, 15), (470, 1010)), ("Headlamp, 27 in up", (84.8, 20.3, 27), (60, 230)), ("Rack and pinion", (77.8, -6, 11), (60, 330)),
         ("Front disc brake", (WB, 18.4, 12), (760, 1040)), ("Steering wheel", (45, 13, 31), (560, 160)),
         ("Controller in tunnel", (40, 1.6, 16), (980, 900)), ("36 V motor", (6.4, -1, 14.5), (1240, 830)),
         ("Rear axle", (0, 11, 10.5), (1500, 700)), ("Leaf spring", (-9, 13, 13), (1560, 620)), ("Rear battery bay", (-9.75, 11.6, 31), (1530, 330)),
         ("Belt anchor bar", (10.4, 12, 32.2), (1330, 150)), ("Heater", (66.5, -3, 25), (270, 160)), ("Pedestrian alert sounder", (97, -5, 14), (60, 430))]
    F.render(mech, (235, 172, 92), (41, 0, 16), "chassis.png", title="Rolling chassis with all subsystems, seats and body removed", labels=L)
    F.render(mech + seats, (-152, 185, 92), (36, 0, 17), "chassis-rear.png", title="Rolling chassis from the rear", labels=[
        ("Battery bay, one pack pulled out", (-17.4, -7.5, 24.4), (60, 190)), ("Main fuse", (-9.75, 9.6, 33.6), (60, 270)), ("Tail lamps and camera", (-24, -8, 31), (60, 350)),
        ("Drum and parking brake", (0, 17.4, 11), (820, 1040)), ("3-point belts", (17, 12, 33), (690, 160)), ("Side bar", (40, 23.4, 15.8), (300, 960))])
    bay_view()


if __name__ == "__main__":
    main()
