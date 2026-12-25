# The chest hatch

One idea: **an armoured door that lifts itself, and comes down at a pull.** 139 pieces, 54 part numbers (44 of our own, 10 shared hardware), 25 pages, about 21 minutes.
Pieces and pages: [hatch.py](hatch.py), [hatch.csv](hatch.csv). Rules and room: [README](README.md).

![Pulled apart](hatch-apart.jpg)
![Together](hatch-together.jpg)

## How it works

- **Opener.** A motor sits in the dark roller along the top edge. Three rounds of planet gears make it about 100 times slower and stronger. A clutch passes the turn to a pinion, which climbs round a fixed gear on the chest and takes the hatch with it.
- **Clutch.** Bronze and steel plates squeezed by a spring. Pull hard and they slip, so you can shut the hatch by hand; and it can't slam, because they drag all the way down.
- **Catch.** Two hooks on one shaft, held down by springs. Each hook has two teeth. The far tooth catches 40 mm early, so the hatch can't fly open; the near one holds it home. Pull the ochre handle and both let go. From inside, the red lever does the same.
- **Lamp.** A button meets the sill when the hatch is home. A small green lamp in the lower recess lights, once the chest has power: on the bench from the test lead, and on the lift when the round gauge is pushed in again after the chest comes up. The gauge comes out again before the chest flies.

**Why gears and not a screw jack or a strut?** The hatch hangs straight down when shut and level when open, so a spring strong enough to hold it open would be far too strong to pull against when shut. A jack would stand in the way in, where the inner door swings. The roller was already part of the look, so the opener lives there. It also makes a build unlike the inner door, which has gas springs, racks and sliding bolts.

## The build

From "Bolts from behind" on, the hatch, 267 kg by then, lies on its face across the neck's two trestles: the crane turns it over by the two straps that hold the plates. The bars and the handle are reached from below, between the trestles. On its way to the chest the crane turns it back. Every page's `tell` line is in hatch.py. Catch, opener and frame are three separate jobs, in any order.

| Page | Control | Joint | What goes on | Held by | What you see |
| --- | --- | --- | --- | --- | --- |
| **Catch** | | | | | |
| One shaft, five hubs | slide and pin | driven pin | Lever, two handle arms, two hooks, five pins | A tight slide | One shaft with teeth |
| Springs and blocks | push together | spring, press | Two springs, bushes, blocks | The shaft | Turn a hook: it springs back |
| **Opener** | | | | | |
| Motor and ring gear | bolts, small wrench | bolt | Motor, ring gear, three screws | The bench | A drum, teeth inside |
| Planets, three rounds | drop in | gear teeth | Motor gear; three planets and a carrier, three times | The gears | Turn the last: the first races |
| The clutch | stack and wind | tabs, nut | Hub, six plates, cone spring, nut | The hub | Bronze, steel, bronze, steel |
| Cup and shaft | mallet | driven pin | Cup, shaft, pin | The plates' tabs | Turned hard, it slips evenly |
| Into the tube | slide | screws | Bush, disc, tube, three screws | The tube | Only a dark roller |
| Hinge arms | press on | slot, press | Two arms, three bushes | The tube's tongues | Two arms with a roller between |
| The pinion | key and ring | key, spring ring | Key, pinion, ring | The shaft | The one gear that shows |
| **Frame and armour** | | | | | |
| Two posts, six ribs | push together | tongue | Six ribs, two posts | The tongues | A ladder |
| Twelve wedges | mallet | wedge | Twelve wedges | A tap | Each blow shuts a joint |
| Rubber sheet | lay on | glue spots | Sheet | Its weight | Knock: no ring |
| Three armour plates | set down, then strap | | Three plates, about 20 kg each | Two straps round all of it | Suddenly it is a hatch |
| Ochre recesses | press in | press | Two recesses | Their rims | The first colour |
| Bolts from behind | crane, then wrench | bolt | Twelve M10; then the straps come off | Threads | Not one hole in the face |
| **Works into the frame** | | | | | |
| Catch into the frame | bolts, long wrench | bolt | Four M12 | The recess | Arms go down through slots |
| Two bars | hold and screw | bolt | Two bars, two feet, four long screws | Your hand | One turns, one stays |
| **Try the catch** (test) | pull | | | | Let go: clack |
| Opener into the frame | torque wrench | bolt | Four M12 | The notch | The roller sits along the top |
| Switch and lamp | plug | thread, clips | Switch, lamp, wires | Clips | Press the button: green |
| Back plate | bolts, all round | bolt | Plate, ten M8 | The posts | Hooks, lever and button |
| Seal and red knob | press | groove, thread | Seal, knob | Its groove | A black line all round |
| **On the chest** | | | | | |
| The fixed gear | tap in | press | Gear, two pins | The pins | A yellow gear that can't turn |
| Hang the hatch | crane | pin, spring ring | Hatch (level), two hinge pins, rings, plug | The crane | Unhook: it stays level |
| **Pull it shut** (test) | pull down | | | | Slowly down. Click, clack; the lamp stays dark until there is power |

