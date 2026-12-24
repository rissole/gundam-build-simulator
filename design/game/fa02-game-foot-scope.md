# FA-02 game foot: scope of the switch

Scope only, 2026-12-22. Nothing here is built. The in-game left foot is still
built from FA-01 identities, meshes and poses
(`game/workshop/tools/author_foot_build.py`, `assets/foot-fa01.glb`). The
accepted FA-02 models are drawn on top wherever a part maps
(`tools/author_visual_models.py`). The pitch actuator already takes the FA-02
poses through `source_poses` (authored in `author_pitch_actuator.py`, applied
where the foot GLB sources load). This document scopes doing the same for the
rest of the foot, and for the right foot's context.

**Superseded route:** the user chose the identity switch (decisions below). Its
implementation plan is [fa02-identity-switch-plan.md](fa02-identity-switch-plan.md).
The pose-overlay proposal below is kept for its measurements.

## What is unmapped, and why

Counts come from the committed registry (`visual-models.json` → `unmapped`)
after the pitch pass. The causes were measured against the booted sources
(`tools/visual_model_bounds.gd`) with a family-by-family nearest pairing.

| Model GLB | Unmapped | Different part list | Position mismatch | Missing game part | Fasteners on a different hole layout |
| --- | ---: | ---: | ---: | ---: | ---: |
| foot-frame-left | 145 | 0 | 23 | 0 | 122 |
| foot-pitch-actuator (roll and forefoot only, both deferred) | 182 | 8 (inside the other two columns) | 47 | 0 | 128 |
| foot-shells-left | 140 | 40 (renumbered; also moved) | 40 | 0 | 100 |

The actuator row leaves out 7 roll parts that already sit within 5 mm of their
models: the eye bearings, the retaining rings, the eye housings and the motor.
They wait only because their actuator is deferred.

**Different part list.** No FA-02 part is missing from the game: every model
family exists among the game's foot items, in the same count once two sets
are left out: the parts FA-02 hasn't modelled (below) and the leg-owned H-36090
ankle bolts with their W-36 washers. The differences are numbering only:

- Shell sleeves FA-305 ×20 and collars FA-405 ×20 are renumbered heel-then-plate
  in FA-02, so ids pair with the wrong pad or shell. They also move, so they are
  counted under position mismatch too.
- The roll and forefoot split collars and cap gaskets have their letters swapped:
  FA-524 and FA-529 are C/D (roll) and E/F (forefoot) in the model, D/C and F/E in
  the game (8 parts). The pitch collar halves are numbered the other way round
  too. They map crosswise (`CROSSED` in `author_visual_models.py`), but the
  game's drawer label still calls FA-524__001 "FA-524-A · Receiver collar half",
  while foot-components.csv makes FA-524-A the clearance half. Renaming it is
  player-visible.
- FA-02 hardware has new ids (3001+ frame, 5001+ soles, 1001+ roll, 2001+
  forefoot). That doesn't stop a part mapping, which pairs by part number and
  position.

The reverse direction matters more. **118 game foot parts have no FA-02
model.** They are still LG-01 context in the blends:

- the ankle core: FA-200 ring, FA-201 adapter, FA-202–209;
- all six FA-220 clevises;
- the FA-221/222 pins and keepers ×6;
- the FA-230 stops ×6;
- their 76 M24/M12 fasteners.

These keep their blockouts whatever the generator does.

**Position mismatch (non-fasteners).**
- *Forefoot line +140 mm Y* (FA-02 H is (0, 1340, 350); FA-01 H is (0, 1200, 350)):
  - FA-107-C ×4, FA-211 ×2 and FA-212 ×2 in the frame;
  - the forefoot sole's FA-305 sleeves and the toe cap's FA-405 collars;
  - the whole forefoot actuator: 27 parts 71–487 mm off.
- *07c routing:* FA-607 clips ×12 sit 0.09–0.36 m from the FA-01 clips; FA-604 socket ×1 is 35 mm off.
- *FA-107-A ×2:* 136 mm off.
- *Roll actuator (06b):* the eyes are unchanged, but the re-model moved internal stations. 20 of its 27 parts sit 11–117 mm off (median 22 mm). The FA-529 gasket ids are also swapped end for end (362 mm), and the FA-524 halves look crossed, like the pitch's (31 mm).
- *Shell collars FA-405 ×20:* follow the FA-02 shell screw lands.

