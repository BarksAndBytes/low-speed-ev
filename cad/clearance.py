#!/usr/bin/env python3
"""Finds parts of different subsystems that touch or overlap, with the front
wheels turned and the suspension moved. Surface points about 0.35 in apart."""
import math

import numpy as np
from scipy.spatial import cKDTree

import subsystems as S


def cloud(ms, step=.35):
    out = []
    for T, _, _ in ms:
        for a, b, c in T:
            n = int(max(np.linalg.norm(b - a), np.linalg.norm(c - a), np.linalg.norm(c - b)) / step) + 1
            i, j = np.meshgrid(np.arange(n + 1), np.arange(n + 1))
            k = i + j <= n
            if n > 400:
                continue
            out.append(a + (b - a) * (i[k] / n)[:, None] + (c - a) * (j[k] / n)[:, None])
    return np.unique(np.round(np.concatenate(out) / .12) * .12, axis=0)


def main():
    S.build()
    P = [(g, n, cloud(ms)) for g, n, _, _, ms in S.PARTS if g != "body" and not n.startswith("Brackets")]
    trees = [cKDTree(p) for _, _, p in P]
    ok = {("fsusp", "brake"), ("fsusp", "wheel"), ("brake", "wheel"), ("rsusp", "wheel"), ("rsusp", "brake"), ("rsusp", "motor"), ("fsusp", "steer")}
    ok |= {(b, a) for a, b in ok}
    print("Contacts between subsystems, at rest:")
    for i in range(len(P)):
        for j in range(i + 1, len(P)):
            soft = ("Wiring", "Main cable", "Rear and side windows", "Tail, brake", "Defrost", "Shock tower", "Side reflector", "Front signal", "3-point", "Shackle", "Mirror", "Docks", "Laminated", "Door frames", "Bay box", "Dock", "Motor cables")
            if any(P[k][1].startswith(soft) for k in (i, j)):
                continue
            if P[i][0] == P[j][0] or (P[i][0], P[j][0]) in ok:
                continue
            if (P[i][2].min(0) > P[j][2].max(0) + .3).any() or (P[j][2].min(0) > P[i][2].max(0) + .3).any():
                continue
            d = trees[j].query(P[i][2], distance_upper_bound=.3)[0].min()
            if d < .2:
                print(f"  {P[i][1]} / {P[j][1]}")
    print("Smallest gaps in motion:")
    piv = np.array((S.WB, 16.7, 0))
    fixed = [(n, t) for (g, n, _), t in zip(P, trees) if g in ("frame", "aux") or n.startswith(("Coilover L", "Rack"))]
    tire = next(p for g, n, p in P if n == "Tire front L")
    for deg in (0, 25, -25):
        for up in (-1.5, 0, 1.75):
            c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
            q = (tire - piv) @ np.array([[c, s, 0], [-s, c, 0], [0, 0, 1]]) + piv + (0, 0, up)
            best = min((t.query(q)[0].min(), n) for n, t in fixed if not n.startswith("Coilover") or up == 0)
            print(f"  front tire, steer {deg:+d} deg, wheel {up:+.2f} in: {best[0]:.1f} in to {best[1]}")
    names = ("Axle and", "36 V series", "Tire rear L", "Leaf spring L")
    for nm in names:
        p = next(p for g, n, p in P if n.startswith(nm))
        for up in (0, 2, 3):
            best = min((t.query(p + (0, 0, up))[0].min(), n) for (g, n, _), t in zip(P, trees) if g in ("frame", "power", "seat", "motor", "aux") and not n.startswith(("36 V series", "Motor cables")))
            print(f"  {nm}, axle {up:+d} in: {best[0]:.1f} in to {best[1]}")


if __name__ == "__main__":
    main()
