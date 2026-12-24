# L1b — The rest of the left calf, by hand

Game Integration. Worktree `.claude/worktrees/L1b`, branch `swarm/L1b` (has L2, M1, F5).

**Goal:** the player fits the calf's side stays, side shells and hatches at the leg rig, instead of the whole calf
appearing at docking. Two slices, a fresh agent for each.

| Slice | Steps | Rig state |
| --- | --- | --- |
| **1** | A13, A14 side stays; A17, A18 inner shell; A20 inner hatch | leg clamps closed, walkways LOW |
| **2** | A15, A16 outer shell; A19 outer hatch | hip clamp closed, leg clamps open, walkways LOW |

**Not in this packet (ruled 2026-12-25):** front stays A21 go to L3's first rear-up trip; front plate A22, A23 waits for the braces
to come off (A00). Both keep appearing at docking until then. Nothing else may be left to appear.

**Read:** `L1b-access.md` (measured access, build order), `L1-handoff.md` (sizes, `cells`, files), `F5-now.md` (shelves). The
`gundam-assembly-review` skill applies. The thigh armour in `author_leg_armour.py` is the pattern to follow.

**Rules**
- Pages follow the order the rig allows; each refusal names the action that works next.
- Player-facing text follows AGENTS.md. Every get and move step has a ghost target that turns green.
- Storage: join existing shelves, raise no layout limit. Use the free places first. Add a third deck only if a part has no
  other place; say which and why, because the user sees it. Leave the core's columns alone (`L1-handoff.md`, "Storage").
- Check the inner side stay against harness clamp LG-512 on real triangles before building its step.
- Slice 2 needs `receiving_error` to take the shells with the leg clamps open while hip and foot clamps grip. Shin, fork and beam
  keep today's rule.
- Generated files only through their generators. The right leg stays supplied whole and must still dock.

- Slice 2 also fixes the refusals on a part-built leg (L2's recheck; `scripts/indexed_leg_rail.gd` at a394415c), and extends the
  refusal walk in `foot_rig_refusals_test` to part-built legs:
  - :793 with only the shin on, chain, ring and walkway HIGH say "Fit the upper-leg beam first."; the fork and cap come before it.
    `finish_first` names the right part.
  - :225 shin on, foot clamp lift up: walkway HIGH says "Lower the foot clamp lift instead.", an end-stop line.
  - :224 empty or foot-only rig: walkway HIGH says "Raise the leg and roll it rear up first.", which can't be done there.
  - :869 during docking the chain can say "Open the foot clamp first." while the clamp says "Push the foot clamp in first."

**Prove:** each new step by real input; docking and tower moves with the new parts on; lift and roll with them on (they reach 1.56 m,
the walkway edge is at 1.65 m); a save and load mid-build; the stage list still starts and ends where it says.

**Finish each slice:** push `swarm/L1b`, GitHub green, one-page handoff, playtest line (stage, STEP n OF m and page title, question).
The coordinator launches the reviewer.
