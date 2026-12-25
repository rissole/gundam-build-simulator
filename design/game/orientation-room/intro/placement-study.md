# Builder wreck and backup manual · placement study

**Move the straight stair 1.30 m north.** Start at the south edge of the main deck. Put the fallen torso just beyond the new runout and the red case on the west wall. The player walks toward the book, then turns left past the broken arm into Foot Bay. Keep the wreck solid, static and untargetable.

**Pass for fit, pickup and both aimed sightlines. Fail for an automatic opening reveal.** The player must turn south. A fall down the flights fits the scene. A vertical drop from the balcony does not.

[Plan and section](placement-study.svg) · [Parent study](../spatial-study.md) · [Built geometry](../../../../models/orientation-room/README.md) · [Crane study](../../crane-hook-ride/spatial-study.md) · [Regenerate](placement_study.py) with `python3 design/game/orientation-room/intro/placement_study.py`. World metres, X east, Y up, Z south. Pairs are X,Z. Study only.

## Why move the stair

**Fail · existing toe 15.86, runout through 17.86.** There is 1.50 between Foot Bay and structural stock, 1.20 with 0.15 on both edges. West of Foot Bay the lined wall leaves 2.27 across, already occupied by the stair. West of stock it leaves 2.52, interrupted by the Z 19 base. Even turning a solid 4 × 3 box leaves at least 3 m on its short axis. In the cross aisle the fork boarding deck starts at Z 16.75. A full rectangle fails even with the revised stair.

For the individual scatter below the old pad intersects **Torso, Base, Panel C** and the case. The torso overlaps it by 0.58 across and 1.00 along Z. To leave 0.15 at its front the old end must retreat at least 1.15. The case needs 1.22 of retreat at the same margin. Removing the 1.30 return is the smallest simple change tested that preserves both flights and flats as units. No bay, spawn, column or crane stop moves.

## Stair and fall

- **Pass · pitch.** Keep X -13.65…-11.85, 1.64 clear inside the rails. Keep 14 × 0.18 rise / 0.27 going twice. Flush hidden ramps descend +Z from (Z,Y) (5.00, 5.04) to (8.78, 2.52) and (10.78, 2.52) to (14.56, 0). Pitch 33.69°, 11.31° below 45°. Keep the 2.00 landing and 2.00 runout through Z 16.56. The 0.52 body has 1.12 spare across. Keep the underside closed.
- **Pass · overhead.** Move landing posts to Z 8.90 and 10.66. Translate the three flight/turn fittings and under-landing light with the stair. Remove the table, book and table light above. Least clearance over high tread edges is 18.16 to layout steel, 9.66 to the duct and **2.48** to the lower fitting against 2.10 required. Keep the existing tray recess. The flight guard envelopes leave 0.04 to the dado. The original north deck guard still clears the Z 1 column by 0.17.
- **Continuous guard.** Run both south tubes from (−10.99, 4.96) via (−11.42, 5.16) to the stair post (−11.89, 5.00). Bow them outward 0.20 with a scuff on the inside. Keep the 0.55 midrail, 1.10 top and continuous collision across the chord and into the flight guard. Keep the stair mouth open. Use a wall bracket in place of the first west post foot. Wall-mount the west handrail at X −13.78 at the head, tapering to −13.61 at the landing. Keeping the first post and tube at −13.61 clips the door ray.
- **Fail · direct drop.** The kink is 12.54 horizontally from the wreck centre for a 5.04 descent. No balcony edge sits vertically above usable debris space here. Suggest a glancing impact at the stair mouth, a tumble down the two flights and a skid 3.14 past the toe. Align scrape marks with +Z and let the detached tool travel east. The rail stays intact. The fall has no dynamics simulation.

## Floor placement

**Pass · separate solids.** The overall scatter spans 4.10 × 3.00, centred at (-11.55, 0.60, 17.70). Keep every mesh and its collision inside its own box, bottom Y 0. Empty corners and the opening between Arm A and Tool A matter. A single hull would block stock, the column and boarding.

