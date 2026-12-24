# Image run: chest concept sheets CH-01

Make four sheets with the built-in `image_gen` tool, then stop. This file is the whole brief: read
no other project documents or skills except the imagegen skill. No CLI or API-key fallback, no
network, no git, no other agents. Write only in `design/torso/images/`.

## Attached references, in order

1. `turnaround-v3`: the approved robot. **Authority for the design.**
2. `three-quarter-v3`: the same robot from below.
3. `style-sheet-v3`: surfaces and colours.
4. `ch01-proportion-guide`: flat front, side and back drawn to scale. **Authority for proportions.**
   Image 1 draws the chest about a third too deep; follow image 4.
5. `pv01-assembled`: page style, and the two waist bands the chest sits on.
6. `pv01-armor`: exploded page style.
7. `lg01-structure-v3`: structure page style.

## Steps

1. For each sheet in order, send COMMON + SIZES + that sheet's prompt as one `image_gen` call, with
   the images it names. Sheets 2, 3 and 4 also use your chosen sheet 1.
2. Look at the result at full size against the sheet's **Check** line and image 4. Correct it with
   an edit of that image: **at most two corrections per sheet**, worst fault first (proportions,
   then counts, then labels). Say what to change and what to keep. Stop early if it passes.
3. If the service refuses a prompt, retry it once unchanged, then once in plainer words. Refusals
   don't count as corrections.
4. Choose the best version of each sheet; it need not be the last.
5. Generated files land in `~/.codex/generated_images/<this session>/`. Only read there. Convert
   each chosen image to JPEG, quality 92, same pixel size (Pillow, or
   `sips -s format jpeg -s formatOptions 92 IN --out OUT`):
   `ch01-assembled.jpg`, `ch01-armour.jpg`, `ch01-structure.jpg`, `ch01-waist-options.jpg`.
   Put no PNGs or unchosen drafts in the project.
6. Save every prompt sent, word for word and in full, as `prompt-ch01-<sheet>-v1.txt`, `-v2.txt`,
   `-v3.txt` (`-refused.txt` for a refusal), where `<sheet>` is `assembled`, `armour`, `structure`
   or `waist-options`.
7. Write `notes-ch01.md`, at most 40 lines: per sheet, the chosen version, the images used, each
   Check item as pass or fail, and faults left. No home-folder paths or personal details.
8. Reply with the file list and faults left. Stop.

## COMMON

Original 18-metre industrial robot, our own design. White 1536×1024 landscape page, thin navy frame
with registration crosses, bold dark title at top left over a small tracked subtitle, navy technical
capitals, thin blue leaders ending in a dot on the named part. Crisp industrial-design render, soft
studio light. Satin warm off-white #D2C8BC plates, gunmetal #4C4C4B frame, safety ochre #D4861D on
about a tenth of the surface, a few tiny plain bars of red #C2332A. Flat faceted plates, chamfered
edges, few deep panel lines, hex bolts in recessed wells grouped at corners, light edge wear. No
known robot or character design, no logo or emblem, no paired horizontal chest slots, no blue or
yellow panels, no scenery. Print only the text listed, each once, spelled exactly.

## SIZES

Millimetres; heights are above the ground. Match image 4.
- Chest: 4800 wide at its widest (height 14800), 2850 from rear plates to front face, 4320 from
  chest seat (11300) to collar top (15620). From the front slightly wider than tall; from the side
  its depth is only 0.6 of its width.
- Two pectoral plates, one large angular piece each: the dominant mass, widest and furthest forward
  from 13100 to 15350, front almost upright. Below 13100 a short facet tucks back and in to 12600;
  then the dark frame narrows fast to 2100 at the seat.
- Between them one opaque gunmetal sternum hatch, 1250 wide, 12800 to 14700, hinged on its TOP edge,
  a recessed ochre pull at top and bottom. No window.
- One intake per pectoral, upper outer half: leaning four-sided ochre frame 800 wide × 1150 tall,
  exactly three upright gunmetal louvres.
- Low gunmetal collar, 15350 to 15620, around the head opening; one off-white centre plate below it,
  above the hatch.
- Three off-white abdomen segments, 12100 down to 10900, 1900 wide at the top to 1300 at the bottom,
  each lapping over the one below, dark gaps at both sides.
- Two separate gunmetal waist bands, 2200 wide × 1600 deep: 10860–11250 and 10400–10700. Nothing
  crosses the dark gap between them.
- Each side: an open dark shoulder bay 1900 front to back, between the pectoral's side return and the
  rear plate, holding one round socket 960 across, open downward and outward. Socket centres 4900
  apart at height 14400.
- Back: three off-white plates side by side, centre 1200 wide, one long upright vent slot in each
  side plate. Closed off-white backpack 2400 wide × 2800 tall, 11300 to 14100, reaching 1000 behind
  the rear plates, hinged along its top, two round bronze-lined nozzles low down.

## Sheet 1: assembled (images 1–5)

