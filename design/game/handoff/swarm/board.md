# Swarm board

Written only by the coordinator, in the main checkout. Opened 2026-12-24.
Rules: [plan](../../christmas-swarm-plan.md). Worktrees: `.claude/worktrees/<packet>`, branch `swarm/<packet>`.

| Packet | Owner | State | Commit | Blocked on |
| --- | --- | --- | --- | --- |
| L1 leg rig names the missing part | Integration | **on main** (batch 1) | `9a8e15c3` | |
| L1b rest of the calf by hand | Integration | on main (batch 3), both slices; facts for L3 in `L1b-handoff.md` | `8b582521` | |
| C1 crane names the part to fit first | Integration | written: `git revert 27bb3b49` brings it back. Blocked: touching `service_crane.gd` makes the review job check 15 stages, over its 20-minute limit, and the chest and backpack stages fail its reach checks on main too | `1a30b475` | those two stages fixed, or gone with F4 |
| F1 [upper-body interfaces](../../../torso/upper-body-interfaces.md) | Build Sequence | **on main** (batch 1) | `9a8e15c3` | |
| F2 chest concept sheets | Look | accepted with listed errors, on main (batch 2) | `f86154c5` | the user: chest direction page |
| F3 [space study](F3-space.md) | Workshop | **on main** (batch 1) | `9a8e15c3` | |
| F5 where the rest of the parts go | Workshop | done, recommends B (refill); last text fixes not rechecked | `d44b95c0` | the user picks an option; L4 is the first packet that needs it |
| M1 leg model repairs | Modelling | accepted, tests green, on main (batch 2) | `7ccc05a0` | |
| F4 which torso, arm and head stages survive | Integration | done, reviewed, its fixes not rechecked; read `F4-stages.md` | `dfa6d8b6` | |
| S1 shoulder centre 2.20 → 2.45 in five generators, one change | Integration | waiting | | before chest, arms or pauldrons are built |
| P1 power core: concept sheets | Look | accepted with listed errors; on the user's page | `87ef52ff` | the user |
| P2 power core: build and controls, for checkpoint 1 | Build Sequence | accepted for the user's page; not modelled: coil ribs and slot walls are the breakdown's to settle | `swarm/P2` | the user |
| L2 turning the leg over | Integration | accepted, on main (batch 2); four small refusals go to L1b slice 2 | `a394415c` | |
| [L3](L3.md) engine cradle, front stays, first turnover in the build | Integration | slice 1 (crane trip) built and green on `swarm/L3`, not reviewed; paused for the user's yes on [the bolts](L3-bolts.md) (artifact "Engine cradle bolts"). On yes: eight bolts at roll 78 with walkways LOW, catch from Modelling, stage and page rework, slice 2, then one review and `stage_sequence_test` | `31651cc8` | the user: cradle bolts |
| L4–L9 | Integration | waiting | | L3, then the plan's order; L4 onwards needs the storage choice |

## Slots on this Mac

| Slot | Booked by |
| --- | --- |
| Blender (1) | free |
| Godot (2; the user playing counts as one) | L2, M1 (one each) |
| Astra (1) | P1 image run, sandbox on |

## Rulings

- **L2 before the calf** (2026-12-24): the outer shell and hatch need the leg clamps open, so the hip
  clamp must grip, and only L2 gives it a control. Its hand wheel comes from `turnover.md`; the user
  approved the chain and ring, not the wheel by name: list it in the first digest.
- **Workshop generator and layout files:** L2 is their only writer until it merges. F3 delivers a document, no layout edits.
- **`models/`:** M1 only. L1 reads the committed GLBs. M1 leaves the calf stays unchanged and
  touches nothing in `game/`; its new GLBs enter the game with L3, L4 and L6a.
- **Aisle 5:** the last empty back-wall column, the CH/BP drawer columns and the east mouth drawer
  column are kept for the power core (F3). L1 uses the Legs cabinet's empty drawers.
- **Document-only branches aren't pushed** for tests; they queue behind the game branches.
- **Astra sandbox off** is approved for all models (user, 2026-12-24): legs, core, torso, arms, head.
  Limits as told to the user: the coordinator launches, one job at a time, own worktree, writes only
  to its models folder, reviewed before main.
- **L1's fix** is made on `swarm/L1`; L2 merges it before its last push. At merge, add L1's old → new text to the
  playtest checklist and remove "Finish the leg first." from its line 2883.
- **Chest front ties** bolt at the top to a fixed rail above the cockpit opening (Z 14.88–15.04), and the collar is one
  ring. Used on the sheets; Build Sequence confirms the rail in the chest breakdown.
- **Batch 2 is on main** (2026-12-25): M1, L2, F2, F4, F5, P1, P2.
- **Core page is with the user** (2026-12-25): artifact "Power core direction", three questions: core yes/no, clamps A/B, storage A/B/C. No answer yet;
  silence is not a yes. The core breakdown waits for 1 and 2, L4 for 3.
- **L3 to check when it resumes:** some head, core and backpack crane stops against LG-440's store (the clearance test skips them); old
  saves with shells already on; with the leg raised the tower button says "Drive the leg cart to the bay first." while the cart refuses.
- **L2 follow-ups:** the roll ring is a plain full circle, not the kit's arc the user approved: show it on a look page.
  `turnover.md` needs its new positions (ring worked from the left, wheel 0.24 m out of the aisle on a drive housing). L3: building
  is only allowed with the leg lowered and front up. The right leg's turnover hasn't been run.
