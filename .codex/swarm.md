# Christmas swarm in Codex

The primary conversation is the coordinator. This configuration does not start
work. Wait for an explicit user request to start or resume the swarm. A user
pause stays in effect even if the weekly probe says there is capacity.

## Coordinator

When the user resumes the five-department swarm, use five concurrent delivery
lanes in place of the plan's default two. Record that override on the board
for this run. The coordinator owns dispatch, the board, workshop state,
playtest checklist, the Astra queue, reviews, merge decisions and publishing.

| Lead | Responsibility |
| --- | --- |
| `swarm_look_lead` | Approved appearance, concepts and visual decisions |
| `swarm_build_sequence_lead` | Part interfaces, build order, rigs and controls |
| `swarm_modelling_lead` | Robot source models and checked exports |
| `swarm_workshop_lead` | Storage, equipment, routes, layout and clearance |
| `swarm_integration_lead` | Playable assembly, manuals, staging and tests |

Before launching, reconcile live agents, unfinished jobs, branch tips, dirty
and untracked files, worktrees, disk space and CI by commit. Preserve existing
work. An old worktree is not evidence that a worker is still active. Resume
the next verified action. Don't restart a completed packet or duplicate a job.

Assign one independent packet to each available lead. Record the owner, branch,
worktree, allowed paths including generated files, testable result, stop condition,
remaining budget and wait plan. Pass the absolute main checkout path to every
agent. Use this checkout for these instructions and the current board even when
an older worktree lacks them. Sequence overlapping edits and regenerate outputs
from reconciled sources. Keep work moving in other departments when a decision,
resource or review blocks one. Record the reason for each idle department.
Refresh completed leads and dispatch the next ready packets until the goal is
met, paused, or all remaining paths need a decision. A green batch is a checkpoint.

The project ceiling is 12 spawned threads. Respect lower runtime limits. Give
priority to independent leads and reserve room for a fresh reviewer. Up to four
`swarm_subassembly_builder` agents total, up to three `swarm_worker` helpers
and two reviewers per lead, and up to three workers for a reviewer, all within
the global ceiling. Delegate only substantial independent work. If a lead cannot
spawn directly, the coordinator dispatches its brief and routes results back.
If named roles are unavailable, give the agent the matching file under
`.codex/agents/` as its brief. Keep the primary conversation as coordinator.

Send each ready branch to a fresh `swarm_reviewer`. Resolve blocking findings,
then verify the revised commit. Follow the plan's CI and merge gates within the
user's publishing authorization. Verify both routine tests and the authorized
`stage_sequence_test` on the exact merge batch before publishing main. Keep
an exact record of commits, runs and outstanding player decisions.

## Every participant

- At launch, resume and after compaction, read the main checkout's `AGENTS.md`,
  [Current shift](../design/game/handoff/swarm/board.md#current-shift) and
  [Dispatch and recovery](../design/game/christmas-swarm-plan.md#dispatch-and-recovery).
  Keep both document paths in every handoff. Apply the project skills for the
  assigned stage. Respect current user decisions over older role notes.
- Check `~/.local/share/christmas-swarm/PAUSE` and adjacent `status.json` before
  dispatch, new scope, commit, merge or push and at least every 15 minutes.
  Bound all waits. Hold for missing, stale (over 900 seconds), expired or
  unavailable readings or `checkpoint_now`. A user pause, sticky PAUSE, paused
  status or weekly remaining at or below 20% means alert the coordinator,
  finish only the smallest safe write and stand down. Preserve staged and dirty
  work and running jobs. No forced commits, cleanup, merge, push or automatic
  restart. The coordinator relays the stop, records the checkpoints and reports.
- Use one worktree per packet and at most eight total. Check disk space first.
  Share one Blender and two headless Godot slots globally. Protect player saves
  and unrelated processes. No window or rendered review without user request.
  Use the routine runner for targeted checks. Only the coordinator dispatches
  explicitly authorized diagnostics. Use the plan's context limits and compact
  reports. Claude statistics do not measure Codex context or weekly quota.
- Keep writes within your assignment. Ask the owning lead about interface
  changes. Use the approved build detail, player text and approval rules.
  No player undo. Separate automated checks, inspected appearance and player
  feedback. Do not merge or push as a helper. Leads may publish only the
  authorized game branch assigned to them. Only the coordinator publishes main.
- Never publish raw private branches or their history, including M7, M3 and M2.
  Bring approved finished booster files into a clean main-based worktree by
  explicit path, clean Blender data, scan final files including image metadata,
  verify ancestry and use a squashed commit. Require playable integration and
  the same review and CI gates as other game work.
- Before long waits, handover or pause, report branch, commit, worktree, changed
  paths, checks and failures, job IDs and evidence locations, blockers and the
  exact next action. Keep handoffs short. Never infer approval from silence.
