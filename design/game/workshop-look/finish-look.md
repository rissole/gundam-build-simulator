# Finish the workshop's look: brief for Astra, coordinator and executor

Temporary: deleted when the look pass is done. This brief is self-contained. Open other documents only where it names them.

**The user, 2026-12-26:** "there was more to the workshop look redesign than just the blue walls. there was a font and sign pass too. [...] i approve
the blue metal workshop. but can you have an astra as the coordinator and executor of finishing off the workshop look pass please, authorised to
create settled-work worker sub agents."

**You own the rest of the look pass:** plan it, build it, check it, slice by slice, until every line of the kit is in the game or written down with
the reason why not. The approved target is `paintings/` (`lettering.jpg`, `aisle.jpg`, `drawers.jpg`, `gantry.jpg`, `hall-front-steel.jpg`,
`crane-teleporter-final.jpg`) and `design/game/rig-redesign/concepts/hero-*.jpg`, `t1-style.jpg`, `t2-handles.jpg`. The full list of assets, sizes,
rules and order is [kit.md](kit.md): read it whole, once. Where this brief and `kit.md` differ, this brief is newer.

## What the user said about the look

- 2026-12-25, playing: "the font, floating signs, small item drawers, still look ugly. [...] crane console is still a joke. the workshop and gantry
  doesnt look much like the approved look, lighting and fidelity wise."
- "lettering yes, but i like the overall blue vibe of the workshop rather than that white." The lettering is approved as painted.
- "think more like a blue steel factory/warehouse". That hall is on main and approved. Don't change wall, roof, floor or light colours.
- Hates: the default font, floating signs, box drawers, over-labelling, anything that looks like boxes with decoration. Wants high detail, real
  fixings, controls that feel mechanical.

## Done

Slice 0 (light, floor, blue ribbed walls, columns, roof lamps, strays; **not** V4g, the finish on the grey stand-in parts). The crane teleporter with
its landing. Storage models S1 and S2: 43 GLBs in `models/workshop/output/`, reviewed, **not in the game**. Fonts in `fonts/`, **not in the game**.

## Left, in this order

1. **Lettering and signs** (the user asked for it by name): Saira Stencil One, Saira Condensed and B612 in the game, no Open Sans or other fallback
   left in view; one screen theme for HUD, manual, menus (4 sizes, 2 weights); drawn icons; engraved plates; stencils; folded aisle signs on their
   gates; label cards. Every board in the air goes. Words to drop and words that stay are in `kit.md`.
2. **Storage in aisle 2** with the S1 and S2 models: prove one glowing drawer first (`kit.md`, "Decision for Integration"), then the aisle.
3. **Gantry rails and deck edges.**
4. **The rest of the storage,** cards, screw bank, waiting rack.
5. **Controls and crane:** lift keys, rope posts, bench stands, girder, trolley, hook block.
6. **Gantry:** feet, braces, joints, hinges, masts.
7. **Low stands,** and V4g: the grey stand-in parts (waist bearing, pauldrons, head, yaw parts) get the robot's finish and broken edges.
8. **Hall:** what `kit.md` lists and the blue hall doesn't have yet (door ribs, cable runs, trusses' gussets).

Also: one slate everywhere, `#5D6A78` (`rig_kit.gd` still has `58666B`); a sign or prompt that says the same as a shape, a lamp or a colour goes.

Each slice must show what its row in `design/game/handoff/swarm/V0-look.md`, "What each slice's pictures must show", asks. That table's brightness
figures are void: the hall is dark blue by decision.

## Rules that hold

- **The dress never moves the works.** Accepted equipment keeps its controls, reach, routes, solids and way of working: foot, leg and hip rigs, gantry
  mushroom buttons, lifts, mobile platform, workbenches, teleporter. A change to how something works needs the user's yes: list it, don't build it.
