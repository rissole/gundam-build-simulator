# Hip rig, cylinder jig and module supports: redesign

> **Superseded in part (user, 2026-12-23): there is no cylinder jig.** The hip cylinders
> are built on the workbenches ([hip-cylinders-on-workbench.md](hip-cylinders-on-workbench.md),
> built 2026-12-23). Everything below about the jig, its rod stop and clamp, the barrel
> rack beside it and its kit cart (rows 7–8, needs-a-yes 2 and 4, the P2 prompt, the jig
> strings and manual rows) no longer applies.

> **Controls built 2026-12-23** (rig redesign step 4,
> [checklist](../robot-workshop-playtest-checklist.md#hip-rig-hand-controls--2026-12-23)):
> rows 1–6 and 10–12 of §2 (two hand wheels on the socket stands, the keel drawer's T-bar
> grab, three plug grabs, two waist pin grabs, the height keys cut), with ghosts, guarded
> sweeps for the stands and the drawer, and the drawer's slide bed and telescopic rails so
> nothing floats (hip rig floating pieces 4 → 0). **Not built, by decision:** row 9 (the
> screws stay taps, A7); row 13 (INSERT stays a key, hidden until both legs dock, B9); the
> right wheel's move inboard (part of B10, superseded with the jig). **Structure and look
> (§3) built 2026-12-23** (see [as built](#structure-as-built-2026-12-23)). **Not built:** the
> Astra heroes. The handles are the rig-kit
> models since 2026-12-23 (wheels, T-bar, plug and lock pins, the keel's lamp:
> [checklist](../robot-workshop-playtest-checklist.md#handle-kit-models--2026-12-23)).

Phase 2, 2026-12-23. Research and design only; nothing built. Follows
[language.md](../language/language.md) (binding). Positions are on main after the
reorganise merge (`e7d40a1`). Sketch: [sketch.svg](sketch.svg).

## Conclusion

- **Every hip control becomes hands-on, with no buttons:**
  - 3 hand wheels: the two socket stands and the jig's rod stop;
  - 1 grab handle on the keel drawer;
  - 1 toggle clamp on the jig;
  - 5 pin-type grab handles on robot parts: 3 plugs and 2 waist locks;
  - the 40 screws become a 0.4 s hold-to-drive, still one per screw.
  - The heavy module rig's 4-key panel goes.
- **Presses in the demo: 52 → 54.** Every one is now hands-on. The +2 is closing
  the jig clamp once per batch, because the clamp no longer closes by itself.
- **Buttons: 4 → 1.** The one left is the INSERT key. It is never used in the
  demo and is flagged for the chest pass.
- **Look:** every piece is carried down to a base plate. The rig, drawer, stands,
  galleries and jig become fabricated tooling in the gantry palette. Estimate:
  about 55k of the 100k triangle budget and about 45 of 60 draw calls.
- **Two defects found here:**
  - The right gallery has no stair. It can't be reached on foot: a jump peaks at
    0.97 m and the deck is at 1.2 m.
  - The barrel rack doesn't exist. Its six barrels lie on the floor.
- **Needs a yes:** see [below](#needs-the-users-yes).
- **Effort:** about 4.5 Opus sessions after the kit core, plus 2 Astra hero runs
  after Sunday's quota reset.

## 1. Mechanisms

| Mechanism | Verdict |
| --- | --- |
| Socket turnover ×2 (180° about x) | Kept. Now driven by hand through a reducer |
| Keel slide (1.3 m; running it in installs the keel) | Kept. Built as a telescopic drawer, so nothing sticks out when it's in |
| Couplings ×3 (services, cassette lower, cassette upper) | Kept. The plug now visibly moves 80 mm |
| Jig neutral: sets rod length, gates the index pins, and the pins hold it | Kept. Now a visible rod stop |
| Jig clamps: ganged, hold the cartridges | Kept, but no longer closes by itself (**yes needed**) |
| Captive fastening ×40 | Kept, one action per screw (user decision) |
| Waist twist and tilt lock pins | Kept |
| Heavy module rig height (0.45 m) | Kept in code. Its keys are cut (**yes needed**) |
| Contact inserts (template swap) | Kept. Its control is deferred to the chest pass |
| Rig source jaws (open when the crane takes the weight) | Kept: accepted crane behaviour, no player control |
| Heavy-part rack, barrel rack, kit cart | Storage. The barrel rack gets real geometry |

### Needs the user's yes

1. **Cut the rig height keys** (↑UP, STOP, ↓DOWN). No stage ever uses the height
   travel; only two delivery tests call it, through `request()`, which stays.
2. **The player closes the jig clamp** (+1 grab per batch). Closing by itself is
   a machine acting on its own (language A5). The gland nut is gated on the clamp
   ("Close the jig clamp first."), so the clamp has a job: it holds the barrel
   while the nut is torqued. Opening stays free (a neutral action, so no hold).
   - Alternative: cut the clamp entirely (−2 presses), losing the jig's best
     tactile moment.
3. **A stair for the right gallery,** mirroring the left one, to the east
   (x 6.5–8.55). It fixes the unreachable deck. *Built 2026-12-23 as a
   blockout (hidden ramp, visual treads, no rails) for the playtest; the yes
   is still open ([checklist](../robot-workshop-playtest-checklist.md#hip-gallery-stairs--2026-12-23)).*
4. **Cylinder jig layout:**
   - the bed shortens 0.8 m (x −0.45…2.05);
   - both handles move to its north side;
   - the right socket stand's wheel moves to its inner pedestal (x 6.65 → 4.25).

   All of these stay inside the Heavy Module Bay.
5. **The INSERT key:** keep it on a slim post where the panel stood until the
   chest pass replaces it with insert plates fitted by hand. Alternatively, hide
   it until both legs are secured.

Not proposed: a front bridge. Front work stays on the accepted mobile platform
(see [risks](#9-risks-and-open-decisions)).

## 2. Controls

Prompt format (language A2): name · Hold E · verb.

| # | Today → new (kit type) | Where the player stands | What they see move | Label · verb | Presses | Cut, and why |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Left socket stand wheel, a tap → **hand wheel**, 3 turns | Floor between the stands (3.25, 8.6), facing west | The yellow ring cradle rolls the socket 180°. Stiff at the end, clunk at upright, lamp green | Socket stand · Turn | 1 → 1 | – |
| 2 | Right socket stand wheel, a tap → **hand wheel**, moved to the inner pedestal | Same spot, facing east | Same | Socket stand · Turn | 1 → 1 | Outboard wheel position |
| 3 | Keel slide lever, a tap → **grab handle** (heavy, assisted, 1.3 m), a black T-bar on the carriage's pull arm | Floor in front of the hip (3.25, 10.1–11.4), stepping back as the drawer follows | The carriage and keel roll out on telescopic rails. Pushing in, the keel blind-mates under the pedestal: stiff for the last 50 mm, clunk, lamp green | Keel slide · Pull / Push | 2 → 2 | The lever floated 2.5 m from the slide |
| 4 | Service couplings, a shrinking 8 cm cube → **grab handle, pin type**, 80 mm | Floor, front right (4.0, 11.3) | The plug slides into the service block and its sleeve snaps | Service plug · Push | 1 → 1 | – |
| 5 | Cassette lower end, a cube → **pin-type grab** | Mobile platform deck in front | The plug seats in the riser bulkhead in the bearing bore | Cassette plug · Push | 1 → 1 | – |
| 6 | Cassette upper tails, a cube → **pin-type grab** | Right gallery (5.9, 13.0) | The plug seats in the cradle's coupling set | Cassette plug · Push | 1 → 1 | – |
| 7 | Jig neutral wheel, a tap (it rotated 90° and nothing else moved) → **hand wheel**, 3 turns, bevel drive to the rod-end screw | Jig north side (1.95, 17.3), facing south | The yellow rod-rest bar slides 0.15 m onto all three rod eyes. Stiff, clunk, lamp green | Rod stop · Turn | 1 → 1 (batch B is already set) | – |
| 8 | Jig clamp bar, a tap to open; it closed itself → **toggle clamp** on the north swing arm of a bar across all three barrels | Jig north end (0.8, 17.3) | The bar swings down over the three barrels. The pads land, it gets heavy, then snaps over centre. Lamp green | Jig clamp · Close / Open | 2 → 4 | Self-closing |
| 9 | Captive screws ×40, a tap each → **hold to drive, 0.4 s** (a fastener action, not a kit type) | Wherever the panel is: gallery, floor or platform | The head spins about 3 turns and sinks onto its washer; click. Let go early and it stays part-way | Screw · Tighten | 40 → 40 | – |
| 10 | Waist twist lock pin: a cube, a tap, a blank manual row → **pin-type grab**, 0.10 m down | Floor in front (3.0, 11.4), or the platform | The PV-303 plunger drops into its lock bore and clicks. Out of line, it stops on the bore face with a clack | Twist lock · Push / Pull | 1 → 1 | – |
| 11 | Waist tilt lock pin: a cube, a tap, a blank row → **pin-type grab**, 0.10 m along x | Right gallery (5.9, 13.0) | The PV-313 pin slides through the cradle keyhole and clicks | Tilt lock · Push / Pull | 1 → 1 | – |
| 12 | Heavy module rig ↑UP / STOP / ↓DOWN, panel keys → **cut** | – | – | – | 0 → 0 | No stage uses the height (yes 1) |
| 13 | INSERT, a panel key → **kept as a key** on a post where the panel stood | West of the left gallery | Insert sets swap, as today | (existing) | 0 → 0 | Deferred to the chest pass (yes 5) |
| | **Total** | | | | **52 → 54** | Buttons 4 → 1 |

**Feel** uses the language A3 defaults:
- **Wheels:** 60° (stands) or 0.05 m (rod stop) per turn, a tick every ⅛ turn,
  3× stiffer over the last 5%. They self-lock and never coast.
- **Drawer:** 0.3 of its stroke per second (about 3.3 s each way), a detent click
  at "out", the blind-mate seat at "in".
- **Plugs and pins:** light, spring to the nearer end, click home.
- **Clamp:** a 110° arc, snapping over centre from 85%.

**Refusals** (one reason each; all existing unless marked):

| Control | Refusal |
| --- | --- |
| Socket stand | "Fit the liner and catches first." · "Release the crane magnets first." |
| Keel slide | "Fit the manifold first." (in) · "Remove the keel bolts first." (out) |
| Rod stop | "Fit every index rail first." (in) · "Remove the index pins first." (out, held by the pins) · the index pin's gate refusal "Set the jig to neutral first." becomes "Wind the rod stop in first." (**new**) |
| Jig clamp | Lifting a clamped cartridge: today's "Open the jig clamps first." becomes "Open the jig clamp first." The same reason now also covers laying a barrel into a closed jig (new case) · fitting a gland nut while it's open: "Close the jig clamp first." (**new**) |
| Plugs | "Fit both ends first." |
| Waist locks | "Fit the yaw lock first." · "Seat the cradle on the lean pin first." |
| Screws | "Fit the panel first." |

**Ghosts** (the hip rig has none today): add `objective_target()` for:
- the socket shown upright;
- the drawer at its goal end;
- the rod-rest bar at neutral;
- the clamp bar closed;
- each pin and plug home.

The screws keep their glowing head.

**Guarded motion:** the stand cradles and the drawer don't sweep for obstacles
today. They gain the kit's obstruction pause: a red outline and one reason.

**Saves:** shapes are unchanged. A hand position left mid-way saves at the end it
last seated at, as the slide already does.

## 3. Structure and look

### Members, by machine

- **Heavy module rig** (fixed base 2.9 × 1.8 m, under the hip):
  - two W200 sills on four base plates with anchors, plus cross ties;
  - two screw-jack towers (deep-slate bodies, steel screws in black bellows)
    under a crossbeam with end plates;
  - two insert posts with black polyurethane saddles under the crossbeam
    (robot X ±0.44, inboard of the hip's socket lugs);
  - four yellow top jaws, a pair a side on one bar that draws straight back
    0.50 m on a slide, geared, with hoses to a valve block on the sill;
  - today's loose rear "risers" become braces from the posts to the sill, with
    gussets;
  - the "HEAVY MODULE RIG" stencil goes on the west sill. With the height keys
    cut, the beam and posts are slate, because they never move.
- **Keel drawer:**
  - a slide bed of two C150 channels bolted between the sills;
  - two three-stage telescopic rails carrying a yellow 0.6 × 0.6 carriage with
    black saddles shaped to PV-105;
  - a yellow pull arm 0.65 m forward to a black T-bar at the hip's front plane
    (y 0.9);
  - hard stops with striped faces, and the lamp on the pull arm behind the grip;
  - floor bands under the out-travel (z 10.6–11.9).
- **Socket turnover stands** (each on a 2.4 × 0.6 m base):
  - two slate A-frame pedestals (SHS 100 legs, a cap plate, gussets) on a C150
    base frame with four base plates;
  - pillow-block bearings carrying a yellow ring cradle on trunnions at y 1.1;
  - four black pads, with the housing located by dowels in its bolt flange (no
    clamp control);
  - a cylindrical in-line gearbox on the inner bearing, carrying the Ø0.4 m wheel;
  - a yellow stop dog meeting slate stop blocks at bowl-up and at upright;
  - the lamp on a hood on the inner pedestal.
- **Galleries** (per language B6):
  - decks 0.9 × 2.6 m: grating on C150 edge beams, on four SHS 100 posts with
    base plates;
  - ochre top and mid rails on the outer side and ends, toe boards all round, a
    yellow nosing on the work edge;
  - the work edge keeps its top rail, because the gap is 0.54 m and B6 drops it
    only within 0.3 m;
  - stairs of 7 × 0.171 m risers, 0.35 m goings and 0.9 m wide, on C200
    stringers, with rails both sides running 0.3 m past each end;
  - the left stair is rebuilt where it is, and the right stair is new (yes 3).
- **Heavy-part rack:** three low welded stands (an SHS frame on four base
  plates), with black locating pads per part: a spigot ring for the bearing and
  saddles for the yoke and cradle. Top heights are unchanged.
- **Cylinder jig:**
  - a bed frame 2.5 × 1.6 m with its top at 0.8 m: two W200 rails along x,
    three cross members, six SHS 100 legs on base plates;
  - per station: a black flange cradle with a lip at x 0.10 and a V-cradle at
    0.70 (station origins unchanged);
  - the clamp: a yellow bar across all three barrels on two swing arms at the
    bed ends, on a torsion tube. Open, it parks up and over the rod end, clear of
    the cradles. Three black pads under it, and the toggle handle on the north
    arm;
  - the rod stop: a yellow rod-rest bar with three black V-rests on two linear
    rails (x 1.40–1.55), a lead screw on the bed's centre line, and a bevel box
    with a shaft north to the wheel at the bed edge (x 1.95);
  - one lamp per handle;
  - striped pinch faces on the rests and on the bar's closing side.
- **Barrel rack** (x 3.32–4.72, z 17.75–19.75): a slate frame on four base
  plates, with six pairs of black saddles at the barrels' home height (axis
  y 0.99). The barrels rest at their homes instead of falling to the floor.
- **Kit cart** (four shelving columns): eight Ø0.13 m casters under the uprights,
  which fills exactly today's 0.135 m float, and a push bar.
- **Robot-side handles** (plugs, waist pins, screws) are the robot parts' own
  nodes: a black sleeve on the plug and a black ring on each pin. Opus makes
  stand-ins until the hip models provide them.

### Structure, as built (2026-12-23)

`scripts/hip_rig_look.gd`, look only: travel, handles, prompts and saves are unchanged. One solid
changed: the slab under each socket stand went from 80 to 52 mm, the rim of the well drawn there, which a
person walks over. On 2026-12-24 the hip's saddles and top jaws, drawn and solid, were rebuilt so the
hip lifts off clear ([below](#lifting-the-hip-off-2026-12-24)).
37.1k triangles in 14 draw calls. Where it differs from the list above, and why:

| Design | Built | Why |
| --- | --- | --- |
| Insert posts under the crossbeam's pads (X ±0.65) | Straight posts on the jacks' crossbeam, 0.35 to 0.53 m either side of centre | The hip's socket lugs hang under the pads, from 0.574 m out |
| Crossbeam 0.20 m deep, slate | 0.16 m (top at 0.54), yellow | The hip's lower lugs hang to 0.545; it is what the jacks lift, and slate was too dark under the hip |
| Jack towers under the crossbeam | Screw jacks outside its ends (deck to 0.62), nuts on the beam's ends, one cross shaft | 0.14 m is all there is between deck and beam; outside, the hip's lugs hang to 0.65 |
| Seats for the other inserts on the crossbeam | Drawn with each insert (chest, core, backpack) | They stand where the hip's lugs hang |
| Four jaws, a cylinder each | Each side's two pads under one head, on one yellow bar that a geared motor draws straight back along a slide on a column behind | The pair always moves together, and the skirts leave one gap to reach through |
| Stand pedestals on a shared C150 base frame | Each pedestal on its own anchored footing, a shallow dark well with a rim between | The socket's lugs swing through where the frame would be |
| Ring cradle at trunnion height | A 0.10 m deep channel ring 0.7 m below the socket (over the bowl when bowl-up), on two arms, four posts up to pads under the bolt flange | A ring at the trunnions would trap the lugs when the crane lifts the socket out |
| Stencil on the west sill | Left off | No new text; the machine's sign shows with its INSERT key |
| Spigot ring under the bearing | Four black pads | The bearing's plate is flat underneath |

One clash is older than the look and needs a mechanism change, so it stays:

- **Turning a socket:** its lugs reach 1.17 m from the pivot and the pivot is 1.10 m up. Bowl up, at
  rest, they are already 25 mm under the floor; 20° into the turn they are 65 mm under, and they come
  clear at about 38°. They go down into the drawn well. To clear the floor the pivot would have to be at
  least 0.07 m higher.

#### Lifting the hip off (2026-12-24)

The hip used to go straight up through its saddle brackets and raised top jaws; the crane's sweep
leaves the rig's own hardware out, so nothing refused it. Drawing the jaws back is not enough alone:
with the saddles under the pads (0.53 to 0.77 m out) the hip's own lugs hang below them, and the hip
catches on both saddles. The user approved moving the posts in and drawing the jaws back.

| Part (m either side of centre; z behind the rig's origin) | Closed | Open | Nearest the hip comes on the way up |
| --- | --- | --- | --- |
| Saddle post and head, x 0.35–0.53 | z 0.53–0.77, top 1.57 | fixed | 44 mm (socket lugs) |
| Jaw head, x 0.62–0.75 | z 0.47–0.83, on the crossbeam's top | 0.50 back, z 0.97–1.33 | 27 mm (rear centre skirt's edge) |
| Jaw bar, x 0.69–0.74 | z 0.70–1.23 | z 1.20–1.73 | 0.24 m |
| Column and slide, x 0.70–0.84 | z 1.05–1.32, top 2.08 | fixed | 0.14 m |

- The jaws open when they always did, over the first tenth of the crane's lift, before the hip
  moves, and close over the last tenth on the way down. No new step or save change; one new refusal, below.
- The column stops at 1.80 so the head draws back over it, and stands far enough out for the rear
  centre skirt to go in by hand between the two sides.
- **The mobile platform behind the rig.** The pedestal's outer back washers are worked from it, best
  broadside against the sills with the deck at 0.95 m, and it can stay there: the open bars stop 15 mm short
  of its rail broadside, 0.5 m short nose in, and the hip lifts to the top. Only jammed in on the slant,
  a corner between the sills and the rail at bar height, can they touch it: the crane then refuses the
  lift before anything moves (`lift_error`). If the platform comes in as the jaws draw back, the lift stops with the
  hip still down and carries on once it is away.
- The two rear lifting eyes had the front pair's collision, an unseen arm 1.1 m out behind the hip that
  stopped the lift against a platform there. They now have their own.
- Guarded by `hip_rig_look_built_test` (the whole lift, drawn and solid, nothing excused but the
  crossbeam's coarse box) and `hip_rig_clear_test` (the bearing, yoke and cradle on their crane routes;
  every aim point from the frame to the armour, with and without the supports; the rear centre skirt;
  the lift with the mobile platform left behind the rig).

The keel drawer, pushed in, stands where the chest, core, head baseplate and crown need to be on this rig.
That is older than the look too, and after the demo; `hip_rig_look_inserts_test` prints what meets.

### Today's defects and how each goes away

| Defect (visual audit `floating.json` and this audit) | Fix |
| --- | --- |
| Right gallery deck floats 1.10 m clear of anything; the left deck 0.07 m | Posts with base plates |
| The stair is stacked solid blocks | Stringers, treads and rails |
| **The right gallery has no stair** (new finding) | Mirrored stair |
| Keel carriage floats 0.33 m and touches only the keel | Telescopic rails on a bed bolted to the sills |
| Keel lever floats 0.77 m from anything, 2.5 m from its slide | Cut; the grip is on the carriage |
| Socket wheels touch nothing (0.04 m gap); 4 coplanar pedestal/base faces | Wheel on its gearbox and bearing; chamfered base plates at distinct heights |
| Socket housings hang between bare posts | Ring cradle on trunnions, with pads |
| Jig wheel floats 0.07 m; the clamp bar floats 0.25 m | Bevel box on the bed rail; bar on swing arms and a torsion tube |
| The jig bed is one solid box; its cradles are loose blocks | Frame on legs; V-cradles bolted to the rails |
| **The barrel rack doesn't exist:** six barrels lie on the floor (new finding) | Rack with saddles |
| Kit cart shelving floats 0.135 m | Casters |
| Three couplings: 8 cm yellow cubes floating 0.9–1.0 m with no mount, which "shrink" to show their state | Plugs on the robot's hose tails, pushed home along a line |
| Waist lock pins: 12 cm yellow cubes | PV-303 / PV-313 pins with black rings |
| Rig top jaws held only by invisible collision; the jack screws and inner posts stick into the crossbeam | Jaws on geared slides; jack towers with bellows into end plates |
| The supports panel's sign floats 0.25 m | Panel gone; stencil on the sill |
| The heavy-part rack is plain boxes | Welded stands with pads |

### Palette and detail

- **Slate:** sills, pedestals, gallery members, the bed frame, the slide bed and
  the racks.
- **Deep slate:** base plates, gearbox, bevel box and jack bodies, the valve
  block.
- **Deck grey:** decks and treads.
- **Safety yellow (it moves):**
  - the socket cradles;
  - the drawer carriage and its arm;
  - the rod-rest bar;
  - the clamp bar and its arms;
  - the top jaws.
- **Black:** every grip (wheel rims, spinners, the T-bar, the toggle sleeve, pin
  rings) and every pad, saddle and V-rest that touches the robot.
- **Ochre:** handrails.
- **Steel:** screws, rails, guide rods, spokes and pins.
- **Lamps:** five, one per rig mechanism (2 stands, the drawer, the rod stop,
  the clamp). Robot-side handles get none.
- **Detail tier (language B8):** handles, gearboxes and lamps at hand detail;
  members at work detail with 6–12 mm chamfers and bolt groups; hardware hidden
  beyond 20 m.

### Triangles (LOD0, estimate)

| Item | Triangles |
| --- | --- |
| Heavy module rig: sills, jacks, beam, inserts, 4 jaws with cylinders, bolts | 15k |
| Keel drawer | 2k |
| Socket stands ×2 | 11.5k |
| Galleries ×2 and stairs ×2 | 6k |
| Heavy-part rack ×3 | 4.5k |
| Cylinder jig: frame, cradles, clamp, rod stop, bolts | 10.5k |
| Barrel rack and cart casters | 4k |
| INSERT post | 1k |
| **Total** | **≈ 55k of 100k** |

Draw calls come to about 45 of 60: eight shared materials, statics merged per
material, and moving groups for the 2 cradles, drawer, rod-rest bar, clamp and
jaws.

## 4. Modelling split

- **Procedural** (GDScript from layout data, like `gantry_mesh.gd`):
  - sections, base plates and gussets;
  - the rig sills and slide bed;
  - stand pedestals and base frames;
  - gallery decks, posts, edge beams, rails, toe boards and nosings, and both
    stairs;
  - the jig bed frame and its cradle brackets;
  - the barrel rack and heavy-part rack stands;
  - linear rails, MultiMesh bolts and floor bands.
- **Opus Blender kit** (shared GLBs):
  - existing kit items: the handwheel (×3), the lead screw and nut block, the
    toggle clamp handle and linkage, the pilot lamp on its hood (×5);
  - hip-specific additions: an in-line gearbox (×2), a bevel box, screw jacks
    with bellows (×2), pillow blocks (×4), casters
    (×8), the T-bar pull handle, the jig swing arm and pad, and plug and
    pin-ring stand-ins.
- **Astra heroes (2):**
  - **Socket turnover cradle:** ring, pads and dowels fitted to PV-110-L/-R (a
    handed pair, mirrored);
  - **Pelvis contact insert set:** saddle posts and four top jaws fitted to
    PV-100 in the clamp zone (|X| 0.35–0.75, Y −0.83…−0.45).

  Both must follow the robot. Make them after the Sunday 09:55 reset.

## 5. Concept prompts

Paste each after T0. Attach `style-sheet-v3.jpg`, `mobile-platform/lowered.png`,
the T1 sheet once it's approved, and the sheet named in each prompt.

**P1: T7, whole rig (hero).** Also attach `design/torso/images/pv01-structure.jpg`.

> A complete heavy module rig in the hangar: a low slate base frame on four base
> plates with two screw-jack towers under a short crossbeam, where two contact
> posts with black polyurethane saddles carry a robot hip crossbeam from below
> and four small yellow top jaws on vertical linear guides, each pushed by a
> short hydraulic cylinder with a hose pair, clamp its top edge; in front, a
> keel drawer, a yellow carriage with black saddles that runs out 1.3 m on two
> telescopic rails from under the hip, pulled by a black T-bar grip on a yellow
> pull arm at knee height; ahead of the rig, two socket turnover stands, each a
> yellow ring cradle on trunnion pillow blocks atop two slate A-frame pedestals,
> turned by a black-rimmed handwheel on a cylindrical gearbox, one holding a
> dome-shaped socket housing bowl-up and the other half-turned. It holds the
> bare frame of a giant robot's hip assembly: a 3.6 m gunmetal box crossbeam
> with two dome-shaped socket housings, a central pedestal and diagonal braces
> (the attached hip structure sheet); its finished armour is warm off-white with
> small ochre accents (the attached robot style sheet). Every control is a hand
> lever, wheel, toggle clamp, pin or slide beside the part it moves; there are
> no button panels. Two steel side galleries, 0.9 m wide at 1.2 m deck height,
> flank the hip, each on four slate posts with base plates and each with its own
> straight stair (17 cm risers, handrails both sides), with brass-ochre top and
> mid rails, toe boards, and a yellow nosing along the edge facing the hip.
> Black-and-yellow floor bands at the ends of the drawer's travel. A person in
> coveralls on the left gallery for scale. Low three-quarter view from the
> hangar floor at 1.6 m eye height, from the front left. (Second image: the same
> rig from above at 45°.)

**P2: T6, cylinder jig.** Also attach `design/torso/images/pv200-cylinder.jpg`.

> A slate floor-standing cylinder jig, 2.5 m long and 1.6 m wide with its top at
> 0.8 m, on six square legs with base plates and anchor bolts. Three gunmetal
> hydraulic-cylinder cartridges (the attached cylinder sheet; barrels about
> 0.85 m long and 0.16 m across, rods reaching 1.32 m) lie side by side 0.5 m
> apart in black polyurethane V-cradles, each barrel flange seated against a
> cradle lip. A yellow clamp bar across all three barrels rides on two swing
> arms at the jig's ends, pivoting on a torsion tube, and is closed by one
> over-centre toggle handle with a black grip sleeve on the near arm; three black
> pads press on the barrels. At the rod end, a yellow rod-rest bar with three
> black V-rests rides on two linear rails, driven by a lead screw through a small
> bevel gearbox from a black-rimmed 0.4 m handwheel with a spinner knob, mounted
> on the jig's long side at waist height; the rests touch the three rod eyes. A
> green pilot lamp on a hood beside each handle. Show both end stops of the
> rod-rest travel and the clamp bar's closing face with black-and-yellow striped
> pinch edges. Beside the jig, a low slate barrel rack with six pairs of black
> saddles holding spare barrels; behind it, a four-column parts shelving cart on
> casters. Isometric three-quarter view from the handle side, plain grey
> background.

**P3: T6, socket turnover stand.** Also attach `design/torso/images/pv01-structure.jpg`.

> A yellow turnover ring cradle holding a giant robot's dome-shaped hip socket
> housing (gunmetal, with three clevis lugs; the attached hip structure sheet) on
> four black pads, riding on two trunnion pillow-block bearings atop two slate
> A-frame pedestals 2.1 m apart, and driven by a black-rimmed 0.4 m handwheel
> with a spinner knob through a cylindrical in-line reduction gearbox on the
> inner pedestal at waist height. The pedestals bolt to a slate channel base
> frame on four base plates with anchor bolts. A yellow stop dog on the trunnion
> meets slate stop blocks with striped faces at each end of the half-turn. A
> green pilot lamp on a hood on the inner pedestal's cap. Show the cradle
> half-turned, with the bowl facing the viewer. Isometric three-quarter view,
> plain grey background.

## 6. Player text

None of the hip rig's control strings are recorded as approved (checklist).
Approved and kept: the side skirt goal "Lift the side skirt over the rear
cylinder and fasten its captive screws." (2026-12-22).

| String | Where | Status |
| --- | --- | --- |
| Socket stand | Prompt name | Existing |
| Keel slide | Prompt name | Existing (is "keel" plain enough? Ask) |
| Rod stop | Prompt name (was "Cylinder jig: Set/Release neutral") | **New** |
| Jig clamp | Prompt name (was "Cylinder jig: Open/Close clamps") | **New** |
| Service plug | Prompt name (was "Service couplings") | **New** |
| Cassette plug | Prompt name for both ends (was "Cassette lower end" / "Cassette upper tails") | **New** |
| Twist lock / Tilt lock | Prompt names (were "Waist: Insert twist/tilt lock pin") | **New** (shortened) |
| Screw · Tighten | Screw prompt (was "Captive screw: Fasten") | **New** |
| Turn, Pull/Push, Close/Open | Verbs | Language-wide (language E6) |
| Close the jig clamp first. | Gland nut refusal | **New** |
| Wind the rod stop in first. | Index pin refusal (was "Set the jig to neutral first.") | **New** |
| Open the jig clamp first. | Barrel refusal (was "…clamps…") | Changed |
| HEAVY MODULE RIG | Stencil on the sill (was a floating sign) | Existing, moved |
| ↑ UP, STOP, ↓ DOWN, Raise/Stop/Lower heavy module rig | Panel | **Cut** |
| "Turn bowl-up", "Release neutral" | Prompts | **Cut** |

## 7. Manual impact

The ghost-target rule stays (ghosts listed in §2).

| Page | Change |
| --- | --- |
| Socket L/R p1 "Parking catches" | None. The row now cues the wheel |
| Keel p0 "Manifold into the keel" | None ("Pull the slide out…" already fits) |
| Pelvis "Run the keel in" | Goal: "Push the slide in under the pedestal." Row: "Push the keel slide in" (both **new**) |
| Pelvis "Service blocks" | Goal: "…and plug them in." Row: "Push the service plug in" (**new**) |
| Pelvis "Yaw lock" | Row was blank; now "Push the twist lock in", subject "Waist" (**new**, fixes the blank row) |
| Pelvis "Service cassette" | Row: "Push the cassette plug in" (**new**). Goal unchanged |
| Yoke p4 "Lean cradle" | Row was blank; now "Push the tilt lock in" (**new**) |
| Cradle p1 "Chest coupling sets" | Goal: "…then plug in the cassette's upper end." (**new**) |
| Cylinder p1 "Gland nut" | Adds a "Close the jig clamp" row (cue on the handle). Goal: "Close the clamp, then run the gland nut onto the barrel mouth." (**new**). Slot `gland` gets `requires_state` `{any: [jig_clamped, mounted @self]}`, like the index pin's |
| Cylinder p7 "Index pin" | Goal: "Wind the rod stop in, then drop the index pin into the rail." Row: "Wind the rod stop in" (**new**) |
| Cylinder p8 "Hoses" | Row: "Open the jig clamp" (changed) |
| Eight screw rows | "Tighten the screws" (**new**). The approved side skirt goals keep "fasten its captive screws" |

## 8. Effort

| Work | Sessions |
| --- | --- |
| **Controls:** see the list below | 1.5 |
| **Look:** procedural structure (rig base, slide bed, stands, galleries and the right stair, jig bed, racks, cart casters), assembly from kit GLBs, support-chain data | 1.5 |
| **Kit additions** (Blender `build.py`, in parallel): gearboxes, jacks, jaw cylinders, pillow blocks, casters, stand-ins | 0.5 |
| **Tests:** see the list below | 1 |
| **Total** | **4.5 Opus, plus 2 Astra runs** |

The controls work starts after the kit core and the foot-jig pilot. It covers:
- kit adapters for the stands, drawer, rod stop and clamp;
- pin-type grabs for the 3 plugs and 2 locks;
- hold-to-drive for the screws;
- removing the clamp's self-close, and adding the gland-nut gate;
- ghosts and guarded sweeps;
- cutting the height keys and moving INSERT;
- the manual rows and goals.

The tests work covers:
- a conformance pass per control, in its states;
- `hip_build_drive_test` (its "a barrel laid in a cradle is clamped" check
  inverts);
- the gland-nut gate;
- save cases for mid-way hand positions;
- support-chain entries;
- `layout_limits` for the moved jig and the new stair.

`hip_reach_audit_test` is a diagnostic and runs only on request.

## 9. Risks and open decisions

**Decisions** (recommendation first):

1. Jig clamp closed by the player, gated by the gland nut, **or** cut the clamp.
2. Cut the height keys, **or** a jog lever on a post.
3. INSERT: one key on a post until the chest pass, **or** hidden until both legs
   are secured.
4. Add the right stair.
5. Front work stays on the mobile platform, **or** bring back the design's front
   bridge (+1 grab, and it fights the keel drawer for the same space).
   - On the platform today: 7 aim points (the baseplate and 4 of its bolts, the
     cassette, the front band panel), plus cassette plug 5 and probably twist
     lock 10.
6. Screws: 0.4 s hold-to-drive (+16 s per hip), **or** keep the tap.
7. The new names in §6.

**Risks:**

- Everything here waits on the kit core (language A7).
- **The rod stop meets the rods but doesn't stroke them:** the cartridge has no
  rod sub-node yet. If one is added, the bar can push the rods to neutral.
- **The right stair** must clear the post-demo head and backpack ride landings
  off the east deck, which are in the `crane_ride_clearance_test` KNOWN list.
- **The jig's north side** must stay free floor for both stands.
- **The waist lock pins** were never in `hip_reach_audit_test`, which checks
  only `hip_rig` controls. The new conformance tests cover them.
- **Accepted, not changed:** the rig's source jaws still open when the crane
  takes the weight; since 2026-12-24 they draw back, not up.
- **Neighbour, not mine:** per hip design M6, the index pin fitted at the jig is
  the cylinder lock. That would retire the six gantry lock-pin taps (−6). This is
  for the coordinator.
