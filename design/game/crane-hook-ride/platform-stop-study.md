# Crane ride: drop the hook, not the rider

Study, 2026-12-22, against main ad23c23 (before the workshop reorganise). **Status: deferred** (user, 2026-12-23: "leave crane rework for now"). Written to the user, so "you" is the user. The probe scripts were scratch and are gone; rerun from this description if the idea returns.

## Recommendation

**Yes to the core idea, no to the roof cab and no to a separate camera.**

You were right that the platform causes the measuring. Hang it on its own lines from the trolley:

- It follows the hook down, but **stops at a 4 m working height**, or sooner if it touches something.
- The hook carries on down alone.
- No glass floor is needed. The ride stays first-person with the same side view, and gantry trips work exactly as today.

This removes the per-route platform data and the five stage-by-stage clearance tests. It still needs your explicit yes, because it is a redesign of accepted equipment.

## Evidence

All of this comes from a headless probe in a separate worktree (foot stage; pelvis stage for heights), run over all 37 ridden routes. Nothing was played and nothing was rendered.

**Platform vs load.**
- **Open blockers:** the probe hits exactly the 11 ends in today's KNOWN table. The platform's own shapes account for all 11. The empty spreader on its own blocks 0 of 37 pickups.
- **Fixed on 22 Dec:**
  - 11 route ends were the platform: the bearing and cradle pickups, the shin, fork and right-shin seats, three socket ends, the C01 deck, the right foot and the empty pallet.
  - Two were the spreader: the C01 bar on the cradle posts, and the roll adapter under the C01 bar.
- **Overall:** about **22 platform ends to 2 load ends**.

**What the low platform is for.**
- The side view of the gap closing (you approved this on 19 Dec, because looking straight down flattens height).
- Boarding from the floor at the console.
- Keeping the magnet switch within reach.

Only the side view depends on where the platform is, and it needs to be beside the load, not low.

**Heights (m).**
| What | Height |
|---|---|
| Floor equipment outside the gantry | ≤ 3.4, except the leg-rig tailstock portal at 6.4 |
| Gantry decks | 8.4 and 20.6 |
| Tallest non-building part: upper-wing ties and masts | 22.29 |
| Crane bridge | 23.0–23.3 |
| Roof trusses start | 24.5 |
| Roof | 25.0 |

A rider cab only fits beside the bridge, between 22.45 and 24.35, with about 0.15 m to spare at each end. That is not "heaps". Getting heaps means raising the roof and crane by about 3 m.

**Sightlines at the seat.** These show how tall a 0.2 m gap looks on a 1080-line screen at 75° field of view (24 floor or rig landings, 13 gantry landings).

| Rider position | Floor and rig landings | Gantry landings |
|---|---|---|
| Today | 14–66 px (median 35) | 14–46 px (median 39) |
| **Stops at 4 m** | **11–29 px (median 17)**, about 50° down | as today |
| Roof cab | **0.6–1.0 px**, 81–85° down, 21–24 m away | 3–12 px |

From a roof cab you cannot land by eye. It would need a separate camera, which is the top-down operator view you rejected on 2026-10-27, and it breaks "keep the player's own view".

**Holding the platform works.** If only the hook moves through the last approach:
- **Landings:** the platform held at the landing capture point clears all 37 seats, including both open KNOWN landing and seat ends.
- **Pickups:** held up to 2.0 m above today's pickup height, it clears 36 of 37 pickups. The 37th is the right arm store, where the deck meets the east wall from one edge of its pickup zone, as it already can today.

## What goes away
- `deck_y` on all 37 routes.
- Floor-clearance tuning of `side` and `offset`: `right_foot_ride`, `leg_member_rides`, the deck checks in `foot_bay_audit`, and the hip trips' ride places.
- The KNOWN table.
- `crane_ride_clearance`, `_hip_frame`, `_hip_waist`, `_legs` and `_right_leg`. Together they are 94.6 s of the 488 s routine CPU time (19%), four of the nine slowest cases, and about 330 lines of tests.
- Layout moves (including the reorganisation in flight) no longer touch ride data, as long as floor equipment stays under 3.5 m.

## What stays
- **Load, spreader and cables on each trip's authored lift and final approach.** Stage setup already drives and sweeps these, and the runtime guard does the rest.
- **One invariant test:** floor equipment outside the gantry stays under 3.5 m, with listed exceptions. Plus one end-to-end ride.
- **The console boarding spot.**
- **`side`/`offset`, only to keep the deck out of the load's footprint.** These can be derived from the load's bounds.
- **The crown trip's closed upper gantry.** That is the cable hitting the folded wing.
- **A one-off check that the lamps are visible** from the higher eye.

`crane_routes.py` is not a fixed lift-to-height rule. Each carry rises to the higher of its two ends and travels level, and lift and approach heights are offsets set per trip. In a ride the player flies the carry anyway. A rule like "carry ≥ 6.5 m outside the gantry" would make the stage-setup carries trivially safe too (optional).

## Risks and cost
- **Accepted decisions touched:**
  - The accepted hook-ride feel changes at floor-level ends: you stop 4 m up and watch the hook go down.
  - You can no longer ride down to the floor and step off anywhere. You get off at the console or onto a gantry deck.
  - Unchanged: your own view, no sway or tag lines, every trip ridden, magnets engaged from the platform switch, and the upper-gantry rule.
- **Cost of the recommended option:** about **1.5 agent-days**, plus one playtest:
  - platform height state in `crane_ride.gd`;
  - drawn platform lines in place of the rigid hanger;
  - tests replaced;
  - data and docs.
- **Roof cab:** 3–5 agent-days (cab and trolley mount, a lift to about 22.5 m, a camera), and it would likely fail on the view.
- **Doing nothing:** each layout change costs another round like 22 Dec (9 crane-ride fix, test and record commits between 15:37 and 18:23).
