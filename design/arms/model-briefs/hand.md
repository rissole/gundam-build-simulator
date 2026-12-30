# The left hand: what its ten runs share

Read after the [README](README.md#what-every-run-shares) and the two shared pages it names, before your brief. Don't open AGENTS.md skills, workshop state or other documents.

| Order | RUN | Brief | Numbers / pieces |
| --- | --- | --- | --- |
| 1 | `arms_finger_armour` | [13b](13b-finger-armour.md) the fingers' three covers, then [13b2](13b2-calm-covers.md) | 3 / 13 |
| 1 | `arms_hand_armour` | [13a](13a-hand-armour.md) back plate, knuckle guard, thumb plate, yoke cap, then [13a2](13a2-calm-plates.md) | 4 / 4 |
| 1 | `arms_finger_bones` | [14a](14a-finger-cheeks.md) the fingers' side cheeks | 4 / 26 |
| 2 | `arms_finger_ends` | [14b](14b-finger-ends.md) foot, fingertip, bridge | 3 / 17 |
| 2 | `arms_thumb` | [16](16-thumb.md) the thumb's bones | 5 / 6 |
| 2 | `arms_palm_cases` | [19](19-hand.md) heel, thumb post and palm covers | 3 / 3 |
| 2 | `arms_palm_plate` | [15a](15a-palm-plate.md) wrist plate and two posts | 3 / 3 |
| 2 | `arms_palm_frame` | [15b](15b-palm-frame.md) rails, knuckle blocks, bracket, beam | 5 / 8 |
| 3 | `arms_hand_grip` | [17](17-hand-grip.md) liner, pads, shoes | 6 / 32 |
| 3 | `arms_hand_drive` | [18](18-hand-drive.md) the knuckle drives | 6 / 90 |

They share no file, so any of them can run side by side, each in its own worktree. `models/arms/work/RUN/` holds `start.jpg` and `facts.txt`. It isn't in git: where it is missing, make it first with `python3 models/arms/src/run.py RUN start`.

## How the hand stands

Arm axes, millimetres in every table here. Z falls towards the fingertips. X grows out of the back of the hand, away from the palm. Y runs across the fingers. The finger that is there has its middle at Y 140, the thumb at Y 730. All places are for the copy that is there.

**Look.** View once: `design/arms/images/arm-mix.jpg` (HAND, and the fist under LEFT ARM: approved), and `models/chest/output/chest_base_mounts.jpg` (accepted edges and depth). `design/arms/parts/finger-together.jpg`, `finger-apart.jpg` and `palm-together.jpg` show which part is where, as plain solids. Thick armour outside, excavator forgings inside: few big shapes, broad 45° edges, nothing scattered.

## Five rules for every part

1. **Nothing stands out.** The fingers curl past each other, the palm and the thumb with 2 to 24 of air. Every shape is cut into the drawing, nothing is added, and the check refuses anything over 0.5 proud.
2. **Nothing steps back as a whole.** A groove or field that leaves a face through both of its opposite ends takes the whole face back, and the check refuses it. Leave a land of 10 or more at one end at least.
3. **No bare flat.** The check allows an empty circle as wide as 0.45 × the part's middle size, never under 70; the floor of a pocket may be 1.7 times that. A shape shallower than 1% of the part's length (0.8 to 2.5) counts as nothing. Where a flat is still too wide once the shapes of your brief are in, cut one quiet field or groove 3 to 4 deep where `start.jpg` shows it pale. Where it is red all over, a part bears there: `r.plain(NUMBER, 'the reason', '+X')`, as few as you can, and never where a shape is possible. Those your brief names are allowed.
4. **Edges.** Break every outer edge with one clear 45° facet that catches the light, in the sizes given, otherwise 3 to 4. The check counts no break under 1.3 on an edge it calls square. `r.body(o)` first, break the edges, cut the shapes, `r.holes(o)` last: it opens every hole and hollow of the design again. Split large faces into triangles before a cut, or the check finds them folded.
5. **Red stays.** Holes, turns, seats and hollows are other parts' places. No hole, turn, piece or label is added, moved, merged or left out. **The hand's own holes never change size or place.** What you newly cut leaves at least 8 of metal unless the brief says otherwise. A wall that is thinner in the design stays as drawn, and is no contradiction.

A field's edges are given at its mouth: draft its walls 2 inwards, round its corners in plan by 8 to 14, less in a field narrower than 40. A groove under 14 wide gets a draft of 0.5. Left mirrors right about the middle of a finger or the thumb. No slivers, no leftover triangles.

**The hand bench** grips some palm parts with shoes and clamps. The briefs name those places: no cut there, edges 3 at most.

## Rounds and evidence

- Write only `models/arms/src/RUN.py`. Try each number alone first: `python3 models/arms/src/run.py RUN only 563`. Then the whole run: `python3 models/arms/src/run.py RUN`. View `models/arms/output/RUN.jpg` once a full round.
- **When the check refuses something the brief asks for, follow [the README](README.md#when-the-check-refuses-what-a-brief-asks-for):** change the shape by the smallest amount that passes and go on, don't ask. The sizes here were reckoned from the drawing and not tried, so expect it.
- **Judge it by eye before you finish:** `python3 models/arms/src/run.py RUN look NUMBERS`. Would a player know at a glance what this part is and which way round it goes? Mend what looks like a plain block or a scatter of dents, even when the check passes.
- **Pass:** the runner prints PASS, and `python3 models/arms/src/accept.py RUN KB` prints PASS, with the kilobytes from your brief.
- **Stop** only when the context passes 180k or a fix needs a file other than your script. Save first and write `CHECKPOINT.md` in the work folder. End in at most ten lines, and one more for each change or part left plain.