| Piece | X | Z | Top Y |
|---|---|---|---:|
| Torso | -12.43…-11.45 | 16.86…17.97 | 1.20 |
| Head | -11.42…-11.07 | 16.66…17.13 | 0.57 |
| Base | -13.32…-12.52 | 17.81…18.36 | 0.66 |
| Arm A | -11.65…-11.21 | 16.21…16.58 | 0.35 |
| Tool A | -9.83…-9.50 | 16.20…16.43 | 0.25 |
| Arm B | -12.17…-11.47 | 18.04…18.36 | 0.39 |
| Tool B | -11.90…-11.53 | 18.45…18.91 | 0.24 |
| Panel A | -11.37…-11.08 | 17.19…17.30 | 0.09 |
| Panel B | -13.41…-12.97 | 18.63…19.20 | 0.10 |
| Panel C | -13.13…-12.67 | 16.96…17.58 | 0.11 |

**Pass · backup case.** Mount on the 0.08 lining, facing +X. Centre (-13.645, 1.30, 17.14), width along Z 0.70, depth 0.25, height 0.90. Front at (-13.52, 1.30, 17.14), 0.422 minimum from debris. Stand the 0.35 × 0.45 book upright with 0.12 depth, centre (-13.60, 1.30, 17.14), just behind flush glass. Keep the red rim shallow for the oblique approach. Put the pickup point on the pane. Leave no intervening opaque collider.

**Pass · walk.** From the toe follow (-12.75, 14.56) → (-12.75, 15.65) → (-10.00, 15.65) → (-10.00, 3.40) → (-6.00, 3.40). Stop at the second point to take the book, then head east and north. The swept 0.52 × 1.71 player box has 0.290 minimum spare against fixed obstacles, debris and case, excluding supporting surfaces and floor paint. The approach starts on the centreline between the rail ends. From Z 15.65 branch down X −10.50 to the fork step at Z 17.50 with 0.310 spare. Use the east side to pass the wreck. The wall side ends at the debris.

## What the player sees

Angles from east toward south, depression positive. Door and rail aim at the scatter centre inside the torso. Toe and pickup aim at the glass centre. First hits exclude the target itself.

| Eye | X,Y,Z | Yaw | Down | Distance | Ray |
|---|---|---:|---:|---:|---|
| Door | -14.00, 6.67, 3.20 | 80.4° | 22.4° | 15.91 | Pass |
| Rail | -11.33, 6.67, 1.83 | 90.8° | 20.9° | 16.99 | Pass |
| Toe | -12.75, 1.63, 14.56 | 106.6° | 7.0° | 2.71 | Pass |
| Pickup | -12.75, 1.63, 15.65 | 117.3° | 11.1° | 1.71 | Pass |

**Fail · first frame facing east.** At the fully raised leaf (4.0 s, bottom Y 8.54), a level 75° vertical view at 16∶9 covers ±53.8° horizontally. The doorway bearing misses by 26.7°. Even the nearest angular corner of the scatter is at 70.9°. From the earlier lever stance (−16, 6.67, 5.40) the south wall blocks the ray outright. Door timing does not fix that. A player already looking down the stair from the threshold can see it. Keep free look and treat the turn as part of discovery, or revisit the room axis if the first frame is essential.

**Pass · after turning.** At the door the unobstructed top-centre samples are Torso, Head, Arm A. At the rail they are Torso, Head, Base, Arm A, Panel C. Include other debris as occluders for these samples. The centre ray enters the torso first from both eyes. Before occlusion the scattered pieces span only 17.7° from the door and 15.0° from the rail. Turn the pale chest and the detached sensor up toward the viewer. The [concept views](README.md) frame them much larger.

The built north tube at Z 1.49 clips the Workbench 1 centre in both old and revised rail checks (the earlier schematic used 1.45). Z 1.88 clears that bench. No new losses among the eleven original targets.

