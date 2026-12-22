#!/usr/bin/env python3
"""Linear 3D beam model of the frame. Pounds and inches.

Screening tool only: rigid welded joints, elastic, no buckling of tube walls,
no weld strength, no fatigue, no crash dynamics.
"""
import json
import math
from pathlib import Path

import numpy as np

import frame as F

E, G = 29.0e6, 11.2e6
YIELD = {"SQ2": 45e3, "SQ15": 45e3, "RD15": 55e3}      # assumed, reduced for welding
TOL = 1.3


def section(stock):
    shape, d, t = F.STOCK[stock]
    i = d - 2 * t
    if shape == "square":
        A, I = d**2 - i**2, (d**4 - i**4) / 12
        J = t * (d - t) ** 3
    else:
        A, I = math.pi / 4 * (d**2 - i**2), math.pi / 64 * (d**4 - i**4)
        J = 2 * I
    return A, I, J, d / 2


def mesh():
    """Split members where they meet and merge nearby points into joints."""
    F.MEMBERS.clear()
    F.build()
    segs = []
    for name, stock, pts, _ in F.MEMBERS:
        for a, b in zip(pts, pts[1:]):
            segs.append([name, stock, a, b, {0.0, 1.0}])
    for i, (_, _, a, b, si) in enumerate(segs):
        for _, _, c, d, sj in segs[i + 1:]:
            u, v, w = b - a, d - c, a - c
            A, B, C, D, Q = u @ u, u @ v, v @ v, u @ w, v @ w
            den = A * C - B * B
            cand = []
            if den > 1e-6 * A * C:
                cand.append((np.clip((B * Q - C * D) / den, 0, 1), np.clip((A * Q - B * D) / den, 0, 1)))
            for t in (0.0, 1.0):
                cand.append((t, np.clip((a + t * u - c) @ v / C, 0, 1)))
                cand.append((np.clip((c + t * v - a) @ u / A, 0, 1), t))
            for p, q in cand:
                if np.linalg.norm(a + p * u - c - q * v) < TOL:
                    si.add(float(p))
                    sj.add(float(q))
    nodes, els = [], []

    def node(p):
        for k, n in enumerate(nodes):
            if np.linalg.norm(n - p) < TOL:
                return k
        nodes.append(p)
        return len(nodes) - 1
    for _, _, a, b, _ in segs:
        node(a), node(b)
    for name, stock, a, b, ts in segs:
        ids = []
        for t in sorted(ts):
            k = node(a + t * (b - a))
            if not ids or ids[-1] != k:
                ids.append(k)
        els += [(p, q, stock, name) for p, q in zip(ids, ids[1:])]
    seen, out = set(), []
    for e in els:
        k = (min(e[:2]), max(e[:2]))
        if k not in seen:
            seen.add(k)
            out.append(e)
    return np.array(nodes), out


def stiff(p, q, stock):
    A, I, J, _ = section(stock)
    d = q - p
    L = np.linalg.norm(d)
    x = d / L
    ref = np.array([0, 0, 1.0]) if abs(x[2]) < .9 else np.array([1.0, 0, 0])
    y = np.cross(ref, x)
    y /= np.linalg.norm(y)
    R = np.stack([x, y, np.cross(x, y)])
    k = np.zeros((12, 12))
    a, t = E * A / L, G * J / L
    b, c, e, f = 12 * E * I / L**3, 6 * E * I / L**2, 4 * E * I / L, 2 * E * I / L
    for i, j, v in ((0, 0, a), (0, 6, -a), (6, 6, a), (3, 3, t), (3, 9, -t), (9, 9, t),
                    (1, 1, b), (1, 7, -b), (7, 7, b), (1, 5, c), (1, 11, c), (5, 7, -c), (7, 11, -c),
                    (5, 5, e), (11, 11, e), (5, 11, f),
                    (2, 2, b), (2, 8, -b), (8, 8, b), (2, 4, -c), (2, 10, -c), (4, 8, c), (8, 10, c),
                    (4, 4, e), (10, 10, e), (4, 10, f)):
        k[i, j] = k[j, i] = v
    T = np.kron(np.eye(4), R)
    return k, T


