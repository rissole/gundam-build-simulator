# Run `engine_shell`: the outside, and what lies in the bell wall

**State: ready.** Every size in the last column was cut roughly and passed the check.

Read [the chest's shared page](../../../torso/chest/model-briefs/README.md), then [this engine's](README.md); with them this brief is complete. Size: about 25 steps. Eight parts, 10 pieces an engine: three big titanium castings, two pressed half shells, and four thin pieces that are nearly done.

**The outside is accepted.** The user liked it as it is, so `r.body(o)` gives you each part already turned, 96 sides, with that outside and every groove round the axis in it. **Nothing on the outside is yours,** no edge, no rib, no seam: the check refuses a point more than 0.3 off. **Yours is the inner side:** what the player sees with the casting upside down in his hands, before the next part closes it.

**How they stand together,** from the head to the mouth: the head cover (639) closes the works in and stands with its mouth on the bulkhead's edge, held by six bolts to posts; the valve block (454) sits on its flat side. The bulkhead (601) is the backbone: works on its deck at w −173, fire on its other face at w −110. Its edge slips into the chamber (628), twelve pins lock the two, the belt (629) hides the joint. In the chamber's end sits the bell: liner (642), two half blankets (643), two half shells (644).

| LG- | Part | Copies | Finish | Size, mm | Triangles | Must stay | Shape it as |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 601 | Bulkhead | 1 | Frame | 624 × 624 × 131 | 15,800 | Outside; every foot on the deck, w −173; the fire face inside r 98 and outside r 168; its five ring grooves; all holes | **Start with this.** Cast titanium, both sides open to view. *Fire side:* a wheel of twelve pockets, r 104 to 164, 22 degrees wide at 30° steps from 0°, floor w −130 (20 deep), so twelve spokes of 8 degrees run from the guide's seat to the injector's. *Deck:* seven fields 12 deep, floor w −161, round the feet; `DECK` in `probe.py` has them, s and t of each. The walls between are the ribs that tie foot to foot: 10 to 12 wide at least |
| 628 | Chamber | 1 | Frame | 704 × 704 × 246 | 15,000 | Outside; bore r 286 but for the fields; the mouth, w −42 to −106; both end faces w 96 and 120; the socket r 206; twelve pin holes | Cast titanium pot. In its bore two rows of twelve fields on the same spokes, 22 degrees wide at 30° steps from 0°: front row w −28 to 30, floor r 298 (12 deep, 14 left); rear row, inside the thick flange, w 56 to 88, floor r 320 (34 deep, 29 left to the rim, 8 to the end wall). The band w 30 to 56 between the rows stays: it is the hoop that holds the pressure |
| 639 | Head cover | 1 | Frame | 415 × 400 × 155 | 8,600 | Outside; ledge w −300 round each post, r 13 round its bolt; mouth r 188, w −182 to −165; the wall behind the valve flat, 54° to 126° | Cast pot. *End wall:* a star. Six fields r 62 to 132, 46 degrees wide at 30° + 60°, floor w −312 (6 deep, 8 left); between them six ribs of 14 degrees from the hub to each post's boss. In the ledge between the posts six more, r 122 to 165, 26 degrees wide, floor w −310.5 (10.5 deep). The hub dished: r 42 at w −306 down to r 37 at w −311. *Side wall:* ten flutes 5 deep, 18 degrees wide at 15° + 30°, w −292 to −182, floor r 193, 7 left; none at 75° and 105°, behind the flat |
| 644 | Bell shell | 2 | Frame | 712 × 712 × 544, half | 9,600 | Outside; inside from w 126 to 210 and from 386 to the mouth; both seam faces | Pressed and welded titanium: one even thickness, ribs left standing as in a rocket's nozzle. Under the blanket three rows of six fields, 22 degrees wide, middles at −75° + 30°, w 212 to 250, 262 to 318, 330 to 386, 5 deep, 5.4 or more left. Their floor follows the wall's curve: `bell` in `probe.py` shows how. The seam is a plain butt, no tongue |
| 643 | Heat blanket | 2 | Ivory | 620 × 620 × 320, half | 4,300 | Both faces but for the seams, *relieve* | `blanket` in `probe.py` as it is: quilted felt 5 thick, seams 1 deep, a plain hem 10 wide |
| 642 | Liner | 1 | Bronze | 770 × 770 × 574 | 9,600 | All of it | `r.body(o)`, nothing else |
| 629 | Belt | 1 | Steel | 636 × 636 × 30 | 2,200 | All of it | `r.body(o)`, nothing else |
| 454 | Valve block | 1 | Frame | 216 × 130 × 68 | 2,500 | All of it | `r.body(o)`, then `r.holes(o)`: the accepted block itself, machined, already stepped and bored |

