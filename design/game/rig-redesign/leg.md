# Leg rig: controls and look (phase 2 design)

2026-12-23 · Leg rig designer · Research only: nothing in the repo is changed, built, run or approved.

**Built 2026-12-23 (controls, step 3):** ①–⑦ as kit handles (`scripts/leg_rig_panel.gd`), NEXT LEG cut, turnover and hip clamp parked, heavy module rig UP/STOP/DOWN hidden and its panel gone until INSERT (B9), walkways resting at STOW (B7), `lowered` tailstock state, clevis lugs under the struts (leg rig floating pieces 0), stairs kept at 41° (B14). ⑧ the 12 braces as grab slides on their shoes (snap home over the last 5 cm). The handles are the rig-kit models since 2026-12-23 ([checklist](../robot-workshop-playtest-checklist.md#handle-kit-models--2026-12-23)). **Holding equipment look built 2026-12-23** (see [as built](#holding-equipment-as-built-2026-12-23)): strongbacks, bay towers, hip clamp and braces. **Station look built 2026-12-23** (see [as built](#station-as-built-2026-12-23)): foot clamp, table, walkways, leg cart and the brackets their levers stand on. **Not built yet:** the Astra heroes. Deviations and strings: [checklist](../robot-workshop-playtest-checklist.md#leg-rig-hand-controls--2026-12-23).
Plan view: [sketch.svg](sketch.svg) (to scale; the numbers match the controls table).
Follows `language/language.md` (binding), `controls/controls.md` and `visual/floating.json`.

**Lever ② replaced (2026-12-24):** the Foot clamp lift is a hand chain down the portal's left leg
([controls.md](controls.md#accepted-controls) owns it). It drives the crosshead's line shaft, so
the gearmotor, the lever's shelf and its conduits are gone. The tables below still say lever.

**Turnover and hip clamp built (2026-12-24):** a hand wheel, that chain and a roll ring work
them ([turnover](../../legs/turnover.md)). The tables below still say parked.

## Conclusion

- **Every mechanism stays** as holder Revision 3.3 describes it. The rig loses all its buttons: 12 box keys, 2 tap grips and 12 BRACE keys become 10 handles plus 12 brace slides. Each sits on or beside the part it moves.
- **Presses in the demo: 34 → 36.** Taps go from 10 to 0, and hands-on presses from 4 to 36. The count rises by 2 because the carriage drop that the foot clamp tap hid now has its own lever (+3), while NEXT LEG goes (−1).
- **v2's foot-support feel comes back on the foot clamp.** Grab the black handle on the fork arm and push the fork onto the pallet. It follows your hand at today's 0.3 m/s, clicks at HOLD and latches at the end, as v2's support did. The carriage's 3.25 m drop goes on a jog lever beside it on the portal leg.
- **The braces become slides.** Grab the handle on the brace and slide it along the joint until its pin snaps home.
- **NEXT LEG goes.** Each strongback gets its own clamp control, and GRABbing with the right one makes the right leg active.
- **The look matches the gantry and the mobile platform.** Structure is slate and stands on base plates. The parts a handle moves are yellow, every grip and every robot pad is black, rails are ochre, and each mechanism has one green/red lamp. All of today's floating defects go: 8 floating pieces, 3 floating clusters, and 4 signs and grips with no mount. The estimate is about 95k of the 150k triangle budget.
- **Needs your yes:** parking the turnover and hip clamp controls (unused in the demo), hiding the heavy module rig's UP/STOP/DOWN, and retiring the approved key captions. **Decide:** NEXT LEG, whether to split the foot clamp, and 32° stairs. **Propose:** toggle clamps on the gantry hooks.

## Mechanisms (all kept)

| Mechanism | Kept as | Control after |
| --- | --- | --- |
| Transfer table (LEFT HIP · BUILD/RIGHT HIP · PARK) | as is | ③ selector lever |
| Leg cart (bogie) on the lane rails, table ↔ bay | as is | ⑤ jog lever |
| Strongbacks L/R: beam, trunnion, struts, heads, noses; clamp linkage (pins, noses, fold) | as is | ⑦ one clamp handle per strongback |
| Foot clamp (tailstock): portal, spindle carriage (lowered / parked high), fork arm slides (OPEN / HOLD / ENGAGED), latch | as is | ① grab handle (arms) + ② jog lever (carriage) |
| Turnover: lift (headstock pedestal + tailstock carriage), roll (at the tailstock) | as is | parked, no control (needs yes) |
| Hip clamp (headstock): cross-track carriage, cup | as is | parked, no control (needs yes) |
| Bay towers L/R: carriage, slew, tilt then lift then seat (approved combined RISE) | as is | ⑥ jog lever each |
| Walkways L/R: deck STOW/LOW/HIGH, leaf | as is | ④ selector lever each |
| Joint braces ×12 | as is | ⑧ grab handle each |
| Sole pallets #1/#2, twist locks, hand-off | as is | no controls (as today) |
| NEXT LEG (a switch, not a mechanism) | **cut** | folded into ⑦ (Decide) |

No mechanism changes are proposed. The one option that would change one (the T06 pallet shortcut) is listed under risks.

## Controls

The kit types and feel come from language A1–A3. "Presses" counts the demo's manual pages, both legs.

| # | Mechanism → control | Kit type, mount | Where you stand | What you see move | Label · verb | Presses | Cut, and why |
| --- | --- | --- | --- | --- | --- | --- | --- |
| ① | Foot clamp arms | **Grab handle**, heavy: v2's assisted follow at 0.3 m/s. A black D-handle on the left arm's outer face. Detent at HOLD, latch click at ENGAGED | Floor at (12.0, 8.4), outside the portal's left leg and the foot rig's path | Both arms telescope 0.85 m onto the pallet's pins and latch. On a pull, the pallet comes back with them | Foot clamp · Push / Pull | 6 taps → 6 grabs | One tap with three strokes becomes one path you move by hand. The fork pulls past HOLD to OPEN only with the foot rig bolted (otherwise a clack and the reason) |
| ② | Foot clamp carriage | **Jog lever** on a bracket bolted to the portal's left leg at 1.05 m | Same stand as ① | The carriage runs 3.25 m down the portal to the leg's axis (3.6 s), clunks, and the lever kicks back | Foot clamp lift · Move | 0 (hidden in the tap) → 3 | Split out under language rule 2 and A5: one control per mechanism |
| ③ | Transfer table | **Selector**, the same gate \|\_\_\_\_\|\_\_\| (hand-follow, as in v2) | Floor by the sole (16.6, 6.3) | The table and its rails index | Table lever · Move | 2 → 2 | — |
| ④ | Walkway L/R | **Selector** on a block bolted to the deck's edge beam, **moved** from the hip end to just past the stair head | On the deck, at the stair head | The leaf slides in or out. You ride the deck up | Walkway lever · Move | 2 → 2 | Moving it saves a 10 m deck walk on every stow before TO BAY |
| ⑤ | Leg cart | **Jog lever** on a post bolted to the table's hip-end edge (where the LEG CART box stands) | Floor just past the table's hip end, facing the bay | The cart drives 13 m to the bay in 9.5 s with the lever latched, or back | Leg cart · Move | 4 → 4 | The TO BAY and TO TABLE keys become one lever: push toward the bay |
| ⑥ | Bay tower L/R | **Jog lever** on a post on the tower's base plate | On the base plate, facing the tower | The leg stands up, rises 1.2 m and seats (about 17 s, latched). The lever kicks back at the seat | Tower · Move | 4 → 4 | The RISE and LOWER keys become one lever: up = rise |
| ⑦ | Clamp linkage, one per strongback | **Sprung handle** per strongback, hung under its beam's foot end at the back ([as built](controls.md#clamp-handle-leg-clamps); a jog lever on the cart until 2026-12-24) | Floor past the beam's foot end (station), or behind the standing beam (bay) | Pins draw, noses retract and struts fold in 2 s, or the reverse | Left leg clamps / Right leg clamps · Release, Close | 3 + NEXT LEG 1 → 3 | **NEXT LEG is cut:** closing the right one makes the right leg active. This also fixes today's switch post, which stands inside the beam |
| ⑧ | Joint braces ×12 | **Grab handle**, light slide: a black pull handle on the sliding shoe. It snaps home over the last 5 cm | Walkways (knee, beam flange); floor at the foot end (ankle) | The brace telescopes along the joint, 0.7–1.3 m, and its lock pin pops in | Outer / Inner ankle brace (knee, beam flange) · Push / Pull | 12 taps → 12 grabs | The "BRACE" keys and "outboard/inboard handle" go |
| – | Turnover lift + roll (4 keys) | **Parked:** no console. Code, commands and tests stay | — | — | — | 0 → 0 | **Needs yes.** Unused in the demo. When rear work returns: two jog levers on a console at the portal's left leg |
| – | Hip clamp | **Parked:** no control. Its handle is modelled stowed and pinned | — | — | — | 0 → 0 | **Needs yes.** Unused in the demo. Later: a jog lever for the track and a grab handle on the cup arm |
| – | Heavy module rig panel (UP/STOP/DOWN/INSERT) | **Hide** UP/STOP/DOWN. INSERT goes to the hip rig designer, and should also be hidden if the chest starts in place | — | — | — | 0 → 0 | **Needs yes.** STOP is cut by the language anyway |
| – | Gantry hook handles ×4 (accepted) | **Proposal only:** toggle clamps. Pull through the arc, and the snap over centre pins the hook | 8.4 m rear leaves | The hook swings and pins | (gantry's) | 4 → 4 | Accepted equipment, so it needs a yes |

**Totals:** 34 → 36 presses, 0 taps, 0 held keys, 36 hands-on. One lamp per mechanism, on its control: ① ② ③ ④×2 ⑤ ⑥×2 ⑦×2 = 10 lamps. The braces get no lamps; the lock pin you see pop in is enough.

**Save:** the tailstock gets one new value, `lowered` (carriage down, arms open). The keys stay the same, so no save is discarded. A handle let go mid-travel saves at its last stop, which is the accepted "last at-rest state" rule.

**How the flow plays:**
- **Clamp the foot (T05):** throw ② down and watch the carriage drop. Reach up to ① and push the fork onto the pins until it clicks.
- **Seat:** pull ① back to its HOLD detent, set ③ to the hip notch and ④ to STOW at the stair head, then push ⑤ and watch the leg go. Open the lower gantry, throw ⑥ up and hold E through the tilt, lift and seat.
- **Release:** take ⑦L down (fold), ⑥ down and ⑤ back. Then ③ to BUILD and ⑦R up, which makes the right leg active.

**Replaced 2026-12-24:** ⑤'s lever is now a ride step and drive bar on the cart, and ⑥'s
levers are one dock button per tower ([as built](controls.md#ride-board-leg-cart)). The rows
for ⑤ and ⑥ here and the Leg cart lever post below are the superseded version.

## Structure and look

| Member | Build | Carried by | Colour |
| --- | --- | --- | --- |
| Foot clamp portal | Two box legs, each on a 40 mm base plate with 4 anchors and gussets. A box crosshead with end plates and a gearmotor driving two lead screws (crosshead to floor bearing). A conduit runs up the left leg from ② | Base plates | Slate; screws steel |
| Carriage, faceplate, fork | A carriage on guides inside the legs, with a slewing ring for the roll. A faceplate, arm sleeves and telescoping slides with steel slot-latch tips; ① on the left arm | Nut blocks on the screws | Yellow; ① black |
| Transfer table | A flush tread-plate deck in a yellow edge frame. Its index rails run in two covered floor slots with striped edges and end buffers; a rack drive sits under the deck | Floor slots | Deck grey, yellow frame |
| Table lever ③ | Today's gate, on a deep-slate plinth bolted to the floor | Floor | Yellow stick, black knob |
| Walkway decks | C150 edge-beam frames on two telescoping lift columns each: a slate sleeve on a base plate on the table, a yellow stage with a visible cylinder rod, both **ending under the deck** (today a column stub stands up through the stair head). A leaf on rails with a black nosing. Top rail, mid rail and toe board to B6 | Table | Yellow frame, grey grating, ochre rails |
| Stairs | C200 stringers with 9 risers of 0.167 m at **32°**, so the foot sits 0.6 m past the table's foot end (today's stair is 41°). Rails on both sides, 0.3 m past the top and bottom; yellow nosings. The top drop bar stays (automatic, no interaction) | Table | Slate stringers |
| Walkway lever block ④ | Bolted to the outer edge beam just past the stair head, with the rail stepped out 0.15 m around it. A hose pair runs along the edge beam to the column and leaf cylinders | Deck | Deep slate |
| Leg cart | A U-frame with 4 wheel blocks on flush floor rails, a gearmotor on each rear wheel and a conductor-rail collector. Four cradles with black liners. LEG CART stencilled on the side member | Rails | Yellow; liners black |
| Strongbacks | A torque-box beam with end plates and a trunnion shaft with pin housings. Struts on clevis lugs bolted to the beam (Ø100 pins), one fold cylinder each. Heads with telescoping noses (black pads, steel shot pin). A valve block at the foot end, with a hose festoon to ⑦ | Cart cradles or tower carriage | Yellow; pads black |
| Clamp lever posts ⑦ | Posts on cantilever brackets from the cart's side members, 0.2 m in front of each beam's foot end | Cart | Slate post |
| Leg cart lever post ⑤ | SHS 100 post on a base plate bolted to the table's edge frame. A conduit runs into the table's edge duct to a junction box at the head of the lane | Table | Slate post |
| Bay towers | A 1.0 m box column on a 3 × 3 m, 40 mm base plate with 12 anchors and 4 gussets. The carriage runs on guides on the inboard face, driven by a lead screw from a gearmotor at the top. A slew drive with the trunnion socket and latch. ⑥ stands on a post on the base plate, with a conduit up the column | Base plate | Slate; carriage and slew yellow, socket liner black |
| Hip clamp (parked) | Two rails on a flush deep-slate plinth with buffers. A carriage, telescoping column, arm and lined cup on a rack drive. The handle is stowed on a bolted clip | Floor | Yellow; cup liner black |
| Braces | A steel lock link, a yellow sliding shoe and crossarm, black pads, a black pull handle and a spring lock pin | Leg pads | as listed |

**How today's defects go** (visual audit: 141 boxes, 1.7k triangles):

| Today | Fix |
| --- | --- |
| Sign panels floating on the turnover and leg cart boxes (0.09 m gap) | The boxes go; LEG CART becomes a stencil on the cart |
| Foot clamp grip (0.04 m gap) and hip clamp grip (0.2 m gap) unmounted | ① is part of the fork arm and ② is bolted to the leg; the hip clamp handle is clipped to its column |
| Stair rails floating (0.63 m), foot rails floating (0.2–0.26 m) | Rails on posts from the stringers and edge beams |
| 3 strut, head and nose clusters held only by invisible collision | Struts on bolted clevis lugs; noses telescope inside the heads |
| LEG CLAMPS post 0.25 m inside the beam and the bogie | ⑦ posts sit on brackets in front of the beam ends |
| Gallery towers 0.4 m into the deck; coplanar faces | Columns end under the deck frame on cap plates |
| Treads 0.14 m into the hidden ramp | Treads between stringers; the ramp stays as hidden collision only |
| Wheels sunk into the bogie and coplanar with the table; cup coplanar with the arm | Wheel blocks on rails in slots; a flanged cup on the arm |

**Palette and detail.** The palette follows language B1. Yellow marks only what a handle moves directly. Things that ride the table (stair stringers, column sleeves, posts) keep their own colour (**confirm**). Hazard stripes go only on the floor slots, the cart's rail ends, the carriage's pinch faces on the portal legs and the tower carriage's underside (under 3%). Detail tiers:
- **Hand tier:** handles, lamps, valve blocks, the fork's slot latch, brace handles and pins.
- **Work tier:** the portal, carriage, cart, strongbacks, walkways and stairs.
- **Silhouette:** the towers, as seen from the table 13 m away.

**Triangle estimate (budget 150k / 80 draw calls):**

| Part | Estimate |
| --- | --- |
| Portal and fork | 9k |
| Hip clamp | 5k |
| Table and slots | 2k |
| Walkways and stairs ×2 | 15k |
| Cart and clamp posts | 7k |
| Strongbacks ×2 | 13k |
| Towers ×2 (with the slew heroes) | 20k |
| Levers ③ ⑤ | 3k |
| MultiMesh bolts | 14k |
| Bands and rails | 2k |
| Braces (on the legs) | 7k |
| **Total** | **≈ 97k triangles, about 60 draw calls** |

Static structure is merged per material, and each moving group is one mesh.

### Holding equipment, as built (2026-12-23)

`scripts/leg_holder_look.gd` draws the strongbacks, bay towers, hip clamp and braces, posed from `leg_cradle.gd`'s records and the braces' strokes. No solid, control or stop moved. 43.7k triangles in 34 draw calls with one leg's braces locked (budget 55k in 40). A brace pad is its own draw until its brace locks, so the other leg's open braces add 4.8k in 13. The rig's drawn structure is 78k in 55 with one leg braced, 83k in 68 with both; the handles are extra. `leg_holder_look_test` holds the budget and the clearances. Differences from the table:

| Table | Built | Why |
| --- | --- | --- |
| Trunnion socket and latch | One square locking sleeve that slides out of the slew drive over the first 5.5° of tilt (about half a second) | The trunnion arrives sideways; an open socket would point down once the leg stands |
| Hose festoon from the strongback to ⑦ | Hose couplings at the beam's foot end | ⑦ stays on the cart when the strongback lifts |
| Nose drawn back through the beam (the solid) | Five stages that close inside the head | A drawn nose would cut the beam. The closed pad stands 0.08 m further out than its solid |
| 12 anchors, 4 gussets per tower | 10 and 6 | The guide rails' feet take two anchor places; two gussets back the column outboard |
| Hip clamp track buffers | At the parked end only | The leg cart's lane crosses the other end |
| Hip clamp rails on a flush plinth | Plinth 13.5 mm high over the floor's bay marks, rails 16 mm, both broken where the lane rails cross | Both treads level, so either's wheels roll across |
| Handle on the hip clamp | A stowed crank on its clip | Parked, no control |
| Brace pads and the ankle brace's arm where the solids are | Knee and beam pads on plungers that come in over the last 5 cm; the ankle arm outside the foot's side armour | The solids pass through the knee cap, the hip flange and the armour on their stroke |

Drawn with no solid: the parked hip clamp's ram stands about 0.95 m out behind its mast at 2.35 m; the parked braces' rods stand past their fixed half.

### Station, as built (2026-12-23)

`scripts/leg_station_look.gd` draws the foot clamp, table, walkways with their stairs, leg cart and lever brackets from the `workshop.rail` layout data, posed from `leg_cradle.gd`'s records. Those solids are unchanged and no longer drawn. 35.2k triangles in 23 draw calls (budget 40k in 30); `leg_station_look_test` (and its right-leg twin) holds the budget and the clearances. Differences from the table:

| Table | Built | Why |
| --- | --- | --- |
| Stairs at 32° | 41° | Decision B14 |
| Ochre walkway deck rails | Yellow; the stairs stay ochre | B1: the deck rails move |
| Table lever ③ on a plinth | On its own post and base plate, with a floor duct to the table | A plinth would lift the grab point |
| Rail stepped out round ④ | Straight rail | ④ already clears it; no control moved |
| Conductor-rail collector on the cart | Left out | Nothing on the floor for it to run on |
| ⑤ on the table's edge frame | The table is drawn 0.09 m past its solid under ⑤ | ⑤'s post stands past the solid's edge |

## Modelling split

- **Procedural (GDScript from the layout data, like `gantry_mesh.gd`):** every section, plate, gusset, base plate and anchor (portal, crosshead, towers, cart frame, beams and struts, table and slots, deck frames, columns, stairs, rails, toe boards), plus floor bands, conduits, hoses, drag chains and MultiMesh bolts. This keeps the structure following the layout's coarse tolerances.
- **Opus Blender kit (GLB):**
  - shared handles: 8 jog levers with posts and lamps, 3 selectors, 13 grab handles (① and 12 brace handles);
  - valve blocks and cylinders (4 fold, 4 walkway columns, 2 leaves);
  - lead-screw sets (portal ×2, towers ×2) and gearmotors;
  - the tailstock slewing ring, the cart's wheel blocks and collector;
  - brace shoes and pins, and the hip clamp's lined cup.
- **Astra hero members (3, after Sunday's quota reset):**
  1. **The bay tower's carriage and slew drive**, with its trunnion socket and latch: the payoff at the dock.
  2. **The foot clamp's carriage, faceplate and fork arms** with slot latches: the most-handled part.
  3. **The strongback heads and noses**, fitted to the leg's outer pad windows.

## Concept prompts (paste after T0)

Attach the robot style sheet, `mobile-platform/lowered.png`, `concepts/t1-style-sheet.png` and `t2-handle-sheet.png` (once approved), and a PNG of `sketch.svg` for the layout.

**P1, T7 whole rig (hero):**

> A complete leg assembly rig in the hangar. At the foot end a slate portal frame of two box columns on bolted base plates and a box crosshead with a geared motor straddles the rig, and a yellow carriage rides two steel lead screws inside the columns. On the carriage a yellow faceplate and two telescoping yellow fork arms reach forward and grip a vertical steel pallet under the robot's sole by its two side pins. A single yellow strongback beam lies low along the leg's outer side in a yellow U-shaped leg cart on two flush floor rails, and two yellow struts rise from clevis lugs on the beam to heads whose black-padded noses enter small windows in the leg's outer armour. The cart sits inside a flush transfer table with a grey tread-plate deck and a yellow edge frame. At the head end a yellow headstock column with a black-lined cup stands parked on a short floor cross-track. Far down the two lanes, under a slate gantry, two tall slate tower columns on wide base plates carry yellow carriages with slew drives that will stand the leg upright into the hip. It holds a giant robot leg lying on its back, front facing up, in warm off-white armour with a gunmetal frame and small ochre accents (the attached robot style sheet). Every control is a hand lever, wheel, toggle clamp, pin or slide beside the part it moves; there are no button panels: a short jog lever with a black ball knob and a green lamp on the portal column, a black D-handle on the fork arm, a gated selector lever on a floor plinth by the foot, jog levers on slim slate posts at the table's far edge and on the cart, and black pull handles on yellow telescopic braces across the knee and ankle. Work galleries line both sides of the leg at 1.5 m: grey grating decks with yellow edge channels on telescoping lift columns, a yellow leaf sliding toward the leg with gaps where the struts rise, brass-ochre handrails with mid rails and 150 mm toe boards, and a straight stair with yellow nosings and handrails at the foot end of each gallery. Black-and-yellow floor bands at the ends of the moving parts and at pit edges. A person for scale. Low three-quarter view from the hangar floor at 1.6 m eye height. (Second image: the same rig from above at 45°.)

**P2, T6 foot clamp module:**

> A yellow spindle carriage carrying a fixed yellow faceplate and two yellow fork arms, each a sleeve with a telescoping slide whose slotted steel tip latches over a side pin of a vertical steel pallet 1.6 m wide and 0.15 m thick, riding on linear guides inside the two slate box columns of a portal frame, driven by two machined-steel lead screws from a geared motor on the box crosshead for the carriage, and by a short hydraulic cylinder in each arm sleeve for the slides. A drag chain carries its hoses, and its fixed end bolts to the crosshead. Show both end stops and their striped pinch faces. On the left column at waist height a slate valve block on a bolted bracket carries a short yellow spring-centred jog lever with a black ball knob, cast up and down arrows and a green pilot lamp under a hood, with a conduit running up the column to the motor. A black D-shaped pull handle is bolted to the outer face of the left fork arm near its tip, with a small green lamp on the faceplate beside it. The carriage is shown lowered with the arms run out onto the pallet pins. Isometric three-quarter view, plain grey background.

**P3, T5 walkway:**

> A steel work gallery beside a lying robot leg frame in gunmetal and warm off-white, front facing up, on its rig: a grating deck 0.85 m wide on channel edge beams. Brass-ochre handrails at 1.1 m with a mid rail, and 150 mm toe boards on every open edge; the edge facing the robot keeps only its toe board and a yellow nosing. A straight stair (17 cm risers, handrails both sides, yellow nosings, a landing) rises from the floor. The deck rides on two telescoping lift columns at its outer corners, slate outer sleeves on base plates with yellow inner stages and visible cylinder rods, ending under the deck frame; a yellow leaf slides out from the deck toward the leg on steel rails, cut back in two gaps where yellow holder struts rise beside the leg. Just past the stair head a gated selector lever with a black knob and a green lamp is bolted to the deck's outer edge beam, its hose pair clipped along the edge beam to the columns. A person in coveralls on the deck for scale. Low three-quarter view from the hangar floor.

(P3 swaps the template's fixed bracket supports for the lift columns, because this deck moves.)

## Player text

| String | Where | Status |
| --- | --- | --- |
| Foot clamp · Push / Pull | ① prompt | Name approved; verbs new (language E6) |
| Foot clamp lift · Move | ② prompt | **New** |
| Foot clamp lift: lower it / raise it | Manual rows | **New** |
| Table lever · Move; Walkway lever · Move; Leg cart · Move; Tower · Move | ③ ④ ⑤ ⑥ prompts | Names approved; verb new |
| Left leg clamps / Right leg clamps · Release, Close | ⑦ prompts | **New** (from the approved "Leg clamps") |
| Left / Right leg clamps: pull the handle down (approved hints kept) | Manual rows | **New** wording |
| Outer / Inner ankle brace, knee brace, beam flange brace · Push / Pull | ⑧ prompts | **New** (from the approved labels; drops "· outboard handle") |
| Outer ankle brace: slide it home (6 rows per leg) | Manual rows | **New** (replaces "…: Engage brace — use the handle beside the joint") |
| Use the left leg clamps. / Use the right leg clamps. | ⑦ refusal | **New** (same pattern as the approved "Use the left tower.") |
| Lower the foot clamp lift first. | ① refusal, when the carriage stopped part-way | **New** |
| Leg cart: to the bay / to the table; Tower: rise — until it seats in the hip; Tower: lower; Foot clamp: push it in / pull it back / open it; Walkway lever: set it to STOW; Table lever rows | Manual rows | Approved and kept; only "box: hold X" and "tap X" drop |
| LEG CART | Stencil on the cart | Approved, kept |
| Refusals naming the foot rig ("Press Next on the foot rig first.") | ① | Follow the foot rig redesign's new names |
| **Retired, approved strings (needs yes):** TURNOVER, RAISE, LOWER, ROLL 180, ROLL 0, TO BAY, TO TABLE, NEXT LEG, RISE, LEG CLAMPS; "Next leg: right", "Leg cart box", "Tower box", "Turnover box", "Leg clamps switch"; "Hip clamp: open it"; the rear-work sentence on "Structural leg ready" | | Ask first |

"Hold E and move" is taught once, on the foot jig (the first kit control in the demo). The leg rig adds no teaching line.

## Manual impact

| Page | Change |
| --- | --- |
| left_leg[3], [9], [11]; right_leg[4], [10], [12] | Brace rows reworded. **New ghost** per brace: the shoe at its engaged stop, green once locked (obvious-target rule) |
| left_leg[4], right_leg[5] Clamp the foot | + "Foot clamp lift: lower it" before "push it in" (ghost: the carriage at the axis) |
| left_leg[14] Recover the sole pallet | + "Foot clamp lift: raise it" after "open it" (ghost: the carriage parked high) |
| pelvis[1], [13] Seat | Rows lose "box: hold". The hidden "Hip clamp: open it" row goes with the parked hip clamp |
| pelvis[11] Release (left) | NEXT LEG row cut (6 → 5 rows); "Right leg clamps: grab" |
| pelvis[23] Release (right) | "Right leg clamps: release" |
| Structural leg ready (not in the chapters) | The rear-work sentence goes with the parked turnover (needs yes) |

Ghosts: today's ghosts stay. New ghosts: the carriage, each brace, and the struts and noses for clamp release and grab (the clamp rows have none today). Every handle takes the cue glow while cued, except the table lever, which stays unglowed (user, 2026-10-28).

## Effort (agent sessions, after the shared kit core and foot jig pilot)

| Part | Sessions |
| --- | --- |
| **Controls:** leg rig adapter (`kit_*` for 9 mechanisms), the tailstock split and `lowered` state, per-strongback clamp levers replacing NEXT LEG, brace slides, parking flags, manual rows, ghosts, strings | 2 |
| **Look:** procedural structure from the layout data (portal, towers, table, walkways, stairs, cart, strongbacks, hip clamp) | 2 |
| **Look:** leg-specific kit parts, integrating 3 Astra heroes, measuring performance | 1.5 (+1 Astra run after the reset) |
| **Tests:** a conformance pass per control in every flow state (both legs) through `PlayerDriver`, brace slides, `rig_support_chain_test` data, clearance rows (posts, brackets, stairs), rewriting `leg_rig_input_test` | 1.5 |
| **Total** | **7 sessions + 1 Astra run** |

## Risks and open decisions

1. **Needs your yes:** park the turnover and hip clamp controls. The mechanisms, commands and tests stay. This also removes the approved rear-work sentence and the hidden hip clamp row.
2. **Needs your yes:** hide the heavy module rig's UP/STOP/DOWN, and INSERT too if the chest starts in place (to settle with the hip rig designer).
3. **Needs your yes:** retire the approved key captions and box names listed under Player text.
4. **Decide (recommended):** replace NEXT LEG with a clamp lever per strongback. This saves 1 press and removes the switch that operates no mechanism. It changes v2's accepted "NEXT LEG: hand switch".
5. **Decide (recommended: split):** split the foot clamp into ① + ② (+3 presses), or use one L-gated handle on the portal leg that moves the carriage down and then the fork in (6 presses). The L-gate breaks the kit's rule that powered travel takes a jog lever, and it is a stand-in handle rather than v2's grab on the part itself.
6. **Decide:** stairs at 32°, with the foot 0.6 m past the table's foot end (new clearance rows), or keep today's 41°.
7. **Propose:** toggle clamps on the gantry's hook handles (accepted equipment).
8. **Option (changes accepted Rev 3.3; with the foot rig designer):** the "Empty pallet" crane trip lifts pallet #1 straight off the foot clamp. That removes T06's push-in and the foot rig's two T06 moves, about −3 presses.
9. **Risk:** with a slow hand-follow, you can watch the ankle brace slide through the armour. This is a known open mechanism item that awaits your yes; until then, give it the light (fast) slide.
10. **Risk:** ① sits 0.7 m above eye height (1.0–1.3 m reach) near the foot rig's mast. Check `can_see(from=stand)` to three points on the arm.
11. **Risk:** the hand-follow drag broke once before (the 2026-12-22 tailstock grab). Only the kit's input-level conformance test counts as proof; tests must not call `stroke_*` directly.
12. **Considered and rejected:** tower levers on the 8.4 m hip aprons. That would save a lift trip on the left leg only; the right leg would need the other lift, and it puts rig controls on the accepted gantry.
13. **Confirm:** the palette reading in which things riding the table keep their own colour.
