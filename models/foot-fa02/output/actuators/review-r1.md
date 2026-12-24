# FA-500-P pitch actuator, FA-02 re-skin: independent review, round 1

2026-12-21. A fresh reviewer who did not see the brief, source, work files or logs. I read only the "Actuators · pitch" section of `models/foot-fa02/NOTES.md`, for the run's proposed corrections.

**Scope:** the 91-piece FA-500-P bench build from Astra run 06a (commit dd43bf9), installed in the FA-02 foot. The ring and adapter are stand-ins.

**Evidence:** I rendered my own views from `snapshot.blend` (headless EEVEE, square pixels). They are the `r_*.png` files beside this review in `/private/tmp/claude-501/s/291210374913/scratchpad/reviews/foot-06a/`.

**Measurements in Blender:**

- **What I swept:** the actuator over pitch −20°, 0° and +20°, posed about both eyes:
  - the base group swings about the base pin;
  - the rod group also extends along the axis.
- **What I swept it against:**
  - the LG-01 cradle stand-in, which is what the run checked;
  - FA-401-L and FA-404-L;
  - the **07a rear frame**, which I loaded read-only from `reviews/foot-07a/snapshot.blend`, because this snapshot only carries the old LG-01 cradle.
- **Other sources:** the GLB header and node extras, `round-1/*.jpg`, and the playable bench definition `game/workshop/assets/pitch-actuator-definitions.json`.

**References:**

- `actuators.md` (FA-01 table plus the playable interface repair);
- the FA-02 structure sheet;
- the README look deltas: "ankle reads dark", "satin rods, not mirror chrome";
- `dimensions.md`: "no bronze accents" in the FA-02 look;
- the kit README.

The spec describes these as **electric screw actuators**, not hydraulics, so I judged mechanism credibility on that basis.

## Scores

| Part breakup (bench) | Mechanism credibility | Kit finish | Installed fit | Game-asset quality |
| :-: | :-: | :-: | :-: | :-: |
| **4** | **4** | **3** | **2** | **4** |

**Verdict: fixes first.** As a bench build it is good:

- the IDs match the game exactly;
- the parts read as a real drive train;
- the bolts and washers are K.Steel.

Two problems need fixing before it can install:

- **Finish.** The finish breaks the FA-02 ankle look in three places: a mirror-chrome rod, bright bronze rings at both eyes, and see-through gaps in the barrel.
- **Installed fit.** Both clearance FAILs are real, and the 07a frame makes the fit worse. The actuator itself should not move. The 07a cradle outrigger, the base-eye datum and the upper-plate relief should.

## 1. Part breakup for a bench build: 4

- **IDs match the game.** 91 nodes. Every ID in the game's pitch bench slots (90 slots plus the FA-513 root) exists in the GLB, with no extras or misses. Each node's extras carry the part ID, bench step (BP01–BP13) and motion group.
- **Breakdown:** 27 parts plus 32 M12 bolts and 32 W-12 washers, matching the 13 game pages from "Drive cartridge" to "Rod eye".
- **Distinguishable parts.** Each part has its own shape and finish (`round-1/01-exploded.jpg`):
  - motor cartridge, bronze-hubbed gearbox, split coupling, bearing;
  - Ø40 chrome screw, retainer, two split collars, bronze travelling nut;
  - slotted hollow rod, guide key, front guide, wiper, two gaskets;
  - two sensors with captive wiring, plug;
  - two eye housings with spherical bearings and circlips.
- **Stand reach:** 439 mm, inside the 550 mm stand sphere.

**Below 5:** the M12 × 30 / 40 / 50 bolts look alike at bench distance. That is normal hardware, but the manual pages must call out each length.

## 2. Mechanism credibility: 4

**Credible**

- **A real electromechanical drive line:** motor → gearbox → coupling → thrust bearing → retained screw → nut running inside the slotted rod → anti-rotation key → front guide and wiper.
- **Stroke and engagement:**
  - spans of 665.31 / 721.4 / 809.97 mm at +20° / 0° / −20°, matching the table (within the 640–860 limits);
  - 25 mm of nut engagement and 28 mm of guide overlap at both ends (`round-1/02-sections.jpg`);
  - my pose check agrees.
- **Details:** the end sensors run in a cable tray with captive wiring and a plug, and the rod eye is clamped with two bolts (`r_act_in.png`).

**The difference**

- **See-through gaps in the barrel.** Crescent and bow-tie openings in the barrel wall round the guide-key bracket and sensor clamps show daylight through the body (`r_act_window.png`; also the −20° section in `02-sections.jpg`). A sealed screw actuator can't have open windows onto its screw. Close them, or cap them with the key bracket.

## 3. Kit finish: 3

