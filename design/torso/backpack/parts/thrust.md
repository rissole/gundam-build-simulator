# The thrust frame, and the engine made one (`thrust`)

What holds a booster engine together: two axles, a box of beams, a barrel, and the pages where pump and chamber meet inside it.
**186 pieces, 58 part numbers (39 our own, 19 shared), 18 pages, about 29 minutes, 591 kg.** The finished engine with pump and chamber: **453 pieces, about 1,090 kg.**
![The finished engine](engine-together.jpg) ![Pulled apart](thrust-apart.jpg) ![On the cart, and finished](thrust-together.jpg)
Pieces, fits and checks: [thrust.py](thrust.py). List: [thrust.csv](thrust.csv).

## How it works
The fire pushes up on the chamber's ring. The **barrel** carries that push round the outside of the pump to the rim of the **base plate**; **beams** and **side plates** take it to two **stub axles**, and the robot hangs on those.
Air from the fan comes down the round **air way**, fuel down a pipe in the front beam, and every wire meets at the big **rear socket**. Real engines have the same part: a thrust structure between the turning axles and the chamber.

## Pages
Built upside down, joint flange on the **engine cart**: 0.45 m high, on wheels, four padded arms under the flange's corners. It must carry 1.2 t, clamp the flange so the engine can't tip when the chamber lands off-centre, leave the air way and both plugs free, and let the axles stick out. At the service bed four [service shoes](../../../game/rig-redesign/engine_cart.md) take the load before the rider releases the magnets. ~~On the cart two towers with forks do the same.~~ On the cart the crane holds the chamber until the barrel does (2026-12-30). The picture shows the original low cart without the forks.

| Page | Control | Joint | What you see |
| --- | --- | --- | --- |
| 1 Stub axles | Lower over the taper | Cone, key | The plate drops over the axle's cone and stops dead |
| 2 Axle nuts | Spin on, then torque | Big thread, five push screws, lock plate | A nut like a dinner plate goes on by hand; small screws do the pulling |
| 3 Fuel plug | Press and screw | Spring, seal, thread | Press the valve and it opens, let go and it shuts |
| 4 Joint flange | Crane and spring ring | Spring ring, screws, groove | Two plugs drop in and the air way stands up |
| 5 Side plates | Screws | Eight M12 | Axles left and right: it has a shape |
| 6 Cross beams | Slide down, drive pins | T-slots, dowels, four M12 | A box that no longer twists |
| 7 Fuel pipe and rear socket | Push and thread | Plug-in seal, thread, screws | The pipe vanishes down its channel |
| 8 Base plate | Crane and screws | Trapped seal, sixteen sunk screws | The air way is held without a screw of its own |
| 9 Pump brackets | Hook over and screw | Plug-in elbow, screws | Three stirrups, one astride the elbow |
| 10 Pump in | Hoist and bolts | Plug-in seal, three M12 | Its inlet slides over the elbow's nose |
| 11 Wiring loom | Press into clips | Pegs, clips, plugs | One loom right round the pump |
| 12 Under the chamber | Reach up inside | Hanging screws, clip nut, plug | The service forks hold the chamber above the floor. Fit six screws from below |
| 13 Pump meets chamber | Lower by crane, wind up | Two seals, seven screws | ~~Four cart shoes catch the flare.~~ The magnets hold it on the pump. Six tips find six threads |
| 14 Barrel | Close from both sides | Groove on a rim, hinge pins | Last sight of the works |
| 15 Twelve big screws | Torque in a star | Twelve M16 | The barrel takes the weight. The unloaded shoes draw back |
| 16 Outside leads | Plug | Plugs | Short leads run past the big ring |
| 17 Armour ring | Fit the arcs, drive pins | Thread, tongue and fork, dowels | Four arcs become a ring |
| 18 Last spin and covers | Fingertip, quarter turns | Quarter-turn studs | The turbine still turns; then the windows close |