**Fail · immediate pickup.** The case is 0.36 beyond 2.35 at the toe, visible 16.6° right of the descent. **Pass** after 1.09 on the flat. With eye Y 1.63, the book centre is 1.75 away, the farthest glass corner 2.14. All four corner rays clear at both stations. The face spans 4.3° at the toe and 11.3° at pickup. The ray to the book centre passes 0.107 inside the near edge of the glass at the toe and 0.210 at pickup. Keep the flush rim within 0.05 so the book centre reads even at that angle.

## Minimum gaps

**Pass · fixed.** Shortest 3D box separations. Structure includes revised stair, runout, balcony, supports and fittings. Exclude supporting floor, intentional structure-to-west-wall contacts and the case back against its lining. The shell behind the lining is included for the case. Floor reserves use Y 0. The seven layout zone IDs carry no bounds. Their equipment is checked through world-transformed solids and route envelopes.

| Existing geometry | Wreck | Case | Structure |
|---|---:|---:|---:|
| Layout except floor (601) | 0.200 | 0.080 | 0.170 |
| Collision subset (539) | 0.200 | 0.080 | 0.170 |
| Runout, full width | 0.200 | 0.230 | — |
| Stair, posts and deck | 1.037 | 1.610 | — |
| Walkway to Y 2.10 | 11.200 | 11.790 | 0.930 |
| Foot Bay floor | 0.200 | 2.330 | 0.270 |
| Both rigs and stores | 1.400 | 5.434 | 3.343 |
| Structural stock floor | 0.200 | 2.424 | 1.115 |
| Z 19 column, sleeve and base | 0.200 | 1.410 | 2.040 |
| Remaining bays | 7.250 | 11.302 | 4.155 |
| Hall shelving, headers and benches | 15.564 | 16.292 | 2.264 |
| Ropes ±1.50 | 18.596 | 22.084 | 20.758 |
| Lift shafts | 11.501 | 14.683 | 13.502 |
| Access decks and hardware | 16.498 | 18.857 | 17.600 |
| Spawn | 12.952 | 15.003 | 5.639 |

**Pass · all 31 routes.** Values below already include **0.15 per moving face**. Closest rig is the empty fork rider against Tool A, 0.320 raw / 0.170 padded. The extra pedestrian check at its gate gives 0.329 / 0.160. Closest load is the left shin against the torso, 0.536 / 0.365. Columns give independent minima. The last column identifies the wreck pair only.

| Sweep | Wreck | Case | Structure | Route / piece |
|---|---:|---:|---:|---|
| Aligned, lift and carry | 0.365 | 1.925 | 1.070 | shin / Torso |
| Empty stops and transfer | 0.170 | 3.620 | 1.731 | fork / Tool A |
| Capture windows | 1.590 | 1.680 | 0.818 | fork / Torso |
| Board and exit steps | 0.160 | 2.610 | 1.079 | fork / Head |
| Hook | 1.374 | 3.766 | 2.660 | right_foot / Tool A |
| Mast cable | 1.585 | 4.064 | 2.950 | right_foot / Tool A |
| Spreader | 0.717 | 3.134 | 2.330 | right_foot / Tool A |
| Stowed gear | 0.436 | 2.926 | 2.085 | right_foot / Tool A |
| Lower lines | 1.243 | 3.063 | 2.551 | shin / Torso |
| Load | 0.365 | 2.236 | 1.820 | shin / Torso |
| Hanger | 0.878 | 2.161 | 1.337 | right_foot / Tool A |
| Rider and deck | 0.170 | 1.680 | 0.818 | fork / Tool A |
| Rotating arms | 10.758 | 14.159 | 12.012 | left_arm / Tool A |
| Arm upend capture | 12.594 | 16.614 | 13.964 | left_arm / Tool A |
| Live hip windows | 6.750 | 10.770 | 8.344 | pelvis / Tool A |
| Bridge and trolley | 21.525 | 20.978 | 13.395 | overhead / Torso |

