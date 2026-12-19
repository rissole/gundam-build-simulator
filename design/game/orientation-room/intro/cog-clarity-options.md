# Drive cog: making "turn it round" visible

Design investigation, 2026-12-19; nothing implemented. Answers the playtest note "It wasn't clear
I needed to rotate it … I was pointing at the right place, but the highlight was always just
yellow." Evidence: the code, and shots 09–14 in
`game/workshop/verification/orientation-playthrough/20261219T044451/`. Paths are under `game/workshop/`.

## 1. What the player sees with a screw selected

**Shared behaviour.** The manual's destination cue draws a pulsing amber ghost of the screw at
**every** seat that the recipe would accept. It doesn't check reach or sightline
(`scripts/manual_placement_guidance.gd:2-8, 80-91, 115-131`). It uses the cue shader, which has
`depth_test_disabled` (`scripts/manual_cue_glow.gdshader:7`), so the ghost draws on top of the ring.
Within reach (2.35 m) there is no cone (`scripts/manual_cue_marker.gd:88`). A screw seat is an
M12 head, about **8 px** wide at 1.1 m.

**(a) Aiming at a back seat from the front (shot 10).**
- **Targeting.** A seat's aim radius is the default 0.24 m
  (`scripts/component_interaction.gd:43`), so aiming anywhere on the cog selects the nearest seat.
  The seat sits 57 mm deep behind the ring and its `sight_depth` is 0.04
  (`tools/author_orientation.py:64`), so the sightline check fails and the target becomes
  `discovery_obstructed` (`scripts/targeting.gd:79-88`).
- **No preview.** `snap_guidance_available()` returns false (`:424`), so `update_ghost` returns
  before showing any snap preview (`:372-374`). With no preview, `_previewed()` is false
  (`manual_placement_guidance.gd:139-146`) and the amber pulse carries on unchanged.
- **Text only.** The prompt detail reads "Turn the stand" (`targeting.gd:296-297, 396-397,
  404-419`) and clicking toasts the same words (`component_interaction.gd:164-167`). No outline
  appears: contours are for pickups only (`targeting.gd:302-304`).
- **Result:** in 3D, aiming at the seat and not aiming at it look identical.

**(b) Aiming at a reachable seat (after the turn, shot 12).** The sightline check passes and the
seat becomes a precise snap. The ghost turns steady green, `SNAP_READY_COLOR`
(`scripts/workshop.gd:22`, `targeting.gd:370-377`), the pulse at that seat stops, and the prompt
hides (`:307-309`). At 2.35–6 m the preview is steady amber instead, `SNAP_DISTANT_COLOR`
(`workshop.gd:24`), with the prompt "Move closer to attach".

**(c) Aiming at the wrong place.** A compatible seat scores −1.0 (`targeting.gd:94-96`), so with
the 0.24 m radius any aim on the cog's front is (a), on its back (b), and off the cog nothing.
There is no wrong-place state to tell apart from right-but-blocked.

**Why it was "always just yellow":**
1. The only thing on the cog that reacts is green, and green needs a seat visible from where the
   player stands. From the front that never happens.
2. The amber ghost draws through the ring, so a back seat looks like a hole in the front face
   (shot 10). The cue says "here", and the rule says "not from here".
3. Amber means three things: the pulsing "goes here" cue, the steady "aimed, not placeable yet"
   preview, and the gold control cues. Even after the turn, green against amber is an 8 px change.
4. It happens again in reverse for the cell. The playthrough turns the stand back before fitting
   it (`tests/orientation_playthrough_test.gd:451-452`), and nothing at all cues that turn.

## 2. What tells the player the stand turns

- **Text, in three places.** The panel note "⚠ Turn the stand to reach the back."
  (`author_orientation.py:73`, shown from objective 2), the aimed prompt, and the click toast.
  Three text cues didn't land, so another sentence won't fix it.
- **The TURN dial is out of view.** A brass disc (4.6 cm radius, white tick) on the bench pod
  beside the tilt wheel (`scripts/work_stands.gd:53-57`); aimed at, it prompts "Stand E turn
  [Drag] Turn" (`:64-65`). While the player looks at the work it's about 36° below the view
  centre, behind the pocket bar (shots 09/10). It's only seen by looking down (shot 11), and it
  doesn't move or glow by itself.
- **Nothing else.** Control cues only follow an objective's `machine`
  (`scripts/manual_control_guidance.gd:80-83, 115`); "Fit 2 × H-12025" has none, so the dial never
  glows. Right-drag on the work also turns it (`scripts/desktop_input.gd:192, 212-227`), unadvertised.

## 3. Options, ranked

### 1. Turn cue at the work: an amber arc arrow, plus the dial cued (recommended)
- **Sees.** When every remaining seat of the current objective is on the far side of the player's
  own stand work (the existing `turn_would_expose` test, with hysteresis) and the player is within
  about 3 m:
  - an amber arc with an arrowhead (about 150°) circles just below the work, moving the short way;
  - the TURN dial gets the standard control cue (amber tint and contour);
  - the far-side seat ghosts drop to a faint, steady glow, so they stop reading as front holes.

  When a seat comes round, the normal pulse and green preview take over. The cell's turn back
  gets the same cue with no extra authoring.
