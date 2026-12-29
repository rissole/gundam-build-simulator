# PW1: the waist, the last robot parts that are bare boxes

You are PW1, the lead of this lane, and you do all of it yourself: design checks, briefs where a later run needs one, modelling, checks, pictures and the handoff. It replaces a lead that was stopped half way. Its last commit, "Checkpoint: the lead stopped here", is unfinished and unchecked: read that diff critically before you build on it. This page and the files it names are enough: skip AGENTS.md's skills, the workshop state and the board.

## Rules

- Work only in this worktree, on its branch. Commit there after each finished piece, with a plain message saying what changed. Never push, rebase, amend, switch branch or touch another worktree or the main checkout. You may read other branches and merge the ones named below.
- Change only the files under "Your files". A run that touches others is stopped.
- Start no other agents (no codex, no claude). Stop only processes you started yourself.
- No windows: Blender with `-b`, Godot only headless. No sound work, no speed measurements. Never touch the user's save or running game.
- The repository is public: no names, home folders, scratch paths or tokens in anything you commit. Write `$SWARM_SCRATCH`.
- Scratch files go to `$SWARM_SCRATCH/PW1/`. Remove your big ones at the end.
- **The approved picture decides, by eye, before any check.** Look at your own render beside it and say honestly what is worse. No panels, ribs or grooves that aren't in the picture.
- Never raise a check's limit or loosen a test to get through. A limit that is really wrong: leave it red and say so.
- Things the user has accepted aren't redesigned. A decision that isn't yours: take the careful default, write it under "Questions", go on with the rest.
- The Mac is full: one heavy job at a time, in the foreground, with a long yield. Trim every output. One montage a look, 1600 px at most.
- Near 180k context: commit, write the handoff, stop there. A fresh lead goes on from it.

## The packet

**Why:** three large hip parts stand in the middle of the hall from the first stage on, and in the robot later: a grey box frame, a flat ring with two blocks, a plain tray. They are the waist: PV-300 bearing, PV-301 pinion drive, PV-302 stops, PV-303 yaw lock, PV-310 yoke, PV-311 to PV-314 trunnion bearings, caps, index pin and lean stops, PV-320 lean cradle, PV-330 lean cartridges with PV-P40120 pins, PV-321 chest keys, PV-403 service cassette, PV-404 chest couplings. The hip's armour, frame and cylinders around them have accepted models (`models/hip-pv01/`); the waist only ever got dark stand-ins (`src/waist_daylight.py`). In `game/workshop/assets/hip-workshop.json` they are boxes and tubes. See `$SWARM_SCRATCH/WS7look/compare-01.jpg`, left column.

**Read first:** `design/torso/pelvis-and-waist.md` (parts breakdown, waist bearing, lean pivot, chest receiving connection), `design/torso/hip-build-design.md` (how each part is lifted, fitted and bolted), `models/hip-pv01/NOTES.md`, `game/workshop/assets/robot-look/README.md` with `game/workshop/tools/author_visual_models.py`. Look: the accepted frame and cylinder (`models/hip-pv01/output/frame/round-1/hero.jpg`, `output/pv200/round-3/01-studio.jpg`), `design/game/rig-redesign/concepts/hero-hip.jpg`. Same kit, same finish, same care for details.

**Do:**

1. Model every part above as a real machine part that explains what it does: the bearing with two races, seals, grease nipples and gear teeth that the pinion really meets; the drive with motor, housing and output pinion; yoke and cradle as castings or welded box sections with ribs, bosses, machined seats and lifting points; cartridges like the PV-200's smaller relatives; keys with taper; couplings with their faces, dowels and hoses' ends. Where the design says a part is several pieces but the game has one item, draw the pieces and keep one item.
2. **Interfaces stay the game's.** Bolt holes, seats, pins, bores, the parts' origins and their outer boxes come from `hip-workshop.json` and its fasteners, because the game's steps, cranes and collision use them. If a hole pattern there can't be real (bolts in air, holes through a rib), don't move it: list it. Nothing may cross its neighbours, seated, at 25 degrees of yaw and 10 of lean, nor on its way in.
3. Check against the accepted armour and frame GLBs: no daylight where `waist_daylight.py` closed it, and the 15 mm between moving bodies.
4. **Into the game:** export, register through `author_visual_models.py` (extend its lists; never hand-edit `visual-models.json`), import, and run `test_visual_model_rules visual_models_test workshop_smoke_test crane_ride_hip_waist_test equipment_clearance_test` plus the hip's own fitting cases. The parts must rest on their three stands without floating or sinking; the stands are `game/workshop/scripts/module_supports.gd` and stay as they are.
5. **Still plain for another reason:** PV-101 pedestal, PV-111 liners and PV-400 manifold have true-size models that are deeper than their 0.54 m shelf. Say in the handoff, with numbers, whether turning them on the shelf, or a stand on the floor instead, would let the game show them. Change no shelf.
6. **Pictures:** one sheet with every part alone, one of the waist assembled and exploded, and one beside today's boxes from the same camera. All models together at most 3 MB: the web build carries them.

Commit after each part or pair. If you run long, finish PV-320, PV-310 and PV-300 first with their registration: they are the ones everybody sees.

## Your files

`models/hip-pv01/`, `game/workshop/assets/robot-look/`, `game/workshop/tools/author_visual_models.py`, `game/workshop/tools/visual_model_bounds.gd` and your handoff.

## At the end

Write `design/game/handoff/swarm/PW1-handoff.md`, 60 lines at most: done (with commits), what the pictures show, what is not proven, next steps in order, questions. Commit it. Your final report says the same in 15 lines, with the path of each picture to look at.
