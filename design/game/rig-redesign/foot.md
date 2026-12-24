# Foot dispatch redesign: foot jig, foot rig, sole pallets, kit table

**Built (2026-12-23, branch `worktree-agent-a09d463ca8bb10879`, read with the
[decisions](README.md#decisions-2026-12-23)):** the foot jig's five handles (the pilot spec
below), the foot rig's three console levers (B1), the D2 names (sign FOOT CRADLE, Foot
roll; no "jig" in player text) and A6 (the console levers glow when cued). A4 and A5 hold:
one lamp per handle, no camera kick. **Not built:** B2 (crane pallet #1 straight off the
Foot clamp) wasn't feasible as approved: pallet #1 stands on end in the Foot clamp and the
crane lifts only flat loads from above. The user chose A, keep T06 (2026-12-23).

**Built in the look pass (2026-12-23):** the Foot cradle's structure and look, every row of
the [Foot jig table](#foot-jig) (`scripts/foot_cradle_look.gd`; what differs from the table
is listed under it). **B3 is decided and built: the clamp beams tip up on springs** when the
rear clamps open and draw back down by themselves once both feet are on their legs (tip-up
2026-12-23, sprung with no control of its own 2026-12-24); the automatic fold is gone
([as built](#tip-up-clamp-beams-built-2026-12-23)). Mentions of the fold below are the
earlier design.

**Handle models (2026-12-23):** the five cradle handles and the foot rig's console with its
three levers are the rig-kit models
([checklist](../robot-workshop-playtest-checklist.md#handle-kit-models--2026-12-23)), each
bolted to what the cradle's look draws for it: the wheel's flange on the gearbox's face, the
toggles on their posts, the console's conduit in the floor duct's gland box.

**Levers replaced (2026-12-24):** H1 is the roll ring and H2 the hand chain
([controls.md](controls.md#accepted-controls) owns both); where this file says roll lever or
prop lever, read those. The prop is now a screw (Ø160) out of a jack in the pit, driven by a
shaft down the chain's post and under a floor cover, not a hydraulic ram.

**Foot rig console replaced (2026-12-24):** the lift is two buttons, the turn is a ring piece on
the cradle, and only the drive keeps a lever, all worked from the leg rig's east side
([controls.md](controls.md#foot-rig-buttons-lever-and-ring) owns them). Where this file says
console, lift lever or turn lever, read those.

**Look built 2026-12-23:** every row of the
[foot rig](#foot-rig) and [sole pallets](#sole-pallets) tables, drawn by
`scripts/foot_rig_look.gd` and `scripts/sole_pallet_look.gd` and posed from the unchanged
mechanism. Not as the tables say: the pit stays covered (the lift and the parked rig are under
the floor), the lift's posts stand in two pairs at the dispatch end, the mast's collapsed stages
hang below the bogie, the cradle turns on the mast head (the bogie still creeps in the turn),
the mast is thicker than the table first said, and the pit end's floor band is the foot
cradle's own. Reasons and what to judge:
[checklist](../robot-workshop-playtest-checklist.md#foot-rig-and-sole-pallets-look--2026-12-23).
The console's body, levers and lamps are the handle kit pass's.

Phase 2 design, 2026-12-23. Research only when written. Binding inputs:
`../language/language.md` (kit, rules, palette), `../controls/controls.md`.
Sketch: [sketch.svg](sketch.svg).

## Conclusion

- **Foot jig: 8 panel keys → 5 handles, 15 presses → 13 grabs, 0 taps.**
  Each handle sits on its own mechanism on the jig's west (kit-table) side, plus one
  post east of the prop. The FOOT JIG panel goes. The two hidden extra presses go too:
  the prop runs straight up to PREP, and the carriage is a wheel.
- **Foot rig: 5 panel keys → 3 jog levers on one console, 7 presses → 16 holds,** or
  14 with the pallet decision. Every hold moves one visible mechanism (lift, drive,
  turn). NEXT/BACK/STOP go. The console stands where the foot leaves the jig, 1.2 m
  from the leg rig's Foot clamp. So T05 and T06 swap between two handles that stand
  side by side.
- **The pilot tonight is the foot jig only.** It changes no save shape and no
  mechanism. The beam fold stayed automatic in the pilot (decision 1, since built as the tip-up).
- **Look:** slate structure on base plates, yellow moving members, black grips and
  pads. The roll head becomes an engine-stand column. The jaws ride jaw bars, the
  carriage rides rails, the prop rides a collar, and the bogie rides a pit lift. That
  fixes every floating and blockout defect the audit lists here (foot jig 33, foot rig
  13). Estimated triangles: jig with pit and table ≈ 18k (budget 50k), foot rig ≈ 13k
  (budget 20k), pallets ≈ 5k. No Astra models are needed.
- **Needs the user's yes:** (1) the beam fold, (2) the foot rig's 3-axis rework with
  the wait at the seat, and (3) lifting pallet #1 straight off the Foot clamp
  (cuts T06).

---

## Controls

### Foot jig: the pilot spec (build this tonight)

**Frames.** O = the roll pivot `FootJigRoll`, at world (axis.x, axis.y, head.center.z)
= **(14.10, 1.15, 1.50)**. Axes: +x east (away from the kit table), +y up, +z toward
the heel. West (−x) is the working side. Parents:
- `jig` = the FootJig node, the world frame (identity), fixed;
- `beams` = `ClampBeams`, which rolls with the jig and tips up about the hinge (local = world − O at roll 0, beams down);
- `carriage` = `ToeCarriage`, a child of beams (local origin at the carriage's own z).

All positions are derived from `foot_jig` spec values; the formulas are given so the
generator can emit them. World values are for the current layout. Stands are floor
points for the player's capsule centre. Every west stand is at
x = kit_table east edge + 0.30 = **12.55**.

| # | Handle (kit type) | Parent and mount | Pivot / hub, local → world | Geometry and throw | Drives in `foot_jig.gd` | Stand, facing | Lamp (world) |
|---|---|---|---|---|---|---|---|
| H1 | **Jig roll**: jog lever, vertical | `jig`. A valve block on a bracket on the roll head's west face (face x = head.center.x − head.size.x/2 = 13.50) | O + (−0.88, −0.53, −0.15) → **(13.22, 0.62, 1.35)** | 0.45 m yellow shaft with a Ø50 black ball knob; at rest the knob is at (13.22, 1.07, 1.35). Swings ±25° about the jig z axis (the knob moves ±x). **Push (+x, away from you) → roll to 90°**, the way the foot's top goes. **Pull (−x) → back upright** | `set_jog("roll+" / "roll-")` scaled by the lever's rate; field `roll_deg`, max 11.25°/s (today's). Stops at 0° and 90° (jog_done: clunk, lever kicks back) | (12.55, 1.40), facing +x | Hood on the block, (13.22, 1.30, 1.20) |
| H2 | **Core prop**: jog lever, horizontal | `jig`. A P1 post (SHS 100, base plate 0.30 × 0.30, four anchors) east of the prop at (prop axis x + 1.55, prop.z) = (15.65, 5.30). Valve block on the cap | **(15.65, 1.00, 5.30)** | 0.45 m lever pointing +x at you; at rest the knob is at (16.10, 1.00, 5.30). Swings ±25° about the jig z axis (the knob moves up and down). **Up → prop+; down → prop−** | `set_jog("prop+" / "prop-")` with rate; field `prop_y`, max 0.25 m/s. **Change `_jog_plan("prop+")` to always target PREP** (the pin line is no longer a stop on the way up; this was the hidden press). Down stops at PIN LINE (seats the ring) and RETRACTED | (16.45, 5.30), facing −x. The ring and the cradle cheek bores line up straight ahead, seen along x | Post hood, (15.65, 1.30, 5.30) |
| H3 | **Toe carriage**: hand wheel (spin) | `beams`. A right-angle gearbox bolted to the west beam's outer face; a lead screw runs along that face (13.22, 0.70) toward the toe, to a nut block on the carriage bar's west end | O + (−1.05, −0.10, +2.55) → **(13.05, 1.05, 4.05)**. Formulas: x = axis.x − beams.x − beams.size[0]/2 − 0.25; z = carriage.z_joined + 0.40 | Ø0.40 steel wheel, 3 spokes, black rim and spinner knob, axis along −x (it faces the west aisle). **0.10 m per turn. Clockwise, as seen from the stand → toward JOINED** (carriage−, +z: winds the forefoot onto the hinge). BUILD→JOINED = 3 turns, the last 15 mm 3× stiff, a hard stop with a seat clunk. JOINED→STOW = 12 slow turns; above 1.5 turns/s the travel scales up to 3×, so about 4 fast turns, to a hard stop at the STOW stop. BUILD is a ⅛-turn detent you turn through. Let go within ±8 mm of BUILD, JOINED or STOW and it settles exactly there; anywhere else it stays put | Positional chase of field `carriage` toward the wheel's goal, cap 0.45 m/s, through `motion_error("carriage", …)`. Reaching 0 with the forefoot on the carriage → `_arrived("carriage")` → seat. The wheel angle is posed from `carriage` (−360° per 0.1 m) | (12.55, 4.05), facing +x. The hinge axle (FA-210, world z 3.96) is right behind the wheel, about 24° below the eye line, so it stays in the locked view | Gearbox hood, (13.15, 1.35, 4.30) |
| H4 | **Toe clamp**: toggle clamp | `carriage`. The toggle body sits on a bracket on the bar's west end, above the nut block; its plunger pushes the west toe jaw, and the east jaw follows through a rod inside the bar | carriage-local (−0.90, −0.05, 0) → world (13.20, 1.10, z_c). z_c = 3.65 − carriage: BUILD 3.35, JOINED 3.65 | 0.30 m yellow arm with a black grip sleeve, pivoting about the jig z axis. **Open = straight up** (grip at 13.20, 1.40). **Closed = 110° toward you**, pointing out and 20° down (grip at 12.92, 1.00). **Pull it toward you and down to close; push it up to open.** It is a pull-action latch, because closing toward the jig would swing the arm over the rails. Feel as A3: light to 60%, 2.5× at 80% (the jaws touch), snaps shut from 85%; opening takes 2.5× until it breaks over centre | `request("toe")` at the snap (close) or the break-over (open). Both toe jaws (visual) are posed from the arm: open = 0.06 m outward of today's closed x, reaching today's x at 80% arm | (12.55, z_c), facing +x | On the bracket, (13.20, 1.22, z_c + 0.12) |
| H5 | **Rear clamps**: toggle clamp | `beams`. The toggle body is bolted to the west beam at the middle of the west jaw bar, between the west jaws at z 4.30 and 5.60; its plunger pushes the bar | O + (−0.90, −0.05, +3.45) → **(13.20, 1.10, 4.95)**. z = mean(rear_jaws.z) | As H4 | `request("clamps")` at the snap or break-over. Opening over the raised sole support still hands the foot over (`take_from`, unchanged: that is the jaws letting go, not a second mechanism). **All four** rear jaws are posed from the arm (0.06 m open stroke): the west bar directly, the east bar through the push rods (look section) | (12.55, 4.95), facing +x | On the bracket, (13.20, 1.22, 5.10) |

**Removed:** `_panel()`, which held the FOOT JIG box, its sign, 8 keys and 2 lamps; also
`spec.panel` and its generator gap checks. One lamp per handle replaces them (language
B7). A lamp is green at a stop or closed, red while that mechanism is held up
(`blocked_reason` during its motion), and dark otherwise.

**Prompt (HUD):** the name, then "Hold E" and the verb: Jig roll · Move, Core prop · Move,
Toe carriage · Turn, Toe clamp · Close/Open, Rear clamps · Close/Open. A refusal shows
the name and one reason, using today's `action_error` strings unchanged.

**Adapter on `foot_jig.gd`** (names from language A6; the kit owns the input):

| Handle id | Call | Refusal per direction |
|---|---|---|
| `roll` | `kit_rate("roll", r)`: r>0 → jog `roll+`, r<0 → `roll-`; `physics` multiplies `plan[2]` by the jog-lever speed curve (A3) | `action_error("roll+" / "roll-")` |
| `prop` | `kit_rate("prop", r)` → `prop+` / `prop-` | `action_error("prop+" / "prop-")` |
| `carriage` | `kit_goal("carriage", metres)`; `kit_value("carriage")` = `carriage` | clockwise `action_error("carriage-")`, anticlockwise `action_error("carriage+")`: 10° of free play, then a clack |
| `clamps` | `kit_set("clamps", closed)` → `request("clamps")` if it differs | `action_error("clamps")` (already two-way by state) |
| `toe` | `kit_set("toe", closed)` → `request("toe")` | `action_error("toe")` |

- `action_error(handle_id)` (prompt, glow) returns "" if either direction is allowed;
  otherwise it returns the reason for the direction the current objective needs, or the
  + direction if none is needed.
- `moving` is derived from motion: a field changed this tick. A lever held in its dead
  band is not moving.
- `request()` stays for automation and stage setup. `_jog_plan("carriage+")` from JOINED
  now runs straight to STOW, which matches the wheel.

**Manual hookup:**
- `manual_control_actions` maps commands to handles, so the cue glow lands on the
  handle:
  - roll:90 and roll:0 → `roll`;
  - prop:prep, prop:pin_line and prop:retract → `prop`;
  - carriage:joined and carriage:stow → `carriage`;
  - clamps:\* → `clamps`; toe:\* → `toe`;
  - carriage:load and prop:load → [] (hand placements).
- Override `manual_control_entries` to check the objective's direction:
  - roll:90 → roll+; roll:0 → roll−;
  - prop:prep → prop+; prop:pin_line and prop:retract → prop−;
  - carriage:joined → carriage−; carriage:stow → carriage+.
- The glow rests while E holds the handle (existing rule). Ghosts are unchanged
  (`objective_target`).

**Manual pages** (the ghost target rule holds; the new row text needs approval):

| Page | Today's row | New row | Other change |
|---|---|---|---|
| F05 Close the rear clamps | Foot jig: tap REAR CLAMPS | Rear clamps: close | Note (new, one-time teaching): "Hold E on a handle and move it." |
| F06 Close the toe clamp | Foot jig: tap TOE CLAMP | Toe clamp: close | — |
| F07, P01 Roll… | Foot jig: hold ROLL ↻ | Jig roll: push it over | — |
| F11, P10 Roll upright | Foot jig: hold ROLL ↺ | Jig roll: pull it upright | — |
| K01 Raise the core prop | Foot jig: hold PROP UP (really 2 holds) | Core prop: up to PREP (1 hold) | — |
| K04 Lower the ring… | hold PROP DOWN | Core prop: down to the pin line | — |
| D04 Retract the core prop | hold PROP DOWN | Core prop: all the way down | — |
| H03 Join the forefoot | hold TOE BACK | Toe carriage: turn it in | Goal "Jog the toe carriage back until…" → "Turn the toe carriage in until the lugs interleave." Note (new): "Hold E, then circle the mouse clockwise." |
| D07 Open the toe clamp | tap TOE CLAMP | Toe clamp: open | — |
| D08 Stow the toe carriage | hold TOE FWD (really 2 holds) | Toe carriage: turn it out to STOW | Goal "Jog the carriage forward to STOW." → "Turn the carriage out to STOW." |
| R02 Open the rear clamps | tap REAR CLAMPS | Rear clamps: open | — |

`command_label` returns the new text, and `manual_subject` returns the handle name
for that command.

**Grabs per page:** F05 1, F06 1, F07 1, F11 1, K01 1 (was 2), K04 1, H03 1, D04 1,
D07 1, D08 1 (was 2), P01 1, P10 1, R02 1. **Total 13 (was 15: 4 taps and 11 holds).**

**Checks for the implementer:**
- `can_see(from=stand)` to the grip and to 3 points on each member;
- the toggle arcs clear the wheel: the H4 arc is at z ≤ 3.75, the wheel rim at z ≥ 3.85;
- the H3 gearbox clears the west rear jaw (gearbox x ≤ 13.30, jaw x ≥ 13.318);
- every handle is visual-only (no collision), so roll and fold sweeps are unchanged.
  Rolled to 90°, the west handles ride on top of the jig (≤ 1.3 m from the axis) and
  refuse with "Roll the jig upright first."
- Tipped up, the beam-mounted handles ride up with the beams, out of reach, and refuse with
  what the beams wait for: "Take the foot to the leg rig first." or "Fit both feet to their
  legs first."

**Tests:**
- new routine `foot_jig_input_test` (registered in `test_inventory.py`): the language's
  A6 conformance pass for H1–H5 through `PlayerDriver`, in the F05, F07, K01, K04, H03,
  D07, D08 and R02 states;
- refusals: roll with the prop up, join before the bushings, retract before the drives
  are pinned, rear open without the support at HANDOVER;
- the wheel's 3-turn seat and its fast-spin stow;
- update the tests that read `foot_jig.panel` or the old labels:
  `robot_workshop_test`, `manual_objectives_test`, `manual_walk_test`, and the text
  guard in `workshop_smoke_test`.

### Foot rig (later session, after decision 2)

**Replaced 2026-12-24** ([controls.md](controls.md#foot-rig-buttons-lever-and-ring)); the
interlocks and flows below still hold. As first built:

One **P2 console** at the heel-west corner, where the foot leaves the jig:
- footprint x 12.45–12.80, z 5.70–6.30; top 0.95 m, sloped 15° toward the west;
- operator stand **(12.15, 6.00), facing +x**. From there you can see dispatch (−36°)
  and the seat (+60°), and the line clears the tailstock portal's west leg (x 12.26–12.50,
  z ≥ 6.80);
- the levers run left to right in the order you use them and in the direction they go
  (dispatch is on your left, the leg rig on your right).

| Lever (z on the console) | Form and throw (as seen from the stand) | Mechanism and stops | Replaces |
|---|---|---|---|
| **Foot rig lift** (5.85) | Horizontal, pointing at you; knob **up/down** ±25° | Sole support height H: PARKED (in the pit) ↔ HANDOVER ↔ TRAVEL (+1.8 m). At the leg rig: LOW (top below 1.0 m, under the Foot clamp) | SOLE UP, SOLE DOWN, the raise in NEXT, the lower in BACK and in the T05/T06 hand-offs |
| **Foot rig drive** (6.00) | Horizontal tiller; knob **left/right** ±25° (right = toward the leg rig, +z) | Bogie D: DISPATCH ↔ LEG RIG (4.1 m). At the leg rig: BACK-OFF (−0.45 m, off the pallet's back) | The travel in NEXT and BACK, and the 0.45 m back-off and advance in the T05/T06 hand-offs |
| **Foot rig turn** (6.15) | Vertical; knob **tips right/left** ±25° (right = the foot's top turns toward the leg) | Cradle tilt T: 0° ↔ 90° about the sole-datum trunnion. Arriving at 90° at the leg rig **seats the foot** (`install_supported`, as now) | The turn in NEXT and BACK |

- Interlocks keep today's route order (drive only with the foot at TRAVEL and upright,
  or LOW at the leg rig; turn only at the leg rig; lift down at the seat only after
  backing off). The back bolts draw at the start of the back-off and shoot at the end
  of the advance; they are part of the support, with no control. STOP and NEXT/BACK are
  cut (A8).
- One lamp per lever. The ghost shows the support or foot at each lever's stop.
- **Flows** (16 holds, was 7 presses):
  - R01: lift to HANDOVER (1);
  - dock, each leg: lift to TRAVEL, drive to the leg rig, turn to seat (3 + 3);
  - T05, each leg: Foot clamp in (leg rig), then drive back off the pallet and lift
    down to LOW (2 + 2). **The rig then waits there** rather than running home empty;
  - T06: Foot clamp in, lift up, drive in (the bolts shoot), Foot clamp open, then turn
    back, drive home and lift to HANDOVER (5).
- With decision 3 (crane pallet #1 off the Foot clamp), T06 becomes turn back, drive
  home, lift to HANDOVER: **14 holds**.

### Sole pallets and kit table

No controls, today or proposed. The pallet's twist locks and back bolts stay automatic
parts of the support's seat. Decision 3 cuts the only pallet shuttle the player works
(T06).

### Controls table (every current control)

| Current control | New control (kit type) | Stand | What you see move while working it | Label · verb | Presses before → after | Cut, and why |
|---|---|---|---|---|---|---|
| REAR CLAMPS | H5 toggle on the west jaw bar | (12.55, 4.95) | All four jaws slide 60 mm with the arm; snap, then the lamp | Rear clamps · Close/Open | 2 → 2 | — |
| TOE CLAMP | H4 toggle on the carriage | (12.55, 3.35 or 3.65) | Both toe jaws | Toe clamp · Close/Open | 2 → 2 | — |
| ROLL ↻ + ROLL ↺ | H1 jog lever on the roll head | (12.55, 1.40) | The whole frame rolls; its underside turns to face you | Jig roll · Move | 4 → 4 | Two keys → one lever |
| PROP UP + PROP DOWN | H2 jog lever on a post east of the prop | (16.45, 5.30) | The prop and the ring rise and fall into the cheeks | Core prop · Move | 4 (+1 hidden) → 4 | Two keys → one lever; the pin-line stop on the way up |
| TOE FWD + TOE BACK | H3 hand wheel on the west beam | (12.55, 4.05) | The screw turns; the carriage and the forefoot slide onto the hinge | Toe carriage · Turn | 2 (+1 hidden) → 2 | Two keys → one wheel; the BUILD stop on the way out |
| (auto) beam fold | No control: the Rear clamps handle lets the beams go | — | The beam frame springs up on end, clear of the foot, and draws back down once both feet are on their legs | — | 0 → 0 | The handle only releases them (controls, round three) |
| FOOT RIG NEXT | Lift, drive and turn levers | (12.15, 6.00) | The support rises, the bogie runs, the cradle turns: one mechanism per lever | Foot rig lift / drive / turn · Move | 3 taps → 8 holds (dock ×2; T06 lift and advance) | One tap ran 3–4 mechanisms |
| FOOT RIG BACK | Drive, lift and turn levers | (12.15, 6.00) | Back-off and lower (T05); turn back, drive home and lift down (T06) | as above | 3 taps → 7 holds | One tap ran withdraw, lower and travel |
| FOOT RIG STOP | — | — | — | — | 0 → 0 | Letting go of a jog lever stops it (A8) |
| SOLE UP | The lift lever | (12.15, 6.00) | The support rises out of the pit under the pads | Foot rig lift · Move | 1 → 1 | Merged into lift |
| SOLE DOWN | The lift lever | — | — | — | 0 → 0 | Merged into lift |
| Sole pallets, kit table | none | — | — | — | 0 → 0 | — |

---

## Mechanisms

All are kept. "Today" is how the mechanism works now; "Proposed" is the change, if any.

| Machine | Mechanism | Today | Proposed |
|---|---|---|---|
| Foot jig | Roll head | 0° ↔ 90° about z at (14.1, 1.15) | Kept |
| | Core prop | RETRACTED / PIN LINE / PREP | Kept. Going up skips the pin line (a control fix, not a mechanism change) |
| | Toe carriage + STOW stop | JOINED / BUILD / STOW along the beams | Kept |
| | Rear clamps | 4 jaws, one mechanism | Kept. The jaws now visibly open 60 mm (today they never move) |
| | Toe clamp | 2 jaws on the carriage | Kept, same |
| | Clamp beam fold | **Automatic.** Opening the rear clamps over the raised support drops the empty beams 2.5 m | Replaced by the sprung tip-up (decision 1, built 2026-12-24) |
| Foot rig | Pit lift (park), mast, bogie, tilt, withdraw/capture, back bolts | One route parameter (`path` 0–3) plus `withdrawal` and `park`, run by NEXT/BACK taps | Same motions. **Decision 2:** three axes (lift, drive, turn), one lever each, and the rig waits at the seat between T05 and T06 |
| Sole pallets | Pallet #1, #2, rest, store stand; twist locks | Passive | Kept. **Decision 3:** the crane lifts pallet #1 straight off the Foot clamp |
| Kit table | Parts table beside the jig | Dark box | Kept: same footprint (1.0 × 3.2) and top (0.80); the ring, adapter and rail homes rest on it |

### Needs the user's yes

1. **The beam fold.** Today it breaks two rules. First, a machine operates another (the
   rear clamps run the fold). Second, it is physically impossible: the beams sit 5 cm
   above pallet #1's outer 95 mm strip, so dropping straight down passes through the
   pallet. It also passes through the bogie's edge and into the pit floor, and the
   beams' toe end sinks into solid floor. Any honest version changes the mechanism.
   - **A (recommended): lift clear, then lower the beams.**
     - The lift lever gets a CLEAR stop 0.3 m above HANDOVER, so pallet #1 rises above
       the beams.
     - A new **Clamp beams** jog lever goes on the roll head's west face: pivot
       (13.22, 1.00, 1.65), horizontal, knob down = lower, stand (12.55, 1.50).
     - The head carriage lowers 1.5 m into a pit extended to the roll head (z 1.75).
     - The armour goes on at CLEAR. Shell reach and aims need rechecking: the sole is at
       0.85 m and the guard tops at 2.45 m.
     - The bogie and the cradle crossbar narrow from 1.5/1.4 to 1.3 m.
     - R02 becomes three rows (open the rear clamps, lift to CLEAR, lower the beams):
       **+2 holds**. Save: jig shape 2 (`fold` saved).
   - **B: keep it automatic** and accept the clash.
   - Rejected: no fold at all. The shells' lowest edge (0.20 m above the sole datum)
     would clear the beams only if they dropped 25 mm. But the west handles at hip height
     would then bury the outer guard's aims.
   <a id="look-pass-finding-2026-12-23-neither-fold-fits-pallet-1"></a>
   **Look pass finding (2026-12-23): neither fold fits pallet #1.** Decision B3 was "A, in the
   foot look pass; first try the beams swinging down beside the pallet". Neither was built.
   Distances are from the cradle's centreline (x 14.10), from `foot_jig.beams` and
   `workshop.rail.pallet` in `assets/workshop-layout.json`:

   | | Across | Height | Along |
   |---|---|---|---|
   | Clamp beams | 0.705–0.80 | 0.60–0.76 | z 1.75–6.2 |
   | Pallet #1 at HANDOVER | 0–0.80 | 0.398–0.548 | z 2.75–6.25 |
   | Its lift lugs | 0.80–0.95 | top 0.648 | z 2.99–3.11 and 5.89–6.01 |
   | Its pins | 0.80–1.05 | | z 5.24–5.36 |
   | Pit | 0–1.10 | | |
   | West aisle | kit table edge 1.85, stand 1.55 | | |

   - **The swing.** Each beam lies over the pallet's outer 95 mm, 52 mm above it. The lugs are
     flush with the beams' outer faces and stand 48 mm above their undersides, so a beam that
     turns outward or down meets them at once. To hang beside the pallet a beam has to end
     outside the pins (past 1.05), but the pit ends at 1.10 and a beam is 0.095 wide before
     its jaws, and the west beam carries the handwheel, gearbox and both toggles 0.25–0.30 m
     outboard. West of the pit is the 1.05 m aisle the player stands in. The toe carriage bar
     and the lead screw also tie the two beams together.
   - **Option A.** The CLEAR lift raises pallet #1 0.3 m "so pallet #1 rises above the beams",
     but the pallet is 1.60 m wide and the beams are 1.41 m apart: it meets their undersides
     after 52 mm. Lowering the beams first meets the pallet the same way. The CLEAR stop and
     the Clamp beams lever (and its three strings) were therefore not added, and
     `foot_carrier.gd` wasn't touched.
   - **What would work, each needing a yes:**
     1. *Narrow pallet #1* to under 1.41 m, with its lugs and pins inboard. Then A should
        work as designed (not worked through). It changes the sole pallets, the foot rig's
        cradle, the leg rig's Foot clamp, the stores and the crane points.
     2. *Tip the beam frame up* about the yoke, like a drawbridge (one lever on the roll
        head). On paper it clears the pallet, lugs, pins, bogie, pit and kit table; the tips
        reach about 5 m, and the right-arm store crane trip passes between the raised beams
        with only 25–45 mm. A new mechanism, worked out on paper and not checked in a test.
     3. *Keep it automatic* (B), as now.

   **Decided (user, 2026-12-23): 2, the tip-up. Round three (2026-12-24): "that one latch
   is fine for clamp beams, i just imagine it spring loaded", so the lever built first is
   gone** ([controls](controls.md#round-three-answers-2026-12-24)).

   <a id="tip-up-clamp-beams-built-2026-12-23"></a>
   **Tip-up clamp beams, as built (sprung, 2026-12-24).**
   - **Mechanism.** A hinge tube on the yoke at y 0.86, z 2.10 (0.10 m above the beams'
     tops). The yoke hub, web and cap stay on the rotor. The cross member, both beams and
     all they carry (jaw bars, toe carriage, lead screw, handwheel, both toggles) tip to 90°
     on four hinge lugs. A spring strut each side, a slim damper inside a coil spring
     (86 mm over all, coil of 16 mm bar), pushes from the beam's tail (pin 0.17 m behind
     the hinge) up to a horn plate on the hinge tube (pin 0.80 m above it): 0.715 m between
     pins down, 0.972 m up, 38° short of over centre, so the spring pushes all the way.
     The coil is drawn squeezed to 0.50 m with the beams down and let out to 0.76 m up.
     Tail stops on the tube take the frame at DOWN. The dampers' two lines run from a union
     on the hub down the web into the hinge tube.
   - **No control.** The Rear clamps handle is the latch. Opened at the hand-over it lets
     the beams go: after 0.55 s they rise for 4 s, easing away from the latch and onto the
     up stop (the motion of the controls mock-up the user saw; no bounce). They draw back
     down the same way, by themselves, 0.55 s after the right foot seats on its leg. Where
     they belong follows from the clamps and the feet: up while the rear clamps are open,
     no foot is on the cradle and a foot is still to go to its leg; down otherwise.
   - **In the way.** The beams sweep ahead as every machine does and stop short of a
     player, a loose part or a machine, with one reason, shown once as a toast and then on
     whatever waits for them; the Rear clamps lamp is red. They go on by themselves once
     the way is clear, picking up speed over 0.4 s. A player on a beam is not lifted, and
     one under a beam on its way down is not pushed. The crane down over the cradle or the
     foot rig holds them ("Raise the crane first."); the crane's own sweep stops it short
     of raised beams.
   - **Rules.** The rear clamps open at the hand-over only with the toe carriage stowed
     (it rides up with the beams). While the beams swing or are held, the armour, a loaded
     foot rig's lift and its drive home wait. Up, everything on the cradle but the core
     prop waits and the right arm's crane trip (it names the cradle as a crossing) will
     not start. The armour goes on only with them up.
   - **Manual.** No page or row of their own: R02's Rear clamps row is the release, and
     the heel cover page follows it. The right leg's "Clamp the foot" page has no lowering
     row.
   - **Collision.** Both beams, the cross member and the toe carriage bar tip with the
     frame; the hinge tube, both horns, the ring (a disc), its gearbox and motor, and the
     head plate are solids on the roll frame.
   - **Save.** Nothing new is saved and Foot cradle saves keep shape 1, so saves made
     before this still load. A load stands the beams at rest where they belong: a save
     made in mid swing or during a hold loads with the swing done, and a player saved
     where the beams then stand is put back at the spawn, as with any machine.
   - **What differs from the paper study.** The struts' pins (the study's went over
     centre and met the toe hardware); the struts stand outboard of the beams and
     unevenly, west 1.10 m and east 0.94 m from the centreline (the west one clears the
     open toe clamp handle as it sweeps past, the east end keeps 73 mm off the floor in a
     roll); the Rear clamps handle stands 0.11 m further out, clear of the foot's ankle
     cradle; the kit table and the three sub-assemblies on it stand 0.08 m further west,
     which keeps a 0.755 m walkway past the west horn; the armour waits by the cradle's
     placement rule, not slot gates; the roll ring's stand is 0.2 m further east and
     0.4 m toward the heel, where the east horn does not hide the foot.
   - **Measured** (`clamp_beams_test` and `clamp_beams_return_test`, drawn pieces, 0–90°
     in 5° steps): cross member under the yoke web 4.8 mm (the tightest); bare foot inside
     each beam 3.0 mm (the existing fit); armoured foot rising past the raised beams
     361 mm, its pallet 250 mm.
   - **Known shortfall against the 0.5 m margin** (decided with the design; the user
     approved it on 2026-12-23 from the sketch that showed 250 mm to the pallet and
     340 mm to the toe cap). The hinge sits above the beams, so raised they stand 0.26 m
     toward the foot: 0.46–0.48 m from the coarse foot shell and 0.37–0.41 m from pallet
     #2's box, while the foot stands on the foot rig at dispatch or the crane lands the
     right foot there. The drawn pieces clear the armoured foot by 361 mm and its pallet
     by 250 mm. `equipment_clearance_test` records it as its one deferral, "B3 raised
     clamp beams" (7 ratchet entries, worst 0.37): only the tipping frame's solids, those
     two boxes and those two states. Nearer than the ratchet fails, and so does any
     other solid. A hinge below the beams would stand them 0.26 m further off; that is
     a new yoke, cross member and strut layout, and wasn't chosen.
2. **Foot rig reworked to three axes,** with each lever driving one axis:
   - lift H: PARKED −1.355 / HANDOVER 0 / TRAVEL +1.8 / LOW at the seat;
   - drive D: 0 / BACK-OFF 3.65 / LEG RIG 4.1;
   - turn T: 0–90° about the sole-datum trunnion.

   Today's withdrawal is exactly a drive back of 0.45 m plus a lift down of 1.35 m, so
   no motion changes. Interlocks keep today's order. **The rig waits at the seat**
   (backed off and low, under the Foot clamp) from T05 to T06, instead of running
   home empty and back. Foot carrier save version 5; old saves are discarded.
3. **Crane pallet #1 straight off the Foot clamp** after the left leg docks, instead of
   T06 plus a trip home and a crane trip from dispatch. This cuts the "Recover the sole
   pallet" page, 2 Foot clamp taps and 2 foot rig holds. It touches the leg holder
   (Revision 3.3, the leg designer's): the `empty_pallet` trip's source moves to the
   fork.

---

## Structure and look

Working height stays at floor level (foot build design). There are **no platforms**:
no galleries, stairs or rails. The pit edge gets a yellow nosing and floor bands.
Colours follow language B1.

### Foot jig

| Member | Build | Carried by | Colour |
|---|---|---|---|
| Roll head column | Box column 0.9 × 1.5 × 0.5, 12 mm chamfers (replaces the dark box; the same solid) | Base plate 1.3 × 0.8 × 0.04, 6 anchors, grout pad | Slate; base deep slate |
| Head carriage + slewing ring | A plate on two vertical guide rails on the column's +z face. It carries the slewing ring (kit) and its drive motor and gearbox. Locked unless decision 1A, which adds a cylinder from the base plate | Column | Yellow; rails machined steel |
| Valve block + roll lever (H1) | On a bracket on the column's west face. Hoses clipped down the column to the motor | Column | Deep slate; lever as kit |
| Beam yoke | RHS cross-yoke bolted to the ring face, with gussets to both beams. It carries the bell crank for the rear clamp linkage | Slewing ring | Yellow |
| Clamp beams | Today's 0.095 × 0.16 section, plus a **root haunch**: 0.30 m deep, tapering to 0.16 over the first 0.8 m (it clears the pallet, which starts at z 2.75). A linear rail runs on top of each beam | Yoke | Yellow |
| Jaw bars (rear) | A flat bar per side on two carriage blocks, carrying both jaws (z 4.30, 5.60). Black polyurethane faces. Push rods (Ø30) run along each beam to the yoke's bell crank: H5 drives the west bar, the crank drives the east bar | Beam rails | Yellow, black faces |
| Toe carriage | Today's bar on four carriage blocks on the beam rails. End brackets carry the toe jaws (black faces). H4's bracket and the nut block sit on the west end | Beam rails | Yellow |
| Lead screw + wheel (H3) | Ø40 screw along the west beam's outer face, from a right-angle gearbox (z 4.05) to a bearing block at z 2.10 | West beam | Machined steel |
| STOW stop | A block on each beam at z 2.25, striped on its pinch face | Beams | Slate |
| Core prop | A 0.25 square column through a guide collar in the pit plate. A cylinder (kit) sits below in the pit. Pads and posts on top | Collar, then the pit floor | Yellow; black pads; collar deep slate |
| Prop post (H2) | P1 post. A hose pair runs down its back into a floor duct cover to the pit lip, then to the prop cylinder | Floor | Slate |
| Pit | Liner, slotted grating plate, **50 mm yellow nosing** (replaces the lip strips), striped floor bands at both ends (the roll sweep ends) | Floor | Deep slate |
| Kit table | Steel parts table: SHS 60 legs on base plates with levelling feet, an apron, a deck top with a black rubber mat, and a lower shelf. Footprint and 0.80 top unchanged | Floor | Slate frame, deck grey top |

**As built (look pass, 2026-12-23).** `scripts/foot_cradle_look.gd` draws every row from the
`foot_jig` layout data with the shared rig builder (`scripts/rig_builder.gd`): one mesh per group
that moves as one (fixed frame, ring rotor with the yoke's hub plate, beam frame, each rear jaw
bar, toe carriage, core prop), bolt heads included. The slewing ring and the
head's guide rails are the rig kit GLBs, merged into the same meshes. Measured: 12.4k triangles
and 12 draw calls (10, plus the FOOT CRADLE sign's 2), against 50k and 30; the handles are
counted separately (language B9). With the sprung tip-up: 19.8k and 20 (the two spring struts are 3.6k and 6). Collision is unchanged: the roll head, both beams, the toe
carriage bar, and the kit table's box. `rig_support_chain_test` requires the pieces and walks
each to the floor at home, rolled 90° with the carriage at STOW and the prop up, and at JOINED
with the jaws open. `foot_rig_test` reads every piece on the roll frame against the foot's
collision boxes, and at HANDOVER against sole pallet #1 (plate, four lift lugs, two pins) and
the foot rig's drawn pieces, at each toe carriage stop. What differs from the table:

- **Column 1.2 m wide, not 0.9.** The table also says "the same solid", and the solid is
  1.2 × 1.5 × 0.5 with H1 on its toe-end face at the west corner. The base plate is the
  column's footprint plus 0.10 m all round, on a 20 mm grout pad.
- **Head carriage slate, not yellow.** It is locked (decision 1A isn't built), and language B1
  keeps yellow for what moves. Its rails and four carriage blocks sit behind the plate; only
  the rails' lower 0.1 m shows.
- **Rear clamp linkage is drawn, not animated.** A Ø22 torque shaft hangs in two hangers under
  each beam's outer half (the table's push rods), with a crank at each end that comes out under
  the beam and up its outer face: to the jaw bar's pin, and to a rod across the yoke. The two
  rods meet at a bell crank on the cross member. The jaw bars, shoes and the west bar's plunger
  move with H5; the shafts, cranks and rods don't turn.
- **Room round pallet #1 at HANDOVER.** The pallet's lift lugs stand against the beams' outer
  faces, 48 mm higher than the beams' undersides, and its plate is 52 mm under the beams. So
  the shafts and hangers stay inside the beams' width (17 mm inboard of the lugs, 12 mm or more
  over the plate), the root haunch is under the beam's inner half only (42 mm wide), and the
  gearbox, lead screw and nut on the west face ride 22 mm or more over the lugs.
- **Beam yoke is a tapered box**, 0.10 m deep, from the hub plate down to the cross member, with
  a cap plate and a wing gusset each side of its foot (not an RHS cross-yoke alone).
- **Toe carriage is a cross-member**, not today's bar: two tubes and three ribs between end
  plates, inside the bar's collision box. The end plates stand 13 mm outside the forefoot's
  collision box. Its bolt heads are painted yellow with it.
- **The ring's pinion doesn't spin** and the rotor's own bolts are left out (the yoke's hub
  plate covers them).
- **The pit is a slotted plate, not an open pit.** The hangar floor is opaque and continuous,
  so the liner and anything under y 0 can't be seen; the sole support still passes through the
  plate as it passes through the floor today. The plate is four deck panels inside the 50 mm
  nosing (y 0.003–0.016 over x 13.0–15.2, z 2.65–7.25). If the foot rig's lift deck is drawn
  at floor level it will coincide with it.
- **The prop is a round steel screw (Ø160) with a yellow crosshead** under the pad plate, not a
  0.25 square yellow column: the screw is the prop's visible actuator (language B3 rule 5). It
  comes up through a dark well inside a deep slate coaming round the pads, out of a screw jack
  hung under the coaming below the floor.
- **The pit is shared with the foot rig** (its look, below). The coaming is a 6 mm plate curb
  40 mm high: the pallet's centre opening and the rig's cradle rise round it (side members 9 mm
  outside, back-bolt housings 2 mm behind its south wall), and the bogie's belly passes 20 mm
  over it. The pit plate's top is at 10 mm, 4 mm under the rig's lift deck. The south nosing
  stops either side of the rig's chain tray and of each guide with its wheel flange; the
  striped band beyond it lies on the floor under them. The rig still rises through the plate.
- **Finishes:** hoses, the table mat and the prop's well are plain matte rubber (the painted
  finishes mottle thin dark pieces). The pit plates, the table top and its shelf keep the deck
  tread without the deck finish's ochre border, so ochre stays with the nosing. The hazard bands
  are the hangar's own.
- **Blockout boxes:** the kit table's and the pit's blockout pieces are `"hidden"` in the layout
  (the table's still collides).
- **Prop drive:** the look draws the shaft down the side of the chain's post (it turns with the
  chain), the bevel box at its foot and a flat cover plate in the floor from there to the pit
  nosing, 14 mm high so you walk over it.
  The post, its head box and the chain wheel are the handle kit's.
- **Jaw and pad faces are whole black blocks** in yellow holders (the jaws keep their exact
  layout size, which the clearance tests read).
- **Kit fittings used:** `slewing_ring` and `rail_carriage` only. The lead screw (one raised
  thread, turning with the wheel), its gearbox, bearing block and nut are drawn here.
- **Tipped up:** the beam frame stands on end on the hinge tube
  ([as built](#tip-up-clamp-beams-built-2026-12-23)); the rotor, the yoke and the horns stay
  on the ring. The spring struts use the kit cylinder's base clevis only.

### Foot rig

| Member | Build | Carried by | Colour |
|---|---|---|---|
| Floor guides | Today's two rails (x ±0.62), on sole plates anchored every 0.6 m; floor bands at both route ends | Floor | Machined steel, deep slate |
| Bogie | Chassis **1.30** × 0.28 × 1.4 (narrowed from 1.5, so a beam fold clears it), four flanged wheels in truck frames, a drive motor and gearbox (kit), striped buffers at both ends. Plated over the mast slot and the rear bay (drive, tank and valve block on the plate, hose pairs clipped to it), skirts between the wheels, a bracket for the drag chain; the front bay stays open for the core prop. The size is the layout's `foot_carrier.bogie` | Guides | Yellow |
| Pit lift (new, explains today's sinking bogie) | Four posts in the pit corners and a deck with rail stubs that line up with the floor guides when up. It carries the bogie, mast and cradle down 1.355 m (park) | Pit floor | Posts deep slate, deck yellow |
| Mast | A 3-stage telescopic square mast (**0.30 / 0.24 / 0.18**, was 0.20 / 0.16 / 0.12: the 0.20 mast read as a lollipop under a 1.6 × 3.5 m pallet) with a 0.10 m lift cylinder to match (replaces the one box that scales to nothing). Drawn only: the mast's solid is as it was | Bogie | Yellow |
| Cradle | A frame (a torque tube drawn 1.04 m long, inside the bogie's side plates, under the 1.30 m crossbar solid; two side members) on a **tilt trunnion** at the sole-datum axis, with a tilt cylinder from the mast head. Black sole pads and end stops. Two back-bolt housings on a tie toward the toe, clear of the mast once turned | Mast head | Yellow, black pads |
| Console | P2 (controls section). The **FOOT RIG** stencil moves from the floating board to its side. A cable festoon from its base runs in a floor duct to the guides, then a drag chain along the west guide to the bogie | Floor | Slate |

### Sole pallets

| Item | Build | Colour |
|---|---|---|
| Pallets #1 and #2 | Today's 1.6 × 3.5 × 0.15 plate, chamfered: six black seat-pocket inlays, lug pins at the side edges, four lift-lug eyes, and a rim round the centre opening | Yellow (it moves); pins and lugs machined steel |
| Pallet rest | Two RHS 150 × 100 rails on four short legs with base plates, and black locator pads at today's four pad positions. Same top height. Replaces four loose yellow cubes | Slate; black pads |
| Right-foot store stand | Today's masts plus base plates, X-bracing in two bays, and black pads (they touch the pallet) | Slate; black pads |

### How each defect goes away (from `visual/floating.json`)

| Defect (count) | Fix |
|---|---|
| FOOT JIG panel: sign, 8 keys, 2 lamps (11 floating, 11 no mount) | Removed. Each handle's lamp sits on a hood on its own bracket |
| Rear and toe jaws 2 cm above the beams (6 floating) | Jaws on jaw bars or carriage end brackets, riding rails on the beams |
| Beams and carriage bar floating as a cluster; the bar sticks into both beams (1 + 2) | Load path: carriage blocks → beam rails → beams → gussets → yoke → slewing ring → head carriage → column → base plate |
| Folded beams stick into the pit liner base (2) | Decision 1A: a 1.5 m drop into a pit extended to z 1.75. With B the defect stays |
| FOOT RIG panel: sign, 5 keys (6 floating, 6 no mount) | Removed. Console instead |
| Cradle crossbar sticks into the bogie (1); parked bogie floats in the pit; mast scales to nothing | Cradle on the mast-head trunnion; bogie on the pit lift deck; telescopic stages |
| Pallet rest reads as four loose cubes | Rest frame |

### Detail and budget

- Detail follows language B8: hand-distance detail on handles, lamps and valve blocks;
  work-distance detail on members (flanges, gussets, bolt groups, cylinders, screws,
  hoses).

| Rig | Main triangle items | Total LOD0 | Budget |
|---|---|---|---|
| Foot jig + pit + kit table | Head and column 5.5k; beams, rails and jaw bars 2k; carriage, screw and wheel 2.3k; 2 toggles 1k; prop and its post 3k; bolts (MultiMesh) 1k; hoses 1.2k; pit 0.5k; table 1.2k; lamps 0.8k | **≈ 18k** | 50k |
| Foot rig | Bogie and trucks 2.3k; pit lift 1.5k; mast 1.5k; cradle and trunnion 2.3k; guides 0.6k; console and 3 levers 3.5k; chain 0.4k; bolts 0.5k | **≈ 13k** | 20k |
| Sole pallets | 2 pallets 3k; rest 0.8k; store stand 0.8k | **≈ 5k** | — |

Draw calls are about 25 (jig) and 12 (foot rig): shared materials, static parts merged
per material, one mesh per moving group. Measure in the look pass.

---

## Modelling split

- **Procedural** (GDScript from layout data, like `gantry_mesh.gd`):
  - jig: roll column, base plates, yoke, beams with haunch, rails, jaw bars, carriage
    bar, STOW stops, prop column and collar;
  - floor: pit liner, nosing, bands and plate; P1 post and P2 console bodies;
  - foot rig: floor guides, bogie chassis, pit lift, mast stages, cradle frame;
  - pallet rest, store stand, kit table, swept hoses, drag chain, bolts (MultiMesh).
- **Opus Blender kit** (shared GLBs):
  - controls: jog lever (one model for all five: roll, prop, lift, drive, turn), hand
    wheel with right-angle gearbox, toggle clamp;
  - drives: slewing ring with motor/gearbox, hydraulic cylinders (prop, mast, tilt,
    and fold if 1A), lead screw with bearing and nut blocks;
  - small parts: rail carriage blocks, flanged wheel truck, valve block, pilot lamp.
- **Astra hero members: none needed.** Nothing here must follow the robot's shape
  except the pads, which are flat. Optional after Sunday's reset: the roll head
  assembly, if the user picks a particular head from the T7 image.

---

## Concept prompts (paste after T0; attach the robot style sheet, the mobile platform and the T1/T2 sheets)

**C1 (T7, whole rig hero):**

> A complete foot assembly jig and foot transfer rig in the hangar, worked from the
> floor. The roll head: a slate column on a bolted base plate, with a yellow
> slewing-ring head on vertical guide rails. Two long yellow clamp beams, joined at the
> root by a yoke with gussets, reach from it over a lined pit with a slotted floor plate
> and a yellow nosing. On each beam a yellow jaw bar carries two black-faced jaws that
> grip the foot frame's rails. A yellow toe carriage bar rides linear rails on the
> beams, driven by a steel lead screw from a black-rimmed handwheel on the near beam's
> side. Over-centre toggle clamps with yellow arms and black grips sit on the near jaw
> bar and on the carriage. A yellow core prop column rises through the pit plate under
> the ankle. A spring-centred valve lever with a black ball knob is on the roll head's
> side, and another on a slate post beyond the pit beside the prop. In the pit under the
> foot waits a low yellow transfer bogie on two steel floor rails, with a three-stage
> telescopic yellow mast and a tilting sole cradle with black pads. Its rails run away
> to a tall slate portal frame in the background. A slate control pedestal with three
> valve levers stands at the pit corner nearest the portal. The jig holds the robot
> foot frame: gunmetal frame and rails, with warm off-white sole parts and small ochre
> accents (the attached robot style sheet), lying sole-down in the jaws. Every control
> is a hand lever, wheel or toggle clamp beside the part it moves; there are no button
> panels and no sign boards. No galleries or stairs. Black-and-yellow floor bands at
> both ends of the pit and of the rails. A person in coveralls at the handwheel for
> scale. Low three-quarter view from the parts-table side at 1.6 m eye height. (Second
> image: the same rig from above at 45°.)

**C2 (T6, carriage and clamp module):**

> A yellow toe carriage bar with a black-faced clamp jaw at each end and an over-centre
> toggle clamp (yellow arm, black grip sleeve) on its near end. It rides on four
> carriage blocks on two linear rails along the tops of two long yellow clamp beams,
> driven by a steel lead screw along the near beam's outer face from a black-rimmed
> 0.4 m handwheel with a spinner knob, on a right-angle gearbox bolted to the beam's
> side. Further along the near beam, a yellow jaw bar on carriage blocks carries two
> black-faced jaws and a second toggle clamp, and a thin yellow push rod runs along the
> beam to a bell crank on the yoke. The beams' fixed ends bolt, with gussets and a
> deeper haunch, to a yellow yoke on a slewing ring. Show both carriage end stops and
> their striped pinch faces, and a small green pilot lamp on each control's bracket.
> Isometric three-quarter view, plain grey background.

**C3 (T4, foot rig console):**

> A compact slate control pedestal 0.6 m wide, its top sloped toward the operator at
> waist height, on a recessed plinth, with a hinged side door and latch. It carries 3
> jog levers in a row, each with a black ball knob, its own valve block and a green
> pilot lamp behind it. The first is horizontal and moves up and down; the second is
> horizontal and swings left and right like a tiller; the third is upright and tips
> left and right. A cable festoon leaves the base and runs in a floor duct to the lift
> mast, the drive bogie and the tilting sole cradle of a low yellow foot transfer rig.
> The rig stands on two steel floor rails beside a lined pit, visible behind, with its
> rails running toward a tall slate portal frame. Three-quarter operator view.

---

## Player text

Every string is listed. "Approved" means the user has accepted it; "new" means it needs
approval.

| String | Where | Status |
|---|---|---|
| Jig roll | H1 prompt name, manual subject | New (replaces "Jig: roll ↻ / ↺") |
| Core prop / Toe carriage / Toe clamp / Rear clamps | Prompt names, manual subjects | Approved names, kept (the ": up / : forward…" suffixes go) |
| Move / Turn / Close / Open | Prompt verbs after "Hold E" | New (language E6, decision pending) |
| The 11 jig manual rows in the pages table | Manual rows | New |
| "Turn the toe carriage in until the lugs interleave." / "Turn the carriage out to STOW." | H03 and D08 goals | Rewording of approved goals: ask first |
| "Hold E on a handle and move it." (F05) / "Hold E, then circle the mouse clockwise." (H03) | One-time notes | New |
| FOOT JIG / FOOT RIG | Stencils on the roll column and on the console side | Approved names; they move off the floating boards |
| Foot rig lift / Foot rig drive / Foot rig turn | Decision 2 prompt names and manual subjects | New |
| Foot rig rows: "up to the sole", "up", "to the leg rig", "onto the leg", "back off", "down under the clamp", "up to the pallet", "onto the pallet", "back", "home", "down to handover" | Decision 2 manual rows | New |
| "Lift the foot to travel height first." / "Drive to the leg rig first." / "Turn the foot back first." / "Back off the pallet first." / "Lift up to the pallet first." | Decision 2 refusals | New (errors always show text) |
| "Bring the pallet home" | Decision 2 page title (the T06 page splits) | New |
| "Lower the clamp beams first." / Clamp beams / "Clamp beams: lower" / "Lift clear" | Decision 1A only | Not used: the beams have no control ([strings as built](../robot-workshop-playtest-checklist.md#tip-up-clamp-beams--2026-12-23)) |
| Cut: REAR CLAMPS, TOE CLAMP, ROLL ↻, ROLL ↺, PROP UP, PROP DOWN, TOE FWD, TOE BACK, NEXT, STOP, BACK, SOLE UP, SOLE DOWN, and both floating sign boards | Panels | Removed |

The three foot rig levers ship with no nameplates: the prompts name them and their
throws differ. Record the question in the playtest checklist (AGENTS.md: when unsure,
ship without).

---

## Manual impact

- **Foot jig:** the pages table in the controls section (11 rows, 2 goals, 2 notes). No
  pages are added or removed. Ghosts are unchanged.
- **Foot rig (decision 2)**, in `author_foot_build.py`, `author_leg_prototype.py` and
  `author_manual_progress.py`:
  - **R01:** sole:handover becomes "Foot rig lift: up to the sole".
  - **Dock the prepared foot** (both legs): 1 row becomes 3 (lift, drive, then seat via
    turn). Each row ghosts the support at its stop, and the foot at the seat.
  - **Clamp the foot** (T05, both legs): the Foot clamp row stays; "Back" becomes
    "back off" and "down under the clamp". Goal: "Push the foot clamp in, then back the
    foot rig off and lower it." This rewords an approved goal, so ask first.
  - **Recover the sole pallet** (T06) splits into two pages. The first is Foot clamp
    in, lift up, drive onto the pallet, Foot clamp open. The second is "Bring the
    pallet home": turn back, drive home, lift down.
  - **With decision 3:** the first T06 page goes, and the second becomes "Bring the foot
    rig home" (bare).
- **Fold (decision 1A):** R02 gains rows for lift to CLEAR and lower the beams, and the
  shell gates read the fold.

---

## Effort (agent sessions)

| Piece | Controls | Look | Tests | Total |
|---|---|---|---|---|
| Foot jig pilot (tonight; the kit core is costed in the language doc) | 0.6 | — | 0.4 | 1 |
| Foot jig look | — | 1 | 0.2 (support-chain test, sight) | 1.2 |
| Foot rig, decision 2 | 1 | — | 0.5 (input test, stage sequence, crane ride clearance) | 1.5 |
| Foot rig look | — | 1 | 0.1 | 1.1 |
| Pallets + kit table look | — | 0.5 | — | 0.5 |
| Decision 1A (fold lever, CLEAR stop, pit, bogie, armour aim recheck) | 0.3 | 0.1 | 0.3 | 0.7 |
| Decision 3 (crane source, pages) | 0.3 | — | 0.2 | 0.5 |

---

## Risks and open decisions

- **Wheel with a locked view.** The hinge sits right behind H3, but the stow run leaves
  the view, so the clunk, lamp and ghost carry it. Fallback: a grab handle on the
  carriage (v2-style assisted push, 1.2 m stroke). The language says build one, not
  both.
- **Tight west aisle.** It is 1.05 m between the kit table and the west beam. Stands at
  x 12.55 leave about 4 cm to the table for a 0.52 m player. If the input test can't
  stand there, move the table 0.2 m west; the C01 rack walkway must stay ≥ 0.9 m.
- **Slow roll.** The 8 s roll (11.25°/s) is long for one hold. The full-throw latch lets
  the player watch; raise it to 15°/s after the rolling-FPS fix.
- **Slender beams.** They are span/28 against the span/20 rule, boxed in by pallet #1
  below and the shells above. The root haunch helps the look; a deeper beam needs the
  pallet or the shells to move.
- **Foot rig holds go up, 7 → 16** (14 with decision 3). Each is one visible mechanism,
  and the total time is similar (about 95 s of holds against about 65 s of watching
  taps).
- **The wait at the seat** keeps the lowered support inside the portal during the left
  leg build and dock. Rerun `crane_ride_clearance_test` and `equipment_clearance_test`.
- **The leg designer owns** the Foot clamp (tailstock) and its refusals: "Press Next on
  the foot rig first." needs new wording, such as "Drive the foot rig in first."
- **Lamps:** one per mechanism (language E8), not per condition.
