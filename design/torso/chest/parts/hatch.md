# The chest hatch

One idea: **an armoured door that weighs nothing to your hand.** 176 pieces, 65 part numbers, 29 pages, about 26 minutes.
Pieces and pages: [hatch.py](hatch.py), [hatch.csv](hatch.csv). Rules and room: [README](README.md).

![Pulled apart](hatch-apart.jpg)
![Together](hatch-together.jpg)

## How it works

- **Two big springs carry the hatch.** One lies in a groove of each side post and pushes a cap away from the hinge arm. A rod through its middle pulls two yellow **swan-neck links**, side by side, which hang on a pin on the chest, 56 mm from the hinge line. Shut, the pull goes almost through the hinge and does nothing; as the hatch opens its lever grows, just as the weight's own lever does. So the hatch floats at every angle. The links are bent to go round the hinge pin.
- **Two links, one job.** Either one of a pair carries the whole pull alone: if one cracks, the hatch doesn't fall on whoever stands in the way in.
- **The stop.** The fork that joins rod and links slides on a shelf of the hinge arm. With the hatch level, at 94 degrees, it meets the arm's foot.
- **Opener.** So the motor in the dark roller has little to do. Three rounds of planet gears make it about 100 times slower and stronger; a clutch passes the turn to a pinion, which climbs round a fixed gear on the chest.
- **Clutch and motor brake.** Bronze and steel plates squeezed by a cone spring. They always grip, but a grip on a motor that can spin holds nothing. So the motor has a brake inside: a spring closes it when the power goes, a coil opens it while the motor runs. Without power the hatch stays where it is. Pull at the edge with about 20 kg and they slip, up or down. Nothing has to be let go first, so a dead motor shuts nobody in.
- **Catch.** Two hooks on one shaft, held down by springs. Each hook has two teeth. The far tooth catches 40 mm early, so the hatch can't fly open; the near one holds it home. Pull the ochre handle and both let go. From inside, the red lever does the same.
- **Lamp.** A button meets the sill when the hatch is home. A small green lamp in the lower recess lights, once the chest has power: on the bench from the test lead, and on the lift when the round gauge is pushed in again after the chest comes up. The gauge comes out again before the chest flies.

**Three ways weighed.** (1) The same gears four times stronger, on both sides: freed by hand, 204 kg would come down on somebody. (2) Gas struts from the chest: they stand in the way in, and the inner door has them. (3) **Springs inside the hatch and a small motor: chosen.** The weight is gone for motor, teeth, clutch and hand alike, and winding up two huge springs is a job no other door has.

## The build

From "Bolts from behind" on, the hatch, over 60 kg by then, lies on its face across the neck's two trestles: the crane turns it over by the two straps that hold the plates. The handle is reached from below, between the trestles; the two bars lie 0.08 m outside them, one at each end, and are reached from the ends. On its way to the chest the crane turns it back. Every page's `tell` line is in hatch.py. Catch, opener and frame are three separate jobs, in any order.

