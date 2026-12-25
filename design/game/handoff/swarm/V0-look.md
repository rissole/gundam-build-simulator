# V0: the workshop looks like the approved pictures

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
| V4b on | Workshop, Modelling, Integration | The kit, in slices, each with before and after pictures |

**V4a and the light approved in October:** on 2026-10-25 the user liked the pooled light of the day. Their message above is newer and asks for the
approved pictures' light, so V4a builds that; before and after go on the user's page before it reaches main.

**On hold until the kit is in:** new shelves (W5), the core rig's merge (C-I3 finishes on its branch), chest, booster and leg engine equipment in the
game. Robot part models and design go on. F10 (missing glows) goes on.
