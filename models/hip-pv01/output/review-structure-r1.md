# Hip structure (Astra 11a-1 frame and keel, 11a-2 sockets and services), round 1 review

2026-12-22 · Reviewer: the same independent Opus agent as the hip armour reviews ·
Commit b530578 · Renders from `hip-11a/snapshot.blend` only (headless Cycles,
square pixels). I read only the runs' own check lines in NOTES.

**Verdict: fixes first, two fixes.** As a hands-on build the frame is credible and
reads as the structure sheet's anatomy:
- **Frame:** a 3.60 m crossbeam with bevelled horns, pedestal and diagonal braces,
  four lifting eyes, and the keel and manifold box.
- **Sockets:** domed, bolt-ringed housings with liners and catches, and six-port
  service cassettes.
- **Finish:** consistent kit materials.

Two things keep it from 4:
1. **A socket boss traps the outer plates.** A boss on each PV-110 blocks PV-510 and
   PV-511 from coming off. The run's "52 seated" never tested armour removal against
   the new structure.
2. **The knuckle zone is only half dark.** Dark clevis forks now bridge Z 8.6–9.0 at
   the three cylinder stations, but daylight still shows between them, most of all
   from the side.

| Part breakup | Structural credibility | Kit finish | Match to structure sheet | Knuckle zone with the thigh | Armour seats and comes off | Game asset |
| :-: | :-: | :-: | :-: | :-: | :-: | :-: |
| 4 | 4 | 4 | 4 | **3** | **3** | 4 |

## Checks

**Armour against the new structure** (`fit_check`, all front, rear and band armour as
parts; frame, keel, sockets, waist stand-ins and legs as context; the usual removal
sequence):
- 148/148 solids closed; 143 contacts seated, 0 interfering. The armour still seats.
- **Paths 144/148. Four fail:**
  - PV-510-L/-R, lifting +Z, hit PV-110-L/-R at 140 mm.
  - PV-511 hinges, withdrawing outboard, hit PV-110 at 18 mm.
  - The obstruction is one PV-110 boss per side at |X| 1.95–1.98, Y ±0.14,
    Z 9.23–9.28, just under PV-511's lower foot and the plate's bottom return.
- **Doesn't match the run's report:** the run reports "Armour PASS 52 closed, 52
  seated" and "117/117" for the structure stand pull. Neither covers armour paths.

**Structure removal:** the run's own requested sequence fails 153/157 (PV-111 left
behind; PV-102 ordering). It passes 117/117 only through an in-memory script under
`work/` that carries the sockets as stand-built subassemblies and appends the braces
before the pedestal. That order matches the build design (sockets bowl-up on stands,
keel on its slide), but the pass is not reproducible from committed tools.

**Horn ends:** improved. The horn end is now a bevelled gunmetal block with
light-steel jaw faces. It sits under the cap's ochre band and above the darker
housing (`a_window`). It now stands out from the cap and dome, though it is still
darker than the light-grey horn on decision page 1c. That's acceptable.

**Knuckle zone with the accepted thigh** (`a_side`, `a_low34`, `a_knuckle`,
`a_rear34`):
- **What's there now:** the grey dome and flat ring of the stand-in are gone. Dark
  housing flanges and clevis forks with orange-ringed pins reach down to the cylinder
  eyes at Z 8.6, and the PV-115 catches sit at the outer station.
- **From the front and the rear three-quarter:** the zone mostly reads as dark
  mechanism.
- **From the side:** there is daylight between the three forks under each housing.
  The sheet draws a continuous dark knuckle mass there.

**Match to the structure sheet** (`s_front`, `s_34`; these are guards-off views,
because my collection hide only partly worked; the rest of the armour still shows):
- **Present:** PV-100–105, PV-110 with bolt rings and red marks, PV-401 service
  blocks and PV-400. Clevises sit outside the ring, as the README corrects.
- **Missing:** the sheet's heavy faceted drum and its hose loops round each housing.
  Most of it hides under the armour.

**Game asset:** 159 instances and 306,780 triangles. The two PV-110 castings are
65k each, and much of them hides under caps, guards and plates. That makes them the
first candidate for the later unify/LOD pass, not a fix now.

## Fixes

1. Trim or relocate the PV-110 boss at |X| 1.95–1.98, Z 9.23–9.28 so PV-510 lifts
   and PV-511 withdraws. If the boss is PV-511's seat, give PV-511 an upward removal
   instead. Re-run fit_check with all armour as parts against the structure and
   expect 148/148.
2. Knuckle zone: close the side gaps between the three forks under each housing with
   housing-owned dark webs or a skirt flange down to about Z 8.65. Keep the
   cylinders' 30° eye articulation and the pin entry/extraction lanes.
3. Make the 117/117 stand pull reproducible from committed tools: socket
   subassemblies pulled as one, and braces before the pedestal.
4. Optional: add the sheet's hose loops (PV-402 runs) round each housing's outer
   face. That is where they show between the outer plate and the thigh.
5. Optional, at the unify pass: decimate the hidden faces of PV-110.

Reviewer renders (temporary, in this folder):
- **Assembled:** `a_front`, `a_side`, `a_low34`, `a_rear34`, `a_window`,
  `a_knuckle`.
- **Guards off:** `s_front`, `s_side`, `s_34`.