| Page | Control | Joint | What goes on | Held by | What you see |
| --- | --- | --- | --- | --- | --- |
| **Catch** | | | | | |
| One shaft, five hubs | slide and pin | driven pin | Lever, two handle arms, two hooks, five pins | A tight slide | One shaft with teeth |
| Springs and blocks | push together | spring, press | Two springs, bushes, blocks | The shaft | Turn a hook: it springs back |
| **Opener** | | | | | |
| Motor and ring gear | bolts, small wrench | bolt | Motor, ring gear, three screws | The bench | A drum, teeth inside |
| Planets, three rounds | drop in | gear teeth | Motor gear; three planets and a carrier, three times | The gears | The last won't turn: the motor's brake holds it. Test lead in, a click, and the motor's gear races |
| The clutch | stack and wind | tabs, nut | Hub, six plates, cone spring, nut | The hub | Bronze, steel, bronze, steel |
| Cup and shaft | mallet | driven pin | Cup, shaft, pin | The plates' tabs | Turned hard, it slips evenly |
| Into the tube | slide | screws | Two discs, two bushes, tube, four screws | The tube | Only a dark roller |
| The pinion | key and ring | key, spring ring | Key, pinion, ring | The shaft | The one gear that shows |
| **Frame and armour** | | | | | |
| Two posts, seven ribs | push together | tongue | Six ribs, the head rib, two posts | The tongues | A light ladder, two saddles on top |
| Fourteen wedges | mallet | wedge | Fourteen wedges | A tap | Each blow shuts a joint |
| Two hinge arms | bolts, from outside | bolt, press | Two arms, two bushes, four M12 | The posts' steps | A foot with a hole on each |
| Rubber sheet | lay on | glue spots | Sheet | Its weight | Knock: no ring |
| Three armour plates | set down, then strap | | Three plates, about 20 kg each | Two straps round all of it | Suddenly it is a hatch |
| Ochre recesses | press in | press | Two recesses | Their rims | The first colour |
| Bolts from behind | crane, then wrench | bolt | Twelve M10; then the straps come off | Threads | Not one hole in the face |
| **Works into the frame** | | | | | |
| Catch into the frame | bolts, long wrench | bolt | Four M12 | The recess | Arms go down through slots |
| Two big springs | lay in | seat, cap | Two springs, each with tube and cap | The posts' grooves | As long as your arm |
| Rods and swan necks | push through, then pin | square head, pin | Fork, rod, bush, two links, pin, twice | The arm's shelf, then the fork | A pair of bent yellow necks |
| Two bars | hold and screw | bolt | Two bars, two feet, four long screws | Your hand | One turns, one stays |
| **Try the catch** (test) | pull | | | | Let go: clack |
| Wind the springs | wind, long pull | thread | Four nuts | The thread | Coils close by 192 mm, the fork sits against the arm |
| Opener into the frame | torque wrench | bolt | Four M10 | The saddles | The roller sits along the top |
| Switch and lamp | plug | thread, clips | Switch, lamp, wires | Clips | Press the button: green |
| Back plate | bolts, all round | bolt | Plate, ten M8 | The posts | Hooks, lever and button |
| Seal and red knob | press | groove, thread | Seal, knob | Its groove | A black line all round |
| **On the chest** | | | | | |
| The fixed gear | four small bolts | bolt | Gear, four M8 | Its first screw | A yellow gear that can't turn |
| Hang the hatch | crane | pin, spring ring | Hatch (level), two hinge pins, rings, plug | The crane | The crane still holds it |
| Swan necks to the chest | push through, spring ring | pin, ring | Two hinge pins, rings | The links' eyes | Lower the hook a hand's width, the strap still on: the hatch stays up |
| **Pull it shut** (test) | pull down | | | | Slowly down. Click, clack; the lamp stays dark until there is power |

## What stops a mistake

- Hinge arms and posts are right and left ones (-R, -L); springs, rods, links, hooks, blocks and catch springs fit either side.
- Handle arms and hooks look different and each slides on only up to its own pin hole.
- Every planet, carrier and plate fits any of its places. A bronze plate where a steel one belongs won't sit: it has teeth inside, steel has tabs outside.
- The recesses go in before the catch, or its arms have no slots.
- The four hinge pins are one part. Once wound, the fork rests on the arm; there the links' eyes meet their holes, and the same contact stops the hatch at 94 degrees.
- The rod goes in from the hinge end, through the fork: the other way round its square head won't pass. The links' eyes then close the way back.
- All four links are one part and go on either way round.
- The crane hooks the upper ochre bar.
- With somebody in the hatchway the pull is refused, in the direction page's words.

## Ready-made

