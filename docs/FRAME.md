# Frame, concept revision A

![Rear view](../images/frame-render-rear.png)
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

- Battery box sits across the car under both seats. It is drawn 40 x 13 x 7.6 in, for eight Ryobi packs side by side.
- Shoulder belts anchor to the bar behind the seats, and lap belts to the floor structure. Anchor brackets are not drawn.
- The nose is narrow, so the front wheels can steer about 30 degrees.
- The windshield opening is flat, to suit flat laminated glass.
- The sides are open. Door mounts are not drawn.

## Still to design

- Suspension arms, spring and shock mounts
- Steering rack, column and pedals
- Rear axle, motor and torque mounts
- Belt anchors and gussets
- Side impact protection
- Body, glass and door mounts

## Changing it

Main dimensions are at the top of [frame.py](../cad/frame.py). Then run:

```
pip install numpy opencv-python matplotlib
python3 cad/frame.py
```

This rebuilds the images, the cut list and `frame-rev-a.stl`. The STL is in inches. Its tubes overlap at the joints, so use it as a reference, not for toolpaths.
