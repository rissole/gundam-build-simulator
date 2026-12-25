# Leg model briefs

The leg models, in the order the build needs them; all are modelled and accepted. Each brief was
one Astra run in the format of
[Astra ways of working](../../game/astra-ways-of-working.md). What each step lacks
is in the [build audit](../build-audit.md).

| # | Parts | Geometry today | Unlocks | Brief |
| --- | --- | --- | --- | --- |
| 1 | Shin LG-100-L; calf stays LG-482-L, LG-483-L, LG-480 ×2 | Shin: old LG-01 beam. Stays: nothing | A13–A18, A21–A25: side shells, front plate, kneecap | [Modelled](01-shin-and-calf-stays.md) |
| 2 | Cradle LG-440, hanger rails LG-444 ×2, rings LG-441 ×2, heat shield LG-442 | Cradle: LG-01. Rest: nothing | C01–C05, A26–A29: shroud and bridge panel | [Modelled](02-thruster-cradle.md) |
| 3 | Spar LG-120-L, collar LG-125 ×2, carriers LG-240-L, LG-242-L, LG-244-L | LG-01, except LG-125: nothing | H01–H03, H08, S13; the thigh brackets then touch the spar | [Modelled](03-spar.md) |
| 4 | Knee cylinder pieces LG-341…344 and LG-347…354, brackets LG-345-A/-B and LG-346-A/-B, pins LG-P95280 ×4, keepers LG-K95 ×4 | Whole cylinder and brackets: LG-01. Pieces and pins: nothing | Bench cylinder steps, K01–K10, A00 | [Modelled](04-knee-cylinders.md) |
| 4b | Knee cylinder works LG-355…365: seals, wear and magnet rings, check valve, port plugs, grease nipples; their grooves and holes in LG-341…344 and LG-349 | Nothing | Bench cylinder steps | [To run](04b-knee-cylinder-works.md) |
| 5 | Thruster pieces LG-451…455-B (two units); rings LG-441 ×2 with raised bolt seats | Whole engine: LG-01. Pieces: nothing | Bench thruster steps, E01–E06 | [Modelled](05-thrusters.md) |
| 6a | Thigh services and knee crossover: LG-250-L, LG-255, LG-256 ×2, LG-230, LG-500…505 (LG-502-A/-B), LG-510, LG-511, LG-520-A/-B/-C | LG-250, LG-255 and LG-230: LG-01, in the wrong place. Rest: nothing | H04, H05, C04, V01–V10, V12 | [Modelled](06a-thigh-services.md) |
| 6b | Shin services: LG-513, LG-512, LG-521 ×4, LG-506-A/-B | LG-513: stand-in. Rest: nothing | S05, V11, V13, V14, E03, E06 | [Modelled](06b-shin-services.md) |

The right leg mirrors the left models, so it needs part numbers but no new run.
Briefs 1–3 also drill the shin, cradle and spar for briefs 6a and 6b. Brief 4 drills
the knee cylinder brackets' holes in the shin and spar, with a script that later runs on their own files; brief 5 raises the ring bolt seats the same way.
Briefs 2 and 3 don't depend on each other; brief 2 uses the finished shin.

**Where the shin socket LG-513 goes.** No design document gives a position, so it
comes from the mating part. The foot's finished harness FA-605-L parks its shin
plug with the mating face at (0.343, 0.015, 1.410), body toward +Y
(`fa02_identity_map.harness_route`; the plug mesh in `foot-fa02-frame.glb` starts
at that Y, centred on that X). The game puts its socket 34 mm behind the face,
centred at (0.343, −0.019, 1.410), opening toward +Y. LG-513 keeps that centre.
The shin model still carries a stand-in LG-513, used in the game; brief 6b's socket replaces it, so
drop the stand-in from the shin when that model goes in.
Its four-bolt land on the shin's inner face is our choice: centred on the same Y,
above the ankle flange and clear of the flange bolts' socket space.