## What stops a mistake

- The two hinge arms are a right and a left one (-R, -L); posts, hooks, blocks and catch springs fit either side.
- Handle arms and hooks look different and each slides on only up to its own pin hole.
- Every planet, carrier and plate fits any of its places. A bronze plate where a steel one belongs won't sit: it has teeth inside, steel has tabs outside.
- The recesses go in before the catch, or its arms have no slots.
- The crane hooks the upper ochre bar.
- With somebody in the hatchway the pull is refused, in the direction page's words.

## Ready-made

**Opener motor** (124 mm; the player winds the intake fan's motor), **shut switch** (50 mm), **shut lamp** (33 mm), **plug** (35 mm). All sealed. Bushes, springs, clutch and gears are built.

## Needs

**From the chest front.** The rim lies in the hatch's plane: through (Y+2.00, Z12.90) and (Y+2.12, Z14.60).

| What | Where and how big |
| --- | --- |
| Rim, flat, one plane | Sides \|X\| 0.56..0.60; sill to Z12.90; head Z14.50..14.54, set back to nothing in front of it above that. The tunnel's walls now stop at Y+2.00: they must follow the slant |
| Lugs, four plates | \|X\| 0.420..0.4405 and 0.530..0.560, round the axis (Y+2.12, Z14.60), radius 0.024, hole Ø18.4; a stem straight back, Z14.578..14.588 or a little more |
| Outer lug, right side | Two Ø6 press holes 17 mm above and below the axis, along the hatch's plane, 6.5 mm deep |
| Strikers, two | A Ø16 bar along X, \|X\| 0.27..0.33, centre (Y+1.985, Z12.935), on a leg each end, standing on the sill |
| Socket | In the tunnel's left wall at (−0.56, Y+2.015, Z14.36), Ø28, facing in |
| Free | \|X\| 0.44..0.53 in front of Y+2.06, Z14.54..14.66, for the gear and the arms. Your own roller (Y+2.06, Z14.60, radius 0.05) must stay inside \|X\| 0.40 |

**Workshop:** the neck's two trestles, free by then, with the crane over them; two straps. No stand that turns. To the chest the crane takes it by the upper bar.
**Modelling:** the catch spring's two straight legs lie in one plane through the shaft, one in the hook's hub, one in the shaft block; the back plate has a shallow trough behind the roller. Real teeth on ring, planets, pinion and hinge gear. Moving groups: the catch shaft with its hubs and lower bar; the hatch; the opener's insides, only while open to view.

## Checked

`hatch.py`: each way in; catch turned 15 degrees, hooks clear of their strikers; the whole swing to 94 degrees against rim, lugs, gear, the roller, the top. Highest point Z14.76, under the 14.85 allowed. Shut, nothing but hooks, screws and the red lever is behind the rim, 90 mm at most: far from the inner door.

- The roller is 50 mm lower than in the approved picture; where it was, it would hit the chest's own roller when open.
- The ochre rims match the picture; the bars lie inside them, too deep for the small picture above to show. New to the eye: a small lamp in the recess, dark notches beside the roller.

## Not proven

- **The opener is too weak for the real weight.** It was sized for a guessed 90 kg; by its parts the hatch weighs about 370, its middle 0.82 m from the hinge. Held level that is about 3000 Nm, four times as much (hand sums, not simulated):
  - Motor: about 17 Nm at its shaft, not 4.
  - Pinion: about 55 kN on teeth 27 mm wide, on one side only. Too much for steel teeth this small.
  - Clutch: about 1000 Nm through six plates 68 mm across needs a spring of some 60 kN, over 20 MPa on the plates. It can't hold the hatch level, and "pull 20 kg at the edge" is then only a tenth of what it holds, less than friction varies.
  - What still works: the way it swings, the catch, the crane that hangs it. **Open for a redesign** (shapes change, so not done here): a lighter hatch (its frame, 190 kg of steel, in aluminium: about 245 kg in all, still too much alone), the weight balanced by springs or gas struts, or a drive on both sides with a brake instead of the clutch.
- Clutch grip: it must hold the hatch level yet slip at a pull of about 20 kg at the edge. Real friction may need a brake.
- The snap over the strikers is allowed for by shape, not simulated. Strength, seal squeeze, how the handle feels.
