# Rig design language: controls and structure

Phase 1 design, 2026-12-23. For per-rig designers and implementers. Nothing here
is built, run or approved. Items marked **Decide** need the user's yes on the
visual page. Sketches: [page-snippets/](page-snippets/index.html).

## Conclusion

- **Five handle types replace every rig button, panel and E-tap latch:** grab
  handle, jog lever, selector lever, hand wheel and toggle clamp. A big STOP, a
  rotary selector and a separate deadman handle are cut or merged (A8).
- **One grab, built on the feel the user approved.** Aim, hold E, and your hand
  takes the handle. The part follows your hand along its one path as you look
  and step, as v2's foot support did ("much more satisfying", 2026-10-28). Your
  view stays your own. Wheels are the one exception: the view locks while you
  circle the mouse to turn them.
- **Feel comes from the machine, not from text:** weight (the part lags your
  hand), clunky detents, an over-centre snap, a seat that gets stiff, sounds,
  and one green/red lamp per mechanism.
- **The look is a sibling of the accepted gantry and mobile platform.** Fixed
  structure is slate blue-grey, anything that moves is bright safety yellow,
  every grip and every robot contact pad is black, fixed rails are the gantry's
  darker ochre, and lamps are green or red only. This reads clearly against the
  warm off-white robot.
- **No floating cubes, enforced by a test.** Every visual piece names what
  carries it, down to a base plate on the floor. A routine test walks that chain
  and checks the pieces touch.
- **Opus models nearly everything** from a standard kit: sections, plates,
  bolts, rails, stairs, cylinders, screws, hoses, lamps, the five handles and
  the posts. **Astra** makes the concept images (cheap) and at most two or
  three hero members per rig that must match a concept or the robot.
- **Effort:** about 1,300 lines of GDScript plus a Blender kit, 5–6 agent
  sessions including tests and a pilot on the foot jig. After that, each rig
  takes 1–2 sessions for its controls.

---

## Part A: the control kit

### A1. The kit at a glance

| Type | What it's for (borrowed from) | How you work it: hold E, then… | Feedback | Replaces | Reuses | Effort |
| --- | --- | --- | --- | --- | --- | --- |
| **1 Grab handle** | Moving a part yourself along its one path: lock pins, slide bolts, the joint braces' telescopic slides, light carriages, supports. Heavy parts are power-assisted. (v2 foot support; power-assist manipulators; ring pins and slide bolts) | Look and step the way it slides. The part follows your hand, lagging by its weight. It clicks into its locks and stops. Let go and it stays. A pin only enters an aligned bore. | The part moves with your hand, scrapes, then clicks home. Lamp goes green when locked. | Lock-pin taps, BRACE keys, TOE FWD/BACK, SOLE UP/DOWN, keel slide tap | v2 `pull_support` hand point (git `2ffd2b1`), guarded sweeps | S |
| **2 Jog lever** | Powered travel stop to stop: roll, lift, prop, leg cart, tower rise, foot rig drive. (Spring-centred hydraulic valve lever, a hold-to-run deadman) | Pull the knob the way the part should move. A partial throw creeps. At full throw it latches, so you can watch the load while you keep E held. Let go and it springs back and the machine stops. | The knob moves and the machine runs in step. A hum rises with speed. At each stop it clunks and the lever kicks back. Lamp: green at a stop, red while held up. | Hold-E key pairs (ROLL, PROP, RAISE/LOWER, TO BAY/TO TABLE, RISE/LOWER), foot rig Next/Back/STOP | `set_jog`, jog plans, stops, sweeps, `blocked_reason` | S |
| **3 Selector lever** | Long transfers between named positions, and decks you ride: the table, the walkways. (Gated gearbox lever; the user's own "\|____\|__\|" table gate) | Move it through its gate, notch by notch. A locked notch blocks the lever at the gate edge. Let go and it seats in the nearest notch, and the machine drives there. Grab it again to halt. | Notch clunks. The machine drives after you let go. Green lamp on arrival. | Nothing new: today's table and walkway levers, ported | `notches()`, `throw_lever`, `throw_gallery` | S |
| **4 Hand wheel** (handwheel, crank, T-handle) | You are the motor. Fit-ups up to 0.4 m, screw clamps and quills: toe carriage join, foot clamp quill, hip clamp cup, socket stands, jig neutral. (Lathe tailstock and table handwheels, screw jacks, vice T-handles) | The view locks. Circle the mouse around the hub: one circle is one turn. Clockwise moves toward the work and tightens. A job takes 2–5 turns; spin fast for coarse travel. It goes stiff near the end and seats with a clunk. Let go and it stays put. | The wheel turns and the part moves 1:1 through a visible screw. A ratchet ticks every ⅛ turn. Seat clunk and green lamp. | Foot and hip clamp taps, hip rig wheel taps, TOE FWD/BACK (if a fit-up) | Sweep per tick; desktop_input drag routing | M |
| **5 Toggle clamp** | On/off clamping, mounted on the clamp itself: rear clamps, toe clamp, jig clamps, couplings, gantry hooks (**Decide**). (Over-centre fixture toggle clamp) | Pull the handle through its arc. It gets heavier as the pad meets the work, then snaps over centre and locks. Let go before that and it springs back open. Pull hard to break it open again. | The clamp arm closes with the handle. Snap, then green lamp. | REAR CLAMPS / TOE CLAMP switches, jig clamp and coupling taps, hook handle taps | Machine `request` and interlocks | S |
| Shared core | Grab lifecycle, paths, feel, sounds, lamps, data builder, conformance test | | | Every rig panel | Hold handler, control entries, refusals, glow, input test kit | M–L |

### A2. The grab, shared by all five types

1. **Aim.** The prompt shows the mechanism's name, "Hold E" and one verb. If the
   control is refused, it shows the name and one reason, with no key (existing
   rule).
2. **Press E.** You take the grip. Reach and sight are checked as
   `latch_control` does now. The grab point is where your aim hits the grip, not
   the grip's centre.
3. **Move.**
   - **Hand-follow (types 1, 2, 3, 5).** Your hand is a point in front of your
     eye, at the distance you grabbed from (0.5–1.2 m). Looking and stepping
     move it. The handle goes to the point on its path nearest your hand,
     chasing it at its speed cap. The view stays yours. This is v2's method
     (`_hand`, `_support_param`, `pull_support` in git `2ffd2b1`). It never
     goes blind the way today's ray-to-gate projection does (`_drag_travel`
     returns null when you look along the gate).
   - **Spin (type 4).** The view locks, walking stops, and a small grip ring
     replaces the crosshair on the rim. Mouse circles around the hub on screen
     turn the wheel by the angle swept. If you see the wheel edge-on (ellipse
     thinner than 0.3), you drag along the rim instead.
