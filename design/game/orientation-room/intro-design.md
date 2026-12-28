# Orientation intro, builder robot and wreck: design

Status: **design approved 2026-12-19** (decisions below); being built. Asked for by the user after playing
the orientation room. Concepts: [intro/](intro/README.md) (Astra). Wreck placement:
[intro/placement-study.md](intro/placement-study.md) (Astra). Parent plan:
[orientation-room-plan.md](../orientation-room-plan.md).

## The story (user, 2026-12-19)

You are a human operator in an AI-run mecha-building facility. The facility's builder
robot builds the mecha by itself; a human steps in only when something goes wrong, so
you learn the basics in case it gets off track. Building a mecha is far beyond what a
person could reasonably do by hand, so rest assured it is automated.

Then you open the door to the workshop and the builder robot is lying in pieces at the
foot of the stair: it fell. You pick up the **backup** robot manual and build it yourself.

The twist makes the rest of the game make sense: the robot can't build it, so you must.

## Sequence

| # | Beat | What the player sees and does |
| --- | --- | --- |
| 1 | Spawn | The composed corridor view; the booklet on its lectern glows, **within reach of the spawn** (see constraint below). |
| 2 | Pick up the orientation manual | The step panel opens on **Welcome**: a picture of the builder robot, one line of story, and three rows: **W A S D**, **Space**, **C**. |
| 3 | Move, jump, crouch | Each row ticks the first time the player does it. Optional: a low duct to crouch under and a raised threshold to jump, so each has a reason (decision 3). |
| 4 | Build the drive cog | As now, with the clearer turn-around cues from the cog investigation. |
| 5 | Fit the drive cog, open the door | As now. |
| 6 | The door opens | From the doorway and balcony the player sees the builder robot smashed at the foot of the stair, a bent (but continuous) rail above it. |
| 7 | Down the stair | The wreck is dead scenery: solid, not targetable, no prompt. |
| 8 | Backup manual | A glass-fronted emergency case with a red frame beside the wreck holds the thick robot manual. It replaces the table at the top of the stair. Picking it up starts the robot manual, as now. |

### Constraint: the movement step needs the manual first

The player has no manual at spawn and must walk to the lectern to get one, so by the time
the movement rows appear, **W A S D would already be done**. Options:

- **A (recommended):** put the booklet within arm's reach of the spawn (≤ 2.35 m from the
  eye, facing the player), so picking it up is the very first action and every row
  ticks afterwards, live. The composed view already has the lectern in the foreground.
- B: rows tick from what was done before pickup (W A S D shows ticked at once). Cheap,
  but it teaches nothing.
- C: show the movement keys before the manual. That is HUD text before any manual
  exists, against the text rules.

## The builder robot

Two directions from Astra ([A](intro/builder-robot-a.jpg), [B](intro/builder-robot-b.jpg)),
a manual-page illustration of A, and the wreck in two views. It needs a name for the
story line. Proposal: a part-number-style name like the rest of the facility, e.g.
**FAB-1** (decision 2).

In game the robot appears only as (a) the manual figure on the Welcome step and (b) the
wreck: a static model of its broken parts, no animation, no interaction. No working robot
is ever shown, which keeps the model cost to one broken asset.

## Wreck placement (Astra study)

[placement-study.md](intro/placement-study.md): it fits only if the **stair moves 1.30 m
north** (same pitch and landing; runout ends Z 16.56). The wreck is a 4.10 × 3.00 m
scatter of separate solid pieces centred at (−11.55, 17.70), threaded between the
structural stock bay and the Z 19 crane column with 0.20 m to spare. All 31 crane routes
pass, but the closest (the empty fork rider vs a tool head) clears by only 0.17 m after
the allowance. The backup case goes on the west wall at (−13.65, 1.30, 17.14): visible from
the stair foot, picked up 1.09 m onto the flat. The balcony rail above is bowed 0.20 m
outward with a scuff, but stays continuous.

Two story notes:
- The wreck is about **80° right** of the view straight out of the door, so the player
  sees it when they turn toward the stair, not in the first frame. Seeing it in the first
  frame would mean turning the room's axis.
