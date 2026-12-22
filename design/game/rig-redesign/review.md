# Rig and platform redesign: reconciliation review

2026-12-23. Fresh reviewer. Research only; the repo is unchanged. Inputs: the language,
controls and visual audits, the four designs, tonight's pilot branch (worktree
`.claude/worktrees/agent-a09d463ca8bb10879`, commit `dcc0523`) and the game code on `main`.

## 1. Top issues

1. **The pilot's foot rig breaks the user's first rule.** Tonight's branch gives the
   foot rig one "Foot rig lever" that runs lift, travel, turn and seat. At T05 the
   same lever withdraws, lowers and drives home. That is today's Next on a lever. It
   also leaves wrong text live: "Press Next on the foot rig first." (twice in the leg
   rig) and "Stop the foot rig first." both name controls that are gone. **Fix the
   strings on the branch now, and build the 3-lever foot rig straight after the pilot**
   (decision B1), before the user plays it.
2. **The walkways have no agreed look.** Rails: yellow (platforms) or ochre (leg
   design, and the leg hero image). Deck frame: slate or yellow. Leaf nosing: black or
   yellow. Stairs: 32° or 41°. The leg hero also shows the galleries on fixed floor
   posts, but they ride the table on two rams. **One rule, decided before the platform
   kit is built** (D1, D2). Regenerate the walkway image before the page.
3. **The shared structure has no owner.** Every look estimate rebuilds its own
   sections, base plates, gussets, bolts, hoses and support-chain data, and the
   walkways and stairs are costed twice (leg and hip looks, and the platform kit).
   **Add one structure-kit session. The platform kit builds every deck, and the rigs
   only supply data.** That removes about 1.2 sessions of walkway and stair work counted twice, and keeps three rigs from building three styles of the same parts.
4. **Ten taps have no design.** Nobody converts the 6 hip cylinder lock pins at the
   gantry or the 4 gantry hook handles. The lock pins can simply go: in the hip build
   design (M6) the jig's index pin is the lock (−6 presses).
5. **Presses rise from 118 to 129 as written.** The rises that earn their keep are
   the foot clamp lift (+3), the jig clamp (+2) and the foot rig (+9): each is one
   visible mechanism. **Three cuts bring the total back to about 118**, with 0 rig
   buttons and every rig press hands-on except the 40 screws:
   - the crane takes pallet #1 off the Foot clamp (−3), so the foot rig no longer
     needs to wait at the seat;
   - retire the lock pins (−6);
   - the walkway rests at STOW (−2).
6. **Two glow rules clash.** The language says every handle glows. The active rule
   (2026-10-28) says consoles and the table lever never glow. The leg design keeps the
   table lever unglowed, and the pilot glows its console levers. Pick one (A6).
