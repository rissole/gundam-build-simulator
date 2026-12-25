# V4a handoff: the blue steel hall

Branch `swarm/V4a`. **Nothing here reaches main before the user has seen it.**

**Direction (user, 2026-12-25):** "for the blue, think more like a blue steel factory/warehouse, the screenshot provided is much too flat.
definitely not the mid blue." The screenshot was this branch's plain navy build. The mid blue, the shade switch and `--hall` are gone.

**Target:** `design/game/workshop-look/paintings/hall-front-steel.jpg` on `swarm/V3`, same place as `hall-front`. It replaces both older blue
paintings. It is the coordinator's recommendation; the user has not approved it yet. Ignore its gantry, crane and robot parts. It shows: close
vertical ribs in raking light, X bracing and deep columns proud of the sheet, gusseted trusses under a ribbed roof, high-bay lamps, a duct and
conduit on the columns, window light in shafts on wall and floor, a satin floor that carries reflections of the lamps.

**Files**
- `hangar_shell.gd` (new): sheet, girts, columns, posts, bracing, trusses, purlins, rooflights, door, duct, pipes, conduit, bolts. Unit boxes and
  cylinders in MultiMeshes on their own layer. `hangar_steel.gdshader` (new) and `hangar_wall.gdshader` are their paint.
- `hangar_dressing.gd`: paints (`PAINT`), floor, lamps, `WindowSun`, sky, haze, glow, probe. Tuning numbers: `AMBIENT`, `KEY`, `SUN`, the
  `light` argument of each `_spot`. Its header says how the light works.
- `workshop_world.gd`: one line, the wall lettering's colour.

**Rules that hold**
- Pools and contrast are welcome, but parts, bolts and lettering stay readable, no corner is black, and the amber cue, green pilots and slate rigs
  stand out. It stays blue, never pale. Rigs, storage, signs, the gantry's working parts and the crane belong to other packets.
- New columns and posts stop the player up to 3 m (`ColumnStop*`, `PostStop*`). In the `foot` stage they met nothing solid except the
  orientation stair's landing, so the west legs at z 1 and 10 start above it. Other stages were not checked.
- The browser has no sun, haze, glow, reflections or probe, and has not been looked at with this shell.

**Not done**
1. Pictures judged and tuned: see the state below.
2. The stop: a before (`game-navy.jpg`) and after sheet as JPG for the coordinator, with draw calls and triangles before and after.
3. After the user's yes: every place, the browser, routine tests, frame cost against main on one machine, a fresh `swarm-reviewer`.

**Known from before:** the geometry review fails on stage `orientation` (four "Build the drive cog" reach checks), and main fails the same way.
