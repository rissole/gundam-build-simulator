# Rig and platform redesign (decided 2026-12-23)

**Status: decided 2026-12-23; being built.** The user answered the decision page (claude.ai
artifact "Rig redesign: decisions"): "Go with your recommendations", except C2 and D2, plus
two new rules. The final answers are in [Decisions](#decisions-2026-12-23) below; where they
differ from the per-rig designs or [review.md](review.md) §7, this section wins. The
tactile-controls pilot (foot) is on a branch until it merges.

The user's brief (2026-12-23): the jigs and jig controls look like "complete dogshit with
floating cubes in the air"; "actually design them"; principles "tactile feeling, less
buttons", and hold E and move it yourself (playtest checklist, "Playtest 2026-12-22 (evening, local build)").

| File | What |
|---|---|
| [language.md](language.md) | The binding design language: the five hand controls, the hand-follow grab, rules, palette, structure, platform dimensions, modelling split, concept prompt templates |
| [controls-audit.md](controls-audit.md) | Every rig control in the demo today, with press counts, history of how the hands-on feel was lost, and bugs |
| [visual-audit.md](visual-audit.md) | Floating and blockout defects per rig (64 unsupported pieces) |
| [foot.md](foot.md), [leg.md](leg.md), [hip.md](hip.md), [platforms.md](platforms.md), [platform-kit.md](platform-kit.md) | Per-rig designs: controls before → after, look, modelling split, strings, effort |
| [hip-cylinders-on-workbench.md](hip-cylinders-on-workbench.md) | The hip cylinders on the workbenches instead of a cylinder jig (built 2026-12-23), and the B11 recommendation |
| [review.md](review.md) | Fresh cross-check: conflicts and resolutions, principles audit, sequencing (~24 Opus sessions), the consolidated decision list |
| `concepts/` | Astra concept images (T1 hardware sheet, T2 hand controls, foot/leg/hip heroes) with their exact prompts |
| [`models/rig-kit/`](../../../models/rig-kit/NOTES.md) | **Built 2026-12-23 (models only):** the one shared Blender kit, 25 GLBs: hand controls, post and console, shared fittings, platform fittings, with mount points and pivots |
| `sketches/` | To-scale control placement sketches (the leg and hip ones predate the review: see their captions on the page) |

The per-rig files still show the options as proposed; read them through the decisions below.

## Decisions (2026-12-23)

User: "Go with your recommendations, except C2 … D2 … Otherwise I approve other string changes."

| # | Decided |
|---|---|
| A1–A7 | As recommended: hand-follow grabs (wheels view-locked); STOP cut; table and walkway gates kept, hand-follow; one lamp per mechanism; no camera kick; **every handle glows when cued, one rule** (replaces the 2026-10-28 exceptions); captive screws stay taps |
| B1, B2 | Yes: three foot rig levers (lift, drive, turn); the crane lifts pallet #1 straight off the Foot clamp and the foot rig goes home at T05 |
| B3 | **Decided and built (2026-12-24): the clamp beams tip up on end** about a hinge on the roll head's yoke, on springs: opening the rear clamps lets them go, and they draw back down by themselves once both feet are on their legs ([as built](foot.md#tip-up-clamp-beams-built-2026-12-23)). The first choice (A, the beams swinging down beside the pallet) did not fit pallet #1. |
| B4–B7 | Split foot clamp (fork grab plus a carriage lift lever); one clamp lever per strongback replaces NEXT LEG; park the turnover and hip clamp controls (code stays); try the walkway resting at STOW |
| B8, B10 | **Superseded: there is no cylinder jig** (see below) |
| B9 | Cut the heavy module rig's UP/STOP/DOWN; hide INSERT until both legs dock |
| B11 | Yes in principle (retire the 6 gantry cylinder lock-pin taps), but its reason was the jig's index pin; the hip step re-checks what locks the cylinders without the jig |
| B12 | Front hip work stays on the mobile platform |
| B13 | Palette yes: slate structure, yellow moving parts, black grips and pads, ochre fixed rails; walkway frame and rails yellow; stairs ochre; table riders keep their colour; yellow nosings |
| B14 | 41° leg walkway stairs in today's footprint, a language exception |
| B15 | 3 Astra heroes (strongback noses, socket cradle, contact inserts) after the Sunday 09:55 reset |
| C1, C3 | Yes: gantry hook handles become toggle clamps (after the hip controls); lift call boxes onto the mast and the car's side panel down to the floor |
| **C2** | **No stair tower** ("I dont want stairs up the gantry"). The left lift stays the way up. Instead: "I'm also OK with gantry still being a button, but it should be a more industrial, mushroom-style button that also keeps its state in an industrial style display." The LOWER/UPPER GANTRY panels get a mushroom button and a display that shows the gantry's state. D8 is dropped. **Built 2026-12-23:** one toggling mushroom per level with a lamp ring and a mimic leaf display ([model](../../../models/gantry-button/README.md), [checklist](../robot-workshop-playtest-checklist.md#gantry-mushroom-stations--2026-12-23)) |
| **D2** | **No:** "I think we should avoid the name 'jig' I don't know what that is. Jig roll? Are you rolling the entire jig?" No player text says "jig". Names (user, 2026-12-23): the foot machine is the **Foot cradle** (sign FOOT CRADLE); its roll handle is **Foot roll**; refusals about the roll name the foot ("Roll the foot upright first.", "Roll the foot to 90°."). The other D2 renames stand: Core prop, Toe carriage, Toe clamp, Rear clamps, Foot rig lift / drive / turn; Table lever and Walkway lever kept |
| D1, D3–D7 | Approved, less the jig names: "Jig roll" is Foot roll; "Rod stop", "Jig clamp" and the three jig refusals go with the jig |

**New rules (user, 2026-12-23):**

- **No dedicated sub-assembly fixtures:** "these should be built on the normal workbench,
  there should be no cylinder bench. sub-components should be built on the workbench." The
  hip cylinders are built on the workbench stands, like the foot's actuators; the cylinder
  jig is removed. This replaces hip design §4, decision B10, the rod stop and the jig clamp.
  **Built 2026-12-23** on a branch: each cartridge hangs between a bench's two stands
  ([hip-cylinders-on-workbench.md](hip-cylinders-on-workbench.md)); its strings are approved
  and B11 comes later as its own change.
- **Stairs are ramps:** "make stairs just look visually like stairs, but actually be
  invisible ramps so you can easily climb up them." Every stair has visual treads and
  stringers over a hidden collision ramp, flush with the floor and the landing (as the hip
  gallery stairs already do). The player never hops a step.
