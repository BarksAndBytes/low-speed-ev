# Frame, concept revision B

![Rear view](../images/frame-render-rear.png)
![Body idea](../images/body-concept.png)
![Dimensions](../images/frame-dimensions.png)

> **Not a fabrication drawing.** No structural, crash, rollover or fatigue analysis has been done.

## Stock

| Tube | Use |
|---|---|
| 2 x 2 x 0.083 in square | Floor, sills, nose, tail, seat crossmembers |
| 1.5 x 1.5 x 0.083 in square | Posts and braces |
| 1.5 in OD x 0.095 in round DOM | Main hoop, pillars, roof, belt bar |

Total is about 265 lb before brackets and welds. Lengths are in [cut-list.csv](../cad/cut-list.csv), measured along centerlines. They are not trimmed or notched.

## Layout

- **Side arcs:** each side has one continuous line from nose, over the windshield and roof, to a cut-off tail. Each is about 13 ft of tube, so plan on a splice or a bending shop.
- **Main hoop:** leans back about 7 degrees behind the seats.
- **Windshield:** the pillars have a straight section about 31 in long, raked about 43 degrees, so the glass can stay flat.
- **Seats:** reclined to fit the lower roof.
- **Side bars:** low bars sweep from dash to hip. You step over them.
- **Battery box:** 40 x 16 x 5.6 in, across the car under both seats. A Ryobi 12Ah pack is about 5.1 in tall, so check that the docks fit.
- **Belts:** shoulder belts anchor to the bar behind the seats and lap belts to the floor structure. Brackets are not drawn.
- **Nose:** narrow, so the front wheels can steer about 30 degrees.

## Changes from revision A

| | A | B |
|---|---|---|
| Height | 62 in | 59 in |
| Length | 108 in | 127 in |
| Frame weight | 265 lb | 265 lb |
| Side structure | Separate straight pieces | Continuous curves |

Revision A is in the git history.

## Check with a full-size mockup

Tape or cardboard is enough. Sit in it before bending tube.

- Headroom: the arcs are about 57 in off the ground above the seats
- Upward view past the windshield header, especially to traffic lights
- Glare and wiper coverage on the raked glass
- Getting in over the side bar
- Foot room between the front wheels

## Still to design

- Suspension arms, spring and shock mounts
- Steering rack, column and pedals
- Rear axle, motor and torque mounts
- Belt anchors and gussets
- Side impact protection beyond the single side bar
- Body, glass and door mounts

## Changing it

Main dimensions are at the top of [frame.py](../cad/frame.py). Then run:

```
pip install numpy opencv-python matplotlib
python3 cad/frame.py
```

This rebuilds the images, the cut list and `frame-rev-b.stl`. The STL is in inches. Its tubes overlap at the joints, so use it as a reference, not for toolpaths.
