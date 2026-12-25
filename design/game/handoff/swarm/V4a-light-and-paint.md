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

**State:** three rounds of pictures; `c49ccc16` is the version shown to the coordinator (run 51784992549, kept 3 days). `hall-front`: median 72
(main 48), 1274 + 804 draw calls (main 1329 + 877), 0.68 + 0.69 M triangles (main 0.61 + 0.61). `hall-nw` draws more in shadow: 1662 (main 1313).

**Still short of the painting, in order**
1. The floor carries a soft sheen and faint reflections, not the painting's clear streaks under each lamp. No sun reaches it: the sun's panes
   land on the east wall and the door. A steeper `WindowSun` would put them on the floor, over the work bays.
2. The mullions' shadows break up on the east columns into light and dark patches. Fewer bars, or a softer `shadow_blur`, would calm them.
3. The wash on the north wall and south wall shows a hard-edged round top: soften its cone or aim it lower.
4. Lamps read as discs from the floor; the painting's bells are bigger. Black parts on the leg rig are dark: check bolts there.
5. The crane bridge has no weight beside the new trusses. It is the crane packet's.

**Next, after the user has seen it**
1. Their notes, then the list above.
2. Every place, the browser, amber cue and green pilot (`held-amber`, `held-green`), the column stops in every stage, routine tests, frame time
   against main on one machine, a fresh `swarm-reviewer`.

**Known from before:** the geometry review fails on stage `orientation` (four "Build the drive cog" reach checks), and main fails the same way.
