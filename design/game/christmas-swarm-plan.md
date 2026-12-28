# Christmas swarm plan: the rest of the legs, torso, arms and head

**Christmas Swarm coordinator** — On launch, resume, compaction or quota
reset, read [Current shift](handoff/swarm/board.md#current-shift) in the
main checkout and follow [Dispatch and recovery](#dispatch-and-recovery)
before assigning work. Keep both paths in the swarm goal and every handoff.
When compacting, preserve priorities, paused packets, open decisions,
outstanding jobs, review and publishing restrictions, and the next action.

Structure agreed with the user, 2026-12-24. **Open since 2026-12-24** ([board](handoff/swarm/board.md)). It opened when the left thigh's
hip end (H01–H03) merged. The user decided on 2026-12-24 that the swarm finishes the
legs, rather than waiting for them. Delete this file when the
swarm ends and its lasting facts are in the permanent documents.

**Goal:** complete the Gundam. Finish both [legs](#the-leg-lane). The torso, both arms and
the head get the same treatment as the foot, legs and hip: approved look, full part breakdown, real Blender models, a
hands-on build and a tidy workshop.

## Who does what

| Role | Model | Owns (only writer) | Delivers |
| --- | --- | --- | --- |
| **Coordinator** | Opus, xhigh | `workshop-state.md`, the playtest checklist, the board, merges to main, launching Astra except the Modelling lead's runs | Priorities, Astra queue order, conflict rulings, questions to the user |
| **Look** lead | Opus, xhigh | `design/visual-design/`, component concept sheets | Sheets the user has approved, and a look check on every finished model |
| **Build Sequence** lead, also the **rig designer** | Opus, xhigh | The component documents and CSVs, `rig-redesign/`, rig models (`models/rig-kit/`, `models/rigs/`) and their Astra briefs | Build order, part interfaces, and each rig's whole design: what it holds, how it moves, its look, its models and the control for each step |
| **Modelling** lead | Opus, xhigh | The robot's models in `models/`, their Astra briefs and runs. All detailed modelling goes to Astra (user, 2026-12-29) | Accepted `.blend` and GLB files that match the sheet and the interfaces |
| **Workshop** lead | Opus, xhigh | `author_workshop_blockout.py`, `workshop-layout.json`, `workshop_zones.py`, layout documents, shelf and equipment models (`models/workshop/`) and their Astra briefs | Placement, walkways, crane routes, storage. [Decides the layout](#the-workshop-lead-decides-the-layout) |
| **Game Integration** lead | Opus, xhigh | The rest of `game/workshop/` | Playable steps, working rigs, manuals, tests |
| **Reviewers** | Opus | Nothing | A verdict on one branch or packet |
| **Workers** | Sonnet | Nothing; they work on their lead's branch | Bounded tasks from a written brief |

## Dispatch and recovery

The coordinator uses **Current shift** at the top of the main checkout's
[board](handoff/swarm/board.md) as working memory. Keep it under one screen.
Replace stale entries whenever priority, ownership, a decision or a gate
changes. Update before a long wait, compaction, handover or quota cutoff.
The packet rows carry details. The latest user decision wins over old notes.

1. **Recover first.** On start, resume, reset or compaction, read Current
   shift and relevant rows and handoffs. Check `git worktree list`, branch
   tips, local changes including untracked files, live agents, Astra jobs
   and CI by commit. Mark stale “running” rows interrupted. Resume from the
   last verified step. Never duplicate a job or assume a reset stopped it.
   Preserve dirty work. Check for overlapping paths including generators
   and outputs. Give one lead the shared files, sequence both changes and
   regenerate from reconciled sources. Never discard another writer's work.
2. **Check before dispatch.** At each batch of reports or launches run
   `python3 models/tools/claude_run_stats.py` once in the main checkout.
   Match the active session and roles to the packets. Check context against
   the role limits below. Missing stats are unknown, not permission to
   assume an agent stopped. Give each new brief a packet, specific files,
   one testable outcome, stop condition, wait plan and remaining budget.
3. **Finish first.** Default to two active delivery packets across all
   departments, including design and implementation. A packet stays active
   through its workers, Astra work, tests, fixes and independent review.
   Count separate deliverables separately even under one umbrella. A
   waiting packet can release its slot after checkpointing and standing
   down its agents. Reacquire a slot to resume. Queue approvals. When an
   urgent request arrives, name what pauses, obtain its checkpoint, then
   reassign capacity. If capacity is free, use it. Record any user-directed
   exception and when it ends. Keep the rough-play gate and detail standard.
4. **Protect the window.** Record a known reset time with timezone from
   actual usage information. Never infer quota from weighted tokens.
   In the last 45 minutes before a known reset, or on a low-usage warning,
   finish checks, reviews, safe merges and handoffs. Defer fresh scope.
   If timing is unknown keep packets restartable throughout. On reset
   reassess the queue. Measure playable outcomes verified, interruptions
   without a handoff and time lost to limits each window.

### Team size

- Start with the lead alone. Add helpers only for substantial independent
  work. A lead can use up to three Sonnet workers and two reviewers, and
  a reviewer up to three Sonnets. The four-builder limit below still applies.
  All are ceilings within the dispatch and machine limits.
- For settled modelling, layout, repetitive data checks, generator work,
  tests or profiling, consider a bounded Astra brief before opening another
  long Claude task. Use only authorised scopes and tools. Keep the single
  queue, separate worktree, review and existing permissions. Claude retains
  design decisions, acceptance and integration.

### Lead rules

- A lead writes the brief, checks every worker's output against it and reruns the check
  itself. A worker saying "passed" is not evidence.
- A reviewer starts fresh, for one branch. It gets the branch and the
  [review process](review-process.md), never the lead's opinion. Its verdict goes to the
  coordinator unedited. A lead can't overrule "don't merge"; the coordinator decides.
- Sonnet gets extraction, data entry, tests, audits and code with a settled design. Leads
  keep interface, layout and mechanism decisions.
- Simple hardware (pins, washers, keepers, caps) is modelled without Astra. The Modelling
  lead checks a Sonnet sample before handing over the rest.
- A lead changes another department's files only by asking that lead.
- Replace a lead with a fresh one after each packet, or sooner under the
  [token rules](#token-rules). It starts from the board and the packets, not from an old
  conversation.

## How work moves

```
Look + Build Sequence ─► 1. DIRECTION ─► part and rig packets ─► Workshop + Integration build it rough
      ─► 2. ROUGH PLAY ─► Modelling makes final models ─► Integration ─► 3. FINISHED PLAY
```

The numbered steps are the [user's checkpoints](#keeping-the-user-in-the-loop). A reviewer
checks every branch before it merges.

If a department finds that a packet can't work, it goes back to Build
Sequence. Nobody quietly changes an interface.

A handoff is a **commit hash and a file path**, never a chat summary. Packets live in
`design/game/handoff/swarm/` and are deleted once merged.

| Packet | Must contain |
| --- | --- |
| **Look** | Approved sheets, true proportions, what must not change, known drawing errors |
| **Part** | Part ids and counts, dimensions and datums, mating faces, insertion direction, merge groups, sheet, checks. No open decisions |
| **Rig** | Its own packet, one per section. What it holds and at which steps, load envelope, mechanism, look, where the player stands, crane trips, and the [control table](rig-redesign/controls.md#start-here-designing-a-rigs-controls): every step's control, what it reuses from the kit, and no control repeated in neighbouring steps |
| **Placement** | Position and zone, walkway and crane clearances, before and after plan |
| **Branch report** | `run_review.py` summary, screenshots, player text old → new, the reviewer's verdict |

- **Detail:** the mecha is built from a single nut and bolt wherever possible, with the pitch actuator as
  the example ([build detail](build-detail.md)). No lead bundles hardware or trims parts to save steps.
  Build Sequence may create `swarm-subassembly-builder` agents, up to four at once (user, 2026-12-25).
- **Rigs:** sub-assemblies go on the normal workbench, with no dedicated fixtures. Vary the
  control between steps ([controls](rig-redesign/controls.md)).
- **Board:** `design/game/handoff/swarm/board.md` in the main checkout, written only by the
  coordinator. One line per packet: owner, state, commit, blocked on.
- **Worktrees:** one branch, `swarm/<packet>`, and one worktree per packet. A `.blend` can't be
  merged, so one job edits each file at a time. At most eight worktrees at once (about 0.8 GB
  each). At or above eight, open no new worktree. Finish existing packets
  and retire only verified integrated, clean, idle trees after checking
  downstream dependencies and any squash merges. Preserve needed branches.
- **Merging:** the coordinator merges in batches and runs `stage_sequence_test` once per
  batch, [on GitHub](#tests-on-github). Expensive diagnostics still need the user's request.

### Old rigs are open to change

User, 2026-12-25: "rigs after the leg/waist need to be unmarked accepted (or marked as OK to
change), the point of this swarm is to update all the old stuff."

- **Open:** every rig, stand, store and control used only after the legs and waist: for the
  core, chest, backpack, arms, pauldrons and head. Redesign, move, replace or remove them
  without a separate yes. Any earlier "accepted" on them no longer counts.
- **Still accepted:** the foot, leg and hip rigs and their controls, and the gantry.
- **Shared, the heavy module rig:** what it does for later sections is open, including its jaws
  and inserts. The hip build on it must keep working and feeling the same.
- The new design still goes on the section's direction page, and the user still plays it rough.
  Don't keep an old rig only because it exists: each section's rig packet says keep, change or
  replace, and why.

### The Workshop lead decides the layout

User, 2026-12-25: "make sure the workshop designer has authority to change the workshop without
me."

- **Without asking the user:** move, resize, add or remove zones, bays, walkways, stairs, stores,
  shelves, stands and crane routes, including the "fixed points" in the
  [reorganise plan](workshop-reorganise-plan.md#fixed-points). Never wait for the user on a layout
  choice: pick, build, and show before and after in the next digest.
- **Everything is present from the start, and that rule stays.** Asked whether shelves could be
  refilled section by section, the user said (2026-12-25): "absolutely not, do not drop that rule.
  the whole point of the workshop designer is to make that work." Finding room for the whole
  robot's parts is this lead's main design problem. F5's option B is rejected.
- **The user's ideas for it,** to explore, not orders: two-storey storage with its own access; a
  bigger workshop; some armour pieces standing about the floor instead of on shelves; a new room
  for the core. "The main thing is day to day parts are neat and organised."
- So large or special pieces may live outside the parts hall. Day-to-day parts stay in one
  organised hall, new shelves join it, and clutter limits never go up: armour on the floor gets a
  planned place. Changing a recorded rule needs the user; changing the layout under it doesn't.
- **Accepted rigs may be moved, not redesigned.** They must work and feel the same where they land.
- A reviewer still checks each branch, and every affected stage must still pass.

### Tests on GitHub

The user chose this on 2026-12-24 so testing no longer queues on this Mac. Pushing a
`swarm/**` branch runs every routine test in five parts side by side, plus the text rules and
geometry review ([how it works](../../game/workshop/tests/TESTING.md#on-github)).

- **While building:** run only the few cases you are changing on the Mac, with `--only`.
- **When a step works:** commit, push the branch, and start `game/workshop/tools/ci_result.sh`
  in the background. It prints only the result and the failures, then wakes you.
- **Before review:** the pushed commit's run must be green. The reviewer reads that run and
  doesn't repeat it.
- **Merge batch:** the coordinator pushes the batch as `swarm/merge-<n>`, runs
  `stage_sequence_test` on it by name, and moves main only when both are green.
- **Stay inside GitHub's free limits** (checked 2026-12-24). Minutes are free on a public repo's
  standard runners. At most 20 jobs run at once and a push uses six, so about three branches
  test together and the rest queue. Push when a step works, not after every edit; a new push
  cancels that branch's older run. Never use larger runners, raise a storage limit, add a
  payment method or make the repo private, which would end the free minutes.
- **The repo is public.** Leads push only their own `swarm/` branch, never main, and never force
  another branch. No personal details, logins or tokens in commits, briefs or logs. The
  coordinator deletes each branch on GitHub after its merge.

## Real limits

- **Claude tokens.** Most of the spend is agents rereading their own history. See
  [Token rules](#token-rules).
- **Astra.** Measured on the $100 plan (2026-12-24): about nine leg runs used 1% of the weekly
  window, so this Mac is the limit, not the quota. Start with one job at a time and at most 40
  runs a week. Torso and arm runs may be bigger: read `codex_run_stats.py --quota` after the
  first three and set the count again. The coordinator orders one queue for Look and Modelling.
  Parallel jobs must edit different `.blend` files. No run starts with an open interface
  question. The user approved running Astra with its sandbox
  and approvals off for all models (2026-12-24).
- **Rig and workshop models too** (user, 2026-12-25): "make sure the rig design agent is authorised to
  create astra models for the rigs. same with workshop agent for any shelves or equipment it needs
  designed." The rig designer and the Workshop lead decide which models they need, write the
  briefs and accept the results. They need no yes from the user, the Modelling lead or the coordinator for a run. The
  coordinator only starts it when its turn comes, on the same terms: one job at a time, own
  worktree, writing only to that lead's models folder, reviewed before main.
- **Raised on 29 December 2026** (user: "swarm harder and leverage Astra"): three Astra runs and
  four Blender jobs at a time, each run in its own worktree and `.blend`. This replaces the lower
  figures above and below. Drop back if the Mac starts to swap.
- **This Mac.** It has 16 GB of memory and 8 cores, so with more Astra it is likely the next
  limit. Full test runs go [to GitHub](#tests-on-github). Here, start with one Blender job and two
  short Godot runs at a time across the whole swarm, booked on the board; the user playing the
  game counts as one. Try a second Blender job in the pilot, and keep it only if timings stay normal.
- **The user's time.** See [Keeping the user in the loop](#keeping-the-user-in-the-loop).

## Token rules

Every turn rereads the agent's whole conversation, so cost is roughly turns × context size.
Measured on this project's subagents, 14 to 24 December 2026 (268 agents), weighted by API
price ratios: 63% of spend was rereading history, 20% writing it to the cache and 17% output.
The 32 agents that ran over 200 turns were 12% of agents and half the spend.

- **Short lives.** One lead does one packet. At about 200k context it
  finishes the current step, commits, writes a handoff and stops. A fresh agent continues.
  Agents have reached 150k after a median of only 20 turns, so size packets to fit and keep
  outputs small: that buys more work per agent than frequent handoffs do. The 200k is an
  estimate (rereading against the cost of a restart; 150k to 250k is about as good).
  Autocompact, set to 400k, is only the safety net.
- **Step creators have no limit (user, 2026-12-26):** "increase the budget on the step creators,
  ignore the 200k limit completely." Integration leads work on through as many slices as they
  can, committing each and keeping the handoff current. They still print little and don't poll.
  Finished work goes to review on its own commit while they continue on a new branch. The
  limits below hold for every other role.
- **Handoff file:** at most one page beside the packet: commit, what is done, what is next,
  decisions and why, dead ends, and the exact files to read. Never a transcript.
- **Briefs name the files and line ranges to read.** Don't send an agent to explore what the
  lead already knows.
- **Fewer turns.** Put independent tool calls in one turn, and script repeated checks. Agents
  averaged 1.1 calls per turn.
- **Small outputs.** Shell output was about 80% of the tool text agents took in. Send long
  output to a file and print the summary and failures. Look at only the images needed.
- **Don't poll.** Start a long job in the background, end the turn and wait to be woken. A
  subagent's cache lasts 5 minutes; after that, its next turn pays to write the whole context
  again. That is a reason to be small before a long wait, not to stay awake through it.
- **Leads batch their messages.** Workers and reviewers report once, at the end, in at most
  30 lines plus file paths. Leads don't ask for progress; the coordinator reads the board.
- **Reviewers are one-shot.** One branch, one verdict, then stop; none stays on call. For the
  recheck, reuse the same reviewer only if it is under about 100k context. Otherwise start a
  fresh one with the findings and the fix diff.
- **Team sizes are ceilings.** Initial context varies with the role. Add a Sonnet only for
  work that would take its parent many turns, never for a quick lookup.

### Handoffs and waits

- The coordinator checks the stats at the dispatch points above. Leads
  also check their own row at step boundaries and before delegating or
  waiting. Use the `Ctx now` column and match the task name. For lead, coordinator
  and general worker, prepare the handoff at 160k and stop taking new work.
  At about 200k finish the smallest safe checkpoint and hand over. Builders
  prepare at 96k and stop at 120k, reviewers at 80k and 100k. The coordinator
  alerts the parent for nested agents. A reviewer with gaps returns
  “not finished”. A worker reports to its lead within its write permissions.
- The coordinator refreshes Current shift before compacting or passing
  control to a fresh session. After compaction follow Dispatch and recovery.
  Never restart the whole swarm just to refresh one conversation.
- Before a long CI, worker or Astra wait, checkpoint coherent edits and
  record the branch, commit, dirty paths, job ID, result location, outstanding
  checks and exact next action. Arrange one completion notification to the
  owner. If the lead is large, transfer follow-up to the coordinator before
  standing down. A fresh lead can read the result and only the failing
  output. No polling, keep-alive calls or duplicate test runs.
- If a context measurement is unavailable, finish one bounded step, leave
  a handoff and report the uncertainty. Never guess remaining capacity.

## Order of work

### 0. Entry gate

- The hip end (H01–H03) is reviewed and merged, and no other branch is open.
- No other session is writing to the repo.
- The coordinator is a fresh session, started from the
  [one-page handoff](handoff/swarm/coordinator-handoff.md).
- The test workflow is green on `main` (it was at `c0138da1`, with `stage_sequence_test`).
- Done 2026-12-24: [leg lessons](#what-the-leg-taught-us), the Astra quota, agent definitions.

### The leg lane

Runs beside the foundations and the pilot. Every left-leg model is accepted, so Integration
leads it, with Workshop for placement and no new Astra work planned. Steps:
[build-steps.csv](../legs/build-steps.csv); reasons: [build slices](../legs/build-slices.md);
model notes: [handoff](../legs/model-briefs/HANDOFF.md).

| # | Packet | Steps |
| --- | --- | --- |
| L1 | Calf stays, shells, hatches and front shin plate; kneecap shield if its screws can be seen | A13–A23, A25 |
| L2 | Turning the leg over: hand chain lift, then roll ring | T01–T04 |
| L3 | Engine cradle | C01–C03, C05 |
| L4 | Knee cylinders: bench build, then fitted | B01–B07, K01–K10 |
| L5 | Engines: bench build, then fitted | B08–B13, E01, E02, E04, E05 |
| L6a | Service block, U-loop and manifold | H04, H05, C04, V01 |
| L6b | Thigh pipes and harness | V02–V07 |
| L6c | Clamps, crossovers, cable guard, engine hoses | V08–V10, V12, V14, E03, E06 (V11 and V13 are built) |
| L7 | Inner-rear lug carrier, shroud, bridge panel, grab rails | H08, A26–A29 |
| L8 | Front thigh plate and the LG-260 brackets | H06, H07, D04, D05 |
| L9 | Right leg, mirrored | All |

L8 needs one check first: with the outer LG-260 bracket on, the outer front hip pin has 205 mm
of room and needs 218 mm to come out (row H06). If the pin can't go in at docking, the bracket
can't go on at the rig.

The packets are the order of work, not the player's order. Each puts its steps at their place in
the step list, so some go in front of steps built earlier: V10, V12, V14 and C04 before the
engines, C05 after them, and the engine hoses before the calf shells.

Run the packets one after another: they share generators and the leg's step data, and combining
such branches cost more than building them. Two may overlap only if the coordinator has listed
both packets' files and none is shared. L1, L2 and L8 don't need each other's parts, so any of
them can go first. Split any packet that won't fit one agent. L9 waits
until the user has played the finished left leg. Don't build bench units (L4, L5) before the
turnover works, or the player makes parts that can't be fitted.

**Approved by the user, 2026-12-24:**
- The foot clamp's hand chain may lift the whole leg, so the roll ring can turn it over.
- The leg rig may move with the **beam brace** stowed once either LG-260 bracket is on. Every
  other brace must still be locked.

**Knee ram:** played and not liked ("doesnt feel weighty, and the controls are unintuitive").
It stays until a later pass; don't reuse it.

### What the leg taught us

- **Sight first.** Before building a step, check that every bolt can be seen and reached from a
  floor the player really stands on, standing and crouched. Tests once passed from the tops of
  clamps.
- **Clearance in every state.** Check machines parked, moving and locked. The ram's nose,
  brace shoes and rack neighbours only clashed once real shapes replaced plain ones.
- **Real shapes early.** Plain stand-ins hid gaps of up to 0.16 m. Put a member's real model in
  before fitting parts to it.
- **Both sides.** The right leg copies the left's look, so moving a part to hand-built on the
  left can remove it from the right.
- **Shared generated files.** Regenerate them after a rebase; never hand-merge. The
  `restraints` in `workshop-layout.json` are kept by hand and get lost.
- **Combining branches costs more than building them.** Two branches on the same generator go
  one after the other.
- **Rough play before finish.** The ram passed every test and review and still felt wrong.
- **Packet size.** Four to eight small parts is about one agent. Bigger ones ran to 170–305k.

### 1. Shared foundations

The detailed chest, arm and head interfaces predate the approved silhouette of 2026-11-01,
and each document says so. Fix this once, before anyone designs parts.

- **Build Sequence** updates the interfaces every section shares: shoulder centres (X 2.20 →
  2.45), chest front (Y 1.20 → 1.65), collar, neck, backpack hinge and cockpit hatch.
- **Look** draws the chest first, because the shoulders, collar and backpack meet it. Only the
  whole-robot [turnaround](../visual-design/turnaround/README.md) is approved today; no
  torso, arm or head sheets exist.
- **Workshop** reserves space for the larger chest, arms and pauldrons. The parts hall gives
  limbs and torso one aisle and the head one, so check they fit a full breakdown.
- **Integration** lists which existing torso, arm and head stages survive and which get replaced.
- **Modelling** writes briefs and prepares calibrated reference views.

### 2. Pilot: the power core

One small component goes through every department and all three checkpoints before the rest
start. The core has one main interface, its rear dock, and is already a separate delivery in the
game. It tests the handoffs without risking a large part of the look. Fix the process before
widening it, including whether the user is hearing too much or too little.

### 3. Sections

| Order | Section | Why here |
| --- | --- | --- |
| 1 | Chest and cockpit | Everything else mounts to it |
| 2 | Backpack | Closes the back, and follows the core in the build |
| 3 | Left arm: shoulder, upper arm, forearm, hand, pauldron | The largest section. Split it into one packet per part |
| 4 | Right arm | Mirrors the left once the left is accepted |
| 5 | Head | Last in the build order |

Departments work on different sections at once: while Modelling finishes the chest, Integration
builds the rough backpack, and Build Sequence and Look prepare the arm's direction. A section
stops at a checkpoint until the user answers it.

### Booster integration (user clarification, 27 December)

Publish finished booster assets **and playable construction** to main. Keep
the raw M7 and M3 branches and their history private. An older kit file
in that ancestry contains a personal path. Never merge those branches into
a public branch, even temporarily. Start from main, copy only the reviewed
booster files, and squash the clean snapshot into one new commit. Inspect
the unpacked Blender contents as well as models, images, scripts and data
for private paths before committing. Keep main’s newer common tooling.
Verify every outgoing commit and its ancestry before pushing.

1. Register each finished drawing and all its copies in the workshop, with
   its own mesh, placement and assembly frame. Keep unfinished drawings
   explicit. Only load stock needed in play at startup.
2. Make the [clamp band](../torso/backpack/parts/band.md) the first playable
   bench build. Use the authored pieces, the real pivot, spring link, safety
   pin and shared fasteners. Check the full collection and assembly sequence,
   saved progress, movement and manual cues. Provide a supported place for
   the completed band until the engine can take it.
3. Bring the other finished groups into play in the [design order](../torso/backpack/parts/README.md)
   as their mounts and equipment are available. Fit both bands to their
   engines. Reconcile shelf and rig space with the [workshop plan](workshop-upper-body/plan.md).
   Keep the existing delivery playable until the new frame, both booster
   builds, the core access path and the closing sequence work together.
   The existing compact hinged pack has different dimensions and joints.
   Check the four mounting pads, crane routes, swinging arms, beam and
   service connections before retiring that delivery.

### 4. Set pieces, after the basic build and look

The user decided on 2026-12-24 that these three wait until the whole robot has a basic build
and look ([list](rig-redesign/controls.md#set-pieces-are-construction-steps)):

- The robot fits its own head.
- Priming the core is epic.
- Something comes out of the freezer, perhaps the core.

Sections 1 to 3 build plain versions of these steps and don't design the set pieces. There is
one exception, because it would be costly to change later: before the arm breakdown, Build
Sequence checks how much shoulder and elbow range the self-fitted head needs. If the joints can
allow it without changing the approved look, they do. If not, the coordinator shows the user the
tradeoff before any arm is modelled.

## Keeping the user in the loop

Only the coordinator talks to the user. It asks early, while a change of direction is still
cheap, and rarely.

### Three checkpoints per section

| Checkpoint | The user sees | Waits for the user's yes |
| --- | --- | --- |
| **1. Direction** | One page: concept sheets, how the section is built in a few pictures, the control for each step, where it sits in the workshop, and a recommendation | Part breakdown and rig design |
| **2. Rough play** | A playable version with plain shapes and working controls | Final Astra models and finished rigs |
| **3. Finished play** | The section with its final look | Calling it accepted, and mirroring the left arm |

Rough play matters most. Rigs have passed review before and then felt wrong in the user's
hands ("too many levers", 2026-12-24). A reviewer's pass never replaces a checkpoint.

The right arm has only checkpoint 3. Where possible, one page covers one section's play and the
next section's direction.

### Between checkpoints

- **One digest a day at most,** and none if nothing changed. It fits on one screen: pictures
  of what changed, what comes next, and up to three choices the coordinator made that the user
  might disagree with. It needs no reply.
- **At most three questions at a time,** all on the digest or checkpoint page. Each has
  pictures if it is about look or layout, a recommendation, and what happens if the user
  doesn't answer.
- **Interrupt only** when work would contradict something the user decided, replace a
  [still accepted](#old-rigs-are-open-to-change) machine or control, or when every department is blocked.

### If the user doesn't answer

- At a checkpoint, silence is not a yes. That section waits and the others continue.
- For a small choice that is easy to undo, take the recommendation and list it in the digest.
- Never make a choice that is costly to undo without an answer.

### Catching a bad path early

- Before any packet goes to another department, the coordinator checks it against the user's
  recorded decisions: `AGENTS.md`, the [workshop state](workshop-state.md),
  [controls](rig-redesign/controls.md) and the approved sheets.
- When the user rejects something, the coordinator records why, pauses packets that share the
  same idea in any department, and fixes those before new work starts.
- Build quality, rule-following wording and implementation choices stay with reviewers.

## Stop and escalate

- Two failed review rounds on one packet: the coordinator decides whether to redesign, cut
  or ask.
- Two departments disagree about an interface: the coordinator rules, and Build Sequence
  records it.
- Astra headroom under 1.5 times the next run's estimate: wait for the reset.
- More than three reviewed branches waiting to merge: leads stop starting new ones.

## Launch

Checked against the Claude Code documentation for version 2.1.357. Check again at launch.

- The coordinator is the main session. Below it run leads, then their reviewers and workers,
  then the reviewers' Sonnets. That is exactly the three layers allowed by default, so
  Sonnets can't start agents of their own.
- Don't use agent teams: they are experimental, and in-process teammates stop when the
  session is resumed.
- Before launch, write agent definitions in `.claude/agents/`: one per lead and one for
  reviewers (`model: opus`; leads `effort: xhigh`), and one for workers (`model: sonnet`).
  Each lead's definition names its part of this plan and the documents it reads.
- Give each definition only the tools its role needs, and leave out unrelated connectors.
  Measure the initial context again when changing agent tools.
- Leads create worktrees with `git worktree add`. Automatic isolation for a subagent's own
  subagents isn't documented.
- The board and packets carry the state, so work can pick up after a restart.
