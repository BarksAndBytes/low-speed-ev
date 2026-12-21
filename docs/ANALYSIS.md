# Engineering checks

First-order numbers from the scripts in [cad/](../cad/). They find problems early; they do not prove the car is safe. An engineer must review the frame, belts, brakes, steering and suspension.

![Results](../images/analysis.png)

## Weight and balance

| | Driver only | Two people |
|---|---|---|
| Total | 1,254 lb | 1,424 lb |
| Front / rear axle | 505 / 749 lb | 552 / 872 lb |
| Center of gravity height | 17.8 in | 18.1 in |
| Track / (2 x height) | 1.18 | 1.16 |

Riders are 170 lb, cargo 30 lb. Empty weight is about 1,054 lb, more than the earlier 905 lb guess. **Use 1,600 lb as the design rating**, replacing 1,500. The stability ratio is close to that of a typical SUV, so corner gently.

## Frame

Elastic beam model with assumed yield of 45 ksi for square tube and 55 ksi for round, both reduced for welding.

| Load | Stress, share of yield |
|---|---|
| 3 g bump, all wheels | 16% |
| One front wheel on a 3 g bump | 17% |
| 0.8 g braking / cornering | 7% / 9% |
| Roof: 1.5 x car weight on one corner | 72% |
| Belts: 3,000 lb shoulder plus 3,000 lb lap, each seat | 67% |
| Side: 2,000 lb at the side bar | 69% |

Twist stiffness is about 4,800 ft-lb per degree. Not covered: weld strength, tube-wall crushing, buckling, fatigue, bolted joints, and real crash behavior. The roof and belt loads borrow their size from car rules that do not bind this class.

**Fixed because of this model:** the shoulder-belt bar reached 155% of yield. It now has posts and braces at each anchor. The side post was upsized.

## Performance

At 140 A from eight packs. The motor curve is a guess until the maker's data is entered.

| Hill | Driver | Two people |
|---|---|---|
| Flat | 24 mph | 24 mph |
| 3% | 24 mph | 22 mph |
| 5% | 19 mph | 17 mph |
| 10% | 12 mph | 11 mph |

0-20 mph takes about 9 s alone and 10.5 s with two.

| 10-mile day | Energy | Range on 2.8 kWh usable |
|---|---|---|
| Mild, driver only | 1.2 kWh | 22 miles |
| Mild, two people | 1.3 kWh | 21 miles |
| Heater on, driver only | 1.7 kWh | 16 miles |

Real cold will cut battery capacity, which this does not include. Expect real figures to differ by 25% or more.

## Brakes

- Stop from 25 mph: about 57 ft at 0.7 g, including 0.75 s reaction time.
- Front brakes need about 54% of the work at that rate, near 640 psi and 52 lb at the pedal, before adding the rear circuit.
- With one circuit failed: about 80 ft, at the tires' limit.

Caliper and master cylinder sizes are assumed. Recalculate with the real parts.

## Steering and suspension

- 2 in of rack travel each way gives 25 degrees inner and 22 outer: about a 39 ft circle, close to ideal geometry.
- Front springs should be about 180 lb/in. Common 110 lb/in kart shocks would sag more than 5 in.
- Rear leaf springs should be about 105 lb/in each.
- Bump steer is up to 0.7 degrees at full travel. Longer tie rods or arms would lower it.
- Travel limits: 1.5 in up at the front, 2 in at the rear, with rubber bump stops. Beyond that the tire or axle touches the frame.

## Electrical

- 12 V loads total about 215 W, or 17 A. A 30 A converter covers it.
- With eight packs sharing 140 A, each gives 17.5 A. With one out, each gives 20 A.
- 2 AWG cable drops about 0.3 V at full current.
- A 12 Ah backup battery runs the lights for about an hour.

## Driver's view

Eye height is about 39 in. The driver first sees the road about 17 ft ahead of the nose, so small children and low objects close in front are hidden. A normal traffic signal is visible from about 60 ft back.

## Collision check

[clearance.py](../cad/clearance.py) looks for parts that touch, with the wheels turned and the suspension moved. It led to these changes:

- Front axle moved 3 in forward; nose rails narrowed
- Shock mounts changed to a portal over the nose
- Steering shaft and brake cylinders moved clear of the frame

## Run it

```
pip install numpy scipy opencv-python matplotlib
cd cad
python3 frame.py && python3 structure.py && python3 subsystems.py && python3 analysis.py && python3 bom.py
python3 clearance.py      # about 2 minutes
```
