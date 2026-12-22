#!/usr/bin/env python3
"""Concept frame, revision F. Inches. Needs numpy, opencv-python, matplotlib.

x = forward from the rear axle, y = left of centerline, z = up from the ground.
Run from anywhere: writes frame-rev-f.stl, cut-list.csv and the images.
NOT A FABRICATION DRAWING. See structure.py for screening checks only.
"""
import csv
import math
from pathlib import Path

import cv2
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

HERE = Path(__file__).resolve().parent
IMG = HERE.parent / "images"

# ---------- main dimensions ----------
WHEELBASE, TRACK = 83.0, 42.0
TIRE_D, TIRE_W = 20.5, 8.0
SILL_Y = 23.5            # sill centerline, half width
X_BACK, X_SEAT, X_MID, X_FIRE = 13.5, 30.0, 48.0, 67.0
Z_FLOOR, Z_DECK = 6.0, 15.0
Y_NOSE, Y_TAIL = 9.0, 13.0
X_SHOCK, X_STRUT = 80.2, 82.6
# corner points of the wedge, left side (x, y, z)
NOSE, PROW = (101.5, 12, 17), (105.5, 0, 15.8)
COWL, HEAD, ROOF = (67, 23, 29.5), (39, 17, 45.5), (8, 17, 47)
HIP, HOOP_TOP = (11, 24.5, 28.5), (8, 20.5, 47)
TAIL_TOP, TAIL_LOW = (-24, 17, 32), (-20, 13, 20)

# stock: shape, size, wall
STOCK = {"SQ2": ("square", 2.0, 0.083), "SQ15": ("square", 1.5, 0.083),
         "RD15": ("round", 1.5, 0.095)}
NAMES = {"SQ2": "2 x 2 x 0.083 square", "SQ15": "1.5 x 1.5 x 0.083 square",
         "RD15": "1.5 OD x 0.095 round (DOM)"}
COLOR = {"SQ2": (0.20, 0.23, 0.28), "SQ15": (0.50, 0.55, 0.61), "RD15": (0.90, 0.40, 0.10)}
MEMBERS = []


def add(name, stock, *pts, r=6.0):
    MEMBERS.append((name, stock, [np.array(p, float) for p in pts], r))


def both(name, stock, *pts, r=6.0):
    for s, tag in ((1, "L"), (-1, "R")):
        add(f"{name} {tag}", stock, *[(x, s * y, z) for x, y, z in pts], r=r)


def between(a, b, x):
    """Point on the line a-b at station x."""
    t = (x - a[0]) / (b[0] - a[0])
    return tuple(p + (q - p) * t for p, q in zip(a, b))


def flip(p):
    return p[0], -p[1], p[2]


