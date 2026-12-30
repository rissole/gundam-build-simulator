# Run 18: the knuckle drives

Self-contained with the shared pages that [hand.md](hand.md) names, and that page. RUN is `arms_hand_drive`.

**What it is.** The gearing that bends each finger joint: on a small plate a motor gear turns a wheel, the wheel turns a worm, and the worm climbs a toothed quadrant. With them, the wheel that swings the thumb. Six numbers, 90 pieces.

**Look.** Machined bronze and steel gears: crisp teeth, turned rings, little else.

| AR- | Part | Copies | Finish | Size, mm | Holes | Triangles | Shape it as |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 548 | Dark quadrant | 14 | Frame | 173 × 110 × 60 | 3 | 1180 | A toothed sector on a hub and bolted flange |
| 545 | Worm | 15 | Frame | 187 × 50 × 50 | 1 | 2580 | A thread on a shaft, as drawn |
| 547 | Worm gear | 15 | Bronze | 92 × 92 × 11 | 7 | 2380 | A wheel with a turned ring in each face |
| 546 | Motor gear | 15 | Frame | 40 × 40 × 11 | 1 | 1100 | A pinion with a turned ring in each face |
| 541 | Drive plate | 30 | Frame | 159 × 150 × 15 | 5 | 620 | A small machined plate with shallow fields |
| 591 | Sweep wheel | 1 | Bronze | 94 × 84 × 84 | 1 | 1000 | A toothed sector on a hub with a hexagon bore |

**Teeth stay exactly as drawn, with no broken edge,** on all five toothed parts. These parts are small, so the shared page's 8 of metal gives way here: 6 may be left in a gear's web, 7 inside 547's ring and 3 beside its six holes, 3 on each side of 546's ring, and 2.5 round 591's.

## Part by part

**548.** A hub of radius 30 round the pin (X 60, Z −7520), the teeth on it, and a web up to the flange at Z −7400.5 to −7414.
- *Web,* faces Y 126 and 154: one field each, X 42 to 78, Z −7478 to −7424, 5 deep.
- *Edges:* the hub's round edges and the web's long side edges 1.5, flange 2. The check refuses hub and web edges left square.

**545.** Cut nothing: no metal is shown free. Its plain shaft runs in bushes and its hexagon carries the worm gear. `r.as_drawn(545, 'a worm: all thread')`.

**547.** In both faces, X 139 and 150, a ring groove round the shaft (Y 140, Z −7592), radius 17 to 23, 2.5 deep.
- Inside radius 17 stays: the collar bears there. The six holes begin at radius 26.
- No edges broken.

**546.** In both faces, X 139 and 150, a ring groove round Y 140, Z −7654, radius 8 to 12.5, 2.5 deep. No edges broken.

**541.** Its tongues stand in the side cheeks (Z −7672 to −7709). The motor bears on X 120.5 from Y 114 to 166. All fields are 3 deep.
- *Face* X 135.5: Y 79 to 114 at Z −7668 to −7612, and Y 166 to 201 at Z −7668 to −7575.
- *Face* X 120.5: Y 79 to 105 and Y 175 to 201, at the same heights. Keep the point Y 111, Z −7650 uncut.
- *Edges* 1.5.

**591.** A hub of radius 30 along Y 346 to 440 round X −40, Z −6000, with the teeth at Y 396 to 424.
- *Hub ends* Y 346 and 440: a ring groove, radius 20.5 to 26, 4 deep.
- *Edges:* the hub's round edges 1.3. The check refuses them left square.

## Order and budget

- Thin in the design and right so: 3.5 of metal each side of the two M8 holes in 541's ends.
- 541 and look at it; 548, 547, 546, 591, 545. Triangles as listed, use 60 to 90% (545 keeps what it has). **Export at most 670 KB.** At the end `look 541 548 547 546 591`.
