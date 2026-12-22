# Rig controls: inventory and audit (foot build → legs docked in the hip)

2026-12-23. Research only, no repo changes. Data: [controls.json](controls.json).
Presses are counted from the merged manual (every overlay, chapters in
`manual-chapters.json`) and each machine's stop logic. Crane trips, part placement
and bolting are not counted.

## Conclusion

- **118 rig-control presses in the demo.** 40 are captive-screw taps on the hip armour.
  Of the other **78**: **54 E taps (69 %)**, **20 held panel keys (26 %)** and only
  **4 hands-on drags (5 %)**: the table lever twice and each walkway lever once.
  Accepted extras on top: gantry panels 5 taps, ~8–12 lift presses to reach the
  LOWER GANTRY panel, and 15 crane trips.
- **11 controls are never needed in the demo**: the turnover box (4 keys), the hip
  clamp, the heavy module rig panel (4), the foot rig's STOP and SOLE DOWN.
- **Where the feel went:** the leg rig itself still has most of v2 (lever, holds,
  switch). What was lost is v2's signature control, *dragging the foot support by
  hand*. Revision 3.1 deleted it (21 Dec). Its replacement grips were broken, and pass 1
  turned them into taps (22 Dec). Everything built after v2 was built from taps and
  panel keys: the foot jig, the hip rig, the braces and the pass-2 one-tap foot rig.
- **Reusable code is decent.** The hold-E plumbing and guarded motion are solid and tested
  through input. A linear "aim along the gate" drag exists, and the accepted v2
  hand-follow drag can be recovered from git. Missing: a shared drag
  component, a rotary (crank/handwheel) drag, and verbs on hold prompts.

## Summary per rig

Instances count every physical handle (40 screws, 12 brace handles…).
"Held key" = hold E on a key and the machine runs to its next stop (a dead-man switch,
not a move). "Drag" = hold E and move the lever yourself.

| Rig | Controls (types / instances) | Presses in demo | Taps | Held keys | Drags | Unused in demo | Worst offenders |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Foot jig | 8 / 8 | 15 | 4 | 11 | 0 | 0 | Whole panel: 5 mechanisms on one box, jig behind you, hidden extra presses; REAR CLAMPS also hands over the foot and folds the beams |
| Foot rig (sole support carrier) | 5 / 5 | 7 | 6 | 1 | 0 | 2 | NEXT, BACK: one tap runs 3–4 mechanisms |
| Sole pallets | 0 | 0 | – | – | – | – | Passive; exist to be shuttled (T06 + empty-pallet trip) |
| Leg rig (portal, galleries, towers, clamps, cart, lever) | 17 / 17 | 22 | 10 | 8 | 4 | 5 | Foot clamp (a tap that replaced the accepted foot-support drag), NEXT LEG, dead turnover box |
| Joint braces (on the legs) | 3 / 12 | 12 | 12 | 0 | 0 | 0 | "BRACE" keys glued to the leg; telescoping slide begging to be dragged |
| Hip rig + cylinder jig | 9 / 48 | 50 (10 + 40 screws) | 50 | 0 | 0 | 0 | Handwheels and a lever as taps; jig clamps close themselves |
| Module supports (heavy rig panel, waist pins, gantry hooks) | 7 / 10 | 6 | 6 | 0 | 0 | 4 | Heavy rig panel unused; hook handle lever as a tap (gantry: propose only) |
| Hip cylinder lock pins | 1 / 6 | 6 | 6 | 0 | 0 | 0 | – |
| **Rigs total** | **50 / 106** | **118** | **94** | **20** | **4** | **11** | |
| Gantry panels (accepted, list only) | 2 / 2 | 5 | 5 | 0 | 0 | 0 | – (cost: lift trips) |
| Mobile platform, lifts, work stands, crane post | list | free use | | | | | Accepted, or already hands-on |

Per stage, including gantry taps and screws: foot 16, hip frame 5, hip waist
4, hip armour 32, hip delivery 5, cylinders 3 (batch B is already in neutral),
left build 9, left dock 24, right build 9, right dock 16. Total: 123.

The right side is cheaper because its hip notch *is* the build notch, so the
table lever is already in place on its seat and release pages.

## Worst five

1. **Foot rig NEXT / BACK** (6 taps). One NEXT raises the support, drives it 4 m,
   turns it 90° and seats the foot (~27 s). One BACK withdraws, lowers and drives
   home. Neither label names a mechanism. This is the pass-2 "one-tap run" the
   user called the wrong way. STOP exists only because these are fire-and-forget.
   `foot_carrier.gd:325-356, 441-474`.
2. **Foot jig panel** (15 presses on 8 keys). REAR/TOE CLAMPS, ROLL ↻/↺, PROP UP/DOWN
   and TOE FWD/BACK all sit on one box 2.3 m from the jig, facing it, so you read
   the keys with your back to the machine. 11 of the 15 are dead-man holds. PROP UP and TOE FWD
   stop at an intermediate stop, so the manual's single "hold" really takes two (+2
   hidden presses). Opening REAR CLAMPS also transfers the foot and folds the beams.
   Arrows and "TOE FWD" don't explain themselves. `foot_jig.gd:120-135, 237-366`.
3. **Foot clamp (tailstock grip)** (6 taps; hip clamp 0 in the demo). Revision 3.1
   designed it as a push/pull grip. The drag could never start, so pass 1 made it a tap.
   One grip now gives three different strokes, each of two motions. It
   replaced v2's accepted "drag the foot support". `indexed_leg_rail.gd:217-322`.
4. **Joint braces** (12 taps). A yellow key captioned "BRACE" sits on each lock link.
   The brace is a telescoping slide, the most natural hold-E drag in the game.
   Its prompt says "outboard handle", the same jargon class as fore/aft.
   `passive_joint_restraints.gd:35-40, 107-164`.
5. **Hip rig hand controls as taps** (10 taps, plus 40 screw taps). Two socket-stand
   handwheels, the keel slide lever, the cylinder jig's neutral wheel and clamp bar
   and 3 couplings are all E taps. The clamps close by themselves when a barrel goes
   in. The prompts use jargon: "keel slide", "neutral", "cassette upper tails",
   "captive". The 40 screws are a user decision (one press per screw). Keep the count, but a
   short hold-to-drive would add feel. `hip_rig.gd:116-120, 168-271`.