def build():
    # floor
    both("Main rail", "SQ2", (X_BACK, Y_NOSE, Z_FLOOR), (90, Y_NOSE, Z_FLOOR))
    both("Nose kick", "SQ2", (90, Y_NOSE, Z_FLOOR), (101.5, 10, 11))
    both("Sill", "SQ2", (X_BACK, SILL_Y, Z_FLOOR), (X_FIRE, SILL_Y, Z_FLOOR))
    for n, x in (("rear", X_BACK), ("seat", X_SEAT), ("mid", X_MID), ("front", X_FIRE)):
        add(f"Floor cross {n}", "SQ2", (x, -SILL_Y, Z_FLOOR), (x, SILL_Y, Z_FLOOR))
    # rear bulkhead and side bars; seats mount to the floor
    add("Deck cross", "SQ2", (X_BACK, -SILL_Y, Z_DECK), (X_BACK, SILL_Y, Z_DECK))
    both("Bulkhead post", "SQ2", (X_BACK, Y_TAIL, Z_FLOOR), (X_BACK, Y_TAIL, Z_DECK))
    both("Side post", "SQ2", (X_SEAT, SILL_Y, Z_FLOOR), (X_SEAT, SILL_Y, Z_DECK))
    both("Side bar rear", "RD15", (12.7, SILL_Y, Z_DECK), (X_SEAT, SILL_Y, Z_DECK))
    both("Side bar front", "RD15", (X_SEAT, SILL_Y, Z_DECK), (X_FIRE, 23.2, 18))
    both("Tunnel rail", "SQ15", (X_SEAT, 4.2, Z_FLOOR), (X_FIRE, 4.2, Z_FLOOR))
    # nose wedge
    both("Shoulder front", "RD15", COWL, NOSE)
    both("Prow", "RD15", NOSE, PROW)
    both("Nose end post", "SQ15", (101.5, 10, 11), NOSE)
    add("Nose cross lower", "SQ15", (101.5, -10, 11), (101.5, 10, 11))
    both("Nose upper", "SQ15", (X_FIRE, Y_NOSE, 16), (90, Y_NOSE, 16))
    both("Nose upper tip", "SQ15", (90, Y_NOSE, 16), NOSE)
    for n, x in (("rear", 73.0), ("front", 90.0)):
        both(f"Nose post {n}", "SQ15", (x, Y_NOSE, Z_FLOOR), (x, Y_NOSE, 16))
    both("Nose outrigger rear", "SQ15", (73, Y_NOSE, 16), between(COWL, NOSE, 72.0))
    both("Nose outrigger front", "SQ15", between((90, Y_NOSE, 16), NOSE, 94.0), between(COWL, NOSE, 95.0))
    both("Nose diagonal", "SQ15", (73, Y_NOSE, Z_FLOOR), (90, Y_NOSE, 16))
    for n, z in (("lower", Z_FLOOR), ("upper", 16)):
        add(f"Shock cross {n}", "SQ15", (WHEELBASE, -Y_NOSE, z), (WHEELBASE, Y_NOSE, z))
    both("Shock tower", "SQ15", (X_STRUT, Y_NOSE, 16), (X_STRUT, Y_NOSE, 22))
    both("Shock tower brace", "SQ15", (X_STRUT, Y_NOSE, 22), (X_FIRE, Y_NOSE, 27))
    add("Shock tower cross", "SQ15", (X_STRUT, -Y_NOSE, 22), (X_STRUT, Y_NOSE, 22))
    both("Firewall post", "SQ15", (X_FIRE, Y_NOSE, Z_FLOOR), (X_FIRE, Y_NOSE, 29.5))
    # cabin
    both("Dash post", "RD15", (X_FIRE, SILL_Y, Z_FLOOR), COWL)
    add("Dash bar", "RD15", flip(COWL), COWL)
    both("Windshield pillar", "RD15", COWL, HEAD)
    add("Windshield header", "RD15", flip(HEAD), HEAD)
    both("Roof rail", "RD15", HEAD, ROOF)
    hoop = [(X_BACK, SILL_Y, Z_FLOOR), HIP, HOOP_TOP]
    add("Main hoop", "RD15", *[flip(p) for p in hoop], *hoop[::-1], r=[10, 5, 5, 10])
    b = between(HIP, HOOP_TOP, 10.4)
    add("Shoulder belt bar", "RD15", flip(b), b)
    both("Belt post", "RD15", (X_BACK, Y_TAIL, Z_DECK), (b[0], 13, b[2]))
    both("Belt brace", "RD15", (b[0], 13, b[2]), (-5, Y_TAIL, 17.5))
    add("Hoop diagonal", "RD15", (12.7, SILL_Y, Z_DECK), flip(b))
    add("Roof diagonal", "RD15", flip(ROOF), HEAD)
    # tail wedge
    both("Tail rail", "SQ2", (X_BACK, Y_TAIL, Z_DECK), TAIL_LOW)
    both("Fastback", "RD15", ROOF, TAIL_TOP)
    both("Shoulder rear", "RD15", HIP, TAIL_TOP)
    both("Tail post", "RD15", TAIL_TOP, TAIL_LOW)
    both("Tail brace", "RD15", TAIL_LOW, HIP)
    for n, p in (("upper", TAIL_TOP), ("lower", TAIL_LOW)):
        add(f"Tail cross {n}", "RD15", flip(p), p)
    m = between((X_BACK, Y_TAIL, Z_DECK), TAIL_LOW, -5)
    add("Tail cross mid", "SQ2", flip(m), m)
    # rear battery bay: box sits on these two crosses
    both("Bay post", "SQ15", m, (m[0], m[1], 19.3))
    add("Bay cross front", "SQ2", (m[0], -Y_TAIL, 19.3), (m[0], Y_TAIL, 19.3))
    r = between((X_BACK, Y_TAIL, Z_DECK), TAIL_LOW, -15)
    add("Bay cross rear", "SQ2", flip(r), r)