**Fasteners on a different hole layout.**

| GLB | Fasteners | Pattern |
| --- | ---: | --- |
| Frame | 122 | M36 Y offsets ±55/55/110 and keepers on X ±55; M12 keepers 3001–3012; box screws 36–43 mm off; clip screws on the new route; forefoot M36/M12 sets +140 Y |
| Shells | 100 | FA-02 pad bolts and shell screws |
| Roll actuator | 64 | 12–58 mm off (median 34) |
| Forefoot actuator | 64 | 19–169 mm off (median 50) |

**Why roll and forefoot stay deferred** (measured 2026-12-22):
- *Roll:* if mapped, the roll motor model floats 9.5 mm over its worktop. A higher or lower `home` height can't fix that: `place_at_home` rests the build on its blockout's collision and only ever raises it.
- *Forefoot:* the model motor sinks 8.5 mm (a home +8.5 mm would fix that). But every forefoot model part would draw about 140 mm from its blockout on the bench, and on the foot it would sit beside its FA-01 clevises.

## Proposed generator changes

Recommended route: **a pose overlay**. Keep the FA-01 identities, pages and
saves. Move the FA-01 blockouts to the FA-02 places with the `source_poses`
mechanism built for the pitch actuator. Then map the models 1:1.

The alternative is **an identity switch**: FA-02 ids and meshes become the
foot's sources, and `author_foot_build.py` reads FA-02 extras instead of the
FA-01 manifest. It is cleaner, but it rewrites every foot slot id (`pitch/…`,
`toe_drive/…`), the part images, kit racks and tests, and discards saves. Defer
it until the models stop changing.

