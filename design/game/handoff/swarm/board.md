# Swarm board

Written only by the coordinator, in the main checkout. Opened 2026-12-24.
Rules: [plan](../../christmas-swarm-plan.md). Worktrees: `.claude/worktrees/<packet>`, branch `swarm/<packet>`.

| Packet | Owner | State | Commit | Blocked on |
| --- | --- | --- | --- | --- |
| [L1](L1.md) calf stays, shells, hatches, front plate | Integration | running | | |
| [F1](F1.md) upper-body interfaces | Build Sequence | running | | |
| [F2](F2.md) chest concept sheets | Look | image run going; then turn 2 | `bb010e5a` | |
| [F3](F3.md) space for torso, arms, pauldrons | Workshop | core's place done; rest running | `17fddffa` | |
| [M1](M1.md) leg model repairs | Modelling | running | | |
| F4 which torso, arm and head stages survive | Integration | next | | F1 |
| P1 power core: sheet | Look | next | | F2 |
| P2 power core: build, control, dock | Build Sequence | next | | F1 |
| L2 turning the leg over | Integration | next | | L1 merged |
| L3–L9 | Integration | waiting | | order in the plan |

## Slots on this Mac

| Slot | Booked by |
| --- | --- |
| Blender (1) | M1 |
| Godot (2; the user playing counts as one) | L1 (one at a time) |
| Astra (1) | F2 image run, sandbox on |

## Rulings

- **Workshop generator and layout files:** L1 is their only writer until it merges, for its own
  stock. F3 delivers a document, no layout edits.
- **`models/`:** M1 only. L1 reads the committed GLBs. M1 leaves the calf stays unchanged and
  touches nothing in `game/`; its new GLBs enter the game with L3, L4 and L6a.
- **Aisle 5:** the last empty back-wall column, the CH/BP drawer columns and the east mouth drawer
  column are kept for the power core (F3). L1 uses the Legs cabinet's empty drawers.
- **Document-only branches aren't pushed** for tests; they queue behind the game branches.
- **Astra sandbox off** is approved for all models (user, 2026-12-24): legs, core, torso, arms, head.
  Limits as told to the user: the coordinator launches, one job at a time, own worktree, writes only
  to its models folder, reviewed before main.