4. **Let go of E.** Each type has its own release rule (A3). Walking out of
   reach (REACH + 0.3 m), pausing or opening a menu also lets go. Reach is
   rechecked every tick, so walking away no longer keeps a machine running.

**How the feel works in hand-follow:**
- **Weight** is the speed cap plus a short lag: light 1.5 m/s (pins), medium
  0.6 m/s (levers, toggles), heavy 0.3 of the stroke per second (assisted parts,
  as in v2).
- **Resistance** lowers the cap, so your hand gets ahead of the handle.
- **A detent** holds the handle until your hand is 0.06 m past the notch's edge;
  then it pops out.
- **At a hard stop** the handle stops dead while your hand carries on, with one
  thud.
- **Over centre** the handle snaps to the end.

The camera never shakes or nudges, following the crane rule: keep the player's
own view.

**Why this split (Decide):**

| | Hand-follow (recommended default) | Spin (wheels only) | Rejected: view-locked mouse for everything |
| --- | --- | --- | --- |
| Precedent | v2 foot support, accepted; today's levers are a weaker variant | Valve wheels in first-person games | Frictional-style games |
| Your view | Free: you watch the part while you pull | Locked while turning | Always locked |
| Good for | Slides, pins, braces, carriages, levers, gates, toggles | Wheels, cranks, T-handles | Everything except long or tall motions |
| Weak at | Turning a wheel (your view would have to circle) | Looking around | Watching a leg stand up 9 m away |

If playtest finds spin awkward, the alternative is to turn a wheel in
hand-follow by circling your aim around the hub. Build one, not both.

### A3. Each type in detail

| | 1 Grab handle | 2 Jog lever | 3 Selector lever | 4 Hand wheel | 5 Toggle clamp |
| --- | --- | --- | --- | --- | --- |
| **Path** | Line or polyline. Pin 60–120 mm; slide or brace 0.2–0.6 m; assisted part up to 1.5 m of handle travel | Arc ±25°, 0.45 m lever, Ø50 ball knob at 1.0–1.1 m | Arc through a gate plate. Notches come from data (table −0.42 / −0.14 / +0.42 m; walkway −30 / 0 / +30°) | Spin. Handwheel Ø0.40 m with spinner, hub at 1.05 m; crank r 0.20 m; T-handle 0.30 m bar | Arc of 110° on the clamp's own pivot; grip at 0.9–1.4 m |
| **Detents** | Its stops and its lock (click); a pin also has a parked "out" | Centre only (spring) | One per notch | None; a ratchet tick every ⅛ turn (sound only) | Open, and closed (over-centre lock) |
| **Resistance and weight** | Pin: spring when pulling out. Assisted: 0.3 stroke/s cap | Spring grows with deflection | Light between notches | 3× stiffer over the last 5% before the seat or tight point | Light to 60%; up to 2.5× at 80% (pad meets the work); from 85% it snaps shut in 0.06 s. Opening: 2.5× until it breaks over centre, then light |
| **Speed** | Follows your hand up to its cap | 15% dead band, then speed = max × ((d − 0.15) / 0.85)^1.5. Ramps up in 0.25 s, down in 0.3 s. Max is today's machine speed | The machine's own speed, after you let go | Metres per turn set so the job takes 2–5 slow turns. Spinning faster than 1.5 turns/s scales up to 3× | Follows your hand |
| **Full throw** | n/a | **Latches.** Keep E held and look wherever you like. It won't cross centre while held (one direction per grab) | n/a | n/a | Snaps locked |
| **Let go mid-way** | Stays where it is. A pin near an end springs to that end | Springs to centre in 0.15 s; the machine ramps down and stops where it is | Seats in the nearest allowed notch, and the machine drives there | Stays exactly (self-locking screw, no coast) | Springs back open in 0.2 s |
| **At a stop or end** | Clicks into the lock and the lamp goes green | The machine stops on the stop; the lever kicks back to centre with a clunk. Grab and throw again to go on. An end stop won't let the lever deflect that way (clack) | Clunk; green lamp on arrival | Hard stop with a seat clunk; green lamp | Snap; green lamp |
| **Obstructed** (guarded motion pauses, never silent) | The part stops at the obstacle while your hand carries on. Red outline on the obstacle, and one reason. It follows again once the way is clear | The machine pauses with the lever still thrown. Red lamp, outline and reason. It resumes while still held | The machine pauses (as today). Red lamp, outline and reason | The wheel won't turn that way (thud). Outline and reason. Turning back is always free | The arm stops on the obstacle and the handle with it (thud). Outline and reason |
| **Refused** (interlock) | The handle won't come away: 2–3 mm of play and a clack. Reason on the prompt | That direction is locked: the knob moves 3° and clacks | The locked notch blocks the lever at its gate edge (clack). Reason on the HUD line. It never springs back after you let go | 10° of free play, then a clack | The handle moves 3° and clacks |
| **Misaligned** | A pin stops on the bore's face (clack) until the part is in line | n/a | n/a | n/a | n/a |
| **Sounds** | Scrape, click, clack | Hydraulic hum (pitch follows speed), clunk, clack | Clunk, clack | Ratchet tick, seat clunk, thud | Snap, thud, clack |
| **Verb** (new string, **Decide**) | "Pull" / "Push" | "Move" | "Move" | "Turn" | "Close" / "Open" |

**Never put a grab handle on a part you ride.** Your hand rides with you, so
the part would chase it forever. Levers on a deck you ride are fine: the knob's
base moves with you.

### A4. Rules

