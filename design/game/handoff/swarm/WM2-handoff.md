# WM2: the crane's two turning frames, guide pads and paint marks

Branch `swarm/WM2`, folder `models/rigs/chamber-frames/`: `brief.md` (for Astra), `spec.json` (`game` holds what the steps read, `fit` what is proved), `fit.py` (`python3 -B`, one minute, prints PASS). `check.py`, `sheet.py` and `rough.py` judge and draw the finished GLBs.

## What it is

One **hanger** (bridge for four magnets, yoke with two arms, lock pin) carries either **collar**. It slews under its own bridge, so the crane's beam need not turn.

- **Chamber:** the collar goes straight down round it. Eight yellow fingers in four pairs fold shut on the armour ring at the spokes at 56.25° and every 90°; the lower one's tines stand either side of the spoke, so the chamber can't twist. Turn −180° about the axis: the side towards the rider goes up, and the flare's mouth swings into view.
- **Ring pair:** four hooks come down folded beside the rings, swing under, rise 160 mm and push a tooth into a track. Turn +171.15°, slew as WB4 says.

## Where it departs from WB4, and why

- **The ring stand's arm** (built after WB4) stands where WB4's closed collar and its bracket at 175° would come down. The collar now has a gap from 119° to 151° under an arch, and **the stand's arm must be sent to 135° first** (`goal = -PI/4`).
- **Turning axis** at A −1.360 (WB4: −1.4175). The chamber's balance point is at A −1.287; the collar, low on the chamber, brings the two together close to the axis. For the pair it is at bell (−0.040, 0, 0.215) instead of (0.018, 0, 0.207).
- **Fingers** fold instead of sliding out: slid out, the ones at 0° and 180° would meet the yoke's arms once the chamber is upside down.
- **Width:** 0.64 each side of the middle (WB4: 0.58). Over flare 1 that leaves 90 mm to chamber 2, 68 mm once its rings are on. The flights at 10 m must be swept again with 0.64; the chamber turns within 0.76.

## Proved with the real triangles (`fit.py`)

Chamber 317 kg, rings 124 kg (from volumes and materials). The collar passes the chamber with 24 mm all round, the ring pair and stand with 10 mm, and comes off the leaning rings with 35 mm. Fingers swept every 5°, hooks every 5° of swing and 20 mm of rise, against chamber, rings and ring stand. Every sole, heel and tooth bears fully. On the pads nothing else comes within 3 mm. Both chambers are the same pieces, so one proof serves both.

## Open: where the frames are kept

WB3 and WB4 name no place: WB4 leaves the frame on the crane, which needs its magnets for other loads.

- **Chamber frame:** the low bed's first place (x 0.64), free once wedge ring 1 has gone. It stands on its own feet round the three stools; 120 mm to a jacket on place 2.
- **Ring frame:** no place yet. Best: the bed's second place (x 1.82), but only after the last jacket and liner have used it, and not while the chamber frame works at flare 1 (they would overlap by up to 80 mm). Next best: a stand at the crane's parking spot (8.4, 18), a new thing on the floor; not checked against the clutter limits.

## Not proved

Anything in Godot: flights, the rider's view through the yoke, the glow, saves. `WB4.py`'s own `routes()` no longer runs on today's layout.
