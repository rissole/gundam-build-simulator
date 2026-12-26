# M3 handoff: the chest's models

Branch `swarm/M3`, worktree `.claude/worktrees/M3`. **Never push it:** its history holds an old `kit.blend` with a home path. It comes to main as one squashed commit, after `swarm/A3`. Start with this page and [the shared brief](../../../torso/chest/model-briefs/README.md).

| Run | State |
| --- | --- |
| 1 to 13 with 5b, 15 to 21, 14's fan half | Made and committed |
| 23 beams | **Ready to launch:** [brief 23](../../../torso/chest/model-briefs/23-beams.md), RUN `chest_beams`, 6 parts, about 15 steps. All passed one by one as plain shapes (`t23.py`), export not tried. `start.jpg`, `facts.txt`, `seats.txt` are drawn |
| 14b filter | RUN `chest_filter`: 871, 878-C, 879-B, 879-G, 879-H, 879-J. No brief |
| 17b belly catch | RUN `chest_belly_catch`: 971, 972, 970-B, 978-B. No brief; tried, none passed yet. See "For 17b" below |
| Opener | RUN `chest_opener`: 885-E, 887-A. Waits for its redesign on `swarm/HO1` |

**Flat parts, new method (this comes before everything below about them):** Astra makes them, from one brief, [30-flat.md](../../../torso/chest/model-briefs/30-flat.md). 261 numbers in 19 runs, `chest_plates_01` to `_19`, listed in `parts/model_runs.py`, first what the player sees and handles most. The generator keeps `beams` and `lift`.
- **For each run:** `python3 models/chest/src/run.py RUN start` draws `start.jpg` and `facts.txt` (not in git). New in the facts: job and joint from the parts list, limits, what touches on any copy, and the free rectangles of every flat face. Launch with "RUN is chest_plates_NN, brief 30-flat.md".
- **State:** 01 passed. Start sheets and facts are drawn for 02, 03 and 04; look at `ls models/chest/work/chest_plates_*` for later ones, and draw the missing ones when Blender is free, about 80 s a run.
- Nobody tried any part before its run. Triangle limits come from `budget` in `design.py`: by carry, copies and holes, a quarter more over 1 m.
- `r.as_drawn` lets three through a run. 13, 18 and 19 hold more plain sheets, seals and strips: see whether they need more.
- 212 and 227 are in `chest_plates_02`: when it is accepted, run `plain_flat.py -- beams` again, or both stand in two GLBs.
- 890-A to C, 887-D and 889-A belong to the opener and are in no run.

**Coordinator's orders still open, in this order**
1. **Done:** `chest_flat_beams` holds 101, 102, 104, 203, 212, 227 and passes with the check for bare flats and form always on. 25% more triangles only over 1 m. **212 and 227 still read as grids of little frames** on the sheet: make them again with `MILL` or `SHEET`.
2. **Done:** the intake, the shoulder's turning joint and its socket are drawn once and mirrored as a unit, so their lefts stand in the kit's `s.lefts`, which `design.py` didn't read. `of()`, `near()` and `rows()` now do. `chest_intake.glb` has its seven, no other finished run lacked any for this reason. 802, 827, 848 and 985 to 990 will get theirs with their flat groups. Runs of the front are still not checked against the left intake: `near()` adds that unit only for runs that hold its lefts.
3. **Next flat groups** with the generator: only what passes the full check and looks designed. Patterns must follow each part's holes and loads, **no grids of equal little frames** (221 and 231 read like calculator digits). The rest goes on a list for Astra by family, 10 to 15 a run. Where it stands: "Flat parts by script".

**For the generator, from run 23's trials**
- A bore that runs under a face now limits how deep a field goes, not where it may be (`reach` in `rooms`). Tried on `beams` and `lift` only, not on run 23's tubes.
- What passed instead: one to three long eight-sided fields a side, parted where a bolt, pin or web comes in.
- `probes/seats.py -- 111 202` lists what touches a part on **any** copy; `facts` and `near.py` know only the first. `t23.py` has `field`, `pad`, `shape` in millimetres.
- Fields cut after `broken` and `r.holes` save 16 to 32 triangles each.

