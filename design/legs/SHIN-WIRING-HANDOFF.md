# Left shin wiring: handoff

Steps S05, S06, V11 and V13 are in the game on the left leg. Delete this file once the
harness's branches connect (V12, E06).

- **Content:** `game/workshop/tools/author_leg_wiring.py` writes `assets/leg-wiring.json`: parts,
  stock, slots, three manual pages, latches. `workshop_content.gd` applies it before the armour.
- **Order to regenerate:** `author_leg_prototype`, `author_leg_wiring`, `author_leg_armour`,
  `author_workshop_blockout`, `author_visual_models`, then import. The wiring's pages sit before the
  armour's, so changing their number needs the armour author again.
- **Latches:** `scripts/shin_latches.gd`, one lever per clamp. The rig won't let the leg go, and the
  crane-stage check fails, until all four are closed. Undo refuses while the last clamp's latch is closed.
- **Clamp models:** a fitted clamp draws `LG-521__00n.body` (`fitted_node` in `visual-models.json`);
  the latch is drawn apart. A clamp off the leg draws whole, latch closed.
- **Harness:** only the parked model is used. For V12, swap it for `shin-services.glb`'s pieces; the
  registry pairs the parked twin first (`ORDER`, `SAME_PART` in `author_visual_models.py`).
- **Right leg:** unchanged. It draws the stand-in LG-513 with its shin, and its plug doesn't wait.
- **Storage:** the harness stands in the limbs aisle's last free bay (upright rack), the socket above
  the knee axle, the clamps in the leg's hardware cabinet. The next long leg part needs new room.
- **Test:** `shin_wiring_input_test` does every step by real aim, clicks and E. Pickup from the shelf
  and walking are supplied.