# ---------- geometry ----------
def fillet(pts, r):
    """Replace corners with arcs so bent tubes are drawn as bends."""
    out = [pts[0]]
    radii = r if isinstance(r, (list, tuple)) else [r] * (len(pts) - 2)
    for a, b, c, r in zip(pts, pts[1:], pts[2:], radii):
        u, v = (a - b) / np.linalg.norm(a - b), (c - b) / np.linalg.norm(c - b)
        half = math.acos(np.clip(u @ v, -1, 1)) / 2
        t = r / math.tan(half)
        ctr = b + (u + v) / np.linalg.norm(u + v) * r / math.sin(half)
        p, q = b + u * t - ctr, b + v * t - ctr
        ang = math.acos(np.clip(p @ q / r**2, -1, 1))
        for k in np.linspace(0, 1, 17):
            out.append(ctr + (math.sin((1 - k) * ang) * p + math.sin(k * ang) * q) / math.sin(ang))
    return out + [pts[-1]]


def length(path):
    return sum(np.linalg.norm(b - a) for a, b in zip(path, path[1:]))


def sweep(path, shape, size, wall):
    """Hollow tube as triangles, plus outward vertex normals."""
    path = np.array(path)
    t0 = path[1] - path[0]
    t0 = t0 / np.linalg.norm(t0)
    ref = np.array([0, 0, 1.0]) if abs(t0[2]) < 0.9 else np.array([1.0, 0, 0])
    if shape == "square":
        prof = np.array([(1, 1), (-1, 1), (-1, -1), (1, -1)]) / 2
        nprof = None
    else:
        a = np.linspace(0, 2 * np.pi, 24, endpoint=False)
        prof = np.c_[np.cos(a), np.sin(a)] / 2
        nprof = prof * 2
    rings_o, rings_i, rings_n = [], [], []
    n1 = np.cross(ref, t0)
    n1 /= np.linalg.norm(n1)
    for i, p in enumerate(path):
        t = path[min(i + 1, len(path) - 1)] - path[max(i - 1, 0)]
        t /= np.linalg.norm(t)
        n1 = n1 - (n1 @ t) * t
        n1 /= np.linalg.norm(n1)
        B = np.stack([n1, np.cross(t, n1)])
        rings_o.append(p + prof * size @ B)
        rings_i.append(p + prof * (size - 2 * wall) @ B)
        rings_n.append((nprof if nprof is not None else prof) @ B)
    tris, nrm = [], []
    m = len(prof)

    def quad(a, b, c, d, na=None, nb=None, nc=None, nd=None):
        for tri, ns in (((a, b, c), (na, nb, nc)), ((a, c, d), (na, nc, nd))):
            f = np.cross(tri[1] - tri[0], tri[2] - tri[0])
            f = f / (np.linalg.norm(f) + 1e-12)
            tris.append(tri)
            nrm.append([f if n is None else n for n in ns])
    for i in range(len(path) - 1):
        for j in range(m):
            k = (j + 1) % m
            ns = [None] * 4
            if nprof is not None:
                ns = [rings_n[i][j], rings_n[i][k], rings_n[i + 1][k], rings_n[i + 1][j]]
            quad(rings_o[i][j], rings_o[i][k], rings_o[i + 1][k], rings_o[i + 1][j], *ns)
            quad(rings_i[i][k], rings_i[i][j], rings_i[i + 1][j], rings_i[i + 1][k])
    for j in range(m):
        k = (j + 1) % m
        quad(rings_o[0][k], rings_o[0][j], rings_i[0][j], rings_i[0][k])
        quad(rings_o[-1][j], rings_o[-1][k], rings_i[-1][k], rings_i[-1][j])
    return np.array(tris), np.array(nrm)


def box(lo, hi):
    lo, hi = np.array(lo, float), np.array(hi, float)
    c = (lo + hi) / 2
    tris, nrm = [], []
    for ax in range(3):
        for s in (-1, 1):
            n = np.zeros(3)
            n[ax] = s
            o = [i for i in range(3) if i != ax]
            q = []
            for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                p = c.copy()
                p[ax] += s * (hi - lo)[ax] / 2
                p[o[0]] += a * (hi - lo)[o[0]] / 2
                p[o[1]] += b * (hi - lo)[o[1]] / 2
                q.append(p)
            tris += [(q[0], q[1], q[2]), (q[0], q[2], q[3])]
            nrm += [[n] * 3] * 2
    return np.array(tris), np.array(nrm)


