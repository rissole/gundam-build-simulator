# Hip front armour (Astra 13L), round 1: independent visual review

2026-12-21 · Reviewer: fresh Opus agent, standing in for the designer · Asset
`models/hip-pv01/output/hip-pv01-armour-front.glb` · Renders from
`snapshot.blend` only (headless Cycles, square pixels).

**Verdict: fixes first.** The front guards' face outline, the central plate, the outer
plates' side face and the colour layout match the sheets well. The mechanics work.
Two armour problems hold it under 4: the guards are 43 mm boards and the outer plates
are thin skins. Both read as cardboard in the side and three-quarter views, and the
outer plates show a bare C-bracket in the front view. The lower guard faces are also
blank next to the detailed thigh armour.

| Silhouette | Part breakup | Colour | Detail density | Engineering | Game asset |
| :-: | :-: | :-: | :-: | :-: | :-: |
| **3** | 4 | 4 | **3** | 4 | 4 |

## Evidence

Run evidence (in the repo): [front](round-1/front.png), [side](round-1/side.png),
[low](round-1/low.png), [hook](round-1/hook.png), [service](round-1/service.png),
[exploded](round-1/exploded.png).

Reviewer renders and probes (temporary, in
`/private/tmp/claude-501/s/291210374913/scratchpad/reviews/hip-13L/`):
`cmp_front.jpg` and `cmp_side.jpg` (sheet beside the orthographic model at uniform
magnification; the sheet's front view is stretched 1.09× horizontally), `r_front`,
`r_side`, `r_low34`, `r_eye34`, `r_hinge`, `r_outer`, `r_hem`, `r_under` and
`r_swing15` (right thigh +15°, guard lifted 10°).

Measured on the snapshot:
- **PV-500 guard section:** 43 mm front to back at every height (ray casts at
  Z 10.3 to 7.9). PV-501 top panel: 65 mm proud of that.
- **PV-510 outer plate:** a 35 mm skin at |X| 2.12–2.155 with a rim and the ochre
  strip to 2.18. PV-511 sits behind it at |X| 1.83–2.03 with open space between.
- **Guard hem to thigh at rest:** 46 mm, at Z 7.86.
- **Outline check:** whole snapshot without `ko_*`, hip band Z 7.85–11.25. IoU:
  sheet front .639, side .476; turnaround front .657, side .442. The run's
  .772/.576 used a narrower selection. In this band the missing waist bands and caps
  count as misses.

## Scores

**Silhouette 3.** Front: the guard outlines, the tapered outer edges, the chamfered
top-outer corners and the hem height (Z 7.85) closely match the sheet. So do the
central plate and the gap around it. The outer plates do not. The sheet draws them as
solid blocks about 0.3 m wide with the hem kicked outward and an ochre outer bevel.
The model shows a thin sliver, a dark C-bracket and open space (`cmp_front`). The
sheet also shows a silver two-knuckle hinge above each guard top. In the model these
sit at Z 10.25–10.33, below the guard top edge at Z 10.35, and can't be seen from the
front. Side: the outer plate's face matches (1.0 × 1.35 m, chamfered corners, tapered
ochre strip with two bolts). The guard is a sliver. The sheet draws it about
0.15–0.25 m thick, leaning further forward (`cmp_side`).

**Part breakup 4.** The breakup matches the armour sheet item for item. PV-500-L/-R
guards each carry a PV-501 top panel on four bolts. Four PV-502 brackets fix with two
bolts and washers each, and two PV-503 spring pins have heads. PV-505 has four captive
bolts. PV-510-L/-R hang from PV-511 hinges with two bolts each. The exploded view is
clean and every seam is on a real part boundary.

**Colour 4.** Ochre goes on the top panels and the outer plates' tapered side strips.
PV-505 carries the red mark, the slots are dark and the hardware is gunmetal. The shared
kit materials match the thigh. One small miss: the assembled front view gives the
outer plates a broad ochre front-outer bevel. The model has only a hairline there.

