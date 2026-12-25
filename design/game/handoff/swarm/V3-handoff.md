# V3 handoff: the workshop kit

Branch `swarm/V3`, not pushed. Look rules and packets: `V0-look.md` on main. All files: [workshop-look](../../workshop-look/README.md).

**Done**
- [kit.md](../../workshop-look/kit.md), second version: order changed after the first review of real pictures, storage from measured block-outs.
- [S1 and S2 briefs](../../workshop-look/model-briefs/README.md), with `models/workshop/workshop.py` (sizes, check, sheet) and `rough.py` (block-outs; all 39 pass).
- Paintings judged so far: `hall-front` (use it: camera and places held, thin posts became braced towers, lift cars and shelf rack moved, the hangar door is missing because the block view has none), `hall-corner` (don't use: platforms and stairs merged, armour stands on the leg rig), `aisle` (use it: places held; adds strip lights under the shelves and knee plates at the sign's gate, both good; far signs blank as asked).

**Next**
1. Judge `drawers`, `gantry`, `crane-control`, `lettering` when they are in; then send the coordinator the page's text: painting for each question, what is different from today, what it costs. Questions: the hall's look (yes; it replaces the pooled light the user liked on 2026-10-25), crane boarding A, B or C (B), lettering (the three typefaces). Today's pictures to put beside them: `spawn` or `robot-floor`, `crane-console-2m`, `drawers-1m5`.
2. When Astra's S1 and S2 are back: look at the sheet, run `finish` again, accept or send back once. Then Integration wires aisle 2.
3. C1, boarding point, after the user's pick. C2 and G1 as below: add their sizes to `MODELS`, block-outs to `rough.py`, a sheet each, then the brief in the form of S2.
4. Where the 23 parts too big for their shelves go, in slice 4: FA-300 is 2.08 × 1.37 and needs a 2.40 bay; LG-512 is 2.47 long and fits no bay, so a low stand; FA-100-A and -B 2.12 long on a 2.40 shelf; FA-401-L 1.71 high in a `P` bay.

**C2, measured in the layout (m):** bridge solid x −12.5 to 25.3, y 23.0 to 23.3, z ±0.20; runway beams at x −12.5 and 25.3, 0.40 wide, y 23.2 to 23.6, z −8 to 38; trusses from y 24.5 (check the roof lamps, one review says only 0.5 is free above the bridge); trolley 0.55 × 0.25 × 0.50 from y 22.875. So: a yellow girder hung between two end trucks that ride on the runways, trolley under its lower flange, drum and motor beside it. Spreader bars, ropes and ends are sized in play (`service_crane.gd` `_make_rig`, `_configure_rig_bar`): make them unit pieces that stretch, as `stand_beam`. Magnet ends today 0.12 × 0.09 × 0.12.

**G1, measured:** columns 0.60 square, 10.5 high, front at z 30.8; feet 1.40 × 0.30 × 1.60 from z 30.9, so the column stands 0.10 over their front edge; brace boxes run from (y 0.17, z 32.88) up to (y 2.77, z 31.57), 0.35 wide, and end 0.38 behind the foot: one knee plate and a longer base plate must cover that. Arms 0.44 × 0.32; crosshead 0.60 square; wing supports 0.24 × 0.30; four tall posts 0.24, 0.24, 0.20, 0.20 square, 20.2 to 20.4 high, no plates. Not yet read: hinge knuckles, lift masts (`work_access_lift.gd` 143 to 215).

**Decisions, and why**
- Posts 50 wide but 15 deep in front of an 8 mm wall: thicker ones break the 0.79 clear width that long parts need.
- Shelves move to the drawers' lines (0.21, 0.81, 1.41): lower for heavy parts, one line along an aisle. Pickup tests rerun.
- Cards 2 : 1 with a name, 3 : 1 without where a name can't be read.
- Drawer outline and glow trace a plain box, not the model.
- A 1.20 row end takes two 0.60 end panels, each with its own aisle's number.

**Traps**
- `workshop.py` is shared by every model run: don't change it while an Astra run is on.
- `work/` is ignored by git: `rough.py -- S1` draws the block-outs again.
- `guide.py` needs numpy: run it with Blender's bundled Python. `magick montage` needs `-font` with a file here. Lettering is placed by its capitals (kit rule 7).
- Reviews `V2a.md` to `V2e-pictures.md` lie in the session scratchpad's `look-reviews/`, outside the repository.
