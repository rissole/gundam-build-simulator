# Workshop parts kit · 0a

[Surface comparisons](output/board-style-match.jpg) · [Mechanical comparisons](output/board-mechanical.jpg) · [Board GLB](output/kit-board.glb) · [Item counts and dimensions](output/kit-manifest.csv)

**Source of record** is [kit.blend](kit.blend), Blender 5.2.3. The scene shows the gallery. Its collection instances point to editable models. The 34 reusable collections and 10 materials have asset metadata. Display plates, lights used for photography and sample installations are outside the asset list. The comparison boards use the approved v3 style tiles, LG-01 structure v3 and FA-02 structure. Approval is pending.

## Revision 2

The [original surface board](output/rounds/v1-board-style-match.jpg) and [original mechanical board](output/rounds/v1-board-mechanical.jpg) are preserved alongside the [revision 2 comparisons](output/rounds/). The joint tile separates the parts for inspection. The gallery also shows the assembled joint.

| Item | Changes | Triangles |
| --- | --- | ---: |
| Cylinder | Ø328 barrel, stepped collars, ten-stud end flange, two hose unions, octagonal gland nut, wiper and Ø190 chrome rod at default bore | 32,016 |
| Rod joint | Forged eye with spherical bearing and bronze seals, relieved fork cheeks, turned pin head, riveted keeper with pull loop | 14,976 |
| Spar | Chamfered hollow section, radiused side and top pockets, access bushes, weld toes and eight M24 fasteners per flange | 27,940 |
| Hose | Three diameters, ribbed guard on the large line, crimped couplings and bolted saddles | 33,296 |
| Harness | Four cable sizes, banded end fittings, lined P-clips and mounting plates | 40,496 |
| Bracket | Thicker webs, reinforced lug faces, dust lips and stepped feet | 10,772 |
| Bearing | Stepped journal, inspection rim, eight cap screws and recessed plug seat | 13,584 |
| Axle cap | Seal shoulder, bolted retaining ring and square-drive plug | 7,508 |
| Service | Manifold mounting flange, fasteners, cartridge gaskets and socket shoulders | 21,904 |
| Intake | Bevelled ochre lip recessed behind a chamfered opening in the sample armour | 2,512 |

The gallery GLB has **316,626 triangles** including the fixtures and both actuator settings. The 34 manifest rows total **266,476 triangles** with nested parts counted again. Route costs are for the supplied paths. Longer ribbed runs add geometry.

The material contract is unchanged. The shared PNG has more variation in dust and directional grain. The red pits channel is unchanged. Structural masks emphasize worn transitions and grime in recesses. The boards use lower exposure (−0.62 EV), a more neutral key and an additional soft reflection for the flat gunmetal coupon. The base colours and shader math are unchanged. The packed texture matches the sidecar, with a single **5.33 MiB** RGBA8 mipmapped budget.

## Using the library

Use File → Link or Append → kit.blend → Collection and choose a name below. Alternatively register this directory as an asset library. Link fixed details as collection instances. Append editable collections with **Instance Collections** off. If importing a single finish, use Material → K.*. Keep the same material datablocks across placements. Blender can suffix names when appending duplicates.

One Blender unit is one metre. Face details sit in XY with local +Z outward and +Y up the design. Lengths below and in the manifest are millimetres unless marked m. Place the collection origin on the mounting plane. A recessed insert needs a matching opening in the host. Use a Boolean difference on the plate, then break the cut edge. Don't cover the insert with an uncut plane. Leave room for the fastener tails. The sample collections in the file show seat depths and cuts.