Also worth cutting or folding:
- the 11 dead controls;
- NEXT LEG, an abstract switch where nothing moves;
- the walkway STOW before every TO BAY;
- the T06 pallet shuttle: 4 presses plus a crane trip.

## Where the hands-on feel was lost

| Date / commit | Change | Effect on feel |
| --- | --- | --- |
| 2026-10-27 `8619384` | v1 operated rig (two 2 m panels of hold-E arrows) rejected: "awful" | – |
| 2026-10-27/28 `e78fed5`, `e012430`, `55059e1`, `3eaf08d` | **v2, accepted 2026-10-28:** the foot support is dragged by hand (it follows your hand along its path, ≤0.3 stroke/s, and stays where you let go). Also the table lever (drag to a notch), the bogie box and turnover box (held keys), and the LEG CLAMPS tap. User: "much more satisfying". | Peak |
| 2026-12-20 `783f945` | Foot jig built as one 8-key panel (2 switches, 6 held keys). The foot rig kept NEXT/STOP/BACK; the B5 RAISE/TRAVEL/TURN jogs were deferred. | New rig, no hands-on control |
| 2026-12-21 `0437e5d` | Hip rig: every control is an E tap, including handwheels and a lever. 40 captive-screw taps. The cylinder jig clamps close themselves. | Taps only |
| 2026-12-21 `29d2251` (Rev 3.1) | **The foot support and its drag were deleted.** The tailstock and headstock got "gesture" drags: a 0.12 m push/pull fires a whole stroke, so nothing continuous. Broken from day one. | Signature control gone |
| 2026-12-22 `fbe672b` (pass 1) | The broken grips became **E taps** instead of being fixed. Renamed Foot clamp / Hip clamp. | Tap |
| 2026-12-22 `d3f2602` (pass 2) | Foot rig NEXT/BACK run to the end in one tap, and BACK withdraws and goes home. | Automation of motion the player should do |
| since 2026-10-26 `e9d47f0` | Braces and hip lock pins: E taps on keys | Taps |

v2 vs now on the leg rig:

| v2 control | Now |
| --- | --- |
| foot support drag | gone |
| table lever drag | kept |
| bogie box held keys | LEG CART box + tower boxes, still held keys |
| turnover box | kept, but no demo page uses it |
| LEG CLAMPS tap | kept |

New since v2: the walkway levers are drags; the foot and hip clamps are taps.

## Full per-control table

Severity: 5 = breaks several principles and is used often; 0 = accepted or fine.
"Sees it?" means whether the machinery is in view while you face the control.
Positions are world coordinates; for parts on moving decks or the leg they are given at the build station.

