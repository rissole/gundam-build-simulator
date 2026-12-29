# The arm mast's models

The rig both arms hang from. Design: [mast.md](../../../design/game/rig-redesign/mast.md), refined by [mast_cart.md](../../../design/game/rig-redesign/mast_cart.md). Look: [look.jpg](look.jpg) and the design's own pictures.
`build_*.py` makes the models with the [rig kit](../../rig-kit/NOTES.md), `spec.json` and the subsystem specifications hold the placement and travel limits, `check.py` measures the finished GLBs against it and against the arm. `clearance.py` moves the arm through all its poses in fine steps and prints the smallest gaps.

[Game Integration table](integration.md) · [Check changes](check-notes.md) · [Comparison](output/machine-sheet.jpg) · [Motion](output/motion-sheet.jpg) · [Controls](output/controls-sheet.jpg) · [Gloves](output/glove-sheet.jpg)

## Frame

Mast numbers are **(x, f, h)** in metres: x right as you look out along the forearm, f forward, h up; the ball hangs over (0, 0). In a GLB that is `(x, h, -f)`. In the hall: turn the rig 180° about the upright axis at world (23.29, 0, −4.78).
**B** is the height of the ball's middle, 0.99 to 7.80.

## Settled: modelled here

| Model | Place in the rig | Moving nodes: pivot, travel |
| --- | --- | --- |
| `mast_tower` | (0, 0, 0) | `Sheave_L`, `Sheave_R` (∓0.12, −1.52, 8.66): turn about x, +1 rad per 0.20 of B |
| `mast_weight` | (0, −1.59, 8.60 − B) | The whole model, opposite to the carriage |
| `leaf_link` | Repeated every 0.10 from the weight and the carriage, up over the sheaves | – |
| `mast_carriage` | (0, 0, B) | `Dog_L`, `Dog_R` (∓0.405, −1.26, −0.24): turn about x, 0° in a notch, +12° riding over. A notch meets the dog at B 3.00 and 4.50 and every 0.25 from there; at 7.80 the dog rides on the strip and the brake holds. `Tip_Pin` (0.77, −0.13, 0): 0.05 back frees the head. |
| `mast_head` | (0, 0, B) | The whole model tips about x, 0 upright to +90° mouth forward. `Jaw_L`, `Jaw_R` (∓0.16, −0.50, 0): upright turn, +80° and −80° open. `Mount_Handle` (0.60, 0.30, 0.65), itself not turned, takes the kit's `throw_handle` with the kit's z along +x |
| `mast_hoist` | (0, 0, 0) | The kit's `chain_wheel` on the outer end of its box, (1.446, −1.655, 2.52), looking along +x; the kit's `wall_lamp` on the upright, (0.70, −1.60, 2.80), looking along +x. `Mount_Wheel` and `Mount_Lamp` on its front stay empty |
| `mast_buttons` | (0, 0, 0), [fix run 1](brief-fix-1.md) | `Mount_Buttons` on the post at (1.25, −0.92), 0.885 up, facing the player at (2.45, −2.00), tipped 25° to him, takes the kit's `lift_buttons` |
| `mast_step` | (0, 0, 0) | – |
| `capstan_bar` | Upright on its hook, end at (1.12, −1.62, 0.40), then in the ring's socket | Carried |
| `mast_glove_r`, `mast_glove_l`, `mast_glove_stand` | Beside the robot's fist, [place and motion](../../../design/game/rig-redesign/mast_glove.md); `check_glove.py` | Knuckles and thumb by the [brief](brief-glove.md)'s "Bends" column |
| `elbow_hold_r`, `elbow_hold_l` | (0, 0, 0); [brief](brief-hold.md), `hold_spec.json`, `check_hold.py` | `pose()` in `check_hold.py` |
| `arm_cart`, `cart_v_post`, `cart_heel_post`, `cart_trestles` | Origin at f −0.446 with the forearm, 0.05 with the bone, 0.02 up; [brief](brief-cart.md), `cart_spec.json`, `check_cart.py` | `poses()` in `check_cart.py` |
| `axle_catcher`, `dock_strips` | On the cart's `Mount_Catcher`; (0, 0, 0) | `Draw_Rod` x 0 to 0.68; `Hook_R`, `Hook_L` −4.8° open |
| `tie_bar`, `end_seat`, `bar_holder`, `cuff_pin_front`, `cuff_pin_rear`, `tie_rack` | [Rack and hand](brief-fix-3.md), [sheet](output/tie-sheet.jpg) | `storage()` in `check_tie.py`, strokes in `tie_spec.json` |
| `mast_hooks`, `ram_collar`, `draw_screw` | (0, 0, 0); a collar on `Rest_Collar_R` and `Rest_Collar_L`; the screw at (0.95, −1.72, 0.33), its +x up; [brief](brief-hooks.md), `hooks_spec.json`, `check_hooks.py` | `Nut_Plate` along x, 1.01 to the shoulder; the kit's `Wheel` on `Mount_Wheel` |