**Detail density 3.** The top third of each guard is good. The lower two thirds of the
largest surface on the hip front have a single slot. Directly below, the thigh has inset
panels, panel lines, slots and bolt wells, so the hip front looks plainer than the leg
(`r_low34`, `r_hem`). The turnaround draws an inset lower panel with two bolts at the
hem. The 65 mm top panel on a 43 mm board looks glued on in the oblique views
(`r_hinge`). The outer plate's face is well detailed (raised inner panel, strip, three
bolt wells).

**Engineering 4.** The hinge reads well from above and behind: brackets, spring-return
pin with a head, and pinned bracket feet (`hook.png`). Clearance probes with the left
thigh rotated about the hip ball:
- **Forward swing:** contact at +5°. At +10° the guard needs 8°; at +15° it needs
  about 10° (85 mm clear at 10°). This agrees with the spec's 8–10° estimate and stays
  well inside the 35° allowance.
- **Back swing −10°:** 213 mm clear.
- **Splay:** outer plate 320 mm clear at 10° and 233 mm at 15° (the spec estimated
  210 mm). Forward 15° plus splay 15°: 169 mm.
- **Guard at the 70° service angle:** clear of PV-505 (97 mm) and the outer plate
  (583 mm).

Minor: the thigh lifts the guard by its hem, but the hem has no wear strip or pad.

**Game asset 4.** I re-imported the GLB: 63 instances (PV-511 exports as two primitives
each), 17 unique meshes, 61,262 triangles and six shared kit materials. It embeds no
textures. Owners and merge groups are in `triangles.csv`. The budget is skewed: the
two PV-503 pins take 16,480 triangles (27%), mostly hidden behind the guard top, and
each flat top panel takes 4,316. Each guard takes 2,176. The snapshot puts PV-501__002
and the right guard's bolts in the `front_guard_l` collection; the CSV owner
(guard_r) is correct.

## Armour's fault vs stand-in

**The armour's fault:** the guard thickness and lean, the outer plates as thin skins
with an exposed bracket, the hidden hinge knuckles, the blank lower guards, the ochre
bevel and the triangle skew.

**Caused by the stand-in, or by later runs:**
- **Missing dark mass.** The waist bands, socket caps, socket housings and bridge
  aren't modelled yet. That leaves white space between and behind the guards in the
  front view, and between the outer plate and the guard in the side view.
- **Floating mounts.** The ctx lugs that the PV-502 and PV-511 brackets bolt to hang
  in space, so the guards look unsupported.
- **The IoU deficit.** These gaps cause most of it, including the whole band zone
  above Z 10.35.

**The thigh junction** is set by decisions, not by this armour:
- **Front:** the guard hems overlap the thigh front correctly, 46 mm off at rest.
- **Side:** there is a 0.49 m gap between the outer plate's lower edge (Z 9.00,
  decision 2) and the accepted thigh top (Z 8.51). The sheet draws the thigh top
  about 0.5 m higher.
- **Re-check:** look again once the dark socket housings fill the space behind. If the
  gap still reads, fix the thigh top or a dark joint cover, not PV-510.

## Fixes (silhouette 3, detail 3)

1. PV-500: thicken the guards to 120–150 mm with a 30–40 mm perimeter chamfer.
2. Add the thickness at the front only. Keep the back face, so the hem stays 46 mm off
   the thigh (front face ≈ Y+1.18 at the hem).
3. That front face is past the spec's Y+1.08 working bound, which is only a ±0.2 m
   reading of the sheet. Record the change.
4. PV-510: close it into a box about 0.28 m deep (|X| 1.90–2.20). Add front, back and
   bottom returns that hide PV-511.
5. Give PV-510 an ochre front-outer bevel, as in the assembled front view.
6. PV-502/503: show the two knuckles about 80 mm above each guard top, or notch the top
   edge there. Keep at least 20 mm to the fixed band face at Y+0.80.
7. Lower PV-500: add a shallow inset panel line and two bolt wells at the hem (from the
   turnaround), plus a dark wear strip on the inner hem.
8. Optional: halve the PV-503 coil and the PV-501 triangle counts.
