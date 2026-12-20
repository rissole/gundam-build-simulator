# PV-200 hip cylinder: independent visual review

Reviewed on 2026-12-21. The asset is `models/hip-pv01/output/hip-pv01-cylinder.glb` with its round-3 evidence, plus my own headless Cycles renders of `pv200.blend` in this folder. I used a neutral grey studio light, so my renders are brighter than the evidence boards. I judged colour against both.

**Verdict: fixes first.** The cartridge is well built and follows the written spec (eye spacing, stroke, Ø70 rod, Ø160 × 90 eyes, rail overlap). The barrel, gland, chrome rod, rail and knurled pin read well. Three things keep it from matching the sheet and from being a clean game asset:

- The valve block and hoses are reduced to a nameplate.
- The surface grain and wear are too coarse for parts this small.
- At 84k triangles, one cartridge is too heavy to place six times.

| Silhouette | Part breakup | Colour/material | Detail density | Signature details | Engineering | Render/game asset |
|:-:|:-:|:-:|:-:|:-:|:-:|:-:|
| 3 | 3 | 3 | 4 | 3 | 3 | 3 |

## Evidence renders (this folder)

- `a1-assembled-34.png`, `a2-assembled-other.png`: the whole cartridge with pins, seen from both sides.
- `c1-base-end.png`, `c4-base-end-b.png`, `c3-valve-hoses.png`: the base end, valve block and hose pair.
- `c2-rod-end.png`, `c5-gland-pin.png`: the rod eye, gland, PV-208 knob and rail.
- `c6-base-eye-nopin.png`, `c7-rod-eye-nopin.png`: the eye bearings with the pins removed.
- `ex-loose-parts.png`: the loose bench parts as the player will see them. The framing is rough.

## Scores

### 1. Silhouette and proportions vs the sheet: 3

**Good.** The proportions follow the spec rather than the sheet's known stubby error. The long barrel, slim chrome rod and two round eyes match 1,323 mm neutral, and the rail runs along one side.

**Gap.** The sheet's silhouette depends on a chunky valve block standing proud of the barrel, with a hose pair sweeping off it. In the model, PV-206 is a plate 27 × 87 × 136 mm standing only about 27 mm off the barrel. PV-402 is a 190 mm pigtail lying flat along the barrel (`c3`, `a1`). Assembled, the cartridge reads as a plain tube with a rail.

**Fix.** Give PV-206 a body about 60–70 mm proud of the barrel (roughly 70 × 90 × 130). Put two port bosses on its outboard face and the elbows on those bosses, so the hoses rise off the block before turning toward the base end.

### 2. Part breakup: 3

**Reads well:**

- the barrel, with its recessed panel and ochre band
- the octagonal gland nut, with red marks and a bronze guide
- the chrome rod, clearly the brightest surface
- the pale-steel telescoping rail
- the knurled PV-208 knob on its block (`c5`)
- the parking lugs on PV-205
- the pins with their ochre keepers

**Weak:**

- **Base-end stack (`c1`, `c4`, `c6`).** The barrel's ochre band, its end flange, the PV-209 collar and the bolted end disc are four similar gunmetal rings with the same chipping. A player cannot tell which ring is the clockable collar. On the sheet the collar is a distinct narrower ring with an ochre stripe and a set screw.
- **PV-206** reads as a badge, not a valve.
- **PV-204 and PV-205** are near twins once loose (`ex`). This is acceptable, since both are spherical eyes and the lugs separate them, but the rod eye could take a threaded neck and flats as on the sheet.

**Fix.**

- Make PV-209 visibly different: a narrower ring that is either toothed or flatted, with clocking index marks and a radial set screw or lock tab. Use a slightly different finish from the barrel, such as steel instead of frame paint.
- Leave a visible gap or a dark seal line between PV-209 and the end disc.

### 3. Colour and material placement: 3

**Good.** The palette matches the approved kit: gunmetal frame, chrome rod, bronze races and gland guide, black rubber, ochre index marks and red warning bars.

**Gap 1: grain.** The shared bump/normal grain is coarse for parts this size. Pins, eye housings, balls, rail and gland show an orange-peel or leather texture (`c2`, `c6`, `c7`, the evidence board `07-interfaces`). That says cast or painted, not machined. A ground pin and a polished spherical ball should be smooth.

**Gap 2: wear.** The white scratch and chip albedo is large and dense on the collars, flanges and eye faces (`c3`, `c4`). It reads as white paint flecks at bench distance. On the kit board, the Ø328 cylinder carries the same pattern at about half the relative size.

