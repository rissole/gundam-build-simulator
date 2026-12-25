# Fin

[fins.py](fins.py), [fins.csv](fins.csv). Pictures: [apart](fins-apart.jpg), [together](fins-together.jpg). One fin: 47 pieces, 18 part numbers (14 our own with a front and a rear skin, 4 shared), 5 pages, about 6 minutes, 53 kg.

**How it works.** Built like a small wing. A **root spar** carries everything, three **ribs** keep the shape, one bent **edge bar** meets the air, and two skins close it. Two **keyhole plates** stand off the spar. The heads of the shells' four studs go into the wide ends; the fin drops 50 mm and hangs. Then a **catch bolt** springs out into one empty keyhole, so the fin can't lift. The yellow **release bar** draws it back. Its ends show in a small window on both sides.

## Pages
| Page | Pieces | Control | Joint | What you see |
| --- | --- | --- | --- | --- |
| f1 Spar and keyholes | 11 | Bolts | Screw | A long flat bar with two plates standing off it |
| f2 Catch | 5 | Press, push through, nut | Press fit, sliding bolt, nut | Push the bolt with a thumb: it springs back |
| f3 Ribs and edge | 14 | Stand on, screw | Foot and screw | Three ribs, each longer; one bent bar gives the shape |
| f4 Skins | 14 | Mallet | Drive rivet | One blow a rivet, twelve in all |
| f5 Tip | 3 | Slide on, screw | Sleeve, sunk screws | The ochre end; the fin stands on it |

**What moves:** the catch bolt with its release bar and nut, 16.5 mm.

**Second booster:** the same fin, turned half round. Its catch then sits towards the front; the release bar can still be reached from both sides.

**Ready-made:** nothing.

## By hand
53 kg: two hands. At 3 g about 1.6 kN, 390 N a stud, 17 MPa bending in the Ø18 stud. The upper pair is also pulled outward by about 290 N each.

## Checked
Inside `fin()`. With the bolt pushed back, the fin comes straight in 50 mm high over the real shells and studs, then drops. With the bolt out it can lift 23 mm; it needs 50 to come off. The studs' heads hold the plates.

## Not proved
- The catch spring's force, flutter, and rattle from the 23 mm of lift the bolt allows. A wedge or rubber pad would take that up; the lead should decide.
- The bolt was tested pushed back and out, not on its way; its spring wasn't tested squeezed.
- The fin was tested against the shells, not the swing arm; `booster_checks.py` tests the arm against the whole outline.
- **Clashes with the README:** none.
