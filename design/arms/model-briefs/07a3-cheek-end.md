# Run 7a, finish: the cheek's open end

*Optional: a separate short run, to go last, after 07b and 07c, and only from packet AM14's armour script and check, merged into the run's branch.* Self-contained with [07a](07a-pauldron-skins.md) and [07a2](07a2-skin-corrections.md). RUN is `arms_pauldron_skins`. **Change only `cheek`, as it stands here.**

**681:** under the brow's block the cheek's outer end is open, and its lower wall sticks out as a thin shelf with a ragged black patch about 60 long on its end edge. Close it: a wall 20 thick, x 4.047 to 4.067, y .625 into the plate, z from the lower wall up to 14.60, its outer face one with the plate's end x 4.067. Join it with the other walls, before `even(o)`. Swept as a plain block: clear.

- Give it `broken`'s 6 along its free inner edge, on one side only, and **start that break 20 above the lower wall.** The lower wall's own free edge stays as it is, up to its end: `models/arms/src/known.csv` lists its two corners, and a listed edge whose end moves by more than 5 is refused. That file is part of the check: don't change it.
- The wall's upper end, under the block, is broken by 4.
- The patch of wear must be gone. If it only moves to the new wall's corner, break that corner by 4.

**Leave 688 and 691 alone.** The dashed line on their wide facet's top edge stays: the check lists that facet at its present size, and by its numbers a second break of 8 goes past that.

One round, a second only for a failed hard check. **Pass** as in 07a2, `look 681`. **A refusal doesn't stop the run:** do [what the README says](README.md#when-the-check-refuses-what-a-brief-asks-for), but never leave an accepted part plain: put its last accepted shape back. Commit nothing.
