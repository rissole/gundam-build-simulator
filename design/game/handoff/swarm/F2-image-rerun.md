# Image run 2: chest sheets CH-01, three redrawn

Make three sheets with the built-in `image_gen` tool, then stop. This file is the whole brief: read
no other project documents or skills except the imagegen skill. No CLI or API-key fallback, no
network, no git, no other agents. Write only in `design/torso/images/`.

The first run got the plates right and the shapes wrong. This time each sheet has a **guide page**
drawn to exact scale with its labels in place. You repaint that page; you don't lay it out again.

## Attached references, in order

1. `ch01-guide-assembled`: page and geometry for sheet 1.
2. `ch01-guide-armour`: page and geometry for sheet 2.
3. `ch01-guide-structure`: page and geometry for sheet 3.
4. `ch01-assembled`: the first run. Copy its plate surfaces, ochre intakes, hatch pulls and title
   lettering. **Its shoulders, collar and heights are wrong.**
5. `three-quarter-v3`: the approved robot. Copy its feel and its layered dark shoulder gaps.
6. `style-sheet-v3`: surfaces and colours.
7. `lg01-structure-v3`: how a bare frame is rendered.

## Steps

1. For each sheet in order, send COMMON + that sheet's prompt as one `image_gen` call, with the
   images it names, its guide first. Sheet 2 also uses your chosen sheet 1.
2. Put the result beside its guide at full size and go through the sheet's **Check** line. Correct
   it with an edit of that image, attaching the guide again: **at most two corrections per sheet**,
   worst fault first (shape and place, then counts, then labels). Say what to change and what to
   keep. Stop early if it passes.
3. If the service refuses a prompt, retry it once unchanged, then once in plainer words. Refusals
   don't count as corrections.
4. Choose the best version of each sheet; it need not be the last.
5. Generated files land in `~/.codex/generated_images/<this session>/`. Only read there. When all
   three are chosen, convert each to JPEG, quality 92, same pixel size (Pillow, or
   `sips -s format jpeg -s formatOptions 92 IN --out OUT`), replacing `ch01-assembled.jpg`,
   `ch01-armour.jpg` and `ch01-structure.jpg`. No PNGs or unchosen drafts in the project. Don't
   touch `ch01-waist-options.jpg`, the guides or `ch01_guides.py`.
6. Save every prompt sent, word for word and in full, as `prompt-ch01-<sheet>-v1.txt`, `-v2.txt`,
   `-v3.txt` (`-refused.txt` for a refusal), where `<sheet>` is `assembled`, `armour` or `structure`.
7. In `notes-ch01.md`, replace the Assembled, Armour and Structure sections and keep Waist options:
   per sheet, the chosen version, the images used, each Check item as pass or fail, and faults
   left. At most 45 lines in all. No home-folder paths or personal details.
8. Reply with the file list and faults left. Stop.

## COMMON

Repaint the first image, a plain block drawing of a page, as a finished industrial-design concept
sheet, 1536×1024. The first image fixes the page: keep the position, size, angle, outline and number
of every solid, every view, every label, leader, dimension and dashed line. The blocks are
placeholders for surface only: give them real plate thickness, chamfered edges, a few deep panel
lines, hex bolts in recessed wells grouped at corners, and light edge wear. Never move an outline,
add a view, add a piece or fill an open gap.

Original 18-metre industrial robot, our own design. White page, thin navy frame with small
registration crosses, bold dark title over a small tracked subtitle, navy technical capitals, thin
blue leaders ending in a dot on the named part. Crisp render, soft studio light. Satin warm
off-white #D2C8BC plates, gunmetal #4C4C4B frame, safety ochre #D4861D on about a tenth of the
surface, a few tiny plain bars of red #C2332A. No known robot or character design, no logo or
emblem, no paired horizontal chest slots, no blue or yellow panels, no scenery. Print only the text
in the first image, each once, spelled exactly.

## Sheet 1: assembled (images 1, 4, 5, 6)

