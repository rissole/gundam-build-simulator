# Hip assembly: build design

Revision 2, 2026-12-20, for the [look demo](../game/look-demo-plan.md), phase 2.
This document covers how the hip is built: subassemblies, stations, supports,
access, render frames, pacing, and how the steps map onto the game's data. It
does not cover what the hip looks like.

**Status:** working design. An independent review called revision 1 "ready after
fixes", and this revision applies every high and medium finding. It is aligned
with the final [leg build design](../legs/build-design.md). The user hasn't
reviewed it. Nothing is implemented.

**Inputs:**

- the [hip spec](pelvis-and-waist.md#look-demo-revision--2026-12-20) (the
  2026-12-20 revision governs; the 2026-10-24 sections govern joint geometry);
- [hip-components.csv](hip-components.csv): 74 rows, 598 objects;
- the [approved sheets](images/README.md).

**Output:** [hip-build-steps.csv](hip-build-steps.csv). It has 133 rows: 7 are
staged build roots with no manual page, leaving 126 pages, in 9 stages. A check
script installs every one of the 598 objects exactly once
([check](#check-and-review-plan)).

**Coordinates:** robot X right, Y forward, Z up, in metres, with `s = ±1` for
right and left. On the heavy module rig the hip centre H (Z 9.20) sits at world
Y 1.20, so world Y = Z − 8.00.

**Depends on two game fixes** (code agent, in progress):

1. The crane offers any waiting load whose source is ready and whose receiver
   accepts, not only the first load in `crane.order`.
2. The leg rig's `rise+` requires the hip secured *on the gantry*. Today
   `support_secured()` is also true while the hip is clamped on the rig.

Without them, the hip blocks every leg crane trip for its whole rig build, and the
leg could rise into an empty gantry. [Crane trips](#crane-trips-and-deadlock-freedom)
lists the gates that keep every new trip deadlock-free under fix 1.

## What changed in revision 2

| Finding | Change |
| --- | --- |
| H1 crane order | Depends on the route-choice fix. Every new trip is gated by data (source ready, receiver accepts). Guard trips come last. Deadlock table added. The spec's "either order" claim is corrected ([spec](pelvis-and-waist.md#decisions-user-2026-12-20)). |
| H2 hip lamp | Depends on the `rise+` fix; stated under "must stay true". |
| H3 outriggers | HF-17/18 come after the housing bolts HF-15/16. The socket trips no longer wait on the pedestal. |
| H4 seat holds | No `seat_holds: false`. The guards hang by integral knuckle stubs in **open-hook brackets**, then PV-503 retains them. The **cradle** lands with a vertical keyhole over the already-extended lean pin, so it seats level; a captive collar then closes the keyhole. |
| H5 state prerequisites | A new slot field, `requires_state`, with its refusal on the control's prompt ([state gates](#state-gates)). |
| H6 dock ownership | HL-/HR- rows own every docking page; the leg CSV references them and keeps only leg-owned objects. Lock timing, catch stowing and U-loop gating are settled ([dock](#left_leg_dock--right_leg_dock)). The guards need LG-200 (leg D05). |
| M1 merge groups | Rewritten in engine terms: frame = owning assembly, plus the GLB `merge_group` tag, or `separate`. The yaw and lean stacks become child assemblies built in place. |
| M2 keepers | Captive. PV-K60 and PV-K40 are folded into their pins in the components CSV (614 → 598 objects). Each keeper snaps on when its pin seats. |
| M3 keel | The keel is a prepared child, `hip_keel`, built on the slide. Running the slide in installs it. |
| M4 gallery | New rows for slide out and bridge lower. Outriggers, yaw lock and front plate move to the gallery or bridge. Floor work clusters before the bridge lowers. |
| M5 jaws | Superseded by the [leg holder and gantry grip](../game/leg-holder-and-gantry-grip.md#part-2-the-gantry-grip-at-the-rear-outer-corners-p2) (Revision 3): gantry contacts only at \|X\| 1.66–2.10, Y ≤ −.47, Z 9.25–10.05, on the PV-100 horns; inboard of \|X\| 1.66 only the heavy module rig's pads. The skirts stay as drawn. |
| M6 index lock | The lock goes in on the jig, and the cartridge travels locked. The release gate checks the locks. |
| M7 runners | The dock runner mounts prepared cartridges. The jig runner places builds on jig supports. The delivery check no longer needs the cylinders. |
| M8 cassette | Stood in the bore and coupled to an integral riser bulkhead before the yoke lands. Its upper tails couple after the cradle. |
| M9 pacing | Re-estimated at 5 s per loose item. The 80 captive armour items use captive fastening. Loose bolts one at a time (user decision 2026-12-20). Stack-limit restocks noted. |
| M10 stages | Separate `hip_armour` stage. Batch A moves just before `left_leg_dock` as `hip_cylinders_a`; batch B becomes `hip_cylinders_b`. The jig moves beside the gantry lift. |
| M11 kit trays | A tray is an extra access point to the one pooled stock location. |
| M12 saves | New save cases and a save-invalidation note. |
| L1–L9 | Socket cap wording corrected (spec too). Staged roots have no page, and the clamp step is dropped. A catch stow step per cylinder. The page rule and tool list are fixed. Four `module_supports` checks, not five. Page 0 title flagged. The ganged jig controls are stated. Spatial checks added. |
| Leg design final | S-24090 replaces PV-H24090; H-12040 replaces PV-H12040. PV-401 gains a propellant dry-break pair for the thrusters. HL-01 needs leg D03; the guards need leg D05. HL-17 (U-loop) and HL-18 (release gate) keep the ids the leg CSV uses. |

## Summary

| Stage | Station | Pages | New objects | Loose pickups | Crane | Time (min) |
| --- | --- | --- | --- | --- | --- | --- |
| `hip_frame` | rig floor and gallery, 2 socket stands, keel slide | 23 | 134 | 112 | 2 | 25 |
| `hip_waist` | rig gallery and bridge | 21 | 204 | 180 | 3 | 31 |
| `hip_armour` | rig gallery and bridge | 8 | 106 | 24 | 0 | 9 |
| `pelvis` (delivery) | rig → gantry | 2 | 0 | 0 | 1 | 3 |
| `hip_cylinders_a` | cylinder jig | 12 | 30 | 0 | 0 | 11 |
| `left_leg_dock` | gantry | 21 | 36 | 22 | 0 | 13 |
| `hip_cylinders_b` | cylinder jig | 12 | 30 | 0 | 0 | 11 |
| `right_leg_dock` | gantry | 21 | 36 | 22 | 0 | 13 |
| `hip_guards` | guard racks → gantry | 6 | 22 | 16 | 2 | 8 |
| **Total** | | **126** | **598** | **376** | **8** | **≈ 125** |

The stage chain is: … `actuator`, `hip_frame`, `hip_waist`, `hip_armour`,
`pelvis`, `left_leg_build`, `hip_cylinders_a`, `left_leg_dock`, `right_leg_build`,
`hip_cylinders_b`, `right_leg_dock`, `hip_guards`, `chest` … That makes six new
stage picker entries. In free play the order between the hip and the legs is open
once the two fixes land; only `rise+` waits for the delivered hip.

## CSV conventions

- **One row is one connection.** A row that places parts is always one manual
  page. Rows that only operate something (`engage`, `connect` or `bench` with no
  parts) become objectives on the page before them. Rows with tool `staged` are
  build roots present at stage start and get no page.
- **action:**
  - `place`, `bolt`, `pin`, `connect`;
  - `engage`: a captive lock, latch, catch or slide, or a rig, gantry or leg-rig
    control;
  - `crane`: a ridden trip; every landed seat holds;
  - `bench`: a fixture operation (stand turnover, slide, bridge, jig).
- **parts / hardware:** `ID×qty`.
  - `(prepared)` marks a prepared child being placed. Its objects are counted at
    its own build.
  - `(captive)` marks hardware fitted to its panel at manufacture. It is fastened
    in place by a captive control, with no pickup.
- **tool:**
  - `staged` and `hands`, `two_hands`;
  - `torque_wrench`, `captive_fasten`, `jig_spanner`;
  - `rig_control`, `gantry_control`, `leg_rig`, `captive`;
  - `crane`.
- **access_dir** is in robot axes.
- **prereq_steps:** `leg:` ids point into
  [design/legs/build-steps.csv](../legs/build-steps.csv). `-R` marks the right
  leg's mirrored twin of a left-leg step.
- **merge_after:** `FRAME:GROUP` or `FRAME:separate` ([render frames](#render-frames)).
- **Notes** are design notes, never manual text.

## Subassembly tree

Every node is one assembly in the game model. Indented children are mounted in a
parent slot.

```
pelvis  (root PV-100, staged on the rig; the crane load)
│   PV-101, PV-102-L/-R, PV-104×4, housing bolts, PV-401×2, PV-103, PV-300, PV-301,
│   PV-302×2, PV-303, PV-403, armour on rig, hinge hardware,
│   left/right hip: rings, cages, eye pins, rear side skirts, outer plates, PV-503×2
├─ hip_socket_l / hip_socket_r   root PV-110-L/-R on its turnover stand; PV-111 + 8 screws, PV-115×3
├─ hip_keel                      root PV-105 on the keel slide; PV-400
├─ hip_yaw                       root PV-310 on the heavy-part rack; yoke bolts, PV-311×2,
│  │                             PV-314×2 + screws, PV-313, PV-312×2 + bolts, PV-330×2 + PV-P40120×4
│  └─ hip_lean                   root PV-320 on the heavy-part rack; PV-321×4 + screws,
│                                PV-404×2, moving band PV-550/551/552-L/-R + captive screws
├─ hip_cylinder ×6 (cyl_1..6)    root PV-201 on the jig; PV-203, 202, 204, 205, 209, 206, 207, 208, PV-402
└─ front_guard_l / front_guard_r root PV-500-L/-R on its rack; PV-501 + 4 screws
```

The yaw and lean stacks are child assemblies built in place after mounting, as
the chest's mounted children already are (`access_policy: mounted`). Each joint
then has its own render frame and its own undo stack. This also takes about 130
slots off the pelvis, which ends at about 370 slots against 71 today.

## Stations, supports and equipment

### Cylinder jig (new, beside the gantry lift)

> **Superseded (user, 2026-12-23): there is no cylinder jig.** The cartridges are built on
> the workbenches, each between a bench's two stands; the index pin in its rail is still
> the neutral lock ([hip cylinders on the workbench](../game/rig-redesign/hip-cylinders-on-workbench.md)).

PV-200 is about 1.5 m long, far beyond the magnetic stands' 0.55 m sphere. The jig
is floor-standing, at 0.9 m working height, with three V-cradle positions. It has:

- headstock flange stops;
- tailstock rod rests;
- **one ganged clamp bar**;
- **one ganged neutral-length wheel** that sets all three rods to 1.323 m;
- a kit cart holding one batch.

Each control drives one mechanism that acts on three positions, like a
multi-station fixture, so the operated-machines rule holds. Beside the lift, the
jig saves about 9 minutes of carrying compared with the Heavy Module Bay.

**The jig is the staging rack.** Batch B can't load until all three batch A
cartridges have left, which happens at `left_leg_dock`. Hence batch A sits
just before that stage and batch B just before `right_leg_dock`.

**Avoiding tedium without hiding parts:** one operation per page across the three
positions, and the kit cart within one step. Every part is still placed one by
one.

### Socket turnover stands (new, two)

The bowl opens downward once mounted, so the liner goes in with the housing
bowl-up in its turnover stand, which is also its store. The player:

1. drops in the liner and fits 8 screws;
2. fits the three captive parking catches (set open);
3. turns the stand over (one handwheel);
4. rides the crane trip to the crossbeam saddle.

The trip's source is ready only when the stand is upright and stopped. There are
two stands because the housings are a handed pair.

### Heavy module rig

**Root and clamps.** The crossbeam is the pelvis root, staged in the pelvis
inserts. The source clamps stay crane-load controlled, as today. **Clamp
envelope** (rule from the [leg holder and gantry grip](../game/leg-holder-and-gantry-grip.md),
Revision 3): gantry contacts only at |X| 1.66–2.10, Y ≤ −.47, Z 9.25–10.05, on
the PV-100 horns (patches X ±1.66..±1.80, Y −.47..−.80, Z 9.57; jaw faces on the
horn tops, Z 9.83, at Y −.62 and −.80). Inboard of |X| 1.66 only the heavy module
rig: its clamp zone is |X| .35–.75, Y −.83..−.45, Z 9.47–9.93 (pads under the
crossbeam at (±.44, −.65, 9.57); top jaw contacts at X ±.685, Y −.55 and −.75; the jaws
draw straight back .50 to let the hip up, 2026-12-24). Nothing sits behind the crossbeam's
rear face (Y −.80) in the skirts' plane (Y −.90). The equipment adapts to the
approved look.

**Keel slide (new, one control).** A drawer on the pelvis insert at keel-bottom
height. Pulled out, it supports the `hip_keel` build: PV-105 on the carriage,
PV-400 dropped in. Running it in is a supported install into pelvis slot `keel`
(`source_supports: [keel_slide]`). The manifold's top port blind-mates the
pedestal's integral riser. With the slide out, the keel is a valid build on a
support, so a save there round-trips.

**Heights at rig height 0:**

| Work | World Y |
| --- | --- |
| Clevis tips | 0.60 |
| Keel bottom | 0.95 |
| Service blocks | 1.05 |
| Crossbeam top and housing bolts | 1.80–1.83 |
| Lifting eyes | 1.95 |
| Baseplate top | 2.41 |
| Bearing top | 2.59 |
| Trunnion axis | 2.90 |
| Cradle top | 3.30 |
| Keys | 3.42 |
| Bands | 2.40–3.25 |

**Gallery and front bridge (new).**

- The gallery deck is at world Y 1.20 (eye 2.83), on the left, right and rear,
  with inner edges at |X| 2.30 and Y −1.40. There's a stair at a rear corner.
- The front bridge is a hinged deck flap (one control). It starts raised, lowers
  at HF-26 and stays down.
- The slide-out volume and the lowered-bridge volume are one `game.zones` zone,
  so neither machine moves into the other, with no pairwise machine check.

**Where each kind of work happens:**

| Where | Work |
| --- | --- |
| Floor, front, bridge raised (`hip_frame` only) | keel slide, keel, service blocks |
| Socket stands | liners, catches |
| Gallery | pedestal, braces, housing bolts, outriggers, bolt circles, yoke, cradle, keys, side armour |
| Bridge | yaw lock, front bolts, guard brackets, front plate |

The 0.29 m gap between the gallery and the hip leaves no floor standing room
beside it.

**Turnover: not needed.** The only underside work left is the keel slide at the
front.

**Height travel:** the existing 0.45 m, unused; building happens at height 0.

**Rig envelope:** robot Y −1.00..+1.02, Z 8.49..11.42, X ±2.01. Update
`pelvis_envelope` and re-sweep the delivery ride and the upper gantry entry first.

**Shared rig.** Check the gallery and bridge against the other templates
([spatial checks](#spatial-checks)). The fallback is the accepted mobile work
platform.

### Crane trips and deadlock freedom

| Trip (new unless noted) | Source → receiver | Source ready when | Receiver accepts when | Seat |
| --- | --- | --- | --- | --- |
| `hip_socket_l` / `_r` | stand → crossbeam saddle | stand upright, stopped | slot empty (the outriggers need the housing bolts first) | holds: tongue in pocket |
| `hip_bearing` | heavy-part rack → baseplate | always | baseplate bolted | holds: spigot |
| `hip_yaw` | rack → upper ring | always | base-ring bolts, **yaw lock in**, **cassette lower end coupled** | holds: dowels |
| `hip_lean` | rack → yoke trunnions | always | trunnion bearings, lean stops, lean pin extended | holds: keyhole over the pin |
| `pelvis` (existing) | rig → gantry | **`rig_built`** and both waist locks in (new source check) | jaws open, gantry empty | holds (existing) |
| `guard_l` / `_r` | guard rack → front brackets | always | both legs secured, front catches stowed, front hoses and U-loops coupled, **LG-200 fitted on both legs** (leg D05) | holds: knuckle stubs in open hooks |

Under fix 1, a waiting load whose source or receiver isn't ready is simply not
offered. So:

- the guards (waiting from game start) can't block the leg trips;
- the yoke can't fly before its lock;
- a half-built hip can't fly at all.

**Recommended `crane.order` tie-break:** `hip_socket_l`, `hip_socket_r`,
`hip_bearing`, `hip_yaw`, `hip_lean`, `pelvis`, then the leg trips (the leg's
LG-200 trip after each `spar`), then `guard_l` and `guard_r`, then the torso.

**Regression to add:** build the left leg completely while the hip is a bare
crossbeam on the rig. The crane must offer the leg trips, and `rise+` must refuse
until the hip is on the gantry.

### Gantry (existing decks)

- **Rings, cage, cylinders, pins, catches, hoses and U-loop:** the 8.40 hip deck
  strips.
- **Rear side skirts:** the rear strip.
- **Outer plates:** the 11.20 waist-deck side patches.
- **Guard hinge pins:** the 11.20 front deck.
- **Guards and LG-200:** both share the 0.5 m slot between the hip front (Y +.90)
  and the 8.40 deck edge (Y +1.40), so LG-200 goes first.
- **Rear window:** the jaws grip the horn ends at the housings' rear outer
  corners, in an open window at |X| > 1.62 that the rear side skirts leave clear
  (the horn end shows in gunmetal). The jaws close at delivery; a cylinder undo
  removes the rear side skirt first because it covers the rear cylinder.

## State gates

Some of the CSV's prerequisites are equipment or control states rather than
filled slots. `requires` can't express them, and page order isn't a dependency
rule.

**Data shape.** Reuse the manual's condition grammar
(`ManualObjectives.proves`: `{machine, state}`, `{owner, slot}`, `{all: […]}`,
`{any: […]}`) as an optional slot field:

```json
"yaw": {
  "assembly": "hip_yaw", "milestone": "prepared", "support_required": true,
  "source_supports": ["crane_rigging"], "requires": ["base_ring/bolt_1", "…"],
  "requires_state": {"all": [
    {"machine": "module_supports", "state": {"yaw": true}},
    {"machine": "captive_controls", "state": {"cassette_lower": true}}]},
  "state_refusal": "Engage the yaw lock first."
}
```

**Where it is checked.**

- `EquipmentRegistry.slot_state_error(owner, slot)` evaluates `requires_state`
  with `ManualObjectives.proves`. It runs where the game already calls
  `equipment_access_error(owner)` before a hand placement or seat, and inside
  `receiving_error` for crane-delivered slots.
- When the check fails, the crane doesn't offer that route.
- `AssemblyModel` stays equipment-free. Stage runners operate the controls before
  `_fill`, so supplied progress obeys the same gates.

**Holding.** A control whose current state is named by a filled slot's
`requires_state` refuses to leave that state:
`EquipmentRegistry.state_hold_error(machine, next_state)`. Its refusal is one
reason built from the blocking slot's label, for example "Remove the yoke first."
Because the controls hold, an at-rest save can't contradict a gate. The shared
save schema check asserts this; there is no per-machine validation.

**Refusal text** follows AGENTS.md:

- `state_refusal` is one short reason plus the next action, six words or fewer.
- It appears as the detail line of the target's prompt while aimed (the
  destination ghost, or the crane control for a refused route).
- It appears as a toast only when E is pressed with no aimed prompt.
- An E press at a target whose prompt offers no E stays silent.

Authoring copies each slot's `requires_state` into its page guards, so manual
ticking agrees with placement.

**Machine states needed** (`manual_state()` keys):

- `module_supports`: `yaw` and `lean` booleans (today only a pin count).
- `cylinder_jig`: `neutral:<position>`.
- `captive_controls`: one boolean per id. The ids are `cassette_lower`,
  `cassette_upper`, `services_hip`, `catch:<side>_hip_<n>`,
  `hose:<side>_hip_<n>`, `uloop:<side>` and `latch:<side>_plate`.

**Gates in this CSV.** The check script lists them all:

| Gate | Kind | Gates |
| --- | --- | --- |
| Stand upright; slide out | source/support readiness (not slot gates) | socket trips; keel root onto the carriage |
| Yaw lock in + cassette lower coupled | slot gate | `yaw` slot |
| Lean collar closed | slot gate | lean cartridges |
| Cassette upper coupled | slot gate | moving band |
| Jig neutral set | slot gate | index pins |
| Rear catch stowed + rear hose coupled | slot gate | rear side skirt |
| Outer catch stowed + outer hose coupled | slot gate | outer plate |
| Front catches, front hoses, U-loops | slot gate | `guard_*` |
| LG-200 fitted (leg D05) | slot gate (`{owner: left_leg, slot: …}`) | `guard_*` |

## Stage by stage

### `hip_frame`

1. Pedestal and braces, from the gallery.
2. Each socket on its stand: liner and catches, turnover, crane trip.
3. Housing bolts, then the outriggers over the housing crowns.
4. With the bridge raised: slide out, keel built on it, slide in, keel bolts
   through the open pedestal top, service blocks and their couplings
   (power/data, hydraulic, propellant).
5. Bridge down.

Left and right are independent throughout.

**What the player sees.** The bare bridge becomes the structure sheet.

### `hip_waist`

1. Baseplate, which closes the pedestal box.
2. Bearing (crane) and its 24-bolt circle.
3. Pinion and yaw stops.
4. Yaw lock placed and engaged.
5. Cassette stood in the bore, its lower end coupled to the riser bulkhead (only
   reachable now), its tails parked.
6. Yoke (crane; its central opening clears the cassette) and its 24-bolt circle.
7. Trunnion bearings, lean stops, and the lean pin set extended.
8. Cradle (crane), which keys onto the pin and seats level. Release, then close
   the collar.
9. Caps.
10. Lean cartridges, pinned; their keepers snap on.
11. Keys and coupling sets.
12. Couple the cassette's upper tails.

**What the player sees.** The waist mechanism stacks up.

### `hip_armour`

1. Open-hook guard brackets and outer-plate hinges.
2. Socket caps, front plate (from the bridge), rear centre skirt.
3. Fixed band (its window over the yaw lock).
4. Moving band (windows over the couplings and the lean pin).

All armour screws are captive fastens.

**What the player sees.** The payoff: the hip reads as the assembled sheet minus
the leg-side parts.

### `pelvis` (delivery)

The existing ridden trip, then four jaws. `insert_pins` is already satisfied by
HW-07 and HW-16. Page 0's player title, "Deliver the prepared hip assembly", is
no longer true. Retitle it under the text rules.

**Built 2026-12-21 (coarse):** PV-100 at 3.60 m with its horns; HD-01 rides in
1.30 m above the seat and descends vertically onto the bearing noses; HD-02
closes the four pin-locked hooks from their handle levers (the page objective
keeps the `close_jaws` id). The HL-* frame-up dock pages, HL-19's skirt among
them, are not authored yet; HL-01 and HL-18 are the existing leg rig gates
([checklist](../game/robot-workshop-playtest-checklist.md#gantry-hip-grip--2026-12-21)).

### `hip_cylinders_a` / `hip_cylinders_b`

Twelve pages per batch:

1. barrels;
2. rods;
3. gland nuts;
4. rod eyes;
5. base eyes;
6. collars;
7. valve blocks;
8. index rails;
9. neutral set;
10. index pins (the lock is **in** from here and the cartridge travels locked);
11. hoses, capped and clipped;
12. open the clamps.

### `left_leg_dock` / `right_leg_dock`

**HL-01 to HL-21 own every docking page.** The leg build CSV references them:
D03 (travel to the bay) comes before HL-01, and D04/D05 (LG-200) come after HL-17
and HL-18. The leg keeps only leg-owned objects: LG-200 and its screws, and the
U-loop fitted on the leg rig.

| Step | Work |
| --- | --- |
| HL-01 | Rise (existing; needs the hip on the gantry, fix 2) |
| HL-02 to HL-03 | Two ring halves, four bolt pairs |
| HL-04 | Stop cage, four screws |
| HL-05 to HL-16 | Per cylinder: carry any ready cartridge up the lift; its lugs drop into the parking hooks and the catch closes. Upper pin, rod eye into the leg clevis rest, lower pin; the keepers snap on. Stow the catch. Couple the hose pair |
| HL-17 | Couple the leg's parked U-loop to PV-401 |
| HL-18 | **Release gate** (existing control): ring, cage, all six pins, three locks in |
| HL-19 | Rear side skirt (captive screws) |
| HL-20 to HL-21 | Outer plate, hung and latched |

How the dock rules are settled (this document governs):

- **Lock timing:** the locks are in from the jig. There is no gantry engage; the
  release gate checks them.
- **Catches, hoses and U-loop don't gate release:** they carry no load. They gate
  the closures that cover them instead:
  - the rear catch and hose gate the rear side skirt;
  - the outer catch and hose gate the outer plate;
  - the front catches and hoses and the U-loop gate LG-200 and the guards.
- **Ask of the leg CSV:** its D04 lists `hip:HL-17;hip:HL-18`. It should also list
  `hip:HL-07;hip:HL-08;hip:HL-11;hip:HL-12` (front catches and hoses), because
  LG-200 covers them.

### `hip_guards`

1. Screw the top panel onto the lying guard.
2. Ride the crane down the front slot. The knuckle stubs drop into the open hooks
   and the seat holds; release.
3. Push the spring hinge pin through along X from the waist deck.

This needs both legs' LG-200 (leg D05 and its right twin).

## Render frames

The engine batches per assembly frame (`assembly_render_group.gd`):

- Pieces with the GLB's `merge_group` tag merge as one batch.
- Untagged pieces batch by 1 m cell, at most 16 per batch.
- Each child assembly has its own frame.
- Batches rebuild incrementally as members install, keeping originals visible
  until the replacement is ready.

There is no "group closes after step X", so `merge_after` names the frame and tag,
or `separate`.

| Frame | Tags (Astra sets `merge_group` in the GLB) | Separate (never batched) |
| --- | --- | --- |
| `pelvis` | `frame`, `waist-base`, `armour`, `hip-L`, `hip-R` (each ≤ about 100 members, to keep incremental rebuilds small) | PV-300 (spans yaw), PV-303 yaw lock, PV-403 cassette, PV-511 hinge with latch, PV-510-L/-R outer plates, PV-P60220 eye pins (keeper moves) |
| `hip_socket_l/_r` | `socket` | PV-115 catches |
| `hip_keel` | `keel` | — |
| `hip_yaw` | `yoke` | PV-313 lean pin, PV-330 cartridges and PV-P40120 pins (span the lean joint) |
| `hip_lean` | `cradle`, `band` | — |
| `hip_cylinder` | `barrel`, `rod` (rod pieces need a sub-node for future stroke animation) | PV-207 rail, PV-208 index pin, PV-402 hoses |
| `front_guard_l/_r` | `guard` | — |

**Engine work:**

- Extend `configure_foot_rendering` (today only foot and FA- assemblies) to the
  hip assemblies.
- Add a slot-data flag `render: "separate"`. It sets a meta on the installed mesh
  that `refresh()` excludes. Today `separate` is a list fixed at setup, which
  later-installed meshes can't join.
- No cross-frame merging is needed.

**Model requests (Astra):**

- PV-300 with base-ring and upper-ring nodes;
- PV-207 and PV-330 with two nodes each;
- PV-115, PV-303, PV-313 and PV-208 as their own nodes;
- PV-511's latch as its own node;
- pivot axes for yaw, lean, guard and plate.

## Pacing and tedium

The estimate assumes the following times:

| Action | Time |
| --- | --- |
| Loose hardware item (pocket switching, stack restocks) | 5 s |
| Captive screw-and-washer pair, one fasten | 3 s |
| Hand part | 12 s |
| Two-hand part | 30 s |
| Prepared cartridge, jig to deck | 60 s |
| Crane trip | 135 s |
| Control | 10 s |
| Page | 15 s |

**Whole hip ≈ 125 min; ≈ 79 min before the first leg docks.**

**Bolts one at a time.** User decision 2026-12-20: one at a time for now; revisit
after timing the first playable slice. Every loose bolt and washer is one pickup
and one placement, across foot, legs and hip; no pattern drive or set run-down.
The longest circles are HW-01 (12 bolts), HW-03 (24) and HW-11 (24).

**Pacing aids already applied:**

- **Captive armour.** The 40 S-24090 screws and their washers use captive
  fastening: one click per pair, no pickups. This extends the staged receiver's
  `captive_slots` so one fasten fills the washer and the screw.
- **Captive keepers.** 16 fewer gantry pickups.
- **Kit trays** at the gallery rail and on the jig cart. A tray is an *extra
  access point* to the same single pooled stock location of its part kind, never
  split stock. Code: a storage location with several access points.
- **The 20-item stack limit** means one tray restock in the middle of each
  24-circle. The tray is one step away.
- **Batched cylinder pages** and **five rig crane trips** vary the work.

## Spatial checks

Add these to the spatial study before building.

1. Gallery and bridge against the chest, core, backpack and head templates, their
   crane trips, and the ride platform's landings on the bearing, yoke and cradle.
2. Horn and jaw zone (|X| 1.62–2.10, Y −.47..−.90, Z 9.25–10.05) against PV-520
   and PV-521, including the slide and descent; only horn material there. The rig
   source clamps stay inside Y −.82..−.45 and must still open under crane load
   with PV-520 fitted.
3. Rigging passes about 0.07 m outside the waist band (|X| 1.17–1.20 against
   1.10). If short, move the spreader corners to X ±1.45.
4. Delivery envelope Y −1.00..+1.02: re-sweep the ride and the upper gantry entry.
5. Leg tilt-and-rise against the rig-fitted keel and rear centre skirt (Z 8.95;
   about 0.44 m at neutral).
6. Outrigger bars against the outer housing bolt's Ø.16 tool tube (X 1.25, Y −.60).
7. Waist-deck side patches against the outer plate (|X| 1.84–2.20, world
   10.40–11.75) and its 65° swing. The 11.2 m fingers stay retracted for the
   descent, with their tips at Y ≥ −.45.
8. Guard pins' outboard withdrawal (about 1.1 m along X at world 11.75).
9. Guard and LG-200 drops through the same 0.5 m front slot.
10. PV-540's window lets the yaw lock pin travel, not just its handle.
11. Housing crown under the socket cap: X 1.35–1.81, Y −.45..−.50, Z 9.41–9.83
    holds only horn material; the horn stops at Y −.47 and the cap's rear-outer
    screw stays in the housing crown.

## Design findings for the spec and model

These don't change the step CSV.

- **PV-540 window** over the yaw lock (X±0.15, Z10.44..10.67). **PV-552-L/-R
  windows** over the couplings (Y±0.28, Z10.80..11.22); -R's also clears the lean
  pin ([spec](pelvis-and-waist.md#waist-bands)).
- **Moving band lean relief.** PV-550/551 lower edge Z10.86; PV-552-L/-R lower
  edge rises from Z10.75 (|Y| ≤ 0.18) to Z10.86 at the ends. Without it the band
  hits the fixed band at 3.7° lean ([spec](pelvis-and-waist.md#waist-bands)).
- **PV-505 mount.** Standoffs from the keel front and the pedestal, not "into the
  pedestal front". Restate this in the spec.
- **PV-502 open hooks** on integral front-top lugs of PV-110-L/-R. PV-500 gets
  integral knuckle stubs.
- **Cradle keyhole.** A vertical keyhole slot in the cradle's +X bore; PV-313
  carries a captive collar that closes it.
- **Riser.** An integral riser in the pedestal, with a bulkhead at the bore centre
  (Z 10.41) and a blind-mate port for the keel manifold.
- **PV-401** carries power/data, hydraulic and propellant dry-break pairs. The
  propellant pair feeds the leg thrusters (leg design).
- **Socket cap.** It covers the socket crown, not the housing bolts (spec
  corrected).

## Game mapping

**In game, 2026-12-22 (PV-01 armour layout):** `tools/author_hip_build.py` places
the hip armour at the accepted models' positions (`models/hip-pv01/output`),
so the armour GLBs map part by part ([visual models](../../game/workshop/assets/robot-look/README.md)).
HA-01..08 keep their pages; HL-19/20 and HR-19/20 are pelvis slots and pages at
the end of each dock (side skirts with captive screws, gated on that side's six
cylinder pins; outer plates by hand, gated on the hinge and the leg). Deviations:
`hip_guards` is not a game stage yet (no guard racks, ridden route, or LG-200
gate, since LG-200 is visual-only), so the guards, their top panels and PV-503
pins show visual-only on the pelvis once the right leg is docked; the frame and
housings stay the older blockout, with coarse visual lugs for the PV-502 brackets
and PV-511 hinges and stand-off columns under the skirt screws; the socket caps'
blockout top is their screw seats. The outer plates are reached from the 8.4 m
deck (the game has no 11.20 waist deck).

### Data model

**Pelvis** (`robot-definitions.json` → `assemblies.pelvis`; authored by
`author_pelvis.py` and `author_hip_interfaces.py`):

- Add `root_slot: "frame"`, accepting a new equipment-class kind for PV-100. The
  root is staged at `support:bulky_fixture`.
- **Slots:** about 370 in all (71 today). That is 357 from this CSV, counting the
  12 child slots (`socket_l/_r`, `keel`, `yaw`, `cylinder_1..3`,
  `right/cylinder_1..3`, `guard_l/_r`), plus the existing `left_leg`, `right_leg`
  and 11 chest slots. So `robot_content_test`'s installation total of 261 grows by
  about 299.
- **Cylinder slots.** The six slots change from `accepts: pv-cylinder` to
  `assembly: hip_cylinder, milestone: ready`. Keep `pose_source` clocking,
  `target_position` and `undo_requires_support: leg_holder`. Interchangeable
  children by definition already work (heel pads).
- **New milestones:**
  - `frame_ready`;
  - **`rig_built`** (every rig slot of the pelvis, `hip_yaw` and `hip_lean`);
  - `left_hip_closed`, `right_hip_closed`;
  - `guards_fitted`.

  `left_leg_secured`, `right_leg_secured` and `structural_ready` keep their slot
  lists. The keepers are part of the pins.
- **Gated slots** get `requires_state` and `state_refusal`.
- **Generate from the CSV.** Generate slots, `requires` (slot prerequisites),
  `requires_state` (control-row prerequisites) and pages from
  `hip-build-steps.csv` and a pose table from Astra's model manifest. This
  replaces the hand-written primitives in `author_pelvis.py`.

**New definitions**, in `hip-workshop.json` modelled on `pitch-workshop.json`:

| Definition | Root | Slots | Builds | Carry / support |
| --- | --- | --- | --- | --- |
| `hip_cylinder` | PV-201 | 10, milestone `ready` | `cyl_1`…`cyl_6` | two_hand; `jig_1..3` |
| `hip_socket_l` / `_r` | PV-110-L / -R | 21, `prepared` | `socket_l/_r` | equipment; `socket_stand_l/_r` |
| `hip_keel` | PV-105 | 2, `prepared` | `keel` | equipment; `keel_slide` |
| `hip_yaw` | PV-310 | 87 incl. child slot `cradle`; `access_policy: mounted` | `yaw` | equipment; `heavy_rack_yoke` |
| `hip_lean` | PV-320 | 43; `access_policy: mounted` | `lean` | equipment; `heavy_rack_cradle` |
| `front_guard_l` / `_r` | PV-500-L / -R | 10, `prepared` | `guard_l/_r` | equipment; `guard_rack_l/_r` |

**Nested in-place mount.** `hip_lean` mounts by crane into `hip_yaw`, which is
itself mounted in the pelvis. Confirm the crane-receiver path supports a nested
target slot. If not, `hip_lean` mounts into a pelvis slot that declares `hip_yaw`
as its frame parent.

**Part kinds.** Reused:

- `washer` (W-24, including the 8 ring washers);
- `w-12`;
- `pv-ring-half`, `pv-m24-140`, `pv-stop-half`, `pv-m12-60`;
- `pv-eye-pin`, keeping "with captive keeper";
- the leg's shared `S-24090` and the existing shared `H-12040`.

There are about 46 new kinds, one per part number, with -L/-R twins. M36×160 and
M36 washers duplicate the chest's specs; unify with the leg's renumbering pass.

**Retired:**

- the loose `pv-cylinder` kind;
- the context sources `PV-C-PEDESTAL`, `-BRACE`, `-LIFT`, `-H36160`,
  `-SERVICE` and `-CLEVIS` (the clevises fold into PV-110-L/-R);
- the PV-100, -110, -300, -310, -320 and -330 context copies;
- the "Prepared hip assembly" label.

The gantry, the `pelvis` crane task and the jaws stay.

### Equipment and code

- **`module_supports.gd`.** Four checks treat any filled pelvis slot as gantry
  work: `reacquire_error` (:172), lock pull-out (:190), jaw opening (:203) and
  `validate` (:307). With the root filled at stage start, all four fire
  immediately. Replace them with `gantry_work_fitted()`: filled pelvis slots
  outside `milestones.rig_built`.
- **`source_error("pelvis")`** adds `rig_built`.
- **The locks require the PV-303 / PV-313 slots.** Their glow nodes become those
  parts' meshes.
- **`manual_state()`** adds `yaw` and `lean`.
- **Pelvis insert:** keel slide and front bridge controls (one mechanism each, one
  shared zone), plus the gallery geometry.
- **New equipment** via the factory table and `game.zones`:
  - `cylinder_jig` (three supports, ganged clamp bar, ganged neutral wheel);
  - `socket_stand_l/_r` (clamp and turnover);
  - `guard_rack_l/_r`;
  - heavy-part rack supports for PV-300, `hip_yaw` and `hip_lean`.
- **Six new crane tasks** as data. No `seat_holds` overrides.
- **`captive_controls`:**
  - the six hip locks move onto the installed cartridge's PV-208 and start **in**
    once the build is ready;
  - add the catch, hose, U-loop, cassette, services and plate-latch controls.
- **`EquipmentRegistry`:** `slot_state_error`, `state_hold_error`.
- **Captive fasten:** one fasten fills a washer and a screw, for pelvis,
  `hip_lean` and `front_guard` captive slots.
- **Render:** hip enablement and the `render: "separate"` meta.
- **Cartridges up the lift:** the player carries one two-handed and rides the
  lift. Lift-shelf support for assemblies is optional later.

### Stage checkpoints (`build-stages.json`, `build_stages.gd`)

**New stages:** `hip_frame`, `hip_waist`, `hip_armour`, `hip_cylinders_a`,
`hip_cylinders_b`, `hip_guards`, in the chain given in the
[summary](#summary). Their titles and `you_do` text are player-facing, so write
them under the text rules.

**`pelvis` start.** Keep the `pelvis` id. Its start requires:

- `rig_built`;
- both locks in;
- `gantry_work_fitted()` false.

It no longer requires the cylinders.

**Runners:**

- `_pelvis()` ensures the locks are engaged instead of toggling them.
- `hip_frame`: build the sockets on their stands, turn them over, `_transfer` both
  trips, build the keel on the slide, run it in, then `_fill`.
- `hip_waist`: `_transfer` the bearing, `hip_yaw` and `hip_lean`; operate the locks
  and couplings before each gated `_fill`.
- `hip_armour`: captive fasten.
- `hip_cylinders_a/_b`: three builds on the jig supports, filled to `ready`.
- `_leg_dock`: `supplied_progress` skips assembly slots, so it must *mount* three
  ready cartridges as children (the `_orientation()` pattern) before `_fill`. Then
  the catches, hoses and U-loop, then the closures.
- `hip_guards`: needs the leg runner's LG-200 first.

### Must stay true (existing regressions)

- **Leg rise.** Holds after the code agent's fix: `rise+` needs the hip on the
  gantry. Test the real object with the hip mid-build on the rig.
- **Crane order.** Holds after the route-choice fix. Add the bare-crossbeam leg
  regression.
- **Delivery mechanics** (`pelvis_delivery_test`): source clamps open under load;
  the seated hip holds itself; the jaws need reacquisition; the locks hold with
  gantry work fitted. Its "unset waist pins reject source lifting" check moves to a
  `hip_waist` start or pulls the pins first. Add "no lift before `rig_built`".
- **Interchangeability** (`robot_content_test`): ring halves interchange by 180°,
  washers pool, undo to hands returns the actual UID, supported recovery works.
  Cylinder interchange means any `hip_cylinder` build in any of the six slots.
  The installation total changes.
- **Cylinder locks.** The checklist's "skip one cylinder lock" regressions become
  "pull one cartridge lock, and the release gate refuses".
- **Stage lists.** `stage_contract_test` and `stage_sequence_test` stage lists
  update.
- **Saves.** These must round-trip:
  - `save_roundtrip_test` and `save_roundtrip_stages_test`;
  - a hip mid-build on the rig;
  - a hip on the hook;
  - a stand partway through turning (saved stopped);
  - the slide out with the keel;
  - the cradle on its pin before the collar closes;
  - a guard hung before its pin;
  - a jig holding three builds.

  The pelvis definition change invalidates existing saves (no migrations): say so
  in the release note.
- **Last stage.** Stage setup still reaches `complete`. New tests go in
  `test_inventory.py` and the fast runner.
- **Collision cost.** `refresh_assembly_collision` rebuilds the whole tree per
  install. Measure install cost with the about 370-slot pelvis and its children
  before committing.

## Check and review plan

**Done (data only).** The scratch script `check_hip_steps.py` checks:

- conservation of all 598 objects;
- six PV-200 placements against six PV-201 roots;
- one placement each for the seven prepared children;
- ids, actions, tools and owners;
- prerequisites earlier and in the same or an earlier stage (external `leg:` ids
  allowed);
- every moving member marked `separate`;
- frame equal to owner;
- the spec's allocation table;
- one washer per bolt or screw;
- captive rows use captive fasten;
- no `seat_holds: false`.

Result: **PASS**.

**For implementation** (assembly-review skill, proportional scope):

- stock and ownership audit;
- wrong-variant rejection (L socket at R, guard L at R, S-24090 at a PV-H24080
  slot);
- any `cyl_n` in any slot, and undo of a cylinder back to two-hand carry;
- state-gate refusals and holds;
- the save cases above;
- the bare-crossbeam leg regression;
- the leg rise sweep.

Rendered review only if the user asks.

## Open questions

**For the user:**

1. **Six new stage picker entries.** *Recommend as listed.*

**Decided by the user (2026-12-20):**

- **Bolt mode: one at a time.** User decision 2026-12-20: one at a time for now;
  revisit after timing the first playable slice. Time HW-03 (24 bolts) in the
  first playable slice.
- **Band windows: yes.** Framed openings in PV-540 and PV-552-L/-R, no new parts;
  positions and sizes in the [spec](pelvis-and-waist.md#waist-bands). The moving
  band is fitted complete on the rig (decision 4).

**Settled in this revision** (the reviewer agrees, or the coordinator ruled):

- three-position jig, batches A and B before each dock;
- gallery with front bridge (spatial checks first; fallback the mobile platform);
- socket stands;
- captive keepers;
- jaws grip the PV-100 horns in the rear window; the rig clamps adapt rather than
  notching the skirts;
- front plate on standoffs;
- open-hook guard brackets;
- staged crossbeam root;
- hoses don't gate release;
- waist articulation check later and optional;
- M36 duplicates unified with the leg renumbering.
