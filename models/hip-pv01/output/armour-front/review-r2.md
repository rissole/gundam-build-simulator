# Hip front armour (Astra 13Lb), re-review after the round-1 fixes

2026-12-21 · Reviewer: the same independent Opus agent as [round 1](review-r1.md) ·
Commit d5596cf · Renders from the 13Lb `snapshot.blend` only (headless Cycles, square
pixels). The scene now includes the 14La rear armour and its stand-ins.

**Verdict: accept for the look demo at 4, with one fix required before the hip build
uses PV-511.** All the round-1 look fixes landed:
- **Guards:** 141 mm thick slabs, leaning to Y+1.18 at the hem, with chamfered
  perimeters.
- **Hinge knuckles:** visible in notches cut into each guard's top edge.
- **Top panels:** the ochre panels sit in pockets.
- **Lower guards:** an inset panel line, two hem bolts and an inner wear strip.
- **Outer plates:** closed boxes with an ochre front bevel.

The eight blocked fastener paths are the four PV-511 lug bolts and their washers.
Their heads face inboard, and since 14La a socket-crown stand-in sits 0.10 m inboard
of them. The thicker guards trap nothing.

| Silhouette | Part breakup | Colour | Detail density | Engineering | Game asset |
| :-: | :-: | :-: | :-: | :-: | :-: |
| 4 (was 3) | 4 | 4 | 4 (was 3) | 4* | 4 |

\* Engineering scores 4 on condition of fix 1. It is a change of bolt direction, not
a redesign.

## Removal paths: 55/63 or 63/63?

Both counts are true, for different scenes. I ran `models/tools/fit_check.py` on the
snapshots:
- **Parts and context:** `--parts hip_armour_front front_guard_l front_guard_r`
  against `context_hip context_legs` (plus `hip_armour_rear` where present).
- **Removal order:** `--sequence PV-501 PV-503 PV-500-L PV-500-R PV-505 PV-510-L
  PV-510-R PV-511 PV-502`.

| Scene | Paths | Blocking |
| --- | --- | --- |
| 13L round 1 (no socket-crown stand-in) | **63/63 PASS** | — |
| 13Lb | **55/63** | PV-H24080__6305/6306/6311/6312 hit `ctx_PV-110_crown_L/R` at 105 mm; their W-24 washers at 120 mm |

- **Why the counts differ:** PV-511 and its bolts are unchanged from round 1 (same
  bounds, 2,854 triangles). The bolts withdraw inboard (+X on the left, −X on the
  right). The socket-crown stand-in arrived with 14La. That makes 13Lb's statement
  ("also failed on the untouched scene") consistent with it.
- **Couldn't re-run on 14La's snapshot:** it had already been removed from the
  scratchpad.
- **Guards trap nothing:** in sequence, every top-panel bolt, bracket bolt, pin,
  guard and bracket clears.
- **Per-part mode:** removing each part alone with everything else in place, the
  PV-502 bracket bolts hit the guard at 95–125 mm. They did in round 1 too. They are
  reachable only with the guard off, which the build order already requires.
- **Solids and contacts:** 63/63 solids closed; 62 contacts seated, 0 interfering.
  PASS.

## Scores

**Silhouette 4.**
- **Guard section:** 93 mm at Z 10.0 rising to 141 mm from Z 9.0 down to the hem.
  The front face runs from Y 1.044 to 1.176, and the back face is unchanged. The side
  view now shows a solid, leaning slab.
- **Outer plates:** read as solid blocks from the front. Front and back returns run
  inboard to about |X| 1.86.
- **Knuckles:** the guard top drops to Z 10.24 over each bracket station, and the
  knuckle pairs show there. The sheet draws them standing above the edge; notches are
  an acceptable reading.
- **Outline IoU** (same selection as round 1): sheet front .639 → .710, side
  .476 → .556; turnaround front .657 → .735, side .442 → .531. The side numbers also
  include the new rear armour.

**Detail density 4.** The lower guards now match the thigh's language: an inset line,
two hem bolts, chamfers and the slot. The ochre panels are set into pockets rather
than glued on. The inset line's step around the slot is a little fussy next to the
turnaround's plain inset. That is optional to change.

**Colour 4.** The outer plates now carry ochre on the front bevel, the side wedge and
the rear edge. Each matches one sheet view (assembled front, side, back). From the
side, the three bands together look slightly busy. That is acceptable.

**Engineering 4\*.**
- **Thigh lifting the guard:** at rest the hem sits 27 mm off the thigh (46 mm in
  round 1; the new wear strip takes the difference). At +5° the guard lifts 4°, at
  +10° 6°, at +15° about 10°.
- **Back swing and splay:** −10° back swing leaves 0.175 m. At splay the guard clears
  by 29–30 mm and the outer plate by 0.233 m at 15°.
- **Service position:** the guard at 70° is clear of PV-505, the outer plate and the
  cap.
- **Keep-outs:** guard and knuckles 86 mm from the fixed band (21 mm in plan, as the
  run reports). Outer plate 73 mm from the gantry zone, 87 mm from the horn window and
  the horn, 64 mm from the cap.
- **The one fault:** the PV-511 bolt direction (above).

**Game asset 4.** 55,978 triangles (61,262 in round 1). The spring pins dropped to
5,680 each (from 8,240) and the top panels to 2,092 (from 4,316). The guards rose to
3,854 each, which is now where the detail is. The GLB has the same 17 unique meshes
and six shared materials.

**Part breakup 4.** Unchanged.

## Fixes

1. **Required:** flip the four PV-511 lug bolts and washers to outboard heads,
   withdrawing away from the hip after PV-510 comes off. Re-run fit_check with the
   sequence above and expect 63/63.
2. Record the spec changes: PV-501 now at Z 9.72–10.20, guard top notched to Z 10.24
   at the bracket stations, guard front face to Y+1.18.
3. Optional: close PV-510's underside inboard to about |X| 1.90 so the bracket
   doesn't show from below. Keep at least 0.2 m of splay clearance.
4. Optional: simplify the stepped inset line toward the turnaround's plain inset.

Reviewer renders (temporary, in
`/private/tmp/claude-501/s/291210374913/scratchpad/reviews/hip-13Lb/`):
- **Comparisons:** `cmp_front.jpg` and `cmp_side.jpg` (sheet beside the orthographic
  model).
- **Views:** `r_front`, `r_side`, `r_low34`, `r_eye34`, `r_hinge`, `r_outer`,
  `r_outer_front`, `r_hem`.
