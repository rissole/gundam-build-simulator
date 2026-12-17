# Playtest checklist archive — 2026-12-18

Sections moved verbatim out of [the playtest checklist](../robot-workshop-playtest-checklist.md) on 2026-12-18
because every item is ticked, the section has no open items, or the checklist records the section
as superseded (the [recheck sweep of 2026-10-31](../robot-workshop-playtest-checklist.md#recheck-sweep-passed--2026-10-31)
passed the focused left-leg recheck, gantry v2 rope access, boarding ramp and platform flicker, free driving,
left-leg docking smoothness and the coplanar repair, and superseded their open-ended detail items).
Unticked boxes below are therefore historical, not outstanding. Nothing was ticked or edited.


## Manual regresses after core rig delivery — 2026-10-31

**Player report:** after lowering the core onto the heavy module rig and
detaching the magnetic connectors, the current step jumps back to objective 2
(crane pickup) as if the trip had not started. The player sees this as a
systemic problem with manual progression.

**Source diagnosis:** on "Bring the core to the heavy module rig", the detach, up
and go:park objectives carry `requires_state` for crane task `core` (the next
trip, to the chest) instead of `core_store`. That guard can never pass during this
trip. Detaching also breaks the earlier prefixes (they expect connectors attached),
so `evaluate()` falls back to the last prefix that still matches: the untouched rig
inserts. Cause: `author_core.py` shared one `park` objective list between this page and
"Retain and connect the core", and `bind()` wrote the later page's guards into it.

**Repaired; player approved 2026-10-31:** each page builds its own park objectives;
authoring rejects reused objective dicts; load validation rejects a crane guard
outside the page's crane scope; the new routine `manual_walk_test` walks every
action step forwards (fails on the old data with "current is 2", as reported).
All 54 routine cases pass (59.1 s). User declined a runtime hold-progress safety
net for now so this class of bug stays visible. Recheck: lower the core on the
heavy module rig, detach both connectors; the step should advance to raising.
Player approved the repair.


## Jumping on the elevators — 2026-10-30

- Player request: “you simply must be able to jump while on the elevators, my
  players need to stim!”
- **Player verified (2026-10-30):** “good job, verified.”
- Diagnosis: Space already jumped (~0.97 m), but the rider check reached only
  0.6 m above a deck. Near each apex the left/right lift lost its rider, saw the
  player in its shaft and held with “Step back out of the lift doorway.” A probe
  of repeated jumps on a 4 s onboard ride covered 1.16 m instead of 3 m.
- Fix: the shared rider check now reaches 1.05 m, a full jump plus margin. It applies to every carrier:
  lifts, the scissor platform and gantry decks. A lift also reserves the jumping
  rider's current height above the deck in its overhead sweep, so it waits
  rather than carry an airborne head into a solid (relevant for fast calls).
- Evidence: real-workshop probe (both lifts; onboard up/down and calls) shows
  no holds and on-time arrivals while jumping repeatedly. `access_lift_test`
  gains two checks; each fails on the old code. Eight affected routine suites
  pass (740 checks). No rendered review.
- [x] Spam-jump on both lifts riding up, down and on a landing call: the car
  never pauses or shows a waiting message, and landings feel natural.
- [x] Jumping near the top stop under the crane bridge: any brief hold reads
  sensibly, or say if it should behave differently. Player: “it's fine” — keep
  the brief hold and the existing waiting message.


## Free-drive mobile platform — 2026-10-28

**Player decision:** “Can we make the moveable platform free drive? It should
nudge stuff out of the way.” Clarification: **WASD at onboard control**. This
supersedes the platform's fixed destination routes and the earlier no-pushing /
route-lane marking obligation for this machine's ground motion only.

**Player feedback and refinements:** the first implementation's fixed deck axes
were unintuitive (having to hold A to go toward the view); “but you cant turn”.
The user requested slight acceleration/deceleration, explicitly chose **A/D
steers; W/S drives; mouse looks freely**, requested a non-square platform with a
clear front, and supplied a wheeled scissor-lift reference. The initial three
button proposal (held Up/Down plus Drive, no Stop) was superseded by their final
choice: **one big red button with tooltip Operate**, then WASD plus held
Space/Ctrl like rappelling. No positive acceptance of the implemented version
has been supplied.

**Implemented:** 1.6 × 3.6 m wheeled chassis, tapered/lit nose, 1.2 × 2.2 m railed
deck, two scissor stages and rear ramp. Entering Operate faces forward; W/S
drives and A/D turns, including in place. Mouse look stays independent. Ground
speed ramps to 0.8 m/s in ~0.33 s, brakes in ~0.2 s; steering has short ramps too.
Held Space/Ctrl moves the deck between 0.45 and 2.40 m and stops on release.
There are no separate Up/Down/Stop buttons, fixed height stops or destination
routes. Height input brakes travel; driving and steering remain available when
the deck is raised.
E/Q leaves, Escape pauses and focus loss releases operation immediately.

**Player correction (2026-10-28):** remove the physical status screen and let the
lift drive while raised. Implemented: the deck display is gone, and W/S driving
and A/D turning work at any selected height. Raised travel checks the chassis,
scissor arms, deck, rider, held load and loose deck cargo through its full sweep.
The existing red-button tooltip and operating hint remain. Player recheck pending.

**Player follow-up:** the bottom ramp flickers/clips; a player who jumps off a
raised lift needs to call it down. Geometry inspection found a hidden underside
drawn flush with the floor and a front face sharing the chassis plane. Removed
those visual triangles, keeping the full convex walking collider. A low
rear-right **CALL ↓** post moves with the chassis and starts a guarded descent
from any raised height. The call waits for a blocker and resumes after clearance.
Four focused routine suites pass (199 checks), including the ramp triangle audit,
retained ramp collision, call access/arrival, pause and blocked descent. These
are mechanical checks; rendered flicker and player reach/feel need recheck.

**Player recheck, same day:** CALL feels too slow compared with the elevators;
the ramp has missing/open faces and still looks bad. The earlier face-removal fix
was rejected. A closed thin steel plate now encloses the ramp, with yellow edges
and treads. Its full walking collider is retained. CALL descends with the same
0.9-second ease-out as the landing lifts; its timer pauses when blocked. Three
routine suites pass (170 checks). Real-renderer rear and oblique views before
and after were inspected. The final views show a continuous slope and closed
sides without a broad coplanar floor face. The local capture report is
`game/workshop/verification/equipment-ui-ramp-final-641098/captures.json`
(`inputs_unchanged=true`). This is inspected presentation, not player acceptance
or a moving-frame flicker check.

Movement and turning nudge small loose piles (up to 16 bodies) only after
every body's swept path is clear. Pinned/fixed/held/mounted/supported blockers
stop the whole step without partial nudges. Shared rider/cargo support carries
translation and rotation; rope interlocks stay active. Height sweeps include the
scissor bars. The parking berth tests the actual rotated footprint, allowing
0.25 m clearance on each side, rather than requiring an exact centre/yaw.

**Mechanical evidence:** 358 passing checks: `mobile_platform_test` (38),
`equipment_motion_test` (85), `gantry_layout_test` (171), `workshop_smoke_test`
(31) and `save_roundtrip_test` (33). The last five-case run took 19.424 s and
exposed an exact floating-point comparison in the new JSON-height assertion;
using approximate comparison passes the platform follow-up in 4.060 s. Other
four cases passed on the same production code. Local logs:
`game/workshop/verification/regressions-20261028T073131.852281Z/` and
`regressions-20261028T073406.330752Z/`. Authoring audit and generated-layout byte
equality pass. Checks cover platform input/geometry/motion, shared cargo, gantry
parking clearance, startup and save/reload. Snapshots use
version 3 for arbitrary position, heading and height; older workshop saves are
invalid under the existing no-migration policy. No recipes, part allocation,
manual objectives or mounted interfaces changed. The rendered UI helper was
updated but not run. No inspected presentation or player acceptance is claimed.

**Correction checks:** `mobile_platform_test` (42), `equipment_motion_test` (85),
`workshop_smoke_test` (31) and `save_roundtrip_test` (33) pass: 191 mechanical
checks in 16.681 s. The platform fixture covers raised travel/turning and a
fixed blocker at raised deck height. Rendered presentation and player feel still
await recheck.

**Player recheck:**

- [ ] Longer scissor lift reads clearly: front, rear boarding ramp, red Operate button.
- [ ] W/S driving, A/D turning, free mouse look and entry facing feel natural.
- [ ] Slight acceleration/braking feels responsive; steering/turning in place is useful.
- [ ] Space/Ctrl reaches comfortable work heights and stops when released.
- [ ] Drive and steer while raised; check clearance, stability and rider feel.
- [ ] The red Operate button is understandable without a status screen.
- [ ] Nudge loose pieces/a small pile while driving and turning; judge gentleness.
- [ ] A pinned pile or fixed obstacle stops it; reversing/steering away is clear.
- [ ] Rider, held component and loose deck cargo follow turns without drift.
- [ ] Return inside the parking mark; rig interlock clears without fiddly alignment.
- [ ] Pause/focus loss/exit stops immediately; a new save restores position, heading and height.
- [ ] The rear ramp no longer flickers against the floor/chassis; boarding stays smooth.
- [ ] Jump off at a raised work position and find **CALL ↓** beside the chassis.
- [ ] Calling lowers to boarding height; a person or object beneath holds the deck until clear.


## Left-leg docking renderer errors — 2026-10-27

**Player report:** many `BUG, indexing did not unpair geometries from light.`
errors while docking the left leg, accompanied by substantial lag. The captured
Godot 4.7.2 Metal/Forward+ gameplay log contained 30 occurrences. Earlier positive
leg-performance feedback remains a constraint; it does not dismiss this report.

**Repair:** assembly batching changed live source meshes' render layers to zero,
triggering [Godot issue #121989](https://github.com/godotengine/godot/issues/121989).
The workaround withdraws each affected render instance before changing its mask
and immediately restores its visibility. Node visibility, child outlines, original
meshes and component identities are preserved. Docking/undocking now retains
local render batches and outstanding CPU work across reparenting; it no longer
waits for compilation and discards batches on every tree exit. Final destruction
still joins outstanding work and restores surviving source meshes.

**Evidence:** five focused routine suites pass, 116 checks in 9.697 s, covering
render lifecycle, outlines, nested assemblies, rail endpoints and startup.
`game/workshop/verification/regressions-20261027T111610.647045Z/results.json`.
A separate tiny renderer reproduction on Godot 4.7.2 / Metal / Apple M2 produced
two light-unpair errors with the old mask change and zero errors with the helper.
Script and both logs: `game/workshop/verification/light-unpair-repro/`.
This was an isolated renderer experiment, not a visual review or a full gameplay
performance measurement. No expensive diagnostic suites ran.

- [ ] Restart the game to load the fix, dock and release the left leg, and confirm
  the errors and hitch are gone. Full-scene smoothness still needs this recheck.


## Gantry v2 rope access — 2026-10-27

**Merge into main approved by the user (2026-10-27); detailed rope-access checks remain open.** The prototype replaces
11.2/14/16.4 decks with 20.6 rope access, relocates both lifts and preserves the
8.4 hip working geometry and low hip frame. Rope work, physical upper-leaf controls,
manual cues and crane routes are integrated. [Implementation and mechanical evidence](../gantry-v2/overhead-access.md).
No rendered inspection or player acceptance is claimed by the fixture tests.

Keep the accepted finish ("looks great"), gap/mirror repairs ("the gantry changes
are good"), leg-delivery performance and physical assembly challenge. Passing
mechanical tests do not approve the relocated paths or the new rope experience.

**Player finding — walkway posts and floating lights (2026-10-27).** A tall pole
obstructs the route from the workshop-side elevator. Remove that through-post
and make the elevator shaft support that corner; move the opposite post to the
far outer corner. Replace the floating lights between walkways with strips
under the upper walkways. Implemented directly on `gantry-v2`: under-deck shaft
brackets, relocated opposite column, flush hinge bearings and deck-mounted
lighting that follows the leaves. Six selected routine cases pass in 10.803 s;
[geometry and evidence](../gantry-v2/overhead-access.md#walkway-support-and-lighting-correction--2026-10-27).
The player responded "Really great!" to this correction; specific rechecks and
the broader rope-access journey remain open.

**Follow-up — plain decks and an upper loop (2026-10-27).** The player still sees
the old pole-shaped cap and four rectangular fillers at the walkway hinge. They
asked to remove that geometry, remove floating rappel instructions because hover
tooltips suffice, and connect the upper walkways into a square perimeter (an
elevator gap is acceptable). Implemented plain landing/leaf plates at both
levels, tooltip-only station labels, and fixed upper side runs with a short
bypass in front of the rear elevator. The existing front leaves still open for
the crane. The new lighting continues beneath the added decks. Six selected
routine cases pass in 12.308 s; player rechecks remain open.
[Layout and mechanical evidence](../gantry-v2/overhead-access.md#upper-perimeter-and-deck-cleanup--2026-10-27).

**Player response — "Near perfect" (2026-10-27).** Preserve the upper loop and
plain decks. The player reports flashing/clipping at walkway corners, especially
the upper workshop-side elevator, and requests Q to unclip, removal of the
temporary duplicate clip-in message, and quick held ascent/descent acceleration
with slow taps. Removed the two overlapping rear landing-extension plates,
implemented Q unclip while attached (normal set-down otherwise), kept permanent
rope status without a success toast, and added a 0.6→4.5 m/s ramp over about
0.6 seconds. Five selected routine cases pass in 7.938 s.
[Diagnosis and mechanical evidence](../gantry-v2/overhead-access.md#corner-flashing-and-rope-control-follow-up--2026-10-27).

- [ ] Walk over the corners, particularly the workshop-side elevator at both
  heights, and confirm the floor no longer flashes.
- [ ] Clip at a station and a hanging end: only the permanent rope status should
  appear on success. Check that failed operations still explain the problem.
- [ ] Q unclips on a floor without dropping a carried part; G operates the
  pull-in lanyard. Once unclipped, Q still sets down carried parts.
- [ ] Tap Space/Ctrl for small height adjustments, hold for fast travel, reverse
  direction and release. Confirm the ramp and instant stop feel controllable
  near decks, booms and connections.

- [ ] Inspect both hinge landings: plain deck sections, no old pole cap or four
  isolated filler blocks, and a narrow seam into the long leaf.
- [ ] Walk the upper circuit with the front leaves closed, including the turn
  around the rear elevator with its car downstairs. Check joins, guard edges and
  carrying space. With the leaves open, use the fixed route via the rear.
- [ ] Confirm rappel stations have no floating instructions and their existing
  hover tooltips still make clipping and recall clear.

- [ ] Exit the workshop-side elevator at both heights and pass the former pole
  position. Check the opposite corner and that neither support obstructs walking.
- [ ] Inspect the shaft-supported corner and relocated opposite column. Check
  the under-deck strips with the upper leaves closed and open: attached fixtures,
  useful light and no floating remnants between the former levels.
- [ ] Ride both lifts with shelf cargo: east exits at 8.4, then left east/right
  west exits at 20.6. Check calls, labels, doorway nudge, turning space and the
  sliding guide support near the top.
- [ ] Walk the retained 8.4 fingers, outer walks, new fixed hip links and rear
  hip decks. Confirm the left landing joins its outer walk and the offset right
  link reads clearly; recheck the unchanged hip work openings and jaw access.
- [ ] Inspect the 20.6 leaf aprons and rear walkway landing, guard edges, mast/tie
  supports, booms and accepted finish. Level signs should read HIP / ROPE ACCESS.
- [ ] Check clipping, protected gates, recall and the leaf
  interlock, especially adjacent front stations with overlapping openings.
  Confirm the jamb-supported davits allow the intended hang/return movement.
- [ ] Play the front deliveries and restore the leaves
  while the crane holds the part. Head/crown access and both rappel sides need
  real player feedback; automated geometry is not connection-access approval.

- [ ] Use the UPPER GANTRY panel on the 20.6 m landing beside the left lift
  (the ground bank was removed on 2026-10-28). Aim and press E for OPEN/CLOSE; confirm the panel stays
  clear through the swing. A stopped crane in the crossing holds Close, but a
  crane over the robot permits it. Manual glow leads to Close, then a rope station.

- [ ] Find a station from the tracked manual's control glow. Read **Clip in** and
  **Recall rope** at the gate/reel; E works at normal reach. Unclipped gates block
  passage and only the attached station's gate opens.
- [ ] Step off the front leaf and rear walkway without a fall. Check the rear
  boom's top traverse, return boarding, and the small outward clearance adjustment
  as the capsule passes a front deck edge. Height locks on release; Space rises,
  Ctrl lowers, mouselook remains free, and WASD slack feels useful without swing.
- [ ] G clips a visible nearby robot surface, draws to working distance, and G
  releases toward plumb. Check that collisions feel like resting against the robot.
- [ ] Use normal E/placement and existing hand carrying for hip lifting eyes,
  waist, core, shoulders, pauldrons and head/crown connections. Do not treat the
  automated collision fixture as proof of reach, visibility or connection access.
- [ ] Descend to an 8.4 m deck and ground, unclip with Q, and clip the hanging end
  with E for another ascent. Return to the upper walkway and unclip there.
- [ ] Request leaf motion with a front rope occupied and then free/deployed.
  Read the named recall reason; return through the still-open occupied gate,
  unclip and recall the line. The waiting trip resumes. Rear ropes do not block
  the front leaves. A grounded clipped platform rider must unclip before travel.
- [ ] Save/reload while hanging and pulled in; confirm position, view, locked
  height, line length and lanyard state. Check the HUD line alongside carry/manual UI.
- [ ] Inspect station/gate presentation and crane/rope
  coexistence in the actual layout. Backpack hinge access is still unresolved;
  this work does not choose a solution for that challenge.

**Open choices retained:** backpack hinge access remains the deliberately open
challenge; lowering and final exit are undesigned. Pull-in lanyards remain
accepted as a mechanic. No change here grants acceptance to the wider journey.

## Left leg completed — 2026-10-26

**Player evidence:** the user completed construction of the left leg. Finding
ways to access connections and fit screws was challenging “in a somewhat good
way”. Preserve that physical assembly challenge. This is partial workshop
playtest evidence, not acceptance of the entire robot journey.

The user first requested discrete task plans and subsequently authorized their
implementation. All nine are now integrated; see the
[task index and current mechanical evidence](left-leg-feedback-20261026.md#implementation-evidence--2026-10-26).
No rendered review or new player acceptance has been supplied.

| Finding | Scope / implementation | Status |
| --- | --- | --- |
| Supports instantly appear after some completed steps, breaking immersion; engaging them should precede transport. | 01 — Explicit braces: replaced milestone-triggered appearances with persistent attached braces, local engagement and manual/interlock state. | Implemented attached sliders and local handles; player recheck pending |
| “Connection retention” in the crane console is unexplained and appears irrelevant. | 02 — Crane wording: the underlying hardware prevents premature crane release. Remove the redundant count and keep actionable blocked-command feedback. | Implemented; release/lift interlocks retained; player recheck pending |
| LG-W24 seems functionally identical to W24; avoid build-specific duplicates and always check existing stock. | 03 — Standard hardware: compared actual interfaces, corrected prototype discrepancies and pooled proven interchangeable W-24, W-12 and H-12050 copies. | Measured and merged W-24/W-12/H-12050; player recheck pending |
| PV-120 pickup seems to require aiming in its empty gap; PV-200 has the same problem. | 04 — Pickup surfaces: use visible part surfaces and faithful shapes for shared pickup targeting. | Implemented; player recheck pending |
| PV-120 cannot be secured to the lift shelf; the same applies to PV-200. | 05 — Shelf cargo: measure fit and author supported stow orientations with correct capacity and transfer checks. | Implemented; player recheck pending |
| Workaround: drop a part on the lift, press Up, then pick it up to clear the obstruction. Initial suggestion was that the lift knock the part off. | 07 — Deck cargo: carry genuinely resting loose cargo through shared deck motion and include it in the moving envelope. | Implemented “Carry deck parts; stop for obstructions”; knock-aside superseded; player recheck pending |
| Carried parts can catch on the world and be lost; excessive separation should return them to the hands. | 06 — Carry recovery: retain ownership and recover to a clear hand pose, with a bounded fallback if the intended pose is obstructed. | Implemented bounded recovery; original loss not replayed; player recheck pending |
| At least the first cylinder lock-pin step needs “After fitting both end pins, aim at the small gold handle near the cylinder’s lower end”; even the game's author could not find it. A glow may help. | 08 — Manual control guidance: verify the note against the actual handle and use a shared current-objective glow for this entire class of control task. | Implemented glow across machine classes; actual handle is at midpoint. The handle-location note was later removed at the user's request (glow carries it); player recheck pending |
| Line of sight feels too strict; sometimes not even a yellow highlight appears and the reason is unclear. | 09 — Connection discovery: improve discovery, bounded surface tolerance and blocked-action explanations while retaining physical placement checks. | Implemented shared discovery/feedback; exact original targets unknown; player recheck pending |

**Detail-pass constraint:** substantial model, part and step detail remains.
The shared handling/guidance repairs are implemented;
preserve obligations for credible brace stow geometry, shelf support, pickup
surfaces, control placement, connection access and catalogue reuse in subsequent
component detailing. Current tests or these task plans do not approve unfinished
presentation. Record positive and negative recheck findings here after each fix.

**Control cue follow-up (2026-10-26):** the user asked for the familiar game
highlight that oscillates from bright to dim. Rejected so far: an additive
full-surface glow (0.35–5× energy; reverted) and a thick pulsing/blooming outline
("looks terrible close and far"). Current version: an alpha-blended gold tint
over the control's own faces pulses smoothly from 12% to 55% on a 1.4-second
cycle, with a fresnel rim so the silhouette reads, plus the original steady
1.25 px gold outline so small parts stay visible at range. Cue range is 10 m
(was 5 m). The pickup/obstruction contour is unchanged. Eligibility, occlusion,
clearing and pickup priority are unchanged. Look up close and far awaits player
recheck; no rendered review requested. Guidance, outline, manual-panel and
startup routines pass (108 checks, 9.457 s; headless, so the shader isn't
compiled there). At the user's request, the generated "Nearby available controls
… glow gold" sentence and the pelvis waist-pin note ("The pins stop the waist
twisting or tilting…", including its pin locations) were removed; other authored
notes remain. Similar notes were also removed: the hip-cylinder note now keeps
only "Keep the leg rig docked and engaged." (handle location and E prompt removed),
and "The leg rig only lets go once all three cylinder lock pins are in." is gone.
Warnings and fitting hints (orientation, insertion side, hardware size) remain. The crane console no longer glows
(crane moves, backpack and shoulder console commands): the user wants the cue
only on small on-rig controls such as pins, and liked it on the crane magnetic
connectors. Rig panel buttons (leg/foot rig NEXT/BACK/BUILD/PARK,
core guide, heavy module rig UP/DOWN and INSERT) no longer glow either: "rig
controls don't get a glow". Glow remains on pins, captive bolts, latches, gantry
jaws, brace handles, receiver handles and crane magnetic connectors.

### Focused left-leg recheck

- [ ] Notice stowed braces on source members, engage both local handles when prompted, transport/dock the leg, and confirm braces remain after rig release.
- [ ] Attempt early crane release, finish the named connection, and release; confirm the new refusal explains what to do.
- [ ] Use standard washer/screw stacks across compatible foot, leg and hip slots.
- [ ] Aim at PV-120/PV-200 material after dropping/rotating; verify gaps and nearby parts do not steal pickup.
- [ ] Store each bulky part, ride either lift, retrieve and fit it; assess the shelf support/clamp appearance.
- [ ] Snag a held part, walk clear and recover it; deliberately drop and re-collect it.
- [ ] Drop cargo on a deck, ride, pick up/drop during travel, and verify a genuine obstacle still pauses/resumes movement.
- [ ] Find a cylinder lock and another machine control from the current-step note/glow, including with the manual hidden.
- [ ] Fasten from imperfect plausible angles; preserve the enjoyable access challenge and record exact targets/positions for confusing failures.


## Leg docking lag — 2026-10-26

- Player reports rail travel and lane changes are now fast, but lag remains
  the first time the gantry opens and during the leg's final ascent into the
  hip assembly. User asked for a systemic fix: the gantry will be rebuilt and
  more moving equipment added.
- Measured (user-authorised, headless CPU only, scratch driver pressing Next
  through live 60 Hz physics from `--stage=left_leg_dock`, per-machine timing):
  - Both stalls were `workshop_access.request_mode()` sweeping the platforms'
    whole travel before moving: 1,006 poses × 54 shapes, ~360–380 ms. It runs
    when travel starts (gantry opens) and again at dock arrival.
  - Turn upright and dock rise: the rail's sampled sweep cost 13.7 ms and
    15.6 ms per tick (169 leg shapes + 30 rig shapes, 8–11 poses, overlap + cast).
- Changes:
  - **User decision:** the gantry's access platforms clip through loose parts
    and players; they no longer sweep for clearance (request or per tick). A
    rider still moves with a deck.
  - Shared `MotionSweep.sweep` bounds each shape over its whole sweep and
    queries once; shapes in clear space skip detailed queries. Reported
    contacts are unchanged. Every sweeping machine benefits without opting in.
  - The loaded leg's dock rise is a straight lift, so its load uses the
    linear path; the telescoping rig stays sampled.
- After (same driver, left and right legs): travel press 384 → 8 ms; arrival
  stall gone; rail tick p50 upright 6.2 ms, dock rise 4.4 ms; travel 2.6 ms.
  The dock-arrival frame remains ~25–36 ms (install, mount, collision rebuild).
  Isolated one-off spikes moved between runs (OS noise). No rendered frame
  timing, windowed run or FPS measurement; rendering cost is not included.
- Routine regressions: 45 cases pass (47.7 s). `wide_access_test` was updated
  for clipping platforms but is a diagnostic and was not run; nor was
  `indexed_leg_rail_test`.
- Observed while measuring, unchanged: lowering a **loaded** leg back out of
  the dock holds on the closed rear deck floor, because Return does not reopen
  the platforms. Players release the rig instead; unclear if reachable.
- **Deferred (user, 2026-10-26: "lets ignore the shoving for now") — machines
  shoving loose parts.** User likes the idea.
  Tradeoffs presented: machines are teleported static bodies today, so true
  shoving needs kinematic bodies with velocity (one shared posing change);
  pinch points against structure/build eject or bury parts; parts can be lost
  in unreachable places (needs a return-home rule); the player is not pushed by
  physics (keep a hold); fitted assemblies should still make machines wait. It
  reverses the 2026-10-25 "pointed at, never pushed" choice and would drop the
  lane-marking condition. Suggested hybrid: push loose parts, hold for player
  and assemblies, skip checks against fixed structure. Not started; the
  2026-10-25 "pointed at, never pushed" rule stays in force.
- **Player acceptance (2026-10-26):** "performance looked good"; the user
  accepted the docking performance fix. No FPS figure was supplied.
- [x] Gantry opening and the final ascent stay smooth in normal play.
- [x] Platforms clipping through parts/players looks acceptable (user, 2026-10-26:
  "gantry parts clipping is fine").


## Progress video feedback — 2026-10-25

- User rejected the foot-rotation film ("it's bad") and requested its deletion
  and a replacement. No specific framing or pacing reason was given. The foot
  preset and its generated captures were removed; earlier mechanical checks did
  not establish that the film was appealing.
- Replacement: final head-crown installation followed by a pullback revealing
  the assembled robot. On 2026-10-25 the user approved the progress films as
  specified in the workshop README: the crown, pelvis and leg edits. That is
  approval of those shot recipes, not a separate notes pass on saved frames and
  not gameplay approval.
- The refreshed local clips and the historical `cebf6b7` before/after leg
  comparison were deleted with the rest of `game/workshop/verification`. They are
  not retained evidence. Re-record from the README when a new copy is needed.


## Coplanar flicker regression — 2026-10-28

- Player reports coplanar faces cause distracting flicker and requests a fast
  regression. Synthetic-only coverage was explicitly rejected as insufficient.
- Added routine coverage of 648 actual dressed blockout/lift/mobile-platform
  meshes at parked and open/raised poses. Latest setup and scans: 1.297 seconds;
  focused runner including startup and detector fixtures: 5.155 seconds.
- Automated result: detector's 31 checks and real-asset duplicate injection pass;
  content gate fails on 113 parked / 111 open-raised overlapping mesh pairs.
  Named triangles and paths are recorded in
  `game/workshop/verification/workshop-surfaces.json`. No allowlist was added.
- Open: repair reported overlaps and recheck flicker in play. Robot geometry,
  hangar dressing, other equipment constructors, internal same-node overlaps and
  intermediate motion remain outside this test's scope. No rendered review ran.

- Repair in progress: cassette ties/clamps, rope davit/boom arms and duplicate
  posts now use non-overlapping visible geometry; lift shoe and platform rail/
  parking joints were adjusted while preserving collisions. The actual-scene
  scan reports 34 parked and 36 open/raised pairs (652 meshes, 1.017 seconds);
  cassette and rope arm assertions pass in both poses. Remaining findings include
  support girders, guard connections and lift carriages. Gantry layout and
  dressing and access-lift checks pass, though the runner reported changed input
  hashes during that run. A subsequent stable run passed all 52 mobile-platform
  checks and confirmed the remaining surface findings. No rendered review or
  player recheck has been performed.

- Repair completed for the checked poses: the fixture now finds zero pairs in
  both, including the gantry girders, guards and lift carriage joints. Visible
  geometry was trimmed or recessed at the joins; collision boxes are unchanged.
  Focused scan: 652 meshes, 0.982 seconds. All 53 routine cases pass in 54.358
  seconds with unchanged inputs. No rendered review was requested; player
  recheck of flicker remains open. Exclusions listed above remain unverified.
