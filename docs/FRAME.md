# Frame, concept revision C

An original faceted wedge: flat panels, hard creases and a low nose.

![Body idea](../images/body-concept.png)
![Body idea, rear](../images/body-concept-rear.png)
![Rear view](../images/frame-render-rear.png)
![Dimensions](../images/frame-dimensions.png)

> **Not a fabrication drawing.** No structural, crash, rollover or fatigue analysis has been done.

## Stock

| Tube | Use |
|---|---|
| 2 x 2 x 0.083 in square | Floor, sills, nose, tail, seat crossmembers |
| 1.5 x 1.5 x 0.083 in square | Posts and braces |
| 1.5 in OD x 0.095 in round DOM | Main hoop, pillars, roof, belt bar |

Total is about 295 lb before brackets and welds. Lengths are in [cut-list.csv](../cad/cut-list.csv), measured along centerlines. They are not trimmed or notched.

## Layout

- **Straight tubes:** every member is a straight cut except the main hoop, which has bends.
- **Main hoop:** leans back about 7 degrees behind the seats. It stays bent, not mitered, to avoid welded corners in the main rollover member.
- **Tail:** triangulated behind the hoop, with a sloping rear window and a cut-off end.
- **Windshield:** flat, between two straight 39 in pillars raked about 43 degrees.
- **Body:** flat panels that can be cut from sheet and folded or riveted. The outline is only a styling idea.
- **Doors:** drawn as panels only. There is no door frame, hinge or latch yet.
- **Tires:** drawn 20 in tall x 8 in wide.
- **Seats:** reclined to fit the low roof.
- **Battery box:** 40 x 16 x 5.6 in, across the car under both seats. A Ryobi 12Ah pack is about 5.1 in tall, so check that the docks fit.
- **Belts:** shoulder belts anchor to the bar behind the seats and lap belts to the floor structure. Brackets are not drawn.

## Revisions

| | A | B | C |
|---|---|---|---|
| Style | Upright | Curved | Faceted wedge |
| Height | 62 in | 59 in | 58 in |
| Length | 108 in | 127 in | 124 in |
| Tubing weight | 265 lb | 265 lb | 295 lb |
| Bent members | 3 | 14 | 1 |

Revisions A and B are in the git history.

## Check with a full-size mockup

PVC pipe or cardboard is enough. Sit in it before cutting tube.

- Headroom: the roof rails are about 56 in off the ground
- Shoulder and head clearance to the side windows, which lean in
- Upward view past the windshield header, especially to traffic lights
- View to the rear past the solid pillars; mirrors and camera must cover it
- Glare and wiper coverage on the raked glass
- Foot room between the front wheels

Panel edges and corners need to be rounded or hemmed so they cannot cut anyone.

## Still to design

- Suspension arms, spring and shock mounts
- Steering rack, column and pedals
- Rear axle, motor and torque mounts
- Belt anchors and gussets
- Side impact protection beyond the single side bar
- Door frames, hinges and latches
- Body and glass mounts

## Changing it

Main dimensions are at the top of [frame.py](../cad/frame.py). Then run:

```
pip install numpy opencv-python matplotlib
python3 cad/frame.py
```

This rebuilds the images, the cut list and `frame-rev-c.stl`. The STL is in inches. Its tubes overlap at the joints, so use it as a reference, not for toolpaths.