class Model:
    def __init__(self):
        self.n, self.e = mesh()
        N = len(self.n) * 6
        self.K = np.zeros((N, N))
        self.ke = []
        for p, q, s, _ in self.e:
            k, T = stiff(self.n[p], self.n[q], s)
            ix = np.r_[p * 6:p * 6 + 6, q * 6:q * 6 + 6]
            self.K[np.ix_(ix, ix)] += T.T @ k @ T
            self.ke.append((k, T, ix))

    def at(self, p):
        d = np.linalg.norm(self.n - np.array(p, float), axis=1)
        return int(d.argmin())

    def solve(self, forces, fixed):
        """forces: [(node, (fx, fy, fz))], fixed: [(node, 'xyz')]"""
        f = np.zeros(len(self.K))
        for k, v in forces:
            f[k * 6:k * 6 + 3] += v
        bc = {k * 6 + "xyz".index(c) for k, cs in fixed for c in cs}
        free = np.array([i for i in range(len(f)) if i not in bc])
        u = np.zeros(len(f))
        u[free] = np.linalg.solve(self.K[np.ix_(free, free)], f[free])
        res = []
        for (p, q, s, name), (k, T, ix) in zip(self.e, self.ke):
            g = k @ T @ u[ix]
            A, I, J, c = section(s)
            worst = 0
            for o in (0, 6):
                M = math.hypot(g[o + 4], g[o + 5]) if F.STOCK[s][0] == "round" else abs(g[o + 4]) + abs(g[o + 5])
                sig = abs(g[o]) / A + M * c / I
                tau = abs(g[o + 3]) * c / J if F.STOCK[s][0] == "round" else abs(g[o + 3]) / (2 * F.STOCK[s][2] * (2 * c - F.STOCK[s][2]) ** 2)
                worst = max(worst, math.sqrt(sig**2 + 3 * tau**2))
            res.append((worst / YIELD[s], worst, name))
        res.sort(reverse=True)
        return u.reshape(-1, 6), res


