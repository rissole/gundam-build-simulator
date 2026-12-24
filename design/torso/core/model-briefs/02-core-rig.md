# Brief 2: the core's clamps and the crane's yoke

**Don't launch** until packet P4 has looked it over.

Open no other docs or skills unless named here. Work from the repository root. Size: M, about 50 steps, at most 2 render-compare-fix rounds.

Model workshop hardware, not robot parts: two hydraulic clamps that press the lid onto a Ø0.84 power core, the bar that joins them, and the two pieces that hang from the crane to lift it.
Heavy, bolted, industrial.

## Files

- **Look, view once:** `models/rig-kit/output/renders/contact-sheet.jpg`. The new pieces must look like one family with it.
- **Reuse:** import `models/rig-kit/build.py` for its helpers, `PALETTE` materials and the `t_bar` and `cylinder` shapes. Set `build.OUT` to your own output folder before calling its `export`, never run the file itself, and don't edit it.
- **New:** `models/rigs/core/build.py` and `check.py` (copy the checks of `models/rig-kit/check.py`), output in `models/rigs/core/output/`: `core_clamps.glb`, `core_yoke.glb`, `core_bridge.glb`, `manifest.csv`.

## Axes

As the kit: Godot space, metres, +Y up. Both files use the core's own frame: origin on the core's axis at its middle datum, **−Z to the nose, +Z to the rear door**, +X the player's side.
Each moving node's origin is its pivot. Angles run from +X towards +Y. The core is a drum of radius 0.42, z −0.57..+1.03, with a rear ring of radius 0.47, z 1.03..1.14.

## Clamps (`core_clamps.glb`, exported down and over the lid)

| Node | Place and motion | Shape |
| --- | --- | --- |
| `Base` | Fixed | Two sleeves Ø0.09 at x −0.58, z −0.35 and +0.75, y −0.71..+0.30, each with a flange, a gland and a bracket bolted to the west face (x −0.41) of a rail the rig already has. **Don't model the rail** (x −0.41..−0.29, y −0.71..−0.59, z −0.475..+0.875) or the two posts on it (0.10 × 0.12, at z −0.35 and +0.75). A valve block on the rail's top between the posts; two hoses to each sleeve. Nothing nearer the axis than x −0.52 above y −0.45 |
| `Lift` | Slides +Y 0..0.25 | Two rods Ø0.06 in the sleeves |
| `Arm_1`, `Arm_2` | Children of `Lift`, pivots (−0.58, 0.47, −0.35) and (−0.58, 0.47, +0.75); turn about Y by 100°, heads towards −Z | Hub Ø0.11, y 0.40..0.54. Arm a fabricated box with a lightening recess each side, y 0.42..0.52, 0.10 wide at the hub, 0.08 at the head. **From x −0.10 to its end at +0.05 it steps up over the head, to y 0.482..0.54.** Head: black rubber 0.12 × 0.05 × 0.15, y 0.42..0.47, under a steel plate 12 thick |
| `Bar` | Child of `Lift`; moves with the heads but never turns | Square bar 0.06 at x 0, y 0.59, z −0.66..+0.75, on a pin through each head. It passes 20 mm over the hub of `Arm_1` between 82 and 98° of turn. At its front end a drop arm 0.03 square down to y 0.20, with a `t_bar` grip across it, centred y 0.36, `Hand` empty on it |

The arms and bar form a parallelogram: the bar's pins stay on both heads through all 100°.

## Crane yoke (`core_yoke.glb`)

Hangs behind the ring and hooks two fingers into the ring's upper notches (each notch: radius 0.42 to 0.47, 38 to 52°, right through; mirrored on −X). It lifts 1 t.

- **Fingers:** radius 0.424..0.466, 38.6..51.4° and mirrored, z 1.04..1.16. Lead-in chamfers 6 mm on their front ends.
- **Arch:** radius 0.50..0.59, from 38.6° over the top to 141.4°, z 1.16..1.20; webs join it to the fingers from radius 0.424 to 0.50 over the fingers' angles. Section at least 90 × 40 everywhere.
- **Magnet seat:** 0.12 square, centred y 0.545, z 1.20..1.29, dark steel, with a lifting eye on top and a `Line` empty at (0, 0.545, 1.245).
- **Keep open:** everything inside radius 0.48 but the fingers and webs (the seat's underside is at 0.485), so the ring's top bolt at y 0.445 shows under the arch. Nothing above y 0.61 but the eye, which ends at y 0.64.

## Crane bridge (`core_bridge.glb`)

Sits on two pads on top of the drum (pads: radius 0.42..0.455, 39..54° and mirrored, z −0.25..−0.05).

- **Shoes:** radius 0.458..0.480, 41..53° and mirrored, z −0.17..−0.07. Dark magnet faces inside, yellow bodies outside.
- **Beam:** x ±0.35, y 0.55..0.61, z −0.17..−0.13; legs x ±(0.28..0.34) down to the shoes. `Line` empty at (0, 0.58, −0.15).
- **Handle:** x 0.36..0.48, y 0.29..0.35, z −0.17..−0.13, joined to the right shoe's leg, with a release lever and black grip. `Hand` empty at (0.42, 0.32, −0.15).
- Nothing below y 0.27, beyond x ±0.48 or in front of z −0.17.

## Form

- `slate` and `deep_slate` for what is fixed, `yellow` for what moves, `steel` for rods and pins, `rubber` for pads and hoses, `graphite` for grips. No text, no lamps, no hazard stripes.
- Plates 12 to 20 mm with broken edges; weld fillets where members meet; hex bolts at flanges; nothing decorative.
- Triangles at most: clamps 9,000, yoke 3,000, bridge 3,000.

## Checks

1. The kit's checks: closed islands, one connected piece per moving node (`Lift` is two rods), normals outward.
2. Every size above within 1 mm.
3. Your own script, in 5° and 0.02 m steps, clamps rise 0.25 off a drum of radius 0.42, its lid home, then turn 100° over the same drum with its lid raised 0.06 (radius 0.48, y above 0), and touch nothing but the lid they start on, bar against hubs and arms included; turned aside, nothing is nearer the drum than 0.09 m at any height.
4. Yoke and bridge together start 0.14 m to the rear (+Z) and 0.8 m up, come down, then slide forward 0.14 m, clear of drum, pads, ring (with its notches) and a door boss of radius 0.075 to z 1.28.
5. Raised 10 mm, the fingers touch the notches' upper sides.

## Evidence

One montage a round, at most 1600 px, viewed once. Final five: clamps down over a grey drum; raised and turned aside; the grip from the player's eye at (1.30, 0.33, −0.85); yoke and bridge on the drum; the yoke from behind.

## Working rules

- Run Blender in the foreground: start exec with `// @exec: {"yield_time_ms": 600000}`. Never poll. Trim output with `| tail -20`.
- Rewrite `models/rigs/core/work/CHECKPOINT.md` each round, at most 15 lines. At 180k context, write it and finish the round.
- If numbers conflict, keep clearances, change form, and report it. End with at most 10 lines: files, checks, triangles, deviations.