## In this run

- **You write `models/leg-engine/src/engine_shell.py` only;** the lead runs it (shared page, "You write the script, we run it"). It begins:
  ```python
  import sys; sys.path.insert(0, 'models/leg-engine/src')
  from accepted import *                     # everything of leg_engine, and Shell, pocket, lathe
  r = Shell('engine_shell'); r.relieve(643, 644)
  ```
- **Order for every part:** `o = r['628']`, `r.body(o)`, all your cuts in one `r.cut(o, ...)`, `r.holes(o)` last: it drills the pin and screw holes. No joins: on these round bodies they folded faces.
- **Two tools of `accepted.py` do the work; read their docstrings and `class Shell`, not the rest.** `pocket(o, a, wide, lo, hi, mouth, floor, ...)` makes one closed tool for a field round the axis: `corner` radius, `draft`, `foot` (the facet between wall and floor), `lip` with `face` (the broken edge at the mouth), `axial=True` for a wall that lies across the axis, `step=45` for cheaper corners. `lathe(o, outline)` makes a turned one. For the deck's straight fields copy `tray` from `probe.py`.
- **The sizes above fit; the form is yours.** `models/leg-engine/src/probe.py` holds each as a function, `bulkhead` to `whole`, and `models/leg-engine/work/engine_shell/rough.jpg` shows the four castings and shells cut that way: view it once, beside `start.jpg`. Copy those functions as your base, keep their depths and places or stay inside them, then make each read as what its row says.
- **What makes it a casting and not a pattern of holes,** on 601, 628 and 639:
  - *Ribs* swell towards their foot: draft 2 to 3, then a facet of 3 to 4 at 45° where wall meets floor. Never a square inner corner; corners r 8 to 14, the larger at the wide end of a field.
  - *Bosses:* round every hole a field comes near, a round boss with at least 6 of metal, drafted the same way. `DECK` keeps clear of all feet; where you round a field's corner towards a screw on 601 or a bolt on 639, make that corner follow the boss. Where a rib meets a boss it widens into it, no neck.
  - *Flanges and rims* stay unbroken rings; a field ends 5 or more short of every edge, groove and seat; only 639's six in the ledge open inwards, into the star.
  - *Parting line:* only where nobody machined it: on 601, across the twelve pocket floors at r 134, where the two halves of the core met, 2 wide and 1 proud. `core=` in `probe.py` takes it out of the pockets' tools before they cut. None anywhere else; on 628 it folded faces in two tries.
- **Nothing proud** past the design's solid on any part. Works, loom and valves pass the cover's wall with 2 to 3 to spare; injector, plug and throat ring go in through the chamber's bore.
- **Break free edges:** at the mouths of fields 1.5 on 601 and 628, 1 on 639 and 644 (`lip`). No other edge: the turned ones have theirs.
- **`r.plain` and `r.as_drawn` are set by `Shell` itself:** 639's outer end, 454's seat; 454, 629, 642, 643 as drawn. Add none.
- **Paint `K.Steel`,** machined in one pass after casting, so always the whole flat and never the fields sunk in it: 601's deck w −173 and its fire face w −110; 628's end wall w 96, the side to the fire; 639's ledge w −300. Nothing on any outside.
- **End with** `r.finish(budgets={'LG-601': 15800, 'LG-628': 15000, 'LG-639': 8600, 'LG-644': 9600, 'LG-643': 4300, 'LG-642': 9600, 'LG-629': 2200, 'LG-454': 2500})`.

## Done

The script compiles, shapes all eight parts and ends in `r.finish(...)`. Report: files, what you were unsure of by number, anything in the design that looks wrong; at most 10 lines.
