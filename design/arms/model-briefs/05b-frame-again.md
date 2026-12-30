# Run 5b: four parts of the forearm's frame again

This brief is self-contained with [run 5's](05-frame.md) sections "Look", "In this run" and "Rounds and evidence", its paragraphs on 331, 345, 338 and 340, and the two shared pages that [README](README.md#what-every-run-shares) names. RUN is `arms_frame`. Where the two briefs differ, this one rules.

**Where it stands.** `models/arms/src/arms_frame.py` shapes all nine parts. **332, 333-I, 333-O, 337 and 346 are accepted: leave their functions as they are.** Four are to do again. View once: `models/arms/output/arms_frame.jpg`.

**331, one number.** The shape is right. The gears bear on faces X −110 and 110: inside radius 184 no point of them may move, and run 5 turned the roll down to 180. Turn it to **186** instead, round its free arc as now: **radius 190 stays whole to |X| 95,** a 45° step takes it down to 186 at |X| 99, and 186 runs on to |X| 110. The check refuses a step that starts sooner or goes deeper. **Break that ring's own edge at |X| 110 by 1.5, no more.** The web's great pocket may start at radius 205 as it does. Its other outer edges, steps and web, stay broken by 5 as the script has them; and mend any place the check names.

**345, a new top: one wheel.** Run 5's bays were fitted wherever there was room and came back as a scatter, with slivers and leftover triangles between them, and a steel patch ran over the underside. Throw its fields away. The plate gets **two rings of bays, all laid out from the bore's axis**. Angles count from +X towards +Y; the twelve M16 sit at every 30°.

| Ring | Bays | Edges, at the mouth | Deep |
| --- | --- | --- | --- |
| Outer, both sides and front | **Six, one shape, turned:** 330 to 0°, 0 to 30°, 60 to 90°, 90 to 120°, 150 to 180°, 180 to 210° | Radius 298 to 370; the two ends run parallel to those lines, 14 off them | 14 |
| Outer, behind | Two, mirrored | The same radius 370; in front the straight line Y −314, beside the heel's seat; \|X\| 14 to 145 | 14 |
| Inner, round the bore | **Eight, one shape, turned:** every 45° from 0° | Radius 96 to 126; the ends parallel to those lines, 10 off them | **6**: two oil galleries run 13 under this face |

So each pair of outer bays has one even rib, 28 wide, on the axis; the inner ring has eight even ribs, 20 wide; and the four corners where the frame's posts stand stay solid. Round the bays' corners in plan by 14, the inner ring's by 10. Cut each ring's bay once and turn it, none by hand. **Nothing else on the top.** Rim, bolts, seats and bore as run 5's brief says.

**The underside has one finish, `K.Frame`, all over,** flat as drawn but for the rim's edge and the bore's mouth. Paint `K.Steel` only faces of the bore: test that the face looks sideways (|normal Z| under 0.1) and lies inside radius 82.

**338 and 340.** Hexagons, post and collar are right. **Threads 0.5 deep, no more,** crests on the drawn radius: the neighbour's thread touches there and the check refuses a face that moved 0.6. Break the six upright corners of both hexagons by 2. 340 may take 1,000 triangles. `r.as_drawn(338, 'a turned post')` and `r.as_drawn(340, 'a turned union')` are allowed.

**Walls:** what the design has stays as drawn, however thin. What you newly cut leaves at least 8 on 331, 9 on 345 but 7 over the oil gallery that runs under the inner ring at X −110, 2 on 338 and 340.

**Rounds:** `python3 models/arms/src/run.py arms_frame only 331 345 338 340` first, then one full `python3 models/arms/src/run.py arms_frame`, a second only for a failed hard check. At the end `python3 models/arms/src/run.py arms_frame look 331 345 338 340`.

**Pass:** the runner prints PASS for all nine, and `python3 models/arms/src/accept.py arms_frame 2150` prints PASS, or "PASS, but 1 left plain". **A refusal doesn't stop the run:** do [what the README says](README.md#when-the-check-refuses-what-a-brief-asks-for), for these four numbers only. **Stop and report** when one of the five accepted parts is refused, or a fix needs a file other than `models/arms/src/arms_frame.py`. Write `CHECKPOINT.md` first. End in at most ten lines. Commit nothing.
