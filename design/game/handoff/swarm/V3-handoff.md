# V3 handoff: the workshop kit

Branch `swarm/V3`, not pushed. Kit at `cac740f1`. Look rules and packets: [V0-look.md](V0-look.md). All files are in [workshop-look](../../workshop-look/README.md).

**Done**
- Step 1: five image prompts, seven block views and the lettering sample, [run table](../../workshop-look/README.md#image-runs). Queue order 1, 3, 4, 2, 5. Don't edit `prompts/` or `guides/` until the paintings are in.
- Step 2: [kit.md](../../workshop-look/kit.md), first version, from the code reviews only.

**Next**
1. Judge the paintings (`workshop-look/paintings/`) against their block view: what moved, what is missing. At most one correction each.
2. When V1's pictures and the reviewers' look verdicts are in, correct kit.md: sizes, order, the bench shape. Every "after" count and cost in it is an estimate.
3. Step 3, Astra briefs, slice 2 first: S1 (upright, bay shell, cabinet body, drawer fronts, deck, end panel) and S2 (divider, bar, saddle, low stand). Form: the chest briefs, `design/torso/chest/model-briefs/` on `swarm/M7`. Conventions: `models/rig-kit/NOTES.md` lines 38 to 73. Clear sizes for each kind: `workshop-upper-body/lists.py` lines 21 to 37; the new fronts must leave them. Models go to `models/workshop/`. Light and material values are V4a's.
4. Step 4, draft for the user's page, painting beside today's picture. Three questions: the hall's look (recommend yes; say that the user liked today's pooled light on 2026-10-25 and this replaces it); crane boarding A, B or C (recommend B); lettering (recommend the three typefaces as set in `guides/lettering.png`).
5. A fresh `swarm-reviewer` on the kit. **None has seen it yet.**

**Decisions, and why**
- One slate `#5D6A78`: measured from the approved swatch; the kit's is greener, the platforms' bluer.
- B612 for screens: the only one of the four faces checked that has arrows, tick and warning sign.
- One 1.80 m opening with rows of 150, 225, 300, 450: all four divide it. So `d` cabinets go from three rows to four.
- Aisle colours go: the foot aisles' orange is too near the amber that means "fetch this".
- The pendant is dropped as a crane control: it looks like something to pick up and drive with.
- "hall-front" stands about 4 m from the spawn. At spawn the player faces the aisles, and turning round puts a pauldron stand in front of the camera. The true spawn view is "spawn".

**When the lettering sheet is redone:** place words by their capitals (kit rule 7), and use F10's wording, "Set the outer forefoot rail in the toe jaws". Run `lettering.py`.

**Traps**
- `guide.py` needs numpy: run it with Blender's bundled Python. It draws shelving, lifts, rigs, stored armour and the robot as simplified blocks.
- `magick montage` needs `-font` with a file here.
- Outlines and glow need a node for each drawer; a repeated mesh has none. See "Storage" in kit.md.

**Reviews:** `V2a.md` to `V2d.md` in the session scratchpad's `look-reviews/`, outside the repository. Fold in what is still needed before it is cleared.
