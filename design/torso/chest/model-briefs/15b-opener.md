# Run 15b: the hatch's opener, from the motor's small gear to the yellow gear on the chest

**Plain test shapes with the numbers below passed for 14 of the 16, export and all.** 886-E and 887-D failed on one line each; their numbers here are mended, not tried again. Take the numbers, not the plain look.

Read [README.md](README.md) first; with it this brief is complete. RUN is `chest_opener`. Size: about 25 steps.

A motor in a dark roller lifts the chest's door. The player stacks its insides piece by piece on the bench and sees them turn: a small **motor gear**; three rounds of three bronze **planets** on a **carrier** whose own middle gear drives the next round; a **clutch** of bronze and steel plates, squeezed by a yellow cone spring; a **cup** that takes the turn to the **shaft**; outside the roller a **pinion** that climbs round the yellow **hinge gear**. Every piece is held in the hand and looked at closely. **This run is about machined metal: real teeth, turned shoulders, crisp slots.**
**Where they go,** view once: `design/torso/chest/parts/hatch-apart.jpg`, the picture of the opener.

## Parts

| CH- | Part | Copies | Finish | Size, mm | Triangles | Shape it as |
| --- | --- | --- | --- | --- | --- | --- |
| 885-B | Ring gear | 1 | Steel | 111 × 91 | 3000 | A drum, 66 teeth inside; outside turned down between its seats |
| 885-C | Motor gear | 1 | Steel | 28 × 22 | 1000 | 18 teeth, a bore in one end |
| 885-D | Planet gear | 9 | Bronze | 20 × 28 | 800 | 24 teeth, both faces sunk |
| 885-E | Planet carrier | 3 | Steel | 55 × 66 | 1600 | A plate cut to three arms, three ground pins, an 18-tooth gear on the other side |
| 886-A | Clutch hub | 1 | Steel | 48 × 68 | 2100 | Flange and sleeve: eight splines, a thread at its end, a toothed socket behind |
| 886-B | Bronze plate | 3 | Bronze | 4 × 68 | 1100 | Ring with eight teeth inside and oil grooves on both faces |
| 886-C | Steel plate | 3 | Steel | 4 × 89 | 1000 | Ring with six tabs outside, six round holes |
| 886-D | Cone spring | 1 | Ochre | 8 × 60 | 800 | One coned disc of spring steel, 2 thick |
| 886-E | Clutch nut | 1 | Bronze | 9 × 42 | 900 | Round nut, four slots for a hook spanner |
| 887-A | Clutch cup | 1 | Frame | 77 × 90 | 1300 | Drum open at one end, six slots for the tabs, a hub behind |
| 887-B | Opener shaft | 1 | Steel | 434 × 18 | 990 | Ground shaft: broken ends, crisp key seat and ring groove |
| 887-C | Tube disc | 2 | Frame | 44 × 91 | 1500 | Aluminium plug with kidney pockets in both ends |
| 887-D | Opener tube | 1 | Frame | 828 × 100 | 2400 | The dark roller: fine turned lines near its ends |
| 889-A | Pinion key | 1 | Ochre | 21 × 6 × 5 | 420 | A square key |
| 889-B | Pinion | 1 | Steel | 24 × 67 | 1500 | 25 teeth, both faces sunk |
| 896 | Hinge gear | 1 | Ochre | 27 × 117 | 3300 | 45 teeth, sunk web, a hub that reaches the chest's lug |

## Numbers that passed, robot millimetres

All axes run along X: the opener's through `A = (Y 2177.5, Z 14533.8)`, the hinge's through `H = (Y 2120, Z 14600)`. `pt(c, ra, q)` = (Y, Z) = (c0 + ra cos q, c1 + ra sin q): **angle q is 0 at +Y and 90 at +Z.** Planets stand at radius 23.1 round A, at q -64, 56 and 176.

**Teeth.** `teeth(n, q, low, high, wl, wh)`: one tooth at angle q, four points a tooth, half as wide as `wl` of a pitch at radius low, `wh` at radius high.

