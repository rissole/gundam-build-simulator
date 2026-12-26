# Run 14b: the fan's coil, nose plate and guard; the intake's stone mesh, paper filter and wire spring

**Plain test shapes with the numbers below passed for all six, export and all.** Take the numbers, not their plain look.

Read [README.md](README.md) first; with it this brief is complete. RUN is `chest_filter`. Size: about 15 steps.

Three belong to the fan the player winds by hand: six copper **coils** on the iron core's teeth, the ochre **nose plate** that holds seven blades with one screw, the wire **guard** hung on the fan's arms with a quarter turn. Three lie in the drawer that slides into the intake from above: a **mesh** against stones, a folded paper **filter** against dust, a sprung **wire** that holds both down. The player sees all six from both sides, in the hand and on the bench.
**Where they go,** view once: `design/torso/chest/parts/intake-apart.jpg`, pictures 3 and 4.

## Parts

| CH- | Part | Copies | Finish | Size, mm | Triangles | Shape it as |
| --- | --- | --- | --- | --- | --- | --- |
| 871 | Coil | 6 | Copper | 8 × 56 × 22 | 450 | A wound loop: turns of thick wire you can count, round corners |
| 878-C | Nose plate | 1 | Ochre | 108 × 4 | 1000 | Pressed steel dome round one screw, notched where the blades sit, *relieve* |
| 879-B | Fan guard | 1 | Ochre | 380 × 4 | 3100 | Four rings of round wire, domed, spokes welded over them, four hooks |
| 879-G | Stone mesh | 1 | Frame | 811 × 501 × 4 | 4600 | Expanded metal: diamonds in a frame, slanted walls, *relieve* |
| 879-H | Filter | 1 | Ivory | 811 × 501 × 43 | 1100 | Folded paper in a frame, pleats up and down on both sides, *relieve* |
| 879-J | Wire spring | 1 | Ochre | 811 × 501 × 4 | 1100 | One round spring wire along the frame, four loops for the fingers |

## Numbers that passed, robot millimetres

The fan's axis runs along Y at X 1760, Z 14230; the front is +Y. `P(ra, q, y, a)`: radius `ra`, angle `q` (0 at +X, 90 at +Z), `a` across: X = 1760 + ra cos q - a sin q, Z = 14230 + ra sin q + a cos q.

