# Run 1c: break the bone's edges

This brief is self-contained with [run 1's](01-bone-box.md) section "Datums and faces that must not move" and the two shared pages that [README](README.md#what-every-run-shares) names. Don't open other documents. RUN is `arms_bone_box`.

**Where it stands.** `models/arms/src/arms_bone_box.py` shapes all nine parts and passes. Its pockets, bays, struts and hub are right: **leave them as they are.** But no outer edge is broken, so the plates look cut from sheet beside the chest's forgings.

**Look.** View once each: `models/arms/output/arms_bone_box.jpg` and `models/chest/output/chest_base_mounts.jpg`, whose outer edges catch the light as one clear flat facet. That facet is all this run adds.

| AR- | Break, at 45°, one facet | Leave square |
| --- | --- | --- |
| 159 | 5 round the top and the four upright corners. 2.5 round the underside: four M10 mouths end 3.8 inside the outer faces | The two rear edges at Y −250 for X −60 to 60: that bar rolls on the cart |
| 155, 154, 151 | 2.5 round top and bottom of the box outline and its upright corners. On 151 also 2.5 on the outer top edge of its four tabs, Z −450, so the line runs through | The other tab edges and 2 beside each tab, 10 on 151 |
| 153, 158 | The long outer edges have 4 as drawn. 2.5 along the top end Z −450: its outer edge and its two short ends at X ±150 | The slots, that end's inner edge, all inner edges, the end at Z −1550 |
| 156, 157 | 2.5 along the top end's outer edge. 2.5 on the outer corner of the rear tabs, X ±150, Y −150, in line with 153's long facet | The other tab edges, the edges under 153 and 158, the ring's seat, the end at Z −1550 |
| 152 | 2.5 round the square foot's lower edges, Z −495, which show, and its upper ones, Z −475, stopping 8 either side of the pins at (127, −50) and (−127, 50). 1.5 round the thread's top end, Z 284 | The shoulder at Z −235, the key slot, both round seats |

The facets on 153, 156, 157 and 158 run right up to the top slot. Where run 1 says strips beside slots and tabs stay as drawn, this table rules.

Break the solid before the holes go back in, so no hole's mouth is touched: `r.body(o)` first, `r.holes(o)` after. `flange()` has neither yet: add both. If the check says a kept point moved, make that one edge smaller. Don't drop the rest.

**The runner now measures this.** It walks every outer edge the drawing has and refuses a part when too much is still square, naming the longest stretches. All nine must pass it.

**Triangles, most for one:** the `limits` lines in `models/arms/work/arms_bone_box/facts.txt`, but 2200 for 155. **Rounds:** `python3 models/arms/src/run.py arms_bone_box`, two at most, a third only for a failed hard check. At the end `python3 models/arms/src/run.py arms_bone_box look 159 155 152 151 153 157`: every edge in the table must show its facet.

**Pass:** the runner prints PASS for all nine, and `python3 models/arms/src/accept.py arms_bone_box 1400` prints PASS. **Stop and report** when a check still fails after round three or a fix needs another file than `models/arms/src/arms_bone_box.py`. Write `CHECKPOINT.md` first. End in at most ten lines. Commit nothing.