**Fix.**

- Scale the detail UV about 2× (or 2–3×) on the PV-200 parts, because these are about half the kit cylinder's size.
- Reduce or zero the grain normal on K.Chrome, on the pin shanks and on the bearing balls.
- Mask chipping to exposed edges only, keeping it off machined faces and bolt circles.

### 4. Detail density: 4

There are bolt circles on the end disc, seal lines, bronze races with seal rings, keepers, a knurled pin, rail scale marks and ochre stops, decals and hose crimps. The plain mid-barrel matches the sheet.

Two parts are under-detailed against the sheet:

- PV-206 has no cartridge plugs or port bosses.
- The PV-207 slides are bare flat strips. The sheet shows a channel with end blocks and bolt holes.

### 5. Signature details from the sheet: 3

**Present:**

- octagonal gland
- knurled captive index pin
- ochre stripes and red marks
- parking lugs
- spherical eyes with races
- bolted base end
- elbow hose fittings

**Lost or moved:**

- **PV-206.** The sheet's chunky block, with two top ports and hex cartridge plugs, has become a flat plate.
- **PV-402.** The long sweeping hose pair is now a short flat pigtail.
- **PV-209.** On the sheet the collar sits between the gland and the rod eye; here it is at the base end. The spec ("an external collar clockable at the workstation") allows either place. If the base end is intended, it needs its own look (see §2) so the player can still find it.
- **Rod eye neck.** The threaded boss and jam detail is now a rounded lump (`c2`).

### 6. Engineering credibility: 3

**Convincing:**

- spherical plain bearings: a polished ball in a bronze-lined race, with seal rings (`c6`, `c7`)
- shouldered pins with captive cross-keepers
- a bolted end cap
- a gland with a bronze guide and wiper, per the section
- a chrome rod
- a telescoping rail that stays engaged through the full stroke, with the 106.5 mm minimum overlap shown

**A hydraulics-savvy builder will question:**

1. **Feed to the rod-end chamber.** The valve sits at the base end, and nothing visible reaches the annulus side: no rigid crossover tube, no gland-end port. The barrel wall is too thin for an internal passage. Fix: run a rigid steel tube with two clamps from PV-206 along the barrel to a port boss on PV-201 just behind the gland. It can be part of PV-201 or PV-206, so it adds no part number.
2. **Valve body.** A 27 mm body cannot hold load-holding (counterbalance) cartridges. This is the same fix as §1.
3. **Open ends.** The rail's box-section ends and the lug slots render as flat black voids (`c4`, `c7`). Cap the rail ends, or chamfer them and give them an inner wall.
4. **Spec check, not scored.** The pelvis doc says "Keep .08 radius around the actuator centreline". The rail reaches about R0.12 and the valve and hoses reach R0.10–0.12, measured from the object bounds. If the round-3 pin-path clearances supersede that rule, ignore this.

### 7. Rendering quality as a game asset: 3

**Good.** Shading is clean and smooth on curved parts, with no visible faceting. Bevels catch highlights, materials are consistent with the kit contract, every part is a separate node named by part number, and the colour mask attribute is present.

**Gap 1: triangle count.** The GLB has **84,376 triangles** for one cartridge (PV-204 alone is 14.2k, PV-205 13.7k, PV-201 11k). The bench builds six, so the hip carries about 506k triangles of cylinders. The approved kit cylinder is 32k, and the file is 3.9 MB. Fix: add a game LOD at about 25–30k per cartridge by reducing radial segments on the eyes, seals and bolt heads and using baked normals. Alternatively, keep the full mesh for the bench close-up only and swap to LOD1 once installed.

**Gap 2: surface scale.** The grain and wear scale from §3 also hurt the asset at game camera distances.

**Note.** The GLB embeds no textures and relies on the shared kit surface texture, per the finish contract. Confirm the Godot material picks it up on these meshes.

## Fix list, highest value first

1. **PV-206 and PV-402.** Make PV-206 a chunky block with port bosses, elbows and hex plugs, standing about 60–70 mm proud. Let the hoses rise off it. This restores the sheet's silhouette and signature.
2. **Rod-end feed.** Add the rigid crossover tube to a port boss behind the gland.
3. **Surface scale.** Halve the grain and wear scale on PV-200 parts. Make pins, balls and rod smooth. Keep chipping to edges.
4. **PV-209.** Give the collar its own shape and finish, with clocking marks and a lock screw.
5. **Triangle budget.** Add a LOD or decimate to 25–30k per cartridge.
6. **Smaller items.** Cap the rail ends, add end blocks to the rail, and give the rod eye a threaded neck with flats.