Title "CHEST", subtitle "CH-01 | CONCEPT REFERENCE". Left: large low front three-quarter hero like
image 2, seen from the robot's right, with the empty right shoulder bay and socket visible. Right:
FRONT, SIDE (front faces page right) and BACK, all three at one scale, never overlapping. Every view
runs from the collar to the lower waist band. Backpack fitted, visible in SIDE and BACK. No head,
arms or hips drawn solid. In FRONT, SIDE and BACK only, show the neighbours as thin dashed light-blue
outlines with no fill: the lower head sitting down in the collar so no neck shows, and the boxy
shoulder armour over each socket, 13300 to 15500, 7240 across both.
Captions "ASSEMBLED", "FRONT", "SIDE", "BACK". Dimensions: "4800" across the widest chest in FRONT;
"2850" from rear plate to front face in SIDE, without the backpack. Height leaders beside SIDE:
"COLLAR 15620", "SHOULDER 14400" at the socket centre, "CHEST SEAT 11300" at the top of the upper
waist band. Labels: "PECTORAL PLATE", "CHEST INTAKE", "STERNUM HATCH", "COLLAR", "ABDOMEN SEGMENTS",
"SHOULDER SOCKET", "BACKPACK", "WAIST BANDS". Footer "DIMENSIONS IN mm".
**Check:** SIDE depth 0.6 of FRONT width; 2 pectorals, 2 intakes, 3 louvres each, 1 hatch, 3 abdomen
segments ending on the upper band; bands separate; sockets at 14400, level with the upper hatch.

## Sheet 2: armour (sheet 1, images 3, 4, 6)

The same chest exploded. Title "CHEST ARMOUR", subtitle "CH-01 | EXPLODED CONCEPT REFERENCE". Each
piece large, separated by white, drawn exactly once, none left on the core; short dashed blue removal
arrows. Left two thirds, front three-quarter: a plain dark bare core with, pulled straight forward,
two mirrored pectoral plates (taller than wide, side return), an ochre intake frame with three louvres
in front of each empty pectoral opening, the hatch swung up from its top edge with a curved arrow,
the collar centre plate, a dark under-chest panel, and three abdomen segments in a stepped column.
Above the core, two collar halves lifted straight up. Right third, seen from behind: three rear
plates pulled straight back. No backpack, waist bands, head or arms.
Labels: "PECTORAL PLATE ×2", "INTAKE FRAME ×2", "STERNUM HATCH", "COLLAR PLATE", "COLLAR HALF ×2",
"UNDER-CHEST PANEL", "ABDOMEN SEGMENT ×3", "REAR CENTRE PLATE", "REAR SIDE PLATE ×2".
**Check:** exactly 15 pieces: 2+2+1+1+2+1+3+1+2; hatch hinged at the top; pieces match sheet 1.

## Sheet 3: structure (sheet 1, images 3, 4, 7)

The bare chest frame, no armour, no off-white. Title "CHEST STRUCTURE", subtitle "CH-01 | CONCEPT
REFERENCE". All gunmetal box sections, bolted joints, open space between members. Left two thirds:
large front three-quarter, slightly raised.
- Rear spine: two upright lower limbs 2400 apart, one header beam across them at 12800, one central
  column from the header up to 14850. Never a central post below the header.
- Two angular side frames, open not solid: feet 1700 apart at the seat, leaning out to 3100 at the top.
- One straight shoulder crossmember behind, at 14400, bolted at each end to a short arm that comes
  forward to a socket cup. Two cups, 960 across, open downward and outward.
- Two slim diagonal front ties leaning toward each other at the top.
- Low neck bridge on the column with one short round spoke.
- Flat waist flange 2000 × 1500 with four bolts, on the upper waist band.
- The middle is empty: a dashed blue box, 1400 wide × 2200 tall, marks the cockpit space.
Right third, framed inset: the same frame from behind, showing the open 1300-square portal under the
header, the bolted crossmember ends, two backpack hinge roots high up and two latch roots low down.
Labels: "REAR SPINE", "SIDE FRAME ×2", "SHOULDER CROSSMEMBER", "SHOULDER SOCKET ×2", "NECK BRIDGE",
"FRONT TIE ×2", "WAIST FLANGE", "COCKPIT SPACE". Inset: "CORE PORTAL", "BACKPACK HINGE ROOT ×2",
"BACKPACK LATCH ROOT ×2". Dimension "4900" between socket centres.
**Check:** portal empty; 2 side frames, 2 ties, 2 sockets, 1 crossmember; inset matches the main view.

## Sheet 4: waist options (sheet 1, images 1, 4, 5)

Two large FRONT close-ups side by side at one scale, from the pectorals' lower edge to the tops of the
hip guards in image 5. Title "CHEST TO WAIST", subtitle "CH-01 | OPTIONS". Everything identical except
the abdomen. "A": as sheet 1, three lapping segments end on the upper waist band; the gap and lower
band stay fully visible. "B": two lapping segments end on the upper band; the third, 1200 wide × 300
tall, is bolted to the LOWER band just above the hip guards, with the open dark gap between the second
and third. Captions "A" and "B" only.
**Check:** nothing crosses the gap in A or B; three segments in each.
