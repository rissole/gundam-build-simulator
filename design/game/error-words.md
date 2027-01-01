# Error words

The same situation always gets the same words. Two or three words, no full stop: say what is wrong or what to do,
not both. The shared ones are constants in `game/workshop/scripts/refusal.gd`.

| Situation | Words |
|---|---|
| Something already in your hands / nothing in them | Hands full / Nothing in your hands |
| Another pocket holds the right part, yours the wrong one / nothing | Wrong part / Wrong pocket |
| The right part isn't picked up yet / its drawer is empty | Get the … / None left |
| An earlier part is missing | … first ("Washer first") |
| A build or a step is unfinished | Finish the … |
| The part can't get in from where you stand | Wrong side |
| The right part, held back to front or upside down | Wrong way round |
| Its place is round the back of the work on a workbench: turning the work shows it / no turn does from here / another place for the part is in sight | Wrong side / Step along the bench / Aim at the glow |
| Something loose or on wheels is in the way | Move the … |
| Something fixed is in the way / a fitted part holds the control | Blocked by the … / Held by the … |
| Something is in the way and has no name (it is outlined) | Something's in the way |
| You are in the way | Step back |
| Too far / no line of sight | Get closer / Can't see from here |
| Crouching on this spot reaches it and shows it | Crouch |
| Crouched, and standing up on this spot reaches it and shows it | Stand up |
| No line of sight from a rope | Go lower, Go higher / Try another rope |
| What you carry is caught | Stuck: step back, Stuck: step closer |
| Click where E is meant / nothing aimed at | Press E / Nothing there |
| It belongs on another machine or stand | Use the … |
| Stand, bench or shelf is full | Stand is taken / Bench is taken / No room left |
| Nothing left to do there, or at a rig whose builds are all on the robot | Already fitted / Already there |
| The machine is moving: its own control / another that waits | Still moving / Wait for the … |
| A handle pushed past its end | Other way |
| Another control comes first | Open, Close, Raise, Lower, Roll or Drive the … |
| The crane still holds the load | Release the magnets / Put the load down |
| A part hangs on its machine until its own screws hold it | Two screws first / One more screw |
| A fitted thing is asked to come off again | … is bolted ("Load is bolted") |

Names come from `player_names.gd`: `brief()` gives at most the last three words. A bolt or washer keeps its number
("Get the H-24070 bolt"), because its noun fits several.

**Write a longer one only when two words would leave the player guessing** which side, which stand or which of two
things: "Clear stand B", "Wrong inserts: press INSERT", "Raise the leg fully". Over five words,
`tools/review_rules.py` prints a warning.

**Name the control that goes now.** An error that sends the player to a control that is refused itself is no help.
A machine that knows what comes first says that. Whatever slips through is caught where the player reads it:
`EquipmentRegistry.lead()` shows the refusal of the named control instead, unless that only waits for the
player ("Get closer") or for something still moving.

**The words light nothing.** Many refusals share them. One that sends the player to a control says so apart from
its text: `ask(control, words)` in the machine itself, `Refusal.to(machine, control, words)` for another one,
`Refusal.move(name)` and `Refusal.use(name)` for whatever drives the thing named. The control belongs to that one
answer, until the next ask:

- Show an answer straight after asking for it: `hud.toast` for a press, `hud.tell` when nobody pressed, or a prompt.
- Keep one for later with its `Refusal.way(words)`, and give both back with `Refusal.again()`. A machine's
  `blocked_reason` does that itself: read it with `hold_reason()`.
- Several asks for one answer go through `Refusal.asked()`, so that an answer thrown away leaves nothing behind.

Tests read it with `Refusal.sends(words, machine, control)` or `equipment.answer_controls(words)` right after the ask.
