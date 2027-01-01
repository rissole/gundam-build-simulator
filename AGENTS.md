# Project skills

When continuing the workshop prototype, read the current
[workshop state](design/game/workshop-state.md) before
planning changes. It records current status, active rules and open decisions,
and its document table says which other design documents a task needs. Player
findings go in the
[playtest checklist](design/game/robot-workshop-playtest-checklist.md).
Files in `design/game/history/` are archives: open one
only when a current document links to it for a specific fact.

For taking a robot component from its high-level design Markdown through detailed
parts/interfaces, exploded references, source models and playable manuals, read
and apply [gundam-component-pipeline](.agents/skills/gundam-component-pipeline/SKILL.md).
Continue from the requested stage; do not restart completed design or expand a
local fix into a full component pipeline.

Codex (Astra) modelling runs follow
[Astra ways of working](design/game/astra-ways-of-working.md). Their briefs are
self-contained, so an Astra run skips the workshop state and these skills unless
its brief names them.

For designing, implementing, extending or reviewing in-game assembly manuals or
module builds, read and apply
[gundam-assembly-review](.agents/skills/gundam-assembly-review/SKILL.md) automatically.
Also apply it to shared placement, geometry or mounted-assembly behavior changes
that affect those builds.

Scale the workflow to the task: design-only work needs a review plan; implemented
builds need the relevant part/manual audit and behavior checks. Run a rendered
visual review only when the user explicitly requests one. Visual review is not a
prerequisite for committing or pushing changes. Unrelated UI, general documentation
and skill maintenance do not require the full assembly review workflow.

# Working with feedback

Treat feedback as a design problem to evaluate, not a checklist to follow blindly.
Point out overlooked constraints, conflicting requirements and practical tradeoffs.
Push back with a concrete reason when a requested change would hurt usability or
correctness, and ask focused questions when the answer materially changes the work.
Make reasonable implementation choices and continue authorized work while resolving
independent questions. This applies to all feedback, not only UI changes.

When feedback is deferred, preserve every item, positive findings and unresolved
options in the [playtest checklist](design/game/robot-workshop-playtest-checklist.md).
Link it from the milestone so
the next session can resume without treating historical test passes as usability
approval. Keep automated behavior, inspected presentation and player feedback
distinct when reporting completion.

# Asking the user for feedback

- **Look decisions** (shape, colour, size, layout) go on an artifact page that
  shows the options visually, with tradeoffs and a recommendation. Never a text
  list in chat.
- **Playtest requests (user, 2026-12-24)** tell the user, for each item:
  1. **Load:** the exact stage, by its stage picker title, with the command, e.g.
     "Left-leg construction" (`./play.command -- --stage=left_leg_build`).
  2. **Go to:** the manual step to reach, as the manual shows it: chapter,
     "STEP n OF m" and page title. If the item shows as soon as the stage loads,
     say so.
  3. **Judge:** the one question to answer there.

  Look these up in `game/workshop/assets/build-stages.json` and
  `manual-chapters.json`; never guess. Pick the latest stage that starts before
  the step, so there is little to build first. Group items by stage, in build
  order. This applies in chat, on artifact pages and to new open items in the
  playtest checklist.

# Player-facing text

Default to no text. The user has rejected over-labelling more than once: every
object explained, signs carrying sentences, the same fact repeated in three
places. Before adding or keeping any string the player sees (world sign, button
face, HUD prompt, toast, status line, step panel), it must pass all of these:

1. **Not already shown.** If shape, colour, a lamp, motion, the ghost, the
   outline or another label already says it, drop the text. One fact, one place.
2. **Needed more than once.** One-time teaching belongs in the manual step, not
   on a permanent sign or prompt.
3. **Diegetic and short in the world.** Signs say only what a real hangar paints:
   a zone, bay, aisle or machine name, a part number, or a button verb. One to
   three words. No sentences, instructions, key bindings, capacities, counts the
   stock already shows, or live status prose. Show state with lamps and colour.
4. **Prompts are a name plus one action.** A refused action leaves the name alone;
   its reason comes with the press. Never restate success or describe the object.
5. **Toasts only for events with no visible result,** such as errors and saves.