- **Core breakdown must settle:** the heart's six pins, turning with the heart home, cut the rear ring's inner edge (its face is
  4 cm behind the heart's back, gap 1 cm): raise their hinges or dish the edge. One-piece pins can't fold flat, so they are a
  sleeve and a rod. Coil slot walls and ribs have no settled size. Leads cross the glow from a standing eye: check in rough play.
  Pins with one rod reach Ø0.70 at most if they fold flat, not Ø0.80. The ring's slots get no direct light from the heart, so they
  need their own glow. The three "identical" panels need different fixings. Guide and `core_checks.py` disagree on the nose cover.
- **Chest breakdown must settle:** the front rail overlaps the front lifting-shoe space by 0.06 m in height; the guide draws the
  front ties at Y 1.12–1.20, the specification has Y 1.05–1.12 and ends them at Z 14.65, below the rail.
- **Chest page pictures:** `design/torso/images/` ch01-assembled, -armour, -structure, -side-comparison, -waist-options and
  -vent-options. Vents B also covers the rear waist-bolt windows and latch roots. Both waist options look darker than built.
- **M1 review follow-ups:** before L6a, H05's U-loop lift is 0.33 m, not 0.26 (`build-checks/gen_leg_steps.py:267`,
  `build-steps.csv:37`). With the next leg packet: `robot-look/README.md:125,174-175` is out of date, and the manual draws the
  knee cap as a 200 × 320 plate where the model is a Ø300 disc (`author_leg_prototype.py:375,379`; try 300 × 300).
- **Core build in the game (F4):** when the prepared core's stand goes, add a gate so the backpack waits for the docked core;
  today only the waiting core in the crane order holds it back. The core can't start a new game on the rig, because the hip
  is there. The nose keeps a round solid, or it may jam in the dock. First slice: the nose alone, by hand, with everything
  else unchanged; then the whole core.
- **M1's leftovers:** `cradle-left.glb` enters with L3 (ring bolts are now LG-H24100__011…022), `service-block.glb` with
  L6a, where LG-255 must lift 0.33 m as it goes on (was 0.26). Refresh the spar in `thruster.blend` before any rebuild.
- **Core (P2, P1):** use F3 at `6c2a0d58`, not earlier commits. The rig's jaws are open to change
  ([user, 2026-12-25](../../christmas-swarm-plan.md#old-rigs-are-open-to-change)), but the hip build on that rig must keep
  working and feeling the same. Clamps A or B is still a question on the core page.

- **Roles changed** (user, 2026-12-25): the Workshop lead [decides the layout](../../christmas-swarm-plan.md#the-workshop-lead-decides-the-layout)
  without the user; Build Sequence is also the rig designer and starts from the
  [control table](../../rig-redesign/controls.md#start-here-designing-a-rigs-controls). `swarm/L3` predates this: merge main in when it resumes.
- **Storage (F5) is still the user's:** option B drops their rule "everything present from the start". Asked on the core page
  and again in chat on 2026-12-25; no answer yet. Don't ask a third time.
- **Core controls against the new table** (2026-12-25): no control repeats in neighbouring steps; bolts come up four times, never
  back to back. The rig packet must still settle: Down turns the clamps over *and* squeezes, which breaks "a control never sets off a
  second mechanism" (clamps B avoids it); the lock ring pushes, then turns; and the push must not bring back the dropped tow grip.

## Next for the coordinator

1. Batch 1 is on main (tests and stage sequence green). Batch 2: F4, M1, then L2 and F2 as they are accepted. Keep the local
   branches `swarm/L1`, `swarm/F1` and `swarm/F3` until L2, F2, P2 and F5 are done: they read them.
2. F2: if a sheet needs redoing, launch the image run (sandbox on), then a fresh Look lead judges it.
3. P1: run its images (sandbox on), have a fresh Look lead judge them, then publish the core's direction page.
4. Before the chest build: S1, and a Workshop packet applies F1's list "What the workshop and gantry must
   allow" (chest 5.98 m wide, opening 6.30) and the pauldron stand move from F3; `final-assembly-plan.md` is still old.
5. L2 done: write L1b from `L1-handoff.md` and L2's measurements of A21–A23.

## For the user

**Core direction page (checkpoint 1), at most three questions:** the core's build and look, yes or no (say that Down and the
lock ring each do two things, and that pushing the heart in uses the braces' grab handle; ask if that is the "tow grip" they
dropped); clamps A turn aside (recommended; rebuilds both arms, no separate yes needed since 2026-12-25) or B only rise. The core staying still is my pick, listed; where the parts go (F5: `F5-storage.md` and its three SVGs on `swarm/F5`). For storage, say plainly
that B drops the user's 22 December rule "everything present from the start", changes the aisle signs, and stops a part being
taken off once its aisle has changed (a leg stays on once the chest is on). Tell them too that L1b and L3 add a third shelf
level to three large bays in aisle 5, whatever they choose.
**Chest direction page (later):** back vents. The user chose vents running down to the hip; the approved chest is too
narrow below Z 12.60. A (recommended): stop there, as in the approved turnaround. B: angle them inward, where they
vanish behind the backpack and cross the frame. Also the abdomen's end: A stops
on the upper waist band (recommended; more dark waist than the approved picture), B adds a plate to the finished hip over
the yaw-lock window. And is the slimmer 2.85 m side view acceptable (the picture draws about 3.8 m)?
**Digest:** hip clamp hand wheel (coordinator's choice); turnover before the calf; the chest is slimmer from the side
than the approved picture, because the approved depth is 2.85 m; abdomen ends on the upper waist band (Look's
recommendation, option A); self-fitted head needs far more arm travel than designed, options before the arms.