def lathe(center, profile, seg=64):
    """Revolve (radius, y) profile about the y axis."""
    c = np.array(center, float)
    tris, nrm = [], []
    a = np.linspace(0, 2 * np.pi, seg + 1)
    for (r0, y0), (r1, y1) in zip(profile, profile[1:]):
        for p, q in zip(a, a[1:]):
            P = [c + (r * math.cos(w), y, r * math.sin(w)) for r, y, w in
                 ((r0, y0, p), (r0, y0, q), (r1, y1, q), (r1, y1, p))]
            for tri in ((P[0], P[1], P[2]), (P[0], P[2], P[3])):
                f = np.cross(tri[1] - tri[0], tri[2] - tri[0])
                if np.linalg.norm(f) < 1e-9:
                    continue
                slope = np.array([y1 - y0, r0 - r1]) / (math.hypot(y1 - y0, r0 - r1) + 1e-9)
                ns = []
                for v in tri:
                    d = v - c
                    rr = math.hypot(d[0], d[2])
                    w = math.atan2(d[2], d[0]) if rr > 1e-6 else (p + q) / 2
                    ns.append(np.array([math.cos(w) * slope[0], slope[1], math.sin(w) * slope[0]]))
                tris.append(tri)
                nrm.append(ns)
    return np.array(tris), np.array(nrm)


def grid(P, N=None):
    """Triangles for a grid of points, shape (rows, cols, 3), smooth shaded."""
    P = np.asarray(P, float)
    n = np.cross(np.gradient(P, axis=0), np.gradient(P, axis=1))
    n /= np.linalg.norm(n, axis=-1, keepdims=True) + 1e-9
    f = lambda A: np.concatenate([np.stack([A[:-1, :-1], A[1:, :-1], A[1:, 1:]], 2).reshape(-1, 3, 3),
                                  np.stack([A[:-1, :-1], A[1:, 1:], A[:-1, 1:]], 2).reshape(-1, 3, 3)])
    return f(P), f(n)


def seat(y):
    """Reclined bucket seat from a side profile."""
    c = np.array(fillet([np.array(p, float) for p in ((46, 0, 12.2), (27.5, 0, 9.2), (15.2, 0, 31.5), (13.2, 0, 40.5))], [6, 9]))
    out = []
    for half, lift in ((8.6, 0), ):
        ys = np.linspace(-half, half, 15)
        t = np.gradient(c, axis=0)
        t /= np.linalg.norm(t, axis=1, keepdims=True)
        up = np.stack([t[:, 2], 0 * t[:, 0], -t[:, 0]], 1)
        P = np.array([[p + u * (2.3 * abs(v / half) ** 4) + (0, y + v, 0) for v in ys] for p, u in zip(c, up)])
        out.append(grid(P))
        out.append(grid(P - up[:, None] * 2.0))
        for e in (0, -1):
            out.append(grid(np.stack([P[:, e], P[:, e] - up * 2.0], 1)))
            out.append(grid(np.stack([P[e], P[e] - up[e] * 2.0], 1)))
    return [np.concatenate(k) for k in zip(*out)]


def facet(*pts):
    """Flat-shaded polygon, fanned from the first point."""
    p = np.array(pts, float)
    T = np.array([(p[0], p[i], p[i + 1]) for i in range(1, len(p) - 1)])
    n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])
    n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-12
    return T, np.repeat(n[:, None], 3, 1)


