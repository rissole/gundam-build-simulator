# V3 handoff: the workshop kit

Branch `swarm/V3`, not pushed. Look rules and packets: `V0-look.md` on main. All files: [workshop-look](../../workshop-look/README.md).

**The user's word on the paintings, 2026-12-25:** lettering approved; the hall stays blue, not white (shade to be picked from `hall-front-blue-1` navy and `-2` mid blue); the crane control needs a total redesign, science fiction with glows like the core, since it teleports the player.

**Done**
- [kit.md](../../workshop-look/kit.md), third version, after a fresh review: places for all 32 parts that don't fit a standard shelf, low stands by store, slate against blue walls.
- [S1 and S2 briefs](../../workshop-look/model-briefs/README.md) with `models/workshop/workshop.py` (sizes, check, sheet) and `rough.py` (block-outs: 23 and 20 models, all pass).
- All paintings judged. Use `hall-front` (forms only, not its colour), `aisle`, `drawers`, `gantry`, `lettering`. Not `hall-corner`: platforms and stairs run together, armour stands on the leg rig. `gantry` adds screw drives on the two columns, which the layout doesn't have: take feet, rails, deck edges, hinges and davits from it.

**Next**
1. Astra's S1 (`models/workshop/storage.py`), then S2 (`holders.py`): look at the sheet beside `drawers.jpg` and `lettering.jpg`, run `finish` again, accept or send back once. A bare slab passes the check too, so the eye decides. Then Integration wires aisle 2.
2. C1, the teleporter: the brief is [ready](../../workshop-look/model-briefs/C1-teleporter.md), with its check `models/workshop/crane_teleporter_check.py`; places and the game's changes are in [C1-notes](../../workshop-look/model-briefs/C1-notes.md).
3. C2 and G1 as below: sizes, block-outs, sheet, brief.
4. Slice 4's layout: which bays become the five 2.40 bays and five 1.60 panel bays of kit.md's table, then the shelf audit.

**C2, measured in the layout (m):** bridge solid x −12.5 to 25.3, y 23.0 to 23.3, z ±0.20; runway beams at x −12.5 and 25.3, 0.40 wide, y 23.2 to 23.6, z −8 to 38; trusses from y 24.5 (check the roof lamps, one review says only 0.5 is free above the bridge); trolley 0.55 × 0.25 × 0.50 from y 22.875. The hook works from x −10.5 to 23.4 and z −8.35 to 35. So: a yellow girder hung between two end trucks that ride on the runways, trolley under its lower flange, drum and motor beside it. Spreader bars, ropes and ends are sized in play (`service_crane.gd` `_make_rig`, `_configure_rig_bar`): make them unit pieces that stretch, as `stand_beam`. Magnet ends today 0.12 × 0.09 × 0.12.

**G1, measured:** columns 0.60 square, 10.5 high, front at z 30.8; feet 1.40 × 0.30 × 1.60 from z 30.9, so the column stands 0.10 over their front edge; brace boxes run from (y 0.17, z 32.88) up to (y 2.77, z 31.57), 0.35 wide, and end 0.38 behind the foot: one knee plate and a longer base plate must cover that. Arms 0.44 × 0.32; crosshead 0.60 square; wing supports 0.24 × 0.30; four tall posts 0.24, 0.24, 0.20, 0.20 square, 20.2 to 20.4 high, no plates. Not yet read: hinge knuckles, lift masts (`work_access_lift.gd` 143 to 215).

**Decisions, and why**
- Posts 50 wide but 15 deep in front of a 5 mm wall: thicker ones break the 0.795 clear width that the shoulder braces need.
- Shelves hang on the drawers' lines (0.21, 0.81, 1.41) and on slots every 75: a taller part takes its shelf a slot lower. Pickup tests rerun.
- Hooks reach into a neighbour only through the boxes called `joint`; the neighbour keeps a slot free there, and the check looks at both.
- Cards 2 : 1 with a name, 3 : 1 without where a name can't be read. Bar pulls, card plates with screws, as painted.
- Drawer outline and glow trace a plain box, not the model.
- Foot's and the legs' aisle lines change colour, because they look like the "take this" and "done" cues; the reviewer would keep all five. Not asked of the user.

**Traps**
- `workshop.py` is shared by every model run: don't change it, or write to `models/workshop/work/`, while an Astra run is on.
- `work/` is ignored by git: `rough.py -- S1` draws the block-outs again.
- One Blender at a time, shared with other departments: wait until none runs (`--background` as well as `-b`).
- `guide.py` needs numpy: run it with Blender's bundled Python. `magick montage` needs `-font` with a file here. Lettering is placed by its capitals (kit rule 7).
- Reviews `V2a.md` to `V2e-pictures.md` lie in the session scratchpad's `look-reviews/`, outside the repository.
