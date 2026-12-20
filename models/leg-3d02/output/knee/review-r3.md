# Independent visual review: LG-01-3D-02 left knee (round 6) and thigh armour (round 11)

Reviewer: a fresh agent standing in for the designer. I didn't read NOTES.md, src/, briefs or logs. I used review-r2 only to see what had been asked for, and scored independently.

**What I looked at**
- References: LG-01 assembled, armour and structure sheets (v3) with the README's known drawing errors; turnaround v3; kit README finish contract.
- Specs: `design/legs/knee.md` (0–75° working range; "circular bearing caps recessed inside angular guards").
- Evidence: `output/knee/round-6/*` and `output/detail/round-11/outer.png`, plus `travel.json`, `fit.json` and `triangles.csv`.
- My own headless EEVEE renders of `leg-3d02.blend` with square pixels, a neutral grey world, a sun and two area lights.
  - To flex the knee I rotated the shin side about the axle (X axis at Z 5.10): LG-100, LG-300, LG-310, LG-346, their hardware and the calf shells. The guards and bearing covers stay on the fork, matching how `fit.json` fastens them.
  - The stand-in LG-340 cylinders were swung rigidly. They don't change length, so ignore their rod/eye mismatch in the flexed shots.
  - Renders are in `/private/tmp/claude-501/s/291210374913/scratchpad/reviews/knee-r3/`:
    - `m_side_flex.jpg`, `m_34_flex.jpg`, `m_rear_flex.jpg`: outer side, front three-quarter and rear three-quarter at 0°, 45° and 75°.
    - `m_knee_views.jpg`: front, back and inner side.
    - `guard_close.png`.
    - `m_thigh.jpg`, `m_thigh2.jpg`, `m_close.jpg`: thigh three-quarters, outer side, top, LG-210 pocket, rear top and front upper.

**Measured in the .blend**
- LG-320-L guard: X −0.821…−0.696 (125 mm thick), Y −0.610…−0.315, Z 4.70–5.56. It sits *behind* the LG-330 cover (Y ±0.307), not around it.
- Kneecap front: Y 1.06, so it is now only about 60 mm proud of the thigh front (Y 1.00). In r2 it was about 0.3 m.
- All five thigh plates now top out at one line, Z 8.506.
- Triangles: knee GLB 86,108 (60,512 unique); thigh GLB 125,830, of which the shells are 105,758 (LG-200 27,120; LG-210 26,188).

---

## Scores

| | Silhouette | Guard read 0/45/75° | Part breakup | Colour | Detail density | Engineering | Game asset |
|---|---|---|---|---|---|---|---|
| **Knee (r6)** | 4 | **3** | 4 | 4 | 4 | 4 | 4 |
| **Thigh (r11)** | 4 | — | 4 | 4 | 4 | 4 | **3** |

### Knee

- **Silhouette, 4.** The outer side reads as the assembled sheet's side view: ochre coffin cap in front, gunmetal drum, an ivory plate behind it, cylinder behind that (`m_side_flex.jpg` left). Front and back match the sheet (`m_knee_views.jpg`). The cap now sits almost flush with the thigh front, as drawn.
- **Guard read, 3.** See below.
- **Part breakup, 4.** The r2 polish items are done:
  - The cap has a clear upper/lower facet break about 40% down.
  - The bearing cover has a ring, a disc and a proud hex boss (`round-6/cover.png`).
  - The fork has a vent and bolted lugs.
- **Colour, 4.**
  - Ochre cap with ivory side returns; gunmetal drum and fork.
  - In neutral light the cap's lower plane samples #BB7405 and the upper plane #E5AD7B. That is consistent with K.Ochre #D4861D under the lighting.
- **Detail density, 4.** Restrained and kit-consistent. The guard itself is bare: two bolts on a blank face.
- **Engineering, 4.**
  - The guards screw to LG-110 tabs, and the cap is carried on LG-310 → LG-100.
  - `travel.json` shows no contact inside 0–75°. The nearest are LG-420 to the guard at 374 mm and calf to guard at 6.9 mm, but only at 120°.
  - My flex renders show no visible clash at 45° or 75°. The cap swings clear under the fork.
- **Game asset, 4.** 86k triangles with the six-material kit contract, UV0 and COLOR_0. It is heavier than it needs to be but proportionate to the kit library.

### LG-320-L / LG-325-L side guards (r2 asked for a rebuild)

The r2 defect is fixed. The crumpled C-clamp is gone. Each guard is now one clean faceted plate: an eight-sided outline, a bevelled face, two retained screws, and no shading noise at any distance (`guard_close.png`). It reads the same at 0°, 45° and 75° because it's fork-mounted, and nothing passes through it in that range.

Why it's still a 3:
- **Difference:** it's a flat paddle standing *beside* the bearing cover. The approved design puts the cover *inside* the guard:
  - knee.md Confirmed design: "visible circular bearing caps recessed inside angular guards";
  - the armour sheet draws LG-320/325 as a faceted wedge with the cap seated in it.
