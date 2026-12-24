# Hip assembly

Last updated: 2026-12-20

[Design index](../../ROBOT_DESIGN.md) · [Shared design rules](../global.md)

Connected assemblies and clearance checks: [thigh and hip](../legs/thigh-and-hip.md), [chest and cockpit](chest-and-cockpit.md), [backpack, power, and cooling](backpack-and-power.md).

Dimensions and reference pose: [shared proportion layout](../proportions.md#torso-and-backpack).

> **Silhouette revision, 2026-11-01:** the [approved whole-robot silhouette](../../models/silhouette-mannequin/README.md) changes this component's envelope: fixed hip assembly armor 3.60 m wide (was 3.00); front hip guards reach down to Z 7.85 over the thighs. Revised values are in [proportions](../proportions.md).
>
> **Look-demo revision, 2026-12-20 (working):** the section below adds the armour
> layout read from the approved turnaround, a full parts breakdown
> ([hip-components.csv](hip-components.csv)) and a player build of the hip on the
> heavy module rig. Where it disagrees with the 2026-10-24 sections, it governs.
> Joint datums, ring retention, the three-cylinder drive and the waist mechanism
> are unchanged.

## Look-demo revision — 2026-12-20

Working choices for the [look demo](../game/look-demo-plan.md), made under the
user's delegated design authority and awaiting concept sheets and the user's
review. Robot coordinates as below (X right, Y forward, Z up, metres; `s=±1`).
The turnaround positions were read at its calibrated scale, about ±0.2 m
horizontally and ±0.4 m vertically, so the sheets will settle exact outlines.

### Armour layout

The approved turnaround shows a fuller hip than the 2026-10-24 text: long front
guards over the thigh tops, a central front plate over a gunmetal crotch block,
outer side plates beside the thigh tops, a three-panel rear skirt and gunmetal
caps over the socket housings.

| Part | Working bounds | Fixing and removal | Finish |
| --- | --- | --- | --- |
| PV-500-L/-R front guards | X `s×(.37..1.70)`, top Z10.35 on the hip front face Y+.90, hanging to Z7.85 and sloping forward to Y+1.08 (look demo as modelled 2026-12-21: 93 mm thick at the top rising to 141 mm below Z9.0, front face to Y+1.18, top notched to Z10.24 at the hinge brackets, PV-501 at Z9.72..10.20) | Transverse top hinge (PV-502 brackets, PV-503 spring-return pin). The thigh pushes the guard forward when it swings; a detent holds it 70° up for service | Ivory with a bolted ochre top panel PV-501 (Z9.85..10.35) |
| PV-505 central front plate | X±.32, Y+.92, Z9.45..10.35 | Four captive M24 into the pedestal front | Ivory, small red marking |
| PV-105 manifold housing (crotch block) | X±.32, Y−.40..+.80, Z8.95..9.75 | Bolted under the pedestal and to the crossbeam; houses the PV-400 manifold | Gunmetal |
| PV-510-L/-R outer hip plates | \|X\| 1.84..2.20, Y±.50, Z9.00..10.35 | Upper hinge PV-511 opening outward 65° with a latch | Ivory |
| PV-520 rear centre skirt | X±.60, Y−.90..−1.00, Z8.95..10.45 | Four captive M24 into the crossbeam | Ivory, two dark slots |
| PV-521-L/-R rear side skirts | X `s×(.60..1.62)`, same Y and Z, ochre bevelled outer corners | Four captive M24 each; they are the rear cylinder service covers | Ivory, ochre corner |
| PV-530-L/-R socket housing caps | X `s×(1.24..1.81)`, Y±.45, Z9.85..10.40 | Four captive M24 each, over the socket crown, clear of the lifting eyes at Y±.70. The housing bolts at Y−.60 stay outside the cap (corrected 2026-12-20) | Gunmetal with ochre edge band |

The outer plates are larger than the confirmed design's "small hinged outer hip
plates": they follow the approved turnaround. The fixed armour (central front
plate, crotch block, rear skirt, caps) stays within X±1.80 × Y±1.00; the hinged
guards and outer plates are outside the 3.60 m figure, as the proportions define it.