---

## Re-review: 2026-12-21, commit 1794bf0 (Opus finish pass + Astra 10b)

Same rules as the first review: I did not open NOTES, src, work, briefs or logs. I checked the round-4 evidence boards and rendered `pv200.blend` headless myself. Both GLBs were measured. I compared LOD1 with the full mesh at 3 m and 6 m using a 70° vertical field of view at 1080p.

The renders are in `/private/tmp/claude-501/s/291210374913/scratchpad/reviews/pv200/r2/`:

- `a1`, `a2`: the whole cartridge
- `v-valve`, `v-feed`: the valve block, hoses and crossover tube
- `c1`, `c6`: the base end and collar
- `c2`, `c5`: the rod eye, gland and index pin
- `lod-3m(-crop)`, `lod-6m(-crop)`: full mesh on the left, LOD1 on the right

**Verdict: ready for the game.** Every first-round fix landed and holds up in my own renders. Every column is now at 4.

| Silhouette | Part breakup | Colour/material | Detail density | Signature details | Engineering | Render/game asset |
|:-:|:-:|:-:|:-:|:-:|:-:|:-:|
| 4 (was 3) | 4 (3) | 4 (3) | 4 (4) | 4 (3) | 4 (3) | 4 (3) |

### What changed, by column

1. **Silhouette.** PV-206 is now a real block standing well off the barrel. Its elbows sit in a recessed port face, with two hex cartridge plugs underneath. The hose pair rises off it to the couplings at the collar. The sheet's valve-and-hose bump is back (`v-valve`, `a1`, `round-4/04`). The hoses run fairly flat rather than in the sheet's long loop. That is right for a parked pigtail, so I didn't mark it down.
2. **Part breakup.** PV-209 now reads as its own part: a toothed rim, ochre clocking ticks and a radial set screw, distinct from the bolted end flange beside it (`c1`, `c6`). Keeping it at the base end is justified by HC-A06. The valve block, gland, chrome rod, rail, knurled pin and both eyes all separate at a glance, including as loose parts (`round-4/06`).
3. **Colour and material.** The rod, bearing balls and pins are now smooth and polished. Grain is kit-scale. Wear is confined to edges and no longer flecks the faces. The surfaces now read as machined steel rather than castings (`c2`, `c6`, `v-valve`).
   - One small leftover: a regular row of white edge chips along the barrel's recessed panel and the rail edges reads like stitching (`v-feed`, `a2`, `c2`).
4. **Detail density.** New detail includes valve plugs and bosses, two pipe clamps on the crossover tube, a gland-end port boss, rail end blocks with bolt holes, and a threaded rod-eye neck with jam flats. The PV-207 slides are still plain flat strips. That is acceptable.
5. **Signature details.** Everything from the first-round "lost or moved" list is back except the collar's position, which is justified (see 2).
6. **Engineering.** A rigid tube in two clamps now runs from PV-206 to a boss just behind the gland, so the rod-end chamber has a visible feed (`v-feed`, `a1`). The valve body is now thick enough to hold load-holding cartridges. Rail ends are capped with end blocks. Two small leftovers:
   - Where the crossover tube enters the valve block, a flat black K.Gap void shows instead of a fitting (`v-feed`).
   - The parking-lug slots are still black voids. They are real catch slots, so they are fine.
7. **Render and game asset.** The full GLB is **96,108 triangles** (up from 84k) and LOD1 is **29,515**.
   - At 3 m and 6 m, LOD1 looks the same as the full mesh. The silhouette, valve block, hoses, crossover tube, rail, ochre and red marks all survive (`lod-3m-crop`, `lod-6m-crop`).
   - Six installed cartridges at LOD1 come to about 177k triangles. Keep the full mesh for the bench close-up only.
   - The GLBs still embed no textures. Their colour attribute is wired into the stock glTF base colour, so a plain glTF import tints the parts green and magenta. This is harmless if Godot always applies the kit shader to these meshes. I worked around it for the LOD renders, so those judge geometry, not final shading.

### Optional polish (nothing is below 4)

- Break up the regular edge-chip row on the panel and rail edges, or randomise its spacing.
- Put a straight fitting or union where the crossover tube meets PV-206, in place of the black void.
- Make sure in-game materials never fall back to the GLB's vertex-colour-tinted base colour.