| Rig | Control | Where (world x, y, z) | Type | Mechanism | Prompt / manual row | Presses (pages) | Script | Hands-on? | >1 mechanism? | Sees it? | Jargon / pointless | Sev |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Foot jig | REAR CLAMPS | FOOT JIG panel, top-left key (16.38, 1.3, 3.35) | panel tap | Both rear jaws on the clamp beams (grip FA-100 rails). Opening over the raised sole support also hands the foot to the foot rig and folds the empty beams 2.5 m down into the base. | Rear clamps: close/open · [E] Use — Foot jig: tap REAR CLAMPS | 2 (foot[3] close; foot[52] open (hand-off)) | `game/workshop/scripts/foot_jig.gd:120-135 (panel), 241-252 (refusals), 309-316 (request + take_from), 341-348/441 (auto fold)` | yes: a clamp lever on each jaw beam, thrown by hand | yes: open = release + foot transfer + beam fold (one switch, three things) | no: panel faces the jig, so you stand with your back to it | — | 4 |
| Foot jig | TOE CLAMP | FOOT JIG panel, top-middle key (16.38, 1.3, 4.05) | panel tap | Toe carriage jaws (grip the forefoot rails) | Toe clamp: close/open · [E] Use — Foot jig: tap TOE CLAMP | 2 (foot[4] close; foot[38] open) | `game/workshop/scripts/foot_jig.gd:125-135, 253-260, 316` | yes: a clamp lever on the toe carriage | no | no: back to the jig | — | 3 |
| Foot jig | ROLL ↻ | FOOT JIG panel, left column (16.38, 1.02, 3.35) | hold-E key (jog) | Roll head: turns the whole foot frame 0→90° about the toe-end axis | Jig: roll ↻ · [Hold E] Use — Foot jig: hold ROLL ↻ | 2 (foot[5]; foot[41]) | `game/workshop/scripts/foot_jig.gd:226-233 (hold), 262-270 (refusals), 320-323/341-366 (jog to stop)` | yes: a crank or handwheel on the roll head, turned by hand (it is a dead-man key now) | no | no: back to the jig while reading the key (latch, then turn round) | ↻/↺ arrows: which way is 'up'? | 4 |
| Foot jig | ROLL ↺ | FOOT JIG panel, left column (16.38, 0.8, 3.35) | hold-E key (jog) | Roll head back 90→0° | Jig: roll ↺ · [Hold E] Use — Foot jig: hold ROLL ↺ | 2 (foot[8]; foot[50]) | `game/workshop/scripts/foot_jig.gd:127, 262-270, 320-323` | same crank as ROLL ↻ (one control, two directions) | no | no | ↺ arrow; separate key for the other direction of one mechanism | 3 |
| Foot jig | PROP UP | FOOT JIG panel, middle column (16.38, 1.02, 3.85) | hold-E key (jog) | Core prop column: rises through the frame (RETRACTED → PIN LINE → PREP) | Core prop: up · [Hold E] Use — Foot jig: hold PROP UP | 2 (foot[14]: one hold stops at the pin line, a second hold reaches PREP — manual says 'hold' once; the jog stops at every stop (foot_jig.gd:332-339)) | `game/workshop/scripts/foot_jig.gd:271-279, 324-326, 332-339` | yes: a pump/lift lever at the prop base | no | no | 'prop', stop names PREP / pin line; hidden extra press at the intermediate stop | 4 |
| Foot jig | PROP DOWN | FOOT JIG panel, middle column (16.38, 0.8, 3.85) | hold-E key (jog) | Core prop down; arriving at the pin line seats the ring in the foot | Core prop: down · [Hold E] Use — Foot jig: hold PROP DOWN | 2 (foot[16] to pin line (seats FA-200); foot[31] retract) | `game/workshop/scripts/foot_jig.gd:280-288, 422-431` | same lever as PROP UP | no | no | 'pin line'; separate key for the other direction | 3 |
| Foot jig | TOE FWD | FOOT JIG panel, right column (16.38, 1.02, 4.45) | hold-E key (jog) | Toe carriage along the clamp beams, toward the toe (JOINED → BUILD → STOW) | Toe carriage: forward · [Hold E] Use — Foot jig: hold TOE FWD | 2 (foot[39]: stops at BUILD, second hold to STOW — hidden extra press at BUILD) | `game/workshop/scripts/foot_jig.gd:299-301, 327-329` | yes: a carriage crank/handwheel on the beam end, or push the carriage itself (v2 foot-support style) | no | no | 'carriage', 'FWD' abbreviation; hidden extra press | 4 |
| Foot jig | TOE BACK | FOOT JIG panel, right column (16.38, 0.8, 4.45) | hold-E key (jog) | Toe carriage back to JOINED; arrival seats the forefoot | Toe carriage: back · [Hold E] Use — Foot jig: hold TOE BACK | 1 (foot[26] join the forefoot) | `game/workshop/scripts/foot_jig.gd:290-298, 425` | same control as TOE FWD | no | no | 'carriage'; separate key for the other direction | 3 |
| Foot rig (sole support carrier) | NEXT | FOOT RIG panel west of the dispatch pit (10.98, 1.2, 5.74) | panel tap | Sole-support carrier: raise 1.8 m, travel 4.1 m, turn 90° onto the leg rig and seat the foot (~27 s, one tap). At the seat: withdraw. At T06: drop, run in, rise and bolt to the pallet. | Foot rig: Next · [E] Use — Foot rig: Next | 3 (left_leg[1] dock; left_leg[14] T06 recover; right_leg[2] dock) | `game/workshop/scripts/foot_carrier.gd:77-81 (keys), 238-274 (refusals), 325-356 (request), 441-474 (route + seat/capture)` | yes: separate hands-on moves per mechanism (lift, travel, turn) or one drag of the carrier along its path | yes, the worst: one tap runs 3-4 mechanisms and installs the foot | partly: the seat is 4 m north of the panel | 'Next' names no mechanism or motion | 5 |
| Foot rig (sole support carrier) | STOP | FOOT RIG panel (10.98, 1.2, 6.255) | panel tap | Halts the carrier mid-route | Foot rig: Stop · [E] Use — (none) | 0 | `game/workshop/scripts/foot_carrier.gd:243, 332` | obsolete if the move is hands-on (letting go stops it) | no | partly | only exists because Next/Back are fire-and-forget | 2 |
| Foot rig (sole support carrier) | BACK | FOOT RIG panel (10.98, 1.2, 6.775) | panel tap | Carrier home to dispatch. At T05: withdraw off the pallet, lower, then travel home in the same tap. Before the shin: un-seats the foot. | Foot rig: Back · [E] Use — Foot rig: Back | 3 (left_leg[4] T05; left_leg[14] T06; right_leg[5] T05) | `game/workshop/scripts/foot_carrier.gd:265-273, 341-351` | yes, as NEXT | yes: withdraw + lower + travel (+ un-seat) in one tap | partly | 'Back' names no mechanism | 5 |
| Foot rig (sole support carrier) | SOLE UP | FOOT RIG panel, lower keys (10.98, 0.9, 5.995) | hold-E key (jog) | Sole support rises 1.36 m out of the pit to the handover pose under the six sole pads | Sole support: up · [Hold E] Use — Foot rig: hold SOLE UP | 1 (foot[51]) | `game/workshop/scripts/foot_carrier.gd:72-76, 289-323` | partly already (hold); better as a lift lever beside the pit | no | yes: panel faces east over the pit | — | 2 |
| Foot rig (sole support carrier) | SOLE DOWN | FOOT RIG panel, lower keys (10.98, 0.68, 5.995) | hold-E key (jog) | Sole support back into the pit | Sole support: down · [Hold E] Use — (none) | 0 | `game/workshop/scripts/foot_carrier.gd:300-302` | same lever as SOLE UP | no | yes | never needed in the demo | 1 |
| Sole pallets | (no controls) | pallet #1 on the foot rig/foot clamp; pallet #2 under the right foot; rest pads beside the store | — | Passive: moved by the foot rig, the foot clamp and the crane (empty_pallet trip) |  | 0 | `game/workshop/scripts/sole_pallets.gd (no controls())` | n/a | no | n/a | T06 recovery (4 presses) + the empty-pallet crane trip exist only to move pallet #1 around | 0 |
| Leg rig | Foot clamp (tailstock grip) | yellow grip on the tailstock portal's left leg (12.17, 1.1, 7.2) | tap on part | Tailstock: carriage down + fork slides out onto the pallet lugs (Push in); slides back to HOLD (Pull back); slides in + carriage up (Open). The stroke depends on state. | Foot clamp · [E] Push in / Pull back / Open — Foot clamp: push it in / pull it back / open it | 6 (left_leg[4] in; pelvis[1] pull back; left_leg[14] in + open; right_leg[5] in; pelvis[13] pull back) | `game/workshop/scripts/leg_rig_panel.gd:42-46, 68-73; indexed_leg_rail.gd:217-222 (tap_stroke), 281-322 (strokes), 575-581` | yes: Revision 3.1 designed it as a push/pull grip; pass 1 made it a tap after the drag was found broken | two motions per tap (carriage + slides), three different results from one grip | yes: the fork is at the grip | T06 'in' + 'open' (2 of 6) only shuttle the pallet | 4 |
| Leg rig | Hip clamp (headstock grip) | yellow grip on the headstock column, rides it along its track (16.0, 1.1, 20.55) | tap on part | Headstock cup onto/off the hip ball | Hip clamp · [E] Close / Open — Hip clamp: open it (hidden when already open) | 0 (pelvis[1]/[13] row hides when met; only optional rear work uses it) | `game/workshop/scripts/leg_rig_panel.gd:47-49; indexed_leg_rail.gd:224-225, 325-343` | yes: push the headstock along its track by hand | no | yes | dead in the demo (rear-work roll only) | 2 |
| Leg rig | Turnover RAISE | TURNOVER box at the foot end, face -z (11.45, 1.15, 8.51) | hold-E key (jog) | Lifts the bare leg on the heads to the roll axis | Turnover: raise · [Hold E] Use — Turnover box: hold RAISE | 0 (no demo page; rear-work roll only ('Structural leg ready', not in the chapters)) | `game/workshop/scripts/leg_rig_panel.gd:13-15; indexed_leg_rail.gd:542-545, 695` | would be a jog | no | yes | 'turnover' (approved); dead in the demo | 2 |
| Leg rig | Turnover LOWER | TURNOVER box (11.45, 0.92, 8.51) | hold-E key (jog) | Lowers the leg back to the table | Turnover: lower · [Hold E] Use — Turnover box: hold LOWER | 0 | `game/workshop/scripts/leg_rig_panel.gd:15` | — | no | yes | dead in the demo | 2 |
| Leg rig | Turnover ROLL 180 | TURNOVER box (11.85, 1.15, 8.51) | hold-E key (jog) | Rolls the raised leg 0→180° | Turnover: roll to 180 · [Hold E] Use — Turnover box: hold ROLL to 180 | 0 | `game/workshop/scripts/leg_rig_panel.gd:16` | — | no | yes | dead in the demo | 2 |
| Leg rig | Turnover ROLL 0 | TURNOVER box (11.85, 0.92, 8.51) | hold-E key (jog) | Rolls back to 0° | Turnover: roll to 0 · [Hold E] Use — Turnover box: hold ROLL to 0 | 0 | `game/workshop/scripts/leg_rig_panel.gd:17` | — | no | yes | dead in the demo | 2 |
| Leg rig | TO BAY | LEG CART post on the table's hip-end edge (lane + 2.82, z 18.3), face +z (14.72, 1.25, 18.3) | hold-E key (jog) | Leg cart (bogie) drives 13 m along the lane to the bay stop under the hip | Leg cart: to the bay · [Hold E] Use — Leg cart box: hold TO BAY | 2 (pelvis[1]; pelvis[13]) | `game/workshop/scripts/leg_rig_panel.gd:20-22; indexed_leg_rail.gd:691-694, 707-720; leg_rig_interlocks.gd:22` | already a hold (dead-man); OK for a 13 m drive | no | partly: you face the table and the cart drives away behind you | — | 2 |
| Leg rig | TO TABLE | LEG CART post (14.72, 1.05, 18.3) | hold-E key (jog) | Leg cart back onto the table | Leg cart: to the table · [Hold E] Use — Leg cart box: hold TO TABLE | 2 (pelvis[11]; pelvis[23]) | `game/workshop/scripts/leg_rig_panel.gd:22` | already a hold | no | yes: the cart comes toward you | separate key for the other direction | 1 |
| Leg rig | NEXT LEG | LEG CART post (14.72, 0.8, 18.3) | panel tap | Swaps which leg the rig serves (model switch; nothing moves) | Next leg: right · [E] Use — Leg cart box: tap NEXT LEG | 1 (pelvis[11]) | `game/workshop/scripts/leg_rig_panel.gd:23; indexed_leg_rail.gd:553-558, 590-606` | no motion to perform; could be implied by GRAB on the other hand, or by the lane the lever selects | no | nothing moves | abstract mode switch (proposal: fold into GRAB, refused under one-control rule) | 3 |
| Leg rig | Left tower RISE | box on the left bay tower, face toward the table (8.4, 1.15, 27.08) | hold-E key (jog) | Tower carriage stands the leg up (tilt 0→90°), lifts it 1.2 m and seats it in the hip, in one hold | Tower: rise · [Hold E] Use — Tower box: hold RISE — until it seats in the hip | 1 (pelvis[1]) | `game/workshop/scripts/leg_rig_panel.gd:24-32; indexed_leg_rail.gd:697-701, 716-718` | already a hold; the seat at the top is the payoff | tilt + lift + seat on one key (approved v2 'combined RISE') | yes (look up) | — | 1 |
| Leg rig | Left tower LOWER | box on the left bay tower (8.4, 0.9, 27.08) | hold-E key (jog) | Empty strongback down and flat (or un-seats a leg with no retention) | Tower: lower · [Hold E] Use — Tower box: hold LOWER | 1 (pelvis[11]) | `game/workshop/scripts/leg_rig_panel.gd:32; indexed_leg_rail.gd:702-704` | already a hold | no | yes | separate key for the other direction | 1 |
| Leg rig | Right tower RISE | box on the right bay tower, face toward the table (17.6, 1.15, 27.08) | hold-E key (jog) | Tower carriage stands the leg up (tilt 0→90°), lifts it 1.2 m and seats it in the hip, in one hold | Tower: rise · [Hold E] Use — Tower box: hold RISE — until it seats in the hip | 1 (pelvis[13]) | `game/workshop/scripts/leg_rig_panel.gd:24-32; indexed_leg_rail.gd:697-701, 716-718` | already a hold; the seat at the top is the payoff | tilt + lift + seat on one key (approved v2 'combined RISE') | yes (look up) | — | 1 |
| Leg rig | Right tower LOWER | box on the right bay tower (17.6, 0.9, 27.08) | hold-E key (jog) | Empty strongback down and flat (or un-seats a leg with no retention) | Tower: lower · [Hold E] Use — Tower box: hold LOWER | 1 (pelvis[23]) | `game/workshop/scripts/leg_rig_panel.gd:32; indexed_leg_rail.gd:702-704` | already a hold | no | yes | separate key for the other direction | 1 |
| Leg rig | Table lever | floor stick in an open gate by the sole (16.58, 1.18, 7.0) | **hold-E drag** | Transfer table: picks a notch (PARK / RIGHT HIP · BUILD / LEFT HIP); the table then drives there on release | Table lever · [Hold E] Use — Table lever: move it to the right end (LEFT HIP) / middle detent (RIGHT HIP · BUILD) | 2 (pelvis[1] to LEFT HIP; pelvis[11] back to BUILD (right side: the right hip notch IS the build notch, 0 drags)) | `game/workshop/scripts/leg_rig_panel.gd:77-111; indexed_leg_rail.gd:180-213 (drag), 232-258 (release → throw_lever)` | YES — one of only three true hold-and-move controls left | no | yes: rails and table in view | manual text 'right end (LEFT HIP)' reads backwards | 1 |
| Leg rig | Left walkway lever | short stick on the left gallery deck (riding it) (11.55, 2.4, 17.2) | **hold-E drag** | Left gallery deck: STOW / LOW / HIGH | Walkway lever · [Hold E] Use — Walkway lever: set it to STOW | 1 (pelvis[1] STOW) | `game/workshop/scripts/leg_rig_panel.gd:114-124, 142-153; indexed_leg_rail.gd:261-277` | YES (true drag) | no | yes: you ride the deck it moves | the only demo use is stowing before every TO BAY (proposal: rest at STOW) | 2 |
| Leg rig | Right walkway lever | short stick on the right gallery deck (riding it) (16.65, 2.4, 17.2) | **hold-E drag** | Right gallery deck: STOW / LOW / HIGH | Walkway lever · [Hold E] Use — Walkway lever: set it to STOW | 1 (pelvis[13] STOW) | `game/workshop/scripts/leg_rig_panel.gd:114-124, 142-153; indexed_leg_rail.gd:261-277` | YES (true drag) | no | yes: you ride the deck it moves | the only demo use is stowing before every TO BAY (proposal: rest at STOW) | 2 |
| Leg rig | LEG CLAMPS | post on the leg cart, outboard, 2.9 m toward the foot; rides the cart to the bay (12.0, 0.95, 11.6) | panel tap | Strongback clamp linkage, 5 phases: pins out, noses in, struts fold (RELEASE) / reverse (GRAB) | Leg clamps: release / grab · [E] Use — Leg clamps switch: tap RELEASE — after hip retention and both lock pins / tap GRAB — to extend the empty holder | 3 (pelvis[11] release + grab; pelvis[23] release) | `game/workshop/scripts/leg_rig_panel.gd:35-41, 139-141; indexed_leg_rail.gd:563-573, 586-589, 740-756` | could be a lever; the clamps are 4-7.5 m up at the dock so a remote switch is defensible | one tap runs a 5-phase linkage (approved v2) | partly: hidden behind the walkway stair from its face (checklist) | GRAB right after NEXT LEG (proposal) | 2 |
| Joint braces (leg) | Ankle brace handles ×4 (2 per leg) | 'BRACE' key on the lock link beside the ankle joint, outboard and inboard, both legs | tap on part | Telescopic transport brace across the ankle joint: slides from parked to engaged and locks | Left ankle brace · outboard handle: Engage brace / Stow brace · [E] Use — Left ankle brace · outboard handle: Engage brace — use the handle beside the joint | 4 (left_leg[3] ×2; right_leg[4] ×2) | `game/workshop/scripts/passive_joint_restraints.gd:35-40 (key), 107-113, 139-164` | yes: the brace telescopes along one axis — grab the handle and slide it home (perfect hold-E drag) | no | yes | 'outboard/inboard handle' (same class as fore/aft) | 4 |
| Joint braces (leg) | Knee brace handles ×4 (2 per leg) | 'BRACE' key on the lock link beside the knee joint, outboard and inboard, both legs | tap on part | Telescopic transport brace across the knee joint: slides from parked to engaged and locks | Left knee brace · outboard handle: Engage brace / Stow brace · [E] Use — Left knee brace · outboard handle: Engage brace — use the handle beside the joint | 4 (left_leg[9] ×2; right_leg[10] ×2) | `game/workshop/scripts/passive_joint_restraints.gd:35-40 (key), 107-113, 139-164` | yes: the brace telescopes along one axis — grab the handle and slide it home (perfect hold-E drag) | no | yes | 'outboard/inboard handle' (same class as fore/aft) | 4 |
| Joint braces (leg) | Beam flange brace handles ×4 (2 per leg) | 'BRACE' key on the lock link beside the beam joint, outboard and inboard, both legs | tap on part | Telescopic transport brace across the beam joint: slides from parked to engaged and locks | Left beam flange brace · outboard handle: Engage brace / Stow brace · [E] Use — Left beam flange brace · outboard handle: Engage brace — use the handle beside the joint | 4 (left_leg[11] ×2; right_leg[12] ×2) | `game/workshop/scripts/passive_joint_restraints.gd:35-40 (key), 107-113, 139-164` | yes: the brace telescopes along one axis — grab the handle and slide it home (perfect hold-E drag) | no | yes | 'outboard/inboard handle' (same class as fore/aft) | 4 |
| Hip rig (heavy module rig) | Left socket stand wheel | yellow handwheel on the left socket turnover stand (2.25, 1.1, 8.6) | tap on part | Turns the socket 180° from bowl-up to upright (4 s) | Socket stand: Turn upright / Turn bowl-up · [E] Use — Hip rig: Turn the socket stand upright | 1 (hip_socket_l[1]) | `game/workshop/scripts/hip_rig.gd:72-80, 170-173, 193-201, 250` | YES: it is drawn as a handwheel — turn it by hand | no | yes | 'bowl-up' | 4 |
| Hip rig (heavy module rig) | Right socket stand wheel | yellow handwheel on the right socket turnover stand (6.65, 1.1, 8.6) | tap on part | Turns the socket 180° from bowl-up to upright (4 s) | Socket stand: Turn upright / Turn bowl-up · [E] Use — Hip rig: Turn the socket stand upright | 1 (hip_socket_r[1]) | `game/workshop/scripts/hip_rig.gd:72-80, 170-173, 193-201, 250` | YES: it is drawn as a handwheel — turn it by hand | no | yes | 'bowl-up' | 4 |
| Hip rig (heavy module rig) | Keel slide lever | yellow lever 2.5 m south of the slide carriage (2.2, 0.9, 10.4) | tap on part | Keel slide carriage 1.3 m out / in; running in installs the keel in the hip | Keel slide: Pull out / Run in · [E] Use — Hip rig: Pull the keel slide out / Run the keel slide in | 2 (hip_keel[0] out; pelvis[38] in (seats the keel)) | `game/workshop/scripts/hip_rig.gd:67-70, 174, 202-211, 251-259, 273-285` | YES: a lever as a tap; drag the lever or push the slide | no | yes | 'keel slide' | 4 |
| Hip rig (heavy module rig) | Service couplings | yellow cube on the fitted part | tap on part | Couples the hip's service lines (state flag; the cube shrinks) | Service couplings: Couple / Uncouple · [E] Use — Hip rig: Couple the service couplings | 1 (pelvis[40]) | `game/workshop/scripts/hip_rig.gd:46-48, 135-140, 177-179, 221-223, 263` | yes: push the coupling home / turn its collar | no | yes | — | 3 |
| Hip rig (heavy module rig) | Cassette lower end | yellow cube on the fitted part | tap on part | Couples the hip's service lines (state flag; the cube shrinks) | Cassette lower end: Couple / Uncouple · [E] Use — Hip rig: Couple the cassette lower end | 1 (pelvis[47]) | `game/workshop/scripts/hip_rig.gd:46-48, 135-140, 177-179, 221-223, 263` | yes: push the coupling home / turn its collar | no | yes | 'cassette', 'tails' | 3 |
| Hip rig (heavy module rig) | Cassette upper tails | yellow cube on the fitted part | tap on part | Couples the hip's service lines (state flag; the cube shrinks) | Cassette upper tails: Couple / Uncouple · [E] Use — Hip rig: Couple the cassette upper tails | 1 (hip_lean[1]) | `game/workshop/scripts/hip_rig.gd:46-48, 135-140, 177-179, 221-223, 263` | yes: push the coupling home / turn its collar | no | yes | 'cassette', 'tails' | 3 |
| Hip rig (heavy module rig) | Cylinder jig neutral wheel | yellow handwheel at the west end of the jig bed (-0.85, 0.95, 18.95) | tap on part | Sets the jig to neutral so the index pins can drop | Cylinder jig: Set neutral / Release neutral · [E] Use — Hip rig: Set the jig to neutral | 1 (hip_cylinders_a page 7 (batch B: already neutral, 0)) | `game/workshop/scripts/hip_rig.gd:100, 175, 213-215, 261` | YES: a handwheel as a tap | no | yes | 'neutral' means nothing visible; possibly: the wheel has no visible effect on the cartridges | 4 |
| Hip rig (heavy module rig) | Cylinder jig clamp bar | yellow bar along the jig bed (0.6, 1.08, 18.95) | tap on part | Barrel clamps; they CLOSE BY THEMSELVES when a barrel is laid in | Cylinder jig: Open clamps / Close clamps · [E] Use — Hip rig: Open the jig clamps | 2 (hip_cylinders_a page 8; hip_cylinders_b page 8) | `game/workshop/scripts/hip_rig.gd:101, 116-120 (auto-close), 176, 216-219, 262` | yes: a clamp lever, closed by the player | the machine closes itself (no player action) | yes | — | 3 |
| Hip rig (heavy module rig) | Captive armour screws ×40 | screw heads on each fitted armour panel | tap on part | Each tap fills one washer + screw slot | Captive screw: Fasten · [E] Use — Hip rig: Fasten the captive screws | 40 (pelvis[51] 4; [52] 4; [53] 4; [54] 4; [55] 8; hip_lean[2] 8; pelvis[56] 4 (left dock); pelvis[58] 4 (right dock)) | `game/workshop/scripts/hip_rig.gd:146-165, 180-182, 224-228, 264-270` | a short hold-to-drive (screwdriver) would add feel without cutting the user's one-at-a-time decision | no | yes | 'captive'; user decision: one press per screw (checklist) | 3 |
| Hip rig (heavy module rig) | (galleries, stair, heavy-part rack, barrel rack, kit cart) | around the heavy module rig and cylinder jig | — | walk surfaces and storage |  | 0 | `game/workshop/scripts/hip_rig.gd:61-65, 82-86; part_storage.gd` | n/a | no | n/a | — | 0 |
| Module supports (heavy module rig + gantry hold) | Heavy module rig ↑ UP | HEAVY MODULE RIG panel west of the rig (-0.25, 1.2, 12.0) | panel tap | Rig height 0.45 m | Raise heavy module rig · [E] Use — (none in the demo) | 0 | `game/workshop/scripts/module_supports.gd:44-51, 311-331` | — | no | yes | dead in the demo | 2 |
| Module supports (heavy module rig + gantry hold) | Heavy module rig STOP | HEAVY MODULE RIG panel west of the rig (-0.25, 1.2, 12.0) | panel tap | halt | Stop rig · [E] Use — (none in the demo) | 0 | `game/workshop/scripts/module_supports.gd:44-51, 311-331` | — | no | yes | dead in the demo | 2 |
| Module supports (heavy module rig + gantry hold) | Heavy module rig ↓ DOWN | HEAVY MODULE RIG panel west of the rig (-0.25, 1.2, 12.0) | panel tap | Rig height 0.45 m | Lower heavy module rig · [E] Use — (none in the demo) | 0 | `game/workshop/scripts/module_supports.gd:44-51, 311-331` | — | no | yes | dead in the demo | 2 |
| Module supports (heavy module rig + gantry hold) | Heavy module rig INSERT | HEAVY MODULE RIG panel west of the rig (-0.25, 0.9, 12.0) | panel tap | cycles contact-insert sets (chest after the demo) | Heavy module rig: Fit chest contact inserts (now: hip assembly) · [E] Use — (none in the demo) | 0 | `game/workshop/scripts/module_supports.gd:44-51, 311-331` | — | no | yes | 'contact inserts'; dead in the demo | 2 |
| Module supports (heavy module rig + gantry hold) | Waist twist lock pin | yellow pin on the hip's yaw lock (3.25, 2.57, 12.3) | tap on part | Yaw lock pin in/out | Waist: Insert twist lock pin · [E] Use — (probably blank: no subject/label for lock:yaw) | 1 (pelvis[46]) | `game/workshop/scripts/module_supports.gd:52-54, 72-74, 283-292, 325-326` | yes: push the pin in by hand (short drag) | no | yes | — | 2 |
| Module supports (heavy module rig + gantry hold) | Waist tilt lock pin | yellow pin on the lean cradle (4.17, 2.9, 13.0) | tap on part | Lean lock pin in/out | Waist: Insert tilt lock pin · [E] Use — (probably blank) | 1 (hip_yaw[4]) | `game/workshop/scripts/module_supports.gd:72-74` | yes: push the pin | no | yes | — | 2 |
| Module supports (heavy module rig + gantry hold) | Gantry hold-down hook handles ×4 | handle levers under the gantry arms at the hip's rear corners, from the 8.4 m rear leaves (13.0, 9.0, 26.0) | tap on part | Per hook: pin out, lift 0.1 m, swing 90°, pin into keeper (one stroke) | Gantry: Close / Open / Resume / Stop hold-down hook · [E] Use — Gantry: Close the hold-down hooks | 4 (pelvis[0]) | `game/workshop/scripts/module_supports.gd:67-71, 293-310, 327-330, 344-362` | yes: the handle lever is drawn — throw it by hand | one tap = pin + lift + swing + pin | yes | — | 3 |
| Hip cylinder lock pins | Hip cylinder lock pins ×6 | yellow box on each mounted hip cylinder, at the hip in the gantry | tap on part | Locks the cylinder's neutral pin | Hip cylinder 1: Insert lock pin / Pull out lock pin · [E] Use — Hip cylinder 1: Insert lock pin | 6 (pelvis[8-10]; pelvis[20-22]) | `game/workshop/scripts/captive_controls.gd:32-40, 69-82` | yes: push the pin home | no | yes | checklist asks whether to set them at the jig instead | 3 |
| Gantry panels (accepted) | LOWER GANTRY OPEN / CLOSE | panel on the left apron's front guard at 8.4 m (reached by the left lift) (3.92, 8.4, 23.3) | panel tap | 8.4 m wings, fingers and rear leaves | Lower gantry · Open / Close · [E] Use — Lower gantry: Open / Close | 4 (pelvis[1] open + close; pelvis[13] open + close) | `game/workshop/scripts/workshop_access.gd:39-57` | accepted | no | yes (accepted design rule) | costs ~4-6 lift presses per seat page | 0 |
| Gantry panels (accepted) | UPPER GANTRY OPEN / CLOSE | panel at 20.6 m; the crane ride post has its own 'Upper gantry' cap (3.92, 20.6, 23.3) | panel tap | 20.6 m leaves | Upper gantry · Open / Close · [E] Use — Upper gantry: Open | 1 (pelvis[0] (usually via the ride post cap)) | `game/workshop/scripts/workshop_access.gd:39-57; crane_ride.gd:348-351` | accepted | no | yes | — | 0 |
| Mobile work platform | Operate | red button in the basket (6.3, 1.3, 19.3) | drive mode | Enters drive mode: W/S drive, A/D steer, held Space/C raise/lower the basket (scissor lift) | Operate / Stop operating · [E] Use — (none) | free (as needed: 7 hip aim points need it; est. 2-6 sessions) | `game/workshop/scripts/mobile_work_platform.gd:125-163; platform_drive_controls.gd:44-58` | already hands-on (held keys, continuous) | no | yes | — | 0 |
| Mobile work platform | CALL ↓ | key on the chassis (7.08, 0.87, 20.35) | panel tap | Lowers an abandoned raised basket | Call platform down · [E] Use — (none) | 0 | `game/workshop/scripts/mobile_work_platform.gd:96, 127-128, 152-157` | ok | no | yes | — | 0 |
| Lifts | Lift ↑ UP / ↓ DOWN / CALL | left lift (1.9, 0, 24.05) and right lift (19.6, 0, 31.0): car panel + landing calls; levels 0.15 / 8.4 / 20.6 | panel tap | Lift car between landings | Left lift · Up / Down / Call to this landing · [E] Use — (none) | free (est. 8-12: two up/down round trips per seat page to the LOWER GANTRY panel) | `game/workshop/scripts/work_access_lift.gd:231-243` | accepted | no | yes | trips exist only because the LOWER GANTRY panel is at 8.4 m | 0 |
| Work stands (fabrication benches) | Stand A-H TURN dial / TILT wheel | brass dial and wheel on each stand pod, parts-hall benches | mouse drag | Turns / tilts the stand's table and the build on it | Stand A turn · [Drag] Turn — (none) | free (optional, during bench interludes (pitch, roll, forefoot, junction box, adapter)) | `game/workshop/scripts/work_stands.gd:60-65, 75-93; desktop_input.gd:229-262` | YES: continuous left-mouse drag with the camera fixed (different scheme from hold E) | no | yes | — | 0 |
| Crane ride platform (list only) | Operate / Upper gantry / Magnets caps | caps on the hook platform's post | tap on part | Drive mode; upper gantry (performs workshop_access upper_open); magnets engage/release | Operate · Upper gantry · Open · Magnets · Engage / Release · [E] Use — crane ride steps | free (15 crane trips in the demo (≈3 cap presses each + driving)) | `game/workshop/scripts/crane_ride.gd:344-354` | accepted | the Upper gantry cap operates the gantry from the crane | yes | — | 0 |