| Collection | Placement and sizing |
| --- | --- |
| Return, Overlap | 1100 × 930 main skin, 32 thick, 80 chamfer, 155 return. Move corresponding loops on both sides to change length or width. Overlap shows staggered returns over a frame. Keep the edge profile when tracing a new plate. |
| Panel line | Run along X. Cut a 25-wide channel through the skin and fit the dark profile, 18 to the recessed bed. Scale X for length. |
| Well M24, Well M36 | Cut a regular octagon with circumradius 36.24 or 54.36 and first vertex at 22.5°. Align opening and lip at Z = 0. Includes seated hardware. |
| Hatch | Cut 840 × 870 with 65 clipped corners. The face sits 8 below the rim. Move the rim, seal, door edges and corresponding well groups together to change the outline. Keep the latch beside the moving right edge. |
| Grab rail | Shoes on 560 centres, four Ø26 holes at X ±280 and Y ±63. Allow 3 for the isolator. Sample pockets are 166 × 220. Change span by translating each end of the grip with its foot and fasteners. |
| Slot, Vent, Intake | Cut 92 × 460, 270 × 135 or 510 × 808 with 28, 18 or 46 clipped corners respectively. For Intake, chamfer the mouth 15, seat the lip 34 behind the face and allow 216 total depth. Keep the lips fixed when extending the straight sections. Repeat the blades for a wider intake. |
| Twin bells | 865 × 1440 surround, 184 clipped corners. Allow at least 440 behind the face. Two Ø550 exhaust lips on 630 centres. Scale uniformly or move complete bells and adjust the bay separately. |
| Bar, Caution, Warning, Unit | Red bar, CAUTION, HOT and grey 01. Bar origin is central. Letter origins are lower left. Offset 0.5 above the surface and scale uniformly. Use on flat facets. |
| Bolt M12, Bolt M24, Bolt M36 and matching Washer collections | Bolt axis +Z with shank into −Z. Coincident origins put the washer beneath the head. For a bare bolt lower it by the washer thickness. To change grip length move only the tail and lead-in loops. Fixed nominal sizes, plain shanks. |
| Eye, Clevis, Pin, Keeper, Rod joint | Shared pin origin, axis Z. Eye neck faces −Y, fork bridge +Y. Ø90 pin, Ø92 eye, Ø94 cheek holes. Keeper passes through the tail at Z = −130. Rod joint groups the four parts. Uniform scale as a set. |
| Cylinder | Base pin at origin, extension along +Y. Use the three controls below. |
| Bearing, Axle cap | Axis Z. Sink the Ø480 journal into the carrier with the rim at zero. The Ø410 retainer seats on the axle with its seal on the negative side. Size each uniformly to its shoulder. |
| Bracket, Spar | Bracket foot 460 × 330 at Z = 0, M36 on 370 × 240 centres. Sleeve axis X at Z = 239. Hollow spar axis X, length 1250. Move the 380-square end flanges, welds and fastener groups with the rail ends, preserving pocket clearance. |
| Service | 460 × 360 body with a 534 × 384 flange. Leave 132 behind the cartridge plane and 125 in front. |
| Hose, Harness | Edit the Bézier path. Hose has Ø68, 54 and 42 lines. Harness has Ø48, 38, 30 and 24 cables. |

### Variable parts

On the appended **Cylinder**, edit Object Properties → Custom Properties on **Stroke controls**. Bore, Barrel and Extension are metres. Native drivers scale the ends by Bore / 0.20, vary the pressure tube and exposed rod independently and translate the gland and eye. Pin span is Barrel + Extension + 2.35 × Bore. Defaults are 0.20, 0.66 and 0.40 for 1.53 m. The board also uses 0.175, 0.54 and 0.115 for 1.06625 m. To get independent settings, duplicate the complete hierarchy including its control and check the driver targets. Unmodified linked instances share the same settings.

**Hose** and **Harness** each contain a curve with a Geometry Nodes modifier. Move, extrude or tilt Bézier points on one continuous spline. Four mounts follow the interval from 12.5% to 87.5%. The fittings track both ends and extend about 68 mm past each endpoint. Allow 338 mm across the mounting plates. The mounting face sits 70 mm below the Hose path and 58 mm below the Harness path on the default straight sections. Use tilt to align the feet with the host. Keep the ends straight for the crimps and check clearances on tight bends or short runs. The groups realize their instances. On an export copy, convert evaluated curves to meshes and run `finish(mesh)` from [src/finish.py](src/finish.py) to add the mask and Detail UV layer. This is automatic for the board. For the cylinder use evaluated meshes and world matrices at the chosen settings, as in [src/export.py](src/export.py). Preserve the live library when baking.

## Finish contract for Godot 4

[Surface data](textures/surface.png) is one shared repeating 1024 × 1024 RGB8 PNG, also packed into the blend. Raw RGB8 is 3 MiB, 4 MiB with mipmaps. Budget **5.33 MiB total** for RGBA8 with a complete mip chain, 4 MiB without mipmaps. These are uncompressed estimates for one resident texture. Use a single shared resource in both renderers.

Use the material names below. Base swatches are sRGB. Convert once to linear or read the linear glTF baseColorFactor. The other columns are scalar factors.

| Name | Base | Metal | Roughness | Wear gain |
| --- | --- | ---: | ---: | ---: |
| K.Ivory | #D2C8BC | .09 | .41 | 1 |
| K.Frame | #4C4C4B | .64 | .47 | .62 |
| K.Ochre | #D4861D | .13 | .40 | 1 |
| K.Red | #C2332A | .06 | .48 | 1 |
| K.Chrome | #D6D4D0 | .98 | .11 | 0 |
| K.Steel | #898881 | .89 | .29 | .35 |
| K.Bronze | #B97A39 | .84 | .31 | .42 |
| K.Rubber | #202024 | .02 | .59 | 0 |
| K.Gap | #111116 | .18 | .68 | 0 |
| K.Grey | #777674 | .08 | .48 | .8 |
| K.Copper | #AA6840 | 1 | .38 | 0 |
| K.CoreGlass | #F59A0A | 0 | .25 | 0 |
| K.CoreGlow | #F59A0A, lit .6 | 0 | .6 | 0 |
| K.Glass | #CFDAD8, clear, 20% | 0 | .12 | 0 |
| K.BlueGlass | #12303F | 0 | .08 | 0 |
| K.Leather | #4A3024 | 0 | .60 | 0 |
| K.MotorGreen | #3A5E4B | .08 | .45 | .8 |

