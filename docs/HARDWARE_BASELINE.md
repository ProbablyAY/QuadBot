# Hardware baseline and evidence

Recorded 2026-12-14. Historical documentation is not a measurement of the current build. User statements about current hardware outrank historical figures; unresolved conflicts stay explicit.

## Sources

- S1: `OldPaper+Poster/A_Novel_Approach_for_GenAI_integrated_Quadruped__Copy_.pdf`, 11 pages. Page 2, Figure 3 was visually checked because hardware names are embedded in an image. Pages 3-6 describe mechanisms and failure modes; pages 10-11 describe spring-supported development and future work.
- S2: `OldPaper+Poster/Andrew Ye_ 2024-2025 Science Fair Combined (1).pdf`, one large poster. Visually checked Materials, Physical Solution Iterations, Results, and Adaptive Gait Generation panels.
- U1: Andrew's workspace setup request, 2026-12-14: current REV Control Hub + Expansion Hub, intended custom PCB with Raspberry Pi 5, mechanical V5 redesign.

| Item | Documented quantity/details | Evidence | Still needed for design |
| --- | --- | --- | --- |
| Motors | 8 goBILDA 12 V DC motors | S1 p2 Fig3; S2 Materials | Exact SKU, motor type, gear ratio, speed/torque curves, stall/continuous current, encoder wiring and voltage |
| Servos | 4 labeled "20kg" | S1 p2 Fig3; S2 Materials | Manufacturer/model, rated voltage, peak current, PWM/feedback interface, torque units and operating conditions |
| Compute | 1 Raspberry Pi 5 | S1 p2 Fig3; S2; U1 intended architecture | Actual board/accessories, verified supply and cooling budget, external interfaces |
| Current control | 1 REV Control Hub + 1 Expansion Hub | S1 p2 Fig3; S2; U1 current | Port mapping, wiring, control software and feedback configuration |
| Battery | Poster describes a simple 12 V battery | S2 Results | Chemistry/cells, maximum charged voltage, capacity, discharge limits, BMS, fuse and connector |
| Ranging | 1 REV Robotics distance sensor; 1 LiDAR sensor | S1 p2 Fig3; S2 Materials | Exact models, voltage and interface/address/bandwidth |
| Thermal | 1 MLX90640 thermal camera | S1 p2 Fig3; S2 Materials | Exact breakout board, wiring, interface and power requirements |
| Networking | 1 dual-band Wi-Fi dongle | S1 p2 Fig3; S2 Materials | Model, USB/power and physical clearance |
| Fabrication tool | Bambu Lab P1S | S1 p2 Fig3; S2 Materials | Workshop tool, not an onboard electrical load |

## Mechanisms and limitations

Four leg modules use two motor differential inputs; the poster also describes a servo joint for foot placement. Worm gearing and elastic counterbalancing were explored. Confirm V5 kinematics, axis signs, end stops and gear ratios from native CAD before deriving motion limits. Do not infer encoder feedback or exact transmission ratios from pictures.

S1 pp5-6 describes printed polymer hex-bore and tooth shear/wear. S1 pp10-11 documents spring-supported wheels and proposed drivetrain strengthening. Full body support and validated V5 torque capacity must not be assumed.

The poster describes a 15 A load-cell experiment without enough electrical context to establish individual motor stall current, driver rating or whole-robot current. Both electrical and mechanical loads require verified data.

## Hardware capture checklist (HW-001)

Record for each part: label/SKU, quantity, manufacturer datasheet URL/revision/access date, nominal and maximum voltage, continuous/peak current with duration/conditions, connector/mating part/pinout, wire gauge, feedback/interface levels, and evidence confidence. Capture existing REV port assignments and available software before migration. Andrew supplies missing labels/photos/data; live testing needs separate authorization.

No power budget or BOM should convert unknown values into assumed safe limits.

The paper (S1 p5 Fig12) calls the efficiency comparison an educated-guess model, whereas the poster describes a load-cell experiment. Preserve that distinction: these figures do not establish a validated driver-sizing envelope. S1 p9 Fig23 also notes incorrectly scaled LiDAR units in the ESP32 module; do not reuse the scan distances as calibrated measurements. ESP32 is mentioned in that sensor context, not confirmed as the future motor controller.
