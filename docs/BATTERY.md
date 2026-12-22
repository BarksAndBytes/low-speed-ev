# Battery plan: Ryobi 40V

**Decision:** use Ryobi 40V packs, pending the bench test below.

"40V" is the full-charge figure. The nominal voltage is 36 V, so this is a **36 V system**. It does not suit a 48 V motor kit or a 72 V GEM drivetrain.

## Sizing

Per 12Ah pack: [432 Wh](https://images.thdstatic.com/catalog/pdfImages/0f/0fc4af0e-82a3-4a16-9ab6-a0305955b728.pdf), [$359](https://www.ryobitools.com/products/46396040428), 6.5 lb.

| Packs | Usable energy (80%) | Power at 20 A each | Cost |
|---|---|---|---|
| 6 | 2.1 kWh | 4.3 kW | $2,154 |
| **8** | **2.8 kWh** | **5.8 kW** | **$2,872** |
| 12 | 4.1 kWh | 8.6 kW | $4,308 |

Estimated need with two people, from the battery (see [ANALYSIS.md](ANALYSIS.md)):

| Case | Power |
|---|---|
| 24 mph, flat | about 2.8 kW |
| 17 mph, 5% grade | 5 kW, the limit |
| 11 mph, 10% grade | 5 kW, the limit |

A 10-mile day needs an estimated 1.2-1.3 kWh, or 1.7 kWh with the heater on. Eight packs are sized for current more than range.

20 A per pack is a cautious assumption, not a Ryobi rating. One builder saw [6Ah packs shut off at 22-24 A](https://endless-sphere.com/sphere/threads/ryobi-40vs-what-works-and-doesnt.111270/). No 12Ah figure was found.

## Known drawbacks

- **Off-label use.** Ryobi says to use the packs [only with its own 40V products](https://www.manualslib.com/manual/3426002/Ryobi-Ry40240.html?page=47). Expect no warranty support, and ask the insurer.
- **Cost.** About $0.83 per Wh, against about $0.15 for a 48 V 100 Ah LiFePO4 pack.
- **Cold.** Ryobi's charger manual says not to use, store or charge packs [below 50°F, or store them in vehicles](https://images.thdstatic.com/catalog/pdfImages/bd/bdf1ef24-77aa-45fb-bff8-4aeb816fe508.pdf). Carry them indoors.
- **Shutdown.** Any pack can switch itself off without warning.

![Rear battery bay](../images/battery-bay.png)

## Design rules

1. Packs in **parallel only**. Never in series: when one pack's protection opens, it can see the whole string's voltage.
2. One fuse and one ideal-diode module per pack, so packs cannot charge each other. Rate both for at least 60 V DC.
3. **Turn regenerative braking off.** The diodes block it, and the voltage could damage the controller. The mechanical brakes must do all the stopping.
4. Limit the controller to 140 A, so seven packs can carry the load if one drops out.
5. Run lights, brake lights, horn, wiper and alert sounder from a **separate 12 V battery**, so they survive a drive-battery shutdown.
6. Main fuse, contactor and a disconnect the driver can reach.
7. Put packs in the **rear bay**: a closed 16 ga steel box behind the seats, reached through a lockable hatch in the tail. Seal it from the cabin, vent it to the outside under the car, and keep the main fuse inside it. Packs must lock onto their docks, so they cannot slide out under hard braking or a bump. A rear impact reaches the bay first, so keep the 9 in of tail structure behind it and do not carry hard cargo in the tail.
8. Charge only on the charger made for the packs, with the packs out of the car. Do not open or modify packs.

Common hobby adapters use [14 AWG wire and a 30 A fuse](https://www.amazon.com/TPDL-Adapter-Lithium-ion-Connector-Robotics/dp/B0CDGN64HG). Use heavier wire and check terminal temperature.

## Knock-off packs

You plan to use Ryobi-compatible packs from other makers. They fit the same docks, but:

- Cell brand, protection board and real capacity are unknown. Labeled capacity is often higher than what the pack delivers.
- Their current cutoff may be lower than a genuine pack's. The design needs about 17.5 A per pack with eight packs, and 20 A with one out.
- All packs in the car should be the same brand, model and age. Mixed packs share current unevenly even with the diodes.
- Charge them out of the car, on a nonflammable surface, with a smoke alarm nearby, and not unattended or overnight. Do not charge below 50°F.
- Retire any pack that swells, gets hot at rest, or loses more than 20% of its tested capacity.
- The bay holds at most eight. With fewer packs or lower real capacity, lower the controller's battery-current limit to about 17.5 A x packs, and expect less range and slower hill speeds.

## Bench test before filling the bay

Outdoors, on a nonflammable surface, attended, with an electronic load or resistor bank:

1. Run one pack at 10, 15, 20 and 25 A. Log voltage, pack temperature and terminal temperature.
2. Record the current and time at which it shuts off, and how it resets.
3. Run 20 A to cutoff and record the energy delivered.
4. Repeat with two packs through diodes and confirm they share current.

**Pass:** 20 A continuous with no shutdown, terminals under 140°F, and at least 80% of the labeled energy (volts x Ah) delivered. Test every pack you plan to use, not just one, and record each result in this file.

## Fallback

If it fails, use a [48 V 100 Ah LiFePO4 pack](https://www.walmart.com/ip/16000652041) at about $780. The Ryobi packs can still help: a Ryobi 40V power inverter could run its charger within that charger's wattage limit.
