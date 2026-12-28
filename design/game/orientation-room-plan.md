# Orientation room: onboarding plan

Status: **built 2026-12-19; routine suites pass; not yet played; no sound yet.** Decisions,
concepts and the [spatial study](orientation-room/spatial-study.md) were approved by the
user on 2026-12-19 ([decisions](#decisions)). Models: [models/orientation-room](../../models/orientation-room/README.md).
Player checks: [playtest checklist](robot-workshop-playtest-checklist.md#orientation-room--2026-12-19).
Sound (task 6) waits on the user's picks from the [shortlist](orientation-room/sounds.md).

**Built differently from this plan, with reasons:**

- The lock pin and lever use the manual's `operate` op; there is no `set` op.
- The cog's screws are **H-12025** (M12 × 25), not H-12030. The game keeps one drawer
  per part number, the H-12030 drawer is in the hangar, and the annex is sealed once
  the door locks. Open: keep H-12025, or allow one part number two drawers.
- The cog build is oriented by an extra frame, `OR-100__FRAME` (the hub's pose turned),
  so the carried cog arrives facing its seat and its screws face away on the stand,
  which makes the TURN control necessary.
- The lectern's collision top is 0.94 m, not 1.10, so the booklet's aim point is
  reachable.

## What the user asked for

- A fresh game starts in a long, closed room behind the hangar, not in the hangar.
- The player has no manual. The first job is to pick up the **orientation manual**,
  cued by the usual glow. Picking it up brings up the current-step panel (top right).
- The orientation manual teaches the manual itself, building a sub-assembly at the same
  workbench model the hangar uses, and fitting that sub-assembly into a bigger assembly.
  The build is 3–5 pieces.
- The thing built is the missing piece of the door's lock: a gear or key, futuristic.
  Fitting it opens the door to the hangar.
- The big manual, **"How to Build a Big Mecha Robot"** (the user's wording, so it stays),
  sits on a small table just past the door. Picking it up switches the panel to the
  robot manual.
- Mood: Portal / Half-Life 2. Alone, quiet, clinical.
- The room is raised. The door opens onto a balcony with a view over the whole
  workshop, and a small metal staircase leads down to the floor. There is no staged
  "reveal": the point is the overview.
- Once the player goes through, the door shuts and locks behind them.
- All 3D models go to Astra.

## The example build: recommendation

**Chosen (user, 2026-12-19): the door's drive cog.** The door's lock is a gear train with one gear
missing. The player builds that gear at the bench and seats it in the lock.

| Piece | Part number | What it is | What it teaches |
| --- | --- | --- | --- |
| Cog hub | OR-100 | Short keyed axle with a flange | Taking a part from a bin; hanging work on a magnetic stand |
| Gear ring | OR-110 | Toothed ring that slides over the hub's key | Fitting a part (ghost target, destination glow) |
| Retaining bolts ×2 | H-12030 (existing) | The same fasteners the robot uses | Fastening; the bolt holes are on the **back** face, so the player has to use TURN on the stand |
| Power cell | OR-120 | Glowing core that clicks into the hub's front | Finishing a sub-assembly; its light coming on says "done" without text |

That is five pieces of four kinds, built in about two minutes. The finished cog is a
one-hand part: no crane or rig.

Then the bigger assembly, at the door:

1. Carry the cog off the stand to the lock housing beside the door. The housing's
   empty shaft glows as the destination; the gear train is exposed behind a window, so
   the player sees where the cog goes and that a gear is missing.
2. Seat the cog on the shaft.
3. Push in the lock pin (a small gold-cued control, the same kind as on the rigs).
4. Pull the door lever. The cell lights, the gear train turns, the rack drives and the
   door rolls open.

Why this one:

- It is the robot's loop in small: parts from bins, a sub-assembly at a bench, carried to
  a bigger assembly, secured, then operated. Each mechanic appears once.
- The payoff is mechanical and visible. The player watches their part turn the gears
  that open the door, so no text is needed to say it worked.
- A gear reads as a robot joint, which sets up the rest of the game.

Other options considered:

- **Access key.** A key into a slot. Simpler, but a key is one object, so it can't teach
  "sub-assembly into a bigger assembly", and it feels like a puzzle prop.
- **Power coupling / fuse.** A cell built and plugged into a dead door. The light-up
  payoff is good, but there is no visible mechanism and no reason to fasten anything.
  The recommended cog keeps its best part: the power cell.

What the orientation does **not** teach: the crane, rigs, rope, platform and gantry.
The robot manual's first steps teach those where they are first needed, as today.

## Manual content

The orientation manual has one chapter, **Orientation**, with two steps, in the existing
manual format (title, one-sentence goal, generated checklist, at most one note). Draft
wording, to be cut further at implementation:

1. **Build the drive cog** — Goal: "Build the cog at the workbench."
   - Fit OR-100 (on a stand), Fit OR-110, Fasten 2 × H-12030, Fit OR-120.
   - Note on the fasten objective only: "Hold or tap R, then move the mouse to turn the cog."
2. **Fit the drive cog** — Goal: "Fit the cog to the door lock."
   - Seat the drive cog, Insert lock pin, Pull door lever.

All objectives use existing ops (`fit`, `seat`, `set`, `operate`) and tick from game
state, so nothing new is needed in the manual engine for the steps themselves.

## Room layout (proposal for Astra to check)

**Where.** Behind the hangar's **west wall** (X −14), raised. The back wall is lined by
the parts hall shelving from X −11.5 to 8.3, so a door there would open into an aisle.
A west door above the main walkway (Z 0.65–5.0) looks straight down the hangar's length.

- **Annex:** about 22 m long (X ≈ −36 to −14), 6 m wide (Z ≈ 0 to 6), 4.5 m ceiling,
  with its floor raised to balcony height. The player starts in it already up, so there
  is no staircase inside the annex.
- **Order down the room, west to east:** start → orientation manual on a lectern → a
  short parts rack (one drawer column + one shelf column, the parts hall model) → one
  fabrication bench (the hangar's model and stands) → door and lock housing at the end.
- **Door:** about 3 × 3.5 m bulkhead in the west wall, centred near Z 3.
- **Balcony:** a steel landing inside the hangar, about 3 m deep, guard rail at 1.1 m
  (the access levels' height). It looks over the parts hall, benches, Foot Bay,
  gantry and crane.
- **Big manual:** on a small table at the head of the stairs, the only way down, so
  the player passes it after taking in the view.
- **Staircase:** a small metal stair down the west wall, landing near the Foot Bay
  (X −11.5 to −3.5, Z 5–16), where the robot manual's first chapter starts.
- The hangar spawn (−6, 3.4) stays as the spawn for every later stage.

**Height.** Between 4.5 m and the 8.4 m access level. Higher gives a better plan view
over the 2.1 m shelving but a longer stair: at about 35°, a 5 m rise needs about 7 m of
run plus a landing, and 8.4 m needs about 12 m. Astra picks the height from the
sightline study. The starting proposal is about 5 m.

**Things Astra must check:**

- What the player sees from the door and balcony: the parts aisles, both benches, the
  Foot Bay and the gantry should all be in view.
- The stair's path along the wall. The strip X −14 to −12.7 clears the crane columns at
  (−12.5, 1) and (−12.5, 19); the stair must also stay clear of the Foot Bay
  equipment, workbench 1 and the walkway.
- No crane route, crane cable or swung load passes through the balcony or stair
  envelope.
- **The player can't climb steps today** (`player_controller.gd` has no step
  handling). Give the stair a hidden sloped collision under the treads, under the
  45° floor limit, and check it with a held part.

## Mood

**The room:** pale wall panels, cold strip lights with one flickering, a painted room
number on the wall ("00 / ORIENTATION", matching the hangar's "01 / PARTS + WORKBENCHES"),
a red lamp over the door. No characters and no voice. The emptiness is the point.

**Leaving**, all in the player's own view (no cutscene, no camera takeover, matching
the crane ride rule):

1. Lever pulled: the lock turns, a pneumatic hiss, and the lamp goes from red to green.
2. The door rises, about 4 s. The annex's tight reverb gives way to the hangar's long
   tail and its machine hum.
3. When the player is fully on the balcony, the door drops shut behind them and
   locks: a heavy clank, and the lamp goes red. There is no way back. The door stays
   open while the player is still in the doorway.

**Audio** (there is almost none today; `workshop.gd` and `crane_ride.gd` are the only
players):

- An `Annex` and a `Hangar` audio bus with different reverb, switched by area.
- Ambience: room tone, fluorescent buzz, distant machinery.
- One-shots: bin open, magnet stand hum, bolt ratchet, cog seat clack, pin, lever, door
  servo, hiss and lock clank, metal footsteps on the stair.
- **Source: Pixabay** (user, 2026-12-19, a friend's recommendation). Pixabay's licence
  allows use in a game without attribution, but not redistributing the files on their
  own. Keep a `sounds/SOURCES.md` with each file's Pixabay page and the date. Convert to
  short OGG files for the web build. Pixabay may block automated downloads; if so, the
  agent lists the chosen pages and the user downloads them.

## Player-facing text (AGENTS.md check)

| String | Where | Verdict |
| --- | --- | --- |
| "Orientation manual" + E "Pick up" | Hover prompt | Name plus one action |
| "How to Build a Big Mecha Robot" + E "Pick up" | Hover prompt | User's wording; record approval in the checklist |
| "00 / ORIENTATION" | Wall paint | Diegetic room number |
| Door state | Red/green lamp | No text, including the locked door after exit |
| "Drive cog missing" | Lever prompt, refusal only | Error, one reason |
| Two manual steps | Step panel | As drafted above |

No toasts, no tutorial pop-ups and no key-binding hints beyond what the HUD already
shows. If playtesting shows the player is lost, record it in the checklist before adding
text.

## Engineering changes

1. **Owning a manual.** A state of `none` → `orientation` → `robot`. With `none` the
   step panel is hidden and the manual key does nothing (silent, per the E rule). The
   panel already switches by `manual_id`; the orientation build is its own parent
   assembly with its own chapter, so check how far that carries before adding a
   parallel manual type.
2. **Manual books.** A world object you pick up into ownership, not a loose part in
   hand. The orientation manual is replaced by the robot manual, not kept beside it.
3. **Orientation content.** Definitions for OR-100/110/120 and the cog build, the door
   lock as a fixed parent with a `seat` slot, the lock pin and lever as controls, and the
   `Orientation` chapter. The cog parts go in the annex rack only, not the parts hall.
   Adding part icons means asking the user to run
   `./play.command --headless --editor --import --quit` first (process rule).
4. **Door.** A machine whose `capture()`/`apply()` round-trips its state: closed,
   open, or locked behind the player. Its lever refuses until the cog is seated and
   pinned. The door closes when the player is clear of the doorway on the balcony side,
   and the lever stays dead after that. Nothing else crosses the doorway: the cog is
   mounted and the bench parts stay in the annex.
5. **Stages and saves.** Add an `orientation` stage first in `build-stages.json`
   (picker group "Orientation"). Every other stage starts with the orientation done,
   the door locked and the robot manual owned, at the hangar spawn. Saves keep manual
   ownership, door state and the cog. Older saves without this state are invalid and
   deleted (no-migrations rule, user decision 2026-12-19).
6. **Hiding.** While the door is closed at the start, hide the hangar: it can't be
   seen. While it is open, hide nothing. Once it locks behind the player, hide the
   annex for good. This helps the web build in the first minutes.
7. **Balcony and stair.** Built from data in the layout like other hangar solids, with
   the hidden ramp collision described above.
8. **Tests.** One isolated `orientation_test`: content loads, the manual ticks through
   both steps from state, the lever refuses without the cog, the door opens, locks
   once the player is out and round-trips through save in every state, the stair ramp
   carries the player from the balcony to the floor, and later stages boot with
   orientation done. Classify it
   in `tools/test_inventory.py`; run `run_regressions.py`.

## Work order and agents

Concept images come first, because the user approved the mobile platform from concepts
before any model was built.

| # | Task | Agent | Gate |
| --- | --- | --- | --- |
| 1 | Concept images: annex mood, bulkhead door + lock housing, drive cog, balcony and stair, the two books | Astra (Codex image generation) | User picks directions |
| 2 | Spatial study: annex height and placement, door, balcony sightlines, stair route and slope, big-manual table, clearances against crane columns, crane routes, Foot Bay and workbench 1 | Astra | User approves the layout |
| 3 | Models: annex shell and dressing, bulkhead door, lock housing with visible gear train, cog parts, lectern, table, balcony, metal stair, both books (the robot manual fat and heavy) | Astra (Blender, like the bench and platform) | Fits the study; parts in the stand's 0.55 m sphere |
| 4 | Content: part numbers, cog build, door-lock parent, chapter, stage entry | Opus | Load-time manual validation passes |
| 5 | Manual ownership, book pickups, door machine, stages, saves, annex hiding | Opus | `orientation_test` and routine regressions |
| 6 | Audio buses, ambience, one-shots, door sequence | Opus (sourcing from Pixabay) | User listens |
| 7 | Playtest on the web build; findings to the checklist | User | Player acceptance |

Apply the gundam-assembly-review skill to tasks 3–5: the cog is a new module build, and
the door lock is a new receiving assembly. No rendered review unless the user asks.

## Decisions

Settled by the user on 2026-12-19:

1. **Build:** the drive cog.
2. **Robot manual:** outside the door, on a table at the head of the stairs.
3. **No staged reveal.** The robot doesn't exist at a fresh start, so the aim is a
   view of the whole workshop from the raised balcony. No silhouette and no hangar
   lights turning on.
4. **Raised room with a balcony and metal stair** (the user's idea; height left to the
   spatial study).
5. **Existing saves:** no migrations. Saves without orientation state are deleted.
6. **No way back:** the door locks behind the player.
7. **Sounds:** Pixabay.
8. **Concepts** ([images and prompts](orientation-room/concepts/README.md)), picked
   2026-12-19: room **A, clinical**; drive cog **A, chunky**. Door lock, balcony view,
   stair, both books and the manual table approved as drawn. The stair image's small
   hinged door is not the design: the bulkhead in `door-lock.jpg` is. The balcony view's
   hangar is invented and is mood only.

Still open, for playtesting rather than now: whether players ever walk down the
stairs without the robot manual. The table is on the only path and the manual cue
glows on it. If players still miss it, record that in the checklist before adding
anything.
