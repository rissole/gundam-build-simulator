# Astra ways of working (Codex gpt-6.3-astra)

How to brief, size, gate and resume Astra runs so the Plus quota covers the
look-demo queue. Measured on the 17 Codex runs of 2026-12-20 (Codex session logs;
`python3 models/tools/codex_run_stats.py --day 2026/12/20` reproduces the numbers).
Allocation and launch commands live in the coordinator's memory; this page is the
method.

## How the quota is spent

**Measured on the $100 plan (2026-12-24):** one weekly window and no 5 h window. Seven
leg runs took 3–10 min each, 0.5–1.4M input tokens (95 % cached) and 4–14k output. The
Plus figures below no longer set the budget; the method still keeps runs short.

Lessons from those runs:

- Don't write "stopping point" in a brief: the engine run stopped there. Say "save, then go
  straight on".
- Give each brief a Form section, or parts come back as plain boxes.
- Reuse `skin()` from `models/leg-3d03/src/knee_build.py`: sharp edges before the weighted
  normals, and no edge wear on the long facets of round parts.
- After a rebuild, check that the `.blend` changed before trusting its checks.

- **Cost model (Plus 5 h window, fitted on 7 runs, within ±3 points):**
  window % ≈ 2.4 × cached input (M) + 37 × uncached input (M) + 0.25 × output (k).
  Every tool call replays the whole context, so cached input = steps × mean
  context. That replay is the main cost (02a: 55 of its 82 points).
- **A full 5 h window ≈ one 02a-sized run** (161 steps, mean context 144k, 23M
  input). One full window ≈ 16 % of the weekly limit. The Plus week was 47 % used
  after this one day, so about three full windows remain until it resets.
- **Output costs 100× cached input per token.** 02a wrote 64k output tokens (16
  points), mostly heredoc scripts and new tooling (11.7k inserted lines in 192
  files, including a C++ distance tool and a 214-line board script).
- **Reasoning is not the lever.** All runs used `high`; reasoning output was at
  most 7k tokens per run (about 2 points).
- **Image generation** costs about 1 point per image on top of tokens (the hip
  sheets: 30 points measured against 16 estimated, 14 prompts).

| Sink (2026-12-20) | Measured cost |
| --- | --- |
| Orientation reads (docs, NOTES, own scripts) before the first edit, carried by every later step | Context already 55–70k at first edit; 30–48 % of each modelling run's input (02a 7.0M, knee 6.9M, hip cylinder 1.7M of 3.6M) |
| Polling background Blender jobs (`write_stdin`, `tail *.log`; heuristic count), each poll replaying the full context | 02a 47 polls ≈ 7.9M (34 %); knee 36 ≈ 5.4M; thigh detail 29 ≈ 4.2M; thigh fix 28 ≈ 3.6M |
| Long runs: cost per step grows with context, so run cost grows with steps² | Knee and 02a reached 245k and compacted; 74 and 82 points. Runs under 50 steps: 4–18 points |
| Polishing with no score gain | Thigh fix round 2: 36 points, whole-thigh review scores unchanged (5/3/4/4/4/4/4) |
| Astra doing non-modelling work | Three thigh reviews ≈ 21 points; the reference calibration run ≈ 15. Opus later did hip calibration and both knee reviews at no Astra cost |
| Reruns from decisions open at launch | Thigh silhouette r2: 17 points (leg width settled after run 1) |
| Resuming a big thread after a cut-off | Thigh fix 2 carried 110k of pre-cut context into 42 more steps (6.1M, ~3.4M of it old context); the knee resumed at 194k |

## Who does what

- **Astra:** geometry in Blender, spatial fixes and the renders it needs to
  judge them, and image generation where its correction judgement matters.
- **Opus:** briefs and fact extraction, brief review, calibration and reference
  views, shared tooling (render, board, hash, GLB read-back and triangle
  scripts: write once, reuse), acceptance (re-run audits, `SHA256SUMS`, NOTES
  fold-in), and every visual review. Never spend Astra on a review.

## Brief format

- **Self-contained, at most 10 KB including the shared contract.** The queue's
  generated briefs are 14–23 KB and each lists 7–12 documents to read first.
- **Inline, extracted by Opus and checked against the CSV at brief time:** the
  part table (id, CSV name, count, finish/material, merge and motion group,
  instance ids), dimensions, datums, coordinates, interfaces, checks and
  evidence list. Quote a spec passage only when it is the requirement, 30 lines
  at most.