def body():
    """Flat-panel skins, for the look only: solid panels, then glass."""
    paint, dark, accent = (.42, .50, .57), (.17, .19, .22), (.95, .45, .10)
    drl = (1.0, 1.0, .95)
    lamp, stop, tint = (1.9, 1.9, 1.75), (1.5, .12, .10), (.16, .24, .30)
    solid, glass = [], []
    A = lambda c, *p: solid.append((*facet(*p), c))
    A(paint, (39.5, 18.6, 47.1), (8, 19.6, 48.9), (8, -19.6, 48.9), (39.5, -18.6, 47.1))      # roof
    A(paint, (68.5, 10, 33.1), (102.5, 5, 19.4), (102.5, -5, 19.4), (68.5, -10, 33.1))          # hood center
    slope = (48.9 - 33.6) / 33                                                                 # rear deck
    zr = lambda x: 48.9 - (8 - x) * slope
    glass.append((*facet((8, 19.6, 48.9), (-7, 19, zr(-7)), (-7, -19, zr(-7)), (8, -19.6, 48.9)), tint))
    A(paint, (-7, 19, zr(-7)), (-25, 18.4, 33.6), (-25, -18.4, 33.6), (-7, -19, zr(-7)))
    for k in range(3):
        x = -9.5 - 4.6 * k
        A(dark, (x, 14, zr(x) + .2), (x - 2.5, 14, zr(x - 2.5) + .2), (x - 2.5, -14, zr(x - 2.5) + .2), (x, -14, zr(x) + .2))
    A(dark, (-25, 18.4, 33.6), (-21, 14.4, 18.6), (-21, -14.4, 18.6), (-25, -18.4, 33.6))     # tail
    A(stop, (-25, 18.2, 33.4), (-24.9, 18.1, 32.3), (-24.9, -18.1, 32.3), (-25, -18.2, 33.4))
    zx = lambda z: -21 - 4 * (z - 18.6) / 15 - .12                                              # battery hatch
    A(paint, (zx(31.6), 11, 31.6), (zx(21.2), 11, 21.2), (zx(21.2), -11, 21.2), (zx(31.6), -11, 31.6))
    A(accent, (zx(22.7), 3, 22.7), (zx(22), 3, 22), (zx(22), -3, 22), (zx(22.7), -3, 22.7))
    glass.append((*facet((67, 22.6, 31.1), (39.6, 18.2, 47), (39.6, -18.2, 47), (67, -22.6, 31.1)), tint))
    for s in (1, -1):
        def F(c, *p, s=s):
            solid.append((*facet(*[(x, s * y, z) for x, y, z in p]), c))

        def V(*p, s=s):
            glass.append((*facet(*[(x, s * y, z) for x, y, z in p]), tint))
        cowl, hip, tail = (67.5, 24.6, 30.7), (10, 26, 30), (-25, 18.4, 33.6)
        nose, prow = (103, 13.2, 18.3), (107.2, 0, 16.8)
        F(paint, cowl, (68.5, 10, 33.1), (102.5, 5, 19.4), nose)                                # hood side
        F(paint, nose, (102.5, 5, 19.4), (102.5, 0, 19.4), prow)
        F(dark, nose, (103, 12.3, 10), (107.6, 0, 9), prow)                                    # chin
        # headlamp pods: lens centers 27 in up, NH minimum is 24
        F(lamp, (85.1, 17.5, 25.2), (85.1, 23.1, 25.2), (85.1, 23.1, 28.8), (85.1, 17.5, 28.8))
        F(paint, (85, 17, 29.4), (85, 23.6, 29.4), (70, 23.6, 30.6), (70, 17, 30.6))
        F(paint, (85, 23.6, 29.4), (85, 23.6, 24.4), (70, 23.6, 27), (70, 23.6, 30.6))
        F(dark, (85, 17, 29.4), (85, 17, 24.4), (70, 17, 27), (70, 17, 30.6))
        F(dark, (85, 17, 24.4), (85, 23.6, 24.4), (85, 23.6, 29.4), (85, 17, 29.4))
        F(drl, (103.85, 11.6, 16.9), (105.95, 5, 15.9), (106, 5, 14.7), (103.9, 11.6, 15.1))  # lamps
        F(accent, (103.8, 12.2, 13), (106.1, 5, 12.6), (106.1, 5, 11.4), (103.8, 12.2, 11.8))
        F(dark, cowl, nose, (103, 12.3, 10), (91, 12, 5), (68, 12, 5))                         # inner wheel well
        for xx, top, y0 in ((67.6, 30.5, 11), (9.6, 29, 12)):                                    # bulkheads
            F(dark, (xx, 24.6, top), (xx, 24.8, 5), (xx, y0, 5), (xx, y0, top if xx > 50 else 19))
        c0, c1 = (67, 26.4, 17.5), (10.5, 27.2, 19.5)                                          # door and returns
        F(dark, (67.8, 26.4, 17.5), (67.8, 24.6, 30.5), (67.8, 20, 30.5), (67.8, 20, 5), (67.8, 24.8, 5))
        F(dark, (10.2, 27.2, 19.5), (10.2, 26, 30), (10.2, 21, 30), (10.2, 21, 5), (10.2, 24.8, 5))
        F(dark, (67, 24.8, 5), c0, c1, (12, 24.8, 5))
        F(paint, c0, cowl, hip, c1)
        V(cowl, (39.6, 18.4, 46.6), (10.5, 25.7, 30.2))
        V((39, 18.6, 47), (9, 19.6, 48.6), (10.5, 25.7, 30.2))
        F(paint, (8, 19.6, 48.9), hip, tail)                                                   # rear pillar
        F(paint, hip, tail, (-21, 14.4, 19.8), (12, 26, 20.4))                                 # rear quarter
        for x, back in ((0, -1), (WHEELBASE, 1)):                                              # fenders
            prof = [(12.6, 9), (11.8, 17), (5.5, 22.4), (-6.5, 22.4), (-12.2, 17), (-13, 7.5)]
            pr = [(x + back * a, z) for a, z in prof]
            for (xa, za), (xb, zb) in zip(pr, pr[1:]):
                F(paint, (xa, 16, za + .6), (xb, 16, zb + .6), (xb, 24.6, zb), (xa, 24.6, za))
                lo = lambda X, Z: (x + (X - x) * .90, 26.8, 10 + (Z - 10) * .84)
                F(paint, (xa, 24.6, za), (xb, 24.6, zb), lo(xb, zb), lo(xa, za))
    return solid, glass