1. **One control, one mechanism, one handle.** No control moves two mechanisms,
   and no machine moves another. No mechanism gets a second control. The only
   exception is a mirrored twin across a long machine, and only with a yes.
2. **Choose the type from the motion:**
   - a part you can push yourself (handle travel ≤ 1.5 m, or a pin, bolt or
     brace) → grab handle;
   - powered travel → jog lever;
   - a transfer between three or more named positions, or a deck you ride →
     selector lever;
   - a fit-up of 0.4 m or less, or a screw → hand wheel;
   - clamp on/off → toggle clamp.
3. **The handle sits on or beside its mechanism.** From its stand, you can see
   the moving member and the moment that matters (seat, contact, arrival).
   Check it with `can_see(from=stand)` to three points on the member. If the
   payoff is high up, put the stand where it shows: for example, the tower's
   jog lever at the 8.4 m landing beside LOWER GANTRY.
4. **The handle moves the way the part moves,** as seen from the stand. Wheels:
   clockwise moves toward the work.
5. **Hands on.** No Next/Back and no one-tap runs. Nothing runs by itself except
   selector travel, which a grab halts. Cut steps by removing pointless stops,
   never by automating motion.
6. **Letting go is always safe:** a jog lever stops, a wheel stays, a grab
   handle stays, a toggle short of over-centre opens, and a selector seats in
   its nearest allowed notch.
7. **Never silent.** An obstruction pauses the motion: the handle holds or hits
   a wall, the obstacle is outlined in red, and one reason shows. An interlock
   makes the handle clack against its lock, with one reason on the prompt.
8. **Handles are posed from machine state.** Nothing new is saved, and save
   shapes don't change.
9. **Every control declares its stand,** and a test works it through real aim,
   E and mouse input (A6).
10. **No button panels on rigs.** A key that operates no mechanism (NEXT LEG,
    cycle contact inserts) is flagged for its rig's redesign.
11. **Every handle is an on-rig control.** It takes the manual's glow when cued,
    and the glow rests while E holds it (existing rule).
12. **Vary the controls in a sequence** (user, 2026-12-24). "For multi-step
    processes, try to keep most of the steps different": players want novelty,
    and three levers in a row isn't interesting. Don't default to the control
    the last rig used. List the control for each step of the whole process,
    across machines, before building. Jog and selector levers both count as
    levers. A button is allowed where it suits the moment, such as docking the
    leg into the hip. This wins over rules 2 and 10 and the "zero buttons"
    aim where they conflict. The accepted set is in [controls.md](controls.md).

### A5. What replaces what (starting point for the per-rig designers)

| Machine | Today | With the kit |
| --- | --- | --- |
| Foot jig | 8-key FOOT JIG panel: REAR CLAMPS, TOE CLAMP, ROLL ↻/↺, PROP UP/DOWN, TOE FWD/BACK | Jig roll: jog lever. Core prop: jog lever. Toe carriage: hand wheel (winds the forefoot onto its pins). Rear clamps: one toggle on a cross-shaft for both jaws. Toe clamp: toggle. **5 handles, 0 buttons** |
| Foot rig (sole support carrier) | Next / Stop / Back, SOLE UP / DOWN | Drive: a jog lever riding on the rig. Sole support: a grab handle or a jog lever |
| Leg rig | Turnover RAISE / LOWER / ROLL 180 / ROLL 0 | Two jog levers (lift, roll) on one console |
| | Leg cart TO BAY / TO TABLE | A jog lever on the cart |
| | Tower RISE / LOWER ×2 | A jog lever per tower, at a stand that shows the seat |
| | Table lever, walkway levers | Selector levers: the same gates, now hand-follow |
| | Foot clamp, hip clamp (E taps) | Hand wheels (quill, cup). Today's foot clamp "in" stroke moves two mechanisms (carriage down, then quill in); split them or show they are one screw |
| | LEG CLAMPS switch | One jog lever on the visible linkage, or one long toggle |
| | NEXT LEG | Operates no mechanism; per-rig |
| Joint braces (12 on the legs) | BRACE key taps | Grab handles: slide the telescopic brace home and it clicks |
| Hip rig | Socket stand wheels, cylinder jig wheel, keel slide lever, jig clamp, couplings (all E taps) | Hand wheels, a grab handle (keel slide), toggle clamps. The jig clamps stop closing by themselves |
| | 40 captive armour screws | Fasteners, not rig controls: keep one action each, or a quarter-turn T-handle. Decide in the hip redesign |
| Heavy module rig | Raise / Stop / Lower, Cycle contact inserts | A jog lever; inserts per-rig |
| Gantry (accepted) | Grip hook handle levers (one E tap per stroke) | Toggle clamps (**Decide**: accepted equipment) |
| Pins | Hip cylinder lock pins, waist pins | Grab handles (pin form) |

Count: the leg rig has 17 controls today and would have about 12 with the kit.

### A6. Fit with the existing code

**Reusable:**
- **Hold lifecycle.** `EquipmentButton.set_hold_handler` with `desktop_input._held_control`
  calls a handler every tick with `(held, delta)` and releases on E-up, even
  when a GUI eats the key. Hand-follow runs on it unchanged; look and walking
  stay live.
- **v2's hand point** (git `2ffd2b1`, `indexed_leg_rail.gd` ~200–270, 517): the
  hand is camera + forward × grab distance, the goal is the nearest point on the
  path polyline, and the part chases it through guarded sweeps. Generalise it
  to line, arc and polyline paths.
- **Camera-locked drag.** `desktop_input._capture_drag` / `dragging()` with
  `controller.drag(action, relative)` already sends mouse motion to a control
  and stops look and walking (the bench stand dials). Spin starts it from E
  instead of a mouse button.
- **Selector data and release:** the leg rig's `notches()`, `_drag_end`,
  `throw_lever` and `throw_gallery`.
- **Motion stays in each machine:** the foot jig's `set_jog`, `_jog_plan`,
  `physics`, `motion_error` and `_lookahead`, `EquipmentMotion.sweep`, and the
  rail's `_axis_tick`.
