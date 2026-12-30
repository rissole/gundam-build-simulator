# AM3 • Left arm models: pauldron, then elbow rams

Recover from [Current shift](board.md#current-shift) and [Dispatch and recovery](../../christmas-swarm-plan.md#dispatch-and-recovery) in main. Branch `swarm/AM3`, worktree `.claude/worktrees/AM3`, not pushed. Scratch: `AM3/` in the swarm's scratch folder.

**State**

- **The armour is accepted** (07a, then the correction 07a2): 9 drawings, 12 pieces, 949 KB. No nubs (0.15 mm at most outside an outline), brow corner closed, skirts 30 mm under the cheek, which reads as the picture's thin dark line. All sweeps pass on the finished meshes.
- **Left open on it:** the cheek's outer end is open under the brow block, and short wear marks show at close range. [07a3](../../../arms/model-briefs/07a3-cheek-end.md) closes both. Optional; its wall is swept, its numbers aren't reviewed.
- **[07b, the frame](../../../arms/model-briefs/07b-pauldron-frame.md): checked, ready to launch.** `start` passes; the fault test refuses wrong 676, 674 and 679.
- **[07c, drum and pillars](../../../arms/model-briefs/07c-pauldron-drum.md): checked text, but blocked.** The design solids of 671, 672 and 673 are not closed: `sector` in `design/arms/parts/pauldron.py` keeps the walls between its facets (27, 3 and 27 drawn twice). The tool then says "the block-out is not the design's solid" and `finish` fails whatever the script does. Mend that first, then `start` again. Pillars 682 and 692 pass the fault test.
- [07a3](../../../arms/model-briefs/07a3-cheek-end.md) is a separate short run, to go last.
- The arm's `arms.py -- faults` only knows the bone and elbow runs, and needs a hole to plug; the pauldron's parts were tried from a scratch copy.
- No Astra launch until the coordinator says so.

**Next**

1. Mend the drum's three solids (07c).
2. Commit everything, then launch, one line a run. The last argument has no `^`: the launcher puts it after `^.. `.
   - `astra-run.sh AM3 arms_pauldron_frame design/arms/model-briefs/07b-pauldron-frame.md 'models/arms/(src/arms_pauldron_frame\.py|arms_pauldron_frame\.blend|output/arms_pauldron_frame\..*)$'`
   - `astra-run.sh AM3 arms_pauldron_drum design/arms/model-briefs/07c-pauldron-drum.md 'models/arms/(src/arms_pauldron_drum\.py|arms_pauldron_drum\.blend|output/arms_pauldron_drum\..*)$'`
   - `astra-run.sh AM3 arms_pauldron_skins design/arms/model-briefs/07a3-cheek-end.md 'models/arms/(src/arms_pauldron_skins\.py|arms_pauldron_skins\.blend|output/arms_pauldron_skins\..*)$'`
3. Judge with the two tools below, armour and frame together. Then the rams (7 numbers) after AM1's elbow.

**Tools** (Blender through `blender-slot`, on the real file: a copied `.blend` loses its textures)

- `models/arms/src/whole_view.py`: the pieces standing together, or a close-up. `PAULDRON=1` adds the missing parts as dark solids. It isn't called `whole.py` because the design has a module of that name.
- `models/arms/src/sweeps.py`: the design's own sweeps on finished meshes. Takes several `.blend` files. About a minute.

**For Build Sequence, from the accepted meshes.** Level metres.

| Part | Depth, y | kg each | Was |
| --- | --- | --- | --- |
| 681 cheek | walls .625, two roof flanges .680, plate .74 to .782 | 64.5 | 67.7 |
| 683 brow | block from .510, plate .782 to .824 | 26.0 | 37.3 |
| 688 front skirt | outer wall .610, rims .740, plate .80 to .84 | 36.1 | 30.2 |
| 691 rear skirt | outer wall −.610, rims −.800, plate −.86 to −.90 | 41.5 | 33.8 |
| 690, 693 tips | wall .640 and −.700, plate to .88 and −.94 | 12.8 | 10.7 |
| 694, 695 roof | fields 9 proud | 94.2, 130.4 | 112.9, 158.5 |
| 696 nose | as drawn | 13.3 | 14.9 |

- Skirts' top edge: (3.552, 14.386) to (4.126, 14.258), both. Brow's filled corner: (4.151, 14.43) (4.20, 14.43) (4.20, 14.39), y .51 to .79.
- Swept copies of `pauldron.py` in scratch `AM3/keep/`: `pauldron_top.py` armour, `pauldron_frame.py` armour, frame and cheek end, `pauldron_drum.py` armour and drum.

**Learnt**

- A sweep sees only solids given when a part is made: `part.add += ...` afterwards leaves its bounds as they were, and every check passes blindly.
- AR-675 would be one part for both sides if its side screws stood at t .860 and 1.100 instead of .861 and 1.100.
