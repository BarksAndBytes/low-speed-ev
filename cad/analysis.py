#!/usr/bin/env python3
"""First-order vehicle calculations. Every assumption is in P below.

Run after subsystems.py. Writes analysis/results.json and images/analysis.png.
"""
import json
import math
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

import frame as F
import subsystems as S

ROOT = Path(__file__).resolve().parent.parent
LB, IN, G, MPH = .45359, .0254, 9.81, .44704
P = dict(
    crr=.016, cda=1.05, rho=1.25,               # rolling, drag area m2 (Cd .55 x 1.9 m2 with fenders)
    ratio=12.44, tire_in=F.TIRE_D / 2 * .97, eff_gear=.94, eff_motor=.80, eff_ctrl=.96,
    packs=8, pack_wh=432, pack_v=36, pack_amp=20, usable=.80, batt_limit=140,
    motor_peak_nm=42, motor_rpm=5200,            # guessed curve, replace with maker's data
    aux_w=160, heat_w=1000,
    mu=.8, disc_r_in=3.1, piston_in=1.5, pads_mu=.38, master_in=.75, pedal_ratio=5.5,
)


def force(v, grade, M):
    a = math.atan(grade)
    return M * G * (P["crr"] * math.cos(a) + math.sin(a)) + .5 * P["rho"] * P["cda"] * v * v


def drive(v, amps=None):
    """Greatest wheel force at speed v, limited by torque and battery current."""
    r = P["tire_in"] * IN
    eff = P["eff_gear"] * P["eff_motor"] * P["eff_ctrl"]
    amps = amps or P["batt_limit"]
    pw = amps * (P["pack_v"] - .008 * amps) * eff
    tq = P["motor_peak_nm"] * P["ratio"] * P["eff_gear"] / r
    rpm = v / r * 60 / (2 * math.pi) * P["ratio"]
    fade = np.clip((1.12 * P["motor_rpm"] - rpm) / (.12 * P["motor_rpm"]), 0, 1)
    return min(tq, pw / max(v, .3)) * fade


def hill(grade, M, amps=None):
    v = np.linspace(.3, 24 * MPH, 400)
    ok = [x for x in v if drive(x, amps) >= force(x, grade, M)]
    return max(ok) / MPH if ok else 0


def accel(M, to=20):
    v = t = d = 0
    while v < to * MPH and t < 90:
        a = (drive(v) - force(v, 0, M)) / (M * 1.06)
        if a <= .01:
            return None
        v, d, t = v + a * .02, d + v * .02, t + .02
    return round(t, 1)


def commute(M, heat=False, miles=5, stops_per_mile=2, hills=.02, cruise=23):
    """Stop-and-go trip with rolling hills. Returns battery Wh and minutes."""
    eff = P["eff_gear"] * P["eff_motor"] * P["eff_ctrl"]
    v = t = d = e = 0
    seg, dt = 1609.34 / stops_per_mile, .1
    peak = 0
    while d < miles * 1609.34:
        left = seg - d % seg
        g = hills * math.sin(d / 250)
        brake = v * v / (2 * 1.6) >= left
        want = 0 if brake else cruise * MPH
        fr = force(v, g, M)
        if brake:
            f = -M * 1.6
        else:
            f = min(drive(v), max(0, fr + M * 1.0 * np.clip((want - v) / 1.0, -1, 1.2)))
        pw = max(f, 0) * v / eff + P["aux_w"] / .9 + (P["heat_w"] if heat else 0)
        if f > 0 and v < 1:
            pw += 400
        peak = max(peak, pw)
        e += pw * dt / 3600
        v = max(0, v + (f - fr * (not brake)) / (M * 1.06) * dt)
        d += v * dt
        t += dt
        if v < .15 and brake:
            d = (math.floor(d / seg) + 1) * seg + .01
            t += 12
            e += (P["aux_w"] / .9 + (P["heat_w"] if heat else 0)) * 12 / 3600
    return e, t / 60, peak