## Reusable hands-on control code

### What exists

| Piece | Where | What it gives | State |
| --- | --- | --- | --- |
| Hold-E plumbing | `equipment_button.gd:19-26` (`set_hold_handler`), `targeting.gd:19-27` (`latch_control`), `desktop_input.gd:89-118, 217-223` | Any mesh becomes a hold control. `handler(true, delta)` runs every physics tick, `handler(false, 0)` on release. Reach and sight are checked once at the latch, then you may look away (e.g. at the machine). The prompt shows "Hold E", and the cue glow rests while it is held (`manual_control_guidance.gd:115`). | Solid. Tested by `held_control_test`. |
| Linear gate drag | `indexed_leg_rail.gd:180-213` (`_drag_travel`, `_drag_tick`), `232-268` (release snaps to the nearest notch, then the machine drives there) | The knob follows the point on its travel line nearest the aim ray, measured from the grab, so it works from any stand that sees the gate. A refused notch springs back and says why. | Works. Used only by the table lever and the 2 walkway levers. Lives inside the rail, not shared. |
| Hand-follow positional drag (v2 foot support, **deleted** 2026-12-21) | git `2ffd2b1:game/workshop/scripts/indexed_leg_rail.gd` ~200-270, 517 (`_hand`, `_aimed_pad`, `_support_param`, `pull_support`) | Hand point = camera + forward × grab distance. The goal is the nearest point on the mechanism's path polyline; the mechanism chases it at ≤ `SUPPORT_SPEED` (0.3 stroke/s) through guarded sweeps and stays where you let go. **The accepted feel.** | Recoverable. Needs only a path polyline per mechanism. |
| Guarded motion | `indexed_leg_rail.gd:671-687` (`_axis_tick`), `equipment_motion.gd`, `EquipmentRegistry.Motion.ahead/sweep`, `foot_jig.gd:412-420` | Every tick looks ahead along the real moving shapes. People, parts and structure pause the move, and it resumes when clear. Any drag goal can ride on it. | Solid, shared. |
| Jog to stop | `foot_jig.gd:229-235, 320-366`, `foot_carrier.gd:304-323`, `indexed_leg_rail.gd:162-170, 691-720` | Hold a key and the axis runs to the next stop; release stops it. | Works, but it is a dead-man switch, not a move. |
| Mouse-drag dials | `work_stands.gd:60-93`; `desktop_input.gd:229-262` (`input: "drag"`) | Continuous rotary control (turn and tilt) by left-mouse drag with the camera held still. | Works. A different scheme from hold E. |
| Objective ghost | `rig_target.gd` (`show_node`, `show_target`, `show_ready`), each machine's `objective_target()` | Ghost of the current objective's target, green on arrival. | Works on the foot jig, foot rig and leg rig; the hip rig has none. |
| Gate holds and refusals | per machine `action_effect` / `neutral_action`, `EquipmentRegistry.control_refusal` | A refusal shows on the control's own prompt; a filled gated slot holds the control. | Shared. |
| Input test kit | `tests/kit/rig_input_section.gd`, `leg_rig_input_test.gd` | Stand, aim, then E tap, E hold or E hold and move the aim through real `desktop_input`; reads back the prompt. | Use it for every new drag. It exists because of the bug below. |

