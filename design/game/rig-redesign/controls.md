# Wider control set

Reviewed by the user 2026-12-24 on a page of first-person mock-ups. This file owns
which controls are accepted, what each one drives and how it should feel. The shared kit
rules stay in [language.md](language.md).

## One control for each kind of motion

| Motion | Control | Status |
| --- | --- | --- |
| Turning a load | Roll ring | **Accepted** ("i love roll ring") |
| Lifting or lowering a load | Hand chain | **Accepted**; may also lift the whole leg before it is rolled over (user, 2026-12-24) |
| Driving a machine along the floor | Ride board | **Built** (2026-12-24) for the leg cart |
| Raising a leg into the hip | Dock button | **Built** (2026-12-24), held all the way |
| Driving an axle home | Ram | **Built** (2026-12-24) for both knee axles. Played and not liked: not weighty, controls unintuitive. Stays for now, rework in a later pass; don't reuse it on the arm joints until then |
| Letting go of something sprung | Kick latch | **Dropped** in round two |
| Throwing a row of latches | Clatter bar | Kit control built (2026-12-24); waits for the shin cable clamps |
| Sliding the table between lanes | Selector lever | Unchanged |

**Dropped:** heave-over arm, foot pump, tow grip, weigh beam, kick latch, ride board on the foot rig. Don't bring them back under
other names. **Change:** tip bar (the foot rig's turn).

Agreed since, in rounds two and three below: the foot rig's lift (two buttons), drive (one
lever) and turn (a piece of roll ring), and the Foot cradle's clamp beams (sprung, let go by
the Rear clamps handle; no control of their own). The hip socket stands keep their hand wheels.

### Round two answers (2026-12-24)

The user's words: "I really don't like the foot rig rider board. It feels like it loses the
hydraulic feel. I think the button that just drove it up felt way cooler. I don't like the kick
latch. It's so far away and just looks really awkward. It would take up a huge footprint. And I
think the leg clamp handle would be better behind and attached to the vertical part of the leg
rig. I'm not super happy with these leg controls."

- **Foot rig:** no ride board. Go back towards one button that drives the machine, with the
  hydraulics as the show. The button before 2026-12-23 was NEXT on the FOOT RIG panel.
- **Kick latch:** dropped. A control must stand close to what it moves and take little floor.
- **Leg clamps:** the handle goes behind the leg rig, attached to its upright part, not on a
  post of its own. Which upright, and its reach at the station and in the bay: not measured.
- **The leg cart's ride board stays:** "The leg cart ride felt ok because you move with it, while the
  foot ride you moved forward but the epic part is the hydralic rising, so it didnt feel related,
  and riding vertically doesnt make sense". "Not super happy" covers only the points above.
- **Rule:** what the player does must match the motion that matters. Ride only what travels along
  the floor, and never vertically. Where the show is a hydraulic rise, press a button and watch.

### Round three answers (2026-12-24)

One button that lifted, drove and tipped the foot rig was too much: "the single button does too
much now. theres 3 things that operate from that one button. the up and down can be buttons, the
back and forward can be something else, and the tipping can be a roll bar. in general, direction
changes or different mechanisms should have a different input, unless it's overly complex."

- **Rule: one input for one mechanism, and a separate input for each direction,** unless that gets
  overly complex. A control never sets off a second mechanism. Hand controls that follow the hand
  (ring, chain, lever, wheel, ride bar) already have both directions in the hand's own motion;
  buttons need one for each.
