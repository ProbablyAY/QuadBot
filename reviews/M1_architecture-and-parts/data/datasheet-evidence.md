# Datasheet values used in M1

Pages are PDF pages. The PDFs are not in the bundle; use the links. All values were read from the manufacturer files on 2026-12-22 unless marked.

| Part | Value used | Where |
| --- | --- | --- |
| [DRV8245-Q1](https://www.ti.com/lit/ds/symlink/drv8245-q1.pdf), SLVSFJ1E | VM 40 V absolute maximum; 4.5 to 35 V recommended | p11, p12 |
| | On-resistance 15.6 + 15.2 mohm at 25 C; 30.4 mohm each at 150 C | p14 |
| | RthJA 41.3 C/W; PWM up to 25 kHz | p12 |
| | Trip reference level 4: 2.08 / 2.31 / 2.54 V; mirror 6400, 5 %; driver OCP 32 to 64 A | p17 |
| | At 85 C on a 40 x 40 mm 4-layer 2 oz board: 4.8 A DC and 7.7 A for 10 s with PWM; without PWM 5.9 A DC, 8.9 A 10 s, 10.8 A 1 s | p19, Table 6-1 |
| | Current sense covers drive current only; trip drives both outputs high for the off time | p38, p39 |
| | EN low with nSLEEP high and DRVOFF low: both outputs high (brake) | Table 7-4 |
| [LM61460-Q1](https://www.ti.com/lit/ds/symlink/lm61460-q1.pdf), SNVSB70F | 3 to 36 V input, 42 V absolute maximum; AFS suffix is forced PWM, spread spectrum | p5, p3 |
| | Enable 1.263 V, 5 %; hysteresis 24 / 28 / 32 % | p6 |
| | Feedback 1 %; high-side limit 8.9 / 10.3 / 11.5 A | p7, p6 |
| | 22 uF ceramics + 470 uF 100 mohm electrolytic output at 400 kHz; 100 nF at each VIN and PGND pair | p33 Table 10-4, p34 |
| [LMR36510](https://www.ti.com/lit/ds/symlink/lmr36510.pdf), SNVSBD7B | 4.2 to 65 V input, 1 A | p1 |
| [TLV755P](https://www.ti.com/lit/ds/symlink/tlv755p.pdf), SBVS320D | 500 mA, 5.5 V input maximum | p1 |
| [TLV7031](https://www.ti.com/lit/ds/symlink/tlv7031.pdf), SLVSE13J | Offset 8 mV maximum, hysteresis 2 / 7 / 17 mV | p8 |
| [THVD1451](https://www.ti.com/lit/ds/symlink/thvd1451.pdf), SLLSEY3E | 3 mA maximum quiescent | p10 |
| [CSD18563Q5A](https://www.ti.com/lit/ds/symlink/csd18563q5a.pdf), SLPS444C | 60 V; 10.8 mohm maximum at 4.5 V; 146 mJ avalanche | p1, p3 |
| [Bourns SRP1265A](https://www.farnell.com/datasheets/2059704.pdf) | 6.8 uH: 11.5 mohm maximum, 11.5 A rms, 18 A saturation (20 % drop) | p1 |
| [Vishay CW](https://www.vishay.com/docs/30215/cw.pdf) | CW005: 5 W; 10 x rated power for 5 s | p1, p2 |
| [Phoenix MKDS 1,5/2-5,08](https://www.farnell.com/datasheets/2138244.pdf) | 17.5 A nominal (2016 file); 10 A CSA | p1, p4 |
| [goBILDA 5000-0002-4008](https://www.gobilda.com/content/spec_sheets/5000-0002-4008_spec-sheet.pdf) | 0.25 A no load, 9.2 A stall at 12 V | p1 |
| [DS3235-270](https://hajim.rochester.edu/me/sites/kelley/me240/DS3235-270_datasheet.pdf) | 1.9 / 2.1 / 2.3 A stall at 5 / 6 / 7.4 V | p3 |
| SMCJ15A (Diodes Inc. and Littelfuse) | 15 V standoff, 16.7 to 18.5 V breakdown, 24.4 V at 61.5 A | LCSC listing and December 2026 parts report, not re-read |
| Chemi-Con APSG250ELL471MJB5S | 14 mohm, 5 A rms at 100 kHz | DigiKey listing text only |
| XT90PW-M | 30 A | LCSC listing text only |