**Opener motor** (124 mm, its brake inside: no part of its own; the player winds the intake fan's motor), **shut switch** (50 mm), **shut lamp** (33 mm), **plug** (35 mm). All sealed. Bushes, springs, clutch and gears are built.

## Needs

**From the chest front.** The rim lies in the hatch's plane: through (Y+2.00, Z12.90) and (Y+2.12, Z14.60).

| What | Where and how big |
| --- | --- |
| Rim, flat, one plane | Sides \|X\| 0.56..0.60; sill to Z12.90; head Z14.50..14.54, set back to nothing in front of it above that. The tunnel's walls now stop at Y+2.00: they must follow the slant |
| Lugs (CH-920), four plates | \|X\| 0.4305..0.4685 and 0.530..0.560, round the hinge line (Y+2.12, Z14.60), radius 0.037 and 0.024, hole Ø18.4. A second hole Ø18.4, 56 mm above it, for the link's pin, radius 0.019 round it. Webs back to the foot, Z14.573..14.612 |
| Inner lug | Four M8 threads 30 mm from the hinge line, 16 mm deep; the gear uses the right side's |
| Strikers, two | A Ø16 bar along X, \|X\| 0.27..0.33, centre (Y+1.985, Z12.935), on a leg each end, standing on the sill |
| Socket | In the tunnel's left wall at (−0.56, Y+2.015, Z14.36), Ø28, facing in |
| Free | \|X\| 0.40..0.565 in front of Y+2.09, up to Z14.68, for gear, arms and links. Your own roller (Y+2.06, Z14.60, radius 0.05) must stay inside \|X\| 0.40 |

**Workshop:** the neck's two trestles, free by then, with the crane over them; two straps. No stand that turns. To the chest the crane takes it by the upper bar.
**Modelling:** the catch spring's two straight legs lie in one plane through the shaft, one in the hook's hub, one in the shaft block; the back plate has a shallow trough behind the roller. Real teeth on ring, planets, pinion and hinge gear. Moving groups: the catch shaft with its hubs and lower bar; the hatch; the opener's insides, only while open to view; each pair of links about its pin on the chest; cap, rod, fork and nuts 54 mm along the post while the spring shortens and stretches. The spring is **1115 mm long unwound, 924 with the hatch level, 870 shut**; it is drawn shut. On its own page it goes in at 1115, and winding shortens it by 192 mm, cap and nuts with it, the fork standing against the arm's foot. The ring gear's teeth begin 7 mm in, behind its three screws.

### For modelling

881-A to D, 884, 892-A to C, 893-A to C, 895-A and 895-B keep shape and holes; only 895-A's material is another (honeycomb sandwich, solid at the rim and round the ten screws, which sit 67 mm in from the edge).

| | Numbers |
| --- | --- |
| **New** | 889-C lifting spring, 889-D guide tube, 889-E spring cap, 889-F pull rod, 889-G rod fork, 889-H swan-neck link, 890-D head rib, 899-R and -L side posts; hardware D-16042, H-08035, H-12035. N-16 is the nut the chest has already |
| **Changed shape** | 888-R and -L hinge arm; 896 hinge gear; 898 hinge pin (four now); 890-A cross rib (hollow, aluminium); 885-D planet gear (hole Ø11.4); 885-E planet carrier (pins Ø11); 887-B opener shaft; 887-C tube disc; 887-D opener tube; 889-A key; 889-B pinion; 894-C wires; on the chest front **920-R and -L hinge lug** |
| **Changed since the first drive** (48a57688) | 888-R and -L (thicker foot, a shelf under the fork, hole for the rod Ø17); 889-C (50 mm longer); 889-D (50 mm longer, bore Ø17.2); 889-E (hole Ø17); 889-F (Ø16, a square head in place of the fork's thread); 889-G (plain hole Ø16.6); 889-H (half as wide, 24 deep, **four** now); 899-R and -L (groove down to 1.525); N-16 in place of N-12. Cap and nuts sit 50 mm further down |
| **Pull rod 889-F** | 1200 mm over all. Head 21.6 × 21.6 × 7.3, 1 mm round under it; plain shank Ø15.8; M16 on the last 230 mm. The fork's cheeks stand 22 apart |
| **Opener motor 885-A** | Same shape; the brake sits in the closed 35 mm at its far end and doesn't show |
| **Same shape, other count** | 883 bush, 890-C wedge |
| **Dropped** | 890-B side post (now 899-R, -L), D-06024 pins |

## Checked

`hatch.py`: each way in; catch turned 15 degrees, hooks clear of their strikers; the whole swing to 94 degrees against rim, lugs, gear, the roller, the top. Highest point Z14.76, under the 14.85 allowed. It also finds where the fork really meets the arm (94 degrees, the links' eyes within 0.2 mm of their pins), and lays the spring in at its unwound and its wound length, with cap, nuts and rod. It swings a 24 mm spanner on both nuts, and turns the rod's square head in the fork: it sticks before 3 degrees. Any of these going wrong fails the check. Shut, nothing but hooks, screws and the red lever is behind the rim, 90 mm at most: far from the inner door.

- The roller is 50 mm lower than in the approved picture; where it was, it would hit the chest's own roller when open.
- The ochre rims match the picture; the bars lie inside them, too deep for the small picture above to show. New to the eye: a small lamp in the recess, dark notches beside the roller.

## Sums

Weight, balance and spring push come from the parts' own volumes: `sums()` in hatch.py prints them. The rest by hand; the opener, the lugs and the fork were gone through a second time. Margin against yield, or what is named.

| What | Load | Margin |
| --- | --- | --- |
| Hatch | 207 kg, its middle 0.80 m from the hinge: 1630 Nm held level (was 368 kg, 3000 Nm) | |
| Springs, each | 18.4 kN shut, 14.4 kN level, 75 N/mm, 54 mm stroke; two on a lever of 55 mm: 1595 Nm | |
| Left over | The springs are always a little short: by 17 Nm at 63 degrees, 38 level, 50 shut, where it helps the seal. The clutch holds 250 | **5** |
| Spring wire Ø13.5, coil Ø42.5, 57 working turns of 59 | 940 MPa shut, of 1165 for wire set beforehand: held still only | **1.24** |
| Swan necks, two of 10 × 24 | 18.7 kN, 26 mm off its line: 293 MPa of 900 | **3** |
| One neck alone, the other broken | 586 MPa; 880 for the moment it takes over, in its outermost skin only | **1.5**; 1.02 |
| Fork on the arm's shelf | The links pull at 10 degrees to the rod: 3.2 kN sideways when shut, 28 MPa in the shelf | **over 10** |
| Pull rod M16, one a side | 117 MPa shut; level, with 0.6 kN sideways, 154, of 900 | **5.8** |
| The same, one link alone pulling 5 mm off the middle | 336 MPa in the shank | **2.7** |
| Rod's square head; the fork's bridge under it, 16 thick | 74 MPa pressed, 51 across; 126 bending, of 355 | **2.8** |
| Links' pin, hinge pin Ø18 | 335 and 330 MPa of 900 | **2.7** |
| Bushes | 52 MPa of 100 for slow bronze | **1.9** |
| Hinge arm: neck; leg beside the spring | 112; 128 MPa of 355 | **2.8** |
| Arm bolts, two M12 | 5.8 kN each across, of 40 | **6** |
| Lug on the roof, two M12; its foot | 6.4 kN each of 50; 137 MPa of 355 | **2.6** |
| Clutch, 250 Nm at the hinge, 139 at the pinion | Five faces, mean radius 27, grip 0.12, 8.6 kN: 3.4 MPa of 10 | **2.9** |
| Teeth, 25 and 45, module 2.5, 24 wide | 4.4 kN: root 217 MPa of 700; face 1020 of 1500, hardened | **1.5** |
| Opener shaft Ø18; key; cup's pin | 305 MPa of 900; 245 of 490; 273 of 800 | **2** |
| Planets: 18, 24 and 66 teeth, module 1.1, three times 4.67 = 102 | Last round 1.0 kN a mesh: teeth 157 MPa of 270, strong bronze; pins 163 of 600 | **1.7** |
| Motor | Needs 0.8 Nm for friction (70 Nm) and what is left over, gives 2.5; then the clutch slips. 80 W, 8 seconds | **3** |
| Motor brake, 3 Nm: two faces, mean radius 22, a 200 N spring | The motor turns 183 times for one of the hinge. A broken spring leaves 115 Nm there, 0.63 at the motor; bush friction would take 67 of the 115 and is not counted. The clutch slips at 250, 1.4 at the motor | **4.8**; **2.2** |
| Your hand, 1.7 m from the hinge | (250 + 70 ± 50) / 1.7 = 160 to 220 N, 16 to 22 kg | |
| Winding | 46 Nm at the end, 96 turns. A 24 mm spanner swings through 130 degrees, from flat inwards to past straight up: the post stands on the other side only. Then one spanner holds the first nut and a second one turns the other against it, 100 Nm: 31 kN between them, more than the spring ever pulls | |

**The spring is a hard one.** Coil Ø over wire Ø is 3.15: it has to be wound hot. Counting the sharper bend on the coil's inside, the wire sees 1250 MPa. That is all right for a hatch that opens a few times a day, not for a machine that never stops. The post leaves Ø56 and no more; within that, thinner wire is too soft and thicker wire too tight. It leaves length, though: 50 mm more opens the gaps between the coils from 0.4 to 1.3 mm when shut.

**If something breaks.**

- **A spring:** its guide tube keeps the coils in line and it goes on pushing, about one coil shorter: 75 Nm less, 115 short in all. Clutch and motor brake hold that.
- **A link:** its neighbour on the same two pins takes over, and nothing moves. A stronger clutch was the other way: it would have to hold 835 Nm, and then nobody could move the hatch by hand.
- **A pin, cracked through:** each half still sits in its own plate of lug or fork and holds one link.
- **A nut's thread:** the other nut carries the whole pull, 18 kN of at least 125.
- **A rod or a fork:** these are single. The hatch would be 835 Nm short against the 320 of clutch and friction, and shut from level in about a second, its edge at 3.6 to 5 m/s. So the rod is thick and has a head instead of a thread at the fork: 5.8 times its load, the fork 2.8.

**What the build tries, and what it doesn't.**

- **Winding** pulls rod, head, nuts, cap and the fork's bridge with 14.4 kN, 78% of the full pull. The links, their pins and the fork's cheeks feel nothing: the fork stands against the arm.
- **The second nut** keeps the first where it was set. It says nothing about the rod.
- **Lowering the hook** is the links' test, and costs no page. The crane goes down a hand's width and stops, its strap slack but still round the bar; nobody stands below. Now the links carry the hatch, at 64 to 78% of the full pull: clutch and bushes may take the rest. If something gives, the strap has the hatch.
- **The first shutting** is the first full pull. Both links share it; one link alone is never tried, only worked out.

## Not proven

- Hand sums, not simulated. Real friction varies: the clutch nut sets the grip, the spring nuts trim the balance.
- Fatigue of the big springs; how the honeycomb's solid spots are made.
- The roller is 47 mm shorter at its right end and 20 mm at its left, so gear and lug show beside it: to be judged in a picture.
- The snap over the strikers is allowed for by shape, not simulated. Strength, seal squeeze, how the handle feels.