7. **The tower levers stand in the wrong place.** On the tower's base plate the seat
   is about 8 m almost straight overhead, and the leg tilts up beside you. **Put the
   post on the floor, set back** (platforms' view).
8. **Astra:** 5 heroes are proposed, but only 3 must fit the robot: the strongback
   noses, the socket cradle and the contact insert set. The tower carriage and the
   fork are standard kit, so Opus can model them.
9. **The names drift.**
   - The pilot says "Roll lever / Prop lever / Toe carriage wheel / Foot rig lever /
     Sole support lever"; the designs use mechanism names.
   - Manual rows use stop codes (PREP, HANDOVER, LOW, BACK-OFF). They should state
     the result in plain words; the ghost shows the target.

## 2. Conflicts and resolutions

| # | Conflict | Where | Resolution | Why |
|---|---|---|---|---|
| 1 | Leg walkway stairs: 32° (9 risers, foot 0.6 m past the table) vs 41° at 0.55 m. Language B6 says 32° at most | leg · platforms · language | **41° S3, 0.55 m, in today's footprint**: open treads on stringers over a hidden ramp, rails both sides. Add "S2/S3 only on moving tables" to language B6 | The run (1.75 m) is fixed by the table end, and the width by the holder beam 0.15 m inboard. A 32° stair hangs 0.6 m off a moving table, so its foot sweeps the floor across the table's 10 m of travel. 41° is under the measured 44° walking limit |
| 2 | Tower lever: post on the tower base plate vs floor stand set back | leg · platforms | **Floor post, set back outboard of the lane and outside the leg's tilt sweep**, placed by `can_see(from=stand)` to the seat | Rule 3: the seat must be in view. Both designs already reject the 8.4 m apron |
| 3 | Empty-pallet crane option | foot dec. 3 · leg opt. 8 | **One decision (B2), built in the foot rig session**, which rewrites T06 anyway. Saves 3 presses and the "Recover the sole pallet" page. **If yes, the foot rig goes home at T05 and doesn't wait at the seat** | It was counted twice. The wait at the seat exists only to fetch the pallet back, and the foot designer flags it as a clearance risk |
| 4 | Refusals that name foot rig buttons | leg · foot · pilot | **Now, on the branch:**<br>• the foot clamp pull-back refusal (`indexed_leg_rail.gd:314`) → "Back the foot rig off first.";<br>• its open refusal (`:319`) → "Drive the foot rig onto the pallet first.";<br>• "Stop the foot rig first." → cut, or "Let go of the foot rig lever first."<br>**With leg ⑦:** "Use NEXT LEG to choose the … first." (`indexed_leg_rail.gd:988`, `foot_carrier.gd:155`) → "Use the right leg clamps first." | Next and STOP no longer exist on the branch, so the live text is wrong |
| 5 | Right hip gallery stair | hip yes 3 · platforms | **The platform kit builds both hip stairs.** It isn't a user decision: rule "every deck above 0.08 m has a stair" | It's the same stair (x 6.45–8.55 vs 6.5–8.55). It fixes a deck used by the cassette upper plug and the tilt lock |
| 6 | Walkway colours | leg (yellow frame, ochre rails, black leaf nosing) · platforms (slate frame, yellow rails, yellow nosing) · language B1 | **The deck frame and its rails are yellow**: they move with the walkway lever, as on the accepted lift car and mobile platform. **Ochre** on fixed decks and on every stair. Parts that only ride the table keep their own colour. **Yellow nosing** on every edge; black only where a part touches the robot | It follows B1's "yellow = moves" rule and both accepted precedents. Fix the leg's T7/P3 prompts |
| 7 | Glow | language A4.11 · leg (table lever unglowed) · active rule 2026-10-28 · pilot | **Every kit handle glows when its row is cued, the table lever included.** It needs a yes (A6) | With the panels gone, there is no "panel vs on-rig" line left, so one rule is simplest |
| 8 | Heavy module rig panel | leg (hide UP/STOP/DOWN) · hip (cut them; INSERT on a post) | **The hip owns it. Cut UP/STOP/DOWN. Hide INSERT until both legs dock** | No demo page uses any of them. The post-demo `template:*` pages need INSERT, so hide it rather than delete it. That leaves 0 buttons in the demo |
| 9 | Gantry hooks as toggles | language E4 · leg 7 · hip (silent) | **One decision (C1)**; the hip session builds it if yes | Duplicate proposal; the hooks belong to the hip delivery |
| 10 | Foot rig: the pilot's whole-route lever plus a sole lever vs 3 levers | pilot · foot | **The pilot is interim; B1 replaces it next** | The pilot breaks rule 1 |
| 11 | Foot jig names and roll stand | pilot · foot | **Use mechanism names (E2).** Keep the pilot's toe-end roll stand only if `can_see` reaches 3 points on the beams; otherwise use the design's west-face stand | From the toe end, the 1.2 × 1.5 m roll head is likely to block the beams |
| 12 | Walkway effort and triangles counted twice | leg look 2 / 15k · hip look 1.5 / 6k · platforms 11k / 7.4k | **The platform kit owns them; use its numbers** | Double counting |
| 13 | Tower detail tier | leg ("silhouette") | **Work tier at the base** (lever stand, carriage, base plate); silhouette only for the upper column | The player works at the tower's foot |

## 3. Principles audit

| Rig | Buttons before → after | Presses in the demo | Taps left | One control, several mechanisms | Verdict and cuts |
|---|---|---|---|---|---|
| Foot jig | 8 keys → 0 (5 handles) | 15 → 13 | 0 | Opening the rear clamps still triggers the beam fold (B3) | Good. Two hidden extra presses go |
| Foot rig, design (B1) | 5 keys → 0 (3 levers) | 7 → 16 (14 with B2) | 0 | None. The turn seating the foot is the payoff | **The rise is earned:** one visible mechanism per hold, and it restores the original design's RAISE/TRAVEL/TURN, which was deferred (checklist l.1134). **Watch:** BACK-OFF must be a drive stop only while backing off the pallet, or the run home stops there (a hidden press, the PROP UP bug) |
| Foot rig, pilot tonight | 5 → 0 (2 levers) | 7 → 7 | 0 | **The drive lever runs lift + travel + turn + seat; at T05, withdraw + lower + home** | Breaks rule 1. Interim only |
| Leg rig and braces | 12 box keys + 12 BRACE keys + 2 tap grips → 0 (10 handles, 12 slides) | 34 → 36 | 0 | The tower lever's tilt + lift + seat is the accepted v2 "combined RISE": keep it, and say so on the page | +3 (the foot clamp lift) is earned: the 3.25 m drop was a second mechanism hidden in a tap. NEXT LEG −1. **Cuts:** the walkway rests at STOW (−2, if reach allows); B2 (−1) |
| Hip rig, jig and waist pins | 4 keys → 1 (INSERT), → 0 if hidden | 52 → 54 | 40 screws (taps, or 0.4 s timed holds) | None | +2 (the jig clamp) is earned: the clamp has a real job and gives the jig's best snap. The 0.4 s screw hold is a timed held key, the pattern the kit replaces: **keep the tap** (A7) |
| Orphans: 4 gantry hooks, 6 cylinder lock pins | – | 10 taps, no design | 10 | A hook stroke is one hook, so that is fine | **Assign them to the hip session:** retire the pins (B11), toggle the hooks (C1) |
| Platforms | 0 → 0 | Lift presses 8–12 → 0 with the stair tower | – | The stair-head bar is posed from the deck's state, like today's end bar: fine | Good |
| **Demo total** | **41 keys → 0** | **118 → 129 as written; ≈118 with the cuts** | **94 → 50 as written; 40 with the cuts** | | |

**Jargon check.** "Keel" is the part's own name: the part is "Hip keel" and the pages
say "Run the keel in", so keep "Keel slide". These are plain: Cassette, Rod stop,
Twist/Tilt lock, Foot clamp lift, Outer/Inner brace. No tailstock, headstock,
strongback, quill or bogie appears in player text.

**Sign check.** Only approved stencils remain (FOOT JIG, FOOT RIG, LEG CART, HEAVY
MODULE RIG) and cast arrows; no sentences.

**Stop names in new rows.** PREP, STOW, HANDOVER, LOW, BACK-OFF and CLEAR are machine
stop names. Use them only where they are already approved (walkway STOW).

## 4. Consistency fixes

1. **Names:**
   - Name what moves, with no handle type: Jig roll, Core prop, Toe carriage, Foot rig
     lift/drive/turn, Foot clamp lift, Tower, Leg cart.
   - Keep the approved "Table lever" and "Walkway lever".
   - Rename the pilot's five labels.
2. **Prompt:** name · Hold E · verb, with the language's verbs only: Move, Turn,
   Push/Pull, Close/Open. The hip's "Screw · Tighten" goes back to the existing
   "Fasten", which the approved skirt goals already use.
3. **Manual rows:** "<Name>: <result in plain words>", with a direction word where it
   is needed (in/out, up/down, toward the leg rig). The ghost shows the target. The
   gesture is taught only twice: "Hold E on a handle and move it." at F05, and the
   wheel's circle at H03. The pilot's "pull the handle down" and "turn it clockwise"
   rows describe gestures, not results.
4. **Lamps:** one per rig mechanism, on its control. None on robot-carried handles
   (braces, plugs, pins, screws). All four designs already agree.
5. **No hidden stops:** each jog lever's stops depend on the state, so that one
   manual row is one hold. Check the foot rig's drive (BACK-OFF) and lift (LOW).
6. **Wheels take 2–5 turns.** The toe carriage's stow run is 12 slow turns (4 fast;
   the pilot has 0.1 m per turn). Accept the 3× fast spin, or give the out-run a
   coarser pitch.