- **Paths only for** the `.blend` files, concept images (view once), and existing
  scripts to *run* by name (not read).
- **Never in "read first":** `look-demo-plan.md`, a whole `NOTES.md`
  (`models/leg-3d02/NOTES.md` is 76 KB), workshop state, skills, whole specs or
  CSVs (`rg` the rows instead). Open the brief with: "This brief is
  self-contained. Don't open AGENTS.md skills, workshop state or other docs
  unless named here."
- **Settle open decisions before launch**, or state the default to use and move on.

## Run sizing and rounds

- **One subassembly per run, budget 25 % of a 5 h window:** about 60 steps, mean
  context 90k or less, 30k output or less. Size S ≈ 15 %, M ≈ 25 %, L ≈ 40 %:
  split an L brief rather than run it.
- **Stop at 180k context:** write the checkpoint and finish the round. Don't run
  into compaction.
- **At most 2 render–compare–fix rounds** (a third only to clear a failed hard
  check). Accept once the whole-assembly review reaches 4 and fold the remaining
  findings into the next run's brief, as was done for thigh round 7.
- **Evidence:** one contact sheet of at most 1600 px per interim round, viewed
  once. For the final round, the fixed set the brief names (8 views or fewer)
  from the shared render script. No before/after strips unless asked for. The
  reviewer renders its own extra views.
- **After the deliverable, stop.** No extra hashing, no NOTES polishing and no
  new audit tooling. Opus does acceptance.

## Rules to put in every brief

1. Run Blender in the foreground with a long yield (start the exec call with
   `// @exec: {"yield_time_ms": 600000}`; the ceiling is untested, so check the
   first run's poll count). Chain the render and its check in one command. Don't
   background a job and poll it.
2. Trim every output: `| tail -20`, `max_output_tokens` 2000. Don't `cat` whole
   files; `rg` or `sed -n` the lines you need. Don't re-read your own scripts.
3. Reuse the shared audit, render and export scripts by running them. Write new
   code only for geometry.
4. View images as one montage per check.
5. Keep `CHECKPOINT.md` in the run's work folder: at most 15 lines, rewritten at
   each round end and before any long render. It holds the saved `.blend` paths,
   what passed (with numbers), what is next, and the files not to regenerate.
6. End with the short summary the contract asks for.

## Gates

1. **Opus brief review before launch** (fresh agent): numbers against CSV and
   spec, the size limits above, round budget, open decisions. On 2026-12-20 it
   made six edits to 02a, and the coordinator's check of 02b's first cylinder
   layout (moment arm 0.03 m at 120°) stopped a doomed run.
2. **Quota check before launch** (below).
3. **After the run:** Opus acceptance, then a fresh Opus visual reviewer that
   doesn't read NOTES, then a fix pass only if the score is below 4.

## Quota handling

- **Check before every launch:** `python3 models/tools/codex_run_stats.py --quota`.
  Launch only if the 5 h headroom is at least 1.5× the run's size estimate and
  the weekly headroom covers the planned queue. Otherwise schedule the launch
  for the reset time it prints.
- **Use the Plus account only** (user decision, 2026-12-20). Run one Astra job at
  a time: kit and reference ran in parallel and took 31 points in 12 minutes.
- **After a cut-off:**
  - If the remaining work is short (about 20 steps or fewer) and the context is
    under 120k, resume the thread: `codex-swap exec resume … <thread_id>` with
    "Continue from CHECKPOINT.md. Don't re-read docs or redo passed checks or
    finished renders."
  - Otherwise start a fresh run from a resume brief: the original part table,
    `CHECKPOINT.md`, and a "done, don't redo" list.
  - Either way, Opus writes NOTES and the hashes if the run stopped after
    export.

## Measure every run

After each run, add one line to the queue index from `codex_run_stats.py`:
steps, mean and max context, cached, uncached and output tokens, the 5 h and
weekly deltas, polls, rounds, and the review score. Revisit the budgets above
when a run misses them by more than half.

Shared scripts (2026-12-20): `models/tools/blender_export.py` (finish-contract check, export, audit; writes only on PASS), `models/tools/glb_audit.py` (GLB extras/materials/merge-group/part-table audit), `models/tools/fit_check.py` (closed solids, seated contacts, straight removal paths, clearances). Usage in `models/tools/README.md`. Briefs tell Astra to run them, never to read or rewrite them.
