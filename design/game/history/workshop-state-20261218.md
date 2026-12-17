# Workshop: current state

Updated 2026-12-18. Read this before continuing workshop development. Keep it short:
current state, active rules and open decisions. Record player findings in the
[playtest checklist](../robot-workshop-playtest-checklist.md). When a piece of
work finishes, move its narrative and evidence into [history/]() and leave
a one-line summary here. Earlier versions of this file are
[history/workshop-state-20261024.md](workshop-state-20261024.md) and
[history/workshop-state-20261025.md](workshop-state-20261025.md), the
last version before consolidation.

## Where things stand

- **Stage picker (2026-12-18):** opens on launch without `--stage` and from the
  pause menu's **Reset to stage…**; stage data is shared with `play.command` in
  `assets/build-stages.json`. Not yet played.
- **Approved silhouette (2026-11-01, robot design):** the whole-robot
  silhouette was revised and approved for now: pauldrons 7.24 m across,
  shoulder balls at |X| 2.45, a deeper chest (front Y +1.65) and fuller limbs,
  hip armor and feet; joint heights unchanged
  ([proportions](../../proportions.md), [silhouette](../../../models/silhouette-mannequin/README.md)).
  The game still builds the earlier envelopes; nothing in the workshop changed.
  Revising components and workshop clearances to it is open design work.
- **Left leg 3D model (2026-11-01, robot design):** the
  [LG-01-3D-01 model](../../../models/leg-lg01/README.md) builds the whole left leg,
  hip ball to sole, with the FA-02 foot and all armor (813 separate objects), plus
  a [69-step build viewer](../../legs/viewer/) opened with
  [open-viewer.command](../../legs/open-viewer.command). Audits pass; remaining
  concept mismatches and engineering limits are in its notes. Not in the game.
  Modelling questions were answered with defaults so work could continue; they
  need the user's answers (Next, item 4).