- **Where it shows:**
  - In the front three-quarter (`m_34_flex.jpg`) the guard looks like a separate sign plate stuck to the drum's back edge.
  - Edge-on from the front and back it's a thin card at the widest point of the knee (`m_knee_views.jpg`).
  - The side view only works because the assembled sheet's side view also shows a plate behind the drum.
- **Fix (small; keep everything else):**
  1. Extend each guard forward into a collar around the LG-330 rim. Use straight chamfered segments, giving a 6–8 sided outline about 0.75–0.8 m across. It can stay open at the bottom front if the cap bracket needs room.
  2. Seat the cover about 30–50 mm *below* the collar face, so it reads as recessed in the guard.
  3. Keep today's rear plate as the collar's rear lobe. Keep the 125 mm section, the face bevel, both S-24090 screws and the LG-110 tabs.
  4. Add a 60–80 mm return on the collar's outer edge so it isn't a flat card edge-on.
  5. Clearance is plentiful. LG-310 is ≥ 477 mm from the guard across the sweep. LG-300 is at X ≤ 0.401, and LG-155 is at X ≤ 0.525, against the guard at X ≥ 0.696. Re-run the 0–75° sweep afterwards.

  Without the collar, the knee doesn't match the confirmed spec. Alternatively, the designer could explicitly accept "plate beside the cap" and record it in knee.md, and this score becomes a 4.

**Note, not a score:** the guards reach X ±0.821 and the covers X ±0.804. That is beyond the "guard returns within X0.670" note in knee.md and the old X±0.80 transport bound. The legs README already flags cradle revision for the wider leg; add the knee width to that list.

### Thigh armour

- **Silhouette, 4.** Hexagonal front, taper to the knee and outward bias all match the sheet and turnaround. The top is now one consistent line (Z 8.506) with an ivory return along the rim (`round-6/above.png`). The interior is visible only from above the hip skirt.
- **Part breakup, 4.**
  - The five plates match the armour sheet one for one.
  - LG-200 now carries the inset border field.
  - The rear covers flank the dark channel as in the back view.
- **Colour, 4.**
  - The LG-210 top-front ochre is now a chunky chamfered block about 0.45 m long, as drawn, with the lower-rear sliver kept. It reads as a bolt-on tab laid across the LG-200/210 seam rather than a corner cap, but it is the right size and place.
  - No stray ochre elsewhere.
  - Ivory samples #CDC9C5 in neutral light, still slightly cooler than K.Ivory #D2C8BC, though the shader is the kit contract. Not worth a model change. If anything, warm it in the shared texture's dust tint.
- **Detail density, 4.** Slots, caution bar, "01" hatch, grab rail, rear-cover slots and bolt groups are at style-guide spacing. Every well I checked has a hex head.
- **Engineering, 4.**
  - The LG-210 notch is now a framed pocket with a dark liner, a pin and the grip block behind it (`m_close.jpg` top). The r2 black side box is gone.
  - Remaining nit: the pocket lip and the facet edges carry heavy black wear speckle. Along convex facet edges this still reads faintly as dashed "stitching" at mid distance (`m_close.jpg`, `round-11/outer.png` right edge). It is much better than r2 and doesn't block. Lower the edge-wear gain or raise the speck size threshold on ivory if there's a finish pass.
- **Game asset, 3.**
  - **Difference:** five mostly flat plates cost 105,758 triangles. LG-200 and LG-210 are about 27k each, about twice the knee's whole guard/cover group.
  - **Where:** the bevel loops and the well, slot and panel-line cuts carried through the flat skin.
  - **Fix:** run a limited dissolve on the coplanar skin regions, and keep cut geometry local to each insert. Target about 10–12k per large plate, 60–70k for the set. Fold this into the look-demo triangle-budget pass (look-demo-plan §"Triangle budget for the web build"). It doesn't change the look, so it doesn't block the look demo.

## Family read

The knee and thigh now read as one family with the turnaround: crisp ivory facets, an ochre knee, gunmetal joints and red caution marks. Nothing looks broken at gameplay distance.

The only part that still differs from the approved design is the guard's relation to the bearing cap. It is now clean but generic where the sheet has a signature guard-around-cap.

Out of scope here, but visible in every rear view: the stand-in LG-340 cylinders (context, not in the knee GLB) use a bluish "LG01 Polished rod chrome" (linear base 0.57/0.63/0.68, about #C7D1D9 sRGB). When the real cylinder model lands, use kit K.Chrome #D6D4D0.

## Verdict

| Part | Verdict |
|---|---|
| Thigh armour (r11) | **Accept for the look demo.** Game-asset 3 goes to the triangle-budget pass, not before the demo. |
| Knee (r6), all but guards | **Accept.** |
| LG-320-L / LG-325-L guards | **Fixes first (small):** add a faceted collar so the bearing cap sits recessed inside the guard, or have the designer record "plate beside cap" as accepted in knee.md. |
