#!/usr/bin/env python3
"""Single source for subsystem definitions and prices. Writes parts.csv,
docs/SUBSYSTEMS.md and viewer/model.js. Prices seen 2026-12-21, before tax and
most shipping. src "" means an estimate, not a listing."""
import base64
import csv
import json
from pathlib import Path

import numpy as np

import subsystems as S

ROOT = Path(__file__).resolve().parent.parent
EB, AZ = "https://www.ebay.com/itm/", "https://www.amazon.com/dp/"
# group: job, must, build/buy choice, watch, [(item, B/M, low, high, url, note)]
D = {
 "frame": ("Carries every load and protects the riders.", "Hold belts, suspension and glass in line; 5 in ground clearance.",
  "Build. Straight cuts except the main hoop; have a shop bend that.",
  "Needs an engineer's review and sound welds. Screening results are in ANALYSIS.md.", [
  ("2 x 2 x 0.083 square, three 20 ft sticks", "M", 180, 297, "https://bbracingllc.com/products/all22182-20", "$99 a stick online; local yards may be cheaper"),
  ("1.5 x 1.5 x 0.083 square, two 20 ft sticks", "M", 90, 150, "", ""),
  ("1.5 x 0.095 DOM round, five 20 ft sticks", "M", 350, 600, "", "Get local quotes"),
  ("Hoop bending, plate, floor sheet, wire, paint", "M", 230, 400, "", "")]),
 "body": ("Keeps weather and road spray out, and sets the look.", "Rounded edges, no contact with tires, quick to remove.",
  "Build from flat aluminum composite sheet. Fold it along a routed groove.",
  "The core is polyethylene and burns: keep it away from the battery box.", [
  ("Aluminum composite, 3 mm, five 4 x 8 sheets", "M", 322, 380, "https://blueridgesignsupply.com/products/acm-poly-metal-panel-4x-8-x-3mm", "$64-76 a sheet; body area is 102 sq ft"),
  ("Rivets, edge trim, brackets", "M", 60, 100, "", "")]),
 "glass": ("Clear view and weather protection.", "Windshield marked AS1; wiper sweeps the driver's view.",
  "Buy flat laminated glass cut to size. Build doors and side windows.",
  "Side windows also need the right AS marking. Doors are optional in summer.", [
  ("Laminated AS1 windshield, cut flat", "B", 150, 350, "", "Quote from an auto-glass shop"),
  ("Wiper motor, arm and blade", "B", 30, 90, "https://www.amazon.com/12V-UTV-Windshield-Wiper-Kit/dp/B0HRKGW4KD", ""),
  ("Side and rear windows, polycarbonate", "M", 100, 200, "", ""),
  ("Door tube, hinges, latches, seals", "M", 80, 160, "", "")]),
 "fsusp": ("Holds the front wheels and absorbs bumps.", "1.5 in up and 1.5 in down travel, bump stops, 1,100 lb at the lower joint in a 3 g hit.",
  "Build equal-length arms and a knuckle carrier; buy the spindles with the brake kit.",
  "Cheap ATV knuckles use a 17 mm axle made for much lighter machines: not for this car.", [
  ("Arm tube, joints, bushings, carrier steel", "M", 120, 200, "", "Carrier is a good mill job"),
  ("Coilovers, about 13.5 in, pair", "B", 80, 160, "", "Need about 180 lb/in springs. Common 110 lb/in kart shocks would sag 5 in")]),
 "rsusp": ("Drives and holds the rear wheels.", "Carry 870 lb, 2 in up travel, stop the axle twisting.",
  "Buy a new aftermarket E-Z-GO TXT electric axle: differential and drum brakes included.",
  "Confirm its load rating, spline and year range before ordering.", [
  ("TXT axle 73500-G01, 12.44:1, with drums", "B", 439, 520, "https://www.ebay.com/shop/ezgo-rear-differential?_nkw=ezgo+rear+differential", "New from about $439, used about $500"),
  ("Leaf springs, shackles, U-bolts", "B", 120, 200, "", "About 105 lb/in each"),
  ("Rear shocks, pair", "B", 48, 100, "https://cupolathings.com/product/coilover-shock-absorbers/", "")]),
 "steer": ("Turns the front wheels.", "25 degrees inner, 22 outer; 39 ft turning circle; no play.",
  "Buy a used golf-cart rack. Build arms and brackets.",
  "$85-130 go-kart racks fit the space but are sold for karts. Use one for mockup only.", [
  ("Golf-cart steering rack, used", "B", 120, 250, "", ""),
  ("Column, two U-joints, tie rods, ends", "B", 60, 130, "", ""),
  ("Steering wheel and hub", "B", 25, 60, "", "")]),
 "brake": ("Stops all four wheels, and holds it parked.", "Two independent circuits, brakes on every wheel, parking brake.",
  "Buy front discs with spindles, a twin-cylinder pedal and use the axle's drums.",
  "The drums are cable-pulled: the second circuit needs a small slave cylinder or balance bar.", [
  ("Front disc kit with spindles, TXT", "B", 430, 550, "https://petesgolfcarts.com/product/golf-cart-parts/golf-cart-brake-parts/ezgo-golf-cart-front-disc-brake-kit-medalist-txt/", "Needs 10 in or larger wheels"),
  ("Brake pedal with twin master cylinders", "B", 125, 260, "https://www.chirco.com/single-pedal-assembly-with-dual-master-4-wheel-brakes-fits-dune-buggy-3-4-bore/", ""),
  ("Lines, hoses, cables, lever, switch, slave cylinder", "B", 90, 160, "", "")]),
 "wheel": ("Grip and load.", "DOT street tires rated above 900 lb each, 4 x 4 bolt pattern.",
  "Buy a mounted set.", "Check offset against the 42 in track. Snow use needs a different tread.", [
  ("Four 10 in wheels with 205/65-10 DOT tires", "B", 400, 615, "https://www.performancepluscarts.com/10-tempest-black-machined-wheels-and-205-65-10-dot-golf-cart-tires-set-of-4/", "$550 mounted. Low figure is $260 tires plus plain steel wheels (estimate)")]),
 "motor": ("Turns battery power into motion.", "24 mph limit, 140 A from the battery, no regenerative braking.",
  "Buy a 36 V series speed motor that bolts to the TXT axle.",
  "Seller claims 21 mph on stock tires, which scales to about 24 on these. Confirm the controller can cap battery amps.", [
  ("36 V series speed motor, 19 spline", "B", 700, 740, "https://ddmotorsystems.com/EZGO.php", "8.6 hp peak"),
  ("400 A series controller, 12-48 V", "B", 665, 720, "https://alltraxinc.com/product/sr48400/", "Has no regen, which suits Ryobi packs"),
  ("Forward/reverse switch or contactors", "B", 40, 120, "", "")]),
 "batt": ("Stores the energy.", "2.8 kWh usable, 140 A, removable from the rear for charging.",
  "Use owned knock-off packs that pass the bench test; buy more only to fill the bay. Build the rear bay box.",
  "Off-label use, and knock-off packs have unknown protection. See BATTERY.md.", [
  ("Eight Ryobi 40V 12Ah packs", "B", 2872, 2872, "https://www.ryobitools.com/products/46396040428", "$359 each genuine; subtract any owned"),
  ("Eight pack adapters, 12 AWG", "B", 88, 112, "https://www.ebay.com/itm/261139620298", ""),
  ("Eight ideal-diode modules and fuses", "B", 80, 200, "", "60 V, 30 A or more each"),
  ("Rear bay box: 16 ga steel, vent, seals", "M", 40, 90, "", ""),
  ("Hatch hinge, gas strut, keyed latch", "B", 25, 60, "", "Lock against theft"),
  ("Second charger", "B", 0, 150, "", "")]),
 "power": ("Carries and cuts off the 36 V supply.", "Main fuse within inches of the battery; disconnect in the driver's reach.",
  "Buy. Assemble on one insulated panel.", "Use 2 AWG or thicker. Rate everything for at least 60 V DC.", [
  ("Main contactor, 200 A", "B", 33, 95, EB + "110705993957", ""),
  ("36 to 12 V converter, 30 A", "B", 45, 68, EB + "256164904902", ""),
  ("Fuse, disconnect, 2 AWG cable, lugs", "B", 90, 150, "", "")]),
 "aux": ("Lights, horn and 12 V supply.", "Headlamp centers 24-54 in up; lights stay on if the drive battery quits.",
  "Buy certified lamps. Build the harness.", "Look for DOT or SAE molded into each lens, not just in the listing.", [
  ("DOT 4 x 6 LED headlamps, pair", "B", 70, 155, "https://auxbeam.com/collections/4x6-led-headlights", "The cheaper pair does not say DOT in its title"),
  ("Tail, brake, signal lamps and reflectors", "B", 40, 90, "", ""),
  ("12 V battery, about 12 Ah", "B", 35, 60, "", "Runs the lights about an hour alone"),
  ("Horn, fuse box, relays, wire, connectors", "B", 80, 140, "", "")]),
 "ctrl": ("Lets the driver command and monitor the car.", "Pedals that return on their own; speedometer, odometer, mirrors.",
  "Build pedal brackets; buy the electronics.", "Add a switch that cuts drive power when the brake is pressed.", [
  ("Accelerator pedal to suit the controller", "B", 50, 110, "", ""),
  ("Speedometer/odometer and battery meter", "B", 40, 90, "", ""),
  ("Key, direction, light and signal switches", "B", 30, 60, "", ""),
  ("Three mirrors", "B", 30, 60, "", "")]),
 "seat": ("Holds the riders in a crash.", "FMVSS 209 belts; head support; seats fixed to the frame.",
  "Build reclined seats from tube, sheet and foam. Buy new belts.",
  "Go-kart plastic seats from $36 are small and have no head support.", [
  ("Two 3-point retractable belts, FMVSS 209", "B", 148, 160, "https://oemseatbelts.com/products/universal-3-point-retractable-seat-belt", ""),
  ("Seat frames, foam, covers, roll-bar padding", "M", 100, 200, "", "")]),
 "alert": ("Warns people outside and shows what is behind.", "Meet FMVSS 111 and FMVSS 141.",
  "Buy.", "Cheap units may not meet either rule. Ask for test data.", [
  ("Pedestrian alert sounder", "B", 76, 76, EB + "230570719080", ""),
  ("Backup camera and screen", "B", 35, 75, "", "")]),
 "heat": ("Clears the windshield; warms the cabin.", "About 1 kW. Winter stretch goal.",
  "Build a duct box around a small 36 V heater element.", "Needs over-temperature cutoff. Ready-made golf-cart kits run about $400.", [
  ("Heater element, fan, cutoff, relay", "B", 40, 100, "", ""),
  ("Ducts and outlets", "M", 10, 25, "", "")]),
}


