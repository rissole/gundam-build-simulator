# Run 5b: three sealed parts again, and a new one

Read [README.md](README.md) first; with it this brief is complete. It changes parts of a finished run: edit `models/chest/src/chest_sealed_a.py` in place, only the functions of the three, and add one for 830. The coordinator runs it. Size: about 20 steps.

Nineteen of run 5's parts are accepted. These three passed the check, but the eye finds them wrong. **Look once** at `models/chest/output/chest_sealed_a.jpg`; 522, the side connector there, now has the thread and the contacts that are wanted: copy how its function makes them (one turned profile for the rings, small rods for the contacts).

| CH- | Part | Triangles | What is wrong | Wanted |
| --- | --- | --- | --- | --- |
| 823 | Angle sensor | 1600 | The nose the player turns in by hand is a smooth rod | Thread rings on the nose up to the hexagon, 0.8 to 1 deep, the last 4 mm turned down plain; a lid line round the can |
| 839 | Motor plug | 1600 | The flutes end in a torn zigzag on the black band; the catches it clicks in with can't be seen | Flutes all of one width, ending on one level above a turned step. Two spring catches, opposite each other: a tongue cut free on three sides, with a nose. One solid with the plug, as in the design |
| 849 | Arm plug | 1800 | The knurl is a crooked saw blade; the copper face is a blank disc | An even coarse knurl, 24 teeth 1 deep, made as **one** closed outline of 48 points pushed along the axis, never by cutting tooth by tooth; both its rims broken 1. On the face five contacts in a ring and a key |
| 830 | Junction box, new | 1200 | Not made yet. A cast box 120 × 119 × 115, its lug with two holes on the turning plate (X−), three leads and the arm's cable against its other sides | Fields with walls sloped over 3: one 3 deep behind (Y−) at X 1.785 to 1.837; two 4 deep in front (Y+) with a rib between, the lower one ending at X 1.843, for the motor's lead lies beside it; two 3 deep on X+ above and below the cable; one 3 deep each on top and below; the seat's middle 2.5 deep, only behind Y −0.206. Then a lid line and thicker collars where the leads arrive, clear of them |

- Which faces must stay: `-- start chest_sealed_a` draws them. Relieve as the script does now, and 830. The facts of all: `models/chest/work/chest_sealed_a/facts.txt`; the start sheet beside it.
- Change of finish only where an edge is; 24 sides or more on anything round.
- The other nineteen of run 5 stay as they are to the last vertex.
- Look at each of the four from in front and from behind before you end: thread, teeth, contacts, catches must be plain to see at a hand's distance.

## Done

`r.finish(budgets={'CH-198': 760, 'CH-522': 2700, 'CH-421': 1300, 'CH-823': 1600, 'CH-830': 1200, 'CH-839': 1600, 'CH-849': 1800})` prints PASS for all 23. Report as the shared page says.

**Coordinator:** 830's fields passed the check as plain cuts (354 triangles); lid line and collars weren't tried, nor has the full run been started on the final data.