When a refusal needs explaining, say it when the player presses, not on a
permanent sign or checklist. When unsure, ship
without the label and record the question in the playtest checklist. Don't
compensate with more text. Cutting text is in scope for any task that touches
that UI.

Two kinds of text are never cut, only shortened:

- **Errors always show text.** A refused action, a machine held by an
  obstruction, a failed save or a refused stage start always shows one short
  reason, on the red banner.
  Shorten an error to one reason and the next action; never cut it to silence.
- **No error without an action (user, 2027-01-01,** "Why is it yelling at me", then
  "I'm not really sure there is any case an error should appear" before one**).**
  Looking at a drawer, a part, a place or a machine never shows or lights a reason;
  E or a click on it does (`targeting.gd` `refusal`). This replaces the 2026-10-28
  rule that E stays silent where the prompt offers none. While the player holds a
  control, its prompt may say why it stopped. A machine whose builds are all on the
  robot says "Already fitted", never what it used to wait for.
- **Errors and instructions say what to do, and name it (user, 2026-12-23).**
  Each one carries the verb the player should act on and names the part or
  machine: "Open the toe clamp to take off the forefoot frame.", not "The foot
  cradle holds the joined part." Never "it" or "this" without the thing named,
  and no axis words (positive-X, +Z). The user's rule: "if this is just a
  status update to the user, drop it; if this is a user instruction the ask
  needs to have a verb". A line with nothing for the player to do is status:
  show it with lamps or colour, or drop it.
- **Errors as short as they can be and still be clear (user, 2026-12-29).** Aim for
  two or three words in plain human language: "Wrong side", "Hands full". This
  relaxes the rule above: when the cue already lights the fix, the error may say
  only what is wrong, without a verb or the part's name. Keep a longer line only
  where two words would leave the player guessing.
  Use the shared words in [error-words.md](design/game/error-words.md).
- **Player text needs no approval (user, 2026-12-23):** "dont do a sheet for
  each wording, looks like youve got it now", then "stop asking for working
  approvals, you have learned from my feedback". This covers new text (signs,
  prompts, refusals, step goals) as well as rewording. Hold it to the rules
  above, ship it, and list it (old → new, or "new") in the playtest checklist
  so the user can object in play. Don't ask, and don't mark it as awaiting
  approval.
- **Text the user has approved stays.** Don't cut or reword a string the user
  has explicitly asked for or accepted, unless a later decision requires it.
  Record such acceptances in the playtest checklist.

# Routine verification

Run `python3 game/workshop/tools/run_regressions.py --plan` to inspect the
working changes against HEAD. Drop `--plan` to run the edit checks. Use
`--since REF` for committed changes or `--only NAME ...` for a specific risk.
An empty plan means nothing ran. Review unmatched inputs and add the relevant
named checks. Keep work local and headless. Reserve `--full` for one shared-code
merge run and the twice-daily main schedule. Pushes do not run the suite.

Test a new motion once. Check additional pages with `test_pages`, the relevant
component data checks and the changed pages' cue walks in branch review.
Keep a real input case for a distinct grip, access constraint, transfer,
refusal, or recovery. Avoid new page wrappers and totals copied from the last
build. Count what was actually exercised. Supplied progress proves staging
only. Check an affected route in its own stage. Reproduce the first failed
setup once and leave blocked work alone until its prerequisite passes.
Use phase timings to fix slow cases. Keep the 60-second warning and existing
timeouts. A performance warning stays open even when assertions passed.

Expensive diagnostics require an explicit user request and named cases through
`python3 game/workshop/tools/run_diagnostics.py --only NAME ...`. Never run them
as automatic extra verification, enumerate all names to emulate a full suite, or
fall back to them after routine failures. Keep new tests isolated; classify every
runnable suite in `game/workshop/tools/test_inventory.py`. See
[coverage migration](game/workshop/tests/TESTING.md). Retired old-room/access tests
stay retired; human playtesting and optional requested visual review remain separate.

Branch reviews start with `python3 game/workshop/tools/run_review.py` (default
`main...HEAD`): data and text rules, the routine cases the diff touches, the
geometry review of affected stages, and a list of targeted real-input checks.
Reviewers follow the [review process](design/game/review-process.md) and judge
look, wording and intent; they don't play whole stages or run the full suite or
`stage_sequence_test`, which the lead runs once per merge batch.
