# Skeleton: ribs, spine, shoulder beam

274 pieces, 67 part numbers (46 made parts, 21 kinds of screw, pin, washer and nut), 29 pages, about 69 minutes by the kit's count. CH-201..284: [parts list](skeleton.csv), [source](skeleton.py), [interfaces](README.md).

![Growing round you](skeleton-grows.jpg)
![Pulled apart, in three parts](skeleton-apart.jpg)
![Together](skeleton-together.jpg)

## How it works

- **Four ribs** carry everything down to the base. Each leans out, bends at a cast knee and goes straight up.
- **The spine** is a low bridge (the header) with a column on it. Both are hollow, for the cables from the backpack to the neck.
- **The shoulder beam** takes the pull of the arms, backpack and head: a closed box with webs, solid where the shoulders bolt on.
- **The top bands and front rail** tie the ribs together over your head. The crane lifts the chest by four posts on the bands.
- **The front ties** stop the open front from leaning.

## The build

You stand on the chest's own deck, level with the floor, unless the page says otherwise.

| | Page | Control | What goes on, and its joint | What holds it until then | What you see |
| --- | --- | --- | --- | --- | --- |
| 1 | Rib feet | Hoist, then mallet | Four equal blocks over the base's tenons; a drift pin each | The tenon | Each pin's cone nose draws its foot down |
| 2 | Spine header | Crane, then bolts | Two halves; M24 down, M16 into the rear feet | The base's dowels | A low bridge with two round holes |
| 3 | Leaning ribs | Slide | Four open channels; a cross pin each | The foot's spigot | A claw of leaning ribs |
| 4 | Knees | Hoist, then bolts | Four knees | Their spigots | The ribs bend upright |
| 5 | Rear forks | Crane | Two forks; a cross pin each | The crane, then the knee's spigot | Taller than you, an open step at the back |
| 6 | Spine foot | Bolts, set in by crane | One hollow block across the header's joint | The trough round it | The gap closes |
| 7 | Spine column | Hoist, then bolts | The right side; two rungs and the head, 116 kg, let down from above and screwed onto it; then the left side | Rungs: snug between the side's lips. Head: the floor hoist, on an eye in each tongue | A ladder with two tongues |
| 8 | Shoulder beam (floor stands) | Pins, parts by hoist | Channel, end blocks with long pins, webs, neck pad | Snug fits; the neck pad by the floor hoist until two screws are in | A long trough, open back up, fills up |
| 9 | The beam comes over | Crane | The beam, straight down | Forks and column take it | 3.4 m of steel lands round you |
| 10 | Wedges | Mallet | Two, through the tongues, from behind | Friction | The last gap closes |
| 11 | Rib caps | Bolts | Two caps; M20 through strap, beam and cap | Their weight | The rear half stands by itself |
| 12 | Front ribs | Crane, then slide | Two square posts, a cross pin each; their heads | The knee's spigot | The front stands |
| 13 | Beam back | Bolts, hung by hoist | Two equal plates, one turned over, each on two eyes of the floor hoist | The hoist, until two screws are in | Wedges shut inside |
| 14 | Backpack rails | Hoist, hang on | Two rails, M20 | Their hooks over the beam | They hang while you bolt |
| 15 | Band floors | Crane, set down | Two flat bars, front rib to back rib | A ledge at each end, a block behind each | A flat bar a side; the bands will shut them in |
| 16 | Top bands (floor stands) | Bolts, bands by crane | Four lugs on top, here because their screws look up, 2.5 m over the deck once the band is on; two M12 × 40 down through the foot of each | Both bands lie upright across the two stands the beam has left, their middles between them, 0.10 apart | Two blocks on each band |
| 17 | Bands on | Crane | Left and right band; a pin behind | The blocks inside | Front and back become one |
| 18 | ~~Cable line (test)~~ | | Left out of the game (30 Dec 2026): it builds nothing. The pull comes with the real cable, page 1 "Neck cable" of [the core dock](dock.md), so its holes stay clear | | |
| 19 | Lifting brackets | Bolts, hung by hoist | Four, 81 kg each, tongue through the band, over its floor | A strap, then the slot. For the front pair the hoist stands in front of the chest, for the rear pair behind it. It rolls straight in with the bracket 0.30 short of its slot, then you turn it 16 degrees outwards and the tongue swings into the slot. 0.10 clear all the way, the bracket 0.07 | Four arms reach in |
| 20 | Front rail (floor stands) | Hoist, push together | Two equal bars in two straps, half lapped, when the bands have left the stands; a riser clasped over each end; all six screws from above, waist-high | Each bar lies balanced on its own stand; a riser hangs by its upper jaw | One long bar, a dark clasp at each end |
| 21 | Rail on | Crane | One pin a side through band, head and riser | Its tongues | The cockpit's gateway |
| 22 | Rib covers | Bolts | Four covers | The first screw | The ribs close |
| 23 | Rail blocks | Mallet | Six blocks, six pins | A snug fit | They vanish into the rails |
| 24 | Backpack pads | Hoist, then bolts | Covers, bent over the rails' tops, keys, four pads | The key | Four dark lips to hang things on |
| 25 | Lifting posts | Crane, then wind | Four posts, 85 kg each, on one magnet; nut and split pin below | The smooth top of the bracket's hole, 40 mm deep; then their thread | Four bright posts |
| 26 | Spine covers | Bolts | Column plates; header lids, set down beside the column and pushed in under its screw heads | The first screw | One clean shape |
| 27 | Front ties (bench) | Screw in | Two bars, turnbuckle, two lock nuts, twice | The bench | Both bars creep in |
| 28 | **Ties on, much later** | Hoist, then bolts | Each tie into its two notches, a flush M24 at each end | The hoist, until both bolts are in | 2.6 m of steel leans in your hand |
| 29 | Wind the ties | Wind | Both turnbuckles to the stop, then their lock nuts | The bolts | The frame is square, the way in shut |

