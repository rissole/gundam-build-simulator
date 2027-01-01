# Gundam Build Simulator — workshop prototype

Godot 4.7.2 · GDScript · Jolt Physics · macOS desktop · Shared assembly model and nested manuals

The accepted **visual uplift is integrated into main**.
`./play.command` uses Forward+ with atmospheric lighting and procedural concrete/
paint materials and retains the normal `Gundam Build Simulator` save location.
For the renderer fallback, run `./play.command --rendering-method gl_compatibility`.
The startup smoke passes; the user reports substantially better appearance and
performance. Exact FPS and the remaining detailed checks are not yet recorded.
See the [roadmap assessment](../../design/game/final-assembly-plan.md#visual-uplift-spike--2026-10-25)
and [focused playtest](../../design/game/robot-workshop-playtest-checklist.md#visual-uplift-spike--2026-10-25).

The [full gantry detail pass](../../design/game/final-assembly-plan.md#full-gantry-detail--2026-10-25)
adds chamfered steel, recessed anchors, tread plates and level stencils across
the portal, access platforms and side lifts, preserving the measured blockout and
moving clearances. Geometry/control checks and startup smoke pass (52 + 29);
the user approves its appearance; detailed checks and measured FPS remain open. Use
`./play.command -- --stage=complete` to inspect it around the robot with its neck empty.
Sound and console screens remain deferred.

`./play.command` opens the robot workshop, the one game. It begins with the
base foot build: **two heel pads and the 91-piece pitch actuator**, secured to the
left foot. That is **135 playable physical identities** from the preserved
745-piece source inventory. The foot rests in a turning fixture in the hangar's
foot bay, standing in for the left foot's store. Four workbenches have magnetic stands. The numbered aisles start at the Foot Bay end of the parts hall. Once the upright foot is complete, the build continues in the
same session: hip assembly → both legs → chest → core → backpack → both arms →
pauldrons → head on the stand → robot finger. The head stays on its fixed stand
with the crest on the bench. The neck stays empty until the fitting sequence is designed. The right foot stays supplied complete.

After **Second engine covers**, both engines stay on their carts. Load
**Booster bell** with `./play.command -- --stage=booster_bell` for the neck,
rollers, upper ring and tube plate. Pull a yellow grip to index the turntable
by a quarter turn. Bring the key home for the upper ring. **Booster bell wall**
(`./play.command -- --stage=booster_bell_wall`) starts at the tube plate.
Feed each panel screw at the rim before turning the table. A seam needs both
neighbouring panels fastened. The 74-piece shell waits on the table during
the existing Backpack delivery.

Read the [current workshop state](../../design/game/workshop-state.md)
before continuing development. The workshop awaits playtest with the
[checklist](../../design/game/robot-workshop-playtest-checklist.md).

The FA-513 motor starts on the right workbench. Pick it up with E, then click the preview above any free stand. Build the exposed drive first; page 7 fits the FA-510 housing, followed by exterior fittings and cap closure. Its 14-page manual ends with the eyes and installation handoff. The foot manual owns both clevises and the two retained eye-pin connections.

## Equipment controls

Every crane trip is ridden (user decision, 2026-12-19). The crane teleporter has one
control, **Teleport to crane** (user, 2026-12-24): E stands the player on the hook's
platform, looking at its red **Operate** button with the load side in view; there is no
menu. The controls sit on the right-hand rail near the load (user, 2026-12-24), and hide
neither the load nor its receiver from where the player arrives; a trip whose receiver they
would hide has its own arrival spot, `standing` (`crane_controls_test`). A crane already out on a
trip stays exactly where it hangs, loaded or empty, part way through a lift or a
landing, and after a reload. A parked crane, or one whose next load needs another
spreader, goes straight to that trip's boarding spot beside the console with the
player aboard; the next load is the layout's `crane.order` (the hip and the first
leg's trips are one group: whichever can go first). Only something standing where the
crane or the player would appear refuses it. While the platform hangs out of the
player's reach, every ride step cues the console instead of a cap
(`crane_ride.gd` `teleport`, `out_of_reach`). Press E on **Operate**. **W/A/S/D** move the hook where you look, **Space / C** raise and
lower, and **E/Q** leave. Lowering over the load seats the spreader on its lifting
points; the blue magnet switch then engages the magnets (Space is refused until it
does, user decision 2026-12-22). Holding Space lifts the load; the arms are upended
over their rig first. Holding C over the receiver
lands it and seats it, and drives the core along its guide into the dock. The
seat then holds the load, so the blue magnet switch releases it before any bolt
goes in. Fasten afterwards, with the crane gone. The steel switch behind Operate
opens and closes the upper gantry. The arm trips need the lower front opened first.
Ridden routes and their numbers are `crane.ride` in `workshop-layout.json`
([study](../../design/game/crane-hook-ride/spatial-study.md),
[rollout](../../design/game/crane-hook-ride/rollout-study.md)). The backpack closes
on its own hinge drive (a lever beside the first strut's clevis).
Stage setup (`--stage`) drives the crane's own movement commands from code.

**Rig control kit (tactile controls pilot).** The foot jig and the foot rig are
worked by hand: `scripts/rig_controls.gd` builds data-driven handles (jog lever,
selector, hand wheel, toggle clamp, grab handle) that you hold E on and move
(the wheel: circle the mouse). Five types keep their own script: the roll ring
(`rig_ring.gd`: pull its pins with the mouse; the foot rig has a 60° piece of it),
the foot rig's Up and Down buttons (`rig_run_button.gd`: a press starts a run to
its stop, a press of either stops it), the hand chain
(`rig_chain.gd`: S hauls, W runs back, you stand still), the leg cart's drive bar
(`rig_ride_bar.gd`: hold E, W and S drive, and the player rides) and the bay
towers' dock button (`rig_palm_button.gd`, held). The machine answers through `kit_error`,
`kit_at_end`, `kit_rate`, `kit_status`, `kit_value`, `kit_goal`, `kit_set`,
`kit_select`, `kit_lamp` and optionally `kit_pose`; its controls are
`"kit:<id>"` entries. Sounds are synthesized in `scripts/rig_sounds.gd`.
`rig_control_kit_test` works every handle type through desktop input only;
`foot_jig_input_test` does the same for the foot jig and the sole support's rise,
and the `foot_rig_*_input_test`s for every whole run of the foot rig.
Design: [language](../../design/game/rig-redesign/language.md) Part A.

**Rig look.** A rig's drawn structure is a `scripts/<rig>_look.gd` over the shared
builder, `scripts/rig_builder.gd` (the platform kit, merged). For each group that
moves as one: `kit.begin(node)`, then pieces in the node's own space, then
`kit.finish()`; the group is one draw call whatever its colours.
- Every piece takes an id, a palette role (`ROLES` in `platform_kit.gd`: `frame`,
  `foundation`, `moving`, `metal`, `pad`…; `marking` for fixed yellow on the
  floor) and what carries it (another piece's id
  or `"floor"`). `box` / `span` are chamfered, `block` / `block_span` plain; also
  `tube`, `polyline` (hoses), `prism`, `gusset`, `bolt`, `stripes`, `base_plate`.
- Rig kit models: `kit.fitting(id, "slewing_ring", at, carried_by, ["Rotor"])` folds
  nodes into the group; `Kit.moving_part(parent, "cylinder", "Rod", id, carried_by)`
  is a node you pose yourself; `Kit.painted(mesh, role)` paints a mesh of your own.
- `scripts/rig_kit.gd` loads the GLBs and holds the one material of structure,
  kit models and handles (`rig_finish.gdshader`, painted by vertex colour). A new
  colour is a line in `ROLES`; a new kit material name also one in `MATERIALS`.

**Foot cradle look.** `scripts/foot_cradle_look.gd` draws the Foot cradle from the
`foot_jig` layout data: the roll head on its base
plate, the slewing ring, the yoke and clamp beams, the rear jaw bars, the toe
carriage and its lead screw, the core prop, the pit plate and the kit table. It adds no collision: `foot_jig.gd` keeps the cradle's
solids and builds the handles. `rig_support_chain_test` requires its pieces and
walks each to the floor at both ends of every travel; `foot_rig_test` reads every
piece on the roll frame against the foot's collision boxes and against sole
pallet #1 at HANDOVER, so a new piece under or beside the beams must clear both.

**Clamp beams.** The cradle's beam frame (`ClampBeams`: cross member, both
beams, jaws, toe carriage and the handles on them) tips up to 90° about a hinge
tube on the yoke (`foot_jig.beams.hinge`, y 0.86, z 2.10) on two spring struts.
It has no control and nothing of it is saved: `beams_goal()` says where it
belongs (up while the rear clamps are open, no foot is on the cradle and a foot
is still to go to its leg) and `_beams_tick` takes it there (`BEAMS`: a 0.55 s
beat, then a 4 s eased swing) through the guarded sweep. An obstacle holds it
with `beams_held`, which `beams_error(up)` hands to whatever waits: the armour
(`placement_error`) and the loaded foot rig (`foot_carrier._beams_error`). The
crane's trips fly over the raised beams. A load stands it at rest (`_stand_beams`).
`clamp_beams_test` covers the release and the swing up, `clamp_beams_return_test`
the automatic return; both sweep every drawn piece through the tip
(`tests/kit/piece_clearance.gd` measures drawn pieces as convex solids;
`tests/kit/clamp_beams_section.gd` holds their shared steps).

**Leg holding equipment look.** `scripts/leg_holder_look.gd` draws the leg rig's
strongbacks, bay towers and hip clamp, and the joint braces. `leg_cradle.gd` keeps the
solids (its `UNDRAWN` kinds) and calls `pose(records)` with each new pose;
`drawn(member)` is what a cued stop's ghost copies. `passive_joint_restraints.gd` calls
`dress_brace` once and `pose_brace` per stroke. Both hands draw the same meshes, the
right one mirrored. `leg_holder_look_test` reads every piece against the other moving
groups, the solids and the leg's triangles in every machine state and along each brace's
stroke, so a new piece must clear them all. A MultiMesh whose instances move lists its
pieces through `platform_kit.gd` `pieces_of(node)`, which builds them only when a test asks.

**Leg station look.** `scripts/leg_station_look.gd` draws the leg rig's foot clamp,
table, walkways and leg cart with its ride step, and the brackets their levers stand on.
`leg_cradle.gd` keeps the solids (its `UNDRAWN` kinds) and calls `pose(records)`
with each new pose; `drawn(member)` is what a cued stop's ghost copies.
`leg_station_look_test` reads every piece against the leg, the pallet, the foot rig
and the other members in every machine state, so a new piece must clear them all.

**Hip rig look.** `scripts/hip_rig_look.gd` draws the heavy module rig as it holds the hip
(`heavy_rig(blockout)`, called by `module_supports.gd`, which hides the blockout's boxes and
keeps their solids), and for `hip_rig.gd` the keel drawer, both socket stands and the
heavy-part rack. `turn` and `pose_jaws` follow the strokes; the hip's jaws
draw back by the layout's `hip_jaw_travel`. The hip's saddles, columns and jaws hang under
`bulky_insert_pelvis`, so they go when another insert is fitted. `hip_rig_look_test` (sockets, keel, rack, handles,
coplanar faces, budget) and `hip_rig_look_built_test` (the finished hip, and the hip lifted off) read every piece along every stroke;
`hip_rig_look_inserts_test` reads the rig with each later module's insert, whose seats are drawn with it.
`hip_rig_clear_test` keeps the supports out of the hip build's way: the waist's crane routes, every aim point, the rear centre skirt, the mobile platform left behind the rig.

**Hip rig.** The hip is built on the heavy module rig ([design](../../design/torso/hip-build-design.md)).
Its equipment (`scripts/hip_rig.gd`) has these controls: each socket stand's wheel
turns the stand over, a lever runs the keel slide out or in, couplings plug in the
services and the cassette ends, and each fitted armour panel's captive screws are
pressed one at a time. The six hip cylinders are built on the workbenches: a
1.49 m cartridge hangs between a bench's two stands (the bench's long hold,
`bench_N_span`), and turns there in the hand. Its kit cart and barrel rack
stand beside the benches ([design](../../design/game/rig-redesign/hip-cylinders-on-workbench.md)).
The side galleries come from the platform kit (`scripts/platform_kit.gd`, data
`equipment.platforms`): decks on posts with base plates, ochre rails on the outer
edge and both ends (the work edge facing the hip is open, with a yellow nosing),
and a stair of open treads over a hidden walking ramp, railed on both sides. They are put away (hidden,
no collision) once the hip is on the gantry.
The socket, bearing, yoke and cradle are craned in from the stands and the
heavy-part rack (`crane.order` puts these trips first). Data: `assets/hip-workshop.json`,
written by `tools/author_hip_build.py` (`--check` compares) and applied over the
robot definitions at load. Places are the constants near its `equipment_spec`.

**Gantry hip grip.** The gantry holds the hip by the PV-100 horns at its rear
outer corners ([design](../../design/game/leg-holder-and-gantry-grip.md#part-2-the-gantry-grip-at-the-rear-outer-corners-p2)).
The hip rides in 1.30 m above its seat and held C lowers it onto the bearing noses.
Each side has two hold-down hooks, worked by the two handle levers under its arm
from the closed 8.4 m rear leaf: one press runs a hook's whole stroke (pin out,
lift, swing, pin into a keeper). One hook moves at a time, and each aft hook
works only behind its closed fore hook (`hook_order_error`). Geometry: `GRIP` in
`tools/author_workshop_blockout.py`;
motion: `module_supports.gd` (`hook_frames`).

**Leg rig.** The leg holder follows [leg holder and gantry grip](../../design/game/leg-holder-and-gantry-grip.md)
Revision 3.3 (`scripts/indexed_leg_rail.gd`, geometry in `scripts/leg_cradle.gd`,
interlocks in `scripts/leg_rig_interlocks.gd`, controls in `scripts/leg_rig_panel.gd`).
Controls: tap E on the tailstock grip on the portal (players see **Foot clamp**;
each tap runs its one valid stroke: IN, the arm slides onto the sole pallet's lug
pins; then AWAY, or OPEN once the foot rig is bolted to the pallet);
the headstock (**Hip clamp**: a hand wheel on a post behind its track closes it
on the hip ball and opens it); with both clamps holding the leg and the leg clamps
open, the **foot clamp lift**'s chain raises and lowers the leg (W up, S down) and the
**Leg roll** ring on the hip clamp's column turns it rear up and back; a lever on each gallery
deck (**Walkway lever**: STOW, LOW, HIGH; hold E on the knob and look along its
gate, as with the stick); the **transfer table lever**; the **leg cart**'s ride
step (`RIDE` in the panel script: stand on it, hold E on the bar, W and S drive at
2 m/s; both the right walkway and that lane's own must be stowed, and the rider is
swept with the cart); one held **dock button** on each **bay tower** (up to 0.10 m
short of the hip, a second press seats the leg; the same button lowers the empty
tower or the unfastened leg);
and one sprung **leg clamps** handle under each strongback's beam (`CLAMP_HANDLE` in the panel
script; hold E and pull the mouse down past its centre, and the clamps run by themselves). The empty holder only moves released (struts folded). The foot rig's **Next**
runs to the seat and **Back** to dispatch in one tap (**Stop** halts either). At
the seat, **Back** withdraws it from the pallet and carries on home (foot T05);
after the left leg docks, the foot clamp IN and one **Next** from dispatch bring
the pallet back (T06). The
crane's **Empty pallet** trip then takes it to its rest beside the right-foot
store, and the right foot lands on the bare support on its own pallet #2
(`scripts/sole_pallets.gd`: pallet places are derived, never saved). A player on a gallery, stair or the table rides only
the motions that move it; any other stroke waits for them (`_with_moving_passengers`).
The walkways' collision stays in `leg_cradle.gd` (records of kind "collision");
the platform kit draws them: yellow decks on telescopic rams whose heads stay
under the deck, the sliding leaf, a 41° stair of open treads over the hidden
ramp, and two drop bars (the deck's end bar and the stair-head bar) that close
whenever the walkway is off LOW, so the stair never leads into air.
Layout keys: `workshop.rail` from `tools/author_workshop_blockout.py`.

**Moving things in the hangar.** The places the crane serves (Heavy Module Bay,
stores, leg racks, arm parking, the transfer lane) are constants at the top of
[author_workshop_blockout.py](tools/author_workshop_blockout.py).
[The pauldron author](tools/author_pauldrons.py) sets the two pauldron stores. Change one and regenerate: the rig, the
crane trips to and from it ([crane_routes.py](tools/crane_routes.py) plans lift,
carry and approach) and the ride's boarding spots, lamps and call paths follow.
Stage setup drives every trip through the crane's collision sweep, so a carry
that now hits something stops there. A detailed load (the built hip carries
~280 shapes) sweeps a dozen boxes around its shapes first; only when those
touch something do its own shapes decide, and name, the obstruction. The
gantry and robot are not anchored yet.

**Layout guardrails** ([organisation strategy](../../design/game/workshop-organisation-strategy.md)).
[workshop_zones.py](tools/workshop_zones.py) holds the zone grid, keep-clear
aisles, crane corridors and the boarding strip by the console; the blockout and
hip authors run its check after every write and `--check` (and
`test_workshop_layout` runs it routinely): every unit inside its zone, nothing
in an aisle or on the strip, nothing tall under a corridor, no trip carrying
material to a lower-ranked zone, and no gap of 0.05–0.75 m between units. Its
`KNOWN` list only shrinks. The running game's collision is measured by
[layout_limits.gd](tests/kit/layout_limits.gd) in `workshop_smoke_test`'s fresh
boot: islands and narrow gaps, held at or under
[layout_limits.json](tests/layout_limits.json) (lower it with
`WRITE_LAYOUT_LIMITS=1` when they fall). Any stage, with each gap named:
`LAYOUT_STAGE=<id> ./play.command --headless --script tools/layout_limits_report.gd`.
Equipment is placed from zone anchors (`ANCHORS`, `at()`), so moving a zone's
contents is one number. No crane store stands under an overhead deck (the
orientation balcony): its load would strike it on the lift.
The foot and hip kits keep fixed bin slots (`FOOT_KIT_SLOTS`, `HIP_KIT_SLOTS`):
append-only, so a new family never moves another bin. The blockout shelves the
hip rig's kit from `hip-workshop.json` `hall_modules`, written by
`author_hip_build.py`, so a hip kit change needs a second blockout pass. The left
shin's wiring (`author_leg_wiring.py`, latches in `scripts/shin_latches.gd`) works the
same way and is written before the armour. The ends of the left thigh's pipes, hoses and
harness are joined by hand in `scripts/line_couplings.gd`, from `COUPLINGS` in
`author_leg_armour.py`: each end is the closed shells inside its `box`, cut out of the
run's model by `visual_models.gd` `_cut`, and a nut turns like a rig's hand wheel. The leg's armour, `assets/leg-armour.json`, written by
`tools/author_leg_armour.py` (after the hip author, before a blockout pass),
adds its parts, slots, pages, hall kit and crane plate to the left leg only. A
plate is one row of `PLATES`: its GLB node gives the collision boxes and the
bolt seats, and `waits_on` lists design steps whose parts aren't in the game yet.
`docked` plates go on after the leg hangs in the hip; `STANDS` holds each crane
plate's stand, lifting points and way in. A
2 m square around the hangar spawn stays clear (`KEEP_CLEAR`).

Elevators have **Up / Down** onboard and **Call** at each landing. Each press
travels to the next level and stops automatically.

The **mobile scissor platform** has one large red button: **Operate**. Board via
the rear ramp and press E on it. Entering operation faces you toward its tapered
nose. **W/S** drives forward/reverse, **A/D** steers the whole platform, and the
mouse looks freely. It can turn in place. Driving takes about a third of a second
to reach 0.8 m/s; releasing the keys brakes in about 0.2 seconds. Turning also
ramps up and brakes. **Space / C** raises/lowers only while held, stopping at
any height between 0.45 and 2.40 m. Height input brakes travel; W/S and A/D can
drive and steer at any height. **E/Q** leaves, **Esc** stops/pauses, and losing focus releases operation.
There is no separate Stop or height button, and no destination menu.

The platform has no status display. The red button's **Operate** prompt and the
short control hint while operating explain its controls.
If you step off while it is raised, use **CALL ↓** on the low post beside the
rear right of its wheeled chassis. It lowers to boarding height in about 0.9 seconds, waiting for a
blocked descent and continuing when the path clears. The button travels with the
chassis, so it is available wherever you parked the lift.

Driving and turning at any height gently nudge loose parts, including small piles, only when
the full movement is clear. Fixed equipment, held/mounted loads and pinned piles
stop movement. Riders, hand loads and resting deck cargo use shared equipment
support. Raising/lowering checks the deck, cargo and scissor arms without nudging
obstructions. Return the lowered lift inside its marked parking berth when a
rig needs that space; its complete rotated footprint must fit.
The rear ramp has a closed thin plate with yellow edges and crosswise treads;
its solid walking shape still meets the lowered deck.

Elevators, shelf cargo, loaded crane and leg holder check
only nearby travel for obstacles. They wait, name the obstruction and resume
when it clears. Loose blockers are outlined when you are not aiming at another
pickup. **STOP** cancels automatic resumption until you explicitly resume.
A waiting holder can return; a waiting crane transport offers
**Return to…** along its existing route. Crane lifting/lowering retains its
support-transfer interlocks. Free driving replaces the platform's fixed route and its pending lane marking.

![Elevator panel with two labelled vertical-travel buttons](../../docs/images/workshop-lift-controls.png)

The earlier platform MOVE/menu screenshots are superseded by the red Operate button; its presentation awaits player review.

Rail, foot-rig and heavy-module-rig buttons also carry face labels. Their
existing staged movement and Stop/recovery functions remain available.

These screenshots were captured with Godot's real renderer from supplied camera
poses, with the manual closed for the physical-panel views. UI presentation was
inspected; **regressions were not run**, as requested. Follow the
[focused controls checklist](../../design/game/robot-workshop-playtest-checklist.md#focused-controls-check--2026-10-24)
for hands-on verification. Reproduce the screenshots with:

```sh
./play.command --windowed --resolution 1440x900 --disable-render-loop \
  --fixed-fps 60 --script tests/equipment_ui_review.gd -- --review-tag=review
```

Append `--platform-only` after the review tag to capture just the platform controls,
and supplied onboard driving view.

The capture manifest records input/image hashes. Its supplied empty-crane poses
illustrate UI states and do not establish successful delivery or reachability.

## Launch

Double-click [play.command](../../play.command) in Finder. The game opens the robot workshop in **non-exclusive (borderless) fullscreen** and asks where to start: **Continue your workshop** (or **New workshop** when nothing is saved) is selected, so Enter or Escape plays straight away; any [stage](#stages) can be chosen instead. Your saved build is restored when you relaunch; saving is manual through the pause menu or closing the window (see [Saves and checkpoints](../../design/game/robot-workshop-plan.md#saves-and-checkpoints)). **New workshop** in the pause menu starts over. Escape releases the mouse and opens the grouped controls menu; Escape or **Resume** returns to the build. Godot uses a fullscreen desktop on macOS.

`play.command` passes its arguments to Godot, so the same command opens the
editor and runs tests. From a terminal at the repository root:

```sh
./play.command                                  # choose where to start
./play.command --stage                          # list stages in build order
./play.command -- --stage=pelvis                # play from a later stage
./play.command --editor                         # open the project in the Godot editor
python3 game/workshop/tools/run_regressions.py --only stage_contract_test
```

Godot options go before `--`; game options such as `--stage` go after it. You can
also open [project.godot](project.godot) in Godot 4.7.2.

The launcher uses the task-local Godot installation at `$HOME/.cache/gundam-tools/Godot-4.7.2/Godot.app/Contents/MacOS/Godot`. It also accepts `GODOT_BIN` and can find a `godot` command or `/Applications/Godot.app`. The official macOS download was checked against its published SHA-512 manifest before installation. Before each game launch, it refreshes the script-class cache and incrementally imports changed assets, including after a pull. Editor and explicit import commands run directly. To refresh manually, run `./play.command --headless --editor --import --quit`.

## Web build

The browser build is published at https://rissole.github.io/gundam-build-simulator/.
It updates only when you run **Actions → Deploy web build → Run workflow** (or
`gh workflow run deploy-web.yml`), which exports the branch you pick in a few minutes.
To try an export locally first, run `game/workshop/tools/export_web.sh` and serve
`builds/web` with `python3 -m http.server -d builds/web 8060`.

The browser uses the Compatibility renderer, with the same light and paint as the desktop
([hangar_dressing.gd](scripts/hangar_dressing.gd): one shadowed key, a static pale sky for ambient
light and reflections, SSAO, linear tone mapping). It compiles
each shader the first time it draws, and browsers keep no shader cache, so turning around used
to freeze the game. [shader_warmup.gd](scripts/shader_warmup.gd) now draws every material and all
six view directions behind the loading bar before the picker opens and after a stage is prepared,
and keeps the bar up until frames are fast again. One striped bar runs from the first byte to the
picker: [web/shell.html](web/shell.html) draws the download and engine start, and
[loading_screen.gd](scripts/loading_screen.gd) reports each startup step, then draws the same bar
in game for stage preparation and on desktop. Every run stores its step times (browser storage and
`user://loading-times.json`) and the next run sizes each part of the bar by them. It runs
single-threaded and saves to browser storage. Closing the tab does not save, and the pause
menu has no Quit. Crouch and lowering use C, not Ctrl: Ctrl+W, T, N and Tab are browser shortcuts. [Playtest notes](../../design/game/robot-workshop-playtest-checklist.md#web-build--2026-12-18).

## Stages

`./play.command -- --stage=<stage>`, or choosing a stage in the stage picker
(shown on launch without `--stage`, and from the pause menu's **Reset to stage…**),
starts later in the build. It scripts the
earlier work with the same model and equipment commands as the mechanical tests,
then enters play once preparation succeeds. A preparation error leaves the game
paused with its explanation. Fastenings and rigging are supplied, so this is not
playtest evidence. A stage launch never loads the save, but Save overwrites it
with the stage plus your progress since; closing the window saves only if you
changed the build after the stage. Restart re-runs the stage and keeps the save. Wait for
the preparation overlay to close before using the controls. Tests start at a
stage the same way, with `boot_workshop("<stage>")` in [tests/kit](tests/kit).

Stage ids and the picker's text live in [build-stages.json](assets/build-stages.json),
which `./play.command --stage` also reads.

A new workshop starts in the orientation room behind the hangar's west wall
(stage `orientation`): pick up the orientation manual, build the drive cog, open
the door, and take the robot manual at the top of the stairs. Every later stage
supplies that room and starts in the hangar. The room's content is written by
`python3 game/workshop/tools/author_orientation.py` from the models' cog sources;
[orientation_room.gd](scripts/orientation_room.gd) owns its door, lock, manuals and
which manual is held. [Plan](../../design/game/orientation-room-plan.md).

## Building the left leg

The [robot workshop plan](../../design/game/robot-workshop-plan.md) describes
every stage; the stage picker lists what to check in each. Start at the leg with `./play.command -- --stage=pelvis`
and deliver the hip assembly first. The original leg-only journey's evidence is
[archived](../../design/game/history/leg-workshop-m3-plan.md).

1. The finished foot rides the sole support (on sole pallet #1) from the foot
   jig. At the **foot rig**, one **Next** raises it, turns it and seats it on the
   horizontal holder. After the shin is bolted, tap the **foot clamp** in, then
   one **Back** withdraws the foot rig and sends it home.
2. At the **crane teleporter**, press E to **Teleport to crane** and ride the next
   leg part in build order (shin, knee fork, upper-leg beam) to the leg rig, as in
   [Equipment controls](#equipment-controls). Release the magnets, then fit the
   part's retaining hardware.
3. Follow the **Structural left leg** manual for ankle fasteners, the main
   disconnect, bearings, spacers, fork, axle, cap and beam fastening. Small
   hardware uses pockets; knee components and the harness use ordinary carrying.
   The axle enters from the side marked as its extraction aisle. Harness and
   knee work can proceed independently after the ankle flange is secured.
   Fit the harness from the side away from the crane racks, standing back toward
   the knee so its upright bundle has room to turn clear of the ankle brace.
4. With every structural connection complete and the crane raised, follow the
   hip manual: open the hip clamp, pull back the foot clamp, move the table to
   the hip notch, stow that side's walkway, ride the leg cart to the bay, open the
   lower gantry and hold the tower's dock button; a second press seats the leg. The
   holder keeps supporting the leg.
5. Carry either **PV-120** half onto a personnel lift, click the component shelf
   to store it, and ride **Up**. Retrieve and seat it, then fit its two washer/bolt
   pairs from below. Ride **Down** to ground and repeat with the other half. The
   shelf holds one two-hand component, so the halves make separate trips.
6. Full hip retention lets the **leg clamps** handle release the holder. The
   secured leg stays mounted; the empty holder lowers and returns, closing the
   right leg clamps switches it to the right hand, then the foot rig recovers the pallet. The
   crane takes that empty pallet to its rest, and the right leg follows the
   same steps with the supplied right foot, landed on its own pallet.

## Collecting and building

1. Follow the numbered aisles from **Foot** (1–2, nearest the Foot Bay) through **Hip** (3–4), **Limbs & torso** (5) and **Head** (6). Each kit (the foot's frame-up parts, the hip rig's parts) starts at its first aisle's mouth. Each drawer and shelf shows its part ID, image, name and count. The **Fasteners** cabinet between aisles 2 and 3 holds W-12, W-24, H-12030 and H-12050.
2. Press **E** on a drawer to fill a pocket with up to **20 copies** from the available stock. A matching pocket is topped up; otherwise an empty pocket is used and selected. When all ten pockets are occupied, E replaces the selected stack and returns the displaced pieces to their drawer. An empty drawer never evicts stock.
3. The **ten persistent pockets** are hotkeyed to **1 2 3 4 5 6 7 8 9 0**. Their images, IDs and quantities show what you actually have. Switching manuals or pages never changes the bar. There is no shared item-count limit.
4. **B clears the selected pocket anywhere**, returning the whole stack to its drawer. Small parts never become loose world objects. **Q** sets down a carried shelf component or assembly. Hands operate separately from the hotbar; no numbered key is reserved for hands.
5. The top-right **current step** panel shows the chapter, step, a one-sentence goal and a checklist that ticks itself from the build and the machines, with counts such as 1/2 and a note for the current item. **Tab** hides or shows the panel. **M** opens the **manual**: chapters with each step marked Done, In progress, Ready to start or Locked. Select a step to read its objectives; **Enter** tracks it. M or Escape returns to play. **Page Up / Page Down** scroll pages that still use prose. Objectives use the same part IDs as the drawers and shelves.
6. Pick up the FA-302 heel pad between the stands on either workbench with E and click the preview above any free workbench stand. Stock FA-305, W-24 and H-24120 in separate pockets. Fit four FA-305 sleeves, seat the pad at either heel position, then fit W-24 before H-24120 at each connection.
7. Pick up FA-513 from the east end of the right workbench and suspend it on any free stand to start the FA-500-P pitch build. Assemble the exposed drive using the fixture for support. Fit FA-510 after the rod, fasten the motor through the open rear and the retainer from outside, then add the guide, sensors, seals and caps. The foot manual then covers both FA-220 clevises, seating FA-500-P, and retaining both ends with FA-221, FA-222, W-12 and H-12030.
8. Use **E on the foot bay controls** to select **Upright**, **Sole left** or **Sole right**. The mechanical cradle turns the supported foot gradually. Walk around it and use the ramp/platform to reach the exposed connections.
9. After securing both pads and the pitch actuator, choose **Upright**. The crane collects the finished foot from the fixture for the leg build. Clear people and loose components from equipment paths; an obstruction stops the equipment until the path is clear. Opening the pause menu also pauses equipment movement.

## Assembly and recovery

Fitted parts stay fitted. Before you fit retention, the machine supporting a load
may still be able to return it. For example, hold the tower button to lower a
newly seated leg. Once fastening starts, finish the retention and lock pins,
release the leg clamps, then lower the empty tower. A ridden crane leaves a
landed load in place.

For loose hand parts, follow the manual highlight and press **E** to pick up
the part. Saving and reloading returns loose hand parts to stock.

**Placement follows physical compatibility and access.** Any compatible ready
connection can be built, including on another page or assembly. Aiming and adding
components refine manual suggestions without silently switching the reader.
Assemblies retain their chosen recipes and physical identities.

## Saving

A normal launch saves to `user://workshop-save.json` (on macOS,
`~/Library/Application Support/Godot/app_userdata/<project name>/`) each time a
component is set, and restores it on the next launch. The crane reloads parked;
hands, pockets and loose parts return to their drawers; a machine moving at save
time reloads at its last stop. An invalid save is deleted, never migrated. **New
workshop** deletes it. Tests and tools never touch it; a stage run (`--stage` or the
stage picker) doesn't load it, and only replaces it when you save. A
machine's `capture()`/`apply()` must round-trip its at-rest state, including its
supported load; see [Saves and checkpoints](../../design/game/robot-workshop-plan.md#saves-and-checkpoints).
Equipment still captures and restores its own state, which the stage runner uses.

## Rope access (gantry v2)

The upper walkways form a loop around the robot. Fixed side runs connect the
front landings to the rear walkway, passing around the rear elevator even when
its car is downstairs. The front leaves open for crane deliveries; the route
around the sides and rear remains available. Rappel controls use hover tooltips.

The physical **UPPER GANTRY** panel beside the left lift on its fixed upper
landing provides **OPEN / CLOSE** through normal E interaction.
Close the leaves after delivery before using a front rope. Leaf movement waits for
riders and clipped front ropes. Closing also waits for crane cables in the
crossing. Lower access stays independent. The tracked manual cues Close first
when it is a rope prerequisite.

At a 20.6 m walkway station, aim at **Clip in** and press **E**; its guard gate
opens only for the attached player. Step through to hang. **Space** rises and
**C** lowers: short taps move slowly; holding accelerates to 4.5 m/s in about
0.6 seconds. Releasing locks the line length immediately. Below the boarding
clearance, **WASD** pumps a pendulum swing relative to your view; reverse with the
motion to build momentum. Offset is capped at 1.5 m. Release to settle toward
plumb, or hold into a contacted surface to brace there for normal building work.
Space/C also change length mid-swing. Grounded, clipped movement keeps the
0.35 m slack limit. At the top, move back toward the walkway.
The rear boom allows a supported traverse between its tip and the walkway.
Boarding automatically uses the normal crouch capsule beneath the davit/boom;
normal carrying and collision rules remain active.

Normal E interaction, reach, sight and carrying still apply while swinging or
braced. **Q** unclips anywhere: in the air the player falls, with the swing they had.
While hanging with something in hand, the first Q drops it. After unclipping, Q sets
down carried parts. The free line runs up into its reel by itself, so every climb starts
at a walkway station. Clipping shows the permanent rope status without a duplicate
temporary message. A clipped front rider holds upper-gantry movement with “Unclip the rope”.

Gantry v2 is merged into `main`; the 2026-10-31 recheck sweep passed its rope-access checks
([archived playtest section](../../design/game/history/playtest-checklist-archive-20261218.md#gantry-v2-rope-access--2026-10-27)).
Mechanical fixture checks do not establish usability or visual acceptance.
Backpack hinge access remains an open design challenge.

## Controls

| Input | Action |
| --- | --- |
| WASD / mouse | Move / look; while hanging, pump swing / free look (hold into a surface to brace) |
| Shift while moving | Move faster |
| Space | Jump; while clipped to a rope, hold to ascend |
| C | Toggle crouch; while clipped to a rope, hold to descend |
| E | Stock/refill a pocket, carry a component/assembly, or operate a bay control |
| 1 2 3 4 5 6 7 8 9 0 | Select one of the ten pockets |
| Left click | Attach the selected small part, or place the carried component/assembly |
| Q | While clipped to a rope, unclip (hanging with full hands, drop first); otherwise set down the carried component or assembly |
| B | Clear the selected pocket anywhere; its stack returns to storage |
| Hold R at work on a workbench, then the mouse | Turn it any way; the near side follows the hand and the view holds still. |
| Hold Shift while turning | Snap to eighths of a turn |
| Mouse wheel, or two fingers on a trackpad | Inspect zoom |
| Tab | Show/hide the current step panel |
| M | Open/close the manual; Escape also closes it. ↑/↓ select a step, Enter tracks it |
| Page Up / Page Down | Scroll steps that still use prose |
| Escape | Open grouped controls, Resume, Reset to stage…, New workshop (Restart build in stage runs; asks for confirmation) or Quit |

Each of the ten pockets holds one small-part type, with up to 20 copies per stack. Assemblies and shelf components are carried separately using the assisted grip. Attachment reach is initially 2.35 m from the camera/player to the actual connection, and pad connections use a 15 cm targeting radius; actuator component targets use 24 cm. These are tunable prototype values.

## Implemented behavior

- Metre-scale source geometry: the preserved 745-mesh foot, with 135 active identities in the foot build, plus procedural leg, hip assembly, torso and arm assemblies. The [head](assets/head/eye-build.json) uses the stand and bench.
- One final-assembly hangar hosts the whole build: parts hall and workbenches, foot bay, gantry, indexed leg holder, personnel lifts with shelves, mobile platform, service crane and module fixtures. Equipment preserves real support ownership while players fit reachable hardware.
- Firm two-handed carrying. A collision-aware kinematic grip follows the camera without a spring or angular momentum. Translation is swept against scenery and turning checks intermediate orientations. Dropping restores normal rigid-body physics. Placement still checks the swept approach and destination against scenery and loose obstacles.
- Work on each workbench stand turns freely in the hand (`scripts/work_stands.gd`) and is saved as it was turned; an empty stand goes back as it was. The foot uses a mechanically supported cradle with controlled work positions and an access platform/ramp; the crane collects it from the fixture. Equipment movement preserves mounted child poses and physical identities; parent construction waits until it is stationary in the assembly bay.
- Reachable pickup and collection targets under the crosshair get a thin contour; fixed equipment keeps its Operate prompt without a contour. Work that turns on a workbench has a quieter one round the outside of the whole, green while it is in the hand (`work_stands.gd`). Up to four recently focused objects reuse hidden contours, which inherit their source meshes' motion and visibility. Geometry, material and assembly changes invalidate the relevant cache; stable focus avoids hierarchy scans and renderer transform updates. Compact world prompts follow the object and use keyboard keycaps; obstacles hide both. With no part selected, unfinished builds keep one whole-assembly pickup prompt. With a selected part, nearby connections take priority; E still picks up their containing assembly. Aiming at the whole in-progress workpiece uses its cached bounds to reveal a compatible, ready destination in yellow within 6 m. The prompt asks you to move closer or aim at the highlighted connection; precise, reachable aim turns it green. Yellow guidance alone never permits attachment. Scenery, missing prerequisites and moving equipment suppress distant guidance. A valid green attachment preview stands on its own, while blocked or incompatible actions retain explanatory feedback. Placement never outlines the entire receiving assembly. Prompt and preview share one approach check per update; actual clicks recheck collision, and settled carried parts skip redundant rotation sweeps.
- Translucent in-game manual, notification and inventory panels; opaque pause/help and manual-browser windows with the workshop visible around them. The compact ten-pocket bar uses square cards with readable IDs, functional variants and counts. Hand and two-hand components are centered by their geometry, with size-aware forward clearance and solid collision.
- Toggle crouch (C) movement with a lower camera/collision capsule and an overhead clearance check before standing.
- Ten persistent pockets with baked part images, IDs and per-stack counts. The separate hands summary appears only while carrying and replaces pickup popups; selected pocket information stays in the action bar. The grouped Escape menu offers keyboard focus, resume, confirmed restart and quit.
- Non-exclusive fullscreen at launch, with the HUD scaled to the display.
- Finite labelled drawers for small parts, open shelves for larger components, and part-ID tooltips. Small stock has no loose 3D meshes or physics bodies; installed parts and attachment previews still use their source geometry.
- Interchangeable matching hardware. The chosen socket supplies the destination, while the installed object retains its physical identity.
- Preview and installed rendering use the receiving slot's source mesh and pose together. Some source fasteners bake their orientation into their vertices, so reusing another instance's mesh with only a new node transform gives an incorrect fit. The consumed physical identity remains in the assembly model and visual metadata.
- Suspended and mounted assemblies use static freeze mode to follow their parent through continuous rotation. Pickup restores the collision-aware carrying mode; dropping restores dynamic physics.
- A shared, input-independent assembly model for slot prerequisites, compatible types/variants, milestones, unique ownership, and supported returns. Two pad instances use one authored definition; their parent owns the seating and fastening slots.
- Independent mounting-point order, a ghost preview, reach/occlusion checks, and explicit failure feedback.
- A filesystem-style manual browser with expandable build folders, step progress and clickable breadcrumbs. It pauses play, reuses the existing diagram viewports and preserves each selected page.
- Authored diagrams retain their meshes when only installation progress changes. The actuator housing stays opaque throughout construction; the remaining motor fastening uses the open rear, and retainer fastening uses exterior lands. Once both caps are secured, the actuator hides explicitly enclosed components. Exterior fittings remain visible, including the radial retainer screws. Ordinary gameplay is capped at 60 FPS.
- A parent foot manual and three independent child manual sessions, with authored steps, remembered pages, model-based illustrations, automatic progress, and completion sound/glow.

## Verification

Run the headless regression set from the repository root:

```sh
python3 game/workshop/tools/run_regressions.py
```

The default is the explicit fast routine suite (four workers), including model,
small-scene physics, source geometry, Python runner contracts and one fresh-workshop
smoke test. `--list` lists routine cases; `--only NAME ...` narrows the selection.
Three warm runs on 2026-10-25 passed all 28 routine cases in 8.82 s, 8.72 s and
8.77 s, including startup/fingerprinting and excluding asset import.
A run over 60 seconds warns and finishes normally, then lists the slowest tests.
Improve slow tests rather than raising the performance budget. Hang timeouts,
engine errors, missing/failed summaries and changed inputs still fail verification.

Import assets separately before the first run with
`./play.command --headless --editor --import --quit`. Test timings exclude import.
Logs, input hashes and total/per-case timing live under `verification/regressions-*`.

Whole-build replays and expensive geometry investigations are separate diagnostics.
Run them only when explicitly requested, naming the relevant cases:

```sh
python3 game/workshop/tools/run_diagnostics.py --list
python3 game/workshop/tools/run_diagnostics.py --only arm_delivery_test
```

Diagnostics have no default/run-all selection and cannot be selected through the
routine runner. See [coverage migration and test contracts](tests/TESTING.md) for
retained assertions, isolated replacements and the exact diagnostic boundary.

Current status and remaining human acceptance are recorded in the
[workshop state](../../design/game/workshop-state.md).
The earlier [structural milestone](../../design/game/history/leg-milestone.md#final-verification)
records historical results for the retired hoist workflow.

The linked test scripts generate local JSON audits under `verification/`. Audits,
screenshots, meshes and review galleries are ignored local outputs. Historical
review results are summarized below, but their captures and exact input hashes
are no longer kept in Git. Fresh visual approval requires a new local capture
and inspection of the affected scope.

- [Manual page audit](tests/pockets_workshop_test.gd): runtime page views across the heel-pad and pitch builds, covering step-only lists, quantities, prepared assemblies, instruction references, unique installation coverage and available stock. Overview/readiness pages have no component shopping list.
- [Pocket model audit](tests/pockets_model_test.gd): ten stacks of 20, top-up, full-bar replacement, clearing, empty-drawer atomicity, and exact physical identities.
- [Power core's storage](tests/core_storage_test.gd) takes every core part by real input and puts every finished sub-assembly on and off the waiting rack.
- [Parts hall](tests/parts_hall_test.gd) checks family assignments, clearances, shelf pickup, workbench controls and pauldron routes in isolation.
- [Pocket workshop audit](tests/pockets_workshop_test.gd): all ten number keys, immediate hotbar counts, manual independence, drawer/shelf images and IDs, three drawer heights, clearing away from storage, separate carrying, scrolling and layout. Hotbar/catalogue images use no live 3D viewports.

- [Pitch model audit](tests/pitch_model_test.gd): inventory counts, manual construction order, cap dependencies, carrying exclusivity, and combined 135-piece completion.
- [Part compatibility audit](tests/part_variants_test.gd): pooled stock, both copies at opposite compatible endpoints, exact installed identity, incompatible variants at ready connections, and actual imported geometry equivalence.
- [Pitch desktop audit](tests/pitch_build_test.gd): Collects and fits all 90 additions around the starting motor through desktop controls, compares actual installed vertices against the source at every construction page, previews all fitted child meshes and installs the completed actuator with all 18 mounting parts, and checks station/foot rotation. It also checks the housing-free first step, enclosed-part visibility and complete preview visibility.

- [Diagram cache audit](tests/manual_diagram_cache_test.gd): 10 checks; authored figures reuse their panels and meshes through progress changes, while changed views and automatic diagrams still refresh.

- [Original state regression](tests/state_test.gd): checks independent order, finite stock, pocket clearing/refilling, identity and completion.
- [Generic model audit](tests/assembly_model_test.gd): 45 checks including invalid references/cycles, duplicate ownership, incompatible variants, shared stock, nested mounting, and a separate three-slot recipe with a differently named parent. The alternate recipe is a state-level fixture, not new playable content.
- [Pickup outline cache](tests/interaction_outline_test.gd): retained contours, continuous inherited motion, nested part changes, transparency, bounded eviction and source/manager cleanup without a renderer.
- [Centered carrying](tests/centered_carry_test.gd): off-origin geometry, continuous camera rotation, large components and real wall obstruction.
- [Geometry audit regression](tests/geometry_surface_audit_test.gd): known harness failure, near-coplanar faces, valid contacts, transformed meshes, indexed/unindexed triangles and conservative occlusion checks.
- [Supported model](tests/supported_model_test.gd): named support ownership, authorized transfers, equipment-only handling, supported lift-off and atomic rejection.
- [Robot content](tests/robot_content_test.gd): robot stock, playable slots, crane-task sources and the complete leg and hip graph.
- [Stage contracts](tests/stage_contract_test.gd) cover orchestration and handover routinely; [stage sequence](tests/stage_sequence_test.gd) retains the complete build as a named diagnostic.
- [Leg content](tests/leg_content_test.gd): complete structural recipe, stock identities, compatible swaps, unique manual coverage and actual source geometry at the ankle, knee and hip interfaces.
- [Access lifts](tests/access_lift_test.gd): occupied travel, carried-part clearance, gates, headroom, blocked movement and pause behavior.
- Earlier pad captures showed independent builds and completed pads. Those images
  are no longer kept in Git; rerun the affected review when visual evidence is
  needed.

```sh
python3 game/workshop/tools/run_regressions.py --list
python3 game/workshop/tools/run_regressions.py --only staging_policy_test stage_contract_test workshop_smoke_test
python3 game/workshop/tools/author_leg_prototype.py --check
```

These commands run headlessly. The scenario tests exercise the desktop input adapter and actual physics/targeting without opening a window. Test input is isolated from live desktop events. The pitch test can also use `--fixed-fps 60` to advance simulated time faster. `--swap-identical-parts` supplies the second copy first through normal collection and checks the installed receiving geometry. Headless runs skip audio playback. Rendered verification is a separate, explicitly requested check. Automated checks verify functionality; human play remains the test of pacing and comfort.

For a repeatable empty-handed mouse-look measurement, keep the game in front
until this 20-second run closes:

```sh
./play.command --script tools/benchmark_mouse_look.gd -- --seconds=2 --input-events=8
```

It compares standing still with circular camera movement at arrival and beside
the foot, while timing input, targeting, ghosts and markers separately. Each
sample records frame time, actual draws, focus and render workload in a unique
`verification/mouse-look-*/audit.json`. The run rejects blocked camera input or
skipped rendering, including macOS stopping draws after an alt-tab. Headless runs
measure CPU work only. Synthetic events exercise Godot's viewport input pipeline;
they do not measure physical mouse sampling or input-to-display latency. Do not
use `--fixed-fps` for performance measurements. `--force-draw` is a separate
render-throughput diagnostic and does not establish normal presentation pacing.

For an explicitly requested workshop environment review, capture repeatable player
views with the actual renderer:

```sh
./play.command --windowed --resolution 1440x900 --disable-render-loop \
  --fixed-fps 60 --script tests/workshop_visual_review.gd -- --review-tag=survey
```

This writes 14 views of the ramp, platform, signs, storage, carrier joints and
guided rotation into a unique `verification/workshop-*` directory. The manifest
records camera poses, source hashes and image hashes. Inspect these images before
recording visual approval; this environment survey does not replace an assembly
manual review or a performance measurement.

Append `--review-harness` after `--review-tag=survey` for nine focused lower
carrier views, including five small camera offsets across a runner/wheel joint.
To run just the headless geometry checks:

```sh
python3 game/workshop/tools/run_regressions.py --only geometry_surface_audit_test
```

For a focused rendered storage/pocket-label review, run `./play.command --disable-render-loop --fixed-fps 60 --script tests/pockets_desktop_test.gd -- --pockets-review`. It prints a unique `LABEL_REVIEW_OUTPUT` directory containing the shared retaining-ring stack and both collar/gasket variants beside their storage labels and manual. The flag rejects the headless dummy renderer.

The repaired actuator passed a 2026-10-21 visual review of all 14 child pages
and three parent installation pages, including every placement, both receiving
frames, full assembly preview and continuous rotation. Receiving holes, seats,
fastener access, sensor/cap clearance and eye/pin interfaces were repaired in
the source models; step diagrams expose those connections. This is a historical
outcome: its inspected images and exact hashes are no longer in Git. Source
geometry agreement alone is insufficient for fresh visual approval.

The later motor-first review covered the changed sequence, rear motor/radial
retainer fastening, rear-cap clearance, opaque visibility and final mounting.
It recorded 117 model, 290 desktop and 113 geometry checks, plus scoped rendered
inspection. Closed-actuator visibility dropped from 203,291 to 128,528 triangles
(36.78%); this does not measure whole-scene FPS or laptop temperature. A separate
manual browser review covered navigation and layout. These review outputs are
local and are no longer kept in Git.

The historical scalability review checked stable
source identities, generic nested mounting, structural collision and carrying,
manual-independent placement with suggested manuals, and repeatable asset repair.
The final headless suite passed 17 cases / 1,790 checks; source tools passed 11 Python
tests and a real Blender reordered-generation audit of all 745 identities.
Inspected renderer evidence covered five child pages, all three parent installation
pages, both pads through rotation, the suggestion browser, and a synthetic
four-level assembly with a large hollow frame. Source geometry was unchanged by
compaction: all 745 instances matched, while the GLB fell from 68.36 to 60.09 MB.
Its detailed report and images are no longer kept in Git; these historical
results do not establish current visual approval or whole-robot performance.
The FA-01 review capture tools (`tools/pitch_review.gd`,
`build_pitch_review_gallery.py`) were retired with the FA-02 identity switch.

For a focused repair, append `-- --review-pages=pitch-04,foot-06` to the capture command, selecting the changed and dependent pages explicitly. Normal build/ownership checks still run, but only selected pages produce images. Include `pitch-14` or `foot-06` when preparation or mounted rotation needs review. Capture generation does not grant visual approval. Inspect and record the affected pages; without the archived images, prior visual decisions cannot serve as a verified comparison baseline. The remaining default-workshop pages and both compatible pad placements still need the [full review process](../../design/game/foot-prototype-plan.md#manual-and-assembly-visual-review).

## Scope and current limits

The chest and core are fitted. The backpack and arms still use prepared modules. Head assembly ends on the stand. Manual saving is implemented (see [workshop state](../../design/game/workshop-state.md)).

The reusable construction model owns prerequisites, inventory, carrying capacity, milestones and supported returns. `component_interaction.gd` projects arbitrary authored component slots into desktop collection, grip, placement, and service views. Pad connections retain their established four-opening adapter. The generic model supports the new content without requiring pad-shaped rules.

Carried collision uses structural primitive compounds; authored fixed receiving frames can use exact mesh openings. Internal work uses an explicit assisted service policy, while scenery and carried-part approaches remain solid. It does not simulate threading, torque, load dynamics or every internal insertion. Powered articulation and services beyond the main ankle disconnect remain outside this structural milestone. The user accepted the earlier foot-workshop playtest on 2026-10-22 and the leg-bay equipment trials on 2026-10-23. Human playtest acceptance of the robot workshop remains separate. No rendered review was requested. Laptop temperature and on-screen frame time still need measurement during normal play; the detailed foot remains a substantial rendering cost.

The room and new structural parts are functional blockouts. Layout, lighting, carrying distances and targeting tolerances remain tunable. Completion feedback is a sound and glow.

## Data model and project structure

- [workshop.gd](scripts/workshop.gd): room, imported geometry, player, targeting, carrying, station interaction, and completion presentation.
- [supported_fixture.gd](scripts/supported_fixture.gd): foot support, guided working poses, platform, rail transfer and movement clearance.
- [hangar_layout.gd](scripts/hangar_layout.gd), [indexed_leg_rail.gd](scripts/indexed_leg_rail.gd), [service_crane.gd](scripts/service_crane.gd), [lift_shelf.gd](scripts/lift_shelf.gd) and [work_access_lift.gd](scripts/work_access_lift.gd): hangar layout and its leg holder, crane, shelves and lifts.
- [leg_source_geometry.gd](scripts/leg_source_geometry.gd): separate procedural source meshes for the leg and hip assembly, including real bores, bearing seats and split retaining rings.
- [part_storage.gd](scripts/part_storage.gd): parts hall shelving, cached catalogue images and stock labels. Images are generated from the foot's FA-02 GLBs (`assets/foot-fa02/`, in each part's frame) by `python3 game/workshop/tools/render_part_images.py` (Pillow required only for regeneration).
- [build_stages.gd](scripts/build_stages.gd): the `--stage` flag, boundary checks and scripted progression; stage data from [build-stages.json](assets/build-stages.json).
- [stage_picker.gd](scripts/stage_picker.gd) and [stage_diagram.gd](scripts/stage_diagram.gd): the launch / Reset to stage picker and its robot preview diagram.
- [workshop.gd](scripts/workshop.gd), [player_controller.gd](scripts/player_controller.gd), [desktop_input.gd](scripts/desktop_input.gd), [targeting.gd](scripts/targeting.gd), [workshop_world.gd](scripts/workshop_world.gd) and [primitives.gd](scripts/primitives.gd): bootstrap, movement, modal input, targeting, layout construction and shared material palette.
- [equipment.gd](scripts/equipment.gd), [equipment_registry.gd](scripts/equipment_registry.gd), [hand_slot.gd](scripts/hand_slot.gd), [motion_sweep.gd](scripts/motion_sweep.gd) and [pose_codec.gd](scripts/pose_codec.gd): shared equipment, interlocks, hand ownership, motion checks and pose serialization.
- [workshop-layout.json](assets/workshop-layout.json): authoritative hangar, rail, lift, shelf, parent-home and crane placement data read by runtime and Python authoring. Regenerate with `python3 game/workshop/tools/author_workshop_blockout.py`.
- [supplied_progress.gd](scripts/supplied_progress.gd) and [workshop_automation.gd](scripts/workshop_automation.gd): declared setup and public automation seams; test runners live under `tests/`.
- [tests/kit](tests/kit): common harness, ordinary-control player driver and evidence output.
- [component_interaction.gd](scripts/component_interaction.gd): authored component targeting, shelf-piece carrying, incremental installed visuals, and service views.
- [assembly_model.gd](scripts/assembly_model.gd): reusable ownership, transfer, placement validation, milestones, and scoped history.
- [assembly_runtime.gd](scripts/assembly_runtime.gd): scene nodes and coordinate frames keyed by assembly identity, parent-slot mounting, descendant visuals and nested previews.
- [solid_handling.gd](scripts/solid_handling.gd): primitive compound collision, current assembly bounds, size-aware carrying and conservative rotation/placement sweeps.
- Heel pads, actuator pieces and parent hardware use the generic component targeting and installed-visual path. Historical pad state assertions remain in the test adapter; production has no active pad/state cursor.
- [loose_part.gd](scripts/loose_part.gd): solid carried and dropped objects.
- [manual_browser.gd](scripts/manual_browser.gd): expandable manual hierarchy, breadcrumbs and the large paused reader.
- [hud.gd](scripts/hud.gd) and [manual_diagram.gd](scripts/manual_diagram.gd): instructions, inventory, tooltips, help, and live illustrations.
- Feedback to the player, each look in one script with its constants on top: [refusal_tag.gd](scripts/refusal_tag.gd) (a refused press; `hud.toast(reason)` shakes it, `hud.tell(reason, holds)` keeps one nobody pressed for up without the shake; `holds`, optional, says whether it still stands), [progress_strip.gd](scripts/progress_strip.gd) (the chapter's bar in the step panel) and [payoff.gd](scripts/payoff.gd) (the dimmed hall and the light along a finished build or section).
- [interaction_outline.gd](scripts/interaction_outline.gd): depth-tested focus contours without changing source materials or assembly ownership.
- [assembly-definitions.json](assets/assembly-definitions.json): part types, child and parent slots, prerequisites, milestone sets, work locations, geometry references, and manual steps.
- [heel-pads.json](assets/heel-pads.json): 26 source identities, physical build instances, starting positions, and parent destinations.
- [pitch-workshop.json](assets/pitch-workshop.json) and [pitch-actuator-definitions.json](assets/pitch-actuator-definitions.json): 135-piece scenario and the actuator/parent recipe overlay. Regenerate with `python3 game/workshop/tools/author_pitch_actuator.py`; it reads the FA-02 foot sources (`assets/foot-fa02/sources.json`) and authors prerequisites separately from animation phases.
- [leg-prototype-content.json](assets/leg-prototype-content.json), [leg-prototype-definitions.json](assets/leg-prototype-definitions.json), [robot-content.json](assets/robot-content.json) and [robot-definitions.json](assets/robot-definitions.json): structural leg/hip assembly base and the robot's torso and arm extension, with support permissions, physical source descriptors and manuals. Regenerate and audit with `python3 game/workshop/tools/author_leg_prototype.py` (`--check` only compares). Never hand-edit them: component authors write crane pages as console trips, `author_manual_progress.py` and `author_gantry_manual.py` bind evidence and gantry fronts, and `author_crane_ride.py` turns them into ride steps. After a layout or part change, regenerate in this order: `author_foot_sources.py` (the FA-02 foot sources: part frames, placeholders and the game's model GLB copies), `author_workshop_blockout.py`, `author_pitch_actuator.py`, `author_leg_prototype.py`, `author_foot_build.py`, `author_hip_build.py` (it reads the robot files), `author_orientation.py`, `author_visual_models.py`. The blockout reads the foot kit from `foot-build-content.json`, so a foot change can need a second pass; every `--check` then passes.
- [heel-pad.json](assets/heel-pad.json): original 13-piece model-test scenario metadata.
- [FA-02 foot sources](assets/foot-fa02/sources.json) ([identity switch plan](../../design/game/fa02-identity-switch-plan.md)), the [FA-01 model package](../../models/foot-fa01/README.md) (identity history only), [game design](../../GAME_DESIGN.md), and [prototype plan](../../design/game/foot-prototype-plan.md).

A slot accepts one part-type key (which includes a specific variant) or a child assembly definition with a required milestone. `requires` lists local slot IDs. Slots refer to imported GLB transforms through `pose_source`; accessible targets are authored separately. Manual steps reference the same slot IDs. Root parts begin assigned to their child assembly; logical containers never create extra physical inventory. Child placement transfers that container into a parent slot while retaining all descendant identities.

Part types describe compatibility; physical instance IDs describe individual stock. The pitch bearings, retaining rings, end sensors, eye pins and keepers share one type per family and either copy fits either matching slot. Pocket-sized copies stack together; larger copies share a shelf and are carried one at a time. Collar halves, eye housings, cap gaskets and clevises retain distinct fits with functional names. Pocket labels show the distinguishing variant beneath the family ID. Keep the slot's mesh/pose source separate from its consumed identity, including when the two copies are swapped.

The [component pipeline skill](../../.agents/skills/gundam-component-pipeline/SKILL.md) captures the path from a component's high-level Markdown through detailed interfaces/inventory, exploded references, source models and playable manuals. Its [foot/ankle precedent](../../.agents/skills/gundam-component-pipeline/references/foot-ankle-precedent.md) records the current proof-of-concept boundaries and revision differences.

Stations provide occupancy, rotation, and work-volume checks. Collection and construction rules do not depend on keyboard bindings or camera transforms; desktop targeting supplies the reach/occlusion and placement poses. Future AR input can call the same model operations.

The scene projection mounts a child into an explicit `(parent, slot)` and retains
its descendant identities and local frames. Only the top assembly supplies active
carrying collision; mounted child bodies inherit its transform. The current
expanded workshop mounts foot into leg and leg into hip assembly; the nested runtime
regression also exercises four levels and two distinct receiving fixtures.

Authoring extensions for future modules:

| Field | Meaning |
| --- | --- |
| Scenario part `source_id` | Reusable geometry key, separate from unique physical `instance_id` |
| Scenario `parents` | Multiple fixture records; legacy `parent` is still accepted |
| Scenario `supports` / location `support:<id>` | Named equipment ownership and allowed assemblies/parts; transfers preserve existing identities |
| Part/assembly `carry_class: equipment` | Requires authorized equipment handling rather than hand pickup |
| Slot `support_required`, `source_supports` | Supported installation and removal permissions, independent of manual selection |
| Scenario `context_collision` | Source ID → `mesh` for fixed receiving frames that need exact openings; other context uses bounds. Carried assemblies use primitive compounds |
| Slot `snap_position`, `snap_rotation_degrees` | Explicit pose in the owner's local frame, otherwise derived from `pose_source`; an assembly destination places the child's logical frame |
| Assembly slot `child_anchor_slot` | Optional child connection used as the mounting anchor instead of the child's logical frame |
| Manual page `fasten_first` | Maps each interchangeable piece to its retaining screw. Guide the screw of a clamped piece before the next pickup, even when the player started on a different page. |
| Slot `target` (alias `target_position`) | Accessible interaction point in the owner's local frame; reach is measured here |
| Slot `target_offset` | Accessible interaction point in the source mesh's local coordinates, transformed by the slot pose; an explicit owner-local `target` takes priority. This changes aiming, not the installed pose |
| Part/slot `collision_shapes` | Authored primitive compound in the piece's mesh-local coordinates, preserving structural openings; individual source bounds are the fallback |
| Part/assembly `handling` | Centered assisted carrying; `distance` and current compound size set forward clearance. Legacy `offset` retains its forward component; lateral/height offsets no longer shift the grip off center |
| Assembly/slot `access_policy` | Mounted interiors remain locked by default; `mounted` explicitly permits work through a mounted owner subject to work-location rules |
| Assembly/slot `service_access` | `surface` requires an exposed connection; `open_station` allows fixture-assisted internal access until enclosure; `assisted` is an explicit unconditional receiver exception. All modes still test unrelated scenery. |

Pocket hardware remains visible and individually owned without automatically
adding a collider for every screw. Structural pieces supply carrying collision;
hardware can opt into an authored proxy when it affects the outer envelope.
Manual selection never supplies construction permission or service access.

The foot's game sources are the FA-02 model GLBs, copied byte for byte into
`assets/foot-fa02/` by `tools/author_foot_sources.py`, which also writes each
part's frame (`sources.json`) and the FA-01 placeholders of ids FA-02 has
not modelled yet (`pending.glb`; since Phase 5 only the leg-owned flange
washers and bolts). The old `foot-fa01.glb` and its merge tool
are gone (design/game/fa02-identity-switch-plan.md). After an FA-02 re-export,
rerun the author chain above, `render_part_images.py`, and the headless import.

The bell register is generated by `tools/author_booster_parts.py`. After the
engine catalogue, run `tools/author_bell.py` to extract the playable stock,
then regenerate the blockout and robot content. `tools/bell_storage.py`
places the skid and aisle stock, `tools/bell_crane.py` defines both flights
and `tools/bell_wall.py` assigns each panel screw and neighbouring seam.
Bake the cards with `python3 tools/render_part_images.py --bell-only` and
`python3 tools/author_lettering.py` from this directory. Import headlessly.
`models/boosters/src/bell_driver_check.py` checks the screw seat and tool
travel against the exported geometry.

The player builds the power core from 770 pieces and flies it into the chest. `tools/core_storage.py` says where each number and each finished
sub-assembly stands (`CORE_STOCK` is the setting a build generator reads), and
`author_workshop_blockout.py` builds the shelves, the bank's drawers and the waiting rack
from it. `scripts/waiting_rack.gd` puts finished builds on the rack: `put()`, `holds()`, `places()`.
`tools/author_core_parts.py` writes `assets/power-core/core-parts.json` (every
piece's model, seat, sub-assembly and order, from
[the design](../../design/torso/core/for-the-game.md)), copies the model GLBs and,
through `author_core_hardware.py`, makes the plain screws and dowels.
`scripts/core_parts.gd` reads them. `PLACE` in the generator will hold the rig and benches. `tools/core_hole_check.py` checks every screw against
the holes in the models (15 s).

`scripts/coil_winder.gd` is the coil winder, on any workbench: the reel hangs on
the bench's other stand, and holding E on the winding crank in front of the coil winds twelve turns
a layer. It also works the quarter-turn locks of the leads and earth cap, and saves
the turns and locks. On the waiting rack it offers two things for the build in the
hands: in a bare coil's or lead's own place, once another is built, a finished one
that E swaps for (filled from stock); and for a finished coil, lead or cap, a green
ghost of where a click sets it down. The inner layer's slot draws the source
`PC-307__wound` (`core_parts.gd` `ALIASES`): `PC-307__001` is a stock item's id and
draws its reel.

`scripts/mount_latch.gd` is the latch of a cockpit mount on its workbench stand, from the recipe in `tools/chest_mounts.py`: the pull
ring draws the slide and jaws open, the test stud beside the mount is caught by them and lifts it. While the mount on the stand is
still a bare base and another one is finished, a finished mount glows on the bench: E fills the bare one from the drawers
(`finished_copy.gd`). A build whose first piece lies in a closed drawer is lit, aimed at and taken at the drawer's front
(`component_interaction.gd` `drawer_of`).

FA-01 source identities were allocated by the checked-in [semantic role registry](../../models/foot-fa01/src/source-identities.json), not generation order; `tools/fa02_identity_map.py` maps them onto the FA-02 ids; its `--check` is the id contract (model ids keep their map rows, and the ids still pending are listed in `STILL_PENDING`), and `--audit` reruns the FA-01 rebuild. New roles need explicit unused IDs; existing IDs remain fixed. Hardware connections name their bolt/washer pairs. Scenario `instance_id` identifies a physical item, while optional `source_id` identifies reusable geometry (defaulting to `instance_id` for existing scenarios). Slot `pose_source` still selects the receiving geometry and orientation independently of the consumed item.

Check identity stability and the foot sources independently of gameplay:

```sh
python3 -B -m unittest discover -s game/workshop/tests -p 'test_source_assets.py'
python3 -B -m unittest discover -s game/workshop/tests -p 'test_foot_sources.py'
blender --background --factory-startup --python-exit-code 1 --python models/foot-fa01/src/verify_source_identity.py
```

The Blender audit deliberately changes generator order and checks the current
identity/role mapping, paired hardware and labels without
exporting replacement assets.

Godot is used under its [MIT license](https://godotengine.org/license/). Engine references: [GLB import](https://docs.godotengine.org/en/stable/tutorials/assets_pipeline/importing_3d_scenes/available_formats.html), [Jolt Physics](https://docs.godotengine.org/en/stable/tutorials/physics/using_jolt_physics.html), [3D collision shapes](https://docs.godotengine.org/en/stable/tutorials/physics/collision_shapes_3d.html), and [rigid-body behavior](https://docs.godotengine.org/en/stable/classes/class_rigidbody3d.html).

Carry implementation references: [kinematic freeze mode](https://docs.godotengine.org/en/stable/classes/class_rigidbody3d.html#enum-rigidbody3d-freezemode), [collision-aware body movement](https://docs.godotengine.org/en/stable/classes/class_physicsbody3d.html#class-physicsbody3d-method-move-and-collide), and [non-exclusive fullscreen](https://docs.godotengine.org/en/stable/classes/class_displayserver.html#enum-displayserver-windowmode).

Attached assemblies use the [static freeze mode](https://docs.godotengine.org/en/stable/classes/class_rigidbody3d.html#enum-rigidbody3d-freezemode), which leaves their movement to scene code. The rotation regression reproduces the old carrying-mode transform conflict during input between physics ticks, rather than relying only on settled transforms.

## Progress videos

From the repository root, record two **10-second, 1080p/30 MP4s**:

```sh
python3 game/workshop/tools/record_progress.py
```

Requires the normal Godot installation and FFmpeg (`brew install ffmpeg` on
macOS, or set `FFMPEG_BIN`). A new checkout first needs
`./play.command --headless --editor --import --quit`. Recording opens a small
Godot window; it does **not** need focus, so you can use other apps. Leave the
recorder running and the Mac awake until it finishes. The film is rendered
offline into an exact-size viewport, independent of Retina scaling, window size,
desktop input and rendering speed. The HUD and cursor are absent. Saves are
disabled, and each sequence boots the normal workshop with supplied stage progress.

| Sequence | Edit |
| --- | --- |
| `pelvis` | Gantry platforms open → tracking hoist → suspended delivery → seating and platform closure. |
| `leg` | Rear decks fold → rail travel → horizontal-to-upright turn → hip docking. |

Each edit has four moving-camera shots lasting 2–3 seconds. Equipment uses its
real controllers and interlocks, with explicit 1–5× playback speeds to fit the
edit. Setup, rig attachment and earlier construction are supplied offscreen;
these are progress films, not recordings of player input or playtest evidence.
The opening “doors” are the working gantry platforms; the large hangar door
does not currently animate. Clips are silent, with clean cuts and no title cards.

```sh
python3 game/workshop/tools/record_progress.py --list
python3 game/workshop/tools/record_progress.py leg            # just one film
python3 game/workshop/tools/record_progress.py --draft          # quick 960×540 videos
python3 game/workshop/tools/record_progress.py --storyboard     # 3 stills per shot
python3 game/workshop/tools/record_progress.py --check          # mechanical replay only
python3 game/workshop/tools/record_progress.py --fps 60         # same edit, 60 fps
python3 game/workshop/tools/record_progress.py --output /tmp/progress-v1
python3 game/workshop/tools/record_progress.py --compare /tmp/progress-v1
```

Outputs go to a new `verification/progress-<timestamp>/` directory. Each sequence
contains `video.mp4`, `storyboard.jpg` (one row per shot; start/middle/end), selected
lossless `stills/`, logs, the exact job and a `manifest.json`. `--check` produces
no images; `--storyboard` produces no MP4. Existing output directories are refused.
All PNG frames are kept on failure, or with `--keep-frames`; after a successful
export only the selected stills remain. Allow several minutes for the full set.

Edit cameras, durations, playback rates and action cues in
[tools/progress_shots.json](tools/progress_shots.json). Camera coordinates are
world metres; `anchor` adds the live assembly origin to both eye and target.
`before` completes setup between cuts, while `start` launches motion on camera.
Equipment always advances in 1/60-second steps. A blocked machine or incorrect
end state aborts capture rather than silently producing a stalled film.
Godot's known Forward+ "indexing did not unpair geometries from light" message
is retained in the log and manifest if it occurs during teardown after a completed
capture. The same message before completion, other errors and a failed engine exit
still reject the export.

The manifest records source hashes, engine/GPU, the shot list, every rendered
frame's hash and a hash of the camera/equipment trace. `--compare` reports whether
source, replay, final state and pixels match a previous output. Keep resolution,
FPS, Godot version and renderer the same for comparisons. Timing and camera paths
are repeatable; GPU rasterization can differ at individual edge pixels, and
byte-identical pixels across GPUs/engine versions are not promised. Exact pixel
hashes are reported rather than assumed. Source changes during a capture reject
that run.

## Performance measurements

The opt-in `tools/benchmark_mouse_look.gd` measures the starting workshop at fixed
arrival/work-bay positions, stationary and with synthetic mouse look. Run it only
for a requested performance investigation, separately from routine regressions:

```sh
./play.command --script tools/benchmark_mouse_look.gd -- --tag=baseline --seconds=4
```

For foot-specific slowdowns, add `--feet`. This aims stationary and mouse-look
views at the live mesh bounds of each foot from the side, records the 3D render
scale, and checks that the foot center stays in the camera frustum. The generic
arrival/work-bay views do not establish performance when inspecting the feet.

Keep the window visible and focused. The report rejects skipped rendering and
blocked camera input. Do not use fixed FPS or disable the render loop. Each phase
warms for two seconds; raw samples, percentiles, draw counts, actual reported
window/texture sizes and validity flags are written to `verification/mouse-look-*`.
`--force-draw` measures explicit-draw throughput, not ordinary presentation pacing;
compare it only against the same mode. Headless runs measure CPU work only.

`--variant=four-split-shadows` restores the former four-cascade configuration for
an isolated shadow comparison. Normal play uses two blended cascades, still at
4096 resolution and 65 m coverage. This saves repeated caster submissions while
retaining near working detail; distant shadows have less graduated detail. Lighting,
brightness, MSAA and all geometry remain unchanged. Other benchmark-only variants
include `no-shadows`, `no-msaa` and `no-feedback`; they do not change normal settings.

Generated part meshes tessellate circles by size (chords within 1 mm of the radius,
12–64 segments, axis extremes kept so mesh bounds match the former 64-segment
meshes); concave context collision still uses the exact 64-segment meshes.
Generated parts under 0.2 m on their longest side cast no shadow; the imported
foot is unchanged. `--variant=small-shadows` restores those shadows and
`--variant=small-range` hides the same parts beyond 15 m, for comparison only.
`--mesh-stats` (works with `--headless` and `--stage=<id>`) prints robot mesh,
triangle and shadow-caster counts, then exits.

Targeting uses one stock-inventory pass and cached local bounds of actual authored
connection targets, rather than collision bounds. Bounds move with the assembly;
model changes invalidate the geometry cache. Articulated and forwarded child
connections are evaluated live, as are prerequisites, ownership, variant feedback,
reach and obstruction. `targeting_candidates_test` compares discovery with an
exhaustive reference, including motion, mounting, installation and equipment returns.

With the right part in hand the aim only has to be rough (`targeting.gd` `nearest_place`).
The ready place nearest to the crosshair takes it, up to 12 degrees off in the usual view
(a share of the screen, so the same near and far, and finer when zoomed in) or anywhere
along the part's own shape there. It must be in reach and in sight. A control or a dropped
part under the crosshair keeps the aim (`_place_rival`), and beyond a connection's own
radius so do a pickup, a hole that wants another part and the place the manual shows. A
dropped part is picked up to 4 degrees past its edge when nothing else is aimed at.
For a hidden place or knob, the amber glow marks the target and the bent arrow shows
which way to turn. Hold R and move the mouse, then release R to look again.
Clicking the hidden target gives “Wrong side”. If no turn can reveal the place,
follow “Step along the bench”.
`forgiving_aim_test` checks the angles, `forgiving_aim_input_test` the left foot's first
steps by mouse and keys.

One connection answers for each aim (`targeting.gd` `connection_rank`): one aimed
at and ready for the selected part, then one aimed at that the manual highlights,
then, out of view, where the step's own part or a carried one goes, then anything
else aimed at. The wrong part is refused first, by the name on its action bar
card (`component_interaction.gd` `wrong_part`), before any machine's reason;
while a connection waits on another part, right part or wrong, it names that one.
`wrong_part_refusal_test` checks every page against each lookalike. An amber
arrowhead points at the card of the part that goes in next. A refusal that names a
control lights it for a few seconds (`refusal.gd`); when that control is refused
itself, it says what that one waits on (`_first` in `foot_jig.gd` and
`foot_carrier.gd`, `gate_refusal` for a slot's `state_refusal`, `lead` in
`equipment_registry.gd` for the rest).

The current feet use `scripts/assembly_render_group.gd` for derived rendering.
Fixed context and installed foot parts are grouped within their own rigid frame,
in local 1 m cells of at most 16 pieces. Detailed source geometry, physical IDs,
slot metadata, collision and outline geometry remain available. Material groups
reduce draw submissions; generated mesh LODs reduce distant geometry. Root pieces
stay separate for completion feedback, and child assemblies keep independent frames.
The existing authored enclosure rules also remove enclosed pieces from batches.

Changes invalidate only affected groups. Original pieces render while CPU-only
merge/LOD work runs on worker threads; finished resources are installed on the main
thread only if their installed-piece signature is still current. Reload cannot apply
a stale completed representation. Derived caches retain only current group inputs,
not every historical partial assembly. Mirrored meshes retain their LOD thresholds
and regenerate welded shadow geometry with matching surface topology.

The rendering decision is part of the
[component design process](../../.agents/skills/gundam-component-pipeline/SKILL.md#rendering-contract-for-construction-games).
The foot check is intentionally **outside standard regressions**. It is a cheap,
opt-in fixture (no workshop boot), covering grouping, closure/reload, transforms,
outlines and mirror LOD/shadow preservation:

```sh
python3 game/workshop/tools/run_diagnostics.py --only foot_render_test
```

Use the explicitly requested `--feet` benchmark for performance evidence; it waits
for derived groups to finish. A short local sample improved foot views from about
43–46 FPS to 56–58 FPS and reduced draw calls from about 3,200–3,800 to 600–910.
This is not a sustained 60 FPS guarantee. The user confirmed that the optimized
foot still looks great in game (2026-10-25). No new case was added to standard
regressions.