- **Foot rig lift:** two buttons, Up and Down. Press once and it runs; press either to stop.
- **Foot rig drive:** one push-pull lever, forward and back. It is the only lever on the rig.
- **Foot rig tip:** a 60° piece of the roll ring on the rig's own cradle.
- In every foot rig sequence the control then changes from one move to the next.
- **Clamp beams (approved):** "that one latch is fine for clamp beams, i just imagine it spring
  loaded." The beams tip up on springs. Opening the rear clamps lets them go: they burst up,
  slow near the top and settle with a bounce, instead of a steady 8 s hydraulic stroke. This isn't
  one control for two mechanisms, because the handle only releases them. They draw back down by
  themselves once the last foot has left, before the crane's arm trip. The branch's own lever and its
  two manual rows go; visible springs replace the cylinders' look. Build it after the foot rig is
  merged. It discards the current save, so merge it last and tell the user first.
  **Built (branch, 2026-12-24):** no lever; 0.55 s after the handle opens the beams rise for 4 s,
  eased at both ends as in the mock-up (no burst or bounce), and return the same way once both
  feet are on their legs. Nothing new is saved, so saves still load
  ([as built](foot.md#tip-up-clamp-beams-built-2026-12-23)).
- **Dock towers:** a separate Down button was suggested to fit the rule. Not answered; the dock
  button stays as it is until the user has played it.
- **Leg clamp handle:** hangs from the lower end of the holder's upright, behind it. Its height was
  calculated: about 2.1 m docked, 0.7 m lying at the leg rig. Built and measured: see
  [Clamp handle](#clamp-handle-leg-clamps).
- **Not mentioned, so not agreed:** the clatter bar on the shin cable clamps, and the ram on
  both knees.

## Start here: designing a rig's controls

For the rig designer. Four rules from the user, in the order they are most often broken:

1. **Not too much of the same control** ("too many levers"; "try to keep most of the steps
   different"). Write a table with one row per step of the whole section, including the crane,
   bench and gantry steps before and after the rig: step, motion, control, and where the player
   last used that control. Neighbouring steps differ, and no control carries the section. Jog
   and selector levers both count as levers.
2. **One input for one mechanism,** and a change of direction usually needs a new input too,
   unless that gets overly complex. Hand controls already have both directions.
3. **The action matches the motion that matters,** close to what it moves, with the load in
   view the whole way ([below](#what-the-user-must-see)).
4. **It is worked by hand, with weight.** A button is right when the show is the machine moving.

The kit is a starting point, not a limit (user, 2026-12-25: "the rig controls aren't strict it can
create new ones if needed"). Use what fits, and design a new control when the kit would repeat
itself or something else suits the motion better: players want novelty, and a new one joins the library. Its Astra models need no
approval ([plan](../christmas-swarm-plan.md#real-limits)). Show it on the section's direction page. Don't bring back
anything [dropped](#one-control-for-each-kind-of-motion).

### The tool library: what we already have

Controls are data: a machine adds a spec and `scripts/rig_controls.gd` builds it (its header
lists all thirteen types and what the machine must answer). Checked in the code 2026-12-25.
This is the tool library the user built on 2026-12-23 and 24: [picture of every piece](../../../models/rig-kit/output/renders/contact-sheet.jpg).

| Type | Control | Used today | For the next rigs |
| --- | --- | --- | --- |
| `ring` | Roll ring, or a piece of it | Foot cradle roll, foot rig tip, leg turnover | Loved; already three uses |
| `chain` | Hand chain | Core prop, foot clamp and leg lift | Accepted |
| `ride` | Ride board | Leg cart | Only for travel along the floor |
| `press` | Dock button, held | Bay towers | When the player should look up and watch |
| `run` | Pair of buttons, one press each | Foot rig lift | A hydraulic rise |
| `throw` | Two-handed sprung handle | Leg clamps | Big clamps |
| `clatter` | Clatter bar | **Nothing yet** | A row of latches; unplayed |
| `wheel` | Hand wheel | Toe carriage, hip socket stands, hip clamp | Short fit-ups, screws |
| `toggle` | Toggle clamp | Foot cradle's toe and rear clamps | Small clamps |
| `grab` | Grab handle, pin, T-bar | Foot clamp, braces, lock pins, keel drawer | Parts you push yourself |
| `jog` | Jog lever | Foot rig drive | A lever: use sparingly |
| `selector` | Gated lever | Leg table, walkways | A lever: use sparingly |
| `ram` | Swinging ram | Knee axles | **Don't reuse** until its rework |

**Settled for the power core, not built yet** (2026-12-25; [the core's rig packet](core.md#the-three-new-controls) has speeds and stands):

| Type | Control | First use | For the next rigs |
| --- | --- | --- | --- |
| `lean` | **Lean:** hold E on a load's own bar, W puts your weight on it, S draws it back; feet stay put, mouse free | Pushing the heart through its coils | A heavy part slid home in guides |
| `shove` | **Heavy door:** hold E on a grab bar, shove with the mouse, let go and it carries on | The core's pressure door | Hatches and big covers |
| `haul` | **Door lever:** one long pull round with the mouse; springs back until it snatches | The door's eight latch bolts | A lever: once in a section at most |

**Proposed for the arm mast** ([steps, seats and control travel](mast.md#the-controls)). Reuse the parts trolley motion for the arm cart and use `lean` downwards on the valve tray. At the end of its guided stroke the tray seats its five couplings.

| Type | Control | First use | For the next rigs |
| --- | --- | --- | --- |
| `capstan` | Hold E on the bar. W and S walk the arc with free look. Release brakes the ring. | Run in the roll ring | A turn that takes the operator’s whole weight |
| `glove` | Hold E and draw the mouse down to close the fingers in sequence, up to open; sideways swings the thumb. Release holds the pose ([design](mast_glove.md)). | Grip the pinned tie bar | A hand that copies the operator’s grip |

- **Models:** [rig hardware kit](../../../models/rig-kit/NOTES.md)
  ([manifest](../../../models/rig-kit/output/manifest.csv)): every control above, plus posts, cylinders, lead
  screw, slewing ring, rail carriages, clevises, valve block and lamps.
- **Structure and decks:** `scripts/rig_builder.gd` and `platform_kit.gd`
  ([platform kit](platform-kit.md)); look and palette in [language.md](language.md), Part B.
- **Sounds and ghosts:** `scripts/rig_sounds.gd`, `rig_target.gd`.
- **Worked examples:** [Accepted controls](#accepted-controls) for stands, speeds and gaps, and
  the [leg turnover](../../legs/turnover.md), where each step uses a different control.

## What the user must see

The user's main condition: the control never hides the load, and the player sees the load
reach its destination. Two ways to meet it:

- **Held keys** (chain, ride board, dock button): the mouse looks around freely while E is held.
- **Hauled with the mouse** (roll ring): while E is held the mouse moves the hand. The view
  follows by about a third and stops before the load leaves the frame. Turning the view
  one-for-one swung the player 30–90° off the load in the mock-up.

## Accepted controls

World metres, x east, y up, z towards the gantry. Positions are measured against the layout of
2026-12-24; check them again in the game before building.

### Roll ring: Foot cradle roll

- Ring on the turning yoke at z 1.9, radius about 0.86, three pins at 60°, 90° and 120°
  pointing towards the toe end. Worked from the north-east corner, about (15.4, 1.0). The west
  side is no good: a clamp beam swings across the view.
- Hold E on a pin and pull the mouse down: the foot rolls with your hand, up to about 34° a
  haul. Let go, catch the next pin. Three hauls make the 90°. Pushing up rolls it back.
- A pawl ticks every 10°. Letting go holds the foot where it is.
- Speed about 20°/s at most (11.25 before). The Foot roll lever goes.
- **Built 2026-12-24** (`scripts/rig_ring.gd`): ring at z 2.01 (on the yoke's hub plate), stand
  (15.4, 1.0), 20°/s, called Foot roll. The motor went; the slewing ring keeps its brake box.
  Within 3° of a stop the foot runs home onto it and stays, held or let go; a 3° pull leaves it.

### Hand chain: core prop and foot clamp lift

- Two strands at least 0.25 m apart. Hold E on the chain; S hauls hand over hand, W runs it
  back; the mouse looks freely. Letting go holds the load. A key already down when E takes hold
  does nothing until it is pressed again.
- **Core prop:** stand (17.1, 5.3); post 0.35 m to one side of the prop's line, chain at about
  x 16.35, so the ring stays in view. It needs a visible shaft and screw jack. Hard stop at the
  pin line. The Core prop lever goes.
- **Foot clamp lift (3.25 m):** chain at (12.1, 7.7), stand (11.45, 7.95). S lowers the clamp.
  The Foot clamp lift lever goes.
- **Built 2026-12-24** (`scripts/rig_chain.gd`). Core prop: post (16.05, 4.95), chain at x 16.40 (0.05 m
  further out, so the post keeps 0.5 m from the rolled foot),
  stand (17.1, 5.3), up to 0.5 m/s (0.25 before). Foot clamp lift: hauling strand at (12.10, 7.72),
  stand (11.45, 7.95), up to 1.3 m/s (0.9 before); the crosshead's motor went, and the chain
  drives its line shaft.

### Ride board: leg cart

- A step and bar at the cart's foot-end east corner, about 1.5 m off the lane's centre: the
  only spot that sees the bay the whole way. Hold E to lift the brake, W and S drive, letting
  go stops. The player rides with the cart.
- The cart must carry a rider, and the walkway must be stowed first. About 2 m/s (1.38 before),
  slowing over the last 1.5 m. The Leg cart lever goes.
- **As built:** the rider stands 1.535 m east of the lane's centre and 5.05 m south of the
  trunnion (world z 9.45 at the table), on a step 0.10 m high with hidden ramps at its foot end
  and outboard side; you can step off toward the leg but not back on there. The step, crosshead
  and post keep 0.50 m from the coarse leg envelope; the bar's grips come within about 0.28 m of
  the calf's. The bar's grip is at 1.17 m. 13.15 m in 7.5 s. The right walkway must be stowed on
  both lanes, because the rider passes under it; on the left lane that is a second walkway. No
  side rail (the mock-up had one): it would stand where you worked the right leg clamps lever (now a
  handle on the beam itself).

### Dock button: bay towers

- One large palm button on the tower lever's post (x 8.4 left, 17.6 right, z 26.57). Holding it
  tilts the leg up and lifts it, about 17 s, and stops just short of the hip. A second press,
  also held, seats it. Let go and it stops.
- The same button lowers the empty tower. Nothing on the floor and no second control: a stray
  step could pull a leg out of the hip.
- The mouse is free, so the player looks up at the hip socket.
- **As built:** cap centre at (8.4 left, 17.6 right; y 1.04; z 26.59), raked 29° toward the
  operator at z 25.75. It stops 0.10 m short of the hip; 16.7 s in all. Once a leg is seated
  the button lowers the leg until the first retention part goes on. Then it waits for full retention and clamp release.

### Foot rig: buttons, lever and ring

- **Built 2026-12-24** (`scripts/foot_carrier.gd`, `rig_run_button.gd`, `rig_ring.gd`). One small
  post at (15.66, 7.86), against the leg rig's east portal leg, carries Up over Down and the drive
  lever; stand (15.7, 8.45). The ring is on the cradle's east side and comes to the same stand at
  the leg rig, so the whole dock is worked from one spot. The console west of the lane is gone.
- **Why there:** from the stand nothing hides the foot while it rises, drives and tips. The old
  stand (10.37, 5.76) lost it behind the portal's west leg at the seat. A post on the west side
  would narrow the kit table's walkway and leave a long walk to the ring. The post closes against
  the portal leg, so it makes no new gap, and stands clear of the bogie and the pallet.
  **What stays hidden:** the sole support rising inside the pit (R01), from any stand.
- **Lift:** a press runs it to its next stop: 6 s with the foot, 3 s under the clamp, 1.6 s for an
  empty rig that is already low (it barely moves). Either button stops it. It also stops, with a
  reason, when something is in its way or the player goes 8 m from the post, and waits for
  another press. The mast's stages come out one after another, with a knock at each and a hiss and
  thud at the stop.
- **Drive:** held, 3 s for the 4.1 m, 1.6 s on and off the pallet, eased at both ends.
- **Tip:** a 65° arc (the pins 57° apart), radius 0.80, 0.97 to 1.09 m east of the lane's centre;
  34° a haul, three hauls for 90°, 20°/s. Turned 5° from the measured bearing so it passes under
  the foot clamp's arm when the rig rises to the pallet and clears the floor when it tips low.
- **Refusals** name a control only while that control can move, else what it waits for itself
  (`foot_carrier.gd` `_first`; `foot_rig_refusals_test`).

### Clamp handle: leg clamps

- One two-handed sprung handle per strongback, hung under the foot end of its beam, at the back.
  It travels with the beam: the same handle at the leg rig and in the bay. The levers and their
  posts on the cart go.
- Hold E and pull the mouse down. The spring stiffens to the middle of the throw, then takes the
  handle over with a kick, and the clamps run by themselves. Let go before the middle and it
  springs back. Releasing in the bay and closing at the leg rig are both a pull down; the other
  way is a push up.
- **As built 2026-12-24** (`scripts/rig_throw_handle.gd`, kit type `throw`): pivot at x 2.13, y 0.85,
  z 1.55 in the holder's frame, bar 0.33 m out and 0.26 m wide. Lying: pivot 0.80 m up, bar
  0.47 m closed and 0.80 m open. Docked: 2.25 m, 2.25 m and 1.92 m.
- Tightest gaps: 0.04 m to the cart's cradle walls as the beam tilts past them (about 60° and
  78°), 0.08 m to the ride step's arm at rest, about 0.2 m to the walkway stairs, 0.4 m to
  the floor. Nothing of the foot rig comes nearer than about 0.28 m.
- Stands: at the leg rig 0.85 m past the beam's foot end; in the bay 1.35 m behind the pivot and
  0.6 m toward the leg, where both clamps are in view during the release.
- **The mouse pulls; the view doesn't follow the bar.** At the leg rig the bar swings almost
  along the player's line of sight, so a handle that follows the look has nothing to follow. From
  the snap the mouse looks and the feet walk again, E still down, so the player can turn to the
  clamps; the last of the pull is ignored for 0.2 s so the view doesn't dip.
- **Refusals** keep to the foot rig's rule: a control is named only while it can move
  (`indexed_leg_rail.gd` `_first`; `foot_rig_refusals_test`).
- Clamps: pins 0.4 s, noses 0.8 s, arms 0.8 s, 2 s in all (8.3 before), each ending in its own
  sound. Throwing the handle back on the way turns them round.

### Ram: knee axle

- **Needs a later pass (user, 2026-12-24):** "doesnt feel weighty, and the controls are unintuitive".

- Swinging ram on a frame. Hold E to take the bar, hold S to draw it back, release S to swing.
  Three swings seat the axle, each ringing higher. Its nose is soft bronze.
- A plain hand ram; the breakdown idea below is parked, and so is reusing it on the arms.
- **Built 2026-12-24** (`scripts/knee_ram.gd`, kit type `ram` in `rig_ram.gd`). One per walkway: a
  davit clamped to the deck's outer edge at world z 14.5, 3.04 m out from the leg's centre line,
  where the railing's middle post stands. Folded, its arm lies back over the walkway, the bar 1.8 m above the deck.
- **The step:** the axle goes in by hand and stands 0.30 m out. The ram swings over and comes down
  by itself (2.4 s). Once the axle is home the ram folds away the same way.
- **A swing:** the whole draw is 0.45 m in 1.1 s; let go, it lands 0.6 s later at 1.2 m/s and drives the
  axle 0.10 m in 0.15 s. The drive follows the blow's energy, so a half draw does about a quarter.
  It never drives past the seat.
- **Let go:** of E while it is drawn, and it is eased back without a blow; of E once it swings, and
  the blow lands. Pause counts as letting go. Somebody behind the bar stops the draw. Only how far the axle is
  in is saved; the ram comes back hanging still. The cap, the leg rig and the crane wait for the axle.
- **View:** from the stand (2.45 m out, z 14.08) at least 70% of the axle's free end is in sight at
  rest and drawn, and every point the bar passes is in reach.
- **Tightest gaps:** folded, 0.09 m from the mast to the ride platform's rail (left arm's trip),
  0.30 m on the right; out, 0.33 m from the arm to the crane's hook block.

### Clatter bar: a row of latches

- **Built 2026-12-24** as a kit control only (`scripts/rig_clatter_bar.gd`, kit type `clatter`); no
  machine or step uses it. Hold E on the grip and pull the mouse along the bar: it strains at each of four
  latches, each goes over with its own, higher snap, and the grip jumps on. Stop part-way and the latches
  already over stay over. Its machine opens them again.
- 1.44 m long, latches 0.30 m apart, 1.24 m of travel.
- **Where it goes (V13):** along the bare shin with the leg rolled rear up, on its inner side: bar at
  world z 12.6–13.0, y 3.8, its face 0.80 m from the centre line. It is worked from that side's walkway at HIGH
  (deck 3.2), about 1.9 m from the eye. Nearest neighbours are the knee braces, 0.56 m away.
- **Still open:** the four clamps' own places aren't drawn, so 0.30 m apart is a guess. Turning the
  leg and the walkway's HIGH stop are parked. The bar must leave before the engines are craned in.

### Faster machines

Accepted: foot roll 8 → 4.5 s per quarter turn, foot rig drive 5 → about 3 s, clamp beams
8 → 4 s, leg cart 9.5 → about 7 s.

## Set pieces are construction steps

The user turned down eight of ten one-off moments (footprint, socket film, cocked latches, leg
ringing, treadwheel, smoke ring, backpack chime and core priming as drawn): "most of the aha
moments missed the point, i wanted them as special construction steps. they all came out as
lame/forced game moments with no outcome."

**Rule:** a set piece must build something. The robot is further along afterwards, and the
step could not be skipped.

**Parked (user, 2026-12-24):** "i dont think these later ideas are important right now. just note
them down, and focus on the foot-leg-waist assembly." Don't design or build these until the user
brings them back:

1. **The axle press breaks.** A machine you crane or drive into place normally drives the
   axle. It breaks, so you finish by hand with the ram.
2. **Something comes out of the freezer,** "like the core even". The frozen axle is kept for
   later.
3. **Priming the core is epic,** and happens before the head goes on.
4. **The robot puts its own head on.** The crane normally does it, but it breaks on the way, so
   you power the robot early and it finishes the job. Its shadow on the far wall mirrors you
   ("the shadow idea is awesome for that").

**Known conflict for 4:** with its palms on the helmet's sides (robot Z 16.4), the upper arm is
raised about 130° from hanging and the elbow bends about 139°. The
[shoulder](../../arms/shoulder-and-upper-arm.md) is designed for 15–35° outward and ±15° fore
and aft, which puts the highest palm at Z 15.44. The shoulder's range has to grow before the
arms are detailed. Raised sideways, the elbow also reaches world x 8.5 or 17.5, where the
gantry's columns are; raising the arms forward may avoid that.
