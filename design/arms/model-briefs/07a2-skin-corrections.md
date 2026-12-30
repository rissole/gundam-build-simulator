# Run 7a, correction: the pauldron's armour

Self-contained with [07a](07a-pauldron-skins.md), whose rules, level axes, limits and stop conditions still hold. Don't open other documents. RUN is `arms_pauldron_skins`; your script is `models/arms/src/arms_pauldron_skins.py`, as the first run left it. The stock list that blocked the export is mended.

The shapes are right: folded, deep, calm. **Change only what stands here.** View `models/arms/output/arms_pauldron_skins.jpg` once before you start.

1. **Nubs.** `wall` ends square to its own direction, so its end corner pokes past the next face: 7 at the tips' upper ends (x over 4.20), 5 at the cheek's lower outer corner (x over 4.067), and a step at its top. Cut every wall's end flush with the part's outline: nothing may stand outside the outline in 07a's table, with point 3's new top, seen along Y. The skirts' rims poke out 5 at the upper inner corner too. The tips' slanted upper lid ends flush with the outer wall's face x 4.20, as one clean corner without a rolled lip, and meets facet and plate without a notch.
2. **Black dashes.** The finish wears a facet under 7.5 wide black when both its edges are bends of 17° to 77°. A 5 mm break is 7.1 wide, so it goes black even when cut once. The finished chest shows none. These numbers replace 07a's "4 to 6":
   - **Break by 6 (8.5 wide), never 4 or 5:** every `.005` in skirts and brow, every `broken` of `.004` or `.005`.
   - **Sharp corners more,** or they stay too narrow: 7 at the skirts' (3.552, 14.386), the cheek's (4.067, 14.30) and the brow's (3.29, 15.42); 9 at the tips' (4.20, 13.77), rear 13.66; 10 on 695's two long acute edges (3.335, 15.395) and (4.048, 14.631).
   - **Broad facets keep crisp borders:** give `broken` angle 70 on 695 and 683, 50 on the rest, and call it before the bays, or it takes their mouths. `facet` can't cut an edge that runs along y: use a `slab` wedge there.
   - **Ends of 12 and 14 thick walls:** break only the outer edge, or the strip left between two breaks wears black.
   - **Bays:** no lip. One wall from mouth to floor, its foot 4 to 6 further in than its mouth, on every bay of every part, 696 included.
3. **Skirts 688 and 691 reach up to the cheek.** In the picture leg and cheek meet; now 100 of air shows. The top line moves from (3.563, 14.316) (4.126, 14.19) to **(3.552, 14.386) (4.126, 14.258)**, the same on both, about 30 under the cheek's lower edge. Join the plate there at full thickness, y .80 to .84 (rear −.90 to −.86); take the outer wall x 4.106 to 4.126, the top rim (14 thick, 60 deep behind the plate) and the 35 facet up with it. No seam between old and new. The old top edge will count as square, about 0.6 m: break the others.
4. **Brow 683.** The plate's lower corner (4.20, 14.39) hangs as a spike under the block. Fill the wedge (4.151, 14.43) (4.20, 14.43) (4.20, 14.39), y .51 to .79, its top run up to z 14.44 inside the block's floor, so that the block's end runs down to the plate's corner in one face, x 4.20. Drop the script's cut along the block at z 14.43: that facet, 16, moves to the new corner (4.20, 14.39), along y. The other facets as before, ended cleanly, without fin or notch.

The sweeps passed with points 3 and 4 as plain blocks: 168 bends of the elbow, 133 stations of the way down, 52 leans, all drivers.

**Order:** 690, 693, then 688, 691, then 683, 681, 695, 694, 696. Two full rounds at most, a third only for a failed hard check. Add `'AR-683': .06` to `grow`. Triangles as in 07a; **export at most 1700 KB.**

**Evidence.** `python3 models/arms/src/run.py arms_pauldron_skins`, then `look 681 683 688 690`. Ask: does any corner stand outside its outline, and is there a dark dashed line anywhere? Then `python3 models/arms/src/accept.py arms_pauldron_skins 1700`.

**Pass:** both print PASS. End in at most ten lines. Commit nothing.