7. **Palette:** as conflict 6. The leaf gets a yellow nosing, not black.
8. **Detail and budget:**
   - Towers are work tier at the base.
   - Gallery triangles come from the platform kit (leg 15k → 11k, hip 6k → 7.4k).
   - Each handle with its post is ≤ 1.5k, so the leg's 10 handles come to about 15k.
     That is still well inside the 150k budget.
9. **Shared libraries (§6):** the controls, structure, platform and Blender kits each
   have one owner; no rig rebuilds them.

## 5. Spot-checks in code

| Claim | Result | Evidence |
|---|---|---|
| The hip's right gallery can't be reached (deck 1.2 m, jump peak ≈ 1.1 m) | **Confirmed** | `hip-workshop.json` `gallery`: decks at x 0.45 and 6.05, top 1.2 m. The only stair blocks are west of the west deck: six solid 0.17 m steps, which the player can't walk up. `workshop.gd:27` sets JUMP_SPEED 5.2 m/s; with gravity 14 the apex is 0.97 m |
| The foot jig's beam fold clashes with pallet #1 | **Confirmed** | **Beams:** y 0.60–0.76, x 13.30–13.395 and 14.805–14.90, z 1.75–6.2.<br>**Pallet #1 at HANDOVER:** top 0.548, x 13.30–14.90, z 2.75–6.25 (`rail.pallet`, sole datum 0.55 at z 5.3).<br>**The gap is 52 mm.** The beams lie over the pallet's outer 95 mm. The fold is a straight 2.5 m drop (`foot_jig.gd:448`), set off when the rear clamps open (`:441`) |
| Leg walkway stair geometry | **Confirmed** (both designers' numbers) | `galleries.stair`: x 2.45–3.0 (0.55 m wide), z 10.25–12.0 (1.75 m run), deck 1.5 m, so 40.6°. A 32° stair needs a 2.40 m run, which puts its foot at z 9.6, 0.6 m off the table end (z 10.2). The table indexes from lane 11.9 to 22 |
| Unused controls: turnover box, hip clamp, heavy module rig panel | **Confirmed** | No content uses `lift:*`, `roll:180` or `headstock:grip`. `headstock:park` appears only as the seat pages' hidden-when-met row. Module supports have no raise/lower command. **But** `template:*` (INSERT) is used on post-demo pages, so hide it; don't delete it |
| The foot clamp hides a 3.25 m carriage drop | **Confirmed** | `stroke_tailstock("in")` plans `tail_carriage → 0`, then `tail_quill → 0.85` (`indexed_leg_rail.gd:287`). Travel is parked_axis 5.6 − lying_y 2.35 = 3.25 m, at 0.9 m/s (3.6 s). "open" reverses both |
| Extra: stale text on the pilot branch | **Found** | "Press Next on the foot rig first." at `indexed_leg_rail.gd:314,319`, and "Stop the foot rig first." at `foot_carrier.gd:308` |
| Extra: is decision B1 new? | **No** | The original foot rig design had RAISE/TRAVEL/TURN jogs; they were deferred (checklist l.1134) |

## 6. Sequencing and effort

**Order:**

| Step | Work | Sessions | Why here |
|---|---|---|---|
| 1 (tonight) | Kit core and foot jig pilot, already on the branch. **Add:** fix the stale strings and run the `can_see` check from the roll stand | – | In progress |
| 2A | **Foot rig, 3 levers (B1) plus the pallet off the fork (B2)** | 2 | Same files as the pilot. It removes the pilot's rule-1 breach before the user plays the foot area |
| 2B (parallel) | **Structure kit** (sections, base plates, gussets, MultiMesh bolts, hoses, drag chains, floor bands, `carried_by`, `rig_support_chain_test`), **then the platform kit and the hip galleries and stairs** | 1.5 + 2.5 | No controls and no strings. It fixes two access bugs (the unreachable east deck, and the box steps you have to hop) |
| 3 | **Leg rig controls and tests** | 3.5 | The user named the leg rig's lost feel. It holds the most decisions on accepted equipment, and it proves the heavy grab and the slide grab that the hip reuses |
| 4 | **Hip controls and tests, plus the lock pins and hooks** | ≈ 3 | Reuses the leg's grab forms; its 10 control taps go |
| 5 | **Looks:**<br>• foot jig, foot rig, pallets and table (2.8);<br>• leg (2.5);<br>• hip (1.1, plus 0.5 of kit additions);<br>• the leg walkways from the platform kit (1.25).<br>Astra heroes after Sun 09:55 | ≈ 8.2 | After the palette (D1). Heroes once the quota resets |
| 6 | Stair tower (C2) | 0.75 | Independent; any time after its yes |

**Effort, as written → after removing the overlaps:**

| Design | As written | Deduplicated | Astra |
|---|---|---|---|
| Control kit and pilot (language A7) | 5–6 | ≈ 2.5 left after tonight: kit test and helpers 1, handle GLBs 1, pilot fixes 0.5 | – |
| Structure kit (unowned until now) | 0 | **1.5** | – |
| Platforms (with the stair tower) | 4.5 | 4.6 | 0 |
| Foot (excluding the pilot) | 5.5 (includes B2 0.5 and B3 0.7) | 5.4 (the pit edge moves to platforms) | 0 (roll head optional) |
| Leg | 7 | 6.0 (walkways and stairs move to platforms; 1 hero instead of 3) | 1 run (was 1 run, 3 heroes) |
| Hip | 4.5 | 4.35 (galleries move to platforms; +0.25 for the lock pins) | 1–2 runs |
| **Total after tonight** | ≈ 27 | **≈ 24 Opus sessions** | **2–3 Astra runs** |

**Shared modules (built once, never per rig):**

| Module | Owner | The per-rig sessions only… |
|---|---|---|
| `rig_controls.gd`, sounds, spin grip, conformance test | Pilot | write adapters (`kit_*`) and control data |
| Structure kit and `rig_support_chain_test` | New step 2B | supply layout data and `carried_by` |
| `platform_kit.gd`: decks, rails, stairs, rams, bars, landings, tower | Platforms | supply `platforms` data; no deck geometry in leg or hip code |
| **One** Blender `build.py`: the 5 handles, post, console, cylinders, lead screw, slewing ring, rail carriages, valve block, lamp, and the platform fittings | Language kit | add rig-specific parts only: hip gearboxes, jacks, casters and T-bar; leg wheel blocks and collector; foot wheel truck |
| Refusals about the foot rig inside the leg rig | Foot rig session (2A) | – |

**Concept images:** the foot, leg and hip heroes exist. Before the page, regenerate
the leg walkway image (platform prompt 1): the hero shows fixed floor posts and ochre
rails. It costs about 1% of a 5-hour window.

## 7. Consolidated decision list

**Decided 2026-12-23: the answers, including the changes to C2, D2, B8 and B10, are in the [README](README.md#decisions-2026-12-23).**

"Blocks" names the step it holds up (§6); "wait" means it doesn't block the next step.
Duplicates have been merged; the sources are in brackets.

**A. Controls feel**

| # | Question | Options | Recommendation | Cost | Blocks |
|---|---|---|---|---|---|
| A1 | Grab model: hand-follow for levers, toggles and grabs, with a view-locked spin for wheels? [language E1] | yes / view-lock everything | **Yes.** It's built in the pilot; judge it in play | 0 | 3 |
| A2 | Cut STOP, since jog levers are deadman? [E2, leg, hip] | yes / no | **Yes** | 0 | – |
| A3 | Keep the table and walkway gates as they are, now hand-follow? [E5] | yes / no | **Yes** | 0 | 3 |
| A4 | One lamp per mechanism, with the missing condition on the prompt? [E8] | per mechanism / per condition | **Per mechanism** | 0 | wait |
| A5 | 0.2° camera kick on snaps? [E7] | on / off | **Off** (keep your own view) | 0 | wait |
| A6 | Every handle glows when cued, the table lever and console levers included? [reviewer] | yes / keep the 2026-10-28 exceptions | **Yes**, one rule | 0 | wait |
| A7 | Captive screws: tap, or a 0.4 s hold-to-drive? [hip 6] | tap / hold | **Tap.** They are fasteners, and the hold adds 16 s of waiting per hip | 0 / 0.2 | wait |

**B. Per rig and shared look**

| # | Question | Options | Recommendation | Cost | Blocks |
|---|---|---|---|---|---|
| B1 | Foot rig: three levers (lift, drive, turn), one per mechanism? [foot 2] | yes / keep the pilot's route lever | **Yes**: it restores the original design. 7 → 16 holds | 1.5; foot rig save v5 (old saves discarded) | 2A |
| B2 | The crane lifts pallet #1 straight off the Foot clamp? [foot 3, leg 8] | yes / keep the T06 recovery | **Yes**; then the foot rig goes home at T05. It moves one crane pickup (ride check) | 0.5; −3 presses, −1 page | 2A |
| B3 | Beam fold? [foot 1] | A: you lower the beams after a CLEAR lift (+2 holds, pit to z 1.75, bogie 1.3 m, jig save 2) / B: keep it automatic (it passes through pallet #1, a machine moving another) | **A**, in the foot look pass. First try a cheaper version: the beams swing down beside the pallet | 0.7 | wait |
| B4 | Foot clamp: a fork grab plus a carriage lever (+3), or one L-gated handle (6)? [leg 5] (accepted rig) | split / L-gate | **Split**: one control per mechanism, and v2's drag on the part comes back | in 3 | 3 |
| B5 | Replace NEXT LEG with one clamp lever per strongback? [leg 4] (accepted v2 switch) | yes / keep | **Yes** (−1; the switch moves nothing) | in 3 | 3 |
| B6 | Park the turnover and hip clamp controls, which the demo never uses? The code stays [leg 1] (accepted rig) | park / convert now | **Park** | −0.5 | 3 |
| B7 | The walkway rests at STOW, so its stow row is already met? [reviewer] | yes / keep the 2 stow rows | **Try it**; keep it only if reach from STOW holds | 0.1; −2 | wait |
| B8 | The player closes the jig clamp (+2), or cut the clamp (−2)? [hip 2] | close / cut | **Close** | in 4 | 4 |
| B9 | Cut the heavy module rig's UP/STOP/DOWN, and hide INSERT until both legs dock? [hip 1, 5; leg 2] | cut and hide / INSERT on a post | **Cut and hide** | small | 4 |
| B10 | Cylinder jig layout: the bed shortens 0.8 m, its handles move to the north side, and the right socket wheel moves inboard? It touches the just-approved layout [hip 4] | yes / no | **Yes** | in 4 | 4 |
| B11 | Retire the 6 gantry cylinder lock-pin taps (the jig's index pin is the lock, hip design M6)? [reviewer, hip] | yes / pin grabs | **Yes** (−6) | 0.25 | wait |
| B12 | Front hip work stays on the mobile platform, or bring back a front bridge? [hip 5] | platform / bridge | **Platform** | 0 | wait |
| B13 | Palette: slate structure, yellow moving parts, black grips and pads, ochre fixed rails; walkway frame and rails yellow; stairs ochre; table riders keep their colour; yellow nosings? [E3, platforms 2, leg 13] | yes / other | **Yes** | 0 | 2B, 5 |
| B14 | Leg walkway stairs: 41° at 0.55 m in today's footprint, or 32° hanging off the table? [leg 6, platforms 3] | 41° / 32° | **41°**, recorded as a language exception | 0 / +0.5 and sweep rows | 2B |
| B15 | Astra heroes: only the 3 that fit the robot (strongback noses, socket cradle, contact inserts)? [leg, hip] | 3 / 5 | **3**; Opus models the tower carriage and the fork | 2–3 runs | wait (Sun 09:55) |

**C. Accepted-equipment changes** (each needs an explicit yes, on the page)

| # | Question | Options | Recommendation | Cost | Blocks |
|---|---|---|---|---|---|
| C1 | Gantry hook handles as toggle clamps? [E4, leg 7] | yes / no | **Yes**, after the hip controls | 0.3 | wait |
| C2 | A stair tower beside the left lift, with a 1 m gap in the 8.4 m apron rail? Lift presses 8–12 → 0 [platforms 1] | yes / no | **Yes** | 0.75 | wait |
| C3 | Lift fixes: call boxes onto the mast, and the car's side panel down to the floor? [platforms 4] | yes / no | **Yes** | 0.1 | wait |

**D. Strings** (AGENTS.md: all new and retired text needs approval)

| # | Question | Recommendation | Blocks |
|---|---|---|---|
| D1 | The verbs after "Hold E": Move, Turn, Push/Pull, Close/Open? Screws keep "Fasten" [E6, all] | **Yes** | The pilot |
| D2 | Naming rule: name what moves, keep "Table lever" and "Walkway lever", and rename the pilot's five labels? [reviewer] | **Yes** | The pilot |
| D3 | New names: Jig roll; Foot rig lift/drive/turn; Foot clamp lift; Left/Right leg clamps; Outer/Inner ankle (knee, beam flange) brace; Rod stop; Jig clamp; Service plug; Cassette plug; Twist lock; Tilt lock; Screw. Keep "Keel slide" | **Yes** | Each rig's session |
| D4 | Two teaching lines: "Hold E on a handle and move it." (F05) and "Hold E, then circle the mouse clockwise." (H03) | **Yes** | The pilot |
| D5 | Manual rows say the result in plain words, with no stop codes; reworded goals listed per design (foot H03, D08, T05; hip ×7) | **Yes** | Each session |
| D6 | New refusals: foot rig ×5; leg "Use the left/right leg clamps.", "Lower the foot clamp lift first.", plus the 2 "Press Next…" and 2 "Use NEXT LEG…" rewrites; hip "Close the jig clamp first.", "Wind the rod stop in first.", "Open the jig clamp first." | **Yes** | The pilot (the Press Next pair), then each session |
| D7 | Retire approved strings: TURNOVER and its prompts, RAISE, LOWER, ROLL 180/0, TO BAY, TO TABLE, NEXT LEG, RISE, LEG CLAMPS, the "… box" and "… switch" names, "Hip clamp: open it", the rear-work sentence, and the old foot panel captions | **Yes** | The pilot (foot), 3 (leg) |
| D8 | The LOWER GANTRY hint "8.4 m, left lift" becomes "8.4 m" if the stair tower is built | **Yes** | wait |

**Blocks the next step (2A/2B):** B1, B2, B13, B14, D1, D2, D4, the Press Next pair in D6,
and the foot part of D7. **Before step 3 (leg):** A1, A3, B4–B6, and the leg part of D7.
Everything else can wait.
