# V4b handoff: lettering, slice 1 of the kit

Branch `swarm/V4b`. Contains V3's kit, V4a (light and paint, needed for slate lettering on pale walls and floor) and V1's picture tool: V4a reaches
main first, or with it. V4a's own `cue-*` viewpoints are not in the picture list here: V1's newer `held-amber` and `held-green` show the same.

**Done**
- Typefaces in `game/workshop/assets/fonts/`, one role file each (`stencil`, `sign`, `plain`, `screen`, `strong`), licences exported with the game.
- World: `scripts/lettering.gd` (plate, enamel sign, stencil), `scripts/floor_paint.gd` (parking place), `lettering_test`. `sign_panel` and every
  board in the air are gone. Bay names are painted on the floor (`workshop.signs`, from `tools/author_workshop_blockout.py`).
- Screens: `assets/screen-theme.tres`, `scripts/screen_style.gd`, `assets/icons/`, `screen_text_fit_test` (a worker's; not yet looked at in pictures).
- README "Lettering", playtest checklist "Lettering and signs" with every changed word.

**Next**
1. Look at the pictures (`look_shots.py photograph`), beside the approved ones: bay names on the floor, wall numbers 1 and 2, rack plates, the screens.
2. Pictures to the coordinator, `before-*.jpg` and `after-*.jpg` in the scratch folder `shots/V4b/`.
3. Full suite on GitHub green; a fresh reviewer gets the pictures; must-fixes; final report.

**Learned**
- Bay pads and paint lie 3 to 4 mm proud of the floor: floor lettering sits at 5 mm.
- A typeface's line box is half as high again as its capitals: measure with `Lettering.ink()`, never with the label's box.
- One Godot at a time on the Mac.
