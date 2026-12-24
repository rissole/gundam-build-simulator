# Upper-body interfaces

Last updated: 2026-12-24

The settled joints between chest, core, backpack, shoulders, neck and head at the
[approved silhouette](../../models/silhouette-mannequin/README.md). This table owns the
shared numbers; the component documents own the detail behind them. Robot axes: X right,
Y forward, Z up, metres. Left mirrors right.

[Chest](chest-and-cockpit.md) · [Core and backpack](backpack-and-power.md) ·
[Shoulder](../arms/shoulder-and-upper-arm.md) · [Head](../head.md) ·
[Proportions](../proportions.md) · [Clearance script](upper_body_clearances.py)

## Core dock (settled first: the core is the pilot)

**Decision: nothing moves.** The new chest only grows forward of Y+1.12 and outward above
Z12.3. The core sits below and behind both, and the rear armour line (Y−1.20) and the hip are
unchanged. The numbers match the core and dock already built in the game.

| Interface | Owner | Datum | Size | Clearance | Changed |
| --- | --- | --- | --- | --- | --- |
| Core axis | Core | X0, Z11.95, along Y | Body Ø0.84, Y−1.03..+0.57 | — | No |
| Nose | Core | Y+0.57..+0.65 | Ø0.18, with one key at +X, 0.03 out × 0.04 wide | Socket Y+0.58..+0.72, bore Ø0.19 | No |
| Rear flange | Core | Y−1.14..−1.03 | Ø0.94, notched at the two lower diagonals for the guides | Seats on the dock ring at Y−1.03; core ends at Y−1.16 | No |
| Dock | Chest | X±0.56, Y−1.16..+0.72, Z11.43..12.45 | Ring Y−1.03..−0.95; structure ends at Y−1.15, the two rear service faces at Y−1.16 | 0.10 to the cockpit capsule, 0.16 to the waist-bolt windows, 0.04 to the closed backpack | Service faces now counted |
| Guides | Chest, keys on core | Contact at X±0.30, Z11.65 | Two T keys: 0.04 wide at −X, 0.06 wide at +X; channels Y−1.10..+0.55 | Unequal widths and the +X nose key both stop a rolled core | Widths recorded from the game |
| Retention | Core | Radius 0.445 at top, bottom, left, right | Four captive M16, driven forward from Y−1.16 | — | No |
| Rear services | Chest | (±0.50, −1.16, 12.18) | +X interlock, −X isolation | Outside the flange | No |
| Lifting points | Core | Front (±0.30, +0.15, 12.27); rear (0, −1.16, 12.17) | Front pair takes the removable bridge | — | No |
| Way in | Chest keeps clear | X±0.65, Z11.30..12.60, Y≤−1.15 | Straight along +Y; chest opening X±0.72, Z11.40..12.55 | 0.05 over the waist band, 0.10 under the spine header | No |

The rear opening stands 0.14 m behind the chest's lower taper, but the closed backpack
(X±1.20, Z11.30..14.10) covers it, so it never shows on the finished robot.
