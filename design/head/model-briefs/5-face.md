# Head run 5: the faceplate and the eyes

Read [README](README.md) first. RUN is `head_face`. **This is the robot's look.** A dark, folded plate with two wide slanting sockets, and in each socket an eye of light. Everything dark here exists so that the light reads. 6 numbers, 9 pieces.

| HD- | Part | Copies | Finish | Triangles |
| --- | --- | --- | --- | --- |
| 306 | Eye: lens and blade of light | 2, one mirrored | Amber light, `K.CoreGlow`; core `K.CoreHot` | 1800 |
| 301 | Faceplate with its four eyelids | 1 | Frame | 8000 |
| 302 | Fork | -R, -L | Frame | 3000 |
| 303 | Pin with flange | 2 | Frame | 500 |
| 304 | Pull strap | 1 | Yellow | 1200 |
| 305 | Strap bar | 1 | Steel | 300 |

**Where things lie,** in mm. The plate leans back to both sides: its outside is y = 755 − .30 |x|, one flat field right, one left, 10 thick. "Deep" is square to it, from the outside inwards: a place d deep has y = 755 − .30 |x| − 1.044 d. The foot runs at z 15980, rising from |x| 460 to 16050 at the side edge |x| 635. The top at 16458 has a ledge 10 thick standing 68 forward under the brow. The outer wings return to y 420.

## The eye, 306

Keep the axis square to the plate through |x| 300, z 16360 at depth 21. Turn 32 sides round it. Close the back at depth 21 and the front at radius 8.

| Radius | 38 | 40 | 40 | 38.5 | 36.7 | 34 | 25 | 23.5 | 17 | 13 | 10 | 8 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Depth | 21 | 19 | 13 | 11.5 | 11.5 | 14.5 | 14.5 | 9.5 | 6 | 5.2 | 4.6 | 4.2 |

- Run the blade through the centre at z = 16360 + .19 (|x| − 300), from |x| 160 to 548. Height goes from 18 at centre to 1.6 at each tip. Rear ridge depth goes from 26 to 18. Front ridge depth goes from 3 to 12.5. The finished centre stands 1.6 forward of the design ridge to carry white continuously through the dome.
- Seat from the front. Cement the foot behind the lens against the floor at depth 29. The foot spans |x| 295.5 to 304.5, z 16342 to 16378, depths 19 to 29.
- Mark the turned bands before union. Use `K.CoreHot` on the central 8 radius and the blade's narrowing ridge, `K.CoreGlow` on the remaining dome, shoulders, tips and ring from radius 36.7 to 38.5. Keep the channel and outer edge dark in `K.Gap`. No extra markings. The guide uses 1098 of 1800 triangles.
- The exporter takes kit names only. The workshop replaces those two lamps with fixed gains of 2 and 0.6. Vertex colours drive dirt, wear and grain. Taper the white share from 52% towards 4% and end it before the amber tips. The two steps stay visible at close range.

## The faceplate, 301

- Keep the fold facet 10 wide. Use `face.SOCKET` from the design in both halves. In (|x|, z) the lower corners are (175, 16258) and (540, 16358), the upper corners (590, 16444) and (64, 16368) from outside in.
- Cut to depth 29 into a return ending at 35. Leave the plain 6 mm floor continuous. The front bevel takes 5 at 45 degrees around all four sides, mitred on the tilted plane. Use `K.Grey` on the bevel and `K.Gap` inside. The tightest upper corner has 14 to the top before bevelling and 7.6 in front elevation after the mitre, under the projecting ledge.
- Break the foot, sides and top ledge front edges by 4 outside and 2 inside. Break the rear top edge and wings' rear vertical edges by 2. Keep the two strap slots at x −530, z 16030 and 16100 with 1 mm mouth breaks, and the eight fork holes.
- Leave the two fields and wings plain. No ribs, grooves, applied panels or extra screws. Retain the drawn exceptions for 301 and 306.

## Forks, pins, strap

- **302:** plate, two arms, two barrels, cast in one: keep the 24-sided barrels and bevel the bore mouths by 3. Break the exposed plate and arm edges by 3. Omit the added web to stay within the drawn outline. In the front and rear side of each arm one pocket 4 deep, 8 from the edges. **Between the two arms, z 16207 to 16258, nothing grows:** the frame's hinge lug and catch lie there. Bores stay as drawn.
- **303:** `r.as_drawn(303, 'a turned pin')`: flange edge broken by 1.5, the pin's end by 2. It turns in its bore: nothing grows.
- **304:** Break the long edges by 1.38. A shallow fold takes 0.9 off the front between heights 16046 and 16084.
- **305:** Break edges by 1.31 and clip each corner by 4. Reserve the three as-drawn entries for 301, 303 and 306.

## Rules of this run

- **Nothing grows outwards on 301 to 305:** the mask swings past the faceplate, 23 off at the side when shut and less on its way. `r.finish(grow={'HD-306': .012})`: the core's dome and the straight blade.
- **Behind the plate** stand cameras and their bridge, which the check doesn't know: leave the back at depth 35 and check clearance through the door swing after any change.
- **Pictures:** see `models/head/output/head_hm11.jpg` for quarter, front and side beside sheet A and the same views at ten metres with all lights off. Keep compositor glow off.
- **Order:** 306, look; 301, look; 302, 303, 304, 305. **Export at most 900 KB.** Pass: the runner's PASS and `python3 models/head/src/accept.py head_face 900`.