- It reads as having **tumbled down the stair**, not fallen off the balcony.

## Cog build clarity (investigation)

Why it was "always just yellow": the
amber cue glows at every seat through the part, so the back seats look like front holes;
aiming at a hidden seat changes nothing in 3D (only the prompt text); green needs a seat
that is both visible and in reach; and amber means three things. Recommended: when every
remaining seat faces away, an amber arc arrow circles under the work in the short turning
direction and the TURN dial gets the control cue; far-side seat ghosts drop to a faint
steady glow; the panel note is cut. (A refused click also rocked the stand ~10°; removed
2026-12-19 after playtest.) Covers the turn
back for the power cell too. The arc also shows while the player aims at a seat that faces
away, even if another seat is in view (2026-12-19). Not chosen: a click that turns the
stand for the player (drops the lesson of using TURN), hatched depth-aware cues (changes
every approved through-wall cue; unreadable on small screws), and a third "aimed but
blocked" colour (breaks the two-colour rule and doesn't say "turn").

## Player-facing text (drafts for approval)

The user asked for the story to be told, so these are user-requested; still kept to the
fewest words that tell it. Nothing here goes on a sign or a toast.

| String | Where | Draft |
| --- | --- | --- |
| Step title | Welcome step | **Welcome, operator** |
| Goal (one line) | Welcome step | "FAB-1 builds the mecha. You step in when it can't." |
| Rows | Welcome step | **Walk** W A S D · **Jump** Space · **Crouch** C (key caps as in the HUD) |
| Note (optional, one) | Welcome step | "Over 700 steps and 10,000 parts: no job for one person." (see decision 1) |
| Case prompt | Emergency case | "How to Build a Big Mecha Robot" + E "Pick up" (the user-approved title, unchanged; the case itself says "backup") |
| Wreck | — | No prompt, no label. |

## Open decisions

1. **The numbers.** The real robot manual has 127 steps and about 420 separately handled
   parts (the foot model alone lists about 750 pieces). "Over 700 steps, 10,000 pieces"
   describes a full production mecha, not the one the player builds from the backup
   manual, and a player who opens the manual will see 127. Options: (a) keep the big
   numbers as flavour about "a mecha" in general; (b) use the manual's real counts,
   computed from data so they never go stale ("127 steps, 400+ parts"); (c) no numbers.
   Recommended: (b) or (c).
2. **The robot's name** (FAB-1 or another) and direction A or B.
3. **Movement step:** ticks only (as asked), or also a low duct to crouch under and a
   threshold to jump, so each key has a reason. Recommended: ticks plus the duct only;
   a jump obstacle is a chore on every later visit... except the annex is sealed after
   the orientation, so either is acceptable.
4. **Booklet within reach of spawn** (constraint option A): recommended.
5. **Backup case title:** keep "How to Build a Big Mecha Robot" (recommended; approved
   wording) or rename the prompt to say "backup".
6. **Stair changes**, if the placement study needs any to fit the wreck.

## Implementation outline (after approval)

| Work | Agent |
| --- | --- |
| Builder robot wreck model (from the chosen direction), emergency case, bent rail section | Astra |
| Manual figure: the robot illustration as the Welcome step's image | Astra |
| Welcome step: objectives that tick from movement, jump and crouch state; chapter becomes 3 steps | Opus |
| Spawn/lectern move (option A), wreck placement and collision, case pickup replacing the table, cue to the case | Opus |
| Cog clarity changes (chosen option) | Opus |
| Validation: routine regressions, rendered playthrough, screenshots | Parent |

## Decisions (user, 2026-12-19)

- Builder robot **A**, named **FAB-1** ("LOVE FAB-1"). Manual figure of A approved. Wreck
  views and the placement drawing approved; the stair moves 1.3 m north as studied; the
  wreck is seen when the player turns toward the stair.
- Booklet within reach of the spawn. Movement rows tick only (no duct, no jump obstacle).
- Numbers: if a line needs counts, compute the manual's real counts from data. The
  approved story text below uses none.