### Gaps

- **No shared drag component.** The drag code lives in `indexed_leg_rail.gd`, so the foot jig, hip rig, braces and pins can't use it without copying.
- **No rotary hand-follow for E.** There is no "turn the crank by circling your aim", only the benches' mouse dials. Handwheels (socket stands, jig neutral) and the jig roll need one.
- **Held keys aren't moves.** Each jog runs to its next stop, and intermediate stops need a fresh press (PROP UP, TOE FWD).
- **Prompt verbs.** Every hold reads "Hold E Use"; the benches read "Drag Turn". The checklist already doubts that "Hold E Use" is discoverable.
- **No feedback.** No detent clunk or sound. v2's condition lamps were dropped in Revision 3 (only the foot jig's 2 switches have lamps).
- **Two schemes.** Rigs use hold E, benches use left-mouse drag.

### Known bugs and risks

1. **Revision 3.1 grip drags never worked** (`29d2251`, fixed by removal in `fbe672b`). `_drag_tick` cleared `drag={}`, then called `stroke_tailstock()`. `_ready_error()` still saw the stale `moving` flag (no `_sync_moving()` in between) and refused "Wait for the leg rig to stop.". The drag also started from the grip's centre, not the hand, so the direction depended on where you stood, and the prompt never showed the refusal. The tests passed because they called `stroke_*()` directly. **Lesson: every drag needs an input-level test (`rig_input_section`).**
2. v2's foot support at first had no glow and no Hold E prompt: its sight check aimed at its own pad. Only one pad dragged. Both fixed 2026-10-28.
3. `_drag_travel` returns null when the aim runs nearly along the gate (1 − b² < 0.02) or the gate is behind you. The knob freezes from those stands; the walkway lever is "easiest from the deck behind it".
4. Hidden extra presses: PROP UP (retracted → pin line → PREP) and TOE FWD (joined → BUILD → STOW) stop part-way. The manual row says "hold" once (`foot_jig.gd:332-339`).
5. After the latch, aim and reach are never rechecked (by design). You can turn to watch, but nothing tells you so, and walking away still drives the machine.
6. **Probably blank manual rows** for the waist pins: `module_supports` has no subject or label for `lock:yaw` / `lock:lean`, and `manual_objectives.gd:24-27` builds the row from them. Unverified in game.
7. The foot jig panel faces the jig, so you stand with your back to the machine. The LEG CLAMPS switch is hidden behind the walkway stair when seen from its face (checklist).
8. The cylinder jig clamps close by themselves when a barrel is laid in (`hip_rig.gd:116-120`): a machine acting on its own.
9. The release side of hold detection polls `Input.is_physical_key_pressed(KEY_E)` because GUI controls may eat the key-up (`desktop_input.gd:92`). It works, but it is a fallback path.

## Method and caveats

- **Manual:** merged in Python exactly as `workshop_content.gd::load_workshop` does. Pages come from `manual-chapters.json` for the chapters `left_foot_frame` … `right_leg_dock`.
- **Not in the chapters:** "Structural leg ready", "Supported construction recovery", "Reacquire support and recover" and the prepared right-foot pages.
- **Stops, notches and states** were read from the machines (e.g. lanes left 11.9 / right 14.1 = station 14.1; prop stops 0 / 1.49 / 1.74).
- **Optional moves are not counted:** walkway LOW/HIGH for reach, mobile platform driving, bench dials. No game was run.
- **Estimates:** lift presses (2 round trips to 8.4 m per seat page) and the cylinder jig's neutral in batch B (it stays neutral from batch A, so 0) are estimates.
- **Positions** come from `workshop-layout.json` and `hip-workshop.json`. Equipment is parented at the origin, so local = world.