The complete chest: large low front three-quarter hero, then FRONT, SIDE and BACK at one scale. Take
plate surfaces, intakes and hatch pulls from the second image; take every shape and place from the
first. What must read clearly:
- SHOULDERS. Between the pectoral plate in front and a thin upright off-white rear plate behind is
  one open dark bay, as deep as the arm. A single gunmetal cup hangs in it: a round dome on top, a
  thick ring at the bottom, the opening facing the FLOOR and tilted slightly outward, like an
  upturned bowl. A short straight square block joins the cup to the chest side. In SIDE you see the
  dome from the side with a sliver of the opening beneath, never a round porthole. Nothing off-white
  or ochre touches the cup, and no armour shell surrounds it. The bay may hold a little dark
  mechanical detail, but stays open.
- COLLAR. A separate low gunmetal ring round an empty head opening, 2100 wide, less than half the
  chest width. A dark deck slopes down from it to the tops of the plates. Not one wide dark strip.
- HEIGHT. From chest seat to collar top is 4320, nine tenths of the 4800 width. Don't squash it.
- BACK is as wide as FRONT. One dark upright vent slot on each side of the backpack, beside its upper
  half. Two bronze-lined round nozzles at its foot.
- WAIST. A dark square frame post stands a little proud at each rear lower corner. Three off-white
  abdomen segments, each lapping over the one below, end on the upper band. Clear white gap, then the
  lower band with its small dark window.
**Check:** cups open downward, in an open bay, in all four views; collar a narrow separate ring;
FRONT 4800 wide to 4320 tall; SIDE depth 0.6 of FRONT width; BACK as wide as FRONT; 2 pectorals,
2 intakes with 3 louvres each, 1 hatch, 3 segments; bands separate; every label and all five numbers
(4800, 2850, 15620, 14400, 11300) present.

## Sheet 2: armour (image 2, your sheet 1, images 6, 5)

The same chest with its armour taken off and set out in white space. The second image shows the
finished plates: each loose piece must be that plate, seen at the angle the first image gives. Left:
the bare dark chest body with its open shoulder bays, two downward-opening cups and an empty dark
hatch opening; show it as layered gunmetal structure, with no off-white left on it. Above it, the
collar ring as one piece. Middle: two mirrored pectoral plates with an EMPTY four-sided opening each,
the two ochre intake frames with three upright louvres below them, the collar plate, the gunmetal
hatch with its hinge along the TOP edge and an ochre pull at top and bottom, the dark under-chest
panel, three abdomen segments. Right: three rear plates seen from behind, a long dark vent slot low
in each side plate. No piece touches or overlaps another or the body.
**Check:** exactly 14 loose pieces: 2 pectorals, 2 intake frames, 1 collar plate, 1 hatch, 1 collar
ring, 1 under-chest panel, 3 segments, 1 rear centre, 2 rear sides; none overlapping; pieces match
sheet 1; body has no off-white; arrows point away from the body.

## Sheet 3: structure (images 3, 7, 6)

The bare chest frame, no armour, no off-white, no ochre. Render it like the second image: gunmetal
box sections, bolted joints, open white space between members. Left, the frame from the front
three-quarter; right, in the framed inset, the SAME frame from behind. Members, all in both views:
- Rear spine: two upright lower posts on low feet, one header across them, one thick central column
  from the header up. The square portal under the header is empty: no post, no brace.
- Two open side frames that lean outward as they rise, each a front post and a rear post joined by
  rails at the top, middle and bottom.
- One straight shoulder crossmember behind, with four bolts at each end where it meets a short
  square block that runs straight OUT sideways to a cup: round dome on top, thick ring below,
  opening facing the floor and tilted slightly outward. Never a tube facing forward.
- One rail across the front at the very top. Two slim diagonal ties hang from it, wide apart at the
  bottom and closer at the top. Nothing else crosses the front.
- A box-shaped neck bridge above the column with a low round flange and a short stud.
- A flat flange on one chamfered waist band.
Keep the dashed blue box that marks the cockpit space, complete, drawn over the frame.
**Check:** dashed box present; portal empty; 2 side frames, 2 ties, 2 cups opening downward,
1 crossmember; the ties also show in the inset; 2 hinge roots high, 2 latch roots low; the 4900
arrows end above the cup centres.
