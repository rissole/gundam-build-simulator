# AM5: stronger arm checks (done), bone box correction brief (not started)

Branch `swarm/AM5`, worktree `.claude/worktrees/RV3`, from `c56766a1`. Not pushed.

**Done.** `models/arms/src/shape.py` (new) adds six checks to every arm run through one line in `arms.py`; `accept.py` records every file a pass stands on and has `accept.py solids`. The first page of `shape.py` says what each check asks. Proof: `blender ... shape.py -- faults`, about 15 minutes, or `faults 252` for one part. The numbers for a run: `shape.py -- measure RUN`.

**Tables a lead fills, in `shape.py`:** `RELIEVED` (which seats a brief may sink; `r.relieve` alone no longer opens any), `STEPPED` (where the outline may stand back), `KEPT` (where the workshop bears on a part). `'*'` in `RELIEVED` opens every seat of a part: replace it with the neighbours' numbers.

**Open.** AR-255 as finished is refused: brief 02 asked for 4 broken along the web, and two edges at Z -2945 (X 184 and X 125, 575 and 543 long) and the tail's lower edges at Z -3175 (211 and 139) are square. The nearest surface lies 0.0 mm from the drawn edge.

**Next, item 2:** one correction brief in `design/arms/model-briefs/`, then one short number check by a fresh reviewer. Don't launch.

- AR-157: the bright ring seat has a ragged edge and stray bright triangles on the upper left tab and the lower left corner (`arms_bone_box.py` line 114 takes whole triangles whose middle is within radius 285, and no edge of the mesh follows that circle). Ask for a clean ring or a straight band whose border is cut into the mesh before painting.
- Pockets: clipped corners become round, as on the elbow and the chest. Reconsider the small lone pockets in AR-156 and AR-157.
- AR-153 and AR-158: help the player tell them apart and see which end is up, with the design's own shapes only.
- Sheet: the four walls face-on. Everything else on the bone stays.
- Measured on the finished walls: thinnest 6.5 on 153 and 158, 7.5 on 156 and 157; the check asks a quarter of the drawn 16 or 20, and `chest.py` never under 6. Ways through: 153 has 8, 156 has 10, 157 has 13, 158 has 19. No long square edge on any of them.
- `r.relieve(151, 155, 159)`: only 159's seats under the four walls are really sunk. Budget: measure rounded corners first, then set the triangles.

Read: `01-bone-box.md`, `01b`, `01c`, `arms_bone_box.py`, and the sheet `models/arms/output/arms_bone_box.jpg`.