def cases(m, W=None):
    """Loads by location: (lb, points it is carried by)."""
    y = F.Y_NOSE
    W = W or [(400, [(F.X_SEAT, s * F.SILL_Y, 6) for s in (1, -1)] + [(F.X_SEAT, s * y, 6) for s in (1, -1)]
               + [(F.X_BACK, s * y, 6) for s in (1, -1)]),
              (35, [(F.X_MID, 4.2, 6), (F.X_MID, -4.2, 6)]),
              (110, [(-5, s * F.Y_TAIL, 19.3) for s in (1, -1)] + [(-15, s * F.Y_TAIL, 19.2) for s in (1, -1)]), (30, [F.TAIL_LOW, F.flip(F.TAIL_LOW)]),
              (290, [tuple(p) for p in m.n]),
              (215, [F.COWL, F.flip(F.COWL), F.HIP, F.flip(F.HIP), F.NOSE, F.flip(F.NOSE)])]
    grav = [(m.at(p), w / len(ps)) for w, ps in W for p in ps]
    tot = sum(w for w, _ in W)
    fr = [m.at((F.X_STRUT, s * y, 16)) for s in (1, -1)]
    rr = [m.at((F.X_BACK, s * F.Y_TAIL, F.Z_DECK)) for s in (1, -1)] + [m.at(F.TAIL_LOW), m.at(F.flip(F.TAIL_LOW))]
    sup = [(k, "z") for k in fr + rr] + [(rr[0], "xy"), (rr[1], "x"), (fr[0], "y")]
    G1 = lambda gx, gy, gz: [(k, (w * gx, w * gy, w * gz)) for k, w in grav]
    out = {}
    out["Static, 1 g"] = (G1(0, 0, -1), sup)
    out["Bump, 3 g vertical"] = (G1(0, 0, -3), sup)
    out["Braking 0.8 g + 1 g vertical"] = (G1(.8, 0, -1), sup)
    out["Cornering 0.8 g + 1 g vertical"] = (G1(0, .8, -1), sup)
    out["One front wheel on 3 g bump"] = (G1(0, 0, -1) + [(fr[0], (0, 0, 700))], [(k, c) for k, c in sup if k != fr[0]] + [(fr[0], "y")])
    hold = [(m.at((x, s * F.SILL_Y, 6)), "xyz") for x in (F.X_BACK, F.X_FIRE) for s in (1, -1)]
    V = 1.5 * 1355
    top = m.at((8, 17, 47))
    out["Roof, 1.5 x car weight on one corner"] = ([(top, (0, -V * math.sin(math.radians(25)), -V * math.cos(math.radians(25))))], hold)
    b = F.between(F.HIP, F.HOOP_TOP, 10.4)
    pts = [m.at((b[0], s * 13, b[2])) for s in (1, -1)]
    lap = [m.at((F.X_BACK, s * yy, 6)) for s in (1, -1) for yy in (F.Y_NOSE, F.SILL_Y)]
    out["Belts, 3000 lb shoulder and lap each seat"] = ([(k, (3000, 0, 0)) for k in pts] + [(k, (1500, 0, 0)) for k in lap],
                                                        [(k, "xyz") for k in fr + rr])
    out["Side hit, 2000 lb at side bar"] = ([(m.at((F.X_SEAT, F.SILL_Y, F.Z_DECK)), (0, -2000, 0))],
                                            [(m.at((x, -yy, 6)), "xyz") for x in (F.X_BACK, F.X_SEAT, F.X_FIRE) for yy in (F.SILL_Y, F.Y_NOSE)])
    return out, tot


def torsion(m):
    """Twist stiffness between the axles, ft-lb per degree."""
    y = F.Y_NOSE
    fr = [m.at((F.X_STRUT, s * y, 16)) for s in (1, -1)]
    rr = [m.at((F.X_BACK, s * F.Y_TAIL, F.Z_DECK)) for s in (1, -1)]
    u, _ = m.solve([(fr[0], (0, 0, 100)), (fr[1], (0, 0, -100))], [(rr[0], "xyz"), (rr[1], "xz"), (m.at(F.TAIL_LOW), "z")])
    span = np.ptp(m.n[fr][:, 1])
    ang = math.degrees(abs(u[fr[0]][2] - u[fr[1]][2]) / span)
    return 100 * span / 12 / ang


def run(verbose=True):
    m = Model()
    cs, tot = cases(m)
    out = {}
    for name, (f, s) in cs.items():
        u, res = m.solve(f, s)
        dmax = np.abs(u[:, :3]).max()
        out[name] = dict(utilization=round(res[0][0], 2), stress_ksi=round(res[0][1] / 1e3, 1), member=res[0][2],
                         max_move_in=round(float(dmax), 2), safety_factor=round(1 / res[0][0], 1))
        if verbose:
            print(f"{name:45s} use {res[0][0]:5.2f}  {res[0][1]/1e3:6.1f} ksi  move {dmax:5.2f} in  worst: "
                  + ", ".join(f"{n} {k:.2f}" for k, _, n in res[:4]))
    t = torsion(m)
    if verbose:
        print(f"torsion {t:.0f} ft-lb/deg; {len(m.n)} joints, {len(m.e)} beams, sprung load {tot} lb")
    return dict(cases=out, torsion_ftlb_per_deg=round(t))


if __name__ == "__main__":
    r = run()
    (Path(__file__).resolve().parent.parent / "analysis").mkdir(exist_ok=True)
    (Path(__file__).resolve().parent.parent / "analysis" / "structure.json").write_text(json.dumps(r, indent=2))