def brakes(m):
    W, h, a, L = m["loaded_lb"], m["loaded_cg"][2], m["loaded_cg"][0], S.WB
    out = {}
    for g in (.3, .5, .7, .8):
        nf = W * (a + g * h) / L
        out[g] = round(nf / W * 100)
    g = .7
    nf = W * (a + g * h) / L
    ff = nf * g
    clamp = ff * P["tire_in"] / (2 * P["disc_r_in"] * P["pads_mu"] * 2)      # per caliper, both pads
    psi = clamp / (math.pi / 4 * P["piston_in"] ** 2)
    pedal = psi * math.pi / 4 * P["master_in"] ** 2 / P["pedal_ratio"]
    v = 25 * MPH
    dist = {k: round((v * .75 + v * v / (2 * k * G)) / .3048) for k in (.5, .7)}
    return dict(front_share_pct=out, front_psi_at_0_7g=round(psi), front_pedal_lb=round(pedal), stop_ft_from_25=dist,
                front_only_stop_ft=round((v * .75 + v * v / (2 * P["mu"] * G * (a / (L - P["mu"] * h)))) / .3048),
                rear_only_stop_ft=round((v * .75 + v * v / (2 * P["mu"] * G * ((L - a) / (L + P["mu"] * h)))) / .3048))


def steering():
    k, b, i, y0 = S.LOW_OUT[0], S.ARM_BACK, S.ARM_IN, S.RACK_Y
    rad = math.hypot(b, i)
    th0 = math.atan2(i, b)
    L0 = k - i - y0
    rod = abs(L0)

    def wheel(tr, s):
        """Road wheel angle for rack travel tr, side s."""
        best = None
        for d in np.linspace(-45, 45, 3601):
            q = math.radians(d)
            px, py = -rad * math.cos(th0 + s * q), s * k - s * rad * math.sin(th0 + s * q)
            e = abs(math.hypot(px + b, py - (s * y0 + tr)) - rod)
            if best is None or e < best[0]:
                best = (e, d)
        return best[1]
    rows = []
    for tr in np.arange(0, 2.6, .25):
        a, c = sorted((abs(wheel(tr, 1)), abs(wheel(tr, -1))), reverse=True)
        ideal = math.degrees(math.atan(S.WB / (S.WB / math.tan(math.radians(a)) + 2 * k))) if a > .1 else 0
        rows.append((round(float(tr), 2), round(a, 1), round(c, 1), round(ideal, 1)))
    ok = [r for r in rows if r[1] <= 28]
    m = ok[-1]
    Rr = S.WB / math.tan(math.radians((m[1] + m[2]) / 2))
    out = (math.hypot(Rr + F.TRACK / 2 + 4, S.WB + 10)) / 12
    return dict(table=rows, rack_travel_each_way_in=m[0], inner_deg=m[1], outer_deg=m[2], curb_to_curb_ft=round(2 * out, 1))


def suspension(m1, m2):
    d = np.array((0, S.SHOCK_UP[0] - S.SHOCK_LOW[0], S.SHOCK_UP[1] - S.SHOCK_LOW[1]))
    lean = d[2] / np.linalg.norm(d)
    arm = S.LOW_OUT[0] - S.LOW_IN[0]
    mr = (S.SHOCK_LOW[0] - S.LOW_IN[0]) / arm * lean
    unspr = 2 * (9 + 9 + 3 + 14 + 11 + 5)                              # both front corners
    corner = (m2["front_axle_lb"] - unspr) / 2
    want = 1.7
    kw = (2 * math.pi * want) ** 2 * corner / 386.1
    ks = kw / mr**2
    kart = 110 * mr**2
    tab = []
    for z in np.arange(-1.75, 1.76, .25):
        q = math.asin(z / arm)
        tab.append((round(float(z), 2), round(arm * (math.cos(q) - 1), 2)))
    # bump steer: tie rod length against arm length
    tr = abs(S.LOW_OUT[0] - S.ARM_IN - S.RACK_Y)
    bs = []
    for z in np.arange(-1.75, 1.76, .25):
        da = arm * (math.cos(math.asin(z / arm)) - 1)
        dt = tr * (math.cos(math.asin(z / tr)) - 1)
        bs.append((round(float(z), 2), round(math.degrees((dt - da) / S.ARM_BACK), 2)))
    return dict(shock_eye_to_eye_in=round(float(np.linalg.norm(d)), 1), motion_ratio=round(float(mr), 2), front_corner_sprung_lb=round(corner),
                wheel_rate_lb_in=round(kw), spring_rate_lb_in=round(float(ks), -1), sag_in=round(corner / kw, 1),
                kart_shock_110_sag_in=round(corner / kart, 1), track_change=tab, bump_steer_deg=bs,
                rear_leaf_rate_lb_in=round((2 * math.pi * 1.8) ** 2 * (m2["rear_axle_lb"] - 230) / 2 / 386.1),
                lower_joint_lb_at_3g=round(3 * corner * 1.0 / (S.SHOCK_LOW[0] - S.LOW_IN[0]) * arm))


