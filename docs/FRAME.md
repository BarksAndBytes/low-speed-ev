# Frame, concept revision F

An original faceted wedge: flat panels, hard creases and a low nose.

![Body idea](../images/body-concept.png)
![Body idea, rear](../images/body-concept-rear.png)
![Rear view](../images/frame-render-rear.png)
![Dimensions](../images/frame-dimensions.png)

> **Not a fabrication drawing.** Only the screening checks in [ANALYSIS.md](ANALYSIS.md) have been done.

## Stock

| Tube | Use |
|---|---|
| 2 x 2 x 0.083 in square | Floor, sills, nose, tail, seat crossmembers |
| 1.5 x 1.5 x 0.083 in square | Posts and braces |
| 1.5 in OD x 0.095 in round DOM | Main hoop, pillars, roof, belt bar |

Total is about 310 lb before brackets and welds. Lengths are in [cut-list.csv](../cad/cut-list.csv), measured along centerlines. They are not trimmed or notched.

## Layout

- **Straight tubes:** every member is a straight cut except the main hoop, which has bends.
- **Main hoop:** leans back slightly behind the seats. It stays bent, not mitered, to avoid welded corners in the main rollover member.
- **Tail:** triangulated behind the hoop, with a sloping rear window and a cut-off end.
- **Windshield:** flat, between two straight 33 in pillars raked about 30 degrees from horizontal.
- **Body:** flat panels that can be cut from sheet and folded or riveted. The outline is only a styling idea.
- **Doors:** drawn as panels only. There is no door frame, hinge or latch yet.
- **Tires:** drawn 20.5 in tall x 8 in wide.
- **Seats:** mounted to the floor and reclined about 29 degrees, with legs stretched forward.
- **Battery bay:** a steel box behind the seats, above and behind the rear axle, drawn 10.5 x 23.2 x 10.6 in. It holds eight packs as two shelves of four, side by side, each sliding rearward off its dock. You reach it through a top-hinged, lockable hatch in the tail panel. It sits on two square tubes across the tail rails (*Bay cross front* on short posts, *Bay cross rear*), about 9 in ahead of the tail panel. The center tunnel now holds the controller, contactors, converter and 12 V battery. See [BATTERY.md](BATTERY.md).
- **Belts:** shoulder belts anchor to the bar behind the seats and lap belts to the floor structure. Each shoulder anchor is braced to the deck and tail.
- **Headlamps:** in pods over the front wheels, because New Hampshire requires them at least 24 in up.

## Revisions

| | A | B | C | D | E | F |
|---|---|---|---|---|---|---|
| Style | Upright | Curved | Faceted wedge | Lower wedge | D with subsystems fitted | E with rear battery bay |
| Height | 62 in | 59 in | 58 in | 48 in | 48 in | 48 in |
| Length | 108 in | 127 in | 124 in | 128 in | 131 in | 131 in |
| Wheelbase | 75 in | 75 in | 75 in | 80 in | 83 in | 83 in |
| Ground clearance | 6 in | 6 in | 6 in | 5 in | 5 in | 5 in |
| Tubing weight | 265 lb | 265 lb | 295 lb | 290 lb | 310 lb | 318 lb |
| Bent members | 3 | 14 | 1 | 1 | 1 | 1 |

Revisions A to D are in the git history.

## Check with a full-size mockup

PVC pipe or cardboard is enough. Sit in it before cutting tube.

- Headroom. Rough estimate from typical proportions, seat as drawn:

  | Rider | Gap to roof tubes |
  |---|---|
  | 5 ft 8 in | 4.5 in |
  | 5 ft 10 in | 3.5 in |
  | 6 ft 0 in | 2.5 in |
  | 6 ft 2 in | 1.5 in |

- Head clearance to roof tubes in a bump or crash; tubes near heads need rated padding
- Leg length and pedal position
- Climbing in and out of a seat about 9 in off the ground
- Shoulder and head clearance to the side windows, which lean in
- Upward view past the windshield header, especially to traffic lights
- View to the rear past the solid pillars; mirrors and camera must cover it
- Glare and wiper coverage on the raked glass
- Foot room between the front wheels

Panel edges and corners need to be rounded or hemmed so they cannot cut anyone.

## Still to design

- Exact brackets, once real parts are measured
- Belt anchor plates and gussets
- Door frames, hinges and latches in detail
- Side impact protection beyond the single side bar

## Changing it

Main dimensions are at the top of [frame.py](../cad/frame.py). Then run:

```
pip install numpy opencv-python matplotlib
python3 cad/frame.py
```

This rebuilds the images, the cut list and `frame-rev-e.stl`. The STL is in inches. Its tubes overlap at the joints, so use it as a reference, not for toolpaths.
