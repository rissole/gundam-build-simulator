# Arm bone

[bone.py](bone.py), [bone.csv](bone.csv). Pictures: [apart](bone-apart.jpg), [together](bone-together.jpg). One. 177 pieces, 53 part numbers, 16 pages, about 24 minutes of handling, about 760 kg by the kit’s weight sample.

**How it works.** A crane jib or an excavator arm is a box like this: thin plates kept square by ribs. The ribs' **tabs** stand in slots of all four plates; pins and screws keep the plates from moving off them. The **neck** pulls from inside, its square foot under the thick **neck plate**. The **ball** uses two identical AR-164 half shells, each 676 × 676 × 338 mm, clamped between the neck's shoulder and a nut, with one long key against turning. The **foot rib** is thick because the motor lugs and the foot flange are screwed into it.

## Pages

Build through the cable on two cart trestles, with the bone resting on its rear plate. Leave the cap off until the drive is seated on the mast. Use the bay jib for AR-152 and both AR-164 halves. The game allows two-hand carries for the 41–60 kg plates and flange (AR-153 and AR-156 through AR-159). Keep the removable support until the flange bears, then drive both pins before tightening the eight screws. The plate edges need a geared hand wheel and a positive lock at each quarter turn on the trestles. Lock the box rear down again before installing the foot. Verify this attachment with Workshop before implementation.

| Page | Pieces | Control | Joint | Held until then by | What you see |
| --- | --- | --- | --- | --- | --- |
| 1 Neck | 8 | Slide on | Shoulder, four M16, two pins | It lies in blocks | A bright neck through a thick plate |
| 2 Rear plate and ribs | 5 | Slot in | Tabs in slots | The slots | Walls stand up like the ribs of a boat |
| 3 Side plates | 10 | Mallet | Cross pins through the tabs | The ribs' tabs | Pins end level with the plate |
| 4 Front plate | 13 | Bolts | Tabs, M10 into the plates' edges | It lies on its tabs | The box closes |
| 5 Plate edges | 8 | Wind the cradle | M10 side and rear screws | Locked cart trunnions | The bone rolls to expose each edge |
| 6 Foot flange | 11 | Pin and torque | Two pins and eight M12 | Its two pins | A square foot with recessed screws |
| 7 Motor lugs | 15 | Hook on | Saddles over three corners, M12 | Your hand | Two of the three are the same part turned over |
| 8 Bushes and motor pins | 15 | Press | Pressed bronze, spring rings | The press fit | Yellow pins turn with a finger |
| 9 Ball | 10 | Wind on | Key, three pins, nut with a lock screw, screwed cap | The neck | Two bowls become a ball 0.676 across |
| 10 Lifting lugs | 10 | Torque | M12 | Your hand | Two ochre lugs |
| 11 Bracket ring | 9 | Hold and bolt | Eight M12 into the outer plate | Your hand | A ring outside the bone |
| 12 Pauldron ears | 10 | Hook on | Four M12 per ear | Your hand | One ear in front and one behind |
| 13 Cap blocks and thread sleeves | 14 | Drive in | Long M8, press fit from behind | Their screws | Four yellow threads look outwards |
| 14 Junction box | 17 | Click in | Snap on a rail, glands with nuts | The rail | Five clamps side by side |
| 15 Arm cable | 15 | Thread through | Grommets, clips, screw collar, squeezed seal | Its own stiffness | The yellow plug is parked on the bone |
| 16 Cap | 7 | Quarter turn | Five quarter-turn screws | It sits on the blocks | Drive and box disappear |

At ball height 3.00 m, mount the roll ring, walk it in, return the bar, bolt on the drive and connect its lead. Close the cap before lifting the ball to 4.50 m for the lower bone. Keep the arm plug clipped through the flight to the chest.

**Lower bone.** Install its top plate before the blade. At ball height 4.50, the 20 mm plate seats at h 2.76 m and the screw heads bear at h 2.74 m. Slide it up the last 350 mm, then drive eight H-16045 screws from below. The check uses the plate envelope and Ø36 tool clearance at the ring’s eight tapped holes. Build the lower bone around this joint and repeat with actual plate holes, fixture, driver and blade.