New models finish through [src/skin.py](src/skin.py): the same masks, with wear only on broken edges up to 7.5 mm wide, never across the narrow facets of a round. `skin(o, fine=True)`, for new models, keeps grain and wear in step with the part: one whose second longest side is under 0.18 m wears the picture, and its edge and corner widths, as if it were that big; a long slim part keeps the edge and dark corner widths of a big one, all of them from 0.4 m long (UV0 is scaled up; A holds the square of the share it shrank by, and lowers the relief here and in the game's shader, so small turned parts come out smooth). Without it a thumb-size part looks hammered. `chips=False` sets R to 0 and A to 0.98 at most: together they mean no bright chips or flecks at all, for red rubber, foam, belts and webbing. R 0 alone doesn't: accepted models have it in places. Parts over that size, and every model made before, are unchanged. It also makes `K.Copper`, `K.CoreGlass` (clear, 35%) and `K.CoreGlow`, which this blend lacks. In the power core "dark steel" is `K.Frame`: `K.Grey` is a pale paint, lighter than the gunmetal beside it. The copper is matched to the coils in the [approved heart picture](../../design/torso/core/images/heart.jpg): browner and softer than the ochre paint beside it.

**COLOR_0** is linear corner data. R is susceptibility to edge wear, G is cavity darkness (zero exposed), B is grime. A is one, except on small new parts, below. The masks follow convex transitions and concave corners with authored adjustments. Cavity is a local approximation, without baked shadows from neighbouring parts. UV0 is the Detail layer, projected on the dominant face axis at two repeats per metre. Sample surface.png as repeating linear data with filtering and mipmaps. The glTF exporter flips V relative to Blender image coordinates. Use the imported UVs with the supplied PNG.

The following is the Principled node calculation in linear space. P means Ivory, Ochre or Red. T means any finish with base metal below .30. The primer and polished colours use the same sRGB conversion as the base.

```text
(pits, dust, grain) = sample(surface, UV0).rgb
edge = pits + R * (P ? .39 : .345)
chip = gain * clamp(13 * edge - (P ? 12.17 : 12.25), 0, 1)
dirt = (.22 * B + (Bronze ? .38 : .22)) * dust + .56 * G
exposed = linear(T ? #494744 : #BBB5A8)
albedo = mix(base, exposed, chip) * mix(vec3(1), vec3(.075,.046,.025), dirt)
metallic = metal + (T ? .68 : 0) * chip
roughness = rough + (grain - .5) * (P ? .22 : .15) + .18 * dirt
```

Grain also drives Bump height with distance .0011 m × A and strength .22 (.025 for Chrome). In Godot use screen derivatives of the filtered height for the small normal perturbation. Clamp the final material inputs. **Replace the default vertex colour multiplication** when binding the shader. The GLB carries the mask, normals, UVs and simple material factors. The common PNG is a sidecar. Standard glTF viewers may tint the board with the mask and cannot reproduce the Blender shader automatically.

### Glass, leather and motor green

[The sheet](output/finishes-chest.jpg), by [src/finishes.py](src/finishes.py), in the boards' light with their front fill and one more strip, for the glass to mirror. `material(name)` in [src/skin.py](src/skin.py) makes all four; [the chest's part numbers](../../design/visual-design/chest-finishes.md) say what wears which.

- **K.Glass** is see-through, so each one is drawn on top of all that lies behind it. Use it for a few small whole parts with something solid behind them. Never paint it on some faces of a closed part: back faces aren't drawn, so you'd look right through the part.
- **K.BlueGlass** is dark display glass and **not** see-through. The cockpit's panes fill most of the pilot's view, where see-through glass would shade every pixel twice. A lit picture goes on the pane itself: behind 80% dark glass only a fifth of its light would come through. It has no dust or grain, in the game by a plain picture in place of surface.png.
- **K.Leather** has the kit's dust and grain and never chips.
- **K.MotorGreen** is a paint that chips as K.Grey does. For small sealed electric things only: big motors stay gunmetal.

## Review and repeatability

The manifest reports evaluated triangles for each asset including any nested hardware. Adding those rows counts the hardware multiple times. The separate gallery export includes repeats, fixtures and display plates. The board lies in XZ with +Y toward the viewer after export. Its local span is about 8.25 m.

From this directory, run these commands to refresh the derived files. The last two steps use Cycles and system Python with Pillow and the macOS fonts used for the board layout. Rounds 1–3 are archived under `output/rounds/r2-roundN-board-*.jpg`. The example reserves the next number for a future capture.

```sh
blender --background kit.blend --python-exit-code 1 -P src/export.py
python3 src/check.py
SIZE=704 SPP=24 blender --background kit.blend --python-exit-code 1 -P src/render.py
python3 src/boards.py 4
```

**Limits.** These are external visual assemblies with some intersecting manufacturing details, fixed seals and simplified interiors. The dimensions are modelling choices for the shared kit. Check mounting holes, clearance, rod engagement and allowed travel at each installation. The drivers do not enforce stroke limits or model an internal piston. The structure crops show the closest mounting context where no isolated component was drawn. The gallery keeps separate objects for inspection. Performance, shader appearance in the hangar, independent review and player approval remain untested.