# ---------- renderer ----------
def render(meshes, eye, target, fname, ghosts=(), w=1800, h=1100, fov=23, ss=2, title=None, labels=(), legend=None):
    W, H = w * ss, h * ss
    eye, target = np.array(eye, float), np.array(target, float)
    f = target - eye
    f /= np.linalg.norm(f)
    r = np.cross(f, (0, 0, 1.0))
    r /= np.linalg.norm(r)
    u = np.cross(r, f)
    foc = H / 2 / math.tan(math.radians(fov / 2))

    def proj(P):
        d = P - eye
        z = d @ f
        return np.stack([W / 2 + foc * (d @ r) / z, H / 2 - foc * (d @ u) / z, z], -1)
    light = np.array([0.35, 0.45, 1.0])
    light /= np.linalg.norm(light)
    img = np.empty((H, W, 3), np.float32)
    img[:] = np.linspace(0.97, 0.88, H)[:, None, None]
    shadow = np.zeros((H, W), np.uint8)
    for T, _, _ in meshes:
        S = T - light * (T[..., 2:3] / light[2])
        for t in proj(S)[..., :2]:
            cv2.fillConvexPoly(shadow, np.round(t).astype(np.int32), 255)
    sh = cv2.GaussianBlur(cv2.resize(shadow, (W // 4, H // 4), interpolation=cv2.INTER_AREA), (0, 0), 5)
    img *= 1 - 0.38 * (cv2.resize(sh, (W, H)).astype(np.float32) / 255)[..., None]
    zb = np.full((H, W), np.inf, np.float32)

    def draw(meshes, img, zb):
        for T, N, col in meshes:
            P = proj(T)
            for p, n in zip(P, N):
                x0, y0 = np.maximum(np.floor(p[:, :2].min(0)).astype(int), 0)
                x1, y1 = np.minimum(np.ceil(p[:, :2].max(0)).astype(int) + 1, (W, H))
                if x0 >= x1 or y0 >= y1:
                    continue
                (ax, ay, az), (bx, by, bz), (cx, cy, cz) = p
                D = (by - cy) * (ax - cx) + (cx - bx) * (ay - cy)
                if abs(D) < 1e-6:
                    continue
                X, Y = np.meshgrid(np.arange(x0, x1) + .5, np.arange(y0, y1) + .5)
                a = ((by - cy) * (X - cx) + (cx - bx) * (Y - cy)) / D
                b = ((cy - ay) * (X - cx) + (ax - cx) * (Y - cy)) / D
                c = 1 - a - b
                iz = a / az + b / bz + c / cz
                z = 1 / np.where(iz > 0, iz, 1e-9)
                m = (a >= 0) & (b >= 0) & (c >= 0) & (z < zb[y0:y1, x0:x1])
                if not m.any():
                    continue
                nn = a[m][:, None] * n[0] + b[m][:, None] * n[1] + c[m][:, None] * n[2]
                nn /= np.linalg.norm(nn, axis=1, keepdims=True) + 1e-9
                nn[nn @ f > 0] *= -1
                half = light - f
                half /= np.linalg.norm(half)
                s = 0.40 + 0.18 * (nn @ -f).clip(0) + 0.50 * (nn @ light).clip(0)
                spec = 0.22 * (nn @ half).clip(0) ** 30
                img[y0:y1, x0:x1][m] = np.array(col) * s[:, None] + spec[:, None]
                zb[y0:y1, x0:x1][m] = z[m]

    draw(meshes, img, zb)
    z = np.where(np.isinf(zb), 1e4, zb)
    e = np.zeros((H, W), bool)
    e[1:] |= np.abs(np.diff(z, axis=0)) > 1.5
    e[:, 1:] |= np.abs(np.diff(z, axis=1)) > 1.5
    img[e] *= 0.45
    for alpha in sorted({al for _, al in ghosts}, reverse=True):   # see-through skins, solid first
        layer, z2 = img.copy(), zb.copy()
        draw([m for m, al in ghosts if al == alpha], layer, z2)
        img = np.where((z2 < zb)[..., None], img * (1 - alpha) + layer * alpha, img)
    out = cv2.resize(np.clip(img, 0, 1), (w, h), interpolation=cv2.INTER_AREA)
    out = (out[..., ::-1] * 255).astype(np.uint8).copy()
    title = title or ("Low-speed EV, body idea on frame rev F" if ghosts else "Low-speed EV frame, concept rev F")
    font = cv2.FONT_HERSHEY_SIMPLEX
    cv2.putText(out, title, (50, 70), font, 1.25, (40, 40, 40), 2, cv2.LINE_AA)
    cv2.putText(out, "Concept only. Do not fabricate from this image.", (50, 112), font, .75, (60, 60, 60), 1, cv2.LINE_AA)
    for i, k in enumerate(() if ghosts or labels else ("SQ2", "SQ15", "RD15")):
        y = h - 130 + i * 38
        cv2.rectangle(out, (50, y - 20), (78, y + 4), tuple(int(v * 255) for v in COLOR[k][::-1]), -1)
        cv2.putText(out, NAMES[k] + ", inches", (92, y), font, .75, (50, 50, 50), 1, cv2.LINE_AA)
    for text, xyz, (lx, ly) in labels:
        px, py, _ = proj(np.array(xyz, float)) / ss
        (tw, th), _ = cv2.getTextSize(text, font, .72, 2)
        ex = lx + tw + 8 if px > lx + tw else lx - 8 if px < lx else px
        ey = ly - 8 if ex != px else (ly + 10 if py > ly else ly - th - 8)
        cv2.line(out, (int(ex), int(ey)), (int(px), int(py)), (70, 70, 70), 2, cv2.LINE_AA)
        cv2.circle(out, (int(px), int(py)), 5, (40, 40, 40), -1, cv2.LINE_AA)
        cv2.putText(out, text, (lx, ly), font, .72, (30, 30, 30), 2, cv2.LINE_AA)
    cv2.imwrite(str(IMG / fname), out)


def three_view(paths):
    fig, axs = plt.subplots(2, 2, figsize=(15, 10.5), gridspec_kw={"width_ratios": [2.1, 1]})
    side, front, top = axs[0, 0], axs[0, 1], axs[1, 0]
    for stock, p in paths:
        kw = dict(color=COLOR[stock], lw=4 if stock == "SQ2" else 2.8, solid_capstyle="round")
        side.plot(p[:, 0], p[:, 2], **kw)
        front.plot(p[:, 1], p[:, 2], **kw)
        top.plot(p[:, 0], p[:, 1], **kw)
    for x in (0, WHEELBASE):
        side.add_patch(plt.Circle((x, TIRE_D / 2), TIRE_D / 2, fill=False, color="0.45", lw=1.5))
        for s in (-1, 1):
            top.add_patch(plt.Rectangle((x - TIRE_D / 2, s * TRACK / 2 - TIRE_W / 2), TIRE_D, TIRE_W, fill=False, color="0.45", lw=1.5))
    for s in (-1, 1):
        front.add_patch(plt.Rectangle((s * TRACK / 2 - TIRE_W / 2, 0), TIRE_W, TIRE_D, fill=False, color="0.45", lw=1.5))

    def dim(ax, a, b, text, off):
        ax.annotate("", a, b, annotation_clip=False, arrowprops=dict(arrowstyle="<->", color="k", lw=1))
        ax.text((a[0] + b[0]) / 2 + off[0], (a[1] + b[1]) / 2 + off[1], text, ha="center", va="center",
                fontsize=11, bbox=dict(fc="white", ec="none", pad=1.5))
    allp = np.concatenate([p for _, p in paths])
    lo, hi = allp.min(0) - .75, allp.max(0) + .75
    dim(side, (0, -5), (83, -5), "83 wheelbase", (0, 0))
    dim(side, (lo[0], -12), (hi[0], -12), f"{hi[0] - lo[0]:.0f} frame length", (0, 0))
    dim(side, (111, 0), (111, hi[2]), f"{hi[2]:.0f}", (0, 0))
    dim(front, (-21, -5), (21, -5), "42 track", (0, 0))
    dim(front, (-25, -12), (25, -12), "50 over tires", (0, 0))
    dim(front, (32, 0), (32, 5), "5", (4, 0))
    dim(top, (X_BACK, -32), (X_FIRE, -32), f"{X_FIRE - X_BACK:.1f} cabin floor", (0, 0))
    for ax, t in ((side, "Side (front at right)"), (front, "Front"), (top, "Top (front at right)")):
        ax.set_aspect("equal")
        ax.set_xlim(*((-36, 42) if ax is front else (-36, 117)))
        ax.set_ylim(*((-38, 38) if ax is top else (-16, 72)))
        ax.set_title(t, fontsize=13)
        ax.axis("off")
    axs[1, 1].axis("off")
    axs[1, 1].text(0, .85, "Low-speed EV frame, concept rev F\n\nInches. Long dimensions to tube centerlines\nunless noted.\n"
                   "Gray = tires (20.5 x 8).\n\nNot a fabrication drawing.", fontsize=12.5, va="top")
    fig.tight_layout()
    fig.savefig(IMG / "frame-dimensions.png", dpi=110, facecolor="white")


def main():
    IMG.mkdir(exist_ok=True)
    build()
    meshes, paths, rows, tot = [], [], [], {}
    for name, stock, pts, rad in MEMBERS:
        shape, size, wall = STOCK[stock]
        path = fillet(pts, rad) if len(pts) > 2 else pts
        T, N = sweep(path, shape, size, wall)
        meshes.append((T, N, COLOR[stock]))
        paths.append((stock, np.array(path)))
        L = length(path)
        area = size**2 - (size - 2 * wall) ** 2
        if shape == "round":
            area *= math.pi / 4
        lb = L * area * 0.2836
        rows.append([name, NAMES[stock], f"{L:.2f}", len(pts) - 2, f"{lb:.1f}"])
        a = tot.setdefault(stock, [0, 0])
        a[0] += L
        a[1] += lb
    with open(HERE / "cut-list.csv", "w", newline="") as fh:
        wr = csv.writer(fh)
        wr.writerow(["member", "stock_in", "centerline_length_in", "bends", "weight_lb"])
        wr.writerows(rows)
    frame = np.concatenate([m[0] for m in meshes]).astype("<f4")
    nf = np.cross(frame[:, 1] - frame[:, 0], frame[:, 2] - frame[:, 0])
    nf /= np.linalg.norm(nf, axis=1, keepdims=True) + 1e-12
    rec = np.zeros(len(frame), dtype=[("n", "<f4", 3), ("v", "<f4", (3, 3)), ("a", "<u2")])
    rec["n"], rec["v"] = nf, frame
    with open(HERE / "frame-rev-f.stl", "wb") as fh:
        fh.write(b"low-speed-ev frame rev F, inches".ljust(80) + np.uint32(len(frame)).tobytes() + rec.tobytes())
    # reference shapes, not in the STL
    ref = []
    R, HW = TIRE_D / 2, TIRE_W / 2
    for x in (0, WHEELBASE):
        for s in (-1, 1):
            c = (x, s * TRACK / 2, R)
            ref.append((*lathe(c, [(5.1, -HW), (R - .9, -HW), (R, -HW + 1), (R, HW - 1), (R - .9, HW), (5.1, HW)]), (.15, .15, .16)))
            ref.append((*lathe(c, [(0, -2.4), (5.1, -3.2), (5.1, 3.2), (0, 2.4)]), (.40, .42, .45)))
    ref.append((*box((-15, -11.6, 20.9), (-4.5, 11.6, 31.6)), (.55, .72, .22)))
    for y in (-13, 13):
        ref.append((*seat(y), (.20, .20, .23)))
    render(meshes + ref, (232, 172, 62), (39, 0, 19), "frame-render.png")
    render(meshes + ref, (-152, 185, 68), (36, 0, 19), "frame-render-rear.png")
    solid, glass = body()
    glass = [(m, .72) for m in glass]
    render(meshes + ref + solid, (232, 172, 62), (39, 0, 19), "body-concept.png", ghosts=glass)
    render(meshes + ref + solid, (-152, 185, 68), (36, 0, 19), "body-concept-rear.png", ghosts=glass)
    three_view(paths)
    for k, (L, lb) in tot.items():
        print(f"{NAMES[k]:30s} {L/12:6.1f} ft {lb:6.1f} lb")
    print(f"total {sum(v[1] for v in tot.values()):.0f} lb, {len(MEMBERS)} members, {len(frame)} triangles")


if __name__ == "__main__":
    main()