- **Crane streamlining (2026-10-31):** after the crane lowers a load, its
  magnetic connectors release and stow themselves once detaching is allowed:
  straight away on a rig, or when the last retaining hardware is in on a
  connection. Re-attaching cancels this, so undo lifts and the backpack's
  close (which re-attaches the crane) keep their manual detach. The core's forward
  detach during guiding also stays manual. Manuals no longer park the crane or
  close the upper gantry after a delivery: the crane is raised and waits at the
  connection, and the next pickup leaves through the open leaves. The hip
  delivery no longer needs a rope trip to the lifting eyes. `--stage` jumps
  still park the crane at their boundaries. 55 routine suites pass, including a
  new auto-release policy check; not checked in game
  ([recheck](../robot-workshop-playtest-checklist.md#crane-streamlining--2026-10-31)).
- **Aim point audit (2026-10-31):** new expensive diagnostic
  `aim_point_audit_test` (about 47 s; run after major changes) checks sight to
  every staged control and connection fill in its working state. First run
  found 74 buried (arm, pauldron, head hardware); all resolved with exposed
  targets and per-primitive brace/drive collision: 0 buried, 10 narrow. 55
  routine suites pass; not checked in game. Open: the head crown's lift from its
  store hits the 20.6 m walkway, so staging stops before the crown.
  [Findings](../robot-workshop-playtest-checklist.md#aim-point-audit--2026-10-31).

- **Backpack strut controls (2026-10-31):** player could not extend the struts.
  The Extend handles and strut locks aimed inside their own eye and against the
  shell; they, the lower latches and the service covers now treat the backpack
  body as their own, like gantry jaws. Rope
  prediction uses the same flag. 7 routine suites pass; the new
  `backpack_delivery_test` check is not run.
  [Finding and recheck](../robot-workshop-playtest-checklist.md#backpack-struts-would-not-extend--2026-10-31).

- **Control cues through models (2026-10-31):** player rule: gold "use machine"
  cues follow the held-part glow, at any distance and through geometry (the thin
  contour stays depth-tested). Operating still checks reach and sight. 7
  affected routine suites pass; no rendered review.
  [Rule and recheck](../robot-workshop-playtest-checklist.md#control-cues-through-models--2026-10-31).

- **Backpack hinge pins (2026-10-31):** player found the hinge pins always
  "obstructed". Their targets sat inside the backpack eye; hinge and strut pins
  now aim at the exposed outboard head. 14 routine suites pass; the new
  `backpack_delivery_test` aim check is not run. Keeper access stays open design.
  [Finding and recheck](../robot-workshop-playtest-checklist.md#backpack-hinge-pins-obstructed--2026-10-31).

- **Pockets saved (2026-10-31):** player found saving forgot pocket contents.
  Saves now keep every pocket stack and the selected pocket; pocketing counts as
  an unsaved change. Hands and loose parts still return to drawers.
  `save_roundtrip_test` (34 checks) and `rope_access_test` pass; player approved.
  [Finding](../robot-workshop-playtest-checklist.md#pockets-not-saved--2026-10-31).

- **Held-part destination glow (2026-10-31):** holding a part the tracked
  objective needs makes its accepted destinations (slots, hand-seated mounts, or a
  free prep station for the step's own build) pulse amber through geometry. Green
  is reserved for the aimed snap preview, shown only when left click will place
  the part (player feedback). Routine suites pass; no rendered review.
  **Player approved.**
  [Request and recheck](../robot-workshop-playtest-checklist.md#held-part-destination-glow--2026-10-31).

- **Jumping on elevators (2026-10-30):** jumps no longer make a lift hold
  mid-shaft. The rider check reaches 1.05 m (a full jump), and lifts reserve an
  airborne rider's head. 8 affected routine suites pass. **Player verified.**
  [Finding and recheck](playtest-checklist-archive-20261218.md#jumping-on-the-elevators--2026-10-30).

- **Rope swinging (2026-10-30):** **Player accepted** (“love it”) after two retunes (held key only leans; 1.5 m cap). WASD pendulum pumping and held surface bracing
  replace the lanyard/G key; 1.5 m cap (player retune), free look and mid-swing rappelling. Cue
  prediction uses plumb or braceable capsule sweeps; centre front ropes stay
  uncued for waist washers. Snapshots v2 restore at rest. All 53 routine cases
  pass (54.383 s); feel/player acceptance remain open in the
  [swinging checklist](../robot-workshop-playtest-checklist.md#rope-swinging--2026-10-30).

- **Rope cues predict service (2026-10-30):** the manual glows only ropes whose
  descent reaches the work and which then see it within reach, using the shared
  sight check (swing/brace prediction now supersedes pull-in). Fixes the chest
  waist-washer confusion.
  Follow-up: ropes stow at the top and when the upper gantry moves; crane
  connectors release per corner; Q drops while hanging. 53 routine cases pass;
  player recheck pending. Swing replacement is recorded above.
  [Finding and recheck](../robot-workshop-playtest-checklist.md#chest-waist-hardware-and-rope-cues--2026-10-30).

- **Coplanar repairs (2026-10-28):** visible joints in the cassette, rope
  access, gantry supports, lift guides and mobile platform no longer report
  overlapping faces in the parked and open/raised fixture poses; collision
  geometry is preserved. All 53 routine cases pass (54.358 s). The fast surface
  test scans 652 meshes in 0.982 s; robot, hangar dressing and intermediate
  motion remain outside its scope. No rendered review; player recheck pending.
  [Finding and recheck](playtest-checklist-archive-20261218.md#coplanar-flicker-regression--2026-10-28);
  [test scope](../../../game/workshop/tests/TESTING.md#coplanar-surface-regression).

- **Operated scissor platform (2026-10-28):** long wheeled chassis, tapered front,
  scissor arms and rear ramp; one red **Operate** button. W/S drives, A/D steers,
  mouse looks; short acceleration/braking ramps. Held Space/Ctrl controls height
  continuously; E/Q leaves. At the player's request, the physical status display
  was removed and driving/turning works at any height. Travel nudges loose parts
  only through clear space. Shared rider/cargo and rope interlocks remain. Parking
  is marked. Four affected routine suites pass (191 checks); presentation and
  revised feel await player review.
  Pose/height snapshots are v3 (old saves are invalid under the no-migration rule).
  [Player feedback, evidence and recheck](playtest-checklist-archive-20261218.md#free-drive-mobile-platform--2026-10-28).
  Follow-up: the rear ramp's coplanar hidden faces were removed after reported
  flicker/clipping, while the convex walking collider stays. A low chassis
  **CALL ↓** button now returns the raised deck with guarded descent. Mechanical
  geometry and call checks pass; visual/player recheck pending.
  Player recheck found open ramp faces and slow CALL. The ramp is now a closed,
  thin treaded plate; CALL takes 0.9 s of unobstructed motion, like the landing
  lifts. Three routine suites pass (170 checks). Rear and oblique real-renderer
  views were inspected: no open faces or broad floor overlap in those views.
  Moving-frame flicker and player acceptance remain open.

- **Interchangeable heel pads (2026-10-28):** the manual no longer gives the
  two identical heel pads hidden identities. "Prepare a heel pad (1 of 2)" binds to
  whichever pad the player starts first; hover labels drop A/B. Rule in the
  [manual plan](../manual-plan.md#settled-decisions). 14 affected routine suites pass;
  player recheck pending in the
  [playtest checklist](../robot-workshop-playtest-checklist.md#interchangeable-heel-pads--2026-10-28).
  Follow-up audit, same day: a different name and pickup point now means a
  different part number. Handed pairs carry both suffixes: LG-100-L/-R,
  LG-120-L/-R and FA-605-L/-R (mirrored thumbnails, "· left/right hand" names); pitch variants are FA-524/525/529/220-A and -B; the W-24
  washer is "M24 washer" everywhere. Part numbers carry no words: 21 shoulder,
  pauldron, head, chest and backpack types were renumbered (e.g. SH-110-L/-R braces,
  SH-H24240 bolt) through `tools/part_numbers.py`. Generators reproduce the content
  byte for byte; 23 affected routine suites pass. The diagnostics
  `pauldron_delivery_test` and `head_closure_test` were updated but not run.

- **Fast elevator calls (2026-10-27):** landing CALL trips now arrive in 0.9 seconds
  with cubic deceleration and interrupt active trips at their current height;
  onboard Up/Down retain 0.75 m/s and their existing in-motion interlock. Guarded motion and
  rider/cargo transport remain active; waits and pauses preserve arrival time.
  Initial four focused routine suites pass (228 checks, 17.256 s); interrupt
  follow-up passes both elevator suites (194 checks, 6.594 s). **Player accepted
  the feel:** "it feels really good." Individual landing and cargo checks remain
  as noted in the [playtest findings](../robot-workshop-playtest-checklist.md#findings).

- **Left-leg feedback implemented (2026-10-26):** all nine repairs integrated:
  explicit captive braces, crane wording, shared standard hardware, surface pickup,
  supported shelf poses, carry recovery, loose deck riding, manual control cues
  and connection discovery. Control cues tint the control's faces with a soft
  pulsing gold (1.4-second cycle, fresnel rim) over a thin steady gold outline,
  at any distance and through models since 2026-10-31; four relevant routines pass. The 45-suite routine run exposed one shelf-cache
  defect; corrected affected suites pass. No rendered review or new player
  acceptance. [Evidence and task record](left-leg-feedback-20261026.md#implementation-evidence--2026-10-26);
  [focused player recheck](playtest-checklist-archive-20261218.md#focused-left-leg-recheck).

- **Gantry hitch cleanup (2026-10-26):** player reports a momentary freeze on jaw
  opening/closing. Shared blockout updates now publish changed groups and their
  descendants, index collision membership and skip unchanged insert settings;
  crane anchors use the selective path too. Collision guards remain. Follow-up
  isolated gantry/gate tests pass (63 + 16 checks); smoothness still awaits
  playtest. [Finding and follow-up](../robot-workshop-playtest-checklist.md#gantry-jaw-hitch--2026-10-26).

- **Leg docking lag (2026-10-26):** gantry access platforms now clip instead of
  sweeping (user decision); shared sweeps skip shapes whose swept bounds are clear;
  the dock rise lifts the leg linearly. Measured headless CPU: 384 ms stalls removed,
  ascent tick 15.6→~4.5 ms. 45 routine cases pass. **Player accepted the
  performance** ("performance looked good") and the clipping platforms. Shoving
  loose parts is deferred by the user. [Evidence and tradeoffs](playtest-checklist-archive-20261218.md#leg-docking-lag--2026-10-26).

- **Rail travel collision cleanup (2026-10-26):** user reports lag during rail
  travel. Shared linear sweeps now use endpoint overlaps plus a continuous cast;
  rail load geometry and holder boxes are reused, and unchanged live dimensions
  are skipped. Crane loads and hand carrying also use the linear path. Curved
  motion and contact-dependent exclusions retain sampling. Five isolated routine
  suites pass (144 checks, 7.936 s); no workshop launch or measured gameplay FPS.
  [Diagnosis, evidence and pending playtest](../robot-workshop-playtest-checklist.md#rail-travel-lag--2026-10-26).

- **Visual uplift (2026-10-25, merged into main):**
  The accepted visual uplift uses Forward+, low-density volumetric
  fog, SSAO/SSR, two warm shadowed assembly lamps, a static room reflection probe
  and concrete/paint PBR variation. Main retains its normal save location. Original spike startup smoke:
  28 checks pass (4.243 s); no diagnostics, rendered review or FPS measurement.
  **Player reports substantially better appearance and performance** (2026-10-25).
  No FPS figure or completion of individual readability checks was supplied.
  Keep this direction. User expanded the column study to the
  [full gantry](../final-assembly-plan.md#full-gantry-detail--2026-10-25), now implemented:
  recessed hardware, chamfered members, tread plates and stencils across the portal,
  four access levels and side lifts. All 353 treated members preserve their live
  visual bounds and moving parents; colliders/layout/supports are unchanged.
  Focused geometry/control audit + startup smoke: 52 + 29 checks pass. Player says the gantry “looks great” and requests integration. Detailed checks
  and measured FPS remain open in the [gantry playtest](../robot-workshop-playtest-checklist.md#full-gantry-detail--2026-10-25).
  The spike worktree is retired; sound and console screens remain deferred.
  [Scope and roadmap assessment](../final-assembly-plan.md#visual-uplift-spike--2026-10-25);
  [playtest and deferred ideas](../robot-workshop-playtest-checklist.md#visual-uplift-spike--2026-10-25).

- **Direct startup (2026-10-25, merged into main):** fresh/restored launches and
  successful stage preparation enter play without the pause menu. Escape still
  toggles pause; stage errors stop at the menu. Routine startup and stage-contract
  checks pass (29 + 12 checks, 4.493 s). The stage fixture now supplies the session
  stub required by `save.settle()`. No rendered review; startup feel awaits playtest.

- **Progress films (2026-10-25, approved):** the user approved the three films
  as specified in the workshop README: crown, pelvis and leg, each 10 seconds at
  1080p/30, on the accepted visual uplift. The rejected foot-rotation preset stays
  removed. Local captures, including the refreshed clips and the historical
  `cebf6b7` leg comparison, were deleted and are not retained evidence. Saves
  remain disabled. The exporter retains the known Forward+ light-unpairing
  diagnostic only after capture completion; other errors still fail. Six focused
  recorder tests pass.
  [Feedback](playtest-checklist-archive-20261218.md#progress-video-feedback--2026-10-25);
  [usage and shot editing](../../../game/workshop/README.md#progress-videos).

- **Manual redesign (2026-10-25, whole robot converted):** every action step is a
  one-sentence goal plus a self-ticking checklist generated from typed objectives;
  every machine line reads "<Where>: <exact control text>" from one label function
  per machine (prompts and the crane console use the same text). The user approved
  the pilot ("no notes, perfection"); M opens the manual, Tab hides the translucent
  panel. Waist yaw/lean neutral pins are now twist/tilt lock pins. New steps cover
  crane trips that had no page. All 35 routine cases pass (`stage_contract_test`'s
  fixture now supplies the `save` that commit 0721744 started calling). No diagnostics or rendered review ran. **Awaiting the
  user's playtest of the converted chapters.** **2026-10-26 playtest finds blocking
  progression defects:** unclear PV-200 lock operation, premature Done/reset
  statuses and false robot completion. Shared progression and PV-200 guidance
  repaired: explicit physical completion evidence, build-scoped machine checks,
  consistent objective/sidebar ticks and a separate blocked state. All 40 routine
  suites passed before the final core/backpack refinements; focused follow-ups
  passed (197 checks, then 146 checks). No rendered review; player re-check pending.
  [Findings and repair plan](../robot-workshop-playtest-checklist.md#pv-200-and-leg-reset-progression-failures--2026-10-26).
  [Manual plan](../manual-plan.md).

- **Workshop save (2026-10-25):** saving is manual: pause-menu **Save**,
  **Save & quit**, or closing the window. **Quit without saving** confirms when
  there are unsaved build changes. A save holds the model, every machine's last
  stop and the player's position and view. Saved mid-ride, the player reloads on
  the deck at that machine's last stop. Saves are never refused: a moving crane
  is saved stopped where it is, load hanging, and Resume continues. Pockets
  (stacks and selection) are saved, and filling or emptying one is an unsaved
  change (player request, 2026-10-31). A reload puts hands and loose parts back
  in drawers. Invalid saves are
  deleted, never migrated. The pause menu offers **New workshop**. Mechanical
  checks: `save_roundtrip_test` (fresh boot, mid-ride, mid-lift crane) and the
  diagnostic `save_roundtrip_stages_test` (145 checks), which passes at every stage
  boundary and mid-way through each stage's first crane delivery. Its first run
  found that reloads left the hip assembly on the heavy module rig. Every build mounted on
  the hip assembly moved with it, and the fall-through-floor rescue sent the sunken heel
  pads and pitch actuators home. `module_supports.apply` now seats the hip assembly on
  the gantry. Reload feel awaits the user's playtest. Design:
  [Saves and checkpoints](../robot-workshop-plan.md#saves-and-checkpoints).

- **Retina rendering (2026-10-25):** disabling HiDPI made UI text blurry in the
  user's playtest. HiDPI is restored; on macOS only the 3D render scale is now
  divided by the display scale (0.5 on a 2× Retina screen), keeping the HUD at
  native resolution. Moving between screens updates the scale. In-world labels
  remain part of the lower-resolution 3D scene. Restart to apply; sharpness and
  FPS await the user's playtest. Earlier performance measurements predate this change.
  The first scaling implementation caused a blank blue screen: a nonexistent
  `Window.screen_changed` signal aborted startup. Replaced it with `dpi_changed`;
  the startup smoke now covers the signal connection even in headless mode.

- **Performance (2026-10-25):** shadows stay enabled with the same 4096 atlas,
  65 m coverage, split blending and approved lighting. Two cascades replace four;
  distant shadows trade detail for fewer caster draws. Targeting now counts stock
  once per pass, rejects distant static connection groups using their authored
  target bounds, and keeps articulated/child targets and access rules live.
  CPU probe: ~7.0→1.7 ms targeting. Same explicit-draw arrival sweep: ~35–36→43–44
  FPS; normal rendering also completed validly at ~42–45 FPS. All 29 routine
  cases passed (7.6 s), then the expanded 20-check targeting fixture passed.
  **60 FPS is not achieved.** Reported 6003×3750 render texture, later-stage
  performance and broader hardware remain unresolved. Shadow appearance awaits
  user playtest; no rendered visual review. Evidence: local
  `verification/shadows-targeting-report.json`; benchmark usage in the workshop README.

- **Fast verification (2026-10-25):** the default runner now selects isolated tests
  and one fresh-workshop smoke. Expensive investigations require explicitly requested
  named diagnostics, never automatic full-suite verification. A 60-second warning
  calls for improving tests, not extending timeouts. See the
  [coverage migration](../../../game/workshop/tests/TESTING.md). The new staging test
  caught and fixed right-pad fallback consuming left sleeves; mirrored staging now
  keeps fallback stock within authored mirrored sources. All 28 routine cases passed
  three warm runs in 8.82 s, 8.72 s and 8.77 s (existing imports; no import timed).
  An existing lift test now yields between simulated frames after a Jolt worker
  exhaustion failure; assertions are unchanged. No diagnostics or rendered review
  ran. Mechanical checks only.

- **One workshop, one command (2026-10-25):** at the user's request,
  `./play.command` is the only launcher and the robot workshop is the only game.
  The foot-only workshop, the leg-bay equipment trials and their trial selector,
  the single- and two-pad regression scenarios, the prepared-foot development
  scenario and every save system were removed, with the tests that only covered
  them. `--stage=<name>` is the one game flag. Tests boot the same workshop and
  reach a stage with `boot_workshop("<stage>")`. `edit.command` was folded into
  `./play.command --editor`. Mechanical checks only. Player findings are in the playtest checklist.
- **Robot workshop (2026-10-24):** the base foot build (two heel pads and the
  pitch actuator) happens in the final-assembly hangar, then the build continues
  in the same session: hip assembly → both legs → chest → core → backpack → both arms
  → pauldrons → head → crown. `--stage=complete` is the final boundary. The left
  foot rests on the turning foot rig, which stands in for its bay store
  (store masts and soles removed, no dispatch rails). The crane collects it from
  the same pose once it is upright. The foot's 35 cabinets sit on the hangar's
  rear wall, and the grid skips the preparation stations, tray and actuator
  start. **Awaiting the user's playtest.** The [design contract](../robot-workshop-plan.md)
  and the [spatial contract](../final-assembly-plan.md) are both current.
- **Leg-bay equipment trials:** accepted by the user on 2026-10-23, then removed
  in the consolidation. Their accepted handling rules are kept below.
- **Equipment controls:** the crane console is movement only. There is no load
  list: the empty crane offers **Move to pickup** for the next load in
  `crane.order`, and a carried load offers **Move to delivery** or **Put back**
  (2026-10-25). Labelled physical buttons, elevator Up/Down and separate mobile
  height controls and a single Move destination menu. Screenshots inspected.
  [Change and evidence](equipment-ui-20261024.md); use the
  [focused controls checklist](../robot-workshop-playtest-checklist.md#focused-controls-check--2026-10-24).
- **Workshop visuals:** minimal engineering palette and calmer signs/markings
  ([2026-10-24 refresh](workshop-visual-refresh-20261024.md)). Hangar
  lighting and room finish rebuilt 2026-10-25 from a Blender preview the user
  approved (`scripts/hangar_dressing.gd`): pooled bay task beams, 17 spotlights,
  slabs, cladding, clerestories, services and a north hangar door. Headless boot
  only; **no regressions, surface audit or rendered review run**, at the user's
  request. User found it too dark in game (2026-10-25): ambient 0.11→0.42, key
  0.16→0.5, exposure 1.25 (frame median 22→75/255) was then too bright; settled
  between at ambient 0.24, key 0.35, exposure 1.1 (median 46/255). User approved this brightness in game.
- **Expanded workshop acceptance:** held while the whole-robot workflow is designed.
- **Guarded equipment motion (2026-10-25):** the workshop will hold thousands of
  loose parts, so moving equipment must not need a clear line along its whole
  route. Design, agreed with the user:
  - Obstructions never refuse a request. The trip starts and pauses short of
    anything in the next stretch of travel (`LOOKAHEAD`), then resumes on its own
    once it clears.
  - The pause names what it is waiting for: the player, a named loose part, or
    the hand load.
  - A held trip accepts a new destination, so a rider is never trapped.
  - Automated travel points at loose blockers instead of pushing them. The
    mobile platform's free ground driving is the explicit 2026-10-28 exception:
    it nudges loose parts through checked clear space. Its former route/lane
    requirement is superseded; the parking berth is marked.
  - Elevators take the simplest form: no landing gates. A player may lean up to
    `PLAYER_TOLERANCE` (0.2 m) into the shaft; the arriving car nudges them back
    onto the landing. Anyone further in holds the car above their head with
    "Step back out of the lift doorway."

  **Elevators done.** A player at the CALL button stood 0.01–0.25 m inside the
  old whole-route reservation, so every landing call was refused with a generic
  "loose parts" message. `access_lift_test` now covers held trips, retargeting,
  and leaning 0.08/0.18/0.26 m. A temporary full-workshop probe also checked the
  real lifts: calls from the button reach the ground, 8.4 m and 11.2 m landings
  and nudge the player onto solid floor. Mechanically checked only; awaiting the
  user's ride. The named diagnostics `pauldron_delivery_test` and
  `wide_foundation_test` drive lifts and were not run.

  **Shared policy implemented (2026-10-25):** elevators, mobile platform,
  shelf cargo, loaded crane/rig and rail now use `EquipmentRegistry.Motion` for
  short look-ahead, obstacle masks and named feedback. Platform and rail
  obstructions wait and resume automatically; loose blockers use the existing
  outline. Manual Stop remains explicit. All 29 routine cases passed in 9.353 s;
  mechanical evidence only. [Scope, constraints and evidence](shared-equipment-motion-20261025.md).

  **Remaining:**
  - The former mobile-platform route-marking obligation was superseded by free
    driving and nudging (2026-10-28). Its parking mark awaits player review.
  - User playtest of waiting/resuming, held-trip return controls, obstruction
    wording/outline visibility and the elevator nudge. No rendered review ran.

## Next

**Final-gantry milestones (2026-10-31, design only):** goals are recorded for the robot
putting on its own head (the player's first time in the mech), moving the core to
last-before-head with an underground install, and making the crane satisfying for
everyday transfers. Nothing is decided
([notes](../robot-workshop-playtest-checklist.md#final-gantry-milestones-and-crane-feel--2026-10-31)).

**Manual walk guard (2026-10-31):** the core's heavy-module-rig step jumped back to
its pickup after detaching (a shared authoring list carried the next trip's crane
guard). Fixed at source; authoring, load validation and the new routine
`manual_walk_test` now reject this class. Player approved
([finding](playtest-checklist-archive-20261218.md#manual-regresses-after-core-rig-delivery--2026-10-31)).

**Recheck sweep passed (2026-10-31):** left leg, gantry v2, ramp, free drive,
docking smoothness and coplanar repair all passed the player's recheck. Next: a full
playthrough focused on why the crane and rigs feel "not great"
([checklist](../robot-workshop-playtest-checklist.md#recheck-sweep-passed--2026-10-31)).

**Gantry v2 (2026-10-27; merge into main approved):** developed on `gantry-v2`, worktree
`/private/tmp/gantry-v2`: 20.6 m rope walkways, relocated lifts, collision-resolved
rope work (now swinging/bracing), physical upper-leaf controls and crossing-based
crane routes.
The low hip frame and 8.4 m work remain. [Implementation and mechanical evidence](../gantry-v2/overhead-access.md)
are separate from the [pending player recheck](playtest-checklist-archive-20261218.md#gantry-v2-rope-access--2026-10-27).
The user explicitly approved merging into main after the docking renderer fix.
Detailed player checks remain open; backpack hinge access and eventual
lowering/departure remain open design work.
Player-reported walkway posts and floating lights are corrected: shaft-supported
left hinges, opposite column beyond the outer corner and deck-mounted strips.
Player response: "Really great!" Follow-up adds plain hinge decks, removes floating
rappel labels and joins the upper floor into a perimeter with a rear-elevator
bypass. [Player recheck pending](playtest-checklist-archive-20261218.md#gantry-v2-rope-access--2026-10-27).
Player calls the loop "Near perfect"; the next correction removes duplicate corner
floor plates, uses Q to unclip, keeps only permanent clip-in status and accelerates
held rappelling while preserving slow taps. Five selected routine cases pass;
corner appearance and movement feel await the player recheck.
Left-leg docking exposed a Godot 4.7.2 light-pairing bug: batched sources now
withdraw safely before render-mask changes, and docking retains batches/CPU jobs
across reparenting. Five focused routines pass; a tiny Forward+ reproduction
changes from two engine errors to zero. Full-scene smoothness needs a restart and
[player recheck](playtest-checklist-archive-20261218.md#left-leg-docking-renderer-errors--2026-10-27).

**Accepted and merged (2026-10-28):** the operated leg rig v2 and the split
gantry controls (LOWER GANTRY at 8.4 m, UPPER GANTRY at 20.6 m, beside the left
lift). The crane waits for the player to open each gantry. The user accepted it
after two playtest rounds
([notes](../robot-workshop-playtest-checklist.md#operated-leg-rig-v2-and-gantry-fronts--ready-to-play-2026-10-28)).
The foot rig and the other machines are not converted yet.

**In progress (2026-10-27):** [machine operation](../handoff/operated-machines/README.md).
Gantry gap and mirror fixes are merged and player-accepted. The crane operator view
was rejected and not merged; the crane keeps its console. Operated rig controls are
tracked separately from the authorized gantry v2 rope-access branch build above.
The earlier [launch cage concept](../final-assembly-plan.md#launch-cage-v2-concept--2026-10-27)
and C6 remain design records. Findings and open choices:
[playtest checklist](../robot-workshop-playtest-checklist.md#machine-operation-and-gantry-access--2026-10-26).

The nine [left-leg task repairs](left-leg-feedback-20261026.md) are implemented.
Next is the [focused left-leg recheck](playtest-checklist-archive-20261218.md#focused-left-leg-recheck),
then the wider workshop journey. Keep player acceptance separate from mechanical
checks; retain the broader playtest obligations below.

1. The user playtests the robot workshop with the
   [playtest checklist](../robot-workshop-playtest-checklist.md), from the foot build in the
   hangar onward. Record results there.
2. Playtest free platform driving/nudging and the other machines' shared
   waiting/resuming behavior (see “Where things stand”).
3. Pick from the deferred items below only after a decision.
4. Answer the left leg model's open questions in
   [OPEN_QUESTIONS.md](../../../models/leg-lg01/OPEN_QUESTIONS.md): 11 open,
   6 working defaults and 1 partly resolved, then confirm or overturn the defaults
   recorded as resolved. Also decide on its
   [remaining concept mismatches](../../../models/leg-lg01/MODELING_NOTES.md#remaining-mismatches-with-the-concept-sheets).

## Active rules

- **Mobile platform (user, 2026-10-28):** one red Operate button takes W/S drive,
  A/D steering, free mouse look and held Space/Ctrl height input. This replaces
  destinations and separate height/Stop buttons; driving/turning ramps briefly. It nudges loose parts through clear space; it stops for
  pinned piles, held/mounted loads and fixed equipment. Driving is allowed with
  the deck raised; full raised geometry remains guarded. Other equipment retains
  guarded waiting rather than pushing.

- **Operated machines (user, 2026-10-27/28):** one control operates one mechanism;
  no machine operates another, and nothing enters the gantry unless the player has
  opened it (machines query and wait). Looking at a control, the player should see
  the machinery it operates. The manual's gold glow marks only small on-rig
  controls (pins, latches, handles, the foot support, the leg clamps switch). Panel
  buttons, consoles and the transfer stick never glow, and a control's glow rests
  while E holds it. E reports a refusal only for an action its prompt offered.
- **Player language:** the component is **Hip assembly** (lowercase in prose); `pelvis` remains its internal ID. A bay is a crane destination (Heavy Module Bay, Limb Bay, Foot Bay, Final Assembly Bay, Parking bay). Every holder except the gantry is a rig. The gantry is the only named machine. Crane lines are crane cables; the ends are magnetic connectors. Internal ids stay as they are.
- **The user owns playtesting** of walking, visibility, reach and connection access.
  Automated checks cover content, equipment movement, support ownership and
  interlocks. Don't run automated walked acceptance, reach/visibility sweeps or
  rendered review unless the user asks for them. Runtime reach and obstruction
  rules stay active; a pending playtest is no reason to allow remote fastening.
- **Report evidence by kind.** Keep mechanical checks, inspected presentation and
  player responses separate. A test pass or elapsed time never counts as acceptance.
  At a human checkpoint, finish the coherent work, stop, present it and wait for
  explicit go-ahead.
- **One workshop.** Don't add launch profiles or separate scenarios. Development
  and tests reach later progress through `--stage` / `boot_workshop(stage)`; players
  also through the stage picker.
- **Saves are snapshots at rest.** A normal launch saves each set component; a
  machine's `capture()`/`apply()` must round-trip its at-rest state, including its
  supported load. No migrations or serialized mid-motion state. Keep shared
  schema checks; rope attachment is the narrow exception requiring station,
  line-length and player/leaf consistency checks before any live restore. Do not
  expand that safeguard into a wider per-machine validation framework.
  `--stage=<name>` gives supplied progress and is not playtest evidence. It never
  loads the save, but Save overwrites the slot with the stage plus the player's
  progress (user decision, 2026-10-25); closing the window saves only after a build
  change since the stage, and Restart re-runs the stage without deleting the save.
- **New sections are data.** Add them on the shared staged receiver and the
  `game.zones` occupancy register. Don't add bespoke receiver controllers,
  pairwise machine checks or new crane-contract flags.
- **Check the full rigging envelope first.** Before expanding a delivery, compare
  source geometry, parked equipment, adapters, the spreader and every cable
  against the measured route. Record a real design discrepancy before changing a
  selected route.
- **Process.** Use one fresh session and one commit per task. Before work that adds
  part icons, ask the user to run `./play.command --headless --editor --import --quit`
  (no sandbox escalation). Regression runner:
  `python3 game/workshop/tools/run_regressions.py` (or `--only <cases>`).
  Expensive `run_diagnostics.py --only <cases>` runs require an explicit user request.
  Do not run every diagnostic or use diagnostics as automatic fallback.
- **Where answers go.** Put decisions in the existing component documents and the
  shared plan. Keep temporary evidence outside the design-document tree.
- **Preserve:** the robot workshop's scale, supported handling and local
  correction. Reversing is for correcting mistakes; full teardown is outside
  acceptance. Keep the head-on-neck sequence.
- **Riding is shared.** Anything the player stands on carries them and the load in
  their hands as it moves (`EquipmentRegistry.physics`). Equipment treats its rider
  and hand load as part of its moving envelope (`WorkshopEquipment.passengers()`),
  not as obstacles. Stable loose components resting on declared moving decks
  also ride, retaining loose ownership; their full envelopes still stop for real
  obstacles. Shelf-owned cargo stays separate. Don't add per-platform rider code.
- **Handling rules kept from the leg-bay trials:** the lift shelf holds two one-hand
  parts or one two-hand part, on the side opposite the hip working corner. Keep
  the accepted boarding and hip approach clear. Source and receiver support stay
  distinct from fastening, and decorative cables can't stand in for a supported
  transfer. Fitted retention blocks Return, and the holder stays engaged until a
  complete ring is secured. Don't reintroduce the external capture/stabilizer
  command rejected in the layout-trial correction.

## Deferred: needs a decision

- Pause-menu playtest checkpoints. Saving itself is implemented; the original
  checkpoint list is in the plan's
  [Saves and checkpoints](../robot-workshop-plan.md#saves-and-checkpoints).
- The chest's 60° bare-frame service tilt. It only matters once chest preparation
  is built; the prepared chest stays upright.
- Obsolete top-level layout keys (the single-task `crane` fields and `rail` values
  that predate the crane task list).
- Migrating the core, backpack and shoulder receivers onto the generic staged receiver.
- The arm's lower 1.13 m pre-seat approach, which clears a fixed front drive clevis.
  The user was offered this or later bracket installation. The lower approach is
  the current implementation choice, not an explicit user approval.
- Eventual whole-robot lowering (the raised workshop pose is the planning baseline).
- The partial reverse/fork-return investigation is
  [archived](leg-workshop-m3-plan.md#deferred-reverse-investigation). It is
  not required work.
- A later PDA could reduce console walks; how it is acquired and unlocked is open.
- Out of scope for now: detailed component internals, finished art, loose-chain
  physics, detailed Blender leg assets, powered mechanisms, armor, more robot
  branches and AR.

## Human checkpoints

| Checkpoint | Status |
| --- | --- |
| Leg-bay layout and scale | Corrected layout accepted 2026-10-23. Trial retired; its geometry lives on in the hangar. |
| Leg-bay equipment interactions | Accepted 2026-10-23; the trials were removed in the 2026-10-25 consolidation. |
| Original leg-to-robot journey | Forward-verified; the user called it “largely satisfying”, 2026-10-24. Replaced in place by the robot workshop. [Archived plan and evidence](leg-workshop-m3-plan.md). |
| Robot workshop (foot build + structure) | Implemented and mechanically verified; **awaiting the user's playtest**, starting with the two foot rows of the [checklist](../robot-workshop-playtest-checklist.md). |
| Expanded workshop acceptance | Not started. Needs the earlier checkpoints and explicit acceptance. |

## Documents: what to read when

Read only what the task needs. Specific sections are linked from the rules above.

| Document | Read it when |
| --- | --- |
| [robot-workshop-playtest-checklist.md](../robot-workshop-playtest-checklist.md) | Playtesting, or recording findings |
| [manual-plan.md](../manual-plan.md) | Changing manual steps, the current-step panel or the manual view |
| [robot-workshop-plan.md](../robot-workshop-plan.md) | Changing the robot workshop's stages, equipment or verification scope |
| [final-assembly-plan.md](../final-assembly-plan.md) and [layout](../final-assembly-layout.svg) | You need coordinates, routes, equipment dimensions or the assembly order |
| [gantry-v2/README.md](../gantry-v2/README.md) | Reviewing the gantry v2 design and its superseded C6 study |
| Component documents (`design/torso/`, `design/arms/`, `design/head.md`, `design/legs/`) | You need mounting interfaces. Each one's “Robot workshop … — 2026-10-24” section records what was built |
| [leg-prototype-interface.md](../leg-prototype-interface.md) | Touching structural-leg parts, ownership or manual dependencies |
| [foot-prototype-plan.md](../foot-prototype-plan.md) | Changing the shared assembly architecture, or doing a requested rendered review |
| [pitch-interface-repair.md](../pitch-interface-repair.md) | Touching the pitch actuator |
| [Workshop README](../../../game/workshop/README.md) | Launch commands, controls and the test runner |
| [history/]() | Archives only. Open a file there only when a current document links to it |

Contents of `history/`: the [wide-workshop handoff tasks 01–10](m3-wide-handoff/README.md),
[wide-workshop evidence and ledger](m3-wide-evidence-20261024.md), the
[original leg-journey plan](leg-workshop-m3-plan.md), the
[structural-leg milestone](leg-milestone.md),
[layout and equipment trial handoffs](leg-workshop-m1-m2-handoffs.md), the
[removed save design](save-resume.md), and the state snapshots from
[2026-10-23](workshop-pre-consolidation-state-20261023.md),
[2026-10-24](workshop-state-20261024.md) and
[2026-10-25](workshop-state-20261025.md).