Data: `swarm/A3` `5a0d7a96` is merged in (the neck's foot with four pins). `CH-131` is mended without Astra: its front land now reaches the plate 323, run 1 passes again. `CH-361` left run 2 for run 20; run 2 passes with its other 14. Run 20 also takes the plates 354, 363 and 364, so that all walls of the box have one look; 374 and 368 are in it as drawn.

**Numbers without a model: 526 of 1023,** counted from `parts.csv` against the GLBs on 26 December after `chest_plates_02` and `_03`. The review's count before those two: flat 251, round 161, cables 34, lefts 24, springs 22, toothed 14, filter 6, hatch 3, opener 2, hardware 43.

| What | Now | Note |
| --- | --- | --- |
| Flat | 245 | 240 in the runs `chest_plates_04` to `_19`, their lefts included; 887-D, 889-A and 890-A to C are the opener's |
| Round | 161 | Script written, `made.py`; nothing committed. 154 and 714 fail |
| Hardware | 38 | Rings, seals, bearings, split pins; H-08020; pins with a shoulder (D-201) |
| Cables, straps, wires | 34 | Script not written |
| Springs | 23 | Script not written; turn counts by hand. The left 976-L is one of them |
| Toothed | 14 | Script not written; tooth counts from the pages |
| Filter, 14b | 6 | No brief |
| Hatch | 3 | 888-R, 888-L, 896 wait for the opener |
| Opener | 2 | Waits for `swarm/HO1` |

**Mended after the fit review**
- `models/tools/solids.py` lost the limit of a pocket milled to a depth: 913 and 914 had no lip round the intake, in the block-out too. Only those two of all pieces differ. A shape whose test says more than its data now stops the run. The boosters and the calf engine on `swarm/M7` use this file too: their data is the same with it.
- `chest.py` turns a copy by all its holes and cuts (`alike`), and the check refuses metal in a hole of any copy. `placed.py` asks the saved files the same: all 28 files pass; before, `CH-111__004` and `CH-571__002` failed, nothing else.
- **For the design, CH-571:** its suit socket sits off the middle, so no turn fits the left side with the soft face inward. The left pad is a mirror image under the same number (`r.hands` in the run). It ought to get a second number, or a second hole at Y 410.
- **For the design, 916 and 621:** the kit's test has metal the drawn faces leave out: 916 a wedge up to 10 mm deep and 82 cm3 along X 660 to 686, Z 14000 to 14690; 621 up to 3 mm, 24 cm3. The models follow the drawn faces. Cause not looked for.

**Flat parts by script**

`plain.py` reads each flat face from the design, asks the check what touches it, and sinks fields into the rest: ribs at the bolts, bosses round holes, diagonals in beams, seats relieved. `blender --background --factory-startup --python models/chest/src/plain_flat.py -- GROUP`, or `-- only 101 102` for a try that saves nothing. All flat numbers are sorted into groups there; **only `beams` was run,** the other groups and their settings are untried.

- **Use the new kinds, `MILL`, `SHEET`, `LONG`:** one long round-cornered field between two bolts, only on the faces with most room, corners of the outline rounded where nobody touches them. `SHEET` and `LONG` are untried. The old kinds (`PLATE`, `BLOCK`, `BAR`, `PANEL`) split faces into equal little frames, which is refused: change a group's kind before running it. `BEAM` keeps its diagonals.
- `beams` wasn't run again after the new kinds went into `plain.py`.
- **`lift`:** 103, 114, 119, 124, 126 with `MILL`: PASS, seen on the sheet. It ran while `chest.py` had another lead's uncommitted changes to the check: run it once more after those are committed.
- **`lift_more`, turned down:** 116, 120, 125, 135 look right with `MILL` but keep bare flats of 79 to 112 mm where 70 to 98 are allowed. Idea, not written: when only bare flats are left, try again with `few=.1, share=9`. 108, 117, 128 found no room for a field, 112 wasn't tried with `MILL`. `SPECIAL` in `plain.py` (part number: function on the body) is there for such parts and is empty. 108: a slot 8 mm wide along two faces (its seats keep 10 mm of rim). 117: its two long sides are free. 128: grip grooves along the free top.
- **For Astra:** no list yet. Only `beams` and `lift` have been run, so nothing is known of the other groups. 116, 120, 125, 135 go on it if the second try fails.
- Time: 79 s for `beams`, 74 s for ten parts of `lift`. No sheet of `lift` or later is judged for more than those five.
- No group: 572, 573, 574, 576, 578 are leather (`def pad` in `chest_cockpit.py` makes such cushions); 825 and 891-A need a shape of their own; 887-D and 889-A are the opener's.

**One set of tool files:** `models/chest/src/` on this branch. Main has none of it yet; `models/tools/solids.py` goes there with this branch. `swarm/M7`'s `chest.py`, `design.py` and `hardware.py` are older than these, only its `models/tools/copies.py` is its own.

**How a round goes:** Astra writes `src/RUN.py`; the coordinator runs `python3 models/chest/src/run.py RUN`. `design.py facts RUN` gives Astra solids, holes and neighbours as numbers.

**Next**
1. Brief 14b, as [brief 12](../../../torso/chest/model-briefs/12-front.md) was made: a file `tNN.py` with one test shape a part, run by `blender -b --factory-startup --python models/chest/work/probes/tryrun.py -- tNN 751 786` (`finish` as last word for the whole export; delete its three output files afterwards). `t08.py` is the pattern for small parts, `t12.py` for plates, `t15.py` for both and for anything in the hatch's slanted frame, `t13.py` for mitred rails round a slanted opening, `t14.py` for turned parts, blades and 14b's six test shapes (set its `RUN` to `chest_filter`), `t17.py` for pressed sheets, `t22.py` for 17b's four parts (`count.py -- t22 970-B` prints the triangles after each cut, `fill22.py -- RUN 971` which hole points the check calls filled); `python3 models/chest/work/probes/near.py 786` lists what stands near a part. All of them are only on this disk, not in git.
2. After each Astra run: `run.py RUN look NUMBERS`, judge every part, commit by name.
3. The families by script, in the order of [scripted.md](../../../torso/chest/model-briefs/scripted.md).
4. Before main: review of the branch, `probes/scan.py`.

**New in `curved.py`:** `Face` (fields on slanted and folded plates), `inset`, `clipped`, `parted`; `broken` now leaves out only the edges that would tear, and says how many metres stayed sharp. Runs 19 and 20 were run again with it: PASS, the same meshes.

**Changed in `chest.py` for 896:** `r.together(..., teeth=[...])`. The named gears count as given (no clash check, as before), and what lies against their plain discs may move. Only 896 against the pinion 889-B uses it; the other seven parts with `together` are checked as they were. Runs made earlier weren't run again with it.

**The pinion 889-B, when the toothed family is scripted:** 18 teeth, module 3.5, pitch radius 31.5, a tooth pointing at the hinge gear 896 (32 teeth, axes 87.7 apart). Until then the gear's teeth stand 2.4 into the pinion's plain disc, and nothing proves that the two mesh.

**For 14b, all in `t14.py`:**
- **State after the film search: still no brief, not launchable.** No shape was changed or tried; the zero division in `ins` is still in `t14.py`. All below stands as it was.
- 871, coil: a rounded loop with three grooves as windings holds, 376 triangles. Left: 2 of 495 kept points move 0.4 mm at the outer corners. A corner radius of 2.4 instead of 3 there should end it; not tried.
- 878-C, nose plate: a cone 7 high round the screw, hollow behind, seven notches at the rim. 976 triangles and 134% of the volume, 130 allowed: a lower cone or a deeper hollow.
- 879-B, guard: round wire (6 sides), domed 8 to the back, spokes welded over the rings: nothing wrong but 3800 triangles; the limit is 3140, the block-out has 2402. Rings of 30 sides, or fewer pieces in each spoke.
- 879-J, wire spring: two finger loops on the top wire. 1786 triangles for 420 (breaking its edges costs most of them), 19 mm out past the design, and the loops meet the filter drawer 873 on their way in. Smaller loops, or form in the wire itself.
- 879-H, filter: pleats up and down, 14 in front, 14 minus one behind, fanned between the slanted sides: 606 triangles. Left: walls 5.2 thick where 6 is the least, and exactly 35% of its seat on the mesh. 12 pleats should mend both; not tried.
- 879-G, stone mesh: diamonds with slanted walls. **The crash is found,** in plain Python, no mesh was built: `ins` in `t14.py` divides by zero where it crosses two neighbouring sides (`t=.../(u[0]*v[1]-u[1]*v[0])`). A half diamond at the frame has its middle (u, v) as a corner in the middle of its straight side; its two halves are parallel, and nothing is repeated, as this page said before. 8 of the 144 cells on the grid hit exactly zero. With that corner left out where only one of u, v is on the frame, all 144 come out sound. Not yet put into `t14.py`; whether the mesh passes is open. At least 35% of the side facing the filter must stay. About 20 triangles a diamond; it is seen from in front, through the vanes, so 4000 are worth it.
- **Look first at the film trap** (under Traps): `pocket` in `t14.py`, the pleats of 879-H and the diamonds of 879-G all have a ring of corners exactly in the face they cut. Whether it spoiled any of them wasn't checked.

**Not proven for 14:** 872, 876, 878-A, 878-B and 879-A passed the check as plain test shapes, on this data. 870 (2048 triangles) and 877 (1452) had one fault, too many triangles for the 1900 and 1300 tried; the brief allows 2100 and 1500, and they weren't run again with that. The whole export wasn't tried, and nobody looked at the shapes. The check doesn't know that the fan turns; the room for it stands in the brief, worked out by hand.

**17b, what was wrong:**
- 971: the test shape. Its pocket's tool had a ring of corners exactly in the face (d 145), and the cut left a film of no thickness over the mouth. Both faults, the bare flat and the filled point, came from such films.
- 978-B: the design, and the check trips over it. `belly.py`, `CH-978-B`, third solid: the lid is a wedge, 3.75 thick at X 1980 and nothing at X 1700, Z 13250, though the part is "6 mm aluminium". The check's one ray (`inside` in `chest.py`) meets the top face there and not the underside 0.1 below it; 41 other rays said the points are free. The brief gives the lid 6 mm. **Asked of the design:** draw it 6 thick.
- 972: only too little form; a deeper neck behind the block and a rounded eye give 7.1%. 970-B: too many triangles, 1872 with new windows and a slot for the spring's end.

**Not proven for 17b:** 970-B against its new limit of 1900; so the whole export hasn't said PASS, it stopped at that one line. The last drum and lid weren't looked at, only an earlier try of all four. The slot in the drum and the groove in 971 are for the ends of the springs 970-C and 973-C: the spring script must put them there.

**Not proven for 17:** all 11 passed the check and the whole export as plain test shapes, on this data. 951-B and C did so only with 1900 triangles: at 1700 and 1648 they were over the design's 1660 and 1600. The five sheets' test shapes weren't looked at, only checked. The check doesn't know the plates' 0.8 m slide past each other: the brief keeps their outer faces free. Edges stay sharp on 974-A (2.5 of 3.4 m).

**Not proven for 13:** all 15 passed the check and the whole export as plain test shapes, on this data; 859, 869 and 879-K stay as drawn. The check knows neither the swing of the vanes nor the intake's way into the chest. 982 has one folded face before its edges are broken and none after.

**`d50d1b71` checked:** `chest_sticks_pedals` and `chest_front_fittings` run again: PASS, the same GLB byte for byte.

**Not proven for 15:** all 15 passed as plain test shapes, on this data. Sharp edges stayed on 893-A (3.0 of 8.8 m) and 888 (0.4 of 2.3). The swing of the hatch isn't in the check: 892's fields stand 9 further out than the swing `hatch.py` tried; by hand the highest point comes to about Z 14.77, under the 14.85 allowed.

**Not proven for 12:** all ten plates passed the check and the whole export as plain test shapes, on this data. Edges stayed sharp on 910 (3 of 16 m), 911 (5 of 13) and 916 (11 of 12); whether breaking them before the fields helps wasn't tried.

**Mended in `chest.py`:** a cut that leaves nothing of a part counted as closed; `boolean`, `cut_all` and `Run.cut` now refuse it, and `cut_all` ends with a try on a mesh of triangles, which 811 needs. Run 16 again: PASS, the same GLB byte for byte; run 3: PASS, the same meshes.

**805 was the check's fault, not the data's:** `chest.py` tried it against the cup, which stands on the bench while the saddle goes in on the stand. `kit.check` leaves such pairs out; now `chest.py` does too. Nothing to change in `parts/`.

**Films** (metal of no thickness over a pocket or hole): ten parts had them, found in the first 25 files.

| Part | In the committed model |
| --- | --- |
| 335, 338 | Gone: `chest_core_frame` |
| 811 | Gone: `chest_shoulder` |
| 835 | Gone: `chest_brackets` |
| 895-A | Gone: `chest_hatch`, 1926 triangles for 2200; the mouths of the windows behind the armour stay sharp for it |
| 913 | Gone: `chest_front` |
| 992 | Gone: `chest_top_backs` |
| 102, 203 | **Still there.** Cured in `plain.py` (`tool`); `plain_flat.py -- only 102 203` passes. Comes in with the next run of the group `beams` |
| 212 | **Still there.** The generator can't: 3988 triangles for 3719. Astra's, in `chest_plates_02` |

- **Open:** when `chest_plates_02` is accepted, run `plain_flat.py -- beams`, look, `blend_clean.py`, commit. Not before: it would take 212 and 227 out of the GLB with nothing in their place. `tool` also cuts `chest_flat_lift`; that wasn't run again (no films were found in it).
- **`bores` in `chest.py`:** where a wide and a narrow bore only meet end to end, the narrow one now runs 1 mm on into the wide, in the block-out and in the part. The 56 and 68 "moved" points under screws of 335 and 338 all lay on the lids themselves. The other runs keep their shapes: 20 block-outs with such bores, and `chest_base_mounts` run again, have the same volumes and triangle counts.
- All 23 finished runs outside the flat families pass today's check. 17 came out with the same meshes and were not committed again.
- **In the check now** (`films`, `shells`, `FILM` in `chest.py`): metal of no thickness over 30 mm2, and pockets shut in on all sides. About 0.3 to 2 s a run. The limit was first 15; it was raised because 343 has 27 mm2, the thin end of a blade between two cuts that the design draws too. 981 has 11. A film under 30 mm2 passes.
- `blender -b --factory-startup --python models/chest/src/films.py -- [RUN ...]` searches saved files and prints finds from 4 mm2.
- Not a fault anyone can see: double faces inside solid metal, where a rib was joined on, in 908 to 912, 916 and 917. Pockets no straight look reaches: 930 and 931 (inside the welded hat rib, on purpose), 323 (behind 3 mm gaps at Z 12430, not explained).

**For the design:** 978-B's lid (`belly.py`, `CH-978-B`, third solid) tapers to nothing; it should be 6 mm thick.

**Traps:** a cut's tool with an edge exactly in the face it cuts can leave a film of no thickness: closed, right volume, no fault from the check but perhaps a bare flat, and the pocket can't be seen. Start outside and taper in one go. **The finished runs were searched:** see "Films". A hole the design draws with ten sides leaves metal inside its own circle, which the check can take for a part running into a screw: cut it round after `r.holes`, 0.5 smaller (774-B). triangle limits below the block-out's own count can't pass: compare first. `r.body` before fields, fillers and broken edges, `r.holes` last, or bevels tear the mesh. A filler in an inner corner needs `grow`. PASS isn't a verdict, look at every part enlarged. The check knows only the chest: room for the core and its door has to stand in the brief. Hardware numbers in the chest changed to `C-` where legs use the `H-` number; `models/hardware` isn't rebuilt for that.

**Left, small:** 747's top is flat, not dished; 151's ear ribs are stubs; 132 has nearly the same pocket on every face; plain parts over 0.5 m of runs 1 and 2 for a later pass: 106, 107, 118, 132, 201, 204, 205, 211, 224, 243, 355, 356; `CH-154` and `CH-714` of the round family fail.