- **Shared pieces:** `control_entry`, `EquipmentRegistry.control_refusal`,
  `targeting.latch_control`, the red obstruction outline in
  `interaction_outline`, the manual glow and its rest-while-held behaviour, and
  `RigTarget` ghosts.
- **Sound:** `crane_ride._wav` synthesis (clang, clunk) moves to a shared file.
- **Test kit:** `tests/kit/rig_input_section.gd` (stand, approach, prompt,
  refused, drag by look) and `player_driver.gd` (`key`, `look`, and mouse
  motion through `game.automation.send`).

**Missing (build once):**
1. **`rig_controls.gd`:** a data schema that builds handle nodes and control
   entries, with paths (line, arc, polyline, spin), the hand-follow chase,
   detents, stops, over-centre, the full-throw latch, grip slip when out of
   reach, lamps, and sound cues.
2. **Spin grab:** an entry with `input: "grab_spin"` starts the camera-locked
   drag on E-down and ends it on E-up. The crosshair becomes a grip ring
   (`desktop_input`, HUD).
3. **Machine interface,** a few small methods per machine:
   - `kit_value(id) -> float`: the actual position along the control's path.
     Handles are posed from it, so a handle never shows a pose the machine
     didn't reach.
   - `kit_goal(id, value)`: a positional chase (grab handle, wheel, toggle arm)
     at the machine's speed cap through its sweeps; it sets `blocked_reason`
     when held up.
   - `kit_rate(id, r)`: jog lever, r from −1 to 1; wraps today's `set_jog` with
     a speed scale.
   - `kit_set(id, state) -> String`: the toggle snap, or a pin or brace
     locking home.
   - `kit_select(id, notch) -> String` and `kit_notch_error(id, notch) -> String`:
     the selector.
   - `kit_error(id, direction) -> String`: the interlock check (wraps
     `action_error`).

   Stage setup, supplied progress and automation keep calling `request()`; the
   kit only handles input.
4. **Shared sounds:** clunk (detent, seat), snap (over-centre), tick (ratchet),
   hum (looped, pitch follows speed), clack (locked), thud (hard stop or
   obstruction) and scrape (slide). All one-shot and rate-limited.
5. **The conformance test** (below).

