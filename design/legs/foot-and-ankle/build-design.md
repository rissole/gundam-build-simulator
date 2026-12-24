# Foot build design — frame-up on the foot rig

2026-12-20 · FA-02 · revision 2, after independent review · design only (no game code, models or images changed) · 2026-12-21: sole-pallet hand-off from the approved [leg holder](../../game/leg-holder-and-gantry-grip.md#sole-pallet-hand-off-h3-revision-31) Revision 3.1

[Foot overview](../foot-and-ankle.md) · [FA-02 dimensions](dimensions.md#fa-02-revision-2026-11-01) · [Actuators](actuators.md) · [Parts CSV](foot-components.csv) · [Hardware](hardware.csv) · **[Build steps CSV](build-steps.csv)** · [Look demo plan](../../game/look-demo-plan.md) · [Foot rig B5](../../game/robot-workshop-plan.md#foot-rig--b5-design-after-checkpoint-b)

How the left foot is built in the workshop. Today it arrives built and the player
fits two heel pads and the pitch actuator. In this design the player builds the
foot from bare rails on the foot rig, and the rig hands the finished foot to the
leg rig. The order and ownership below replace the FA-01
[build sequence](assembly-and-review.md#recommended-build-sequence); its access
table still applies.

Coordinates are foot-local, in mm: ground under the ankle is the origin, +X is
inner, +Y forward, +Z up. Heights "above floor" are workshop metres. The left foot
is the master.

## Boundary with the leg design

This follows the cross-component rule of 2026-12-20.

- **The foot design owns** everything up to and including SEAT on the leg rig
  (T04). That includes the armour and fitting the FA-605-L main harness inside the
  foot, with its shin plug parked on the adapter.
- **The leg design owns** the four shin bolts (H-36090 + W-36, rows in
  [leg-components-detailed.csv](../leg-components-detailed.csv) since 2026-12-20)
  and mating the shin plug. The foot inventory is now 737 objects.
- **Landing order:** the foot seats first, at the shin's landing position on the
  leg rig (T04). The shin then lands on the adapter key (leg S01).
- **Withdrawal:** the foot rig withdraws (T05) only after leg S02 (shin bolts in)
  and leg S03 (the tailstock IN on sole pallet #1's lug pins). The sole support
  carries the foot on the pallet until then, and the pallet stays on the tailstock.
- **Recovery:** after leg D02, once the leg has left the station, the foot rig
  takes pallet #1 back from the tailstock (T06).
- One physical fastener keeps one number across the robot.

## Decisions

- **The foot is built on the foot rig, at dispatch.** The look-demo plan says
  "Foot, on the foot rig". The Foot Bay build, and its crane trip to the rig, are
  retired for the left foot. The Foot Bay pad becomes the cradle's crane pickup.
- **Two holding fixtures on one rig: a build jig, then the sole support.**
  - Bare rails to finished sole (S1–S9): the **jig**. Its clamps grip the rails'
    outer faces, and it can roll the foot onto its side.
  - Once the six pads are on, the **sole support** (B5's existing sole cradle)
    rises under them, the jig opens and its clamp beams spring up on end. The upper-plate skirts,
    heel cover and toe cap all cover the rail faces the jig grips, so the armour
    goes on with the foot on the sole support. Transfer then runs exactly as B5
    specifies.
- **The jig is an engine-stand style fixture:** one roll head 1.2 m behind the
  heel, with two clamp beams cantilevered forward. The front stays open for B5's
  forward TRAVEL.
- **Working height is floor level.** The jig holds the sole datum 0.55 m above
  the floor. There is no deck, so there are no stairs to climb with a 2 m rail and
  no reach-across gaps. B5's RAISE extends downward so the sole support can park
  flush in the rig base while the jig rolls.
- **ROLL 0°/90°, used twice:** once for the nut plates at the start, once for the
  sole. The size comes from the whole sweep, not just the end pose (see "Roll
  sweep").
- **The ankle core is assembled in place on a rig prop.** PREP is used only for
  the pitch bushings. Everything else on the ring and adapter goes on at the pin
  line. The prop holds the ring and adapter at neutral until both ankle drives are
  pinned; otherwise the ring would drop onto a pitch stop and its eye pins would not
  line up.
- **The forefoot is built on a toe carriage 300 mm forward,** jogged back to
  join, and held by the carriage until its actuator is pinned.
- **Bench builds are interludes just before each item is mounted:** pitch after
  the core, roll after the hinge, the junction box before the wiring, and forefoot
  last. The pitch pages are unchanged. Stands are used only for items that fit the
  0.55 m stand sphere.
- **Only the cradle rides the crane.** Rails, crossmembers, ring, pads and shells
  are two-hand carries.
- **Prerequisites are real constraints only:** access, support, retention, or a
  part that has to exist first. Merge groups close when their last member is
  installed, in any order. No prerequisite exists to order a merge or a manual
  page.

### The Foot Bay finding: what survives

Player evidence, 2026-10-26: *"The foot building bay matches the vision: bays help
build the part and assist access."* [B5](../../game/robot-workshop-plan.md#foot-rig--b5-design-after-checkpoint-b)
says to preserve it.

- **What survives:** a dedicated station that holds the part and gives access as
  the build needs it. That station is now the foot rig.
  - ROLL turns the underside to the player.
  - The prop lifts the ring for its bushings and sets the core on the pin line.
  - The toe carriage presents the hinge.
  - The sole support takes the finished sole.
- **What survives of the physical access challenge:** reaching under the foot,
  working from both sides, and threading pins and the axle through their corridors.
- **What does not:** building at the Foot Bay location itself, and the crane trip
  from the bay to the rig. That trip only existed because the foot was built away
  from the rig.
- **Also lost:** the first-play bench opening (heel pads plus pitch actuator).
  The heel pads move onto the rig (Q5). The pitch actuator stays as an unchanged
  bench interlude: *"building the actuator feels good, keep its pace"*
  (2026-10-25).
- **For the coordinator:**
  - Add a checklist item to confirm in playtest that the rig still "helps build
    and assists access".
  - Update B5's "preserve the foot building bay" sentence to name the rig.

## Subassembly tree

```text
Left foot (root: FA-100-A, rear frame body)
├─ Rear frame [fixed body]            rails, crossmembers, FA-103-L cradle, 6 nut plates
│   ├─ Rear fittings                  pitch stops, pitch pin stacks, axle stack, clevises A/E, forefoot stops,
│   │                                 box mounting screws, base pins of the pitch and forefoot drives
│   ├─ Junction box ◆ (bench)         FA-600..604, lid closed on the bench
│   ├─ Rear sole                      FA-300, 4 pads, 16 sleeves
│   └─ Shells                         FA-402 heel, FA-401-L upper, FA-403-L/404-L guards
├─ Ankle core [moving]
│   ├─ Ring [pitch body]              FA-200, pitch bushings, roll stops, clevises B/C, roll pins/caps,
│   │                                 pitch rod pin, roll base pin
│   └─ Adapter ◆ [roll body]          FA-201 + roll bushings + clevis D (bench); roll rod pin
├─ Forefoot [moving, hinge H]         rails, FA-105, FA-106, 4 nut plates, bushings, clevis F, forefoot rod pin,
│                                     FA-301 + 2 pads + 8 sleeves, FA-400 toe cap
├─ Pitch actuator FA-500-P ◆ (bench, existing 13 pages)   cradle clevis A → ring clevis B
├─ Roll actuator FA-500-R ◆ (bench, 7 pages)              ring clevis C → adapter clevis D
├─ Forefoot actuator FA-500-F ◆ (bench, 7 pages)          fixed clevis E → lever clevis F
└─ Harnesses (never merged)           FA-606-A/B/C, FA-605-L (shin plug parked), 12 FA-607 clips
◆ = prepared subassembly, mounted exactly once
```

## Stations

| Station | Work | Why there |
| --- | --- | --- |
| Foot rig: jig | Frame, cradle, ankle core, hinge, drive mounting, wiring, sole | Everything bigger than a stand, and everything that joins bodies |
| Foot rig: sole support | Armour, transfer | The shells cover the rail faces the jig grips |
| Fabrication bench stands | Pitch (existing), roll and forefoot actuators; junction box; adapter (bushings + clevis D) | Each fits the 0.55 m stand sphere, and each is real bench work |
| Crane | FA-103-L cradle, Foot Bay → rig | The largest fixed casting: about 1.38 × 1.56 × 1.08 m (LG-01 bounding box) |

The roll and forefoot actuators use the same parts and order as the pitch pages,
grouped into 7 pages each. They use the shared first-use/repeat manual form. No
part is hidden or pre-joined.

## Foot rig: what the conversion must provide

This is the deferred conversion to driven joints. B5's RAISE / TRAVEL / TURN /
SEAT, tolerances and withdrawal stroke are kept. RAISE now starts lower: the sole
support carries **sole pallet #1** from the start and parks 0.205 m deeper in the
base, so the pallet's highest point (its twist-lock heads) is ≤ 0.10 m. RAISE goes
from there through HANDOVER (sole datum 0.55 m) to B5's travel height: the leg
rig's lying axis. That is 2.35 m with the holder's Revision 3.1, 0.35 m below
today's 2.70 m (set by the
[equipment clearance](../../game/equipment-clearance-2026-12-20.md); 1.85 m before).

Sole pallet ([holder](../../game/leg-holder-and-gantry-grip.md#sole-pallet-hand-off-h3-revision-31)), a
1.6 × 3.5 × 0.15 m plate; one type for both feet:

| Feature | Detail |
| --- | --- |
| Seat pockets | Six, 10 mm deep, on the pad outlines (+5 mm a side, 8 mm rim chamfer). They gather ±13 mm and locate to ±5 mm |
| Twist-lock heads | Two per seat at the pad's bores: 60 × 120 × 32 mm on a Ø60 neck. Unlocked, they pass the 65 × 125 slot (the fine locator); locking turns them 90° in the Ø140 cavity and draws them down 3 mm |
| Lock shafts | Two (outer three seats, inner three), self-locking, 180° per lock change. Each ends at its side edge as the lug pin and has a drive socket on the back |
| Centre opening | Matches the sole support's prop opening, so the core prop rises through both (K01) |
| Lug pins | Ø0.12 at \|x\| 0.80–1.05, at the ankle-axis height, grooved for the fork's dogs |
| Back | Bears on the sole support (or the foot carrier), whose two back bolts shoot into its lock bores |

One control per mechanism, and no machine moves another. Every jogged motion
follows B5's pattern: a hold-E jog in both directions, a translucent ghost of the
load at the target, green when within tolerance, with the final approach captured.
Two-state mechanisms are switches with a lamp. A refusal shows one reason on the
control's own prompt.

| Mechanism | Control | Ghost target / tolerance | Holds | Interlocks |
| --- | --- | --- | --- | --- |
| REAR CLAMPS | Switch + lamp | — | Rear rails' outer faces, **Z240–440** (≥ 40 mm above the carrier flange at Z200), at **Y−300 and Y+1000** (clear of the pitch clevis at Y800). Opening lets the clamp beams go: they spring up on end by themselves, and draw back down once both feet are on their legs | Close only with the sole support parked. Open only with the sole support at HANDOVER (R01) |
| TOE CLAMP | Switch + lamp | — | Forefoot rails' outer faces at Y1650 (joined coordinates). Opening drops only the jaws | Open only after the forefoot actuator is pinned (D06) |
| TOE CARRIAGE | Hold-E jog, fore/aft | Ghost forefoot frame at BUILD (+300), JOINED (axle bore at H, ±2 mm, captured over the last 5 mm) or STOW (forward end) | Forefoot during build and join | Jogs to JOINED only after the bushings (H01). Jogs to STOW only with its clamp open. Locked during ROLL |
| CORE PROP | Hold-E jog, three stops | Ghost ring at PREP (+250), PIN LINE (bores concentric, ±3 mm) or RETRACTED | Ring on three pads, adapter on a centre pad | Rises only with no sole carrier fitted and the sole support parked; it passes through the centre openings of the parked sole support and pallet #1. Retracts only after both ankle drives are pinned (D02, D03) |
| ROLL | Hold-E jog 0 ↔ 90° | Ghost frame at 0° or 90°, ±1°, captured over the last 1° | Whole jig | Prop retracted, sole support parked, toe carriage at a stop. Guarded sweep waits for the player and loose parts |
| SOLE SUPPORT (B5 RAISE) | Hold-E jog | HANDOVER: green when all six pads sit in pallet #1's pockets and the capture has shut the twist locks (the sole support turns the lock shafts). Then B5's targets | Sole pads, through pallet #1 | Rises to HANDOVER only with ROLL at 0° and the prop retracted. Raises past HANDOVER only with the rear clamps open |
| TRAVEL / TURN / SEAT | B5 | B5 | Sole support with pallet #1 | B5. Withdrawal (T05) waits for leg S02 and S03 (tailstock IN on the lug pins), then draws the back bolts, withdraws 0.45 m and lowers below 1.0 m before leaving |
| RECOVER | B5 travel and sole support | Back bolts shot | Pallet #1 | After leg D02 and a tailstock IN (pallet back in the seat pose): run in under the carriage, raise, advance 0.45 m; the capture shoots the back bolts; then tailstock OPEN (T06) |

**Tailstock portal envelope** (holder Revision 3.1, the same for the foot
carrier). From TURN to WITHDRAW, and in RECOVER, the foot rig works inside the leg
rig's tailstock portal:

| Spindle carriage | Zone | Allowed |
| --- | --- | --- |
| Parked high (5.30–5.90 m) | Between the legs, \|x\| < 1.45 | Machine and load below 4.81 m (the lying toe), including the 90° turn's sweep |
| Lowered (2.05–2.65 m) | z 6.3–7.6: under the carriage, the faceplate's travel and 0.25 m behind it | Nothing above 1.0 m |
| Lowered | z 7.6–9.25: in front of the carriage, up to the pallet's back | \|x\| ≤ 0.80 at 1.0–5.0 m (the fork arms pass at 0.95–1.15) and \|x\| ≤ 1.45 below 1.0 m. At SEAT everything above 1.0 m is at z 8.05–9.25, so the 0.45 m withdrawal stays in this zone |

The carriage lowers only after SEAT, and the rig leaves the portal only after
lowering its support below 1.0 m.

## Roll sweep

The sweep was checked at every degree from 0 to 90°, for both roll states:
- bare rails;
- the full foot without armour: pads, carriers, ankle core, actuators, box, and the
  jaws.

This gives the axis at **foot Z600** with the sole datum 0.55 m above the floor
(axis 1.15 m above the floor).

| Case | Lowest swept point | Swept width below 2 m | Sole wall at 90° |
| --- | --- | --- | --- |
| Bare rails (F07/F11) | 0.31 m above floor | X −0.84…+0.76 m | — |
| Full sole (P01/P10) | **0.23 m above floor** | **X −0.92…+0.94 m** | 0.46–1.85 m above floor |

- The parked sole support and pallet #1 (twist-lock heads ≤ 0.10 m) clear the swept low point by at least 0.13 m.
- **Floor marking:** a band of ±0.95 m about the foot centreline, along the jig,
  marks the roll sweep. The player works from the floor 0.3 m from the upright foot
  on all sides. That is inside the band, so ROLL is a guarded motion that waits for
  them to step out.
- For comparison, the revision-1 setup (axis Z320, B5 height, deck at +0.75 m)
  swept to 0.005 m above its deck. Revision 2 has no deck.

### Upright working heights (above floor)

| Feature | Height |
| --- | --- |
| Rails | 0.75–0.99 m |
| Upper-plate bolts | 1.25 m |
| Pitch pins and caps | 1.55 m |
| Pitch bushings at PREP | about 1.80 m |
| Adapter flange at the pin line | about 1.90 m |
| Upper guard bolts | 2.00 m |

Whether 1.8–2.0 m is a comfortable reach is the user's playtest call; the
existing mobile platform can serve that band if not.

## Build order and reasons

The full list is in [build-steps.csv](build-steps.csv): 102 steps. Its
`merge_group` column records which group a step's objects join; groups close when
their last member is in.

| Stage | Steps | Objects | What happens | Why here |
| --- | ---: | ---: | --- | --- |
| S1 Frame | 15 | 90 | Four rails into the jaws → clamps → ROLL 90 → 10 nut plates + 20 keepers from below → ROLL 0 → crossmembers, hinge beam, toe crossmember | The nut plates' keepers are driven upward under the ledges, while the underside is bare. Jig-located rails, squared by the crossmembers |
| S2 Cradle | 3 | 19 | Crane ride with FA-103-L → 4 M36 → pitch stops | Cradle bolts before the ring. Stops while the interior is open |
| S3 Ankle core | 12 | 54 | Prop to PREP → ring, pitch bushings → PIN LINE → pitch washers, pins, caps → roll stops, roll ring clevis C → bench adapter → roll washers, pins, caps | Only the bushings need the ring above the cheeks. Roll stops go before the adapter |
| S4 Pitch drive | 15 | 109 | Clevis A (under the pad, bolts up) → **pitch actuator bench interlude** (13 pages) → ring clevis B pinned to the rod eye → seat: B drops onto its ring key and bolts down, base pin last through the Ø92 longeron port | B rides in on the rod eye: with B bolted first the actuator can't be seated or removed (review 08a r1). Needs the pitch pins |
| S5 Hinge | 6 | 25 | Bushings, lever clevis F → carriage to JOINED → washers → axle from outside + cap → forefoot stops | Bushings before the lugs interleave. The stops follow the axle and bear on FA-106: E under the axle (bolted up through the sole gap), F on its pad at 30° |
| S6 Roll drive | 9 | 99 | **Roll actuator interlude** → seat and pin → prop retracts | Both ankle drives now hold neutral, so the prop can go |
| S7 Services | 7 | 68 | **Junction box interlude** → box on its ears → pitch branch, roll branch, main harness (each with its clips) | Wiring goes in before the upper plate closes over it |
| S8 Forefoot drive | 12 | 108 | Clevis E → **forefoot actuator interlude** → seat and pin → toe clamp opens → carriage to STOW → forefoot branch | The carriage passes the forefoot's support to its self-locking actuator |
| S9 Sole | 10 | 100 | ROLL 90 → carriers (hung on spigots) → six pads (lip, 4 sleeves, 4 bolts each) → ROLL 0 | The carrier bolts sit under the pads. The prop must be out |
| S10 Armour | 7 | 65 | Sole support to HANDOVER → rear clamps open and the clamp beams spring up → heel cover, **upper plate, then** inner and outer guards, toe cap | The shells cover the jaw faces. The plate skirt lies under the guard walls, so it goes before both guards (which come off first when servicing) |
| S11 Transfer | 6 | 0 | RAISE, TRAVEL, TURN, SEAT at the shin's landing position → WITHDRAW after leg S02/S03, leaving pallet #1 on the tailstock → RECOVER the pallet after leg D02 | B5 path. Retention before release |

**Rhythm:**
- bolt-heavy frame;
- crane ride;
- gimbal on the prop;
- bench drive;
- slide join;
- bench drive;
- bench electronics and wiring;
- bench drive and the toe let go;
- roll and sole;
- handover and shells;
- the rig drives the foot to the leg.

## How the foot is held

| Stage | Support | Retention |
| --- | --- | --- |
| S1 | Rails in the jaws; crossmembers on the ledges | M36 into the nut plates |
| S2 | Crane until it lands; the seat holds the load, magnets before bolts | 4 M36 |
| S3–S6 | CORE PROP holds the ring and adapter at neutral | Pitch pins, roll pins, then both ankle drives; then the prop retracts |
| S5–S8 | Toe carriage holds the forefoot | Axle, then the forefoot drive; then the clamp opens |
| S9 | Jig rolled 90°. Carriers and pads hang on integral spigots and lips | Bolts |
| S10 | Sole support and pallet #1 under all six pads; the jig opens | Twist locks; shells hang on their tabs, then captive bolts |
| S11 | Sole support and pallet to SEAT; then the tailstock IN on the lug pins (leg S03) | The leg's shin bolts (leg S02); then WITHDRAW, leaving the pallet |

## What the player sees

- **S1:** four gunmetal rails in yellow jaws. The jig rolls them onto their side
  for the nut plates, then back, and the frame becomes a ladder.
- **S2:** the crane ride with the cradle; the foot's skeleton reads.
- **S3:** the ring floats on the prop above the cheeks, then sinks onto the pin
  line and takes its pins. The adapter drops inside, and the gimbal is pinned.
- **S4–S8:** each drive is built on the bench, then carried over and pinned
  across its joint. In between:
  - the toe carriage slides back and the lugs interleave, and the long axle goes
    in;
  - a sealed box and harness loops go in.

  When the toe clamp opens, the toe stays up on its own drive.
- **S9:** the foot rolls onto its side and the dark sole goes on.
- **S10:** the sole support rises, the cradle lets go and its clamp beams
  spring up on end. The off-white shells close the foot into the approved look.
- **S11:** the rig lifts, travels and turns the foot onto the leg.

## Merge groups

These are rigid groups that collapse into combined meshes per material, with LODs,
when their **last member is installed, in any order**. Until then the existing
per-rigid-frame cell batching applies (`assembly_render_group.gd`). Identity,
slots, collision and outlines stay per object, and undo reopens only the affected
group. No group crosses a joint.

| Group | Body | Members |
| --- | --- | --- |
| rear-frame | fixed | Rails, crossmembers, cradle, 6 nut plates, 12 keepers, 12 M36 |
| rear-fittings | fixed | Pitch stops; pitch washers, pins and caps; forefoot washers, axle and cap; forefoot stops; clevises A/E; box mounting screws; base pins and keepers of the pitch and forefoot drives |
| ring | pitch | Ring, pitch bushings, roll stops, clevises B/C, roll washers, pins and caps; pitch rod pin; roll base pin |
| adapter | roll | Adapter, roll bushings, clevis D; roll rod pin |
| forefoot-frame | forefoot | Rails, beam, toe crossmember, 4 nut plates, keepers, 8 M36, bushings, clevis F; forefoot rod pin |
| pitch-, roll-, forefoot-actuator | 2 bodies each | Base body (barrel side) and rod body (rod, nut, rod eye); eye bearings stay with their housings |
| junction-box | fixed | Box, board, sockets, gasket, lid; 8 M12 screws and washers (4 board, 4 lid). The 4 box mounting screws are in rear-fittings |
| rear-sole / forefoot-sole | fixed / forefoot | Carrier, pads, sleeves, bolts |
| one per shell (5) | fixed; the toe cap is forefoot | Shell + 4 captive screws (S-12050), washers, collars |
| *unmerged* | — | Four harnesses (they flex across the joints). Their 12 clips stay cell-batched |
| **foot-complete** | — | When every fixed and forefoot group has closed: all fixed groups become one set, all forefoot groups another. Ring, adapter and six actuator bodies stay separate. That is about 10 rigid mesh sets plus harnesses |

When all five shells are closed, the existing enclosure rule drops the hidden
internals from rendering.

## Pacing

- **737 placements in the foot design, 508 of them bolts and washers.** About 300
  are bench work (273 in the actuators) and 437 are rig work.
- **Every bolt and every washer is its own placement** (Q4, closed). A manual
  step groups a joint's identical set into one page; that groups pages, it
  doesn't pre-join parts. No set run-down, no bolt carrying its washer.
- Rough time at the default: ~700 pocket placements at ~5 s, ~45 two-hand
  fetches at ~25 s, one crane ride and 20 rig motions come to **about 75–85 min**
  plus about 25 m walks between the benches and the rig. This is the estimate;
  the playtest needs a per-stage timer.
- **Interludes** break up the three identical drive builds: pitch after the core,
  roll after the hinge, forefoot after the wiring.
- **The opening is hardware-heavy:** 10 nut plates with 20 keepers and washers
  under bare rails.

## Transfer to the leg rig

1. RAISE from HANDOVER to B5's travel height.
2. TRAVEL to the leg rig.
3. TURN 90° so the keyed adapter flange faces the shin's landing position.
4. SEAT (T04) at the shin's landing position on the leg rig. The foot design's
   installs end here.
   The actuators sit at neutral and the screw drives are self-locking, so the ankle
   keeps its pose.
5. The leg design lands the shin on the adapter key (S01), fits the four shin
   bolts (S02), brings the tailstock IN onto pallet #1's lug pins (S03) and
   mates the parked FA-605-L plug.
6. WITHDRAW (T05, after leg S02 and S03): the sole support draws its back bolts,
   withdraws by B5's stroke and lowers below 1.0 m, leaving the pallet on the
   tailstock. The rig returns home under the portal carriage.
7. RECOVER (T06, after leg D02; since D01 the tailstock has held the pallet 0.6 m
   off the sole): tailstock IN returns the pallet to the seat pose, the rig runs
   in and shoots its back bolts, tailstock OPEN backs the fork off, and the rig
   parks the pallet as before S10.

**Right foot:** it stays a prepared delivery on **sole pallet #2** (Q7), the same
pallet type. The existing ridden crane trip lands pallet and foot on the foot
carrier; the crane lifts the pallet by its own lugs, so the armoured foot needs no
crane contacts. The carrier bolts the pallet's back, makes its 90° turn under the
parked-high carriage and presents the pallet's lug pins to the tailstock fork,
which must be empty (T06 done). After leg S03-R's tailstock IN the carrier draws
its back bolts, withdraws, lowers and leaves. Pallet #2 stays on the tailstock: there is no removal
trip.

## Model requirements (for the Astra foot run)

- **One object per instance**, named by part number. One Blender collection per
  merge group, parented by body:
  - rear body;
  - forefoot, about X through H;
  - ring, about C on X;
  - adapter, about C on Y;
  - base and rod bodies for each actuator.
- **Jaw zones free of features:** rear-rail outer faces Z240–440 at Y−300 ±100
  and Y+1000 ±100, and forefoot-rail outer faces at Y1650 ±100. No clips, bolt
  heads, brackets or outboard rail details there. (The LG-01 rail has outboard
  features out to X±0.715.) The shells may cover these zones; they go on after the
  jaws open.
- **Contact pads:**
  - crane: flat pads of at least 120 mm on both cradle cheek tops and the
    outrigger node;
  - prop: three flat pads under the ring and one under the adapter;
  - sole pallet (on the sole support): the pads' flat undersides land in its
    seats, and two twist-lock bores in each pad's underside take its locks.
    Modelled in the FA-02 shells (r1 review): on bosses on the pad's lateral
    centreline, an oblong slot 65 × 125 mm (long axis fore-aft) with a 15 mm
    lead-in chamfer, opening 30 mm up into a Ø140 mm turning cavity that ends
    70 mm above the pad face. No further locating features are needed: the
    pallet's seat pockets locate on the pads' outlines, and its twist-lock heads
    (60 × 120 mm) locate in the slots.
- **Integral locating spigots** on the carriers and **hang lips** for the pads, so
  they hold on a vertical wall before their bolts. These are features, not parts.
- **Guard/plate seam:** clearance, no overlap. LG-01 has 18 overlapping triangle
  pairs per guard.
- **Adapter + roll bushings + clevis D** fit the 0.55 m stand sphere.
- **Main harness:** loops pass behind the adapter in the ring opening; check the
  ~40 mm pinch at ±10° roll.
- Actuators at neutral length: 721 / 558 / 612 mm eye to eye. Shells carry their
  captive bolts as separate objects.

## Verification plan (for implementation)

- **Data audit:** port the design's coverage check to the game data. It
  reconciles every object, every hardware use, the prerequisites, the prepared
  mounts and merge membership, and reports cross-manual prerequisites
  (`leg:S02`); it passed on 2026-12-20
  (`python3 design/game/build-checks/check_foot_steps.py .`). Every installation slot maps to one CSV object, and stock is
  conserved.
- **Variants:** compatible copies swap and stay interchangeable: pad pairs,
  FA-221-B / 222-B / 526-B / 527-B, FA-528, FA-305, FA-607, hardware. Wrong variants
  are rejected: FA-100-A/B, FA-104-A/B, FA-107-A/B/C, FA-220-A–F, FA-230-A–F,
  FA-221-A vs B.
- **Rig mechanical tests:**
  - every interlock refuses with its reason;
  - the ROLL sweep is guarded, waits and resumes;
  - each ghost turns green within its tolerance and captures;
  - each pose saves at rest;
  - the handover never leaves the foot unsupported;
  - pallet #1 passes sole support → tailstock fork → sole support (T05, T06)
    and is never unheld.
- **Rendering fixture:** groups close in any order and reopen on undo across the
  bench → rig boundary.
- **Human:** walking, reach (the 1.8–2.0 m band), rendered review and playtest
  belong to the user and run only when asked.

## Open questions

**Closed:**

- **Q4a/Q4b. Fastener pacing.** User decision 2026-12-20: one at a time for now;
  revisit after timing the first playable slice. Every bolt and washer is picked
  up and placed individually: no hold-E set run-down, no bolt carrying its washer,
  no pattern drive. Shared with the leg (Q1) and hip designs.

**To confirm in playtest:**

- **Q5. Heel-pad bench prep retired.** All six pads are sleeved in place,
  because four of them exceed the stand sphere and one rule is clearer.
- **Foot Bay → foot rig.** The rig now plays the bay's role (see above).
- **Q3. FA-605-L fitted inside the foot.** Settled by the cross-component rule:
  the box socket is under the upper plate. It reverses the old "fitted during the
  leg build"; the leg keeps the plug mating.

**Settled by review:**

- **Q1.** Cradle-only crane.
- **Q2.** Floor-level jig, no deck.
- **Q6.** First-motion check later, as a scripted sweep.
- **Q7.** Right foot on a sole pallet. Holder Revision 3: pallet #2 rides the foot
  carrier to the tailstock fork and stays there; no removal trip.
- **Q8.** No dark ankle cover part; get the dark read from finishes (see the
  [sheets README](images/README.md#resolved-for-modelling)).
