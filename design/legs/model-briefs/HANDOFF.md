# Handoff: leg model briefs 6a and 6b

Both briefs are ready to run. Delete this file once their models are accepted.

## Not proven

- **Shapes:** clamps, blocks, socket and hank were tested as simple solids with the real
  finished parts, never as finished models. 6a's pipes were tested one at a time, not past each other.
- **6a against 6b:** the feed manifold LG-505 exists only as 6a's dimensions. Check 6b's hose
  ends and crossover branch against the finished one.
- **LG-506-B easing from parked to home:** the 0.080 m slide of its block is clear; how the
  hoses bend over that slide isn't modelled.
- **LG-255 coupled,** over the hip's travel, against the hip's guards.
- **H04 and H05 at roll 0** were judged with mirrored roll-180 eyes, not eyes from the game.
- **Clatter bar:** its latches are 0.30 m apart, the clamps 0.34 and 0.80 m. How the bar
  throws them, and where it stands at roll 0, is undecided.
- **The game:** nothing here is in it. LG-513's stand-in is still in the shin model.

## Scripts

`~/.cache/gundam-tools/leg-mockups/brief6b/`: `b.sh` runs one in Blender (`WT` sets the
worktree); `pre.py` scene, movers and sight; `t1.py`…`t5.py` tests; `eyes.gd` makes roll-0
eyes, saved in `eyes_low0.json`. `../brief6/` has the same for 6a.