## What moves

Nothing inside. The motor pins turn in their bushes. The ball turns in the chest's socket.

## Ready-made

**Wire clamps** (sprung contacts in plastic) and the **arm plug** (sealed contacts). Both smaller than a fist. The two thin M20 gland nuts are AR-187. The thicker N-20 nuts used elsewhere would foul the clamps. The motor pins share the chest’s Ø52 × 1.6 mm R-40 spring rings.

## Fit (`bone.py more`)

- Check the complete bone with both ears, installed junction box, parked cable, cap and roll ring against the socket and C-bridge at 96 stations up the 1.13 m entry path. Include both hands’ parked retaining halves and remove the dust cap and upper pins. The box and screw heads reach 0.216 m from the arm axis between t 0.45 and 1.04, excluding the lifting lugs and bracket fixtures.
- Probe all four M24 sleeve bores and outside driver paths. Check the assembled drive as it moves inward and down, then the lead, cap and each fastener on its way in. The drive foot must clear the flange edge, and the lead must pass through the bore of the rear gland.
- [Shoulder motors](motor.md) turn together with their eyes while each inner ball stays on its pin. Run `motor.py more` against the actual lugs, bracket, laid cable and cap in the 52 sampled shoulder poses.

## What others need

- **Roll ring:** the flange's underside is t 1.58, flat inside radius 0.17 too. Eight M16 threads, 30 deep, on radius 0.21, first at 22.5°, **from below only**: from above the box and the lugs are in the way. Four M10 threads, 25 deep, on radius 0.322 in two flange corners: 131.5 and 138.5° for the fixed stop, 311.5 and 318.5° for the click pin. Hole Ø0.16 through flange and all ribs.
- **Roll drive.** The fixed post carries the motor on four M8 screws. The drive axis is e 0.33, f 0 and the cap opens to f ±0.12, e 0.46. Route the drive lead through the rear gland at f −0.045. Route the [forearm lead](lines.md) from the forward gland back through the separate Ø14 bore at f +80 mm, t 1125 mm in AR-157, before closing the cap. Fit the grommet while the plate is accessible.
- **Pauldron:** four M24 thread sleeves as in the README. Ears f 0.31..0.41, t 0.745..1.215.
- **Chest:** the cable is 1.6 long from the junction box; 1.0 of it is parked on the front plate, against 0.8 straight from its hole to CH-849. The slack over the ball's whole range is not checked.

## Not proven

Strength, and the weight, which is a sampled figure. Threads are plain rods. The hoses' way from the chest into the box isn't drawn: the neck has a bore of Ø0.08, less than the Ø0.16 below it. The cable is soft and drawn at rest only; its way through grommets and ribs is a planned pass in `fits`. Check terminal access, player reach, real load support and the final cable path in the mounted build.

## Cart build in the workshop

Follow whole.csv rows 1–16. Of 177 bone pieces, reserve six for the lid and seven for the cap. Add the return grommet before closing the front. That puts 165 pieces on the first trip. Use the lower shelf beneath the finished finger at the west end of aisle 5 for small stock. Collect consecutive matching small parts for one face together. Fit each separately. Stage long plates and castings beside the two trestles in the cart bay. A bay jib over that rack can reach the neck and both bowls without rolling the chest hoist through the bay.

Use the rear pad and a removable foot support until the flange bears. Wind the box in quarter turns with a geared wheel. A detent catches each face and the wheel must return to rear down before the flange. The existing mast cart supplies the box and simple meshes and temporary castings. Replace its complete display with those same pieces, individual fasteners and AR-351 as fitted. Leave the lid off. Use the existing push bar, jaws and chain through the upright stop at 3 m. Keep Arm mast's supplied load and the delivery stages independent.


On the edge page the ledger groups screws by drawing. Fit the same eight seats in face order, using the left, rear, right and front stops. The last turn restores rear down. The support cam rises by the extra half-width of the turning square. The free end of the cable follows the kit centreline during the pull, with an approximate loose tail. Regenerate game hardware from the arm ledger with `blender -b -P game/workshop/tools/author_bone.py`.