**Tip:** 0° above B 2.95, 90° below 1.90, between them 90° × (1 − 3u² + 2u³), u = (B − 1.90) / 1.05. Settled here (27 December left "a hoist cam" without a shape): a hydraulic turner round the left stub, on the fork arm's end, so that nothing sticks out where the elbow hold parks. The player still only works the chain.

**Chosen by the user, 29 December:** the player works chain and buttons from (2.45, −2.00), facing the arm; the glove is worn at its stand; the jaw handle keeps its tall bracket, 0.73 above the ball.

**Settled here, too:** the weight hangs from its rear edge because the chains fall 0.40 apart; shoes on the uprights keep it upright. The hoist's shaft goes up inside the right upright to a drive case on the crown. The chain wheel's box stands 0.10 further back than in `mast.py`, so that the kit's wheel comes to the designed place. Cross beams stand at 0.55, 3.15, 4.55, 5.95 and 7.35, because the rakers ran through the second one. The rails are T-sections that the carriage's shoes hold from behind. The fork arm's top edge is lower ((−0.80, 0.15) instead of (−0.75, 0.20)) for the handle's bracket; the uprights' feet are 0.70 wide so that the weight comes down between them; the step's inner legs stand clear of the left foot.

## Into the game

The tie bar stands +x up at (0.97, −1.43, 0.30). In the fist its rear end is at f −1.04 and +x points forward. Set the holders at 0.24 and 1.99 along the bar. At removal pull the cuff pins, rotate each `Catch` +55° about local X, swing `Jaw` −105° about local X, then lift. On the rack take the outer holder first. The seats face outwards at 0.04 and 2.12. Pull each `Pin` 10 mm down local Y before sliding its seat 90 mm clear. Use the reverse path for fitting, letting the pin snap home.

On the opening stroke of the jaw handle, first draw `Jaw_L/Lock_Pin` 0.130 down its local Y, then turn `Jaw_R/Hasp` −200° about local Y. Keep both there until both jaws close. Reverse the sequence to lock. The band is part of the pin mesh. See [shut and open](output/lock-sheet.jpg).

Nothing of the mast is in the game yet; until now it was the plain blocks of [mast.py](../../../design/game/rig-redesign/mast.py). Files: `output/*.glb` here, controls from `models/rig-kit/output/`. In a GLB's own axes (y up, forward is −z), with every node named above and nothing else moving:

| Model | Set each frame | Replaces in `mast.py` |
| --- | --- | --- |
| `mast_tower` | `Sheave_L`, `Sheave_R` rotation.x = (B − 0.99) / 0.20 rad | `frame()` |
| `mast_weight` | position (0, 8.60 − B, 1.59) | the counterweight in `carriage()` |
| `leaf_link` | two strands at x ∓0.12, one link every 0.10, laid out by `chain()` in `render.py` | the lifting chains |
| `mast_carriage` | position.y = B; dogs rotation.x 0 or 12°; `Tip_Pin` position.z + 0.05 to free the head | `carriage()` |
| `mast_head` | position.y = B, rotation.x = tip; `Jaw_L`, `Jaw_R` rotation.y = +a, −a, a 0 to 80°, as the handle goes from shut to open: handle −90° × (1 − a / 80) | `head()` |
| `mast_hoist` | kit `chain_wheel` at (1.446, 2.52, 1.655), rotation.y +90°, not on `Mount_Wheel`; the hand chain of kit `chain_link`s on it, down to 0.85; kit `wall_lamp` at (0.70, 2.80, 1.60), rotation.y +90° | bracket, box and chain in `driver()` |
| `mast_buttons` | stands, not turned, after fix run 1; kit `lift_buttons` on `Mount_Buttons` | post and buttons in `driver()` |
| `mast_step` | stands | `step()` |
| `mast_glove_stand`, twice | position (±1.7075, 0, −4.25), rotation.y 180°; the glove on it at (±1.7075, 1.02, −4.13), not turned, right glove at −1.7075 | `glove()` |
| `capstan_bar` | at rest upright on its hook, its own +x up, inner end at (1.12, −1.62, 0.40) in mast metres; carried by `Hand` | `capstan()` |

## Open: not modelled

| Assembly | What is missing |
| --- | --- |
| Oil lines and coupling head on the carriage | Hose lengths and the head's withdrawal; `swarm/A11` is changing them |
| Lifting chains | About 160 links, 41,000 triangles: the game draws them as instances of `leaf_link` |
| Fork's hoses | Their ends hang in mid-air: join them to the coupling head before the game |
| Crane yoke with four toes and two lines | Telescoping sections, the right arm's change of side, socket locks |
| Door stands, slings, ring support pad | Under study in the arm's own pages |
| Shoulder rack, its truck and the two carriers ([A7](../../../design/game/rig-redesign/mast_rack.md), [A6](../../../design/game/rig-redesign/mast_retention.md)) | Not part of the mast; stability and sight lines unproven |

Both outer faces now carry fixtures. Check new hose runs and lifting tools against the loaded racks and parked holds.