def electrical():
    load = {"Headlamps": 60, "Tail, brake, signal lamps": 20, "Wiper": 30, "Controls, camera, sounder": 25, "Horn, short use": 40, "Heater fan": 40}
    amps = sum(load.values()) / 12.8
    ohm = lambda awg: {2: .000156, 4: .000249, 1: .000124, 0: .0000983}[awg]
    drop = {f"{a} AWG" if a else "1/0 AWG": round(P["batt_limit"] * ohm(a) * 14, 2) for a in (4, 2, 0)}
    return dict(load_w=load, total_w=sum(load.values()), amps_12v=round(amps, 1), cable_drop_v_14ft=drop,
                pack_amps_all_8=round(P["batt_limit"] / 8, 1), pack_amps_one_out=round(P["batt_limit"] / 7, 1),
                backup_minutes_12ah=round(12 * .7 / ((60 + 20 + 25) / 12.8) * 60))


def view():
    eye = (13.5, 13, 39.0)
    top = math.degrees(math.atan2(F.HEAD[2] - .75 - eye[2], F.HEAD[0] - eye[0]))
    low = [math.degrees(math.atan2(z - eye[2], x - eye[0])) for x, z in ((68.5, 31.6), (99.5, 18.4))]
    m = max(low)
    ground = eye[2] / math.tan(math.radians(-m))
    light = 17 * 12                                                    # signal head height
    return dict(eye_height_in=eye[2], up_deg=round(top, 1), down_deg=round(m, 1),
                nearest_ground_ahead_of_nose_ft=round((ground + eye[0] - 104) / 12, 1),
                closest_stop_to_see_signal_ft=round((light - eye[2]) / math.tan(math.radians(top)) / 12))