- **Teaches.** An arrow circling the object says "this rotates" where the player is already
  looking; the lit dial says which control does it (right-drag on the work matches the arc). With
  hidden seats faded, there's no false target left to aim at from the front.
- **Fit.** The manual's one amber again, as a third form of the shared marker after the cone and
  edge arrow. It reuses the glow shader (no new web warm-up compile), and green still means "click
  places". The arc says "turn" and the dial says "with this", so the panel note can go.
- **Code (about 120 lines plus tests).** `manual_placement_guidance.gd` (turn mode, faint material,
  report the station), `manual_cue_marker.gd` (arc mesh and `turn_around()`), `targeting.gd`
  (facing test with hysteresis), `manual_control_guidance.gd` (append the stand's turn entry, as
  the rope-access hook does), `work_stands.gd` (`turn_entry(station)`); drop the note at
  `author_orientation.py:73`. Tests in `manual_placement_guidance_test`: turn mode on and off with
  the stand angle, the cell's turn back, the dial cue.
- **Risks.** Game-wide: a heel pad or pitch actuator turned so its seats face away gets the arc too
  (arguably right, but untested). It covers turn only, not seats that need tilt. It needs
  hysteresis to avoid flicker near 90°. The dial stays under the pocket bar, so the arc does the
  work. The faint far-side glow amends the approved "always glow where it goes" rule.

### 2. The refused click rocks the stand
Clicking a far-side seat turns the stand about 10° the short way and lets it settle back over
about 0.6 s, the dial's tick moving along; the required error text stays. It's a physical answer to
"I clicked the right place and nothing happened": the work can turn, and the dial is linked to it.
Motion, not colour, so amber and green keep their meanings. About 30 lines (`work_stands.gd`
`nudge(id, sign)`, a tweened station-basis offset, hooked into `component_interaction.attach()` on
the turn refusal). **Risks:** it briefly moves the work and its colliders and must never shift the
saved turn angle; alone it explains less than option 1, so it's best as an add-on.

### 3. Clicking a far-side seat turns the stand for the player (assist)
The click turns the stand smoothly until that seat faces the player; the dial spins along, the
seat shows green, and the next click fits it. Nobody gets stuck, and motorised stands suit an AI
facility. About 40 lines (`work_stands.gd` `present(id, angle)`, intercepted in
`component_interaction.attach()`). **Risks:** it drops the room's lesson. The plan makes using TURN
the point of the screws (`../../orientation-room-plan.md`, parts table), and players may never
touch the dial before a heel pad needs it. The automatic motion may also surprise. A user decision.

### 4. Depth-aware cue: hidden parts drawn faint and hatched
Every part of a cue behind geometry draws faint and hatched, and a depth-tested solid pass with a
contour shows what's in plain view, the way the control cue already splits
(`manual_control_guidance.gd:27-41`). It's a familiar "behind something" convention: it says
where, not "turn". About 25 lines (a hatch uniform in `manual_cue_glow.gdshader`, a `next_pass` in
the placement cue). **Risks:** it changes every through-wall cue, an approved look, and hatching
an 8 px screw is unreadable, so it doesn't solve the cog alone.

### 5. A distinct "aimed but blocked" state
Aiming at a far-side seat shows a steady preview in a third colour, or a crosshair glyph (a curved
arrow when blocked, a ring when a click will place). It literally answers "always yellow". About
15–30 lines (`targeting.gd:365-377`, or `hud.gd:202`). **Risks:** it breaks the approved two-colour
rule (checklist "Held-part destination glow"), a colour doesn't say "turn", and the crosshair
glyph would duplicate the green ghost.

**Cheap supplement: a back view in the manual figure.** The step figure is an automatic 3/4 view
in which the screws are specks. An authored `diagram_views` pair (front: ring and cell; back:
screws exploded out behind the flange, as in `concepts/drive-cog-a.jpg`; empty titles) is about
10 lines in `author_orientation.py`, and it's one-time teaching that belongs in the manual. The
figure is per page, not per objective, and players rarely study the panel.

**Rejected.** Through-holes on the front invite exactly the wrong aim. An amber ghost of the cog
turned round would read as "place the build like this", since whole-build amber ghosts already
mean that, and it's clutter. Presenting the back first only moves the turn to the very first fit,
because the ring and cell go on the front and the screws on the back; dropping the turn is option
3's decision. A stand that turns itself on approach is unprompted motion that removes the lesson.

## 4. Recommendation and decisions for the user

Build **option 1 with option 2**. The arc and the lit dial teach that the work turns, and with
what. Fading the far-side ghosts removes the false "it goes here" on the front, which caused
"pointing at the right place". The rocking stand answers a refused click with motion, not words.
Add the manual back view if it's cheap. Cut the panel note, and keep the prompt's "Turn the
stand", because refusals always keep a short reason.

Ask the user:
1. **Far-side ghosts.** OK to fade them while the arc shows (amends the approved glow rule)?
2. **Lesson or assist.** Player turns the stand (options 1 + 2), or a click turns it (option 3)?
3. **Game-wide.** OK for the arc to apply to every stand build whose seats face away?
4. **Panel note.** Remove "Turn the stand to reach the back." once the arc exists?
