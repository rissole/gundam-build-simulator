# BPbed · Model brief

This brief is self-contained. Don't open AGENTS.md skills, workshop state or other docs unless named here. Local assigned Codex run only. Build the equipment for one empty chamber bed and two independent receivers. Leave the old bed, room, crane, shared kit, robot models and game code alone. Use the allocated Blender slot only, foreground headless commands under five minutes with trimmed logs. Check the weekly probe before work and commits. Stop for PAUSE, an unavailable or expired reading, a checkpoint or ≤20% remaining. No rendering or publishing.

## Form

A low open ladder of paired steel channel rails with nested polished crossbars. Slate boxed transoms with dark webs, chamfered ends, bright wear plates, exposed bearing bosses and matching bolt patterns. Yellow at sliding edges, locks and the working grip, graphite rubber at hands, narrow steel treads and bronze hubs. Show separate pressure travel and brake, a pin in the catch drive and a distinct lens per proof. Use the existing kit palm hardware and fittings. No words, painted load circles, false deck or disc blocking the bore.

## Interfaces

Dimensions in **workshop metres** X east, Y up, Z south. Map to Blender (X,−Z,Y). Export GLB back to workshop. Keep the scene in place with a separate movable parent per saddle. Use the commissioned raised, pinned, loaded state as rest. Every motion has a node with a real pivot and a named mount or hand point. Merge only within a rigid carrier. This is installed shop equipment, no CSV parts consumed. One charged bell per saddle, 620 kg dry allowance. The BP-275 lip is the interface. BP-276 is the only new part on b12 and stays with its bell. No bell in this export.

| Families | Quantity and placement | Finish and motion |
| --- | --- | --- |
| Rails, posts and controls | 2 × 4.73 m, x .06–4.79, centres z1.28 and 2.90, width .12, y.48–.56. Two jacks each. Palm at west end south, shaft alongside | Slate rails, steel telescopes. Rise over 4 s beside old bed. Then pull a separate grip .300 m to extend all bars |
| Telescopic bars and seat pins | Six axes across z, one at each tread x. Extend above y.48. Leave old stools and guides untouched under y.46 | Slate receivers, nested steel channels, yellow locking tips and locating pins. All stay on floor |
| Saddle R and L | Base y.56–.62, one fore and aft head joined by keyed telescopic ties per side. Two guides and four sockets each | Steel lined sockets flush at (.62 high), x=2.425 ±1.345 then ±.67, z=2.085 ±.62. Clear straight Ø40 fingers. Left saddle can stay on bed as right accepts its bell |
| Stations R0, R1, R2 / L0, L1, L2 | Bearings 30°,140°,240° / 40°,150°,300° in inclined bell axes | Ø80 steel wheels with 2 mm crown at radius .800. Axles radial. Spring support, pressure indicator and separate rim brake per station |
| Dog, shoe and guide | One per station, shaft and spring grip per saddle | Yellow axial dog and radial slide, sprung lateral tyre and pivot to fold below tread. Keep parts together on each moving head |
| Feet and travel interfaces | Two per side at x .545 or 4.305 and z1.60 and 2.80 | Folded 320 × 220 mm steel pads, distinct guide and lift datums. Leave later spreader, extended leg drives, arm jaws and gantry chain to flight work |

Empty equipment parks flush or below floor in the two strips beside the bed. Split each saddle at the centre and carry its north and south heads on the rising rails. Stow dogs folded. Slide heads in as crossbars extend, key and pin each pair before loading. Check x.06–4.79 z1.20–2.98 throughout. Clear the chamber deck z1.49–2.61, the parked mallet at x2.07 and all stools. Only the two joined saddles travel. Keep the travelling pair inside x.220–4.630, z1.220–2.950. No common cross shaft in flight.

| Side | Mouth centre X,Y,Z | Yaw, rake, roll in Blender degrees | Downward 200 mm guide stroke in workshop mm |
| --- | --- | --- | --- |
| R | 3.769943124, .800003084, 2.085000961 | −100.99120, −6.53847, −2.21096 | −11.913, −198.551, +20.869 |
| L | 1.080190269, .800082897, 2.085682751 | 101.14904, 6.56909, −2.19294 | +11.929, −198.541, +20.952 |

Use Rz Ry Rx about the mouth. A point at radius r, angle a, original table height h in mm starts in Blender mm at (r cos a, r sin a, 1825−h). Put the wheel contact on the lip at h1825. In table mm the folded dog must enter clear of the bore. Raise the upright at r680–710, t ±8. Run the nose to r742, h1735–1751 over the r739–742 strip. Press a vertical-axis roller against the inner wall r738.5. Retract for landing. Keep capture with 1 mm axial float during a full forward lap. Hold pressure and leave the brake on between pulls. Limit rim speed to 35°/s. Re-clamp at index. Before releasing for final engine engagement retract nose and guide inside r710, then fold below tread.

End the jack sleeves at y−.520 to clear the ram shoulders in stow. Withdraw each saddle key below the third channel roof before retraction. Nest the two leaves in side channels and keep the tongue inside r735 below the steel shoe. Mount the catch index pins on the inboard ends in offset bores 26 mm above each shaft. Move each pin 14 mm along its own local X toward the centre before the shaft turns. Use 15% of opening travel for the pin, then the balance for the grip and slides. Reverse to capture.

Both completed bells leave on their own locked saddles under a common spreader. Transfer by (10.575,11.00871,26.57181) and extend feet .59871 below .560 to meet arms at 10.970. Lock pads with later jaws. Each pair of heads must lower independently .200 m on its own axis with feet fixed. After the turn unloads the treads, folded catches must stay within 5 mm of the highest lowered tread.

## Evidence

Use one build round, then targeted fixes for failed checks. Run existing rig kit constructors and export, with sharp edges and weighted normals. Save source, generator, GLB, node and motion manifest, measured fit record and ≤15-line checkpoint in models/rigs/bell-bed/. Compare actual export with source transforms. Check motion stops, storage, reach, pressure, guide, roller and dog contacts, full lap, collar withdrawal, socket, leg and guide envelopes. Run python3 -B design/game/rig-redesign/bell.py for receiver evidence. Distinguish measured solids, allowances and work deferred to gameplay. Check external resources and private paths. Return local commit, paths, counts and worst gaps. No edits to other outputs.