def main():
    S.build()
    m2, m1 = S.summary(2), S.summary(1)
    M1, M2 = m1["loaded_lb"] * LB, m2["loaded_lb"] * LB
    r = dict(assumptions=P, two_up=m2, driver_only=m1)
    r["stability"] = {k: dict(track_over_2h=round(F.TRACK / 2 / m["loaded_cg"][2], 2)) for k, m in (("two_up", m2), ("driver_only", m1))}
    r["speed_rpm_at_24mph"] = round(24 * MPH / (P["tire_in"] * IN) * 60 / 2 / math.pi * P["ratio"])
    r["accel_0_20_s"] = dict(driver=accel(M1), two_up=accel(M2))
    r["hill_mph"] = {f"{int(g*100)}%": dict(driver=round(hill(g, M1), 1), two_up=round(hill(g, M2), 1), one_pack_out=round(hill(g, M2, 140), 1)) for g in (0, .03, .05, .08, .10, .12)}
    for g in r["hill_mph"].values():
        g.pop("one_pack_out")
    use = P["packs"] * P["pack_wh"] * P["usable"]
    en = {}
    for nm, M, h in (("mild, driver only", M1, False), ("mild, two people", M2, False), ("winter heat on, driver only", M1, True)):
        e, t, pk = commute(M, h)
        en[nm] = dict(wh_per_mile=round(e / 5), round_trip_kwh=round(2 * e / 1000, 2), minutes_each_way=round(t), range_miles=round(use / (e / 5)))
    r["energy"] = dict(usable_kwh=round(use / 1000, 2), trips=en)
    r["brakes"], r["steering"], r["suspension"] = brakes(m2), steering(), suspension(m1, m2)
    r["electrical"], r["view"] = electrical(), view()
    (ROOT / "analysis" / "results.json").write_text(json.dumps(r, indent=2))
    print(json.dumps({k: v for k, v in r.items() if k not in ("assumptions", "two_up", "driver_only")}, indent=1))

    fig, ax = plt.subplots(2, 2, figsize=(14, 9.5))
    v = np.linspace(1, 24, 120)
    a = ax[0, 0]
    a.plot(v, [drive(x * MPH) / 4.448 for x in v], color="#2461cc", lw=3)
    a.text(8.5, drive(8 * MPH) / 4.448 + 12, "Drive force available", color="#2461cc", fontsize=12)
    for g in (0, .05, .10):
        a.plot(v, [force(x * MPH, g, M2) / 4.448 for x in v], color="0.35", lw=1.6)
        a.text(1.2, force(1, g, M2) / 4.448 + 5, "Flat road" if not g else f"{int(g*100)}% hill", fontsize=11, color="0.25")
    a.set(title="Hills, two people: speed is where the lines cross", xlabel="mph", ylabel="lb at the wheels", ylim=(0, 330), xlim=(0, 25))
    a = ax[0, 1]
    names = list(en)
    vals = [en[n]["round_trip_kwh"] for n in names]
    a.barh(names[::-1], vals[::-1], color=["#c98a5a", "#2461cc", "#2461cc"])
    a.axvline(use / 1000, color="#c22", lw=2)
    a.text(use / 1000 - .04, 2.42, f"usable: {use/1000:.1f} kWh", color="#c22", ha="right", fontsize=11, va="bottom")
    for i, x in enumerate(vals[::-1]):
        a.text(x + .04, i, f"{x:.1f}", va="center", fontsize=12)
    a.set(title="Battery used by a 10-mile day", xlabel="kWh", ylim=(-.6, 2.85), xlim=(0, max(3.4, max(vals) * 1.15)))
    a = ax[1, 0]
    t = np.array(r["steering"]["table"])
    a.plot(t[:, 0], t[:, 1], color="#c98a00", lw=3)
    a.plot(t[:, 0], t[:, 2], color="#2461cc", lw=3)
    a.plot(t[:, 0], t[:, 3], color="0.4", lw=1.6, ls="--")
    k = 7
    a.text(t[k, 0] - .05, t[k, 1] + 1.5, "Inner wheel", color="#a87200", ha="right", fontsize=12)
    a.text(t[k, 0] + .08, t[k, 2] - 3.5, "Outer wheel", color="#2461cc", fontsize=12)
    a.text(.1, 20, "Dashed: ideal outer angle", color="0.3", fontsize=11)
    a.set(title="Steering angle against rack travel", xlabel="rack travel, in", ylabel="degrees")
    a = ax[1, 1]
    st = json.loads((ROOT / "analysis" / "structure.json").read_text())["cases"]
    nm = list(st)[::-1]
    u = [st[n]["utilization"] * 100 for n in nm]
    a.barh([n.replace(", ", ",\n", 1) for n in nm], u, color="#5a6470")
    for i, x in enumerate(u):
        a.text(x + 1, i, f"{x:.0f}%", va="center", fontsize=11)
    a.axvline(100, color="#c22", lw=2)
    a.set(title="Frame stress as a share of assumed yield", xlim=(0, 112), xlabel="percent")
    a.tick_params(axis="y", labelsize=9)
    for a in ax.flat:
        a.spines[["top", "right"]].set_visible(False)
        a.title.set_fontsize(13)
    fig.tight_layout()
    fig.savefig(ROOT / "images" / "analysis.png", dpi=110, facecolor="white")


if __name__ == "__main__":
    main()