- **Correct:** every bolt and washer is K.Steel, matching the shells' convention. The barrel, caps and eyes are K.Frame, and the masks are present.
- **Mirror-chrome rod.** FA-518 is K.Chrome (metal .98, roughness .11) and renders near-white in every view (`r_act_out.png`, `r_inst_frame.png`). The look delta asks for satin rods, not mirror chrome.
- **Bronze rings at the eyes.** The exposed spherical-bearing liners at both eyes are K.Bronze. They read as two bright orange rings that look like ochre accents on a dark ankle. The FA-02 look says "no bronze accents". Bronze on internal parts (nut, gearbox hub, guide) is fine.
- **Ochre accents.** The FA-528 sensors, the FA-530 plug and the tick on the barrel label carry K.Ochre. These are small, but ochre belongs only to the toe and heel bands.
- **Heavy scratching.** Dense white scratches on the barrel read as worn rather than new. This is minor.

## 4. Installed fit: 2. Are the FAILs real, and who should move?

**Both FAILs are real.** The run measured against the **LG-01 stand-in cradle**. Against the **07a cradle and rail** the fit is worse.

| Clash | My measurement | Run's figure |
| --- | --- | --- |
| FA-510 barrel and FA-513 motor vs the **07a FA-103 cradle** | Intersecting at −20°, 0° and +20° (about 500–930 face pairs). The clash zone is X−610…−467, Y604–700, Z480–615: the 07a outrigger strut and its pad block sit where the barrel's rear end and the motor are (`r_inst_frame_side.png`). | Not checked: the run used the LG-01 cradle, 0.01 mm at neutral |
| FA-525 base eye housing vs the **07a FA-100-A rail top** | Intersecting at all angles. The housing bottom is at Z426 against the rail top at Z440, over Y763–836. | Not checked |
| FA-510 vs FA-401-L upper plate | Touching at neutral (Y519–526, Z703–710, at the arm's inner edge X−590); intersecting at +20°; 10.3 mm at −20°. | 0.27 mm at neutral: **agrees** |
| Ring, guard, FA-220-A stand-in | Clear (ring 36 mm or more, guard about 58 mm, FA-220-A 1 mm) | Agrees |

**Who moves**

- **The actuator: no.** Its eyes, stroke, game IDs and bench pages are right, and it is the most expensive thing to change.
- **The 07a cradle: yes.** This confirms my 07a finding. The pitch eye at (−540, 800, 480) sits 40 mm above the outer rail with no seat. A Ø128 eye housing centred 40 mm above a rail top cannot be seated by any clevis. The 07a outrigger also put its web inside the actuator envelope. The run's proposal, "relieve the cradle web near (−540, 713, 493)", addresses only the old LG-01 cradle and leaves the rail conflict.
- **The base-eye datum: yes, as a spec change.** The datum has to rise and move forward. For example, base eye at **(−540, 850, 540)** gives spans of **671 / 800 mm** at ±20°, inside 640–860. That leaves about 35 mm between the eye housing (radius about 64) and the rail top, enough for a hanging clevis bolted down to an outrigger pad. A larger rise needs a longer base-to-rod geometry, so check it against the 640–860 limits. The ring, guard and plate checks must then be re-run.
- **The upper plate: yes.** The tabled relief (X−620…−450, Y550…870) was drawn for the old packaging. At plate level (Z660–720) the swept envelope over ±20° spans **Y392–685, X−610…−460**. So the relief must extend rearward to about Y384, which means a bite of about 28 mm into the inner edge of the plate's outer arm (X−618…−590) over Y384–550, keeping the outer skin. This agrees with the run's "plate lip at (−590, 534, 700)" proposal. If the datum moves, re-derive it from the new sweep.

## 5. Game-asset quality: 4

- **Budget:** 91 nodes, 29 meshes (hardware instanced), 98,376 triangles. The barrel alone is 19.1k.
- **Kit contract:** kit materials only.
- **Weight:** heavy for one unit. Per the user's note, frame cost is for the later unification pass, not now.

## Fix list, at most 6 lines

1. Datum, for the coordinator and spec: move the pitch base eye up and forward, e.g. (−540, 850, 540), which gives 671 / 800 mm spans. Record it in `actuators.md` and `dimensions.md`, then re-pose the actuator and re-run the ring, guard and plate checks.
2. 07a cradle: route the outer outrigger outside the actuator's swept envelope plus 10 mm (currently it intersects at X−610…−467, Y604–700, Z480–615). Give it a pad above the new base eye for a hanging FA-220-A clevis that clears the rail.
3. Upper plate: extend the actuator relief rearward to about Y384 by cutting the inner edge of the outer arm to X≈−618 over Y384–550, keeping the outer skin. That gives 8 mm swept at the current datum; re-derive it if the datum moves.
4. Barrel: close the see-through gaps round the guide-key bracket and sensor clamps, so no daylight shows through the body at any stroke.
5. Finish: make the FA-518 rod satin (K.Steel or a satin chrome), not K.Chrome. Make the exposed eye-bearing faces K.Steel, keeping bronze only inside.
6. Finish: drop the K.Ochre on FA-528, FA-530 and the barrel label tick; use K.Grey or K.Gap so the ankle reads dark.
