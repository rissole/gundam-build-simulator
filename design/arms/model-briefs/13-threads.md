# Run 13: eight threads one can see

Self-contained with the two shared pages that [README](README.md#what-every-run-shares) names. This brief works on **five runs**, one after another. In each script change only the function named here; every other part is accepted. The measure is the tray pilot AR-338, `fitting` in `models/arms/src/arms_frame.py`: its thread reads at once in `models/arms/output/arms_frame.jpg`.

**What is wrong.** The player holds each of these parts in the hand, or guides it on the crane, before he screws it in. The design calls for a thread; the model shows a smooth stub or scratches 0.1 to 0.5 deep.

**What right looks like,** all measures mm, in the run's axes. "From" is the free end.

| RUN | Number, function | Axis | Thread, from → to | Crest radius | Turns | Deep | Also |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `arms_elbow_forged` | 261 drum cap, `cap` | X, at Y 200, Z −2750 | X 585 → 610 | 125 | 4 | **3.5** | The lip's inside, radius 114, stays. Flange face X 610 stays |
| `arms_tray` | 395 lifting eye, `eye` | Y, at X −169, Z −3814 | Y 330 → 354 | 8 | 7 | **1.5** | Bare `K.Steel` as now |
| `arms_tray` | 382 dock spigot, `spigot` | Y, at X −138.6, Z −3965 | Y 267 → 254 | 12 | 4 | **1.5** | Bore radius 7 stays |
| `arms_tray` | 390 armature tube, `tube` | X, at Y 480, Z −3870 | X 82 → 91, and X 161 → 146 | 18 | 2, and 4 | **1.8** | Bore 12.1, from X 150 on 14, stays |
| `arms_cooler_pump` | 433 shuttle stop, `stop` | Z, at X 660, Y −100 | Z −3910 → −3891 | 16 | 5 | **1.6** | Thread and end in bare `K.Steel`, the hexagon ochre as now |
| `arms_cooler_core` | 449 gas head, `head` | Z, at X 822, Y −310 | Z −3770 → −3760.5 | 97 | 3 | **2.0** | Its two grooves go. The hole of radius 9 stays |
| `arms_cooler_core` | 453 fan spindle, `spindle` | X, at Y 25, Z −4440 | X 868 → 855 | 6 | 4 | **1.5** | Both splines stay |
| `arms_bone_box` | 152 neck, `neck` | Z, at X 0, Y 0 | Z 284 → 244 | 60 | 6 | **4.5** | Bore radius 40 and the small lock hole at X −60, Z 262 to 284 stay |

- Grooves are plain V rings, not a helix: flanks alike, sharp crests, no flat floor. Shade them flat, so that every flank catches the light.
- A lead-in at 45° at the free end: 1.5, on 261 and 152 at most 1.6. The end face itself stays where it is.
- Corners round each thread: 24 at least on 382, 390, 395, 433, 453; 40 on 261, 449; 48 on 152.
- A runout groove on 395 only, Y 354 to 356, as deep as the thread. None on the others; on 152, Z 236 to 244 is the ball washer's seat and stays plain.
- Hexagons, flanges, seats, splines, pin holes and bores keep their size and place.

**The check** allows a groove inside these lengths and in 395's runout, and nowhere else, .3 to .4 deeper than asked here at most. It has not been tried on finished threads: if it refuses a depth, [make it the deepest that passes](README.md#when-the-check-refuses-what-a-brief-asks-for) and say how deep. A line that begins with `note` is no refusal: leave the part as it is.

**Triangles at most:** 261 2,400; 395 1,500; 382 1,300; 390 1,700; 433 1,100; 449 2,300; 453 1,000; 152 4,000.

**Rounds,** for each RUN in the table's order: `python3 models/arms/src/run.py RUN only NUMBERS`, up to five times; then one full round, a second only for a failed hard check; then `python3 models/arms/src/run.py RUN look NUMBERS`: the turns can be counted in that picture. Finish one RUN before the next.

**Pass:** for each RUN the runner prints PASS, and then so does the line below. The names after the kilobytes are the other runs of this brief, whose files it lets through.

```
A='arms_elbow_forged arms_tray arms_cooler_pump arms_cooler_core arms_bone_box'
for q in arms_elbow_forged:2300 arms_tray:1550 arms_cooler_pump:1700 arms_cooler_core:1350 arms_bone_box:1700; do python3 models/arms/src/accept.py ${q%:*} ${q#*:} ${=A}; done
```

(`${=A}` is zsh; in another shell write the names out.) Commit nothing. End in at most ten lines: for each number the turns and the depth made.