- **Player text:** AGENTS.md, "Player-facing text", read that section. Default is no text. Signs are one to three words. Errors always show one short
  reason that names the part and what to do. Wording needs no approval, but list old and new.
- Every part, place and control of a step must still glow and be reachable. Numbers on drawers stay readable from 1.5 m. A lamp never covers a number.
- What is replaced is removed: scene nodes, code, assets, tests of it. No second style beside the first. No per-stage special cases.
- Simple code: extend `part_storage.gd`, `primitives.gd`, `gantry_dressing.gd`, `hangar_dressing.gd`, `platform_kit.gd`, `rig_kit.gd`; no new
  framework. Layout data is authored by `game/workshop/tools/author_*.py`, never by hand: change the script, run it, and `--check` must be clean.
  `author_workshop_blockout.py` keeps old values it doesn't name.
- Say what each slice costs in draw calls and triangles against before. It may not get worse in the views it changes.
- One mesh a kind, repeated. Shadows on lamps: none new.

## Your workers

You may start sub-agents, **only for settled work:** the decision is made, the files and the check are named, and the result can be checked by a
command (a set of label cards, one sign type in all its places, moving a test, a list of texts). At most two at once, never two on one file. Give each
a self-contained order of 30 lines at most. You read each result yourself before it counts. Design, look decisions, shared geometry and
acceptance stay with you. Workers don't start workers.

## How you work with the lead

You run in a sandbox: this folder and `$TMPDIR` are writable; **no git commit, no network, no Blender** (it crashes there). The lead (Claude) is your
hands for those. When you need them, end your turn with a block, and you will be resumed in the same thread with the results:

```
REQUEST
commit: <subject line>; files: <paths>
pictures: <camera ids from cameras.json, or "all">
github tests: yes/no
blender: <script and arguments>
```

- **One slice, or a clear half of one, a turn.** End with REQUEST as soon as something is worth a picture. Go on with the next slice when resumed; don't
  ask whether to.
- Pictures of the running game come back as JPG paths, beside the same view from main. Judge them against the paintings yourself, hard, and correct
  before you call a slice done. Never judge the look from code.
- Then an independent reviewer (not you, not your workers) plays and judges the slice. Fix must-fixes; answer the rest in the state file.
- A look the paintings don't settle goes to the user as pictures through the lead: at most three questions, and go on with other work meanwhile.
- Keep `design/game/workshop-look/finish-state.md`: at most 60 lines, rewritten at each turn's end: slices done, in hand, next; decisions with reasons;
  text changes old and new; open questions; costs. A fresh thread must be able to go on from it alone. At 180k context say so and end the turn.

## Commands

```
export HOME=$TMPDIR/ghome GODOT_BIN=/Users/$(id -un)/.cache/gundam-tools/Godot-4.7.2/Godot.app/Contents/MacOS/Godot; mkdir -p $HOME
python3 game/workshop/tools/run_regressions.py --only NAME ...      # the cases your change touches; never the whole suite
python3 game/workshop/tools/run_regressions.py --list | rg ...      # find them
python3 game/workshop/tools/author_NAME.py --check
```

New assets need Godot's import once: `$GODOT_BIN --headless --path game/workshop --import`. One Godot at a time (`pgrep -x Godot`); always
`--headless`, never a window. Full suites and the every-stage check run on GitHub, through the lead. The repository is public: no home paths, names or
addresses in any file. Trim every output (`rg`, `sed -n`, `tail -20`); view one montage per check.

## First turn

Read `kit.md`, AGENTS.md "Player-facing text", `V0-look.md`'s table and `paintings/lettering.jpg`; find today's text and sign code
(`rg -n "Label3D|ThemeDB|add_theme_font" game/workshop/scripts`). Write the state file with your plan for slices 1 to 8. Then build the first half of
slice 1: the typefaces, the screen theme (HUD, manual, menus) and the plates, stencils and aisle signs that replace every board in the air. End with
REQUEST for commit, all pictures and GitHub tests.