- Case prompt keeps "How to Build a Big Mecha Robot"; the red case says "backup".
- Cog clarity: the arc arrow + TURN dial cue + far-side seats faded (the refused-click
  rock was cut, user, 2026-12-19), **as a systematic, game-wide fix** (heel pads, pitch actuator, any stand
  build), not cog-specific. **Keep** the panel note "Turn the stand to reach the back."
- **Flavour lives in the full-screen manual, not the step panel** (the panel mockup was
  rejected: "the flavour doesn't belong in the existing manual system"). Pressing E on
  the first manual picks it up and opens the full-screen manual on its first page.
- The player is a **FAB-1 Facility Supervisor**; the orientation booklet is the
  **FAB-1 Supervisor Manual** (its hover name). Tone: "dripping with sarcasm".

### The FAB-1 Supervisor Manual (user-approved text, verbatim)

Untracked story pages, then the tracked Orientation chapter.

**Chapter 1: Welcome, Supervisor!** — page **Welcome**. Image: the finished mecha
(manual line art from the approved turnaround).

> Mecha War Corp congratulates you on passing the extremely low bar of becoming a FAB-1 supervisor.
>
> You are in the orientation chamber, where you'll learn all you need to know to build a Mecha War Corp Mega War Mecha.
>
> By 'everything' we mean 'the absolute bare minimum required for compliance purposes'. Teaching you everything is impractical for many reasons, ranging from the human-mind-boggling complexity of building a Mecha, to your puny attention span from years spent doomscrolling.

**Chapter 2: The FAB-1** — one page. Image: the FAB-1 manual figure.

> Contrary to popular belief, Mecha War Corp isn't a war company, it's a technology company. The FAB-1 you'll be supervising here is the foundation the global artificial workforce started from. Rest assured, it is far more reliable, skilled, and intelligent than you.
>
> Nevertheless, unfortunately human supervisors are still required and must be trained. Even you should be able to clear this simple orientation. Then you'll be able to sit back, relax, and watch FAB-1 do its thing while you earn your contractually agreed $33.71 an hour.

**Chapter 3: Orientation** (tracked, as built): a movement step (rows Walk W A S D · Jump
Space · Crouch C · Zoom Scroll, ticking from play), Build the drive cog, Fit the drive cog.

User confirmed (2026-12-19): "bare minimum" (typo fixed); the movement step is titled
"Basic movement" with the goal "Walk, jump and crouch." (now "Walk, jump, crouch and
zoom.": Zoom was added after the playtest of 2026-12-29).

## Later changes (user, 2026-12-19, after playing)

- The robot manual is renamed **"Mecha War Corp - Human Manual"**. Taking it from the
  case opens it on its own story chapter (below; Claude's text, edited by the user:
  "catastrophic failure", not a fall; the contract/family line is the user's).
- "The FAB-1" is the second page of "Welcome, Supervisor!", not its own chapter.
- Prose story pages get a wider paragraph gap; bulleted step pages are unchanged.
- The cone and edge arrow wait 20 s without progress (tunable, `hint_delay_seconds`)
  for everything in the orientation room and the Human Manual pickup; the glow is
  immediate.
- The wreck's eye: only its own surface flickers; the effects run 120 s after the door
  first opens, then stop for good.

### Human Manual story text

Chapter: "FAB-1 Failure Protocol"

Page 1: "Do Not Panic" — image: res://assets/branding/mecha-war-corp.svg (the company logo, user, 2026-12-19)
- If you are reading this, FAB-1 has suffered a catastrophic failure. Mecha War Corp Legal prefers the term "unscheduled disassembly". Please use their term. It is cheaper.
- You are now the most qualified builder in the facility. This is not a compliment. It is a statement about the facility.
- Per your contract, production may not stop. The Mega War Mecha will now be completed by hand: your hands, of which our records indicate you have two.
- As agreed in your contract, you may leave and see your family again once the Mega War Mecha is built.

Page 2: "How to Use This Manual" — image: res://assets/manual-art/finished-mecha.png
- Each step tells you what to fetch and where it goes. Glowing things are important. Things that are not glowing are also important, just less glowy.
- Small parts travel by you. Large parts travel by crane. If you are unsure which you are, assume you are the small part.
- Your rate remains $33.71 an hour. Mecha War Corp thanks you for your flexibility, which was not optional.
