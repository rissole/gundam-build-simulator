# V4a handoff: light and paint

Branch `swarm/V4a`. All light, floor, wall and roof code is `game/workshop/scripts/hangar_dressing.gd`; read its header first.

**Target, changed twice on 2026-12-25.** The user: "i like the overall blue vibe of the workshop rather than that white". Targets are
`design/game/workshop-look/paintings/hall-front-blue-1.jpg` (navy, recommended, tune first) and `hall-front-blue-2.jpg` on `swarm/V3`, judged
from the place `hall-front`, side by side. The user picks; before and after go to them before main.

**Done**
- One key, high in the south-east, plus a static pale sky for ambient and reflections. No spots, haze, SSR, glow, probe or colour adjustment.
  Structure above 6 m casts no shadow. SSAO makes the contact shading. Linear tone mapping: paint shows as authored, so lamps stay at or below 1.
- `SHADES`: the hall's colours by name, `navy` (default) and `blue`. `-- --hall=blue` tries the other: remove `shade()`'s switch and
  `look_shots.py --hall` once the user has picked.
- One slate, #5D6A78 (`platform_kit.gd` `ROLES.frame`); a lit panel shows #5F6873 against the swatch's #5C6977. The two platforms, gantry
  button and orientation models had only that colour changed inside the GLB, matching their `build.py`; Blender was not run.
- Camouflage patches gone: they were the roughness map, now off for coated paint and flattened in the gantry and rig finishes.
- Web: vertex colours were made linear twice (black frames, orange yellow), fixed in `rig_finish.gdshader`. The key there is weaker because
  Compatibility adds a shadowed light after the colour curve (`KEY_COMPATIBILITY`).
- Pick lamps got a dark holder. Orientation room lamps lowered, `models/orientation-room/build.py` to match.
- Picture tool: `--renderer web`, `--hall`, and places `cue-*` that fetch a part with E and hold the glow's pulse halfway.

**Known**
- The geometry review on GitHub fails on stage `orientation` (four "Build the drive cog" reach checks): main fails the same way.
  Two arm service harness reach failures in the same run were not compared with main.
- Browser SSAO drew black dots round the feet of stands at intensity 4: try about 1.5 there.
- `look.yml` is tuned for this branch (push trigger, two shades, three places). Put V1's version back before merging.

**Next**
1. Tune navy, then blue, against the paintings. Amber cues, green pilots and slate rigs must stand out from the walls.
2. When it holds up: once, the full set of places on desktop, five on the web, `main` for before, and main against branch on one machine
   for cost. GitHub is busy: one run at a time, and cancel replaced ones.
3. Pictures to the scratchpad's `shots/V4a/`, routine tests green, a fresh `swarm-reviewer`, its must-fixes.
4. One sheet for the coordinator: the best three pictures beside the painting and hero-foot.