### Per route · padded minima

| # | Task | Wreck | Case | Structure | Limiting wreck phase / element |
|---:|---|---:|---:|---:|---|
| 1 | `pelvis` | 6.750 | 10.770 | 6.520 | capture / live hip window |
| 2 | `foot` | 7.132 | 7.785 | 0.852 | capture / rider |
| 3 | `shin` | 0.365 | 1.828 | 1.820 | route / load |
| 4 | `fork` | 0.160 | 1.680 | 0.818 | access / gate walk |
| 5 | `spar` | 1.710 | 5.550 | 3.908 | empty / stowed |
| 6 | `right_foot` | 0.436 | 4.215 | 2.340 | empty / stowed |
| 7 | `right_shin` | 1.756 | 3.890 | 3.120 | route / load |
| 8 | `right_fork` | 3.197 | 5.620 | 4.584 | empty / stowed |
| 9 | `right_spar` | 6.182 | 9.693 | 6.520 | route / load |
| 10 | `chest_store` | 5.117 | 5.673 | 2.933 | route / load |
| 11 | `chest` | 6.818 | 10.875 | 6.520 | empty / stowed |
| 12 | `core_store` | 5.464 | 6.928 | 4.452 | route / load |
| 13 | `core` | 11.996 | 14.100 | 6.520 | capture / hanger |
| 14 | `backpack_store` | 5.128 | 6.263 | 3.869 | route / load |
| 15 | `backpack` | 11.272 | 14.100 | 6.520 | capture / stowed |
| 16 | `cassette` | 14.650 | 14.100 | 6.520 | empty / high transfer |
| 17 | `left_arm` | 10.758 | 14.100 | 6.520 | route / arm system |
| 18 | `right_arm_store` | 14.650 | 14.100 | 6.520 | empty / high transfer |
| 19 | `right_arm` | 12.606 | 14.100 | 6.520 | capture / upend |
| 20 | `left_pauldron` | 14.650 | 14.100 | 6.520 | empty / high transfer |
| 21 | `right_pauldron` | 14.650 | 14.100 | 6.520 | empty / high transfer |
| 22 | `head_baseplate_to_fixture` | 6.768 | 10.706 | 6.520 | access / gate walk |
| 23 | `head_baseplate` | 11.454 | 14.100 | 6.520 | capture / stowed |
| 24 | `head_left_to_fixture` | 7.618 | 11.660 | 6.520 | access / gate walk |
| 25 | `head_left` | 7.618 | 11.660 | 6.520 | access / gate walk |
| 26 | `head_right_to_fixture` | 9.151 | 12.962 | 6.520 | empty / stowed |
| 27 | `head_right` | 12.701 | 14.100 | 6.520 | capture / stowed |
| 28 | `head_top_to_fixture` | 11.885 | 14.100 | 6.520 | route / load |
| 29 | `head_top` | 11.258 | 14.100 | 6.520 | capture / stowed |
| 30 | `head_crown_to_fixture` | 11.835 | 14.100 | 6.520 | route / load |
| 31 | `head_crown` | 11.708 | 14.100 | 6.520 | capture / stowed |

### Scope

Use [study.py](../study.py) for layout transforms, both rig positions, rope drops, shafts and continuous waypoint sweeps with mast offsets, cable contacts, spreaders, endpoint load bounds, rider, hanger, empty stops, high lane and clipped capture rectangles. Include the 10 m arm rotation bounds, both upend windows, live hip offsets and windows, bridge/trolley travel and standing corridors through the gates. Check the current four west wall segments, portal trim, deck, opaque treads, individual guard tubes and posts from [build.py](../../../../models/orientation-room/build.py). The optical test uses short enclosing boxes along slopes. Invisible collision planes are excluded from rays.

These are design bounds in rest poses with separate motion checks. Arbitrary steering, mobile equipment left in the path, dynamic occlusion, lighting and player recognition remain untested. No Godot, rendered review or playtest.