| | n | a tooth at q | low | high | wl | wh | X |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 885-C, 885-E's gear | 18 | -54: a **gap** at each planet | 8.5 | 11 | .30 | .155 | C -180.5..-153; E -151..-120 |
| 885-D, round its own middle | 24 | -64: a **tooth** at the sun and at the ring | 11.8 | 14.2 | .30 | .155 | -175..-155 |
| 885-B, inwards | 66 | -61.27: a **gap** at each planet | 37.7 | 35.3 | .30 | .165 | **-172.2**..-70 |
| 886-A's socket: a cutter, not metal | 18 | -54 | 9 | 11.35 | .34 | .19 | through X -51 to the back |
| 889-B | 25 | 130.98: a tooth at the hinge gear | 28.1 | 33.75 | .31 | .13 | 403.5..427.5 |
| 896 | 45 | 314.98: a gap at the pinion | 53.1 | 58.75 | .31 | .13 | 403.5..427.5 |

Worked through with every neighbour: nothing overlaps, .06 to .35 of air. **Wider or longer teeth clash; a tip under 1.0 is refused.** Parts named with `teeth=` may be that thin, the rest of the run not.

- **885-B.** Before the teeth, X -180.8..-172.2, a plain bore of radius 38.4: the three screw holes reach X -172.5 and would lay a tooth's root open. Outside, bands X -147..-131 and -119..-103 turned down to 43.4, sloped 3: the radial screws at X -160 and -90 stay clear. Its face at -180.8 bears on the motor.
- **885-C.** Bore 6.2 from -180.5 to -165.5, then a centre dimple.
- **885-D.** Bore 5.7. Both faces sunk 1.6 between radius 7.4 and 10.3.
- **885-E.** Plate X -154.4..-149.6, radius 33, cut back between the pins by three circles of radius 13 at radius 36, q -4, 116, 236. Pins radius 5.5 from X -175, ends broken .8. **In the middle of its pin side sink it 1.6 deep, radius 12:** the last gear's end lies in there; the design overlaps.
- **886-A.** Eight grooves along the sleeve at q 0, 45 …, 3.2 wide, down to radius 13, from X -59.5 to the open end. Thread: three V-grooves .9 deep at X -25.6, -22.6, -19.6; four if they fit.
- **886-B.** Eight teeth inwards at the same angles, 2.6 wide, tips at radius 13.25, X .3 inside both faces. Oil grooves on both faces at q 22.5, 67.5 …, 2.4 wide, .9 deep, **from radius 20.5 to 28.5 only:** the outer land stays whole.
- **886-C.** Six tabs at q 0, 60 …, 8 wide, out to radius 44.3, .3 inside both faces. Six holes of radius 4.5 at radius 29.5, q 30, 90 ….
- **886-D.** Large end towards the plates. (X, outside, inside): (-34.4, 30, 27.5) (-32.6, 30, 26) (-28.6, 19.5, 15.2) (-26.8, 17.5, 15.2).
- **886-E.** Four slots at q 45, 135 …, 5.2 wide, down to radius 18.4, open towards +X only, from **X -24.4**: the other face bears on the spring, and slots through it moved kept points.
- **887-A.** Six slots at q 0, 60 …, 8.8 wide, through the wall, from the open end to X -33.5. Six round holes of radius 6 through its floor at radius 31, q 30, 90 …
- **887-C.** Both ends: a kidney pocket 11 deep, radius 20 to 39, q 102 to 252. On the other side the two M10 screws cross.
- **887-D.** One turned profile of 40 sides, lines .8 deep at X -415, -411, 384, 388 already in it. Cut in afterwards they cost 2800 triangles.
- **889-B.** Both faces sunk 4 between radius 15 and 25. The key's slot is the design's, at q -4.
- **896.** Both faces sunk 4 between radius 40.5 and 49.5, but left full from q 80 to 112. A hub on the +X side out to **X 430.3,** radius 11.2 to 36.8: the chest's lug stands at 430.5, and without the hub four screws would pull over an empty gap. **No teeth from q 79 to 113:** there it stays at the root's radius 53.1; the link's pin passes, and teeth would be slivers. The pinion never comes so far.

## Building a gear

In one go, not by cutting 66 gaps. Outer outlines from end to end, a turned profile through the bore, `tessellate_polygon` for the two ends:

```python
from mathutils.geometry import tessellate_polygon
def teeth(n, q, low, high, wl, wh): return [(ra, q+360/n*(i+w)) for i in range(n) for ra, w in ((low, -wl), (high, -wh), (high, wh), (low, wl))]
def ring(ra, n): return [(ra, 360*i/n) for i in range(n)]
def gear(o, c, layers, prof, m=24):       # layers: (x, outline); prof: (x, radius) from the first end inwards, through the bore, to the last end
    bm = bmesh.new(); at = lambda x, p: bm.verts.new(r.local(o, (x/1000, *[v/1000 for v in pt(c, *p)])))
    O = [(L, [at(x, p) for p in L]) for x, L in layers]; I = [(ring(ra, m), [at(x, p) for p in ring(ra, m)]) for x, ra in prof]
    for (L, u), (K, v) in ((O[0], I[0]), (O[-1], I[-1])):
        flat = u+v
        for t in tessellate_polygon([[Vector((*pt(c, *p), 0)) for p in l] for l in (L, K)]): bm.faces.new([flat[k] for k in t])
    for R in (O, I):
        for (_, u), (_, v) in zip(R, R[1:]):
            for k in range(len(u)): bm.faces.new((u[k], u[(k+1)%len(u)], v[(k+1)%len(u)], v[k]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    if bm.calc_volume(signed=True) < 0: bmesh.ops.reverse_faces(bm, faces=bm.faces)
    me = bpy.data.meshes.new('gear'); bm.to_mesh(me); bm.free(); return me                  # then r.swap(o, me), then r.holes(o)
```
Broken tips: a first and a last layer with `high` smaller by .8 (1.5 on 889-B and 896), .8 (1.5) before the end. The planets have none: nine copies. The ring gear is the same idea turned inside out: one closed row of outlines, and where 48 corners meet 264 a tessellated ring.

## In this run

- **Order in each part:** `r.body(o)`, shape or `r.swap`, `r.holes(o)` last. No `broken` on anything with teeth; .5 to 1 elsewhere, better in the profile itself. Turned things with `from curved import *`, `build(('turn', (0, y, z), (1, 0, 0), [(x, radius), ...], 32), at)`, metres.
- `r.relieve('885-B', '886-A', '886-B', '886-C', '886-E', '887-A', '887-C', '887-D')`.
- `r.together` with `teeth=`, each with a reason (left out, the check wants the plain disc back): 885-B [885-D, 885-E]; 885-C [885-D, 885-E]; 885-D [885-B, 885-C, 885-E]; 885-E [885-B, 885-C, 885-D, 885-E, 886-A]; 886-A [885-E, 886-B, 886-D, 886-E]; 886-B [886-A]; 886-C [887-A]; 887-A [886-C, 887-D]; 889-B [896]; 896 with '888', '883', '887-B' given and teeth [889-B].
- `r.as_drawn` for 887-B (a ground shaft that carries the whole turn: no waist), 887-D (a drawn tube, 4 thick: grooves up to .8 deep only) and 889-A (a key cut from ground bar). `r.coil('886-D', 'a coned disc: the design draws the room it needs')`. No `r.plain`.
- **Where this run could stay dull:** the hub's back, the cup's floor, the discs, the roller. Look at each.
- **Yours on top, within the triangles:** a rolled lip at the cup's open end, a turned step where its hub meets its floor, thin rims round sunk webs, a second fine line on the roller, a chamfer at each slot's mouth.
- **Order:** 885-D, 885-C, 885-E, 885-B, 896, 889-B, 886-A, 886-B, 886-C, 887-A, 886-D, 886-E, 887-C, 887-D, 887-B, 889-A.

## Done

`r.finish(budgets={'CH-885-B': 3000, 'CH-885-C': 1000, 'CH-885-D': 800, 'CH-885-E': 1600, 'CH-886-A': 2100, 'CH-886-B': 1100, 'CH-886-C': 1000, 'CH-886-D': 800, 'CH-886-E': 900, 'CH-887-A': 1300, 'CH-887-C': 1500, 'CH-887-D': 2400, 'CH-889-B': 1500, 'CH-896': 3300})` prints PASS for all 16, in at most 2 rounds. Report as the shared page says.

**Coordinator,** from the root of the worktree `swarm/M3`, one Blender at a time: `start.jpg` and `facts.txt` in `models/chest/work/chest_opener/` are drawn on this data (not in git). Each round `python3 models/chest/src/run.py chest_opener`, then `run.py chest_opener look 885-E 886-A 896` to see parts large.
