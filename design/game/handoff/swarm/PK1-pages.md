# Chest pages from data

## Stock at the start

Under `game/workshop/scripts`, `desktop_input.gd` owns capture and release.
Placement uses the assembly slots, hands and target selection. An ordinary
fit already needs no controller. A press can mean a button (`equipment_button`),
a straight stroke or a machine cycle. Keep those distinct.

* `seat_work` repeats signed pixel travel for lower, lift, push (the slide),
  stretch and tap. The reel's gentle pull and jerk discriminate by event size.
  Sit, snap and release click. The bar, webbing and seated view have their own poses.
* `pedal_bench` pushes the piston along its projected axis, turns the screw
  right and stomps down. Same bounded stroke, different rate and spring return.
  `head_drive` and `finger_drive` also project a stroke with different travel.
* `nut_wind` already measures circles for the seat, `thread_wind` and
  `line_couplings`. A neck thread saves fractional turns. A seat stroke saves
  the finished piece. `mallet` strikes, `pump_drive` cycles, `core_controls`
  squeezes or traces in stages and `rig_ring` pulls with play and end stops.
  `turn_rig`, `service_crane` and `floor_hoist` own turnover, suspended travel
  and chain state. These need their machine constraints and refusal paths.
* Authors write slot groups, goals, prerequisites, commands and proof in
  `tools/chest_seat.py`, `chest_pedals.py` and the neck authoring code.
  New mechanisms still need grip points, poses and persistence. Even repeated
  actions have hand-written setup, aiming, input and assertions in stage cases.
  `tests/kit/manual_walk.gd` follows cues but normally supplies the work.

## Adding a page

Start with the authoring row for the build. For example, another set of seat
caps uses the existing `thread` action, its fitted slot IDs and a command per
cap. The author emits `hand_moves[command] = {sid, action, label}`, an
`operate` objective on `seat_work` and `completed_by.turned = command`.
Use `group` for interchangeable order. For an ordinary fit, list the slots in
the objective. A neck winding instead names `wind` on the slot with rise,
turns, radius and grip interval. Its proof names `wound:owner.slot`.
Regenerate the build with its author and include the page in the chapter.
Keep the goal short and name what the player acts on.

The movement table is `scripts/hand_motion.gd`. Straight travel uses screen
pixels, projected rods use the part axis, and circles count turns through
`nut_wind`. The controller supplies the physical pose. Reuse requires the
same mechanism, grip and completion proof. New mechanisms still need those
bindings. The table lists separate machines whose constraints differ.

For a known fit or seat gesture in an enrolled chapter the extra cost is
one authoring row, **zero new GDScript files or lines and zero new test
files**. The generated objective, its proof and its chapter entry are still
required. A new pedal mechanism still needs a controller binding. Run
`chest_pages_test` for data, `hand_motion_test` for changes to a movement,
and the affected cue walk for live behavior.

## What was measured

There are 66 pages across Neck box, its walls, seat and pedals. In the
starting inventory, 63 routine cases staged at those four boundaries cost
4,060.2 machine seconds in `tests/case_seconds.json`. That includes 1,249.5
for 21 cue walks, 117.9 for the shared trip case and 2,692.8 for the other
41 cases. The trip includes adjacent stages. These are historical case sums,
not elapsed time or a per-page estimate. Seat alone had 12 hand-written
cases beside 15 cue ranges. A page could extend an existing case.

The trial adds two routine cases. The page audit reads all 66 pages in
one boot. The independent bench drives the controllers and the walk's
gesture driver. No speed run was permitted locally. There is no new GitHub
timing yet. Check the two case times there against the one-minute goal.
No cases retired, so there is no claimed suite saving.

## Fault evidence

The RVK1 short stroke, RVK2 pose and fork, RVK3 moving ears and RVH2
access and reload findings informed these isolated chest equivalents.
Scratch copies of the checks ran with altered data or behavior. The clean
checks passed. Failing logs are in `$SWARM_SCRATCH/PK1/fault_input.log`
and `fault_pages.log`. The scratch generator is `plant.py`.

| Planted change | Diagnostic |
| --- | --- |
| Webbing CH-721 003 below the floor | Page audit found a mesh vertex through the floor |
| Web grip at the bore bush inside the prior leg fork | Page audit found no control approach |
| First E tick drives the screw home | Bench rejected travel before mouse motion |
| Reload restores the number but skips drawing | Bench found the wrong thread angle and rise |
| Buffer points to the centre bracket bin | Page audit rejected the shelf kind |
| Buffer gated on the later bracket | Page audit named the unmet prerequisite |
| Side bracket rotates with the left pedal | Page audit found a moving fixed bracket |
| Second side bracket absent from its cue | Page audit found a missing cue and dependent screws |
| Spoke carrier unhooked before the screws | Page audit found early unhook |
| Right fork rack left up during bottom plate lowering | Authored load sweep hit the rack |

These prove the sampled failure modes on the trial mechanisms. They do
not prove the original machines or justify deleting any existing case.

## Limits and migration

The static world takes the six already-used leg loads and retracting stands
out of collision for one frame. It checks floor capsule space and sight at
standing and crouching heights, final tool clearance with small spherical
probes and hoist translations with authored solids. It checks source
identity, cue data, prerequisites, verbs, grips, supports and release order.
It does not reconstruct every installed neighbour, resolve a winning
crosshair target, prove an entire transport route, inspect visible cue
colour or judge prose. Crane trips check command and task identity only.
The seat's final seated view and the pedal pair's moving context still
need live verification.

The generic cue runner drives trial drags and threads from staged viewpoints
in the ranges being examined. Other work, including most fits, carries and
the seated modal, still uses existing supply. Keep the current ranges and
hand cases through a successful full-stage comparison on GitHub. Then prove
each remaining behavior before retiring a case and record its replacement.

After dock, cockpit, intakes, hatch and sockets land, enroll their chapter
IDs, add their support frames and select existing movement rows by actual
travel, hold and save semantics. Register any distinct interlock separately.
Reuse the bench and page audit, then compare their existing cases against
the unsplit walk. Keep route, handling and save checks until equivalent
failures are demonstrated.