**871,** drawn at q 0, so its long way is Y, its width Z, and it is wound round X
- Ten rings of points along X, each a rounded rectangle, half 28 - e by 11 - e, corner radius 2.4 - 0.7 e, four points a corner. (Radius from the fan's axis, e): (36.5, .9) (37.3, 0) (38.4, 0) (39.05, .95) (39.7, 0) (40.9, 0) (41.55, .95) (42.2, 0) (43.3, 0) (44.7, 1).
- **A corner radius of 3 moves kept points.** The hole through it is the design's: `r.holes` last.

**878-C**
- In front a dome joined on, turned, (Y, radius): (1696, 46) (1697.3, 46) (1702.6, 24) (1702.9, 16) (1697.3, 11.5) (1696, 11.5). The screw's head sits in the hollow in its middle: nothing new inside radius 11.5.
- Behind it hollow: (1690, 17) (1698.6, 18.5) (1697.6, 27) (1690, 47).
- Seven notches in the rim at q 12.86 and every 51.43, radius 47 and out, 6 wide at Y 1695.8, 11 at Y 1702.

**879-B**
- First cut the design's flat rings and spokes away, all of Y 1570 to 1578.5; only the hooks behind it stay. Then build it new.
- Rings at radius 85, 119, 153, 188, wire radius 2, the outer one 2.2, six sides; 30 round each, 36 on the outer.
- Domed to the back, away from the blades: Y(ra) = 1576 - 8 (1 - ((ra - 85)/103)²).
- Spokes at 0, 90, 180, 270: one bent wire of radius 2 through radius 81, 102, 119, 136, 153, 170, 189.5, at Y(ra) - 3.
- Hooks: a strap 8 wide at q 52, 142, 232, 322, from (radius 118, Y(119) ± 1.5) to (156, Y(153) - 1.5), (156, 1579.5) and (146, 1579.5). It ties each hook to two rings: without it the hook hangs in the air.
- **Nothing new in front of Y 1579.5:** the arms are there, and the guard turns 8 degrees to lock.

**The drawer's three** share one outline, (X, Z): `IN = [(1510.8, 13723.5), (1876.2, 13806.6), (2011.7, 14534.9), (1587.1, 14418.3)]`. `quad(F, u, v)` is the point of outline F at u (0 to 1, first corner to second) and v (0 to 1, first to fourth).

**879-G,** Y 1781.8 to 1785.8
- Frame 17 wide: `F = inset(IN, 17)`. Diamonds in it, 7 across and 13 up: with hu = 1/14, hv = 1/26, one round each (i hu, j hv) with i + j odd, corners at ± hu and ± hv, halves along the frame. Each made smaller by 3.9 behind and 3.2 in front: bars 7.8 and 6.4 wide. Thinner ones were refused.
- **Build it in one go, not with 200 cuts:** those gave 6652 triangles, this 3892, and no film can stay over a hole:

```python
from mathutils.geometry import tessellate_polygon
def sheet(r, o, outer, holes, back, front):          # outlines of (X, Z); back and front are (Y, by how much each hole is smaller there)
    bm = bmesh.new(); V = []
    for y, e in (back, front):
        L = [turned(outer)]+[inset(h, e) for h in holes]; v = [[bm.verts.new(r.local(o, (x/1000, y/1000, z/1000))) for x, z in l] for l in L]; V.append(v); flat = [q for l in v for q in l]
        for t in tessellate_polygon([[Vector((x, z, 0)) for x, z in l] for l in L]): bm.faces.new([flat[k] for k in t])
    for a, b in zip(*V):
        for k in range(len(a)): bm.faces.new((a[k], a[(k+1) % len(a)], b[(k+1) % len(a)], b[k]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    if bm.calc_volume(signed=True) < 0: bmesh.ops.reverse_faces(bm, faces=bm.faces)
    m = bpy.data.meshes.new('sheet'); bm.to_mesh(m); bm.free(); return m          # then r.swap(o, m)
```

**879-H,** Y 1738 to 1781.4
- Frame 14: `F = inset(IN, 14)`. Twelve pleats across it, wedges from v 0 to 1. In front twelve, centred on u = (i + .5)/12, from Y 1781.4 down to 1756; behind eleven, on u = (i + 1)/12, from Y 1738 up to 1763.4. Half as wide as .33/12 of u at the face, .04/12 at the bottom.
- Start each wedge 2 outside the face **with the same slope,** in one go. More pleats left walls under 6.

**879-J,** Y 1733.5 to 1737.6
- One closed round wire through `inset(IN, 2.05)` at Y 1735.5, radius 2.05, corners bent with 5. Eight sides **with flats towards ±Y,** not ridges: ridges moved kept points. The wire itself stays on that line all the way round.
- Four loops of wire, radius 1.7, six sides, inwards: two on the top side at a quarter and three quarters, one in the middle of each long side. Points (along, inwards): (-27, .4) (-19, 3) (-14, 14) (-6, 19) (6, 19) (14, 14) (19, 3) (27, .4). Deeper, or outwards, there is no room.

## In this run

- **Each part:** `r.body(o)`, shape, `r.holes(o)` last. No `broken` on any of them: it costs hundreds of triangles on wire. Chamfers belong in the outline.
- `from curved import *` after `chest`: `build(('turn', (1.760, 0, 14.230), (0, 1, 0), [(y, radius), ...], 24), at)` for turned things and rings, `build(('hull', [corners]), at)` for wedges, `rings(r, o, rows, place=lambda x, y, z: (x, y, z))` for a bent wire with ends, all in metres, `at = r.parts[o.name].at`; `inset` and `turned` for outlines.
- `r.relieve('878-C', '879-G', '879-H')`; `r.as_drawn('879-G', 'a sheet 4 mm thick: its form is its holes, which the check cannot count')`; `r.together('879-J', 'laid into the drawer from behind, on the bench, before the drawer slides in')`. No `r.plain`.
- **The other intake uses 879-G, -H and -J turned over, front to back,** and the check doesn't know. So keep both faces of the filter alike, at least 35% of either face of mesh and filter flat, and the spring the same towards both.
- **Where this run could stay dull:** the coil's inside, the back of the nose plate, the filter's frame, the guard's hooks. Look at each.
- **Yours on top, within the triangles:** a fourth turn or the wire's end tucked in on the coil's outer face; ribs or a rolled rim on the nose plate; a real hook with a stop; a turned-in rim on the mesh's frame; the filter's frame as folded card with mitred corners and a sealing bead along its outer sides. The mesh fits 0.4 from the filter and 2 from what stands in front: nothing may stand out of its two faces.
- **Order:** 879-H, 878-C, 879-B, 871, 879-G, 879-J.

## Done

`r.finish(budgets={'CH-878-C': 1000, 'CH-879-G': 4600, 'CH-879-H': 1100, 'CH-879-J': 1100}, grow={'CH-879-B': .012, 'CH-879-J': .024})` prints PASS for all 6, in at most 2 rounds. Report as the shared page says.

**Coordinator,** from the root of the worktree `swarm/M3`, one Blender at a time: `start.jpg` and `facts.txt` in `models/chest/work/chest_filter/` are drawn on this data (not in git). Each round `python3 models/chest/src/run.py chest_filter`, then `run.py chest_filter look 879-H 878-C 871` to see parts large.
