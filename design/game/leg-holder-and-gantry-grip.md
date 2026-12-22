# Leg holder and gantry grip (look demo)

2026-12-21 · Revision 3.3 · Part 2 built coarse (below); Part 1 built coarse to Revision 3.3 (2026-12-21: lifting pallet #2, the empty-pallet trip and the pallet rest; as-built notes under [Revision 3.3](#revision-33-the-right-foots-crane-lift)) · Look changes (horn ends, outer pad windows, galleries) **approved by the user 2026-12-21**

**Built (coarse), 2026-12-21: Part 2, the gantry grip** — PV-100 horns, arms, noses, hooks, handles and the +1.30 m hip approach; deviations in the [playtest checklist](robot-workshop-playtest-checklist.md#gantry-hip-grip--2026-12-21). Part 1 (the leg holder) is a separate implementation.

Two equipment redesigns that the [equipment clearance audit](equipment-clearance-2026-12-20.md)
(on main since 306821b) deferred:

- **P1 + P3: the leg holder.** It is one-sided (outer side only), so the second
  leg can dock beside the first. Armour goes on at the rig, as
  [the leg build design](../legs/build-design.md) decides (R1, R2, armour timing).
  The holder's kinematic faults are fixed in the same redesign. So are the
  rig-clearance review's findings: the empty return, reach at the lying leg, and
  over-broad deferrals.
- **P2: the gantry grip.** The hip's gantry bearing patches and jaws move to the
  open window at the socket housings' rear outer corners. The rear skirts stay as
  drawn.

Player text is out of scope. Control names are mechanism names, not labels.

**Where the numbers come from.** Clearances are coarse-box arithmetic, recomputed
for this revision with scripts in the session scratchpad (`holder/r2.py`,
`holder/p2b.py`, `holder/p2r2.py`). That is box inflation, as the clearance test
uses, plus an exact swept radius for the roll. Nothing was measured in the engine.
The routine tests named under each part must prove them.

## Revision 3.3 (the right foot's crane lift)

With FA-02's armour on, the prepared right foot has no four exposed rail tops for
the game's FA-01 magnets, and armour isn't cut. So the right foot is lifted by a
pallet again.

| Item | Decision |
| --- | --- |
| Lift | **Pallet #2 returns as the right foot's lifting pallet**, the same type as #1. The foot waits on it in its store, locks shut. The crane lifts pallet and foot by **four lift lugs on the pallet's side edges** with a four-leg spreader. The spreader's legs drop outside the foot, and nothing touches the foot. Rejected: a frame in the twist-lock bores (it would be trapped between the foot and pallet #1), and side clamps on the sole carriers (their faces aren't known to be exposed, and they would need new bores) |
| Pallet #1 | After T06 the foot rig holds empty pallet #1, so **one new crane trip, "Empty pallet"**, stows it on a **pallet rest** beside the right-foot store. The rest is the only new equipment: four low pads, no mechanism. The foot rig waits at the dispatch with its sole support bare at HANDOVER |
| Right-foot trip | Lands pallet #2 and the foot on the bare sole support. The capture shoots the back bolts (the locks are already shut). Gates: fork empty (T06) and sole support bare (empty-pallet trip delivered). From then on the right foot rides exactly as in 3.2. After the right leg leaves, pallet #2 stays on the fork |
| Unchanged from 3.2 | One machine for the foot rig and carrier. The dispatch at sole datum z 5.30, the fixed faceplate and telescoping arms, the arm parking move, and every clearance number |

**As built (2026-12-21, coarse).** The crane carries model records only, so pallet #1 is a model assembly (`sole_pallet`, supports `foot_rig_pallet` and `pallet_rest`) for its one trip alone; pallet #2 has no record and travels with the right foot (its plate, pins and lugs are the `right_foot` load's transport shapes). `scripts/sole_pallets.gd` derives the table below from the model and the saved `tailstock` (rows 0 and 2 differ only in progress; `validate()` refuses the rest), draws pallet #2 in the store and on the crane, shows pallet #1's body on the crane and its rest, and is both trips' spreader (`rig_adapter`, bar 2.1 m over the lug tops) and the rest's receiving station. `leg_cradle.gd` draws whichever pallet the foot rig or fork has, now with lift lugs. Deviations: the empty pallet is carried along the right foot's corridor reversed (a second lift point turns at the store's x, clear of the orientation balcony) and then 2.6 m across over the store; the stand and rest pads are 0.30 × 0.30 at x ±0.55, pallet z −2.0 and +0.4, and the stand's pad tops are 1.048 (the pallet top sits 2 mm under the sole datum); the rest joins the existing "Right foot rig" crane place; the back bolts are not animated (they follow the pallet's model location); a recovery of pallet #2 from the fork is refused. The empty-pallet page is the right leg's manual page 15, listed first in its construction chapter. Old saves are discarded (the model gains `sole_pallet`).

## Revision 3.2 (after the leg-side build)

The leg side of Revision 3.1 is built. This revision settles its open item R3.1-T
(the tailstock portal over the foot dispatch) and its deviations. The body below is
updated, and the implementer's edits are listed under
[Layout edits (Revision 3.2)](#layout-edits-revision-32).

| Item | Decision |
| --- | --- |
| **R3.1-T** portal over the foot dispatch | **Move the dispatch 1.70 m south; the portal stays.** The foot jig, its pit, kit table and panels, the foot rig's source and the sole datum go from z 7.00 to **5.30**. The jig-held foot then spans z 2.84–6.20, 0.60 short of the portal's south face (6.80). So the rolled foot, the right foot's crane set-down and the ankle cradle's set-down (z ≈ 4.9) all keep the 0.5 margin. The portal can't move instead: the sole plane (z 9.40) fixes it, and its carriage must sit behind the sole support's zone (z 7.6–9.25) |
| Fork stroke in the arms | When OPEN, the 3.1 quill reached z 5.70, so it would still hang over the moved foot. Now the **faceplate is fixed** at the carriage's north face (z 7.40–7.60), and **each arm telescopes**: a sleeve at z 7.60–8.60 and a slide whose tip is at 8.60 OPEN, 8.85 HOLD and 9.45 ENGAGED. Strokes, positions and interlocks are as in 3.1. Nothing reaches south of z 6.80 |
| Arm parking | Moves **1.45 m south** (cassette park z −6.3 → −7.75) to make room for the jig's roll head, now at z 1.25–1.75. The parked cassette ends at z 0.80 (0.45 from the head) and the bay at 1.05. The cassette's far end is 0.50 from the hangar wall |
| **One pallet** (implementer's deviation) | **Accepted and adopted.** In the game the foot rig and the foot carrier are one machine. So after T06 the foot rig keeps pallet #1, and the crane lands the prepared right foot on it at the dispatch (support at HANDOVER). The capture shuts the twist locks as at R01. The right foot then rides RAISE, TRAVEL, TURN, SEAT, S03-R and the withdrawal exactly like the left. After the right leg leaves, pallet #1 stays on the fork. Withdrawn: pallet #2, the carrier's separate 90° turn and its back bolts. Trade-off: the prepared right foot needs its own crane contacts (in the game, magnets on the FA-100 rail tops) *(3.3: superseded for the lift: pallet #2 returns as the right foot's lifting pallet)* |
| Other deviations | Accepted as built: portal legs \|x\| 1.60–1.84; turnover box at (11.6, 0, 8.6) facing −z; bogie box a 0.36 m post at lane + 2.82; stair from z 10.25; bogie rear cross member at trunnion + 0.6..0.9; inner foot-end gallery rail at knee height; crane boarding offset x 1.0; tailstock and headstock handles at hand height; no rig floor marks; a save mid-stroke keeps the last at-rest state |
| Clearance rows | After the layout edits every R3.1-T row passes. The right-foot crane trip clears the crosshead, carriage and portal legs by 0.60, the faceplate by 1.20 and the arm sleeves by 1.40 (above the 1.2 search range, so not reported). The rolled foot clears the portal legs by 0.60. The R3.1-T deferral and its 11 ratchet entries are deleted |
| To check (not R3.1-T) | The arm cassette's crane trip (parking → station, lift 4.8) crosses the portal, and its rig passes through the crosshead's height (top 6.4). This revision doesn't change that trip. If its sweep includes the rig, lift it to 7.0 |

## Revision 3.1 (gaps closed before implementation)

An agent applying Revision 3 found ten gaps. Each is closed in the body below, and
the body wins wherever it differs from the Revision 3 table. Nothing new is added:
only strokes, sizes and interlocks of mechanisms Revision 3 already has. The lying
axis stays **2.35** for this holder (2.70 is today's interim game).

| Gap | Resolution (body section) |
| --- | --- |
| **1** Leaves at STOW | Only **travel** needs the strongback-side gallery at STOW. Release, GRAB, index and the table lever don't. Both decks' leaves are cut back over the fold sweeps, **y 2.6–3.0 and 4.5–6.3**: the deck starts at y 2.6, and Revision 3's ends (2.9, 6.2) were 0.01–0.05 short of the deployed struts and the folding heads. The fold is guarded for a player at a cut. Front-centreline reach opposite a cut is 2.23 (States; Galleries; Controls) |
| **2** Empty GRAB | **Empty-holder rule:** with nothing carried, the clamps switch works at build with no head condition, and every holder move (table lever, travel, tower LOWER) needs release 5. With a leg, station release and GRAB need the heads gripping, roll 0, lowered. Chain: dock release → tower LOWER → travel home → lever → NEXT LEG → GRAB (Controls) |
| **3** Fork on the lugs | The fork **advances along the lane**; its arms never move in x. The lugs are **Ø 0.12 pins at \|x\| 0.80–1.05**, at axis height and the pallet's mid-thickness. Each arm has a slot open at its tip and a spring latch across the slot's mouth. Quill positions: OPEN, ENGAGED (+0.85) and HOLD (ENGAGED − 0.6) (Sole pallet) *(3.2: the stroke is in telescoping arm slides; the faceplate is fixed)* |
| **4** Lock controls | **No new controls.** Two lock shafts in the pallet turn its twist locks. The sole support turns them shut at the R01 HANDOVER capture. The fork's slot dogs turn them free in the tailstock's AWAY stroke. The sole support's back bolts draw in T05's first phase and shoot in T06's capture (Sole pallet; Controls) |
| **5** Pallet #1 before S10 | It rides the parked sole support from the start. The support parks **0.205 deeper**, so the pallet's highest point (the twist-lock heads) stays ≤ 0.10 and the roll sweep keeps its 0.13 margin. A **centre opening** in the pallet matches the sole support's, so the K01 core prop rises through both. After T06 it parks the same way (Sole pallet; foot edits) |
| **6** T06 timing | **After leg D02**, once the table has indexed the leg away and the station lane is empty. From D01 the fork holds pallet #1 at HOLD. T06 starts with a tailstock IN that returns the pallet to the seat pose, so RECOVER uses SEAT's envelope (Sole pallet; row edits) |
| **7** Headstock cadence | The headstock **grips once per leg (T01) and parks once (D01)**. The tailstock is IN from S03 to D01. So the heads are gripping at every roll-0 page in between, including the outer-plate releases A05 and A15 (Controls) |
| **8** Carrier in the portal | The same envelope as B5, which depends on the spindle. Parked high while the load enters and turns: everything stays below 4.81, under the carriage at 5.30. Lowered only once nothing of the carrier is above 1.0 m at z 6.3–7.6. In front of the carriage, \|x\| ≤ 0.80 at 1.0–5.0 m, with its upper parts at z 8.05–9.25 so that the 0.45 withdrawal stays in front. The carrier holds pallet #2 by its back bolts. After S03-R it draws them, lowers and withdraws (Sole pallet) *(3.2: one machine; the foot rig's envelope applies)* |
| **9** Lift location | The lift is in the **headstock pedestal** (idler cup) and the **tailstock's spindle carriage**, which also has the roll drive (Architecture) |
| **10** Pallet locating and locks | The seats are **10 mm pockets** on the pad outlines (+5 mm a side). The twist-lock heads, **60 × 120 × 32 mm** on Ø 60 necks, fit the modelled bores (65 × 125 slot, 30 mm neck, Ø 140 cavity to 70 mm). The foot needs no further features (Sole pallet) |

The build-step row edits are listed under
[Build-step row edits (Revision 3.1)](#build-step-row-edits-revision-31).

## Revision 3 (after re-review)

Re-review verdict: ready after fixes (`scratchpad/reviews/holder-grip-review.md`,
"Re-review (Revision 2)"). Where this table and the body below disagree, the body
has been updated to match. Recomputed numbers are in the table.

| Item | Change |
| --- | --- |
| **N1.1** PARK vs crane column `crane_column_25.3_19` | Table, galleries and gallery towers narrow to **lane ± 3.0** and end at **z 18.5** (deck z 12.0–18.1, towers z 12.0–12.4 and 17.7–18.1). At PARK the table spans x 19.0–25.0 and z ≤ 18.5. Clearance to the column base (x 24.9–25.7, z 18.6–19.4): 0.1 in z |
| **N1.2** bogie box inside the left gallery at the left-hip notch | Moves onto the table's hip-end edge at (lane + 2.6, 0, 18.3), so it indexes with the table. The operator sees the bogie along the lane. Clear of the right gallery tower (z ≤ 18.1). At PARK it sits at x 24.6, 0.3 in z from the column base |
| **N1.3** turnover box on the transfer stick (16.8, 0, 7.0) | Turnover box moves to the **left** of the foot end at **(11.6, 0, 6.6)**, beside the tailstock portal's left leg, looking down the leg. 5.2 m from the stick |
| **N1.4** tower bases over the bogie rails | Base plates offset outboard: the column sits on the base's inboard edge. Bases at lane ∓ (3.0..6.0): left x 5.9–8.9, right x 17.1–20.1, z 26.15–29.15, 0.05 m high, flush plate. They clear the rails (9.80 / 16.20) and side members by **0.75 / 0.85**. The right base clears the rope-exit post (z 29.45) by 0.30 and the right lift shaft (z ≥ 29.4) |
| **N2** tailstock vs foot rig | **The tailstock is a fixed straddle portal on the lane; the foot rig and carrier drive inside it** (plan and elevation below). It has no cross-track. Legs at lane ± (1.60..1.90), z 6.8–7.6, crosshead top 6.4. A spindle carriage runs in the legs: axis 2.35 (lowered), 3.60 (raised) or 5.60 (**parked high**, above the toe at roll 0, 4.81). The fork arms reach forward 1.85 m from the spindle (z 7.6–9.45) at \|x\| 0.95–1.15, over and beside the foot rig. **Envelope required of B5:** the foot rig within \|x\| ≤ 0.80 for z 7.6–9.25 at heights 1.0–5.0, and within \|x\| ≤ 1.45 below 1.0 m *(3.1: quill positions, lug pins and the full envelope are in the sole-pallet section)* |
| **N2** right-foot upending | **The foot carrier hop is kept.** The crane lands pallet #2 and the right foot on the foot carrier, as today. The carrier makes its 90° turn and presents the pallet's side lugs to the fork. The fork closes (S03-R), then the carrier withdraws. No upending frame. The crane trip and its receiver are unchanged *(3.2: superseded: one pallet, the right foot lands on pallet #1 on the foot rig)* |
| **N3** recovery of pallet #1 | **The tailstock never leaves the lane.** After the left leg leaves (tailstock away: twist locks off, axial withdrawal 0.6), the spindle carriage holds pallet #1 at the lowered axis. **T06 RECOVER:** the foot rig drives into the portal, locks the pallet's back, and the fork opens. New tailstock interlock: "open, empty leg", allowed only with the foot rig's sole support locked to the pallet. The right foot's carrier presentation is gated on the fork being empty *(3.1: T06 comes after leg D02 and starts with a tailstock IN; see gaps 3, 4 and 6)* |
| **N3** pallet location in saves | **Derived, not saved.** The location of pallet #1 and pallet #2 follows from the saved `tailstock` fork state plus milestones: foot T05, foot T06, and the right-foot trip's delivered and secured state. `validate()` rejects a combination outside the table below *(3.2: one pallet; see the derived table)* |
| **N4** forward horn vs PV-110 bowl and cap | **Shorter horn** (the reviewer's fallback 2). Horn front at **Y −0.47**, outside the cap (Y ±0.45) by 0.02, and **0.10** outside the R 0.53 bowl sphere at its inner front corner (1.35, −0.47, 9.57). Patch X ±1.66..±1.80, Y −0.47..−0.80 (0.046 m², 74 % of before). **Hook tension** (aft hooks at Y −0.80, lever 0.33 from the front edge): **1.42 W at Y_cg 0** (0.71 W per aft hook; rate each aft hook 1.0 W), 0.82 W at Y_cg −0.2, none for Y_cg ≤ −0.47. Front edge bearing 2.42 W at Y_cg 0 |
| Strongback-side leaves | Notched over both fold sweeps (y 1.3–2.9 and 4.6–6.2) on **both** decks, because each deck is the strongback side for one leg. Release and GRAB no longer need STOW. **Only travel** needs STOW, on the strongback side (index doesn't: the galleries move with the table) *(3.1: cuts at y 2.6–3.0 and 4.5–6.3; see gap 1)* |
| HIGH work edge | 0.10 toe board plus a 0.5 m low rail at the leaf edge. The 0.65 gap to the calf at roll 180 is wider than the 0.52 capsule |
| Cradle couple | Each cradle has an outrigger pad at x −2.70 (lever 1.0 m from the inboard wall at −1.70). The wall and pad forces are about 2.1 W per cradle pair, against about 5 W across the 0.40 m beam |
| User-facing | The save break (`SAVE_SHAPE` 3 → 4 discards every save; the discard notice exists in `workshop_save.gd`) and one change set to the accepted v2 rig (headstock, two gallery levers, RISE on the towers, station release and GRAB around every roll, foot support → tailstock fork, roll stops 0/180) are to be told to the user before shipping |

**Pallet location (derived; Revision 3.3):**

| Milestones and state | Pallet #1 | Pallet #2 (Revision 3.3) |
| --- | --- | --- |
| Before leg S03 | Foot rig, under the left foot | Right-foot store, under the foot |
| S03 done, T06 not done | Tailstock fork | Right-foot store |
| T06 done, empty-pallet trip not delivered | Foot rig, empty at the dispatch | Right-foot store |
| Empty-pallet trip delivered, right-foot trip not delivered | Pallet rest | Right-foot store |
| Right-foot trip delivered, S03-R not done | Pallet rest | Foot rig, under the right foot |
| S03-R done | Pallet rest | Tailstock fork, to the end |

**Tailstock portal (elevation, looking along +z; world, station lane x 14.1; Revision 3.2):**

```
 height
  6.4  ┌────────────── crosshead x 12.2–16.0 ──────────────┐
  5.6  │   carriage parked high (5.30–5.90)                │
  3.6  │   carriage raised (3.30–3.90)  ── fork arms ──►   │
  2.35 │   carriage lowered (2.05–2.65) ── fork arms ──► lug pins |x| 0.80–1.05
  1.0  │   foot rig ≤ ±0.80 above 1.0; ≤ ±1.45 below       │
  0    └ leg x 12.2–12.5                    leg x 15.7–16.0┘
        legs z 6.8–7.6; faceplate fixed z 7.40–7.60; arm sleeves z 7.60–8.60;
        slide tips z 9.45 ENGAGED, 8.85 HOLD, 8.60 OPEN; pallet back z 9.25 at the seat
        pose; jig-held foot z 2.84–6.20 (dispatch, sole datum z 5.30)
```

---

## Revision 2 (after independent review)

Review: `scratchpad/reviews/holder-grip-review.md`. Coordinator calls applied:

| Finding | Change |
| --- | --- |
| **H1** roll swept the strongback through the gallery | **The strongback stays in the bogie.** With both heads gripping, the clamps release (pins out, noses in, struts folded). The heads lift and roll the **bare leg**, its knee held by the braces. After lowering at roll 0, GRAB re-seats the strongback. The parked holder is ≥ 1.23 m outside the leg's roll sweep |
| **H2** trunnion through the LOW deck | Gone. The trunnion never moves at the station, and it sits under the deck (top 0.85, deck underside 1.30) |
| **H3** tailstock and foot rig on the same sole faces | **Sole-pallet hand-off.** Both feet ride a sole pallet. The tailstock's fork takes the pallet by its side lugs while the foot rig's sole support still carries it. Then the sole support unlocks and withdraws (T05) |
| **H4** outer plates vs the struts | The outer plates go on and come off **with the heads gripping and the clamps released** (struts folded out of the pull zone, 0.53 m clear). Then GRAB |
| **H5** no credible tilt drive or mast | **The bogie has no masts.** At the station and in travel the strongback lies in two snug cradles on the bogie. A **fixed tower at each bay stop** has a carriage with a slew drive. It takes the trunnion, then tilts and raises the leg. The torque path is stated |
| **H6** hip slide swept the noses | The hip approaches **1.30 m above its seat**, then descends vertically. The test samples the whole slide and the descent |
| **H7** layout | Plan view added. The table is X lane ± 3.2, Z 10.2–19.4. The heads are on fixed floor cross-tracks, not the table. The turnover box moves to the foot end beside the tailstock (which drives the roll). PARK keeps x 22 |
| **M1** galleries | End lift towers per side, a built-in stair at the foot end, an on-deck lever per side (STOW / LOW / HIGH), guard rails |
| **M2** reach | LOW deck raised to 1.50, leaves to 0.5 m from the thigh. Roll-0 front centre is 1.91, roll-180 rear 1.91 / 1.97 (over the routine 1.8, under 2.35). The mobile-platform fallback is withdrawn |
| **M3** margins | Struts, heads, retracted noses and handles are structure at ≥ 0.53 (0.50 handles). Contacts are only the noses inside their windows, the jaw fingers and posts, and the gantry bearing heads. The last two are declared rule changes under the ratchet |
| **M4** pitch couple | Horn and patch extended **forward under the socket cap** to Y −0.30 (hidden behind the outer plate). The aft-jaw tension falls from 2.1 W to 0.6 W at a centre of gravity at Y 0. Jaws become **pin-locked hooks on tension posts**. The crossbeam's gantry case is stated. No rearward horn extension |
| **M5** roll torque | Roll driven at the tailstock; the headstock is a lined idler cup. `braced` includes the ankle braces for lift and roll |
| **M6** code scope | Adds `build_stages.gd`, the right-foot pallet receiver, the turnover box move and separate leg and holder frames. The save break and the change to the accepted v2 rig are flagged |
| **M7** lamps and ghost | Redundant lamps dropped. The gallery deck gets a ghost |
| **M8** | Gone with H1 |
| **L1–L6** | Numbers recomputed. The arm starts at Y −0.85 (rings box 0.04, was 0.00). NEXT LEG has no mast stroke. Tight margins recorded. The nose seat is open to the front. References fixed. Head-end access checked |

---

## Coordinates and envelopes

- **Robot frame:** X right, Y forward, Z up. World = (13+X, 1.4+Z, 26−Y).
- **Leg-local game frame:**
  - x lateral, y along the leg from the sole, z toward the rear;
  - it maps to robot (X−hipX, Z, −Y);
  - the left leg's outer side is −x; the right leg mirrors x.
- **Hand:** `hand = −1` (left) or `+1` (right). Holder dimensions are for the left
  leg.
- **Leg boxes** (left leg, from `equipment_clearance_test.gd`):

| Box | x | y | z |
| --- | --- | --- | --- |
| Thigh armour | −1.15..+1.00 | 5.10..8.55 | ±1.00 |
| Hip ball | ±0.45 | 8.55..9.65 | ±0.45 |
| Calf with thrusters | ±1.00 | 1.00..5.10 | −0.65..+1.75 |
| Ankle guards | ±0.73 | 0..1.60 | −1.00..+0.90 |
| FA-02 foot shell | ±0.73 | 0..0.70 | −2.46..+0.90 |

**Classes** (audit rules, reasserted per M3):

| Class | Members | Requirement |
| --- | --- | --- |
| **Structure** | Strongback, struts, nose heads and retracted noses, trunnion, bogie, towers, galleries, gantry arm behind Y −1.50, jaw handles | 0.50 from load envelopes |
| **Contact** | Pickup noses (must also lie inside their declared pad window), tailstock fork and pallet, headstock cup, gantry bearing nose and head, jaw fingers and posts | ≥ 0 from armour |
| **Standing sole** | — | 0.15 to the floor |

Holder-vs-world rows (floor, table, galleries, bogie, towers) are new: review
finding 1 went unseen without them.

---

## Part 1: the one-sided leg holder (P1 + P3)

### Architecture

1. **Nothing inboard at the dock (R1).** Every holder member stays on the leg's
   outer side.
2. **No rear contacts.** At roll 180 the rear takes the cradle, the engines and the
   knee cylinders from above, and the calf rear is the thruster bay. The holder
   therefore grips only the **outer pads**, from a beam that runs outboard and low.
3. **The leg rolls on its own axis, gripped on that axis.** A tailstock fork holds
   the sole pallet; a headstock cup holds the hip ball. The holder does not roll.
   It releases and stays in the bogie, and the braces hold the knee (H1).
4. **Tilt and rise happen at fixed towers at the bay** (H5). The bogie only carries
   the strongback lying, in two cradles.

| Mechanism | Where | Does |
| --- | --- | --- |
| **Bogie** (U-frame, no masts) | Rails at lane ± 2.10 | Travel. Carries both strongbacks in snug open-top cradles |
| **Strongbacks L/R** | Outboard and low; one per hand | The active one grips. The other lies stowed in its cradles |
| **Struts and noses** (two per strongback) | Beam to the outer fork and shin pads | The grip. Captive shot pins lock the noses in the pad lugs. Release folds the struts down beside the beam |
| **Tailstock** (the old "foot support") | Foot end: a fixed straddle portal on the lane; the foot rig drives inside it (Revision 3) | A spindle carriage in the portal legs; a fork on a quill that advances along the lane onto the sole pallet's lug pins and latches (3.1). It drives the roll |
| **Headstock** | Head end, on a floor cross-track | A lined idler cup on the hip ball |
| **Turnover lift and roll** | Lift in the headstock pedestal (under the idler cup) and in the tailstock's spindle carriage, which also has the roll drive (3.1). Controls at the foot end | Lift 1.25 m, roll 0 ↔ 180 |
| **Bay towers L/R** | One per lane at the bay stop | Carriage with a slew drive: takes the trunnion, then tilts and raises |
| **Galleries L/R** | On the transfer table | STOW / LOW / HIGH, each worked by its own on-deck lever |
| **Transfer table** | Notches by leg x: left hip 11.9, build/right hip 14.1, park 22 | Carries the bogie at home and both galleries |

Two strongbacks on one symmetric bogie make NEXT LEG a pure hand switch: both
cradle sets are identical, so nothing moves (L2).

### Holder geometry (left hand, leg-local)

| Member | Bounds | Class |
| --- | --- | --- |
| Strongback `CradleBeam_L` | x −2.30..−1.90, y 1.20..6.30, z +1.45..+1.85 (torque box) | structure |
| Trunnion `CradleTrunnion_L` | x −2.60..−2.30, y 4.95..5.25, z 1.50..1.80; axis along x | structure |
| Struts (shin y 2.80, fork y 6.10) | Vertical in leg-local, at x −1.80 (Ø 0.24), from a pivot lug on the beam's inboard top edge (z 1.40) up to the head (z 0). Length 1.40 | structure |
| Heads | x −1.95..−1.68, ±0.15 about the station y, z ±0.15 | structure |
| Noses | x −1.68..−0.80. Shin: y 2.69..2.91, z ±0.14. Fork: y 5.98..6.22, z −0.17..+0.11 | contact |
| Retracted noses | Two-stage, collapsed into the head sleeve: x −2.24..−1.68 | structure |
| Folded struts | Lying along −y beside the beam's inboard face: x −1.92..−1.68, z 1.53..1.77. Shin y 1.40..2.80, fork y 4.70..6.10 | structure |
| Bogie | Side members x ±1.95..±2.25, from bay z −3.0 to +0.6 about the trunnion's z; one rear cross member; open at the foot end. **Cradles** at y 3.0–3.5 and 4.2–4.6, clear of both struts' fold zones | structure |

**Tilt pivot** (trunnion): y_p 5.10, z_p **+1.65**.

- `snapshot_pose`: root z = bz − y_p sin θ − z_p cos θ, which keeps the trunnion
  at the bay z.
- `bay_z` = 26 + 1.65 = **27.65**, so the standing leg lands at the dock z of 26.
- `home_z` stays 14.5: the lying leg (root z 9.4) and the foot station don't move.

**Rigid clearances to its own leg** (gripping, any lying or tilt state):

| Pair | Clearance |
| --- | --- |
| Beam ↔ thigh / calf / ankle guards / foot | 0.75 / 0.90 / 1.17 / 1.17 |
| Fork strut and head ↔ thigh | 0.53 |
| Shin strut and head ↔ calf | 0.68 |

**Released** (pins out, noses retracted, struts folded):

| Pair | Clearance |
| --- | --- |
| Folded struts ↔ leg | 0.53 (fork) / 0.68 (shin) |
| Retracted noses ↔ thigh / calf | 0.53 / 0.68 |
| Fold sweep ↔ leg (min) | 0.53 |

**Pull zone** of the outer plates LG-210-L / LG-410-L (x −1.0..−2.35, z ±1.0; a
1.2 m outward pull):

| Member | Clearance |
| --- | --- |
| Beam | 0.45 |
| Folded struts | **0.53** |
| Deployed struts | Inside the zone (−0.24): so the plates are worked with the clamps released (H4) |

**Knee axle** (S10, outboard aisle): the beam and trunnion sit 1.5 m below the
extraction line. Clear.

### What grips the leg

All contacts are structure; none touches armour.

1. **Outer fork pad** (x −0.80, Z 5.98–6.22) and **outer shin pad** (Z 2.69–2.91).
   - Each pad is a pickup lug: the existing face plus a Ø 0.10 transverse bore.
   - The nose is a seat **open toward the front** (L4). At roll 0 the lug's rear
     edge rests on the nose's lower lip, so the seat holds when the shin (S01) and
     fork (S09) land from above. Standing, the lug's lower face rests on the nose.
   - A captive spring shot pin snaps into the bore as the lug seats. The noses
     carry load only at roll 0, in travel, tilt and dock; never rolled (H1).
2. **Sole pallet** (H3), held by the tailstock fork through its two lug pins.
3. **Headstock cup**, lined (M5), on the ball's upper hemisphere and equator band
   (Z 9.00–9.65). That is clear of the collar LG-125 (Z 8.44–8.48), the ring zone
   (Z 8.77–8.85) and LG-250 (Z 8.24).

**Pad windows: outer side only.** LG-210-L/-R (a lower-edge notch on the thigh) and
LG-410-L/-R (mid-calf), plus the outer knee-guard check on LG-320. The inner plates
LG-215, LG-415 and LG-325 stay uncut. This answers the leg design's R1 with
option 1, and Q6.

### Sole pallet hand-off (H3; Revisions 3.1 and 3.2)

Two pallets of one type (3.3): #1 for the left foot, #2 as the right foot's lifting pallet. Each is a fabricated steel plate 1.6 × 3.5 × 0.15 m.

| Feature | Detail |
| --- | --- |
| Top: six seats | Each is a **10 mm pocket** following its sole pad's outline (+5 mm a side, 8 mm × 45° rim chamfer). The pad's flat underside bears on the pocket floor. The rim gathers ±13 mm and locates to ±5 mm |
| Top: twist locks | **Two per seat**, at the modelled bores on the pad's lateral centreline. Each has a hammer head **60 × 120 × 32 mm** on a **Ø 60 neck**, with its top edges chamfered 15 mm to match the bore's lead-in. Unlocked, the head's long axis is fore-aft and it passes the 65 × 125 slot with 2.5 mm a side, which makes it the fine locator. Seated, the head sits 33–65 mm above the seat face, inside the Ø 140 cavity (30–70 mm). **Locking** turns it 90° (its 134 mm diagonal clears the Ø 140 cavity) and draws it down 3 mm onto the cavity's ledge, for 27.5 mm of bearing each side. Unlocked, the pallet comes away normal to its face, so the pads lift straight out of their pockets |
| Lock shafts | Two: one for the outer three seats and one for the inner three, one each side of the centre opening. Each ends at its side edge as that side's lug pin and has a drive socket on the back face. A lock change is 180° of shaft (2:1 to the heads). Self-locking: a shaft holds the last state it was turned to |
| Centre opening | Matches the foot rig sole support's prop opening (B5 data), so the core prop rises through both (foot K01) |
| Side edges: lug pins | **Ø 0.12 at \|x\| 0.80–1.05**, at the ankle-axis height and the pallet's mid-thickness. The pin's end face has a groove for the fork's dog |
| Back | Bears on the foot rig's sole support. Two lock bores take its back bolts; the two drive sockets turn the lock shafts |
| Side edges: lift lugs (3.3) | Four eyes facing up, at \|x\| 0.80–0.95, 1.45 m fore and aft of the pallet's centre (0.65 m or more from the lug pins), tops 0.10 above the top face. A four-leg spreader (frame about 1.9 × 3.2 m, carried above the foot) pins into them; its legs pass 0.14 outside the foot's \|x\| 0.73 envelope |

The foot needs nothing beyond the modelled bores: the pockets locate on the pads'
outlines and the twist-lock heads on the slots. This closes the foot model's open
"pallet-compatible locating features".

**The tailstock fork (3.1; telescoping arms 3.2).** The arms never move in x
(\|x\| 0.95–1.15). The faceplate (\|x\| ≤ 1.15, axis ± 0.25, 0.20 m deep) is
fixed to the spindle at the carriage's north face, z 7.40–7.60. Each arm is a
sleeve (z 7.60–8.60) and a slide that telescopes 0.85 m along the lane, so nothing
reaches south of the portal (z 6.80).

| Slide position | Arm tips | Use |
| --- | --- | --- |
| **OPEN** | z 8.60 | Empty. The tips are 0.67 short of a presented pallet's pins, so the carriage can lower beside it |
| **ENGAGED** | 9.45 | On a pallet in the seat pose (back at z 9.25) |
| **HOLD** | 8.85 | ENGAGED − 0.6: holds the pallet off the sole after AWAY |

- Each arm's inner face has a **slot at the axis, open at the tip**: 0.13 high,
  0.12 deep (to \|x\| 1.07) and 0.20 long. As the arm advances, the slot swallows
  the pin, which stops 0.015 short of the slot's closed end.
- A **spring latch**, like the noses' shot pins, snaps across the slot's mouth in
  front of the pin. The pallet is then captive both ways along the lane.
- A **dog**, a blade along the lane in the slot's floor (\|x\| 1.07), slides
  into a groove in the pin's end face as the arm advances. A lock change turns the
  pin 180° (geared 2:1 to the heads' 90°), so the groove lies along the lane in
  both states and the arm slides on and off either way.
- The spindle carriage runs in the portal legs at z 6.8–7.6, spanning axis ± 0.30:
  2.05–2.65 lowered, 3.30–3.90 raised, 5.30–5.90 parked high (0.49 above the lying
  toe at 4.81). It is parked high exactly when the slides are OPEN.

| Tailstock stroke (one drag control) | What moves |
| --- | --- |
| **IN** | The carriage lowers to the axis. The slides go OPEN → ENGAGED, or HOLD → ENGAGED. The latches snap. If the twist locks are free, the dogs turn them shut |
| **AWAY** | The dogs turn the lug pins 180°, freeing the twist locks. The slides go ENGAGED → HOLD, pulling the pallet 0.6 off the sole on its latches |
| **OPEN** | The latches retract. The slides back off to OPEN, sliding off the pins and leaving the pallet on the foot rig. The carriage rises to parked high |

**Left foot:**

1. Pallet #1 starts on the foot rig's parked sole support, with the back bolts shot
   and the locks free. The sole support parks **0.205 m deeper** than before, so
   the pallet's highest point (the twist-lock heads, 55 mm above its top face) is
   ≤ 0.10 m. The roll sweep's low point (0.23) keeps its 0.13 m margin, and the
   core prop (K01) rises through the centre openings.
2. **S10 (R01):** RAISE lifts the sole support and pallet to HANDOVER. As the six
   pads seat, the sole support's two drives turn the lock shafts. The ghost turns
   green only once the twist locks are shut and drawn down.
3. T01–T04 run as today, with the spindle parked high. At T04 SEAT the lug pins
   are on the axis (2.35) and the pallet's back is at z 9.25.
4. Leg S01–S02: the shin lands and is bolted.
5. **Leg S03:** tailstock IN. The arms pass beside the sole support at \|x\| ≥ 0.95.
6. **Foot T05:** in WITHDRAW's first phase the back bolts draw. The sole support
   then withdraws 0.45 m and lowers below 1.0 m, and the rig leaves under the
   carriage. The pallet stays on the fork.

**Right foot (3.3):**

1. The prepared foot waits in its store on pallet #2, with the locks shut.
2. After T06 the new **empty-pallet crane trip** lifts pallet #1 off the foot rig
   by its lift lugs and sets it on the pallet rest beside the right-foot store. The
   foot rig waits at the dispatch with its sole support bare at HANDOVER and the
   jig's beams folded.
3. The **right-foot crane trip** lifts pallet #2 and the foot by the lift lugs and
   lands them on the sole support. Gates: fork empty, sole support bare. The
   capture shoots the back bolts.
4. RAISE, TRAVEL, TURN and SEAT as for the left foot, with the spindle parked
   high.
5. S01-R and S02-R.
6. **S03-R:** tailstock IN, then the foot rig withdraws as in T05.
7. After the right leg's D01 (AWAY), pallet #2 stays on the fork at HOLD.

**Between the legs:**

- **Leg D01** (tailstock AWAY): the twist locks are freed and the slides go to HOLD
  with pallet #1, 0.6 off the sole. Until D02, an IN puts the pallet back and
  re-locks it.
- **New foot step T06 RECOVER, after leg D02.** The table has indexed the leg to
  the left-hip lane, so the station lane in front of the portal is empty.
  - Tailstock IN returns the empty pallet to the seat pose. With no leg at the
    station, this is allowed.
  - The foot rig runs in under the carriage, raises its sole support and advances
    0.45 to the pallet's back. The capture shoots the back bolts.
  - Tailstock OPEN is then allowed ("open, empty leg": only with the back bolts
    shot).
  - The foot rig withdraws, lowers and returns to the dispatch with pallet #1 at
    HANDOVER. The empty-pallet trip then takes pallet #1 to its rest (3.3).
- The right-foot crane trip is gated on the fork being empty and the sole support bare.
- Pallet locations and lock states are derived from milestones and the slide
  position (table in Revision 3), not saved.

**Envelope inside the portal** (the foot rig, B5):

| Spindle carriage | Zone | Allowed |
| --- | --- | --- |
| Parked high (5.30–5.90) | Between the legs, \|x\| < 1.45 | Machine and load below **4.81** (the lying toe), including the 90° turn's sweep |
| Lowered (2.05–2.65) | z 6.8–7.6: under the carriage (3.2: nothing of the fork reaches further south) | Nothing above 1.0 m |
| Lowered | z 7.6–9.25: in front of the carriage, up to the pallet's back | \|x\| ≤ 0.80 at 1.0–5.0 m (the arms pass at 0.95–1.15) and \|x\| ≤ 1.45 below 1.0 m. At SEAT, everything above 1.0 m is at z 8.05–9.25, so the 0.45 withdrawal stays in this zone |

So the carriage lowers only after SEAT, and the foot rig leaves the
portal only after lowering its support below 1.0 m.

**Torque path for the roll (M5):** tailstock drive → faceplate → arm slides → lug pins
→ pallet → twist locks → sole pads → foot → ankle braces → shin → knee braces →
thigh → ball in the idler cup. The torque is small: the leg's centre of gravity is
within about 0.1 m of the axis.

**Required checks (not modelled yet):**

- The foot rig (B5) against the envelope above.
- The rig base's deeper pallet pocket (\|x\| ≤ 1.10 for the pins, 3.6 m long)
  against the rear clamps' fold and the toe carriage.

### Heights, against R2

| | R2 | Audit branch | Chosen |
| --- | --- | --- | --- |
| Lying axis | 2.35 | 2.70 | **2.35** (`lying_lift` 1.85) |
| Roll axis | 3.6 | 3.1 | **3.6** (lift 1.25) |
| Rear face at roll 180 | ≈ 5.2 | — | 4.60 thigh, 5.35 calf |

With no masts and an open bogie there is nothing under the calf, so 2.35 holds.

| Item | Height or clearance |
| --- | --- |
| Calf above the floor | 0.60 |
| Strongback | 0.50–0.90 |
| Trunnion | 0.55–0.85 |
| Folded struts | 0.58–0.82 |
| Empty holder: floor and table | 0.50 (fixes review finding 1) |

### States, motion and clearances

| State | What moves | Clearances (coarse) | Interlock notes |
| --- | --- | --- | --- |
| **Empty, awaiting the foot** | Active strongback deployed (release 0). Headstock parked on its cross-track. Tailstock carriage parked high, slides OPEN | Strongback 0.50 above the floor and table. The foot rig or carrier path along the lane is clear | |
| **Foot seat, S01–S03** | Foot on its pallet (T04); shin on the key and nose; bolts; tailstock IN on the lug pins (H3) | Contacts seated | T05 after S03 |
| **Lying build, roll 0** | — | Rigid table above. LOW galleries | |
| **Headstock grip** (T01, once per leg) | Cross-track in, cup closes. It stays gripping until D01 | Cup on the ball only | Build station, roll 0, lowered |
| **Release at the station** (before every lift, and for outer plates, H4) | Pins out → noses in → struts fold along the beam | ≥ 0.53 to the leg. Folded struts 0.53 out of the plate pull zone. The fold passes through the leaf cuts (y 2.6–3.0, 4.5–6.3) | Heads gripping, roll 0, lowered. Guarded: waits for a player at a leaf cut |
| **Lift 0 → 1.25** | Heads lift the bare leg | Thigh sides 0.50 from the leaf edges | Clamps at release ≥ 3, braced (ankle and knee) |
| **Roll 0 → 180** (and back) | Bare leg on the heads; the roll is driven at the tailstock | Exact sweep, leg lowest points: foot 1.03, calf 1.58, thigh 2.19. Parked strongback and folded struts ≥ 1.23. LOW leaves 0.66, LOW fixed deck 0.99. A player at the leaf edge is in the sweep (−0.32): guarded motion waits | Raised, both heads gripping, galleries not HIGH. Stops at 0 and 180 only |
| **Roll 180, raised** | — | Thigh rear 4.60, calf rear 5.35, toe 1.14. The rear is fully open | Galleries may go HIGH |
| **Lower, GRAB** | Roll back to 0; lower; GRAB unfolds the struts and extends the noses through the windows | As release, reversed | With a leg: heads gripping, roll 0, lowered. Guarded as release |
| **Heads park, tailstock away** (D01, once per leg) | Cup opens and cross-track out. AWAY frees the twist locks and takes the slides to HOLD with the pallet, 0.6 off the sole, until T06 | Pallet 0.60 from the sole | Clamps engaged (release 0) |
| **Index** | The table moves; the galleries ride on it | — | Heads parked (the headstock parked, the tailstock off the leg). With a leg: clamps engaged. Empty: release 5 |
| **Travel** | Lying | Holder ≥ 0.50 above the floor. The bogie passes the bay towers 0.35 inboard | Heads parked; the strongback-side gallery at STOW (its leaf would meet the struts). With a leg: clamps engaged. Empty: release 5 |
| **Tower takeover** at the bay | The trunnion drives into the tower carriage's fork (open toward −z); the carriage latches | — | Part of the tower's RISE stroke |
| **Tilt** (0 → 90°) | The tower carriage rises 0.70 → 5.30 and its slew drive turns the beam. The beam lifts straight out of the bogie cradles | Standing foot lowest 0.18 at 85° (needs 0.15). Beam lowest 0.50 at the start. Thigh to the new gantry arms 0.70, hip ball 0.74 | |
| **Rise and dock** (1.2) | Carriage to 6.50 | Holder top at world **7.70**, 0.50 under the 8.4 deck's underside | |
| **Release at the dock** | Pins, noses, fold | ≥ 0.53 to the docked leg | Full hip retention (as today) |
| **Empty return** | Tower lowers and tilts back; the beam drops into the bogie cradles; the carriage unlatches; travel home; lever to build | Folded holder ≥ 0.53 from the docked leg. The beam lands at 0.50 | Empty-holder rule: release 5. Fixes review finding 1 and P3 |
| **NEXT LEG** | Active-hand switch; then (playable pass 2) the empty GRAB below runs on the new hand in the same press | — | At build, empty, heads parked, release 5 |
| **GRAB, empty** (the new hand, before the right foot) | Struts unfold and noses extend, with no leg | Through the leaf cuts | At build, empty. Guarded as release. Started by NEXT LEG since pass 2; the clamps switch still works it |

**P3, item by item:**

| P3 finding | Fix |
| --- | --- |
| Standing foot on the bogie | The bogie isn't under the standing leg at the bay. The tower holds it. The U opens at the foot end anyway |
| Mast through a rolled leg | No masts. The holder stays down during the roll |
| Empty head lifted early | Release moves only the noses and struts |
| Empty head passed the docked calf | Folded holder ≥ 0.53 from the docked leg |

### Bay towers and the tilt torque path (H5)

**Tower, one per lane:**

- Box column 1.0 × 1.0 m, 7.4 m tall, on a 3.0 × 3.0 bolted base. Column at lane
  ∓ (3.0..4.0), z 27.15..28.15. Left tower world x 7.9–8.9, right 17.1–18.1.
- The top (7.4) is 0.8 under the 8.4 deck's underside.
- The carriage runs 0.70 → 6.50 on rollers. It carries a Ø 1.0 slew drive whose
  socket takes the trunnion; the fork opens toward −z and a latch closes it.

**Torque path:** slew drive → trunnion (splined, four shot pins) → beam (torque
box) → struts → noses → leg.

| Load | Size |
| --- | --- |
| Drive torque | ≤ W × 1.7 m (the largest horizontal distance from the trunnion axis to the leg's centre of gravity during the tilt, with the CG near knee height on the axis) |
| Tower base moment | About W × 3.5 m (lateral offset to the column centre) |
| At lying and in travel | The leg's weight acts 2.1 m inboard of the beam. The cradles carry it as a couple on their walls into the U-frame, which straddles the leg. There is no free pivot anywhere |

**Clear of:**

| Item | Clearance |
| --- | --- |
| Gantry feet (x 8.1–9.5 / 16.5–17.9, z ≥ 30.9) | 2.75 m |
| Right lift shaft and the rope-exit post (z ≥ 29.45) | 1.3 m |

**Required check:** posts under the left 8.4 m hip apron (x 8.2–10.0, z 27.35–30.1)
against the left tower's footprint.

### The second leg beside the first

| Item | Clearance |
| --- | --- |
| Right holder's nearest member ↔ docked left leg | **2.0 m**; nothing enters the 0.20 m gap at any tilt, rise or release phase |
| Right leg's bogie, inner side member (floor level, robot X −1.0) ↔ left sole (world 1.4) | 1.0 |
| Stowed left strongback (beam top 0.90) ↔ left sole | 0.50 |
| Stowed left strongback's folded struts (top 0.82) ↔ left sole | 0.58 |
| Bay towers | Each outboard of its own leg |

### Galleries and reach (M1, M2)

One gallery per side, each its own mechanism. It sits on the transfer table and
indexes with it.

| Part | Spec |
| --- | --- |
| Fixed deck | \|x\| 2.15–3.00 from the leg axis, z 12.0–18.1 (leg y 2.6–8.7) |
| Leaf | Inner leaf to \|x\| 1.65 (0.50 off the thigh face). **Both** decks' leaves are cut back to the fixed deck edge over the fold sweeps, **y 2.6–3.0 and 4.5–6.3**, because each deck is the strongback side for one leg. The deployed struts and the folding heads clear the cut ends by ≥ 0.05. The fold is guarded for a player at a cut (3.1) |
| Lift | Two towers per side at the deck's outer corners (z 12.0–12.4 and 17.7–18.1), outboard of the bogie strip |
| Stair | Fixed on the table at the foot end of each deck: x 2.45–3.00, rising +z from z 10.6 to the LOW deck at 12.0. Its top gate closes when the deck leaves LOW |
| Control | One lever on each deck (the deck you see is the deck you move), with a ghost of the deck at the target position (M7) |
| Rails | Guard rail on the outer edge and the ends; work edge open |

| Position | Deck | Leaf | Allowed |
| --- | --- | --- | --- |
| **STOW** | 1.50 | In | Always. Required only for travel, on the strongback side, where the leaf would meet the struts as the bogie runs along the lane. Release, GRAB and index don't need it (3.1) |
| **LOW** | 1.50 (eye 3.13) | Out | Roll 0 work, and during lift and roll |
| **HIGH** | 3.20 (eye 4.83) | Out | Only at roll 180, raised |

The deck underside (1.30) clears the strongback (0.90), trunnion (0.85) and folded
struts (0.82).

**Reach** (stance 0.25 inside the leaf edge, x 1.90; maximum 2.35, routine 1.8):

| State | Target | Distance |
| --- | --- | --- |
| Roll 0, LOW | Front face centreline (x 0, height 3.35) | **1.91** |
| Roll 0, LOW | Side at the axis | 1.08 |
| Roll 0, LOW, opposite a leaf cut (y 4.5–6.3, worst at its middle) | Front face centreline | **2.23** from the leaf beside the cut, 2.41 from the fixed deck. Within 2.35, over the routine 1.8 |
| Roll 180, HIGH | Thigh rear centre | **1.91** |
| Roll 180, HIGH | Calf rear top | **1.97** |

Low work at the ankle and lower calf is done from the floor (eye 1.63).

The mobile-platform fallback is withdrawn: the bogie keeps it beyond x 2.5, and it
can't reach the centre (review M2).

### Plan view of the station (world metres; X across, Z down the page; Revision 3.2)

```
z ≤ 1.05    arm parking (cassette park z −7.75; cassette ends z 0.80)
   1.25-1.75 foot jig roll head; jig sweep z 1.2–6.6; kit table x 11.25–12.25, z 2.2–5.4
   2.84-6.20 jig-held foot (sole datum z 5.30, foot rig source z 4.60); the foot rig runs north through the portal
   6.8-7.6  ▐TAILSTOCK PORTAL legs x 12.26–12.50 | 15.70–15.94 ▌ (faceplate z 7.40–7.60; arms to z 9.45)
   7.0      transfer stick (16.8, 7.0) unchanged
   8.6      [TURNOVER BOX (11.6), facing −z]
   9.25-9.4 pallet back / sole plane (lying leg root 9.4)   foot rig zone x 12.6–15.6, z ≤ 10.2
  10.2 ┌────────── TRANSFER TABLE  x 11.1 .. 17.1 (lane ± 3.0, at build) ──────────┐
  10.6 │ stair L (x 11.65–11.1)                         stair R (16.55–17.1)       │
  11.5 │    bogie U side members x 11.85–12.15 | 16.05–16.35  (z 11.5–15.1)        │
  12.0 │ gallery L x 11.1–11.95 (+leaf to 12.45)   gallery R 16.25–17.1 (+leaf 15.75)│
  ...  │    leg axis 14.1 lying; beams x 11.8–12.2 / 16.0–16.4                     │
  18.1 │ gallery ends, lift towers (z 17.7–18.1)                                   │
  18.3 │                                       [BOGIE BOX (16.7)] on the table     │
  18.5 └───────────────────────────────────────────────────────────────────────────┘
  19.6-20.6 ====HEADSTOCK cross-track x 14.1 ─────────► parked x 18.0
  18.5-32.4  corridor rails at lane ± 2.10 (x 9.80 / 14.0 left lane; 12.0 / 16.20 right)
  26.15-29.15 bay tower bases (flush): left x 5.9–8.9, right x 17.1–20.1; columns at their inboard edges
```

**At each notch:**

| Notch | Table x | Note |
| --- | --- | --- |
| Left hip (11.9) | 8.9–14.9 | Clear of the Heavy Module Bay boundary at 8.67 (0.23) |
| PARK (22) | 19.0–25.0, z ≤ 18.5 | Clears the crane column base (x 24.9–25.7, z 18.6–19.4) by 0.1 in z, the parked headstock (z ≥ 19.6) and the portal (z ≤ 7.6) |

The old turnover box at (19.5, 19.8) is removed. The new one is at the foot end,
facing the tailstock it drives and looking down the leg's length.

**Corridor:** z bound 30.6 → **32.4**. The lying leg at the bay reaches z 32.2,
clear of the gantry feet.

### Controls, interlocks and ghosts

| Control | Mechanism | Needs |
| --- | --- | --- |
| Transfer table lever | Table | On table, turnover lowered, heads parked. With a leg: clamps engaged, braced. Empty: release 5 |
| Bogie box `travel±` | Bogie | Hip notch, flat, heads parked, the strongback-side gallery at STOW. With a leg: clamps engaged, braced, `dock_ready` (+). Empty: release 5 |
| Bogie box `next_leg` | Hand switch, then the new hand's empty GRAB (pass 2) | At build, empty, heads parked, release 5 |
| Bay tower `rise±` (on each tower; moved from the bogie box) | Tower carriage and slew | At bay, lower gantry open. With a leg: hip secured, braced, clamps engaged. Empty (LOWER after the dock release): release 5 |
| Clamps switch | Active strongback | At the station with a leg: heads gripping, roll 0, lowered. At build, empty: no head condition (the empty GRAB that deploys the next hand). At the dock: full hip retention. Fold and unfold are guarded for a player at a leaf cut |
| Tailstock ("Foot clamp", E tap) | Tailstock | IN: a leg at build, turnover lowered, and a pallet in the seat pose (foot rig at SEAT) or held at HOLD; or, with no leg at the station, a pallet held at HOLD (returned for T06). AWAY ("Pull back"): clamps engaged and the leg built (structural ready; an unbuilt leg keeps its pallet) or no leg at the station; IN is refused with a carried leg away from the station. OPEN: no leg at the station, slides ENGAGED, the pallet's back bolted to the foot rig ("open, empty leg") |
| Headstock ("Hip clamp", E tap) | Headstock | Grip: carrying, at build, roll 0, lowered, spar fitted. Park: clamps engaged |
| Turnover box `lift±` | Lift | +: heads gripping, clamps released, braced including the ankle. −: roll 0 |
| Turnover box `roll±` | Roll | Raised, heads gripping, galleries not HIGH, braced |
| Gallery lever ("Walkway lever", per deck) | Gallery | HIGH only at roll 180, raised |

**Playable pass 1 (2026-12-22, user feedback).** Players see plain names: the
tailstock is the **foot clamp**, the headstock the **hip clamp**, a gallery a
**walkway**. The two clamps are E taps, not drags: a tap runs the one stroke
the state allows (tailstock IN; then AWAY, or OPEN where the pallet may leave;
headstock grip, then park), and its refusal shows on the clamp's prompt. AWAY
also needs a built leg at the station (the pallet holds the leg from S03 to D01).
The table stick and gallery levers stay hold-E drags; the knob follows the aim
along its gate.

**Playable pass 2 (2026-12-22): fewer presses.** The mechanism and layout are
unchanged. The foot rig's Next runs to the seat and Back to dispatch in one tap
(STOP halts either; Next or Back resumes). No page needs the rig parked at the
raise or travel stop. At the clamp page (T05) Back withdraws the sole support
off the pallet, then carries on home (Next still withdraws alone). T06 is one
Next (drop low, run in, bolt on at the seat) and one Back. NEXT LEG also runs
the new hand's empty GRAB when that hand's leg is on the holder; switching to a
docked leg's hand stays a plain switch. The seat page's "Hip clamp: open it"
shows only while the hip clamp is closed (after the optional rear work). Press
counts are in the [playtest checklist](robot-workshop-playtest-checklist.md#leg-rig-pass-2--step-cuts--2026-12-22).

**Heads gripping** means the headstock cup closed on the ball and the tailstock IN
on the pallet. **Heads parked** means the headstock on its cross-track and the
tailstock off the leg (HOLD or OPEN, or ENGAGED on a pallet with no leg at the
station).

**Empty-holder rule (3.1).** With nothing carried there is nothing for the heads to
grip. So at build the clamps switch has no head condition, and every holder move
(table lever, travel, tower LOWER) needs release 5. That keeps the folded holder's
clearances: ≥ 0.50 above the floor and ≥ 0.53 from the docked leg. The brace,
`dock_ready` and hip conditions apply only with a leg. After the left dock the
chain is:

1. Release 0 → 5 at the dock (hip retention).
2. Tower LOWER and tilt back; the beam drops into the cradles.
3. Travel home; lever to build.
4. NEXT LEG.
5. GRAB (empty) deploys the right strongback (since pass 2, NEXT LEG runs it).
6. Empty-pallet trip, then the right-foot trip (pallet #2) onto the foot rig; RAISE, TRAVEL, TURN,
   SEAT; then S01-R.

**Lamps dropped as implied (M7):**

- the gallery condition on `lift−` (roll 0 already forces not-HIGH);
- "clamps released" on roll (implied by raised).

**Glow:** tailstock, headstock and clamps switch. Box buttons, levers and gallery
levers don't glow.

**Ghosts:**

- **Existing:** table moves, travel, rise.
- **New:**
  - lift and roll: the bare leg at its target;
  - gallery: the deck outline at its target height;
  - heads: cue on the head, green when seated.

**Manual commands to add:**

- `headstock:grip/park`;
- `support:under` and `support:away` (the tailstock's IN and AWAY), plus a new
  `support:open`;
- `lift:up/down`, `roll:180/0` and `gallery_l/r:stow/low/high`;
- the station `clamps:release` / `clamps:grab` pair around every lift and every
  outer-plate page.

**Per roll cycle:** release, lift, roll, gallery (HIGH and back), roll, lower, GRAB.
Two cycles per leg. **The headstock grips once per leg, at T01, and parks once, at
D01. The tailstock is IN from S03 to D01** (3.1). So the heads are gripping at every
roll-0 page in between, including the outer-plate releases A05 and A15.

**Accepted design changed** (flag for the user): the playable leg rig v2, accepted
2026-10-28, loses its 90/270 roll stops and its mast, and gains:

- the headstock, galleries and bay towers;
- a station release before every roll;
- RISE moved to the towers.

### Code changes

| File | Change |
| --- | --- |
| `scripts/leg_cradle.gd` | Rewrite `geometry()`. **Remove:** spine, crossbars, yokes, fingers, bolster, low slides, mast, pivot bearing. **Add:** bogie side and rear members, wheels and cradles; `CradleBeam_<hand>`, `CradleTrunnion_<hand>`, `CradleStrut/Head/Nose_<station>` posed by release phase (pins, nose retract, fold); the stowed strongback of the other hand; `Tailstock*` (portal, spindle carriage, fork) and `Headstock*` (cross-track, cup) at fixed station positions; `Gallery_<side>` (deck, leaf, towers, stair) on the table's index; `BayTower_<lane>` with its carriage at the trunnion height. **3.2:** `TailstockFace` fixed at the carriage's north face; each arm a `TailstockArmSleeve_<side>` (structure, z 7.60–8.60) and a `TailstockArm_<side>` slide (contact) posed by the slide position; `TailstockQuill` deleted |
| `scripts/indexed_leg_rail.gd` | **Two frames:** `snapshot_pose()` returns `frame` (leg) and `holder_frame`. They are equal except at the station with release ≥ 3, where the holder stays at the lying pose and the leg follows lift and roll. Pivot (y_p, z_p) from `spec.holder.trunnion`. Roll about the leg axis only, stops [0, 180], no wrap. `_lift_max()` from `roll_axis_y` 3.6. **New saved fields:** `headstock`, `gallery_l`, `gallery_r`, and `tailstock` (`open` / `engaged` / `hold`, replacing `foot_support`; the carriage is parked high exactly when `open`). **`SAVE_SHAPE` 3 → 4:** every existing save becomes invalid and is deleted (tell the user). `validate()`: release > 0 while carrying only at the station with the heads gripping, or at the dock with hip retention; empty, release < 5 only at build; `tailstock` `hold` only after that leg's D01; roll ∈ {0..180}; HIGH only at roll 180. `request("next_leg")` needs release 5; nothing moves. `motion_error()`: excludes contacts only during their own contact stroke; sweeps the leg alone during lift and roll. `objective_target()`: new ghosts. Hand = `active_assembly` |
| `scripts/leg_rig_interlocks.gd` | `ACTIONS` and `BOXES` as above. New conditions: `heads_gripping`, `heads_parked`, `strongback_gallery_stow`, `galleries_not_high`, `holder_empty` (the empty-holder rule), `no_leg_at_station` and `pallet_bolted_to_foot_rig` (tailstock OPEN). `braced` includes the ankle braces for lift and roll |
| `scripts/leg_rig_panel.gd` | Turnover box at the foot end; tower RISE/LOWER boxes; headstock and tailstock drags; gallery levers on the decks |
| `scripts/build_stages.gd` | The fresh-rig check (L90) and the `pull_support` calls (L249, L366) use the tailstock fork and its pallet |
| Crane data (`right_foot` task) | **3.3:** the crane lifts pallet #2 and the prepared right foot by the pallet's four lift lugs (spreader) and lands them on the foot rig's bare sole support at the dispatch (gates: fork empty, empty-pallet trip delivered). New task `empty_pallet`: pallet #1 from the foot rig at the dispatch to the pallet rest. The receiver still derives from the foot rig's `source_pose`. The pallet-removal trip of Rev 2 stays deleted |
| Foot rig (`supported_fixture.gd` and B5 data) | The sole support carries pallet #1 from the start and parks 0.205 deeper. The R01 capture turns the lock shafts. T05 draws the back bolts, withdraws 0.45 and lowers before leaving. T06 RECOVER (after leg D02 and a tailstock IN) runs in, captures and bolts. Portal envelope per the sole-pallet section. **3.2:** the dispatch moves 1.70 m south (sole datum z 5.30); after T06 the rig waits at the dispatch at HANDOVER for the right foot |
| `tools/author_workshop_blockout.py` | `LYING_Y` 2.35. `rail`: `roll_axis_y` 3.6, `bay_z` 27.65, `gauge` 4.20, `corridor` X 9.5–16.5 and Z to 32.4, `table_bounds` x lane ± 3.0 / Z 10.2–18.5. New `holder` keys (trunnion, beam, struts, noses, fold, bogie, cradles, tailstock, headstock, pallet, galleries, towers); old keys deleted. Turnover box moved to (11.6, 0, 6.6); bogie box onto the table at (lane + 2.6, 0, 18.3); tower bases offset outboard. Regenerate the foot dispatch, the carrier receiver and the shin, fork and spar receivers at the new `LYING_Y` (−0.35). **3.2:** see [Layout edits (Revision 3.2)](#layout-edits-revision-32) |
| `assets/robot-content.json` | The queued right leg's home follows `LYING_Y` |

### Layout edits (Revision 3.2)

For the implementer, in `game/workshop/tools/author_workshop_blockout.py` unless
named otherwise. Regenerate the layout after the edits. A single constant
(`FOOT_DZ = -1.70`) applied to every z below is equivalent.

| Where | Variable | Now | Becomes |
| --- | --- | --- | --- |
| `foot_jig()` | `home` z | 6.3 | **4.60** |
| `foot_jig()` | `head.center` z | 3.2 | **1.50** (head z 1.25–1.75) |
| `foot_jig()` | `beams.z` | [3.45, 7.9] | **[1.75, 6.20]** |
| `foot_jig()` | `rear_jaws.z` | [6.0, 7.3] | **[4.30, 5.60]** |
| `foot_jig()` | `carriage.z_joined` | 5.35 | **3.65** |
| `foot_jig()` | `prop.z` | 7.0 | **5.30** |
| `foot_jig()` | `sweep.z` | [2.9, 8.3] | **[1.20, 6.60]** |
| `foot_jig()` | `panel` z | 5.6 | **3.90** |
| `foot_jig()` | `kit_table.center` z | 5.5 | **3.80** (table z 2.2–5.4) |
| `foot_jig()` | `pit.z` | [4.35, 8.95] | **[2.65, 7.25]** |
| `contract()` `foot_dispatch` | `sole_source` and the first two `sole_route` poses, z | 7 | **5.30** (the 9.4 poses stay) |
| Foot carrier (`carrier.update`) | `source_pose` z; `route[0]` and `route[1]` z | 6.3 | **4.60** (`route[2]` 8.7 and `route[3]` 10.2 stay) |
| Foot carrier | `durations` | [10, 5, 8] | **[10, 8.5, 8]**: the travel grows from 2.4 to 4.1 m at the same speed |
| Foot carrier | `panel` z | 7 | **5.30** |
| Top of file | `ARM_PARKING_Z` | −6.3 | **−7.75** (bay −8.45..1.05; the cassette, pedestals, pads and cassette crane trip follow) |
| `leg_holder_rail()` `tailstock` | `face_open` 6.75 and `quill` | quill slides the face | **Fixed face** at z 7.40–7.60. Arm sleeve z 7.60–8.60; slide tip 8.60 / 8.85 / 9.45 (OPEN / HOLD / ENGAGED). The saved `tail_quill` keeps its meaning as the slide position (0, 0.25, 0.85) |
| `scripts/leg_cradle.gd` `_tailstock()` | `TailstockFace`, `TailstockQuill`, `TailstockArm_<side>` | face and arms on the quill | Face fixed; `TailstockArmSleeve_<side>` added; arm slides posed by `tail_quill`; `TailstockQuill` deleted. `spindle_frame()` takes no quill offset |
| `tests/equipment_clearance_test.gd` | `_deferral()` | R3.1-T branch | **Deleted**. Rewrite `tests/equipment_clearance_deferred.json` without its 11 R3.1-T entries (`WRITE_CLEARANCE_RATCHET=1` after a clean run). Check the `expected` row counts: rows above 1.2 m aren't recorded |

Unchanged: the right-foot and ankle-cradle crane receivers (they derive from the
foot rig's `source_pose`), the turnover box (11.6, 0, 8.6), the transfer stick,
`RIGHT_ARM_STORE`, and the portal legs (1.60–1.84; they could return to 1.90 now
that the kit table has moved, but nothing needs it).

**Layout edits added by Revision 3.3** (same files):

| Where | Edit |
| --- | --- |
| Right-foot store (`FOOT_STORES`, store boxes) | The two sole masts become a **pallet stand**: four pads under pallet #2's underside at 1.05, so the sole datum stays at 1.20. Pallet #2 is a store object with the foot |
| New **pallet rest** | Four low pads (top 0.30) under a pallet at about (−9.6, 0, 12.3), aligned with the store. The pallet's lug pins clear the store's by 0.50. Only marks are nearby (Foot Bay, x −11.4) |
| Crane task `right_foot` | Payload: pallet #2 with the foot. `magnetic_points` / contacts → the four lift lugs (\|x\| 0.875, pallet centre ± 1.45, lug top). Rigging: a four-leg pallet spreader (`rig_adapter`). Receiver unchanged (`foot_carrier`, `source_pose`); it lands on the bare sole support and shoots the back bolts. Gate: `empty_pallet` delivered and fork empty |
| New crane task `empty_pallet` | Pallet #1 from the foot rig (`source_pose` with the pallet offset) to the pallet rest, by the same lugs and spreader. Gate: foot T06. In `crane.order`, insert it before `right_foot` |
| Foot rig | After T06 it releases pallet #1 to the crane (back bolts draw when the hook takes the load) and waits bare at HANDOVER; it receives pallet #2 by capture |
| Leg rig | `pallet_rids()` / pallet frames serve whichever pallet is on the fork. The derived location table above replaces the one-pallet table |

**Rows that should then pass** (`equipment_clearance_test`):

- every R3.1-T row: the right-foot crane trip against `TailstockCarriage`,
  `TailstockCrosshead` and `TailstockLeg` (0.60), `TailstockFace` (1.20) and
  `TailstockArm` (≥ 1.40); `TailstockQuill` is gone;
- "foot rolled 0–90° on the foot jig" against `TailstockLeg` (0.60).

Rows that change but must still pass: the foot carrier's path rows (a longer
travel through the portal: the foot clears the parked carriage by 0.85 and the
legs by 0.87), the foot rig's roll rows against the kit table (it moves with the
jig), and the arm parking against the jig head (0.45).

### Tests

| Test | Proves |
| --- | --- |
| `equipment_clearance_test` (routine) | **Removes** the P1 and P3 deferrals. **Asserts:** holder-vs-world rows (floor, table, galleries, towers, bogie) for loaded, released and empty states; noses inside their windows; struts, heads and folded struts as structure at 0.5; the fold sweep; the outer-plate pull sweep vs released struts; the bare-leg roll at every 15° vs parked holder and galleries; tilt, dock and release at the towers; second-leg rows. Remaining deferrals go under the ratchet |
| **`leg_rig_motion_test`** (new, routine) | `rail.motion_error` is empty for these chains: **empty return** (dock release 0 → 5, tower lower, tilt back, cradle landing, travel home, lever, next_leg, empty grab); **roll cycle** (heads grip once, then release, lift, roll 0 → 180 → 0, lower and grab twice, then heads park and tailstock away); **pallet** (tailstock in, away, index, in with no leg, open), with the foot rig as an envelope box; **travel and dock** |
| `leg_rig_controls_test` | Roll stops; every interlock above, including the empty-holder rule, the tailstock's three strokes and the guarded fold; release, GRAB and index refused for no gallery reason; tower RISE; NEXT LEG switches the hand; gallery positions; ghosts; capture and apply for the new fields |
| `save_roundtrip_test` | Shared schema with the new keys |
| Diagnostics, on the user's request | `stage_sequence_test` starts at `right_leg_build`, `right_leg_dock` and `chest` (the audit's evidence that the rig chain works); `aim_point_audit_test` for reach |

---

## Part 2: the gantry grip at the rear outer corners (P2)

### Bearing horns on PV-100 (M4 revised)

The crossbeam carries the patches. The housings sit *on* its saddles in
compression; gripping the housings would hang the torso on four bolts in tension.

| Item | Was | Revision 2 (robot) |
| --- | --- | --- |
| PV-100 | 2.70 long (X ±1.35), Y −0.80..−0.50, Z 9.57..9.83 | **3.60 long (X ±1.80).** Horns X ±1.35..±1.80, **Y −0.47..−0.80**, same Z, front 0.02 outside the cap and 0.10 outside the bowl sphere (Revision 3). The rear end face shows in the window (X 1.62–1.80) |
| Gantry patches (underside, Z 9.57) | (±0.65, −0.65), 0.24 × 0.26 | **X ±1.66..±1.80, Y −0.47..−0.80** (0.14 × 0.33 = 0.046 m², 74 % of before). World centres (11.27 / 14.73, 10.97, 26.64) |
| Hold-down faces (horn top, Z 9.83) | Bridge top X ±0.65 | **X ±1.70..±1.80 at Y −0.62 and −0.80** |
| Old patch areas | Gantry and rig | Heavy module rig pads only (unchanged) |

**Pitch couple** (M4). Take the centre of gravity of hip, legs and later torso at
Y_cg:

| Y_cg | Aft hooks (Y −0.80, lever 0.33 from the patch's front edge at −0.47) | Front edge bearing |
| --- | --- | --- |
| 0 | **1.42 W** tension (0.71 W per aft hook; rated 1.0 W each) | 2.42 W |
| −0.2 | 0.2 W | — |
| −0.47 to −0.80 | None | — |

The old patches (Y −0.52..−0.78) gave 2.1 W of tension at Y_cg 0; the Revision 2 forward horn (0.6 W) is withdrawn because it ran into the housing bowl wall in 3-D. The jaws stay a
rated primary path: see below.

**Crossbeam moment** (M4). Centre moment on the gantry ≈ (W_upper / 2) · 1.80 +
W_leg · 0.70, against (W_upper / 2) · 1.10 standing on the legs in service. **The
gantry is the crossbeam's design case.** The hip spec must say so. The horns are
0.47 m stubs past the pocket edges at X 1.33.

**Nothing else on the hip moves:**

| Item | Relationship to the horn |
| --- | --- |
| Lifting eyes (X ≤ 1.31) | Clear |
| Outer housing-bolt tool tube (X 1.25) | Horn starts at X 1.35 |
| Socket bowl at the horn's height (X ≤ 1.48) | Clear |
| Outer clevis root (Y 0, Z ≤ 9.2) | Horn front is at Y −0.47 |

**Required check (Astra frame run):** the housing crown under the cap, at X 1.64–1.80,
(widened, Revision 3) X 1.35–1.81, Y −0.45..−0.50, Z 9.41–9.83 must hold only horn material. The horn now stops at Y −0.47, outside the cap; the cap's rear-outer screw stays in the housing crown.

### Arms, bearing heads, jaws and handles

| Member | Robot bounds | World | Class |
| --- | --- | --- | --- |
| Bearing nose (pad top Z 9.57, Ø 0.06 locating dowel) | X ±1.66..±1.80, Y −0.47..−0.85, Z 9.41..9.57 | x 11.20–11.34 / 14.66–14.80, z 26.47–26.85 | contact |
| Bearing head (arm within 0.5 of the skirts) | X ±1.66..±2.10, Y −0.85..−1.50, Z 9.25..9.57 | z 26.85–27.50 | contact (declared rule change, ratchet) |
| Arm structure | X ±1.66..±2.10, Y −1.50..−4.80, Z 9.25..9.57 | x 10.90–11.34 / 14.66–15.10, y 10.65–10.97, z 27.50–30.80 | structure |
| Jaws (4): **pin-locked hooks on tension posts** | Posts at (±1.94, −0.62) and (±2.06, −0.80), each a tension rod anchored through the arm. **Closed:** the hook lies over the horn top (Z 9.83–9.93, tip at X 1.70) and a captive pin locks hook to post; rated for the pitch tension plus overturning. **Open:** the pin is withdrawn, the hook lifts 0.10 and swings 90° rearward | — | contact (declared rule change, ratchet) |
| Handles (4) | Levers under each arm at Y −1.55 / −1.75, X ±1.90, Z 9.00–9.25. One stroke per handle: pull the pin, swing the hook, drop the pin | z 27.55 / 27.75, y 10.40–10.65 | structure |

**Hook order and keepers (built 2026-12-21, after review):** open, a fore
hook's finger lies over its aft hook's at the lifted height (both posts on one
bracket), so on each side the **aft hook works only while its fore hook is
closed**, and the **fore hook opens only while its aft hook is open**. Close
fore then aft; open aft then fore. One hook moves at a time: a stopped stroke is
resumed at its own handle before any other moves. The captive pin drops 0.05 into
a **keeper**: a lug on the post under the closed finger root, and, open, a block
on the bracket behind the post (top at the lifted hook's underside, clear of
the closed boss). `gantry_grip_test` checks every pair of strokes per side.

**Operating the handles:** from the closed 8.4 m rear leaves at world
(11.1 / 14.9, 8.4, 28.0). Reach about 0.7 m; the levers are 0.3 m above a 1.70 m
player.

**Side effect:** the arms leave the rear upper central opening (world X 11.4–14.6).

### Clearances

**Neutral:**

| Member | Clearance to... |
| --- | --- |
| Nose | Rear side skirt 0.05 · outer plate 0.04 (any hinge angle) · socket rings box **0.01** (coarse; the real ring is 0.56) · cap 0.28 · thigh 0.86 · waist 0.83 · front guard 1.20 |
| Bearing head | Skirt 0.04 · rings box 0.04 (was 0.00) · outer plate 0.35 · thigh 0.70 |
| Arm structure | Rear side skirt 0.50 · hip body 0.50 · rings 0.69 · thigh 0.70 |
| Jaw posts (fore / aft) | Outer plate 0.08 / 0.26 · cap 0.13 / 0.31 |
| Fingers (closed) | Outer plate 0.06 · cap 0.11 · skirt 0.08 |
| Handles (structure) | Hip body 0.50 · thigh 0.50 · skirt 0.50 |
| Horn | Outer plate 0.04 · cap 0.02 |
| Tilting leg | Thigh ↔ arm 0.70 · ball ↔ arm 0.74 |

**Known-tight, so later ring, plate and cap model runs don't trip them silently
(L3):**

- nose ↔ rings box 0.01;
- nose ↔ outer plate 0.04;
- horn ↔ cap 0.02;
- head ↔ skirt 0.04.

**Articulation limits** (16° cone, coarse thigh). Worst case at −10° backward and
+12° splay:

| Member ↔ thigh | Clearance |
| --- | --- |
| Arm | 0.32 |
| Handles | 0.41 |
| Nose | 0.58 |
| Jaws | 0.68 |

### Delivery and release (H6)

1. The crane ride carries the hip rearward at datum **world 11.9**, 1.30 m above its
   seat, all jaws open.
   - Its lowest point, 11.19, passes 0.22 over the nose pads (10.97). The open hooks (top 11.43) point rearward at |X| ≥ 1.94, where no hip part arrives.
   - The parts whose final Y is ahead of −0.47 never reach the noses or jaws.
   - The clevises stop at Y 0.
2. It descends vertically 1.30 m. Only the horn comes down over the noses. The
   housing bowl passes 0.07 inboard of the nose.
3. The patch dowel bores take the nose dowels, so the seat holds. The rider
   releases.
4. Close four jaws from the rear leaves (pin-locked).
5. Detach the lifting adapters at 11.2 m.

**Release:** reattach, open the jaws, lift vertically 1.30, then slide out. The rear
skirts don't cover the handles, so "skirts off before hip undo" goes.

**Required re-plan:** the slide at 11.9 runs the hip top to about world 14.1, through
the open front wings. Check the 14.0 m level's fixed decks and the 11.2 m side
fingers (must be retracted). If it's short, +1.10 still works: the hip's lowest point then clears the nose pads by 0.02. The test samples the slide every 10 % plus the descent.

### Code and layout changes

| File | Change |
| --- | --- |
| `tools/author_workshop_blockout.py` | `gantry_arm_*`, `gantry_bearing_*` (nose and head), `gantry_jaw_*` (posts, hooks, pins, handle levers) at the positions above. Pelvis crane route: approach at hip datum y 11.9, then a vertical descent |
| `scripts/module_supports.gd` | `frames_at()`: jaw *i* = pin travel, lift 0.10, swing 90° rearward about its post, driven by `clamps[i]`. Count, rules and capture unchanged |
| `equipment_clearance_test` | Gantry members split into structure (arm behind Y −1.50, handles) at 0.5 against hip body, waist and rings, and contact (nose, head, jaw posts and fingers) at ≥ 0 against armour. P2 deferral removed. Pelvis slide sampled every 10 % plus the descent, with the receiver's arms, noses and jaws included. `hip_body` box unchanged (horns stop at \|X\| 1.80) |
| `gantry_layout_test`, `crane_gantry_test` | New positions; jaw open/close sweeps with the hip seated |

---

## Required edits to other documents (not made here)

### Leg and foot

**[design/legs/build-design.md](../legs/build-design.md):**

- R1 resolved (option 1); R2 adopted (2.35 / 3.6).
- Q6 (outer windows only); "Holder size", "Turnover" (bare leg on the ball and
  pallet; release first), "Rig galleries" (three positions, stairs, levers).
- Knee restraint: the braces hold the knee during every roll; ankle braces are part
  of `braced` for roll.
- Armour: the outer side plates' pages need heads gripping and the clamps released
  (H4).
- Dock: tilt and rise at the bay towers. Travel needs the heads parked and the
  strongback-side gallery at STOW (3.1: not every gallery, and not for index).
- Workshop changes list: masts out; towers, pallet and corridor added.

**[design/legs/build-steps.csv](../legs/build-steps.csv):**

- S01: key plus outer shin nose.
- S03: tailstock fork on the pallet lugs.
- S09: boss plus outer fork nose.
- T01–T04: add headstock grip, clamps release, lift, roll, gallery, and the
  reverse with GRAB.
- The outer-plate A rows (LG-210-L, LG-410-L) need the clamps released.
- D01: heads parked.
- NEXT LEG before GRAB.

**[design/legs/foot-and-ankle/build-design.md](../legs/foot-and-ankle/build-design.md)
and [its steps CSV](../legs/foot-and-ankle/build-steps.csv):**

- S10: the sole support carries pallet #1, and the pads lock into it.
- T04: seat height −0.35.
- T05: unlock from the pallet's back and withdraw, leaving the pallet on the
  tailstock.
- New T06 RECOVER after leg D02 (3.1).
- Q7 (3.3): the prepared right foot waits on pallet #2 and is craned by the pallet's lift lugs onto the foot rig at the dispatch, after the empty-pallet trip has stowed pallet #1 on its rest. It then rides to the tailstock like the left foot, and pallet #2 stays on the fork. The foot needs no crane contacts.
- Dispatch (3.2): the jig, pit and sole datum move 1.70 m south (sole datum z 5.30). The portal envelope's lowered-carriage zone is z 6.8–7.6.
- B5 must fit inside the tailstock portal (Revision 3 envelope).
- Model requirement: two twist-lock bores in each sole pad's underside (modelled
  in FA-02). 3.1: no further locating features needed.

**Knee and thigh model briefs:**

- Outer windows in LG-210-L/-R and LG-410-L/-R, framed like the existing dark
  recess slots on the LG-01 plates.
- Outer LG-320 rim check.
- No inner windows.
- The spar keeps the ball band Z 9.00–9.65 plain for the lined cup.

### Revision 3.1 edits

**[design/legs/build-design.md](../legs/build-design.md):**

- "Turnover": the headstock grips once per leg (T01) and parks at D01. The
  tailstock is IN from S03 to D01. The fork advances along the lane onto the
  pallet's lug pins.
- "Milestones": travel needs the heads parked, the strongback-side gallery at
  STOW and the clamps engaged. Index (D02) needs no gallery state.
- "Rig galleries": both leaves are cut back at y 2.6–3.0 and 4.5–6.3. STOW is
  needed only for travel.
- Holder notes: the empty-holder rule (empty GRAB at build; release 5 for every
  empty move).

**[design/legs/foot-and-ankle/build-design.md](../legs/foot-and-ankle/build-design.md):**

- "Foot rig: what the conversion must provide":
  - the sole support parks 0.205 m deeper, carrying pallet #1 from the start
    (highest point ≤ 0.10 m), and RAISE starts there;
  - the pallet paragraph takes this document's feature table: seat pockets,
    twist-lock heads, lock shafts, centre opening, lug pins, back bolts.
- Mechanism table:
  - SOLE SUPPORT: the HANDOVER capture shuts the twist locks;
  - TRAVEL / TURN / SEAT: T05 draws the back bolts, withdraws 0.45 m and lowers
    below 1.0 m before leaving;
  - RECOVER: "After leg D02 and a tailstock IN (pallet back in the seat pose)".
- "Tailstock portal envelope": replace it with the 3.1 envelope table (upper parts
  at z 8.05–9.25 at SEAT).
- "Roll sweep": the 0.13 m margin is now measured to pallet #1's twist-lock heads.
- The "Recovery" bullet and transfer step 7: after leg D02.
- Model requirements: replace "Pallet-compatible locating features beyond the
  bores are not defined yet" with "None needed: the pallet's seat pockets locate
  on the pads' outlines, and its twist-lock heads (60 × 120 mm) locate in the
  slots".
- CORE PROP row and the K01 note: through the centre openings of the parked sole
  support and pallet #1.

**[design/game/robot-workshop-plan.md](robot-workshop-plan.md), B5:** the deeper
park, T06 after leg D02, and the 3.1 envelope.

### Build-step row edits (Revision 3.1)

Edit the generators (`design/game/build-checks/gen_leg_steps.py` and
`gen_foot_steps.py`), then regenerate and run the matching `check_*_steps.py`.
None of this is done here. No hip rows change. Items 2, 7, 8, 9 and 10 change no
rows.

**Leg ([build-steps.csv](../legs/build-steps.csv)):**

| Row | Field | Edit |
| --- | --- | --- |
| S03 | notes | Replace the whole note with: "Tailstock IN: the spindle carriage lowers to the axis and the quill advances 0.85 m along the lane; the fork arms (\|x\| 0.95-1.15, beside the foot rig's sole support) take pallet #1's lug pins in their tip slots and the latches snap. Then the foot manual's T05 draws the sole support's back bolts and withdraws it, leaving the pallet on the tailstock. Right leg (S03-R): IN onto pallet #2's lug pins; the foot carrier draws its back bolts, withdraws, lowers its support and leaves." |
| D01 | notes | Replace "tailstock away: the twist locks release and the fork withdraws 0.6 m with pallet #1, holding it at the lowered axis until foot T06" with "tailstock AWAY: the fork's dogs turn the lug pins to free the twist locks and the quill withdraws 0.6 m with pallet #1, holding it at the lowered axis until foot T06 (after D02)" |
| D02 | notes | Replace the whole note with: "Table to the left-hip lane. Needs the heads parked and the clamps engaged." |
| D03 | notes | After "(lower gantry open)." insert: "Needs the strongback-side gallery (the leg's outer side) at STOW." |

**Foot ([build-steps.csv](../legs/foot-and-ankle/build-steps.csv)):**

| Row | Field | Edit |
| --- | --- | --- |
| K01 | notes | Replace "(and the flush-parked sole support)" with "(and the centre openings of the parked sole support and sole pallet #1)" |
| R01 | notes | Replace the whole note with: "SOLE SUPPORT (B5 sole cradle, parked in the rig base with pallet #1's highest point, its twist-lock heads, at most 0.10 m above the floor) jogs up on RAISE carrying the pallet to HANDOVER. It turns green with all six pads in the pallet's seat pockets (sole datum 0.55 m) and the twist locks shut: each seat's two heads enter that pad's underside slots, and the sole support turns the pallet's two lock shafts and the heads turn 90° and draw down." |
| T04 | notes | Replace "the pallet's side lugs sit on the axis at x +-0.85 for the tailstock fork" with "the pallet's lug pins (\|x\| 0.80-1.05) sit on the axis for the tailstock fork", and "closes the tailstock fork on the pallet lugs (leg:S03)" with "brings the tailstock IN onto the lug pins (leg:S03)" |
| T05 | notes | Replace the whole note with: "WITHDRAW: the sole support draws its back bolts from pallet #1, withdraws (B5 0..1 stroke, 0.45 m in 2 s) and lowers below 1.0 m, leaving the pallet on the tailstock fork; then the rig returns home under the portal carriage. Needs the leg's shin bolts in (leg:S02) and the tailstock IN on the lug pins (leg:S03)." |
| T06 | prereq_steps | `T05;leg:D01` → `T05;leg:D02` |
| T06 | notes | Replace the whole note with: "RECOVER pallet #1 once the left leg has left the station (leg:D02; since leg:D01 the tailstock has held the pallet 0.6 m off the old sole plane). Tailstock IN first returns the pallet to the seat pose (allowed with no leg at the station). The foot rig runs in under the portal carriage, raises its sole support and advances 0.45 m to the pallet's back; the capture shoots the back bolts. Tailstock OPEN (only while the back bolts are shot) retracts the latches and backs the fork off. The rig withdraws, lowers, returns and parks the pallet as before S10 (highest point at most 0.10 m). The right foot's carrier presentation needs this: fork empty." |

### Build-step row edits (Revision 3.2)

Same generators. No foot rows change apart from T06, and no hip rows change.

| Manual | Row | Field | Edit |
| --- | --- | --- | --- |
| Leg | S03 | notes | Replace "the quill advances 0.85 m along the lane" with "the arm slides advance 0.85 m along the lane", and "Right leg (S03-R): IN onto pallet #2's lug pins; the foot carrier draws its back bolts, withdraws, lowers its support and leaves." with "Right leg (S03-R): the same on pallet #1 under the right foot; the foot rig then withdraws as in foot T05." |
| Leg | D01 | notes | Replace "the quill withdraws 0.6 m with pallet #1, holding it at the lowered axis until foot T06 (after D02)" with "the arm slides withdraw 0.6 m with pallet #1, holding it at the lowered axis until foot T06 (after D02; after the right leg's D01 it stays)" |
| Foot | T06 | notes | Replace "The rig withdraws, lowers, returns and parks the pallet as before S10 (highest point at most 0.10 m). The right foot's carrier presentation needs this: fork empty." with "The rig withdraws, lowers and returns to the dispatch with pallet #1 at HANDOVER: the right foot's crane trip lands on it there and needs this (fork empty)." |

### Build-step row edits (Revision 3.3)

These replace the 3.2 S03 and T06 edits where they differ. No hip rows change.

| Manual | Row | Field | Edit |
| --- | --- | --- | --- |
| Leg | S03 | notes | Right-leg sentence: "Right leg (S03-R): the same on pallet #2 under the right foot; the foot rig then withdraws as in foot T05." |
| Leg | D01 | notes | Replace "(after D02; after the right leg's D01 it stays)" with "(after D02; after the right leg's D01, pallet #2 stays there)" |
| Foot | T06 | notes | Replace the 3.2 ending with: "The rig withdraws, lowers and returns to the dispatch with pallet #1 at HANDOVER. The crane's empty-pallet trip then sets pallet #1 on the rest beside the right-foot store, leaving the sole support bare for the right foot's trip on pallet #2 (which needs this and the fork empty)." |

The two crane trips are crane tasks, not manual rows. If the manual shows crane
trips as pages, add an "Empty pallet" page before the right foot's.

### Hip and gantry

**[design/torso/hip-components.csv](../torso/hip-components.csv):** PV-100 →
"Rear crossbeam with gantry horns"; status date.

**[design/torso/pelvis-and-waist.md](../torso/pelvis-and-waist.md), "Bridge,
socket housings and gantry contacts":**

- Crossbeam 3.60 with horns X ±1.35..±1.80, Y −0.47..−0.80.
- Patches X ±1.66..±1.80, Y −0.47..−0.80, Z 9.57; world (11.27 / 14.73, 10.97,
  26.64).
- Jaw faces on the horn tops (Z 9.83; Y −0.62 / −0.80), pin-locked.
- The pitch couple and the gantry as the crossbeam's design case.
- New rule: "gantry contacts only at |X| 1.66–2.10, Y ≤ −0.47, Z 9.25–10.05;
  inboard of |X| 1.66 only the heavy module rig's pads".
- Post coordinates, stances, and the pelvis crane approach.

**[design/torso/hip-build-design.md](../torso/hip-build-design.md):**

- M5 row and "Clamp envelope" paragraph: the new rule.
- Delete "Skirts over the jaw handles".
- Spatial check 2: horn and jaw zone with PV-520/521, plus the slide and descent.
- Spatial check 7: 11.2 m fingers retracted for the descent and their tips at
  Y ≥ −0.45.
- Add a check for the housing crown under the cap.

**Astra brief 11a, hip frame** (the coordinator's queue,
`scratchpad/astra-queue/11a-hip-frame.md` and its `astra-queue-src` copy; not in
the repo):

- Frame: crossbeam 3.60 with horns.
- Clamp-envelope bullet: the new patches, jaw faces and rule.
- Run checks: the horn zone (X 1.62–1.80, Y −0.47..−0.90, Z 9.41–10.05, including
  the housing crown under the cap) and the arm path empty of non-horn material.
- Evidence: a horn, nose and jaw diagram.

**Astra brief 14, hip rear armour:**

- PV-520: only the rig's pads under the crossbeam centre.
- PV-521: drop "and the jaw handles".
- Clamp-zone and service bullets updated.

**[design/game/final-assembly-plan.md](final-assembly-plan.md):**

- Gantry support section: arms, heads, jaws, handles, stances.
- Hip delivery route: +1.30 approach and descent.
- Leg routes: bay z 27.65, towers, holder top 7.70, empty return.

### Workshop records

**[design/game/equipment-clearance-2026-12-20.md](equipment-clearance-2026-12-20.md):**
P1–P3 point here.

**[design/game/robot-workshop-plan.md](robot-workshop-plan.md):** B5 (the foot rig
carries the pallet; T06). See also the Revision 3.1 edits.

---

## Remaining risks

- **Tight coarse margins:** nose ↔ rings box 0.01, nose ↔ outer plate 0.04, horn ↔
  cap 0.02, head ↔ skirt 0.04. A model run that grows any of them fails the ratchet.
- **Unchecked interfaces:**
  - the housing crown under the cap against the horn's forward part;
  - B5's sole support against the portal envelope, and the
    rig base's deeper pallet pocket against the rear clamps' fold (not modelled);
  - the left tower against any hip-apron posts.
- **Pelvis approach at +1.30** against the 14.0 m level and the 11.2 m fingers is not
  yet checked.
- **Structural ratings** (jaw pins, tension posts, tower, slew drive, crossbeam) are
  load paths and envelopes only. Engineering is open, as the plan already says.
- **Player load:** the per-roll cycle grows by two clamp taps and the
  three-position galleries. Playtest pacing.
- **Saves:** `SAVE_SHAPE` 3 → 4 discards every save (no-migration rule). The user
  should be told before it ships.
- **3.2:**
  - the arm cassette's crane trip crosses the portal with its rig at the crosshead's height (check, then lift it to 7.0 if needed);
  - the moved arm parking leaves the cassette 0.50 m from the hangar wall;
  - (3.3) the pallet spreader's legs pass 0.14 m outside the foot's coarse width; a model run that widens the armoured foot past \|x\| 0.80 needs the lift lugs moved out. The empty-pallet trip adds one crane trip to the right leg's start.

## Look changes for the user (to show as renders later)

1. **Horn ends visible in gunmetal**, 0.18 m wide (X 1.62–1.80), in the rear window
   between the PV-521 ochre corner and PV-510. The gantry nose sits under them while
   on the gantry. PV-100 now ends at X ±1.80, inside the 3.60 m armour width; the
   forward horn is hidden behind the outer plate.
2. **Outer pad windows, open, no flap,** framed like the existing dark recess slots:
   - LG-210-L/-R: a lower-edge notch at Z 5.98–6.22;
   - LG-410-L/-R: mid-calf at Z 2.69–2.91;
   - possibly an outer notch on LG-320.
3. **Inner plates LG-215, LG-415 and LG-325 stay uncut.** This removes a planned
   change.
4. No change to the skirts, the sole, or the ball (its plain band is internal).
