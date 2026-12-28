# Hip cylinders on the workbench (2026-12-23)

**Status: built 2026-12-23** on a branch (the long holds, the jig removed, the cart and
barrel rack moved, pages in a row). Strings approved; B11 comes
later as its own change. Checks and
open items: [playtest checklist](../robot-workshop-playtest-checklist.md#hip-cylinders-on-the-workbench--2026-12-23).

User decision (2026-12-23): "these should be built on the normal workbench, there should
be no cylinder bench. sub-components should be built on the workbench." This replaces
[hip.md](hip.md) §4 (cylinder jig), decisions B8 (jig clamp) and B10 (jig layout), the
rod stop and their strings ([decisions](README.md#decisions-2026-12-23)).

## Conclusion

- **The six PV-200 cartridges are built on the four Foot Bay workbenches**, one
  cartridge per bench. A cartridge is 1.49 m long, too long for one magnetic stand (a
  0.55 m sphere), so it hangs **between a bench's two stands**, centred on the bench and
  lying along it. It turns there in the hand (R and the mouse).
- **The cylinder jig goes**, with its bed, wheel, clamp bar, three stations, the jig
  kit cart's place and the barrels' spot in the Heavy Module Bay. Its kit cart and the
  six barrels move beside the benches (east end, against the wall), on a new barrel rack.
- **Presses: −2 per batch** (the neutral wheel and the clamp release). Pages stay 9 per
  cartridge; each cartridge's pages now run in a row on its own bench instead of
  alternating between three stations.
- **What locks the cylinder** is unchanged: the cartridge's own PV-208 neutral index pin,
  fitted on the bench. B11 (retire the 6 gantry lock-pin taps) is recommended but not
  built here (below).

## Pages, before → after

| Page (per cartridge) | Before (jig) | After (workbench) |
|---|---|---|
| (start) | Lay the barrel on a jig station; the clamp closed itself | Hang the barrel between a bench's two stands (cued, as for every bench build) |
| Rod … Index rail (7 pages) | Unchanged | Unchanged |
| Index pin | Goal "Set the jig to neutral, then drop the index pin into the rail."; row "Set the jig to neutral" | Goal "Drop the index pin into the rail."; no machine row |
| Hoses | Row "Open the jig clamps" | No machine row |
| Order | Interleaved: page k on cyl 1, 2, 3, then page k+1 | In a row: all of cyl 1, then cyl 2, then cyl 3 |

## Where each cartridge is built

- Benches 1–4 (x 18.0–23.2, z 1.35–4.8) each have a **long hold** at the bench centre,
  1.65 m up (bench top 0.80 + pad 0.05 + the cartridge's 0.76 m half-length + 0.04 m),
  so the cartridge can turn and tilt without touching the bench top. It occupies both of
  the bench's stands: a stand refuses work while a cartridge spans its bench, and the long
  hold refuses while either stand holds something.
- One batch is three cartridges on three of the four benches. They wait there, finished,
  until their leg's dock page mounts them; by `hip_cylinders_b` the dock has emptied the
  benches again. The foot's bench builds are all mounted long before, so the benches are
  free.
- Stage setup puts batch A and B on benches 1, 2 and 3.

## How a finished cartridge reaches the hip

- Carry class two-hand, as before. The player carries it from the bench to the
  hip in the gantry (dock pages, unchanged), up a lift to the 8.4 m deck.
- Walk from the benches to a lift: about 26 m (left lift at x 1.9, z 24.05) or 27 m (right
  lift at x 19.6, z 31.0). From the jig it was 5.5 m. **About +21 m each way per
  cartridge, about 90 s more walking over the six** (2.8 m/s walk, 56 s running). This is
  the cost of the user's rule; record it for playtest.
- No crane: a cartridge is a two-hand carry, and the crane is for heavy assemblies.

## What replaces each jig job

| Jig job | Replacement |
|---|---|
| The clamp held the barrel while the gland nut was torqued | The magnetic stands hold the work. No clamp, no gate on the gland nut |
| The neutral wheel set the rod length | The PV-207 index rail is the gauge: it fits collar to rod eye only at neutral length (1.3226 m eye to eye). The wheel moved nothing in the game ("it rotated 90° and nothing else moved"), so nothing is lost |
| The wheel gated the index pins ("Set the jig to neutral first.") | The index pin needs only the rail, as its slot already requires. The `requires_state` on `jig_neutral` is gone |
| The index pins held the wheel at neutral | Nothing to hold |
| The jig cradles stored finished cartridges until the dock | The benches do |

## What locks the cylinders in the gantry (B11)

The lock is the cartridge's own **PV-208 captive neutral index pin** in its rail, fitted on
the bench. Hip design M6: "the lock goes in on the jig, and the cartridge travels locked".
With the jig gone the reasoning still holds, because the pin and rail never depended on
the jig. The gantry's lock-pin tap (`captive_controls`, "Insert lock pin") draws a
second pin at exactly that pin's place in the cartridge, (0.125, −L/2, 0). It is the
same pin twice.

**Recommendation: retire the six taps (B11, −6 presses).** The release gates
(`indexed_leg_rail` "complete", `module_supports` leg secured) would then check that each
mounted cartridge has both eye pins, which is what the lock's own `requires` already
checks. **Not built here.** It changes the leg dock pages (`author_hip_interfaces.py`,
`author_right_leg.py`), two gates in leg-rig and gantry code that other tracks are
editing, and the captive-controls save shape. It is a small follow-up of its own.

## Layout

- **Removed** from the Heavy Module Bay: the jig bed (3.3 × 1.6 m), the wheel and clamp
  bar, the three stations, the kit cart (4.0 m), and the barrels that lay on the floor
  (five narrow gaps in `layout_limits`). The floor south of the socket stands
  (x −1.4…4.9, z 17.2…21.2) is left open.
- **Since 2026-12-25 (V4p)** the parts and the barrels stand in the parts hall, at aisle 3's
  mouth, 19 to 25 m from the benches: the user saw the shelf below as "a random set of PV
  parts along a wall". What follows is what it replaced.
- **Added** to the Foot Bay's east strip, between bench 1/4 and the east wall:
  - the cylinder kit cart, the same four modules facing west, against the wall
    (x 25.23–25.83, z 2.15–6.15);
  - a barrel rack against the wall south of the cart (x 24.43–25.83, z 6.15–7.65): a
    slate frame on four legs with black saddle pairs for the six barrels, lying along x
    (it was in the hip design but never built: the barrels lay on the floor).
- A walkway of at least 1.2 m stays between the benches and the cart and rack.

## Strings

Approved by the user 2026-12-23 unless marked. Every error or instruction carries a verb and
names the thing; build ids (cyl_1) never reach player text.

| Where | Old | New |
|---|---|---|
| Index pin page goal | Set the jig to neutral, then drop the index pin into the rail. | Drop the index pin into the rail. |
| Stage `hip_cylinders_a` | Build three hip cylinders on the cylinder jig. | Build three hip cylinders on the workbenches. |
| Stage `hip_cylinders_b` | Build three more hip cylinders on the jig. | Build three more hip cylinders on the workbenches. |
| Stand refusal, cartridge spans the bench; also a long hold another cartridge takes | – | Move the hip cylinder off that bench first. |
| Long-hold refusal, a stand is in use | – | Move the ‹part› off stand C first. (the work's name, the stand's letter) |
| Stage-start refusal | Build cyl_1 on the cylinder jig. | Build the first hip cylinder on a workbench. (second … sixth) |
| Stage-start refusal (approved, M20–M22) | cyl_1 must be a bare barrel on its rack. | Put the first hip cylinder's bare barrel back on its rack. |
| Stage-setup failure (approved, M20–M22) | cyl_1: every workbench is taken. | Clear a workbench for the first hip cylinder. |
| Undo a mounted cartridge, no long hold free (approved, M20–M22) | Clear a workbench stand before undoing the mount. | Clear a workbench before undoing the mount. (other builds unchanged) |
| Model refusal (approved template, new place word) | Put the hip cylinder on the workbench stand first. | Put the hip cylinder on the workbench first. |
| Cut | Cylinder jig: Set neutral / Release neutral / Open clamps / Close clamps; Set the jig to neutral first.; Open the jig clamps first.; The clamps are open. / closed.; Unknown jig control.; Fit every index rail first.; Set the jig to neutral; Open the jig clamps | – |

Collision refusals name the barrel rack "barrel rack" (`player_name`): the hip rig builds it, but
it stands by the benches.
