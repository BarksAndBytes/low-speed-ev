#!/usr/bin/env python3
"""Concept frame, revision B. Inches. Needs numpy, opencv-python, matplotlib.

x = forward from the rear axle, y = left of centerline, z = up from the ground.
Run from anywhere: writes frame-rev-b.stl, cut-list.csv and the images.
NOT A FABRICATION DRAWING: no structural analysis has been done.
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
WHEELBASE, TRACK = 75.0, 42.0
TIRE_D, TIRE_W = 18.0, 8.0
SILL_Y = 23.5            # sill centerline, half width
X_BACK, X_SEAT, X_MID, X_FIRE = 12.0, 32.0, 46.0, 62.0
Z_FLOOR, Z_SEAT, Z_BELT = 7.0, 15.0, 40.0
Y_NOSE, Y_TAIL = 10.0, 13.0
# side arc apex points, nose to tail, and the bend radius at each inner one
ARC = [(94, 9.5, 14.5), (64, 20, 27.5), (32, 17.5, 57), (4, 16.5, 59), (-25, 13, 36), (-28, 12, 23)]
ARC_R = [24, 18, 26, 5]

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


def on_arc(x):
    """(x, y, z) on the left side arc centerline at station x."""
    p = np.array(fillet([np.array(q, float) for q in ARC], ARC_R))[::-1]
    return x, float(np.interp(x, p[:, 0], p[:, 1])), float(np.interp(x, p[:, 0], p[:, 2]))


def flip(p):
    return p[0], -p[1], p[2]


def build():
    # signature line: one bent tube per side, nose to tail
    both("Side arc", "RD15", *ARC, r=ARC_R)
    # floor
    both("Main rail", "SQ2", (X_BACK, Y_NOSE, Z_FLOOR), (82, Y_NOSE, Z_FLOOR), (95.5, 9, 13.3), r=14)
    both("Sill", "SQ2", (X_BACK, SILL_Y, Z_FLOOR), (50, SILL_Y, Z_FLOOR), (X_FIRE, 20, Z_FLOOR), r=20)
    for n, x, y in (("rear", X_BACK, SILL_Y), ("seat", X_SEAT, SILL_Y), ("mid", X_MID, SILL_Y), ("front", X_FIRE, 20)):
        add(f"Floor cross {n}", "SQ2", (x, -y, Z_FLOOR), (x, y, Z_FLOOR))
    # seat and battery box
    for n, x in (("rear", X_BACK), ("front", X_SEAT)):
        add(f"Seat cross {n}", "SQ2", (x, -SILL_Y, Z_SEAT), (x, SILL_Y, Z_SEAT))
    both("Seat post outer", "SQ15", (X_SEAT, SILL_Y, Z_FLOOR), (X_SEAT, SILL_Y, Z_SEAT))
    both("Seat post inner", "SQ15", (X_SEAT, Y_NOSE, Z_FLOOR), (X_SEAT, Y_NOSE, Z_SEAT))
    both("Seat rail inner", "SQ15", (X_BACK, Y_NOSE, Z_SEAT), (X_SEAT, Y_NOSE, Z_SEAT))
    both("Bulkhead post", "SQ2", (X_BACK, Y_TAIL, Z_FLOOR), (X_BACK, Y_TAIL, Z_SEAT))
    # side bar: sweeps down from the dash to the hip
    both("Side bar", "RD15", (62.8, 20, 21), (44, SILL_Y, 13), (X_BACK - .7, SILL_Y, 15), r=40)
    # tail
    both("Tail rail", "SQ2", (X_BACK, Y_TAIL, Z_SEAT), (-6, Y_TAIL, 17.5), (-27, 12, 23), r=24)
    add("Tail cross mid", "SQ2", (-6, -Y_TAIL, 17.6), (-6, Y_TAIL, 17.6))
    add("Tail end", "RD15", (-28, -12, 23), (-28, 12, 23))
    # nose
    both("Nose upper", "SQ15", (X_FIRE, Y_NOSE, 17), (80, Y_NOSE, 17), on_arc(91), r=20)
    for n, x in (("rear", 68.0), ("front", 82.0)):
        both(f"Nose post {n}", "SQ15", (x, Y_NOSE, Z_FLOOR), (x, Y_NOSE, 17))
        both(f"Nose outrigger {n}", "SQ15", (x, Y_NOSE, 17), on_arc(x))
    both("Nose diagonal", "SQ15", (68, Y_NOSE, Z_FLOOR), (82, Y_NOSE, 17))
    for n, z in (("lower", Z_FLOOR), ("upper", 17)):
        add(f"Shock cross {n}", "SQ15", (75, -Y_NOSE, z), (75, Y_NOSE, z))
    add("Nose bow", "RD15", (94, -9.5, 14.5), (97.5, -8.3, 13), (97.5, 8.3, 13), (94, 9.5, 14.5), r=4)
    both("Firewall post", "SQ15", (X_FIRE, Y_NOSE, Z_FLOOR), (X_FIRE, Y_NOSE, 17), r=6)
    # cabin
    dash, head, top, rear = on_arc(63), on_arc(34.5), on_arc(5), on_arc(-23.5)
    both("Dash post", "RD15", (X_FIRE, 20, Z_FLOOR), dash)
    add("Dash bar", "RD15", flip(dash), dash)
    add("Windshield header", "RD15", flip(head), head)
    hoop = [(X_BACK, SILL_Y, Z_FLOOR), (8.4, SILL_Y, 34), (5, 21, top[2])]
    add("Main hoop", "RD15", *[flip(p) for p in hoop], *hoop[::-1], r=[30, 8, 8, 30])
    b = 7.5
    add("Shoulder belt bar", "RD15", (b, -22.6, Z_BELT), (b, 22.6, Z_BELT))
    add("Hoop diagonal", "RD15", (11, SILL_Y, Z_SEAT), (b, -22.6, Z_BELT))
    add("Roof diagonal", "RD15", flip(top), head)
    add("Tail cross upper", "RD15", flip(rear), rear)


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
    c = np.array(fillet([np.array(p, float) for p in ((37, 0, 19.5), (17.5, 0, 17.6), (9.6, 0, 43))], 5))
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


def body():
    """Ghost skins for the look only: (mesh, color, alpha)."""
    arc = np.array(fillet([np.array(q, float) for q in ARC], ARC_R))
    k = np.r_[0, np.cumsum(np.linalg.norm(np.diff(arc, axis=0), axis=1))]
    u = np.linspace(0, k[-1], 160)
    A = np.stack([np.interp(u, k, arc[:, i]) for i in range(3)], 1)
    v = np.linspace(-1, 1, 21)

    def top(lo, hi, crown):
        a = A[(A[:, 0] <= hi) & (A[:, 0] >= lo)]
        return grid([[(p[0], (p[1] + .5) * w, p[2] + .8 + crown * (1 - w * w)) for w in v] for p in a])

    def side(s, lo, hi, zlow, ylow):
        a = A[(A[:, 0] <= hi) & (A[:, 0] >= lo)]
        w = np.linspace(0, 1, 9)
        return grid([[(p[0], s * ((p[1] + .8) * (1 - q) + (ylow(p[0]) + 1) * q), p[2] * (1 - q) + zlow(p[0]) * q) for q in w] for p in a])
    red, glass = (.80, .10, .12), (.30, .48, .60)
    P, G = .93, .38
    out = [(top(62, 97, 1.4), red, P), (top(34, 62.6, 0), glass, G), (top(4, 34.6, 1.0), red, P),
           (top(-23.5, 4.6, .8), glass, G), (top(-29, -23, .4), red, P)]
    for s in (-1, 1):
        out.append((side(s, 62, 94, lambda x: np.interp(x, [62, 82, 92], [7, 7, 12.6]), lambda x: np.interp(x, [62, 68, 94], [19, 10, 9.5])), red, P))
        out.append((side(s, -29, 5, lambda x: np.interp(x, [-28, -6, 12], [23, 17.5, 15]), lambda x: Y_TAIL), red, P))
        x = np.linspace(11, 62, 40)
        zt = np.interp(x, [11, 32, 44, 62], [15.5, 14.5, 15, 21.5])
        yt = np.interp(x, [11, 50, 62], [24.7, 24.7, 21.3])
        out.append((grid([[(a, s * (b - .8 * q), c * (1 - q) + 6 * q) for q in np.linspace(0, 1, 7)] for a, b, c in zip(x, yt, zt)]), red, P))
    for s in (-1, 1):
        for x in (0, WHEELBASE):      # fenders
            a = np.radians(np.linspace(8, 172, 40))
            q = np.linspace(-1, 1, 11)
            out.append((grid([[(x + (12.3 - 1.3 * w**4) * math.cos(t), s * (TRACK / 2 + .3 + 4.7 * w),
                                TIRE_D / 2 + (13.2 - 1.3 * w**4) * math.sin(t)) for w in q] for t in a]), red, P))
    return [((T, N, c), al) for (T, N), c, al in out]


# ---------- renderer ----------
def render(meshes, eye, target, fname, ghosts=(), w=1800, h=1100, fov=23, ss=2):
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
    title = "Low-speed EV, body idea on frame rev B" if ghosts else "Low-speed EV frame, concept rev B"
    font = cv2.FONT_HERSHEY_SIMPLEX
    cv2.putText(out, title, (50, 70), font, 1.25, (40, 40, 40), 2, cv2.LINE_AA)
    cv2.putText(out, "Not structurally analyzed. Do not fabricate from this image.", (50, 112), font, .75, (60, 60, 60), 1, cv2.LINE_AA)
    for i, k in enumerate(("SQ2", "SQ15", "RD15")):
        y = h - 130 + i * 38
        cv2.rectangle(out, (50, y - 20), (78, y + 4), tuple(int(v * 255) for v in COLOR[k][::-1]), -1)
        cv2.putText(out, NAMES[k] + ", inches", (92, y), font, .75, (50, 50, 50), 1, cv2.LINE_AA)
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
    dim(side, (0, -5), (75, -5), "75 wheelbase", (0, 0))
    dim(side, (lo[0], -12), (hi[0], -12), f"{hi[0] - lo[0]:.0f} frame length", (0, 0))
    dim(side, (106, 0), (106, hi[2]), f"{hi[2]:.0f}", (0, 0))
    dim(front, (-21, -5), (21, -5), "42 track", (0, 0))
    dim(front, (-25, -12), (25, -12), "50 over tires", (0, 0))
    dim(front, (32, 0), (32, 6), "6", (4, 0))
    dim(top, (X_BACK, -32), (X_FIRE, -32), "50 cabin floor", (0, 0))
    for ax, t in ((side, "Side (front at right)"), (front, "Front"), (top, "Top (front at right)")):
        ax.set_aspect("equal")
        ax.set_xlim(*((-36, 42) if ax is front else (-36, 111)))
        ax.set_ylim(*((-38, 38) if ax is top else (-16, 72)))
        ax.set_title(t, fontsize=13)
        ax.axis("off")
    axs[1, 1].axis("off")
    axs[1, 1].text(0, .85, "Low-speed EV frame, concept rev B\n\nInches. Long dimensions to tube centerlines\nunless noted.\n"
                   "Gray = tires (18 x 8).\n\nNo structural analysis has been done.\nNot a fabrication drawing.", fontsize=12.5, va="top")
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
    with open(HERE / "frame-rev-b.stl", "wb") as fh:
        fh.write(b"low-speed-ev frame rev B, inches".ljust(80) + np.uint32(len(frame)).tobytes() + rec.tobytes())
    # reference shapes, not in the STL
    ref = []
    R, HW = TIRE_D / 2, TIRE_W / 2
    for x in (0, WHEELBASE):
        for s in (-1, 1):
            c = (x, s * TRACK / 2, R)
            ref.append((*lathe(c, [(5.1, -HW), (R - .9, -HW), (R, -HW + 1), (R, HW - 1), (R - .9, HW), (5.1, HW)]), (.17, .17, .18)))
            ref.append((*lathe(c, [(0, -2.4), (5.1, -3.2), (5.1, 3.2), (0, 2.4)]), (.72, .73, .75)))
    ref.append((*box((14.5, -20, 8.2), (30.5, 20, 13.8)), (.55, .72, .22)))
    for y in (-11.3, 11.3):
        ref.append((*seat(y), (.20, .20, .23)))
    render(meshes + ref, (225, 170, 72), (36, 0, 24), "frame-render.png")
    render(meshes + ref, (-155, 180, 80), (33, 0, 24), "frame-render-rear.png")
    render(meshes + ref, (225, 170, 72), (36, 0, 24), "body-concept.png", ghosts=body())
    three_view(paths)
    for k, (L, lb) in tot.items():
        print(f"{NAMES[k]:30s} {L/12:6.1f} ft {lb:6.1f} lb")
    print(f"total {sum(v[1] for v in tot.values()):.0f} lb, {len(MEMBERS)} members, {len(frame)} triangles")


if __name__ == "__main__":
    main()
