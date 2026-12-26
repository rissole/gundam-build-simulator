# Leg build slices

The order for building the whole leg into the game. Each slice can be played and merged
on its own. What each step lacks is in the [audit](build-audit.md).

Armour not yet built by hand stays a ready-made attachment, as it is in the armour
builder's first slice. Slices 1–4 remove pieces from that attachment until none is left.

| # | Slice | Steps | Needs first | New for the player |
| --- | --- | --- | --- | --- |
| 1 | **Thigh and knee armour** (in progress) | A03–A12, A00 | Nothing: models exist. A05, A06 pending | Plates go on by hand and by ridden crane |
| 2 | **Shin and calf armour** | S01 with the real shin, S10 with the ram, S16, A13–A20, A22–A25 | Brief 1; hand ram | The calf is closed by hand; ram on the axle |
| 3 | **Turnover, cradle and shroud** | T01–T04, C01, C02, A21, C05, A26–A29 (A01, A02, A30–A33 here if they need the turnover) | Brief 2; wheel, lift chain and roll ring | Turning the leg over |
| 4 | **Spar and hip end** (H01–H03 built on the left leg; H08 waits for the turnover) | S13 with the real spar, H01–H03, H08 | Brief 3 | The hip lugs are built, not supplied |
| 5 | **Knee cylinders** | B01–B07, K01–K10; A00 now waits for the pins | Brief 4; TURN refused for long work | Building and pinning both cylinders |
| 6 | **Engines** | The 25 pages of [engine/README.md](engine/README.md), which replace B08–B13; then E01, E02, E04, E05 | Its three [model runs](engine/model-briefs/README.md) | Building an engine from single pieces, turning its crank to open the throat; the second built or taken finished |
| 7 | **Services** | S05, S06 into the real socket, H04, H05, C04, V01–V13, E03, E06 | Brief 6; clatter bar | Plumbing and wiring; the clatter bar |
| 8 | **Right leg** | All, mirrored | Slices 1–7 played; -R part numbers | The full second leg, or prepared cylinders and engines if the first leg drags |

H06, H07, D04 and D05 (front brackets and front thigh plate, at the gantry) join slice 1 or 4 once the beam brace
clash is measured.

## Why this order

It differs from the first plan (armour, skeleton and hip end, knee cylinders, cradle
and engines, services, right leg) in three places:

- **The cradle comes before the knee cylinders.** The lower brackets (K01, K02) can't go
  on until the cradle is bolted, because the cylinders' lower ends would block it. The
  shroud also hangs on the cradle, so this order removes more ready-made armour sooner.
- **The turnover has something to do in its first slice.** Cradle and shroud both need the
  leg rear up. Later slices reuse it.
- **The hip end comes after the turnover,** because the third lug (H08) needs the leg
  rear up. Otherwise it would have to be faked for one slice.

Slices 2–4 need only their own brief, so models and game work can overlap. Slices 3 and
4 can swap if the spar model is ready first; H08 then waits for slice 3.

## Between slices

- The step list's order is the finished order. Slice 3 puts C01–C05 before the shells of
  slice 2 (A15–A18).
- Slice 3 fits the hanger rails (C05) with no engines in. When slice 6 adds the engines, C05
  moves after E05, because the rails hide a ring bolt.
- C04 and K02 come after the outer cylinder, V01 with C02: each manifold's bolts show from
  one side each and only from HIGH, so four walkway rides do for two brackets and two
  manifolds, two before the first cylinder and two after it.
- The thigh's runs (V02 to V07): outer hoses in C04's ride, pipes and harness from the inner
  walkway at LOW, inner hoses in a fifth ride. The knee cylinders hide the hose ends and leads
  from both walkways, so V07 is done from the floor once the leg is front up.
- Until slice 5 there are no pinned cylinders to hold the knee. A00 then needs only the
  flange bolts and the axle cap, and the game treats the knee as held.
- `structural_ready` gates docking today. Each slice adds its own last steps to it.
- The hip build starts from a built left leg, so each slice also updates the stages that
  start with one.