**Page 28, the front ties, waits for the cockpit** to be ridden in; the order on [the direction page](../direction.md) holds that wait.

**A tie weighs 158 kg, so the floor hoist brings it, one at a time.** One 50 mm strap goes round the turnbuckle and draws up against the upper bar's shoulders, 0.1 m above the tie's middle: it hangs nearly balanced, foot down. Lower it in front of the opening, lean it to its slant by hand and press it back into its notches; both take about 5 kg of push, worked out by hand. The strap runs up in front of the front rail. `sling` in [whole.py](whole.py) tries tie, strap and hook against the whole chest from 0.6 m in front to home, both sides, the strap with 20 mm of air. The hoist's mast isn't tried there.

Pages 8 and 27 can be done at any time. Tools: torque wrench and mallet.

## What stops a mistake

- All four feet, channels and knees are the same, so any corner is right.
- Rail halves and back plates fit either side, one turned over.
- The bands are truly left and right: their slots face the cockpit, or the brackets won't go in.
- The left-hand lock nut and its bar have a groove.

## Ready-made

Nothing. Feet, knees, spine foot and column head are castings; the rest is plate, bar and tube cut to length.

## What others need

- **Base:** the rear drift pins go in from behind, through |X| 1.09..1.13, Z12.48..12.52, Y−1.10..−0.82, where the spine leg stands. The base has that spot open today; it has to stay so.
- **Dock:** cables run from the header's front and rear holes (|X| 0.35, Z12.82) through the spine foot, up the rungs and out of the beam's top at (0, −0.90), Ø0.10. That last hole is new.
- **Chest front:** its two M24 bolts a side screw into the front wall of the front ribs, at (1.55, 13.85) and (1.60, 14.30): 30 mm of thread. The knee's nose is stepped, so the lower bolt's tip clears it.
- **Back plates:** two spare M16 holes a side behind, |X| 1.25, Z12.77 and 12.89, could steady their feet.
- **Workshop:** two stands beside the lift, **tops 0.85 up**, 0.20 along the beam and 0.70 across, **their middles 0.787 either side of the middle**: that is right under each rail half's weight, so the first half lies still alone. They carry the beam (3.06 m, 3.4 m with its end blocks) and later the rail (3.16 m). The beam lies on them on its front, **open back up**: only so does the floor hoist reach over the neck pad, and at 1.0 its mast would hide the hook. The crane then turns the beam upright in its two straps. The hoist brings end blocks and neck pad on two M12 eyes each, the rail halves in two 50 mm straps, 0.195 either side of their middle and clear of the stand. Beam, bands and rail use the stands in turn: `bands` waits for `land`, `railbuild` for `bandpins`. The front rail goes on, and the backpack pads, only after the brackets: they would stand in the hoist's way. The neck keeps its trestles, whichever comes first. Next longest: rails 1.95 m, bands 1.93 m. A tie is two 1.3 m bars until it is screwed together, then 2.6 m. Crane and floor hoist: the "carry" column of [the parts list](skeleton.csv). Drawers: 22 kinds, 192 small pieces.
- **Modelling:** the drawings don't show holes, slots and notches; the source has them. The tie's notch in the rib feet and rail matters most.

## Not proven

- Strength, above all the 38 mm bracket tongues and M36 stems that lift the whole chest.
- The drift pin is straight with a cone nose, not a taper pin, so that one foot fits all corners. The tie's notch leaves only 10 mm of steel in front of the tenon's top 15 mm.
- Reach is 1.7 m at most from floor or deck, by distance and by which way a head faces. What stands in between wasn't checked.
- Eleven of 29 pages are bolts, and a twelfth ends in them. None are neighbours, but it may still feel like many.