Clearance against the widened thighs (2.15 m, 0.20 m apart; see
[proportions](../proportions.md#legs-and-feet)), at neutral and at the articulation
limits above, point estimates only:
- Front guards: the thigh front is about Y+1.00 at Z8.0. At +15° forward swing
  it moves about 0.31 m forward, which turns the guard about 8–10° on its top hinge;
  allow 35° of free swing.
- Outer plates: the thigh's outer top corner (about |X|2.11, Z8.5) reaches Z8.79
  at +15° splay, 0.21 m below the plate's lower edge.
- Rear skirt: forward swing moves the thigh's rear top forward and down, away
  from the skirt. Backward swing brings it closer: measured on the look-demo
  armour (2026-12-21) the skirt–thigh gap is 0.444 m at rest, 0.281 m at −10°,
  and 0.212 m worst over the full range — still ample.
- Crotch block: the inner thigh faces stay at X±.10 below Z8.51; the block
  bottom is Z8.95.

A full sweep with real solids remains required (item 2 of the review list below).

### Waist bands

Two gunmetal bands enclose the waist mechanism under the chest's abdomen
segments. The fixed band PV-540/541/542-L/-R is 2.20 W × 1.60 D, Z10.40..10.70,
on the pedestal and baseplate. The moving band PV-550/551/552-L/-R is on the
cradle, Z10.75..11.25, and follows yaw and lean. Both bands have the same
2.20 × 1.60 plan outline. The 0.05 m break between them is the articulation gap;
no plate bridges it. The hip owns the moving band (decision 4 below).

**Lean relief (2026-12-20).** With a flat lower edge, the moving band's front and
rear panels dip `0.80 sin θ` about the lean axis (Z10.90): the gap closes at 3.7°
of lean and the band ends sink 0.087 m into the fixed band at 10°. No plan offset
avoids this, because ±25° yaw makes the two outlines cross anywhere; lowering the
fixed band's ends fails for the same reason. So the moving band's lower edge
follows the lean:

- **Side panels PV-552-L/-R:** lower edge flat at Z10.75 for |Y| ≤ 0.18, then a
  straight rise to Z10.86 at |Y| = 0.80 (about 10°). In side view this is a long
  chamfer on both lower corners of the upper band.
- **Front and rear panels PV-550/551:** lower edge Z10.86, so these panels are
  Z10.86..11.25.
- The fixed band PV-540–542 is unchanged (Z10.40..10.70, flat top).

At neutral the visible gap is 0.05 m over the middle of each side, opening to
0.16 m at the front and rear. Clearance to the fixed band (and to the pinion,
top Z10.68) is at least 0.021 m everywhere at ±10° lean, at ±25° yaw and at both
together; at zero lean it stays 0.05 m at any yaw. These figures sweep both 0.06 m
shells (yaw 0.5°, lean 0.25° steps).

**Access windows (user decision 2026-12-20).** Three framed openings, cut into the
panels (no new parts), each with a 0.03 m bevelled frame recessed into the panel
(nothing stands proud of the band face) and no cover.
They let the hip be finished on the rig before the chest arrives:

| Window | Panel | Opening | Serves |
| --- | --- | --- | --- |
| Yaw lock | PV-540, front face Y+0.80 | X±0.15, Z10.44..10.67 (0.30 × 0.23) | PV-303 at `(0,+.70,10.57)`: reach the handle from the bridge and let the vertical pin travel. Pin and handle stay below Z10.70 engaged and withdrawn, so the leaning front panel (lowest Z10.72) clears them |
| Coupling and lean pin, right | PV-552-R, side face X+1.10 | Y±0.28, Z10.80..11.22 (0.56 × 0.42) | Coupling set PV-404 at `(+.80,0,11.15)`, its 0.18 m outward withdrawal and the hand; lean index pin PV-313 on the lean axis `(+.92,0,10.90)` |
| Coupling, left | PV-552-L, side face X−1.10 | Same outline, mirrored | Coupling set PV-404 at `(−.80,0,11.15)`. Same size as -R so the sides match |

The side windows move with the cradle, as do the couplings. The lean pin sits on
the lean axis, so the window turns about it during lean: the sill stays 0.10 m
from the pin axis, which leaves 0.02 m around a pin head up to Ø0.16. The
coupling axis is 0.07 m below the window head, so the R0.10 hand envelope is
0.03 m short at the top; the walked check decides whether the head rail becomes
an open notch. Rails of at least 0.03 m stay above and below every window (the
side panels' lower edge is Z10.75..10.77 across the window, inside the flat part
of the lean relief), and the captive screws sit at the panel ends, clear of the
openings. The windows remove material only, so the lean clearances above stand.

### Parts breakdown

[hip-components.csv](hip-components.csv) lists every part: 74 rows, 598
physical objects including 456 hardware items (the prepared PV-200 cylinder row
is an assembly of PV-201 to PV-209 and is not counted twice). Existing game
part numbers are kept (PV-100, -110, -120, -130, -200, -300, -310, -320, -330
and their hardware). Changes: the socket housings become a handed pair PV-110-L/-R
as the 2026-10-24 text already requires. The cylinder cartridge is broken down
so it can be a bench build like the foot's pitch actuator.

Hardware allocation:

| Connection | Hardware |
| --- | --- |
| Pedestal to crossbeam | 8 × PV-H36120 + W-36 |
| Braces, both ends | 8 × PV-H36120 + W-36 |
| Socket housings to crossbeam | 4 × PV-H36160 + W-36 (unchanged) |
| Liners into housings | 16 × H-12040 + W-12 |
| Baseplate to pedestal; bearing base ring; upper ring to yoke | 12 + 24 + 24 × PV-H24080 + W-24 |
| Pinion drive, yaw stops, trunnion caps | 4 + 4 + 8 × PV-H24080 + W-24 |
| Lifting-eye outriggers | 16 × PV-H24080 + W-24 |
| Manifold housing; guard hinge brackets; outer-plate hinges | 4 + 8 + 4 × PV-H24080 + W-24 |
| Keys, lean stops, guard top panels | 8 + 4 + 8 × H-12040 + W-12 |
| Fixed armour, caps, waist bands | 40 × S-24090 captive + W-24 (S-24090 is the leg's shared captive M24×90; H-12040 is the shared M12×40, renumbered 2026-12-20) |
| Ring retention, stop cages, eye pins | unchanged; each eye pin carries its captive keeper (one object, PV-K60/PV-K40 folded in 2026-12-20) |

### Building the hip on the heavy module rig

The hip is no longer delivered as one prepared block. The player builds it on
the heavy module rig, then cranes it to the gantry as before. Order, with
supports and access:

1. **Frame.** Crossbeam PV-100 into the rig's source clamps (its horns carry the
   gantry bearing patches; the rig uses the pads under the beam centre). Pedestal PV-101 on top: 8 bolts. Both braces PV-102-L/-R: 2
   bolts each end. Four lifting-eye outriggers PV-104: 4 bolts each.
2. **Sockets.** Housings PV-110-L/-R onto the crossbeam saddles: 2 × M36×160 each
   from above (keep the Ø.16 tool access). Liners PV-111: 8 screws each. Parking
   catches PV-115 onto the clevises.
3. **Keel and services.** Manifold PV-400 into the manifold housing PV-105, which
   bolts under the pedestal: 4 bolts. Hip service blocks PV-401 on the housing
   fronts.
4. **Rotary bearing.** Baseplate PV-103 on the pedestal: 12 bolts. Bearing PV-300
   lowered by the crane: 24 bolts through the base ring. Pinion drive PV-301: 4
   bolts. Yaw stops PV-302: 2 bolts each. Engage the captive yaw lock PV-303.
5. **Yoke and cradle.** Yoke PV-310 onto the upper ring: 24 bolts. Trunnion
   bearings PV-311 into the yoke; cradle PV-320 lowered onto them by the crane;
   trunnion caps PV-312: 4 bolts each. Lean stops PV-314. Lean cartridges PV-330 with
   their 4 pins and keepers. Engage the lean index pin PV-313. Chest keys PV-321:
   2 screws each.
6. **Waist services.** Service cassette PV-403 through the bearing opening; chest
   coupling sets PV-404 on the cradle sides.
7. **Armour that doesn't block the legs.** Central front plate PV-505, rear centre
   skirt PV-520, socket caps PV-530-L/-R (after the housing bolts), fixed waist band
   PV-540–542, moving waist band PV-550–552. Leave front guards, outer plates, rear
   side skirts, rings, stop cages and cylinders off for ball entry and underside
   work.
8. **Delivery.** Confirm yaw and lean locks; crane to the gantry, seat, clamp and
   release (unchanged).

At the gantry, each leg follows the existing sequence (ball entry, ring halves
and bolts, stop cage, three cylinders with pins and locks, services, rail
withdrawal). Then the rear side skirts PV-521-L/-R, the outer plates PV-510-L/-R
and the front guards PV-500-L/-R with their top panels go on. Guards may wait until
both legs are docked.

The player bench-builds all six hip cylinders before the leg sequence needs
them; each cartridge is barrel PV-201, gland PV-202, rod PV-203, eyes PV-204/205, valve block
PV-206, index rail and pin PV-207/208, collar PV-209 and hose pair PV-402.

### Decisions (user, 2026-12-20)

Chosen on the [hip decisions page](https://claude.ai/artifact/Gort9X8PN1uHenTvsxeq5E):

1. **Front guards hinge at the top.** The thigh lifts the guard as it swings; it
   also swings up for service. This replaces the 2026-10-24 outboard service hinge.
2. **Outer hip plates at the turnaround's size,** |X| 1.84..2.20, Z9.00..10.35,
   replacing the confirmed design's "small" plates.
3. **The player bench-builds all six hip cylinders** (PV-201 to PV-209 and the hose
   pair, about 60 parts in all).
4. **The hip owns the upper waist band** PV-550–552: it is built on the rig with
   the rest of the waist, so the hip looks finished on the gantry before the chest.
5. **Band access windows** in PV-540 and PV-552-L/-R over the yaw lock, the chest
   couplings and the lean pin (see [Waist bands](#waist-bands)). Features of the
   panels, no new parts. The moving side panels are not deferred to the chest stage.
6. **Bolts one at a time.** User decision 2026-12-20: one at a time for now;
   revisit after timing the first playable slice. Every loose bolt and washer is
   picked up and placed individually; no set run-down or pattern drive.

**Hip before or after the first leg (corrected 2026-12-20).** Today's game does
not allow either order. The crane offers only the first waiting load in
`crane.order`, and the hip is first, so the leg's crane trips wait until the hip is
delivered. The leg rig's hip lamp also reads green while the hip is clamped on the
heavy module rig. Two code fixes, in progress, make the order free: the crane
chooses among waiting loads whose source is ready and whose receiver accepts, and
`rise+` requires the hip secured on the gantry, not on the rig. Once both land, the
player may build the left leg before, during or after the hip, and only the leg's
rise waits for the delivered hip.

The stage chain (stage picker and `--stage`) stays one linear path. It must
guarantee:

1. Each stage starts exactly where the previous stage ends.
2. `pelvis` starts with the rig milestone `rig_built` complete, both waist locks
   in and no gantry work fitted. The hip can't fly before `rig_built`, because the
   rig's source check refuses the lift.
3. `left_leg_build` starts with the hip secured on the gantry (unchanged).
4. `hip_cylinders_a` ends with three ready cartridges on the jig before
   `left_leg_dock`. `hip_cylinders_b` starts with the jig empty, so it follows
   `left_leg_dock`.
5. `hip_guards` starts with both legs secured and both thigh front plates (LG-200)
   fitted.
6. Every new crane source and receiver is gated by data (source ready, receiver
   accepts), so no waiting load can block another route.

The full sequence is in the [hip build design](hip-build-design.md).

### Concept sheets

Approved by the user 2026-12-20: [assembled](images/pv01-assembled.jpg),
[armour exploded](images/pv01-armor.jpg), [structure](images/pv01-structure.jpg)
and [hip cylinder](images/pv200-cylinder.jpg). They govern the hip's look; this
spec governs dimensions and part identity where they differ. Known drawing errors
are listed in the [register](images/README.md).

## Confirmed design

### Interface and armor

- The hip assembly belongs to the torso assembly.
- Each hip assembly hip socket receives the ball at the top of its corresponding leg.
- Each socket retains its ball with a bolted, removable two-piece ring around the ball's neck.
- Two short front hip guards overlap the tops of the thighs.
- Small hinged outer hip plates attach to the hip assembly.
- Keep these guards compact enough to preserve humanlike proportions and leave the upper thighs visually prominent.
- Preserve the narrow mechanical gap above each thigh's armor.

### Hip assembly frame

- A braced structural bridge connects the left and right hip socket housings.
- The two socket housings are separate components bolted onto the frame.
- The waist mount sits above the center of the bridge.
- The working frame and socket attachment below develop this concept; they do not change the established ball/ring retention.

### Hip actuation

- Compact angled linear actuators with jointed ends connect hip assembly brackets to attachment lugs below each hip ball.
- Most of each actuator is sheltered behind the hip guards; short rod sections remain visible through the gaps.
- Accessible removable pins at the thigh connections allow the actuator connections to detach when removing a leg.
- The user's direction is to reserve hydraulics for larger leg joints, including the knees. The selected working interpretation below uses three double-acting hydraulic cylinders per hip, retaining the ball's three rotational degrees of freedom.

### Waist connection

- A rotary waist bearing allows the chest to turn relative to the hip assembly.
- A forward/backward pivot sits above the rotary bearing, allowing the chest to lean independently of the hip assembly.
- Both mechanisms belong within the torso assembly.
- The working layout below selects movement limits, drive packaging and the chest receiving connection without changing these two joint concepts.

## Working interface specification — 2026-10-24

These are numerical design choices made under the user's delegated design
authority. Confirmed joint concepts and main proportions above remain in force.
This is a dimensioned design and assembly contract, not a load certification,
solid-model clearance result, implemented manual or inspected game presentation.
The [active workshop plan](../game/final-assembly-plan.md) owns equipment geometry;
its platform levels must accommodate these robot connections.

### Coordinates, ownership and delivery state

Use robot **X right / Y forward / Z up**, metres. Neutral hips are
`H = (s × 1.10, 0, 9.20)`, where `s=+1` is right and `s=−1` is left.
The waist bearing centre is `(0,0,10.50)`. For workshop comparison only,
`world=(13+X, 1.4+Z, 26−Y)`. World vertical Y11.90 is the bearing centre;
the chest seating plane is **robot Z11.30 / world Y12.70**.

The torso owns bridge, socket housings/liners, hip retaining rings/hardware,
hip assembly-side cylinder brackets, six hip cylinder cartridges and their removable
pins, waist mechanisms, service disconnects and hip assembly guards. The legs own their
integral balls/necks/spars, cylinder lug carriers, stop tongues and leg service
tails. The chest owns its lower flange and connecting bolts/washers; the waist
owns the receiving seats, keys and captive threads. Equipment supports and
crane cables never become robot parts or additional assembly inventory.

Prepare bridge, both sockets, rotary bearing and lean mechanism together on the
heavy module rig. Leave hip retaining halves, cylinders, stop-cage closures and hip
guards off for upward ball entry and underside work. Engage both waist neutral
locks. The prepared delivery envelope is X±2.01, Y−.90..+.90,
Z8.49..11.42 including the prepared upper cylinder clevises and parking catches.
The earlier X±1.78/Z8.85 lower bound covered the socket flanges but omitted those
descending brackets. This is a handling-envelope correction, not wider hip assembly
armor. Supply loose connection items separately. Chest preparation and its
fitted cockpit remain a distinct later crane load.

### Bridge, socket housings and gantry contacts

Retain a rear crossbeam PV-100 centred `(0,−.65,9.70)`, .30 deep × .26 high
(Y−.80..−.50, Z9.57..9.83), developing the leg journey's rear bridge rather than
putting a solid beam through the balls. It is **3.60 long (X±1.80)**: past the
socket pockets (edges X±1.33) it carries two **gantry horns**, X±1.35..±1.80,
Y−.47..−.80, same Z (revised 2026-12-20 by the
[leg holder and gantry grip](../game/leg-holder-and-gantry-grip.md#bearing-horns-on-pv-100-m4-revised),
Revision 3). Each horn's front stops at Y−.47, .02 outside the socket cap (Y±.45)
and .10 outside the R.53 bowl sphere. The horn's rear end face shows in the rear
window (X 1.62–1.80). A central box pedestal occupies X±.24, Y−.50..+.25,
Z9.75..10.35; two separate diagonal braces run from `(±.52,−.65,9.80)`
to `(±.42,+.25,10.35)`, within .18-wide/.18-deep swept member envelopes. Each
foot envelope (|X| .43–.61) stays inboard of the heavy module rig's clamp zone
(below) and well clear of the socket pockets (X±.87..±1.33) and the inner housing
bolts' Ø.16 tool tubes (axes X±.95). Corrected 2026-12-20: the earlier `±.95`
foot sat in the pocket on the inner bolt axis, and `±.85` would have landed on the
rig's top jaw contacts.
The rotary baseplate sits at Z10.35..10.41, X±.73/Y±.73. Brace/frame joints
are made at the workstation before the bearing covers them. They remain a frame
subassembly; their detailed weld/bolt fabrication is outside this interface pass.

Each socket's rear saddle has a horizontal structural seat at Z9.74, centred
X=`s×1.10`, Y−.60, with a .46-wide × .30-deep tongue into an open pocket in
the crossbeam. Integral transverse shear keys take lateral load. Two downward
M36×160 bolts and two 6 mm washers per housing have axes
`(s×1.10±.15,−.60)`; a .06 bridge cap leaves approximately .094 thread
engagement. Keep Ø.16 tool access above these axes while the waist frame is being
built. Left/right housings with integral cylinder-bracket roots are a **mirrored
pair**: their three roots are reflected in X while both saddles stay rear. Their ball,
liner, ring and ring-bolt interfaces are identical. The small leg-journey contextual rear
blocks/four M24×90 representations are historical simplified construction, not a
validated hardware schedule for the finished hip assembly. This new housing attachment
does **not** alter the leg journey's four M24×140 ring bolts per hip.

**Gantry contacts (Revision 3).** Two gantry bearing patches on the horn
undersides: X±1.66..±1.80, Y−.47..−.80, Z9.57 (.14 × .33 = .046 m² each), world
centres `(11.27/14.73,10.97,26.64)`. Each takes a bearing nose with a Ø.06
locating dowel. Four pin-locked hooks on tension posts close on hold-down faces on
the horn tops (Z9.83) at X±1.70..±1.80, Y−.62 and −.80; posts at robot
(±1.94,−.62) and (±2.06,−.80). Bottom seats carry weight; the hooks prevent
lift, slide and overturning, and are a rated primary path. Operate the handles
(levers under each arm at Y−1.55/−1.75, X±1.90) from the closed 8.4 m rear leaves
at world (11.1/14.9, 8.4, 28.0). Delivery: the crane carries the hip rearward at
datum world Y11.9, 1.30 above its seat, jaws open, then descends vertically; only
the horns come down over the noses. Full member bounds, stances and the crane
approach are in the
[leg holder and gantry grip](../game/leg-holder-and-gantry-grip.md#arms-bearing-heads-jaws-and-handles).

**Contact rule:** gantry contacts only at |X| 1.66–2.10, Y≤−.47, Z9.25–10.05;
inboard of |X| 1.66 only the heavy module rig, with hip datum (3.25,1.20,13). Its
**clamp zone** is |X| .53–.81, Y−.83..−.45, Z9.47–9.93: bottom pads under the
crossbeam at `(±.65,−.65,9.57)`, .24 X × .26 Y, and four top jaw contacts at
X±.72, Y−.55 and −.75 (.18 X × .16 Y, Z9.83). Only plain PV-100 material lies
inside either zone. The housing
crown under the socket cap (X 1.35–1.81, Y−.45..−.50, Z9.41–9.83) holds only horn
material.

**Pitch couple.** With the centre of gravity of hip, legs and later torso at
Y_cg 0, the aft hooks (Y−.80, lever .33 from the patch front edge) carry 1.42 W in
tension (.71 W each, rated 1.0 W each) and the front edge bears 2.42 W; .2 W at
Y_cg −.2; none for Y_cg ≤ −.47. **The gantry is the crossbeam's design case:**
the centre moment ≈ (W_upper/2)·1.80 + W_leg·.70 on the gantry, against
(W_upper/2)·1.10 standing on the legs in service.

Four structural lifting eyes are centred `(±1.15,±.70,9.95)`, each with a clear
Ø.10 rigging hole and a .16-radius attachment working volume. They sit on short
side outriggers from the bridge above each socket, separate from the ball entry.
A spreader with attachment corners X±1.35/Y±.90 keeps rigging outside the waist's
X±1.10/Y±.80 envelope; allocate at least .45 m between upper keys and the
spreader underside. Source fixture pads use the same crossbeam bearing patches
and release only after all lifting attachments take load. At the gantry, both
seats and all hold-downs plus engaged waist locks are required before rigging
release. Retain access to lifting eyes from front/side landings after seating.

### Established hip seating and structural retention

The [implemented structural interface](../game/leg-prototype-interface.md#hip-retention)
remains authoritative here:

| Feature | Robot/hip-relative working geometry |
| --- | --- |
| Integral leg ball / neck | Ø.900 / Ø.300; neutral ball centre H |
| Socket bowl | Spherical inner radius .456, outer .530; lower entry radius .460; lower flange entry radius .490 |
| Retaining halves | Two identical semicircular PV-120 halves, .080 thick, inner/outer radii .300/.680; Z=H.Z−.430..H.Z−.350 |
| Ring bolt axes | Four at 45°,135°,225°,315° on R.575 in XY; Ø.026 clearance bores |
| Ring hardware | Four upward M24×140 and four .004 washers per hip; .080 ring plus .004 washer leaves .056 engagement in the .070 socket flange |
| Ball approach | Upward along +Z, ring and later stop cage absent; final .12 m guided seating stroke after ball/entry axes coincide |

These halves remain interchangeable by 180° rotation, including across hips;
their installed pose and consumed physical identity remain separate. Do not pool
M24×140 ring bolts with the leg's M24×100 fork bolts. Washers of the established
LG-W24 type remain shared compatible stock. Preserve each ring bolt's underside
approach: reserve R.08 about its vertical axis from Z=H.Z−.65 to H.Z−.43.
New descending brackets stay at radial distance ≥.76 through this height and do
not cover the ring bolt circle. Either retaining half may be installed first.
The ball is retained only after both halves and all four washer/bolt pairs.

For the finished joint, structural retention and independent pose support are
separate conditions. Keep the leg rail engaged through cylinder installation and
engagement of the three cylinder neutral locks described below. The leg journey's earlier
structural-only holder-release endpoint used prototype mechanical restraints; it
does not establish that an unpowered freely swivelling ball supports a finished
leg pose.

### Hip articulation and mechanical limits

Select forward/back swing **+15°/−10°**, outward/inward splay **+15°/−6°**,
and thigh twist **±10°**. Combined swing is limited to a **16° cone**, so both
15° maxima cannot occur together. For the right hip, apply
`R=Ry(−splay) Rx(forward) Rz(twist)` about H; mirror X for the left hip.
The cone test is `acos(cos(forward) cos(splay))≤16°`; twist is about the
resulting leg axis. Cylinder calculations below used the stated explicit R sequence; authored
poses must preserve that sequence rather than mixing Euler conventions.

The authoritative ring is the limiting inherited geometry. At its lower face,
the tilted neck requires approximately
`.43 tan(16°)+.15/cos(16°)=.279 m` radius, leaving .021 m inside the .300 hole.
At roughly 18.3° it uses the full aperture. Wider walking strides cannot be
promised without changing the confirmed structural interface; this pass keeps it.

A removable split stop cage sits below the retaining ring, Z=H.Z−.82..−.60,
outer radius .46. Its conical bearing lip has radius .335 at Z=H.Z−.620,
meeting the bare neck at approximately 16° before it reaches the ring. A
leg-owned collar below that lip occupies Z=H.Z−.76..−.72, with .160 body
radius and two tongues reaching .220. Its swept tongues engage spherical side
windows in that cage to limit twist; do not put a .300-radius collar through the
.335 lip. Lower cage openings widen around the tilted collar.
The window flanks follow the permitted tilted-neck sweep with ±10° twist, rather
than using flat vertical slots that would bind during splay. The cage comprises
two identical halves, joined by four M12×60 bolts/four washers after ring
retention; it is a stop/guard, **not a second structural ball retainer**. Leave
its seams and bolts visible below the ring until the final guard step. Actual
flank contact and ball/neck transition clearance need the future solid sweep.

The robot workshop specifies four front-facing seam ears at hip-relative X±.520,
Z−.650/−.770, with bolt axes along robot Y. The cage body retains radius.460;
these local ears extend to |X|.545, inside the existing ring footprint. This puts
an R.040 front tool tube outside the cage body; burying the screws at radius.400
would leave solid cage material in front of their heads. Each seam has a.028
clearance ear and a.028 tapped ear plus a.004 washer for the M12×60 joint.

### Three-cylinder hydraulic hip drive

The robot workshop now represents both stop cages, six complete PV-200 cartridges,
twelve PV-P60220 eye pins with captive keepers, and six operated captive neutral
locks. It uses the centres below, prepared upper hooks and lower clevis rests,
and physical hand-carried stock. Its assisted seating captures both eye rests in
one placement before the upper/lower pins; independently guiding the lower eye
and folding the parking catches are deferred mechanism detail. Holder release
requires all mounting hardware and all three locks. This is mechanical/model
evidence; shelf carrying, hook visibility and pin/lock access await human play.

The inherited leg-journey socket's simplified rear gusset moves up0.06 m, preserving the
ball and ring datums while clearing the final docking approach. The supported
turn also lowers0.30 m before upright docking to pass below the rear parking hook;
the [shared route](../game/final-assembly-plan.md#shared-limb-workshop-with-different-departure-routes)
records that correction. This does not certify the finished housing or actuator.

Three non-coplanar, double-acting cylinders control the three ball rotations.
One or two cylinders would leave at least one unrestrained degree of freedom;
six antagonistic cylinders add bulk without being needed for this working
double-acting layout. Each complete cartridge includes barrel, rod, spherical
eyes, local load-holding valves and a positive external neutral index lock.
Pressure supply/return comes from the hip assembly manifold; actuator internals and
force/pressure ratings remain a later engineering task.

Define right-hip-relative upper centres A on radius .78 at angles 0°,120°,240°,
Z−.60, and lower centres B on radius .48 at angles 45°,165°,285°, Z−1.80.
Angles are measured from +X toward +Y. Mirror X for left; do not merely rotate a
right-handed lug carrier into the left leg. Rounded neutral coordinates:

| Cylinder position | A: hip assembly spherical-eye centre | B: leg spherical-eye centre | Removable pin entry/extraction side |
| --- | --- | --- | --- |
| Outer/front | `(+.780,0,−.600)` | `(+.339,+.339,−1.800)` | Robot +Y at both ends |
| Inner/front | `(−.390,+.675,−.600)` | `(−.464,+.124,−1.800)` | Robot +Y at both ends |
| Inner/rear | `(−.390,−.675,−.600)` | `(+.124,−.464,−1.800)` | Robot −Y at both ends |

All coordinates are relative to H, with X mirrored on the left. Spherical eyes
accommodate the axis mismatch between the two parallel pin axes as the leg moves.
Use Ø.060×.220 shouldered pins, Ø.062 clevis bores, .090-wide spherical eyes
inside .094 clevis gaps and .050-thick cheeks. A head at the stated entry face
and a captive cross-keeper at the far face provide removable retention. Each pin
needs .34 m of unobstructed entry/extraction along its stated ±Y side and an R.08
tool/release tube. Keeper operation is from the same service side via a captive
release tab; do not put a loose nut behind the inaccessible cheek.

Hip assembly clevises descend from the socket housing along R≥.76 outside the ring
and end **below** it at H.Z−.60; cylinders never pass through the retaining
annulus. Lower clevises are separate bolted lug carriers on the upper spar,
fitted during leg preparation. Preserve a plain spar/contact/service channel
between them; these lugs do not create a separate hip swivel. Bracket roots and
lug carriers are handed left/right pieces. All six cylinder cartridges, twelve
eye pins and their captive keepers are one compatible type per function: a
spherical eye and an external collar clockable at the workstation allow the same
cartridge to serve all positions and sides.

Select eye-centre length **1.02..1.68 m**, stroke .66, neutral length 1.323 m;
barrel Ø.140, rod Ø.070, spherical-eye outside Ø.160. The closed cartridge's
length budget is .76 for barrel/rod accommodation plus .26 for eyes/end fittings;
this is packaging, not a complete cylinder design. Keep .08 radius around the
actuator centreline and permit at least 30° spherical-eye articulation.

A document-level sample of 5,720 poses, stepping forward/splay by 1° and twist
by 2° inside the stated cone, gave lengths **1.059..1.625 m**. At neutral, the
length-change Jacobian rows are `B×(B−A)/|B−A|`, using rotated B at each pose; its determinant remains
positive and at least .296 m³ over these samples. This supports the chosen three
independent drive directions; it is not a force/conditioning certification or
proof between samples. The sampled right-hip endpoint box is
X−.664..+.851, Y−.784..+.846, Z−1.863..−.600 relative to H; enlarge by .08
for cartridges, fittings and initial guards. Mirror X on the other side. Fixed
armor stays 3.0 W × 1.8 D. The neutral outer hinged guards may reach X±1.96;
the front/rear cartridge bodies remain inside Y±.86. Check moving thigh armor
against the enlarged swept box instead of inflating the confirmed fixed armor.

Each cartridge's **external** telescoping index rail accepts a captive Ø.020 pin
only at neutral length. It bypasses the pressure chamber; never drill a lock
through the working rod. All three positive locks plus both eye pins/keepers of
all three cartridges constrain the unpowered neutral hip pose without crane or
leg holder. Load-holding valves provide hydraulic fault protection but do not
replace these positive workshop locks. Engage locks while the rail still holds
the neutral leg; then release and withdraw the rail. For powered motion
the index pins withdraw to captive parked detents. Reacquire the rail and engage
all locks before any cylinder or ring undo. General knee/ankle restraints remain
their owning components' responsibility.

### Hip services, guards and reachable work faces

Put one four-way service block on each hip assembly housing at
`(s×.78,+.70,9.05)`, facing +Y: electrical power/data, a pair of dry-break
hydraulic supply/return connections and (2026-12-20) a propellant dry-break pair
feeding the leg thrusters. The leg-side matching block is at
`(s×.78,+.60,8.35)`; its leg-owned protected U-loop has 1.45 m free
length ([why](../legs/thigh-and-hip.md)) and .12 minimum bend radius in the front-inner channel. Cylinder hoses
stay on the hip assembly side, two ports per cartridge with local valves, routed around
the housing exterior before crossing into the manifold. No hose crosses a ring
bolt axis, ball entry, removable pin tube or the inner gap between the two legs.
Leave .18 m connector withdrawal and R.10 hand clearance toward +Y. Clips release
before a loop is unplugged; seal caps are captive. Core/power details do not
create duplicate leg harness items.

Two compact hinged front guards cover the hip assembly-side cylinders/services and
overlap the thigh top. Their neutral bounds are each approximately
X=`s×(.45..1.45)`, Y+.76..+.92, Z8.35..9.50; an outboard hinge swings each
70° away from its front service face. Small outer hip plates cover the outer
clevis, approximately X=`s×(1.70..1.96)`, Y±.45, Z8.30..9.35, with an upper
hinge opening outward 65°. Rear cartridge fittings use a removable rear lower
service cover inside Y−.90, Z8.25..9.45. Guard open/closed poses do not authorize
hip movement. Keep guards removed for initial installation; fit/close only after
pin keepers, positive locks, service routing and leak/electrical checks are done.
Upper-thigh channels stay exposed around the rod/lug movement envelope. Final
guard outline and edge overlap require the later armor/solid pass.

Use shared **world deck Y8.40**, with front/rear open inner edges at robot
frontY+1.40 (worldZ24.60) and rearY−1.35 (worldZ27.35),
and standing lines robotY+1.70/−1.65
(world Z24.30/27.65). The eye is world Y10.03 using the current 1.63 m eye
height. Keep the existing leg-journey side finger for ring underside work; front/rear
strips add pin, hose and guard access. With the right leg at world X14.10, lower
pin standing X values are **14.439, 13.636, 14.224** for the table's three
positions. Left equivalents are **11.561, 12.364, 11.776**. The first two
positions use the front strip, the third the rear. Target height is world Y8.80;
their exact target Z values are 25.661,25.876,26.464. Eye-to-target distances
are approximately **1.83,2.00,1.71 m**, inside the 2.35 m interaction reach.
The sight lines cross the strip's open inner edge above world Y9.5, leaving
over 1.1 m above the deck; a floor reaching all the way beneath these pins would
obstruct the work. Pin extraction tubes stop before the deck edge.

Upper A-pin targets are world Y10.00, at right-side X14.880/13.710/13.710,
world Z26.000/25.325/26.675; left X11.120/12.290/12.290. The corresponding
front/front/rear standing lines place them 1.70/1.03/.98 m away horizontally.
At services, stand front world X12.22/13.78, Z24.30: upper/lower block targets
world Y10.45/9.75, Z25.30/25.40 are about1.09/1.14 m from the eye. Front
guard latches target `(s×1.25,+.90,8.80)`; rear-cover latches target
`(s×1.15,−.90,8.65)`, reached from the matching strip. Outer-plate latch
`(s×1.88,0,8.85)` uses the side finger or a front corner; at front standing
X=`13+s×1.88`, worldZ24.30 its reach is about1.69 m. These are exposed-face
reach/line estimates, not a walked visibility or tool sweep result.

Install each complete cylinder **after full ring retention**, with the rail still
engaged. The ordinary elevator shelf carries one cartridge at a time from its
stock/staging point. It remains a finite shelf at the elevator, with no arm
extending toward the hip. The player picks up the neutral-length cartridge with
assisted two-hand carrying and walks along the connected front/rear landing to
the stated service patch. Its upright carrying envelope is approximately
1.49 high ×.24 wide ×.24 deep, including both eyes and parking lugs; keep at least
.90 clear walking width through the 1.20-deep landing strip. The rail continues
to support the leg throughout this carry and installation.

Each hip assembly clevis has two short **integral parking hooks** flanking its upper
eye, with a captive catch. The cartridge's upper-eye housing has two matching
parking lugs projecting along X to ±.11 from the eye centre, clear of the ±Y pin
tube. Lowering the carried upper eye .03 into the hooks seats those lugs; the
catch visibly closes over them. The hooks carry the cartridge's weight and the
catch prevents it lifting or swinging out. Only after this captured state may
the player release both hands and insert the upper pin/keeper. These are local
clevis features, not equipment reaching from the elevator, and do not substitute
for the installed eye pin. Keep the hook/catch envelope within .14 of A and
outside the specified pin axis/tool tube.

The secured upper eye then carries the full cartridge while the player guides
its lower end into the leg clevis. That clevis has an open-top lower-eye rest and
a captive parking gate: the rest bears the eye below its outer rim and the gate
holds the neutral alignment, leaving the pin bore exposed. Hands are free only
once the eye is resting and the gate is visibly closed; fit the lower pin/keeper,
then engage the cartridge's positive neutral index lock. Fold both temporary
parking catches clear into captive stowed detents after both pins and that lock
are secure, so they cannot restrict operational spherical-eye motion. Repeat
all three cylinders, connect services, confirm all three locks, then release/
withdraw the empty rail. The shared crane remains available for chest work.
For local removal, reacquire rail support and close the parking gates before
extracting pins; return the cartridge directly to two-hand carrying from its
captured upper rest, then the shelf. Future solids/player checks must verify
carrying width, parking contact/catch visibility and both hands-free pin stages.

### Waist rotary bearing, lean pivot and actuation

The rotary bearing is centred `(0,0,10.50)`, axis Z, OD1.40/ID.85,
height .18 at Z10.41..10.59. Its stationary base sits on the pedestal; its upper
ring carries the lean yoke. Working yaw travel is **±25°** with replaceable
mechanical stop blocks. A compact electric geared pinion occupies
X+.73..+1.02, Y±.16, Z10.35..10.68 and drives the ring gear; its outer end stays
.02 inside the fixed side panel PV-542-R (0.06 shell, inner face X+1.04).
Corrected 2026-12-20: the earlier X+1.05 overlapped that wall by 10 mm. A brake holds
ordinary unpowered movement; a captive front neutral lock pin gives positive
assembly restraint at yaw0. Its target is `(0,+.70,10.57)`, vertical pin axis.

The lean axis is **X at `(0,0,10.90)`**, .40 above the rotary centre and
.40 below the chest seat. Two trunnions centred X±.78, outside the central
service space, use Ø.16 journals with .12 axial bearing length. Select
forward/back lean **±10°**, with paired yoke stops. The upper cradle and all
chest/core/backpack/head geometry follow this pivot after yaw. Two identical
hydraulic lean cartridges have lower eye centres `(±.66,+.50,10.65)` on the
rotating yoke and upper centres `(±.66,+.52,11.12)` on the cradle. Neutral
eye distance is .470; at ±10° it is .380/.558. Select .36.. .58 travel,
.22 stroke, Ø.10 barrel, Ø.04 rod; spherical-eye/pin detail follows the hip
principle at a smaller family size. Their positive external neutral locks engage
for chest handling. A captive lean index pin also enters from +X at
`(+.92,0,10.90)`, independently of hydraulic pressure. Both yaw and lean
positive locks are required to crane-seat or remove a chest.

The cradle occupies X±1.00/Y±.75, with its top structural seating plane Z11.30
and neutral upper solid limit11.35 except alignment keys. Its lower bridge
plates are Z11.22..11.30; under-cradle ribs stay outside the central
X±.40/Y±.30 service bay. At lean10°, a lower front corner has
Z=`10.90+.32cos10°−.75sin10°=11.085`, still .495 above the rotary top.
The cradle's upper swept Z is about11.48 and conservative rear Y≥−1.12 after
yaw/lean. Waist fixed outer armor remains 2.20 W ×1.60 D and ends below Z10.70;
the moving band above it is relieved for lean (see Waist bands, 2026-12-20). Keep
fixed upper hip assembly armor at Z≤10.40. Do not bridge either articulation with a rigid vent or armor plate.

The chest's rear spreader feet additionally occupy
X±(.72..1.32),Y−1.10..−.44,Z11.30..11.38, rigid to the chest. Their lowest
rear edge at lean10° is approximately
`10.90+.40cos10°−1.10sin10°=11.103`, .403 above the fixed waist armor and
.703 above fixed hip assembly armor. Include these wider moving feet in the yaw sweep;
the 2.00-wide main flange alone is not the whole lower-frame bound.

A protected finite-travel service cassette runs through the .85 bearing opening
and central yoke space. Reserve X±.40/Y±.30/Z10.59..11.15 for power/data,
hydraulic and cooling U-loops, minimum bend radius .10. Rotation stops limit cable
twist; no unlimited yaw or extra whole-turn slack is assumed. Flex loops cross
only the moving joints; rigid manifolds and the chest connector blocks attach to
the cradle and move with the chest. Upper/lower rear vent strips terminate on
their respective structures, leaving a .20 neutral articulation break rather
than a continuous rigid spine cover. Detailed line count and electrical ratings
remain system engineering; the occupied route and disconnect faces are reserved.

### Chest receiving connection

Agreed with [chest/cockpit](chest-and-cockpit.md): a **2.00 X ×1.50 Y receiver**
at **Z11.30**, with four load pads under the chest's Z11.30..11.40 lower
flange, centred X±.84/Y±.58. Pad patches occupy X±(.72..1.00),
Y±(.44...72); linked cradle rails support all four. The central lower core bay
X±.56, Y−1.15..+.72, Z11.43..12.45 remains clear of waist hardware.

Four waist-owned tapered keys at `(±.92,±.25)` are .080 X ×.120 Y and project
Z11.30..11.42, with .020 tip chamfers. Chest-owned pockets are .084 X ×.124 Y,
ending atZ11.44. The keys guide orientation and take shear; seats take weight.
Lowering needs .12 key insertion plus .06 approach clearance: final crane approach
is **.18 m vertical**, neutral yaw/lean locked. Lift the retained chest at least
.18 before sideways travel on removal. There is no central stud through the core.

Four chest-owned **M36×160 bolts plus four 6 mm washers** enter downward at
X±.84/Y±.58. Through .100 chest flange and .006 washer they engage .054 into
waist-owned captive bosses in Z11.22..11.30. Reserve heads/washer at
Z11.40..11.46 and R.09 vertical tool cylinders up toZ12.45. Chest's open perimeter
pockets continue to front/rear outer faces; a fitted cockpit cannot require access
through the capsule. Do not add underside nuts requiring a hidden fastening face.

Two service coupling sets at `(±.80,0,11.15)` face outward ±X. Chest tails
occupy X±.80/Y±.25 and connect after structural fastening, with .18 lateral
withdrawal and R.10 hand clearance. Keep Y±.58 bolt pockets and Y±.25 keys
separate. Stand on world deck11.20 at `(12.16/13.84,11.20,24.30)` for the
front bolts or Z27.65 for rear bolts. With eyeY12.83 and head targetsY12.83,
horizontal distances are1.07 m. Couplings use side patches world
X11.30/14.70,Z26.0: eye-to-connector distance is approximately.94 m. Lean lock
is reached from the +X patch, yaw lock from the front. Actual pockets, tool
rotation and upper-body occlusion need the future solids and walked checks.

After keys/seats contact, the crane remains responsible until all four bolt pairs
are retained, gantry supports are clamped and both waist neutral locks confirmed.
The robot connection then carries the chest; disconnect rigging from the exposed
structural eyes before services and abdominal closures. Source chest fixture
release is owned by the chest workflow. Its lower frame/cockpit must already be
complete; the hip assembly manual requests one prepared chest, not its internals again.

### Physical connection allocation and manual outline

This interface pass identifies meaningful physical families; it does not claim a
complete hip assembly inventory or allocate hidden actuator internals as loose stock.

| Connection scope | Physical supplies / compatible types |
| --- | --- |
| Socket to bridge, workstation | Two handed housings/liners; four identical M36×160 bolts/four 6 mm washers; integral seats/keys belong to housings/frame |
| Each hip structural retention | Prepared leg; two identical PV-120 halves; four PV-H24140 bolts/four shared LG-W24 washers |
| Each hip stops | Two identical stop-cage halves/four M12×60 bolts/four washers; two leg-owned tongues prepared with spar |
| Each hip drive | Three identical complete cylinder cartridges; six identical Ø60 eye pins with captive keepers; cylinder neutral lock pins stay captive |
| Hip services/closures | One leg service-loop assembly per hip, fitted hip assembly service blocks, two front guards, two outer plates and two rear service covers across the hip assembly; exact small closure hardware follows armor detailing |
| Waist preparation | One rotary bearing/drive, rotating yoke, lean cradle/two trunnion bearings, two identical lean cartridges, captive yaw/lean index locks and service cassette |
| Chest mount | Prepared chest, four M36×160/four 6 mm washers owned by chest; receiver seats/keys/captive threads are fitted context |

The parent hip assembly manual owns gantry seating, each prepared leg's seating,
retention, actuation and service handoff, and the prepared chest's seating and
retention. Child manuals own leg and chest internal preparation. No shopping list
belongs on readiness/overview pages. Step supply lists derive from the physical
slots in that step; prior receiving parts are context. Preserve independent order
between the two retaining halves, the three cylinders after retention, both legs,
and front/rear fastener branches wherever their support/access requirements hold.

Sequence: fixture-build bridge/sockets → rotary/yoke/lean/cradle and locks →
crane/gantry seat/clamp/release → rail-seat one leg → both ring halves and all
four bolt pairs → stop cage → three supported cylinders/pins/neutral locks →
services → withdraw rail → guards. Repeat the opposite leg. Then crane-seat
prepared chest → four bolts → confirm support/locks → release rigging → services
→ abdomen closures. Guard installation may wait until both legs are fitted if its
open sweep occupies the next leg's route. Local undo first reacquires the relevant
source support and removes only closures/services blocking the connection.

### Required review before models or gameplay claim completion

The wider-workshop implementation now supplies a movable prepared hip assembly
on the heavy module rig, including the bearing/yoke/cradle, two lean cartridges,
four lifting eyes and the existing socket/clevis context. These are simplified
prepared internals, not the completed detailed mechanism model. The heavy module rig
has braked height travel and four source clamps. The four-end crane takes weight
while those clamps open, follows the authored gantry route, then seats on the
two horn bearing patches (Revision 3). Four locally operated gantry jaws and both captive
waist neutral pins are required before crane release or leg docking.

Actual-solid integration raised the horizontal lifting-eye support bars to
hip-relative Z+.56 at their underside, above the socket crowns, without moving
the eyes. The waist-level work fingers end at world X11.50/14.50 rather than
11.65/14.35, leaving clearance to the real spherical shells. The handles above
are outside the bridge and their fixed drives stay beside those fingers.
Height adjustment, source clamp transfer, interrupted jaw closing, gantry
retention, both leg deliveries and fresh-scene saves are mechanically checked in
the [M3 implementation ledger](../game/history/m3-wide-evidence-20261024.md#plan-implementation-ledger-through-task-09).
Walking, rigging access, tool approach and visual presentation remain unreviewed.
The following broader mechanism/articulation checks remain for detailed models.

1. Build source solids for both socket rear seats, ball/neck/ring and stop cage;
   sweep the full combined cone/twist set, especially the .021 neck/ring margin.
   Confirm real bearing/washer contact, bolt threads, clear lower entry and stop
   contact before inherited retaining geometry is exceeded.
2. Sweep all six cylinder cartridges, fittings, clevises, .34 pin tubes, hoses and
   guards with both legs and their armor present. Check all three Jacobian singular
   values and actuator loads; determinant samples alone are insufficient. Confirm
   sphere-eye angular demand and cylinder closed/stroke packaging.
3. Check fixture→rigging→gantry support contact and moment restraint; then leg
   rail→retaining ring→carried cylinders/clevis parking catches→positive locks→
   empty rail withdrawal. Ensure catches, keepers and lower pin work remain visible from the candidate8.4 strips with
   the first leg installed during second-leg work.
4. Sweep yaw/lean with the complete chest, closed backpack, vent breaks and
   service cassette; inspect cradle/rotary clearance, keys, core underside,
   abdomen edges and the backpack's lowest rear corner. Backpack maintenance is
   neutral/locked, as specified by its owning packet.
5. Check chest source rigging, .18 vertical seating/release, all four above-flange
   bolt tools and side service withdrawal with the cockpit fitted. Verify exposed
   lifting attachment release and gantry contacts before freeing the crane.
6. Future authored-data/manual audit must conserve physical stock, use one owner
   per part, distinguish prepared/seated/secured/pose-locked states and accept
   interchangeable rings/cylinders/pins on both sides. Exercise supported local
   undo/reinstallation and actual player reach/input paths. Rendered review runs
   only if explicitly requested; none was performed for this design revision.

Remaining engineering work is solid contact/sweep verification, load/pressure and
fatigue sizing, final guard outlines and the full manufacturing inventory. The
working counts, datums, connection directions, support/release rules and workshop
access requirements above are selected rather than deferred alternatives.