**Close the barrel after joining pump and chamber.** This keeps the flanges and wiring in view. At the service bed, lower the flare onto four shoes and release the lifting frame. Fit the six captive screws, clip nut and actuator lead from below. Lay the two seals on the pump before the next ride. Lift the chamber clear, cross to the cart and lower it onto the pump. ~~Land on a second set of shoes. Release the lifting frame before joining the flanges. Keep both supports pinned through the last M16. Transfer the load to the barrel and check both supports are free before drawing them back.~~ The crane keeps hold of it while the flanges and the barrel go on, and lets go once the last M16 is in: two towers on the cart would have repeated what the magnets do and stood in the barrel's way.

Page 5 goes with the finished axle units lowered by crane, about 100 kg each. On page 18 the crane lifts the engine off and turns it upright.
## What moves
Fuel valve, 2 mm against its spring. The pump's rotor, checked clear of every piece here; a finger reaches the turbine's blades through either window. The cover studs, a quarter turn, checked going in, turning and holding.
## The second engine
The same pieces and pages. Only the chamber's wedge ring differs, already set there. Its tray lies ready in order and page 1 offers the choice: build it, or take the finished one. If built, each star of screws goes in as one sweep.
**What stops a mistake:** axle and plate only go together with the key in its slot; the two joint plugs have different sizes and places; each beam's screw holes line up only on its own side; barrel halves, arcs, brackets and both axles can't be mixed up, because each is the same part everywhere.
**The box is forged, not sheet** (user, 2026-12-25, picture B): outside, an edge frame 30 to 32 deep, ribs 26 to 30, a solid post at each bend, a ring 34 deep round each axle, a knee from each slanting end up to the flange. It all lies below A +0.10, clear of the clamp band shut and standing open, and inside the arms' cups at every tilt. Two bosses in each side plate keep the dowels' holes open.
## Strength, by hand, for 60 kN with no weight taken off
- **Axles:** 30 kN each, 0.195 m out from the cone: 5.9 kNm on a 0.30/0.24 tube is **4 MPa**. **Beams:** 30 kN in the middle of 1.2 m: **21 MPa**, aluminium.
- **Side plates:** half of that 5.9 kNm bends the 20 mm web 0.5 m wide: **about 90 MPa**, titanium stands 800. This is the most loaded piece.
- **M16:** the push presses the joint shut. Hanging engine and bell, about 9 kN, pull 5 MPa. The leaning bell pushes 9 kN sideways, 1.35 m lower: 5.3 kN on the worst screw, **34 MPa** of 600.

## Ready-made
Rear socket (sealed connector, 118 mm), power plug (sealed connector, 90 mm), socket block (sealed connector, 68 mm). Nothing is welded; beams, plates and barrel halves are single forged and machined pieces.

## Clashes: small fixes in `pump` and `chamber` would make page 13 simpler
- **Chamber:** under the inner corner of the valve's flange its own actuator pad leaves 18 mm, so no M10 can go in from below. A clip nut and an M8 screw from the pump's side do that corner. With 35 mm free under that corner, both would go.
- **Pump:** the gas flange's three screws were turned to 90°, 210° and 330° in both files, so an ordinary key reaches all of them.
- **README:** the axle is 0.30 across only outside the side plate (|P| 0.635 to 0.90); inside it is a cone and a thread. The bottom rim and barrel top reach Q +0.44, inside the waist outline.

## Not proved
- [BT1](../../../game/rig-redesign/engine_cart.md) checks the geometry and support sequence. Confirm actual reactions, screw preload, lifting ratings and the seated seals under load before relying on the cart.
- The fuel elbow's two seals are stretched on before it goes in. The two seals on the pump's flanges are laid down before the chamber comes, so against the chamber they are checked at rest only.
- Leads and loom are stiff in the drawings. The two outside leads are checked in place, not on their way in, and so is the loom's snap into its clips.
- Bending of the whole box, heat, air flow and shaking were not calculated. Weights are sampled, 5% or so.
