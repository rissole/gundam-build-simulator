# Calf engine models: what the four Astra runs share

Read [the chest's shared page](../../../torso/chest/model-briefs/README.md) first: same tool, same check, same standard of form, same working rules. Then this page, which says what differs here, and your own brief. Nothing else.

You are shaping parts of a rocket engine 1.03 m long that a player builds in a browser game **from single pieces**: picks each up, turns it, fits it. Sizes, holes and places are fixed. Turn the plain solids into believable castings, turned parts and forgings.

| Run | Brief | What | State |
| --- | --- | --- | --- |
| `engine_fire` | [02](02-fire.md) | What burns: injector, plug, throat | see its first line |
| `engine_head` | [03](03-head.md) | What moves: crank, valves, motor, igniters | see its first line |
| `engine_simple` | [04](04-simple.md) | Four plain rings | see its first line |
| `engine_shell` | [01](01-shell.md) | The outside, cut from the accepted meshes, and what lies in the bell wall | see its first line |

Any order: each is shaped against the design's exact solids of the others, not against their finished files.

## What differs from the chest's page

- **Paths.** For `models/chest/` read `models/leg-engine/`: `import sys; sys.path.insert(0, 'models/leg-engine/src')`, then `from leg_engine import *`. Your script is `models/leg-engine/src/RUN.py`, the results `models/leg-engine/RUN.blend` and `models/leg-engine/output/RUN.glb` and `.png`, your work folder `models/leg-engine/work/RUN/`.
  Don't change anything in `models/chest/`, `models/tools/`, `models/hardware/` or `design/`.
- **Numbers** begin with `LG-`: `r['LG-621']`, or `r['621']`. `r.plain(621, ...)` and `-- only 621 604` take the bare number.
- **Axes:** X = s, to the leg's inner side; Y = t, up the leg; Z = w, out of the bell. In the tables r is the distance from the w axis and all is in millimetres; `r.solid` and `r.paint` take metres. `design.engine.at(r, degrees, w)` turns a place given that way into metres.
- **Copies** stand turned round the w axis; the tool places them. Shape the one that is there.
- **Look:** `models/leg-3d03/output/thruster.jpg` and `cradle.jpg`, view once each: this engine from outside, accepted, and the frame it hangs in.

## You write the script, we run it

Blender doesn't start where you work. **You deliver one file, `models/leg-engine/src/RUN.py`, and nothing else;** the lead runs it, checks it and sends back a list of fixes with a picture. Where the chest's page says to run Blender, to try `-- only`, to draw the starting sheet or to look at your result, leave it out.

- **Starting sheet,** drawn for you: `models/leg-engine/work/RUN/start.jpg`, view once. Red stays, orange is a seat, pale is yours. Beside it `raw.txt`: each part's triangles as drawn and the most it may have.
- **Exact sizes** of a part, its solids and its holes in millimetres: `rg -n -A3 '"LG-616"' design/legs/engine/engine.py`. `T(z0, z1, r, r0)` is a tube on the engine's axis, `V(x, y, z0, z1, r)` one along w, `Yr(x, z, y0, y1, r)` one along t, `B(x0, x1, y0, y1, z0, z1)` a box; `cut` is what is taken away.
- **Cuts that passed the check** on this engine: `models/leg-engine/src/probe.py`, the functions above `SHAPED`. Copy how they place their tools.
- **Since you can't look, be careful with numbers.** Before writing a cut, work out the wall it leaves and its distance from every hole and seat, and note both in one comment line. Let a tool stand 2 past the face it opens, never flush with it. Cut with closed, simple solids, few at a time.
- End with `python3 -m py_compile` on your script.

## Forged and turned, not sheet

The user looked at two versions of the boosters' frame and chose the heavier: it is the standard for the whole robot. Relief under 10 mm reads as sheet from a few metres off. The deep ribs are in the design and stand in the starting sheet as plain blocks; a depth of your own you may cut in, not add (10 proud at most, where the check lets you).

- **Cast or forged:** ribs have drafted sides and feet of two or three facets, 8 to 12 radius, that swell into the plate; where ribs meet the metal heaps up into a rounded knot. Even walls, thick bosses, no sharp inner corner.
- **Turned:** shoulders, undercuts, a groove between two lands, crisp faces. Its interest is its outline, not things stuck on it.
- **Round parts** have 96 sides from 0.4 m, 48 from 0.1 m, 24 below, where the triangles allow.

## Form is counted

A part fails while less than 5% of its surface lies off the solid you were given; broken edges and paint don't count, nor does anything shallower than about 2 mm on a large part, 0.6 mm on a small one. **`r.as_drawn(622, 'why')`** says a part is right as drawn, with broken edges only: just the numbers your brief names, at most three a run.

## Triangles

Each brief's table gives the most for one, as the check holds it. A leg has two engines and most of this is shut in for good, so spend on outline, not on small rounding.
