# Run 1b: the rear and front walls and the foot rib again

This brief is self-contained with [run 1's](01-bone-box.md) section "Datums and faces that must not move" and the two shared pages that [README](README.md#what-every-run-shares) names. Don't open other documents. RUN is `arms_bone_box`.

**Where it stands.** `models/arms/src/arms_bone_box.py` is there. Six parts are accepted: 151, 152, 154, 156, 157, 159. **Leave their functions and everything they call exactly as they are.** Write 153, 158 and 155 again, in functions of their own, and take out `panels` once nothing calls it.

**What was wrong.** On 153 and 158 the inner and outer fields took turns, so both faces show scattered slots: no rail, no rib, nothing that carries a load. On 155 the pockets are small odd holes of five shapes, and 9 of its faces fold over themselves.

**Look.** View once each: `models/arms/output/arms_bone_box.jpg` (row 1 third and row 2 third are the two to replace; row 2 first and second are the family) and `models/boosters/output/boosters_thrust_forged.jpg` (the beams' bays and struts).

## 153 and 158, the walls: one forged web between rails

16 thick. **The same bays on both faces, back to back: 6.5 deep outside, 3 deep inside,** so 6.5 of web is left, and rails, cross ribs and struts stand at the full 16. Every bay: corners cut or rounded 14 to 20, walls drafted 2, floor flat. A bay over 200 high gets **one diagonal strut 22 to 26 wide,** the same strut on both faces, and the next bay's strut leans the other way, so the wall reads as a truss from 3 m. No other slot, groove or small field anywhere.

| Wall | Outer bays, X and Z | Inner bays |
| --- | --- | --- |
| 153, outer face Y −150, inner Y −134 | X −112 to 112, Z −492 to −540 · X −83 to −14, Z −712 to −925 (no strut) · X ±83, Z −978 to −1210, strut · X ±83, Z −1268 to −1440 | The same but the first: X ±83, Z −497 to −632 |
| 158, outer face Y 150, inner Y 134 | X −14 to 108, Z −497 to −632 · X −84 to −14, Z −712 to −908 (no strut) · X ±108, Z −978 to −1210, strut · X −64 to 108, Z −1268 to −1440 | The same |

These bays were checked against every hole, slot, screw tip and seat with 6 of metal between: don't widen them. The bay of Z −1268 to −1440 may take a strut too if it looks better. On 153 the pad X ±60, Z −550 to −700 stays flat at Y −150. Break the long outer edges as the shared page allows.

## 155, the foot rib: a hub, a sunk web, eight equal pockets

35 thick, top face Z −1515. Shape it from `r.body`, then cut the holes back in.

1. Sink the top by 3, to Z −1518, everywhere but a hub ring round the passage out to radius 90, a rim 10 wide along the box's four edges, and the four tabs.
2. Eight equal pockets in a ring, one centred at 22.5° and one every 45° from there: radius 92 to 106, 28° long, ends rounded, floor at Z −1529, walls drafted 1. They lie between the flange screws, with over 7 to the nearest hole.
3. No other pocket. The underside keeps the relief `relieve` allows or stays plain.

Nothing over a lug screw or a flange screw goes deeper than those 3.

## Rounds and evidence

**Triangles, most for one:** 153 3000, 158 3000, 155 1920. Each round: `python3 models/arms/src/run.py arms_bone_box`; while shaping, `python3 models/arms/src/run.py arms_bone_box only 153 158 155`. At most two full rounds, a third only for a failed hard check. View the sheet once a round, and at the end `python3 models/arms/src/run.py arms_bone_box look 153 158 155`.

**Pass:** the runner prints PASS for all nine numbers, and `python3 models/arms/src/accept.py arms_bone_box 1400` prints PASS. **Finish with a full round, not with `look` or `only`, if anything changed after the last one.**

**Stop and report** when two numbers contradict each other, a check still fails after round three, or a fix needs another file than `models/arms/src/arms_bone_box.py`. Write `CHECKPOINT.md` first. End in at most ten lines. Commit nothing.