1. **`author_fa02_poses.py`** (new, in the robot chain after `author_pitch_actuator`):
   - **Inputs:** `foot-fa01.glb` plus the three FA-02 GLBs, with a checked-in
     pairing table from FA-01 uid to FA-02 instance id. Non-fasteners pair by id.
     Sleeves, collars and the swapped letters pair through an explicit table.
     Fasteners pair by owner and use, then by the nearest seat once the owner is
     posed.
   - **Pose rules:**
     - Parts whose shape changed in place keep their FA-01 pose. Most of the
       frame and shells are like this; they already map by bounds.
     - Rigid groups that moved get that motion: the forefoot body and its drive,
       the FA-220-E/F clevises, the FA-230-E/F stops and the forefoot pins
       translate +140 mm Y (dimensions.md: "Forefoot stops and contact lever
       translate +140Y with H").
     - Fasteners go to the model's `seat`/`axis`, turned over when the axis
       reverses.
     - Clips and sockets take the model's pose.
   - **Output:** it writes `source_poses` for about 600 identities. `--check`
     holds them byte-identical. It reports the residual for every part, as the
     pitch pass did (91 within 0.001 mm).
2. **Roll and forefoot actuators.** Pose the 06b parts the same way:
   - per-part station offsets along each axis from the model;
   - fasteners by seat;
   - the forefoot also +140 Y.

   Then empty `DEFERRED`. Check that both motors rest on their worktops in
   `parts_hall_test`.
3. **Mapping.** With poses paired, map by id or pairing table with a tight
   tolerance, not by `TRUST_IDS`. Expected coverage is every model instance:
   273 actuator, 181 frame and 165 shell. The 118 game parts without a model keep
   their blockouts.
4. **Equipment that follows the forefoot** (data in `author_workshop_blockout.py`
   and the carrier and pallet specs). These are player-visible; see decisions
   below.
   - The jig's toe-carriage stops: `carriage.z_joined` and the build/stow offsets.
   - The sole support's six pad stations, the sole pallets' pads and the rest pads.
   - The crane cradle trip's magnetic points, which move to the FA-02 cradle's
     cheek-top pads.
   - The coarse boxes in `equipment_clearance_test`.
5. **Manual drawings.** Diagram views read the source poses and follow them.
   Only views with hand-authored clip planes or offsets need re-deriving, as the
   pitch bench pages did. No page's part list or count changes, because the
   counts match.
6. **Right foot.** Its context is `right_foot_context`: FA-01 sources outside
   the hidden shell families, mirrored as `R-`. Changes:
   - **Shells:** list FA-400, FA-402 and FA-401/403/404-L as right-foot context,
     visual-only and mirrored, as FA-103-L already is. There are no `R-` sources
     for FA-400–404 today, so the right foot shows no FA-02 shells.
   - **Poses:** `R-` sources mirror the posed left sources, because the poses
     are applied before mirroring. The right pitch actuator already does this.
   - `R-FA-300__001` already mirrors: 6ba8713 stopped `make_leg_context`
     drawing it a second time, 1.06 m off. Any new right-foot context needs the
     same check: the prepared foot body draws it, not the context loop.
7. **Models still to make** (Astra runs, outside this generator work):
   - a hanging FA-220-A that bolts up into the cradle pad (seat Z610, centre
     (−540, 940), M24 taps X −595/−485);
   - a short FA-220-E on the FA-102 boss (seat Z440, eye (0, 790, 520));
   - the remaining clevises, the ring, adapter, pins and stops.

   Until those exist, the game keeps FA-01 blockouts for them. Today the
   FA-220-A stack only moves with the eye, and the FA-220-E stack stays where
   it is.

## Effort

About 4–5 agent-days, excluding new models:

| Work | Days |
| --- | ---: |
| Pose overlay, pairing table and residual report | 1–1.5 |
| Roll and forefoot actuators | 0.5–1 |
| Equipment follow-ups for the forefoot | 1 |
| Right-foot context | 0.5 |
| Verification: routine cases, one `stage_sequence_test`, and `mirrored_leg_content_test` if requested | 0.5 |

Each new clevis or ankle-core model is a separate Astra run.

## Decisions (user, 2026-12-22)

1. **Forefoot equipment +140 mm: yes.** "Move anything but keep the workshop spacious and well organised." Equipment may move as far as needed. The result must stay spacious and organised, and new or moved storage joins the existing FA storage.
2. **Cradle clevis page D01: yes, the bolts go upward** into the hanging FA-220-A pad.
3. **Right-foot armour: yes, mirror the shells.**
4. **Unmodelled parts:** Opus models the simple, well-known parts (fasteners, washers, pins, keepers, bushings, caps). Astra models the more complex parts that follow the concept image: the ankle core ring and adapter, the clevises and the stops (briefs 08a and 08b).
5. **Route: rename everything now.** This is the identity switch: FA-02 ids and meshes become the foot's sources, and saves are discarded. It replaces the recommended pose overlay. The pose overlay built for the pitch actuator is an interim step; the switch supersedes it. Plan: [fa02-identity-switch-plan.md](fa02-identity-switch-plan.md).

## Decisions asked (2026-12-22, answered above)

1. **Forefoot +140 mm on the jig and supports.** These are changes to
   equipment players have used:
   - the toe carriage's JOINED, BUILD and STOW stops move;
   - the sole support and both sole pallets move their forefoot pads;
   - the crane cradle's magnetic points move.

   Per the accepted-mechanisms rule, they need an explicit yes.
2. **Cradle clevis page (D01).** With a hanging FA-220-A, the two M24s go up
   into the pad from below, not sideways. The aim, ghost and drawing all change.
3. **Right foot armour.** The prepared right foot would gain mirrored FA-02
   shells. That is a look change, and no -R part numbers exist (left-only
   families).
4. **Unmodelled FA-02 parts.** Commission models for the clevises, ankle core,
   pins and stops, or accept FA-01 blockouts there for the demo.
5. **Route.** Pose overlay now and identity switch later (recommended), or the
   identity switch now, which discards saves.

In 55 frame-up foot pages, every fastener would aim and preview at its FA-02
hole. The 13 pitch bench pages already do. The order and counts stay the same,
so this needs a playtest, not an approval.
