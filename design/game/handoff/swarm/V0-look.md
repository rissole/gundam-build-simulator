# V0: the workshop looks like the approved pictures

**User, 2026-12-25, on seeing the paintings: "lettering yes, but i like the overall blue vibe of the workshop rather than that white".** The lettering is approved. Walls, roof and overall tone stay blue; this overrides every pale wall, pale floor and brightness number below. Better light, readable parts and finer detail are still wanted. Open: the shade of blue (two repaints coming) and the crane control. **User, same day: "the crane control needs a total redesign. it teleports you to the crane so it should look more sci-fi with glows similar to the core".** The gate, cabinet and grab bar are rejected; three teleporters built like the power core (gunmetal ring quarters, copper coils, amber light) are being painted.

**First priority, before any new part, shelf or rig joins the game.** The user, 2026-12-25, playing: "we need the workshop designer to come up
with better set of assets to work with. the font, floating signs, small item drawers, still look ugly. there are still a random set of PV parts
along a wall. crane console is still a joke. the workshop and gantry doesnt look much like the approved look, lighting and fidelity wise. spin up
a workshop reviewer swarm ASAP to address this before new parts and rigs are added, making the problem worse".

## The approved look

`design/game/rig-redesign/concepts/`: `hero-foot.jpg`, `hero-hip.jpg`, `hero-leg.jpg` (hall, gantry frame, floor, light), `t1-style.jpg` (paints and
hardware), `t2-handles.jpg` (controls). Models that already match: `models/rig-kit/output/renders/contact-sheet.jpg`. The robot:
`design/visual-design/turnaround/`.

What they share: slate and deep slate structure, safety yellow only on what moves or warns, ochre rails; thick members with base plates, gussets
and real bolts; hoses and cable runs that go somewhere; chipped paint; pale smooth floor with painted lines; bright, soft, even light with clear
contact shadows; lettering only as small stencils or plates **fixed to a thing**, never hanging in the air.

## Rules

- **Nobody judges a look without a picture of the running game.** V1 makes them on GitHub, with no window on the user's Mac.
- The whole hall gets one kit of assets, used everywhere: signs and lettering, drawers and cabinets, shelves, consoles and buttons, hall structure,
  floor, lights. Replace, don't add beside. What is replaced is removed.
- In force: "Player-facing text" in AGENTS.md; everything present from the start; day-to-day parts neat and organised; one central parts hall;
  accepted controls keep working as they do (foot, leg and hip rigs, gantry mushroom buttons): their dress may change, not how they're worked.
- Frame rate counts: say what each asset costs in draw calls and triangles.
- New look choices go to the user as pictures, one page, at most three questions.

## Packets

| Packet | Who | What |
| --- | --- | --- |
| V1 | Integration | Pictures of the running game from fixed places, made on GitHub; again on every branch that changes how something looks, beside the picture from main |
| V2a | Reviewer | Signs, lettering, fonts, labels, screens, HUD |
| V2b | Reviewer | Drawers, cabinets, shelves, benches, bins, the PV parts along a wall, anything stray |
| V2c | Reviewer | Crane console and every other console, button box, lift, stand |
| V2d | Reviewer | Hall, gantry, floor, light, materials, rendering |
| V3 | Workshop | The kit: concept sheets by Astra, asset list, model briefs, order of replacement |
| V4a | Integration | Light and paint: pale floor and walls, bright even light, colours as painted, no haze. Settings and existing meshes only, no new models |
| V4p | Workshop | The PV parts go home: the hip cylinder's nine kinds leave the Foot Bay's wall for the hip aisles; other parts and leftovers standing in the open are moved or removed. With today's shelf kinds, so that the kit dresses them later |
| V4b | Integration | Slice 1, lettering: typefaces, one screen theme, signs fixed to things |
| V4g | Integration | After V4p: the plain grey stand-in parts (waist bearing, pauldrons, head, yaw parts) get the kit's paint and edges; empty bare posts go |
| V4c on | Workshop, Modelling, Integration | The rest of the kit, each slice with before and after pictures: crane boarding point first (one model, and "a joke"), storage aisle 2 beside it, gantry rails and deck edges early (by script), then storage, controls, gantry, stands, hall |

**V4a and the light approved in October:** on 2026-10-25 the user liked the pooled light of the day. Their message above is newer and asks for the
approved pictures' light, so V4a builds that; before and after go on the user's page before it reaches main.

**On hold until the kit is in:** new shelves (W5), the core rig's merge (C-I3 finishes on its branch), chest, booster and leg engine equipment in the
game. Robot part models and design go on. F10 (missing glows) goes on.

## What each slice's pictures must show

From the first review of real pictures (2026-12-25). A slice that misses its line doesn't merge.

| Slice | Its pictures show |
| --- | --- |
| Light and floor | `spawn`, `hall-nw`, `hall-se`: no black corners, a matt floor without clouds or glints, bolts readable on dark metal parts, a soft shadow under every object, the amber cue still clear. Median brightness above about 110 of 255 (main 21 to 43, the approved pictures 143 to 164, the orientation room 121) |
| Strays | The wall is clear in `wall-pv-shelves`; no empty posts in `robot-hall` |
| Lettering | No board without a fixing, no blank back from any side, no sign hiding another, step panel readable at `spawn` |
| Storage | `drawers-1m5`: number and name readable, no gaps, no cream. `drawers-close`: pull, card holder, screws |
| Crane and controls | From 2 m on the rig side, a stranger points at the thing to press without a sign |
| Gantry | `gantry-floor`, `gantry-deck`: round double rails, deck edges, bolted feet, nothing hanging from thin poles |
| Stands | Every part sits in something shaped to hold it |
| Hall | `hall-nw`, `hall-ceiling`: columns with feet, trusses with joints, no flat black band |

**Good already, don't lose:** the orientation room's light, the leg rig, the foot rig's ring and chain, the kit lever with hose and bolted foot, the mobile platform, the workbenches, the robot's finished legs, the real part pictures on the foot drawers, the coloured floor lines of the aisles, the tall windows.