**Data, as a sketch** (lives in the rig's layout block):

```json
"controls": {
  "roll":         {"type": "jog_lever", "mechanism": "roll", "mount": "post", "at": [16.4, 0, 3.6], "yaw": -90,
                   "throw": 25, "directions": ["roll-", "roll+"], "weight": "heavy",
                   "stand": [17.2, 0, 3.6], "watch": ["FootJigRoll"], "lamp": true, "label": "Jig roll"},
  "toe_carriage": {"type": "wheel", "size": "handwheel", "mechanism": "carriage", "mount": "machine:ClampBeams",
                   "metres_per_turn": 0.1, "seat": "joined", "clockwise": "carriage-", "stand": [15.2, 0, 2.9]},
  "rear_clamps":  {"type": "toggle", "mechanism": "clamps", "mount": "machine:ClampBeams", "arc": 110, "stand": [15.4, 0, 4.9]},
  "brace_knee_o": {"type": "grab", "form": "slide", "mechanism": "engage:left_leg:knee:outboard", "lock": "end", "stand": [...]},
  "table":        {"type": "selector", "mechanism": "lever", "notches": "rail.notches", "stand": [...]}
}
```

**The known pitfall, and the fix for each cause.** On 2026-12-22 the tailstock
drag could never start in play, yet every test passed:

| Cause | Kit rule |
| --- | --- |
| The drag cleared itself without resyncing `moving`, so every stroke was refused with "Wait for the leg rig to stop." | The kit owns no `moving` flag. Machines derive `moving` from their own motion each tick. A grab is refused only by `kit_error`, never because the control's own machine is moving. |
| The drag started from the grip's centre, so its direction depended on where you stood | The grab point is where the aim hits the grip; the hand point is measured from there. |
| The prompt never showed the refusal | Refusals go through `control_refusal` on the prompt, and through the grip line during a grab. |
| Tests called `stroke_*()` directly | Every declared control gets a conformance pass through `PlayerDriver` (steps below). A control without a stand fails. No test may call `kit_*` or `stroke_*` to prove that a control works. |

The conformance pass for each control:
1. Stage the player at its stand and `look()` at the grip.
2. Check that the prompt shows "Hold E" and the verb.
3. Press E, then either move the aim (hand-follow) or send `InputEventMouseMotion`
   circles (spin).
4. Release E.
5. Check that the handle node moved, the machine field moved, `moving` is false
   once it settles, and capture/apply round-trips.

Helpers to add:
- `player_driver.circle(turns, radius_px, steps)`;
- `rig_input_section.grab(machine, id, gesture)`, with the gestures `throw(f)`,
  `slide(m)`, `turn(n)` and `snap()`;
- **`rig_control_kit_test`** (routine, small equipment fixture, no workshop
  boot): one of each type on a dummy machine with an obstacle. It covers:
  - a grab from two sides, and a grab looking along the path;
  - letting go mid-way;
  - detent breakout, the full-throw latch, a seat and an over-centre snap;
  - a misaligned pin, and a grab handle on a ridden part (refused);
  - obstruction pause and resume, and the refused clack;
  - `moving` clear after release, and grip slip out of reach.

Each rig's input test then runs the conformance pass on its controls in every
state of its flow.

### A7. Effort

| Piece | Size | Sessions |
| --- | --- | --- |
| Kit core: schema, builder, entries, paths, hand-follow chase, detents, latch, slip, lamps | ~550 lines | 1.5 |
| Spin grab mode and grip ring (`desktop_input`, HUD) | ~100 | 0.5 |
| Machine interface, plus the first adapter (foot jig) | ~150 | 0.5 |
| Sounds | ~120 | 0.25 |
| Kit test, driver and section helpers | ~400 | 1 |
| Handle models (Opus, Blender `build.py`: five types, post, console) | ~600 lines of Python | 1, in parallel |
| Pilot: foot jig converted, manual rows, strings for approval | ~250 changed | 1 |
| **Total** | **~1,300 GDScript + ~600 Python** | **5–6** |

After the pilot, each rig takes about 1–2 sessions (controls, stands, tests).
Its structural model pass is separate.

### A8. Cut or merged

| Candidate | Verdict | Why |
| --- | --- | --- |
| Big STOP | Cut | Jog levers are deadman, wheels and grab handles stop when you let go, and grabbing a selector halts its travel. A STOP would be a button with no job. Add one only if a rig keeps a motion that runs by itself for more than about 6 s. |
| Rotary selector | Merged into the selector lever | Same behaviour. A gate shows the layout of the positions better (the user's table gate). |
| Deadman jog handle | Merged into the jog lever | A spring-centred lever is a deadman. |
| Crank, T-handle screw clamp | Sizes of the hand wheel | Same input. |
| Lock pin | A form of the grab handle | Same hand-follow on a short line, plus a lock and alignment. |

### A9. How the foot jig would play (illustration only)

1. At the jaw beam, pull the rear clamp's handle down until it snaps (clunk,
   green).
2. Pull the roll lever the way the foot should roll. Hold E and watch it go
   over. It stops at 90° with a clunk and the lever kicks back.
3. At the toe carriage, turn the wheel clockwise: three turns wind the forefoot
   onto its pins, the last half-turn stiff, and it seats with a clunk.
4. There is no panel and no Next button. Every handle is beside the part it
   moves.

---

## Part B: structure and look

### B1. Palette

The colours come from the accepted gantry finishes (`gantry_dressing.gd`) and
the approved mobile platform (`models/mobile-platform/build.py`). Rigs use the
gantry's finish and surface maps, painted by vertex colour (`rig_finish.gdshader`);
the table in code is `ROLES` in `platform_kit.gd`.

| Role | Colour | Hex | From | Where |
| --- | --- | --- | --- | --- |
| Structure | Slate enamel | `#5D6A78` | `t1-style.jpg` (the one slate of the hall, 2026-12-25) | Columns, beams, frames, pedestal bodies, stair stringers, toe boards |
| Foundation | Deep slate | `#39464B` | Gantry foundation | Base plates, plinths, pit coping, anchor blocks, valve blocks |
| Deck | Deck grey with grip plate | `#465359` | Gantry deck | Decks, treads, landings |
| Moving member | Safety yellow | `#F6AD22` | Mobile platform | Carriages, arms, props, cradles, turnover rings, quills, lever shafts, toggle arms |
| Fixed rail | Rail ochre | `#BB893B` | Gantry rail | Handrails, guard rails, stair rails |
| Machined metal | Machined steel | `#B3B9BF` | Mobile platform | Piston rods, screws, pins, linear rails, wheel spokes. The foot clamp's lead screws are a darker oiled steel, `#969DA3` |
| Grip and contact | Graphite / rubber | `#31363E` / `#1C2025` | Mobile platform | Every grip (knob, rim, sleeve, pin ring); every pad, jaw face, saddle and cup that touches the robot; hoses; drag chains |
| Lamp: at a stop or locked | Green | `#7FD47A` (emissive) | Foot jig lamps | One per mechanism |
| Lamp: held up | Red | `#E0402F` (emissive) | New | Same lamp |
| Stencil | Off-white | `#C8CEC4` | Gantry stencils | Rig names on structure |

- **Bright yellow means it moves.** Everything that moves when you work a handle
  is safety yellow, and nothing fixed is. The gantry's moving leaves stay slate,
  because the gantry is accepted.
- **Grips are black.** The manual's cue glow is amber (`#FFC71F`) and would
  vanish on a yellow knob. Black also matches real valve knobs and toggle
  sleeves.
- **Nothing yellow touches the robot.** Jaw faces, pads, saddles and cups are
  black polyurethane. That protects the paint and puts a dark line between the
  rig's yellow and the robot's ochre.
- **Never on rigs:** the robot's off-white `#D2C8BC` and ochre `#D4861D`, or
  amber, which is reserved for the manual cue. Red appears only as the held-up
  lamp (STOP is cut). The mobile platform's red Operate cap is an accepted
  exception.
- **Why it reads:** cool slate (about 200° hue) against the warm off-white robot
  (about 35°) keeps rig and robot apart at any distance, and the yellow members
  read as the tool.

### B2. Hazard striping

- **Black-and-yellow 45° stripes, in 100 mm bands, go only on:**
  - the closing face of a moving member (a 150 mm band where it pinches);
  - floor bands at the ends of a member's sweep and along pit edges;
  - fixed members at head height over a walkway.
- Stair nosings and open deck edges get a solid yellow 50 mm nosing, not
  stripes.
- Stripes cover at most about 3% of a rig's visible surface. Never use them as
  decoration.

### B3. Structure: every piece is carried

1. **Every piece has a visible load path to the floor:** piece → bolted bracket
   or gusset → member → column → base plate → anchor bolts → floor. A pit floor
   counts as floor, and so does another structure that reaches the floor.
   Nothing floats.
2. **A box is never just a box.** It is a named component on a bolted bracket:
   a valve block, motor, gearbox, junction box or counterweight.
3. **Columns end on a base plate** (column width + 200 mm, 25–40 mm thick) with
   four anchor bolts and nuts, on a 20 mm grout pad.
4. **Beams meet columns through an end plate or 45° gussets,** never a bare
   butt joint. A cantilever over 0.5 m gets a knee brace or a gusset sized to
   it.
5. **Moving members ride on a visible guide and are pushed by a visible
   actuator.**
   - Guides: linear rail and carriages, slideways, clevis and pin, slewing ring.
   - Actuators: cylinder, lead screw and nut, rack and pinion, motor and
     gearbox.
   - The actuator's fixed end anchors to structure and its moving end to the
     member.
6. **You can follow each handle to its actuator:**
   - jog lever → a hose pair along a tray to the cylinder;
   - wheel → a screw or shaft;
   - remote toggle → a push rod.

   Runs follow the structure and are clipped every 0.6–1.0 m. Only drag-chain
   loops hang free.
7. **Proportions:** beam depth at least span/20, column width at least
   height/25.
8. **A few standard sections only:**
   - SHS 100 (posts), SHS 200 (rig columns up to 4 m), W310 or SHS 300 (portal
     legs, towers);
   - C150 (deck edges), C200 (stair stringers);
   - plates 15/25/40 mm; pins Ø60/Ø100.

**Automated check (proposed): `rig_support_chain_test`.** Each visual piece in
rig data declares `carried_by`: another piece, or `floor`. The test walks every
chain to the floor and checks that each piece's bounds touch its carrier's (gap
of 5 mm or less). A piece with no carrier, or with a gap, fails. A floating cube
becomes a test failure.

### B4. Standard parts (the kit library)

| Part | Use | Triangles (LOD0) | Built as |
| --- | --- | --- | --- |
| Base plate, 4 anchors, grout pad | Every column and post foot | 200 | Procedural (Opus) |
| Gusset | Joints | 12 | Procedural |
| Section lengths: SHS/RHS, W-beam, channel, tube, all chamfered | Structure | 40–80 each | Procedural |
| Hex bolt and washer (MultiMesh) | Bolt groups | 24 | Procedural |
| Clevis bracket, pin, keeper plate | Pivots | 300 | GLB (Opus) |
| Hydraulic cylinder: barrel, rod, clevis ends, ports, fittings | Powered travel | 800 | GLB |
| Lead screw, nut block, two bearing blocks | Wheel-driven travel | 600 | GLB |
| Linear rail and two carriage blocks | Guides | 200 | Procedural |
| Slewing ring and drive motor | Roll heads | 1,200 | GLB |
| Motor and gearbox; junction box | Drives | 400 | GLB |
| Cable tray; conduit and clips | Runs | 30 per m | Procedural |
| Hose pair with ferrules (swept) | Runs | 300 per run | Procedural |
| Drag chain | To moving members | 50 per m | Procedural |
| Pilot lamp on a hood | One per mechanism | 150 | GLB |
| Handrail section, 1.5 m (top, mid, toe board, post) | Platforms | 250 | Procedural |
| Stair flight, 10 risers | Platforms | 1,200 | Procedural |
| Grating deck (texture only) | Platforms | 2 per tile | Procedural |
| The five handles | Controls | 300–900 | GLB |
| Control post; console pedestal | Controls | 400 / 1,200 | GLB |
| Robot-shaped saddles, pads and cups; rig hero heads | Per rig | Per rig | Astra |

### B5. Pedestals and mounts

| Archetype | Use | Build |
| --- | --- | --- |
| **P1 Post** | One control | SHS 100 post with the control's axis at 1.0 m. Base plate 300 × 300 × 20 with four anchors. A cap plate carries the valve block or bearing housing. The pilot lamp sits on the control itself, with no hood (decided, lead, 2026-12-23). Hoses run down the post into a floor duct cover; a post with no hydraulic lever shows none. The stand is 0.8 m in front |
| **P2 Console** | 2–3 controls of one machine, worked from one stand (turnover lift and roll) | Cabinet 0.6 m wide × 0.35 m deep. Top at 0.90 m at its centre, sloped 15° toward you, with short 0.20 m levers so the knobs end at about 1.13 m (decided, lead, 2026-12-23), on a plinth with a 100 mm toe recess. Side door with two hinges and a latch; cable gland at the base. One lamp per control along the back edge |
| **P3 On the mechanism** (preferred where it can be reached) | Toggles, wheels, pins, braces | Toggle on its jaw, wheel on its slide's end bearing, pin in its bore. Its bracket bolts to the member |
| **P4 On a deck** | Walkway levers | Lever block bolted to the deck's edge beam inside the rail; knob 1.0 m above the deck |
| **P5 Ride-on** | Foot rig drive, leg cart | On the frame of the machine you ride, with a grab rail beside it. You ride while you work it (riding rule) |

A control never stands on a free-standing panel box. Today's FOOT JIG panel,
turnover box, leg cart box and tower boxes go.

**Decided after the kit build (lead, 2026-12-23).** The
[rig hardware kit](../../../models/rig-kit/NOTES.md) settled five points:

- **Lamps on the control.** Each pilot lamp sits on its own valve block, gate
  box, wheel or clamp base, as T2 and the foot hero show. The hand wheel's lamp
  stands on a bracket above the rim, where the hub, spokes and rim can't hide it. A hood over a
  lamp on a block hid the lens from a 1.7 m eye, so P1 has no lamp hood. The
  hooded `status_lamp` is only for structures with no control.
- **Two toggle clamps.** The push clamp, whose plunger pushes a jaw (foot
  H4/H5), and the hold-down clamp, whose arm presses a pad (T2). Both share one
  handle: open straight up, closed 110° toward you.
- **Selector notches point away from you,** like the bars of the user's
  "|____|__|" gate, so a seated lever stands nearly upright.
- **Console top at 0.90 m with 0.20 m levers** (P2 above). A 0.45 m lever on a
  0.95 m top would put the knob at about 1.4 m, above A3's 1.0–1.1 m.
- **A bare post shows no hoses.** The integrator hides the post's `Hoses` node
  when no hydraulic lever is fitted.

### B6. Platforms

| Item | Standard | Note |
| --- | --- | --- |
| Top rail | 1.1 m above the walking surface | Leg rig galleries already use 1.1 m (`guard`) |
| Mid rail | 0.55 m | |
| Toe board | 150 mm, slate | |
| Rail tube | Ø48 mm, posts no more than 1.5 m apart | |
| Deck width | At least 0.85 m one-way; at least 1.2 m where two people pass | Existing galleries are 0.85 m |
| Deck build | Grating (texture) on C150 edge beams, on brackets with 45° knee braces (cantilever up to 1.2 m) or on posts to the floor | Carried (B3) |
| Stair | Riser 0.17 m, going 0.30–0.35 m, width 0.9 m, no steeper than 32° | Matches the hip rig's existing stair (0.17 m risers, 0.35 m goings, 0.9 m wide). **Exception (decision B14):** the leg rig walkway stairs are 41° (9 risers of 0.167 m, 0.55 m wide) in today's footprint on the moving table, which can't grow |
| Stair rails | Both sides, 0.9–1.0 m above the nosing, running 0.3 m past the top and bottom | |
| Landings | Every 12 risers (about 2 m) and at every turn | |
| Work edge | The edge facing the robot may drop its top rail only within 0.3 m of the work; the toe board and yellow nosing stay | |
| Gates | None (no door interactions); offset stair entries instead | |
| Moving decks | Show the lift (cylinder, telescopic guide posts or scissor); the rail and toe board ride with the deck | |

### B7. Lamps and signs

- **One pilot lamp per mechanism, on its control.** Green at a stop, clamped or
  pinned; red while held up by an obstruction; dark otherwise. No beacons, no
  amber, and no rows of per-condition lamps: the prompt names the missing
  condition (**Decide**, E8).
- **One rig name per rig,** 1–2 words, stencilled on a main beam facing the
  approach in 150–200 mm letters. Keep the approved names (FOOT JIG, LEG CART,
  TURNOVER…).
- **Control nameplates only where the mechanism isn't obvious from the stand:**
  one word on a stamped plate on the post.
- **Directions:** arrows cast into the lever's gate plate, with no text.
- **No floating sign boards.** A sign is a stencil on structure or a plate
  bolted to it.
- New and moved strings follow AGENTS.md "Player-facing text" and need the
  user's approval.

### B8. Detail level

| Distance | What reads | How |
| --- | --- | --- |
| Hand, up to 2 m (handles, valve blocks, lamps) | Bevels, bolt heads, knurl, lens, hose ferrules | Modelled; knurl and grip texture by normal map |
| Work, 2–6 m (rig members) | Flanges, base plates, gussets, bolt groups, cylinders and rods, rails, screws, hoses, drag chains | Modelled. Chamfers 6–12 mm on structure (the gantry uses 12 mm), 3 mm on plates |
| Far, over 15 m | Silhouette and colour blocks | Hardware is hidden by a 20 m visibility range |

Never model welds, threads, fasteners under M10, grating bars, or text as
geometry. Paint grain, roughness and tread plate come from
`hangar_surfaces.maps()` through the gantry finish shader.

### B9. Performance budget

| Rig | LOD0 triangles | Draw calls |
| --- | --- | --- |
| Foot jig, with pit and kit table | ≤ 50k | ≤ 30 |
| Foot rig (carrier) | ≤ 20k | ≤ 15 |
| Leg rig: portal, turnover, table, cart, holder, two towers, two galleries and stairs | ≤ 150k | ≤ 80 |
| Hip rig | ≤ 100k | ≤ 60 |
| Each handle with its post | ≤ 1.5k | ≤ 4 |

For scale, measured from the GLBs: the approved mobile platform is 20k
triangles, the hip frame model 312k, and the calf armour 90k.

How to meet the budget:
- one shared set of about 8 materials;
- static structure merged per material per rig, and one mesh per moving group;
- MultiMesh bolts;
- no shadows from small hardware (existing rule);
- a 20 m visibility range for hardware, and structure LOD1 beyond 30 m.

Measure each rig in its pilot, as the look-demo plan does.

---

## Part C: modelling split

| Who | What | How |
| --- | --- | --- |
| **Opus** | Everything standard: sections, plates, gussets, bolts, clevises, cylinders, screws, rails, slewing rings, motors, hoses, chains, trays, lamps, railings, stairs, decks, pit coping, the five handles, posts and consoles. Opus also assembles each rig from these against its concept image | Structure, rails, stairs and decks are procedural GDScript built from the rig's layout data, like `gantry_mesh.gd`, so they follow layout changes (coarse tolerances; the workshop may move). Handles and actuators come from a Blender `build.py` kit as GLBs, like the mobile platform |
| **Astra** | Concept images (about 1% of a 5-hour window each). Per rig, at most 2–3 hero members that must match a concept or the robot: the roll head, the turnover ring and heads, the tower carriage, robot-shaped saddles, cups and pads | Blender, with a self-contained brief per Astra ways of working. The weekly quota is 92% used until Sun 09:55, so make images now and hero models after the reset |

Order:
1. The rig hardware style sheet image (T1), for the user's approval.
2. Opus builds the kit parts and handles.
3. A hero image per rig (T7).
4. Opus assembles each rig; Astra makes the hero members.

---

## Part D: concept-image prompt templates

**References to attach:**
- `design/visual-design/turnaround/style-sheet-v3.jpg` (the robot, for
  contrast);
- `design/game/mobile-platform/lowered.png` (the approved equipment look);
- once approved, the T1 sheet, for every later image.

Save each prompt verbatim next to its image. The recipe:
`codex exec … "<prompt>" -i <ref1> -i <ref2> < /dev/null`, then copy the images
out of `~/.codex/generated_images/`. Terra is fine for plain generation; use
Astra when the review and correction matter.

**T0, shared block (prefix of every template):**

> Concept art for a video game, 3D game-asset reference. Purpose-built heavy
> assembly tooling for a clean, well-lit giant-robot assembly hangar, in the
> same world as the attached approved yellow-and-slate scissor-lift cart.
> Crisp industrial-design rendering, soft studio light, satin powder-coat
> paint with light wear, plain light grey background unless stated. Colours:
> fixed structure in slate blue-grey enamel (#5D6A78), base plates, plinths
> and valve blocks in darker slate (#39464B); everything that moves in bright
> safety yellow (#F6AD22); every hand grip and every pad that touches the
> robot in black rubber (#31363E); fixed handrails in darker brass ochre
> (#BB893B); piston rods, screws, pins and rails in machined steel; small
> green pilot lamps. Construction: every part is visibly supported and
> bolted. Columns stand on base plates with four anchor bolts on the floor,
> beams meet columns with gussets or end plates, moving parts ride on visible
> rails, slides or pivots and are driven by visible hydraulic cylinders,
> lead screws or motors, and hydraulic hoses and cable trays run from each
> hand control to its actuator, clipped to the structure. No floating boxes,
> no unsupported parts, no screens, no button panels. Simple readable forms
> buildable in low-poly geometry: chamfered boxes, tubes, plates, hex bolts.
> Black-and-yellow hazard stripes only on pinch edges. No text, logos or
> people unless stated.

**T1, rig hardware style sheet** (make this first; it fixes the look):

> A style sheet in the layout of the attached robot style sheet. Top row: five
> flat colour swatches labelled SLATE, DEEP SLATE, SAFETY YELLOW, BLACK RUBBER,
> RAIL OCHRE. Below: eight square close-up tiles, each labelled underneath:
> BASE PLATE (a column foot with four anchor bolts and nuts on a grout pad),
> GUSSET JOINT (a beam meeting a column with two triangular gussets and a bolt
> group), CLEVIS PIN (a clevis bracket, pin and bolted keeper plate), CYLINDER
> (a hydraulic cylinder with clevis ends and a pair of hoses with crimped
> fittings), LEAD SCREW (a screw, a bronze nut block and two bearing blocks),
> RAIL CARRIAGE (a linear rail with two carriage blocks and a drag chain),
> PILOT LAMP (a green lamp under a small hood on a post cap), PINCH EDGE (a
> yellow moving jaw with a black-and-yellow striped closing face and a black
> rubber pad). Labels only, no other text.

**T2, handle sheet:**

> Five square tiles in one row, each a close-up of one hand control on a slate
> mount, with a gloved hand beside it for scale, labelled GRAB HANDLE, JOG
> LEVER, SELECTOR, HAND WHEEL, TOGGLE CLAMP: (1) a yellow telescopic brace
> slide with a black pull handle and a spring lock pin with a black pull ring,
> half drawn, in a bored steel lug; (2) a spring-centred hydraulic valve
> lever, a 0.45 m yellow shaft with a black ball knob on a slate valve block,
> two hoses leaving its base, a cast arrow either side of the slot; (3) a
> gated selector lever in a slotted steel gate plate with three notches, a
> long gap then a short gap, no labels; (4) a 0.4 m steel handwheel with a
> black rim grip and a black spinner knob driving a visible lead screw; (5) an
> over-centre toggle clamp with a yellow arm, black grip sleeve and black
> rubber pad, shown closed. Labels only.

**T3, control post:**

> A single {CONTROL, e.g. jog lever} on a 100 mm slate square post about 1 m
> tall, on a base plate with four anchor bolts on the hangar floor, with a
> small hood and green pilot lamp on top. {LINK, e.g. a pair of black
> hydraulic hoses} runs down the back of the post, along a floor duct cover
> and into {MECHANISM, e.g. the yellow roll head of a foot assembly jig},
> which stands two metres behind the post, in focus. Three-quarter view from
> where an operator stands, eye height 1.6 m.

**T4, console pedestal:**

> A compact slate control pedestal 0.6 m wide, its top sloped toward the
> operator at waist height, on a recessed plinth, with a hinged side door and
> latch. It carries {N} jog levers in a row, each with a black ball knob, its
> own valve block and a green pilot lamp behind it. Hose pairs leave the base
> and run in a tray to {MECHANISMS} of {MACHINE}, visible behind.
> Three-quarter operator view.

**T5, work gallery:**

> A steel work gallery beside {ROBOT PART, e.g. a lying robot leg frame in
> gunmetal and warm off-white} on its rig: a grating deck 0.85 m wide on
> channel edge beams, carried on cantilever brackets with 45° knee braces
> from slate columns standing on base plates. Brass-ochre handrails at 1.1 m
> with a mid rail, and 150 mm toe boards on every open edge; the edge facing
> the robot keeps only its toe board and a yellow nosing. A straight stair
> (17 cm risers, handrails both sides, yellow nosings, a landing) rises from
> the floor. {MOVING DECK, e.g. the deck rides on two telescopic guide posts
> and a hydraulic cylinder}. A person in coveralls on the deck for scale. Low
> three-quarter view from the hangar floor.

**T6, mechanism module:**

> {MOVING MEMBER, e.g. a yellow toe carriage bar with two clamp jaws} riding
> on {GUIDE, e.g. two linear rails on slate clamp beams}, driven by
> {ACTUATOR, e.g. a lead screw from a black-rimmed handwheel at the beam
> end}. A drag chain carries its hoses, and its fixed end bolts to
> {STRUCTURE}. Show both end stops and their striped pinch faces. Isometric
> three-quarter view, plain grey background.

**T7, whole rig (hero):**

> A complete {RIG NAME} in the hangar: {EACH MECHANISM IN ONE SENTENCE}. It
> holds {ROBOT PART}, in warm off-white armour with a gunmetal frame and small
> ochre accents (the attached robot style sheet). Every control is a hand
> lever, wheel, toggle clamp, pin or slide beside the part it moves; there are
> no button panels. {PLATFORMS}. Black-and-yellow floor bands at the ends of
> the moving parts and at pit edges. A person for scale. Low three-quarter
> view from the hangar floor at 1.6 m eye height. (Second image: the same rig
> from above at 45°.)

---

## Part E: decisions for the visual page

1. **The grab model:** hand-follow by default (v2's feel), with a view-locked
   spin for wheels only. This converts today's table and walkway levers to v2's
   hand point. Recommended.
2. **Cut STOP** from rigs.
3. **The palette:** yellow means it moves, black grips and pads, slate
   structure, ochre fixed rails.
4. **Gantry grip hooks as toggle clamps:** accepted equipment, so it needs a
   yes.
5. **The table and walkway gates stay as they are,** now hand-follow.
6. **New strings:** the verbs Pull/Push, Move, Turn and Close/Open; per-rig
   control names using the approved words; and one manual line that teaches
   "Hold E and move" once.
7. **An optional 0.2° camera kick on snaps.** Off by default.
8. **One lamp per mechanism, not per condition.** v2's approved principles
   (2026-10-27) had a red/green lamp for each condition a control needs, and
   Revision 3 dropped them. This language keeps one lamp per mechanism and puts
   the missing condition on the prompt. Confirm, or bring the condition lamps
   back.

**Risks:**
- Wheel tedium: kept down by the 2–5 turn rule and fast spin.
- Grab handles on ridden parts: forbidden by rule.
- Tall payoffs out of view: handled by where the stands go (rule 3).
- Trackpad and web pointer lock: hand-follow uses look motion, and spin uses
  relative motion; both work.
