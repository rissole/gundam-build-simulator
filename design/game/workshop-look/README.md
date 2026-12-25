# The workshop's look: paintings, kit and order of replacement

- [cameras.json](cameras.json): fixed viewpoints, hangar metres, eye height 1.65 m, vertical field of view in degrees. Shots of the running game from the same places can stand beside the paintings.
- [guide.py](guide.py) draws `guides/*.png`, block views of our own hall, from the layout data. [lettering.py](lettering.py) sets the real words in the real [fonts](../../../game/workshop/assets/fonts/) (all SIL OFL 1.1).
- [kit.md](kit.md): every asset, what it replaces, its cost, and the order.
- `prompts/`: one text per image run. `paintings/`: the results.

## Image runs

Attach the pictures in this order. Save as JPG, quality 90, in `paintings/`. Paths are from the repository root; `C` is `design/game/rig-redesign/concepts`, `G` is `design/game/workshop-look/guides`.

| Run | Prompt | Inputs in order | Outputs |
| --- | --- | --- | --- |
| 1 | `1-hall.txt` | Picture A: `G/hall-front.png`, `C/hero-leg.jpg`, `C/hero-hip.jpg`, `C/hero-foot.jpg`, `C/t1-style.jpg`, `design/visual-design/turnaround/style-sheet-v3.jpg`. Picture B: the same with `G/hall-corner.png` first, and picture A last | `hall-front.jpg`, `hall-corner.jpg` |
| 2 | `2-gantry.txt` | `G/gantry.png`, `C/hero-leg.jpg`, `C/hero-hip.jpg`, `C/t1-style.jpg`, `design/visual-design/turnaround/style-sheet-v3.jpg` | `gantry.jpg` |
| 3 | `3-aisle.txt` | Picture A: `G/aisle.png`, `models/parts-trolley/output/sheet.jpg`, `C/hero-hip.jpg`, `C/t1-style.jpg`, `G/lettering.png` (letter shapes only). Picture B: the same with `G/drawers.png` first, and picture A last | `aisle.jpg`, `drawers.jpg` |
| 4 | `4-crane-control.txt` | `G/crane-bay.png`, `G/crane-cabinet.jpg` (for panel B), `C/hero-hip.jpg`, `C/t1-style.jpg`, `C/t2-handles.jpg`, `models/rig-kit/output/renders/contact-sheet.jpg` | `crane-control.jpg` |
| 5 | `5-lettering.txt` | `G/lettering.png`, `C/t1-style.jpg`, `C/t2-handles.jpg`, `C/hero-hip.jpg` | `lettering.jpg` |

At most two tries per picture: compare with the block view, name what moved or is missing, and correct once. If a letter comes out wrong, keep the picture: `guides/lettering.png` is the true sample.
