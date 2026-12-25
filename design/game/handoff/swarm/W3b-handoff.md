# W3b handoff: the core's shelves and waiting rack are in the game

Branch `swarm/W3`. Tables: `game/workshop/tools/core_storage.py`. Plan: [plan.md](../../workshop-upper-body/plan.md), first slice.

**Built:** aisle 2 deep; 23 columns with tall bays (`T`, `t`) and small-drawer cabinets (`m`); six more screws in the bank; all 770 pieces stocked
from `core-parts.json`; the waiting rack with 23 places at (8.38, 7.90); trolley home and parking kept clear. Keep x 7.4 to 11, z 3.8 to 6.1 free: the crane's platform
lands and steps off there after the foot's trips. The socket stand's hand wheel is worked from x 6.7 to 8.

## For other packets

- **`core_storage.CORE_STOCK`** is the setting to switch to from temporary stock: `columns` (none: the hall has them) and `homes`, a finished
  piece's `home`, `home_rotation_degrees` and `home_top` by build id. On merging the coils' build, empty its own columns and tables and read this;
  the ids it already loads keep its records (`_apply_core_stock` only adds what is missing).
- **`scripts/waiting_rack.gd`:** `places()`, `has(build)`, `put(game, build)` (a refusal or ""), `holds(game, build)`, `home(game, build)`.
  `components.place_at_home()` asks it first, so any build whose id has a place (`core_coil_1`, `core_heart`, …) starts, reloads and recovers there.
- Bare first pieces (the coil's tube, PC-301) stand in the rack place too, once they are builds; their shelf is then empty.
- PC-309 has no shelf: it comes off PC-307's reel (`same_stock`, which only the tests read so far). Nothing may leave one loose before it has a
  bin: a part that falls out of the world goes back to its bin. Until the reel's model is merged PC-307's shelf shows the wound layer.
- **Part numbers:** six screws are renumbered in `part_numbers.py`: PC-F8016, PC-F12025, PC-H8020, PC-H16030, PC-D12025, PC-H16 (was
  PC-F8X16, PC-F12X25, PC-H8X20, PC-H16X30, PC-D12X25, PC-H16-CAPTIVE). Kinds, piece ids and models keep the old names.

## Next packet: the core's ride and rig

- Yoke, two clamps, shell bridge, button post and stands by the rig at (3.25, 13). `PLACE.rig` in `author_core_parts.py`.
- The guided trip from the rig to the dock, and the order gates in plan.md.
- **`service_crane.gd`:** from reading it, neither needs a change there. Pickup points are layout data (`crane.tasks.core`), and the crane
  asks the task's `rig_adapter` for the beam's place and solids, and tells the receiver to `depart()` before it goes up. The 0.14 slide back
  belongs in `core_guide.gd`, which already draws its frame back. Not tried.
- Ropes clear the chest's rear beam by 0.055 until the yoke has slid back.
- A click that sets a finished piece on the rack: call `put()`.