def totals():
    return sum(i[2] for d in D.values() for i in d[4]), sum(i[3] for d in D.values() for i in d[4])


def main():
    S.build()
    mass = S.summary(2)["groups"]
    names = {g: n for g, n, _ in S.GROUPS}
    with open(ROOT / "parts.csv", "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["subsystem", "item", "build_or_buy", "low_usd", "high_usd", "price_basis", "source", "note"])
        for g, d in D.items():
            for it, bm, lo, hi, url, note in d[4]:
                w.writerow([names[g], it, "build" if bm == "M" else "buy", lo, hi, "listing" if url else "estimate", url, note])
    lo, hi = totals()
    m = ["# Subsystems\n", "Generated by `cad/bom.py`. Prices were seen 2026-12-21, before tax and most shipping. Items without a link are estimates.\n",
         "![Rolling chassis](../images/chassis.png)\n", "## Overview\n", "| Subsystem | Build or buy | Weight | Cost |", "|---|---|---|---|"]
    for g, n, _ in S.GROUPS:
        d = D[g]
        b = {i[1] for i in d[4]}
        m.append(f"| [{n}](#{n.lower().replace(',', '').replace(' ', '-')}) | {'both' if len(b) > 1 else 'build' if b == {'M'} else 'buy'} | {mass[g]:.0f} lb | ${sum(i[2] for i in d[4]):,}-{sum(i[3] for i in d[4]):,} |")
    m.append(f"| **Total** | | **{sum(mass.values()):,.0f} lb** | **${lo:,}-{hi:,}** |\n")
    for g, n, _ in S.GROUPS:
        job, must, how, watch, items = D[g]
        m += [f"## {n}\n", f"{job}\n", f"- **Must:** {must}", f"- **Low-cost choice:** {how}", f"- **Watch:** {watch}\n", "| Item | | Price | Note |", "|---|---|---|---|"]
        for it, bm, a, b, url, note in items:
            m.append(f"| {f'[{it}]({url})' if url else it} | {'build' if bm == 'M' else 'buy'} | ${a:,}{f'-{b:,}' if b != a else ''}{'' if url else ' est.'} | {note} |")
        m.append("")
    (ROOT / "docs" / "SUBSYSTEMS.md").write_text("\n".join(m))
    # viewer data: 1/180 in steps, int16, one buffer per colour within a subsystem
    out = []
    for g, n, c in S.GROUPS:
        by = {}
        for pg, _, _, _, ms in S.PARTS:
            if pg == g:
                for T, _, col in ms:
                    by.setdefault(tuple(round(min(float(x), 1), 2) for x in col), []).append(T)
        job, must, how, watch, items = D[g]
        P = np.concatenate([T.reshape(-1, 3) for v in by.values() for T in v])
        out.append(dict(id=g, name=n, color=c, lb=round(mass[g]), job=job, must=must, how=how, watch=watch, center=[round(float(x), 1) for x in (P.min(0) + P.max(0)) / 2],
                        items=[[i[0], "Build" if i[1] == "M" else "Buy", i[2], i[3], i[4], i[5]] for i in items],
                        mesh=[[list(k), base64.b64encode(np.round(np.concatenate(v) * 180).astype("<i2").tobytes()).decode()] for k, v in by.items()]))
    d = ROOT / "viewer"
    d.mkdir(exist_ok=True)
    (d / "model.js").write_text("window.MODEL=" + json.dumps(dict(scale=1 / 180, total=[lo, hi], groups=out)) + ";\n")
    print(lo, hi, round(sum(mass.values())), (d / "model.js").stat().st_size)


if __name__ == "__main__":
    main()
