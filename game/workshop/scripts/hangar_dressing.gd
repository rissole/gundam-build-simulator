extends RefCounted
## The hangar's surfaces and light: a blue steel factory. hangar_shell.gd builds the
## steel; this file has its paints, the floor, the lamps and the air.
## The lamps pool light on the floor, warm, with darker ground between. What rakes down
## the walls and the sun's slanting shafts are in the steel's own paint
## (hangar_light.gdshaderinc), and never reach the floor: a cue has to stay the
## brightest thing in a work bay. The floor's paint carries the lamps' long reflections.
## A dark sky, seen by nothing but the materials, fills the shade with blue. A weak
## shadowed key from overhead grounds everything a player walks past, and window light
## from both sides, on equipment alone, picks out bolts on black parts.
## Colours are authored as painted; linear tone mapping shows them so where the light
## adds up to 1, so a cue's or pilot's glow stays at or below 1.
## The blockout keeps its floor and wall solids. Projecting wall services
## also take part in the same collision queries as the hangar steel.
## Compatibility draws at most 32 spots and 32 all-round lamps a frame and 8 a mesh,
## so floor and walls come in slabs and panels. It has no glow or probe.
const Masks = preload("res://scripts/render_masks.gd")
const SLATE: String = preload("res://scripts/platform_kit.gd").ROLES.frame[0]
const MARKING: String = preload("res://scripts/platform_kit.gd").ROLES.marking[0]
## The hall's own colours, all of them here.
## Equipment keeps the kit's palette (platform_kit.gd ROLES).
## Change WALL_FINISH alone for the three hall-front photographs.
const WALL_FINISH := "slate"
const WALL_PAINT := {
	"grey": "3c4853",
	"slate": "344454",
	"blue": "304354",
}
const PAINT = {"wall":WALL_PAINT[WALL_FINISH],"plinth":"3c4753","floor":"12171e","joint":"080a0d","roof":"28343f",
	"frame":"465b73","girt":"354454","door":"55616a","purlin":"2a3c50","duct":"a3adb6"}
const AMBIENT = .52
const KEY = .34
## Compatibility adds a shadowed light to the finished picture, past the screen's
## colour curve, where the same energy burns the floor out.
const KEY_COMPATIBILITY = 0.2
## Window light on equipment, from each side.
const WINDOWS = .25
## Structure above this casts no shadow from the key: from up there it only lays wide
## washes over the floor. Everything a player walks past keeps its own.
const SHADOW_CEILING = 6.0
## Distribution boards: wall, and place along it. The third coordinate keeps a fire point in its original bay.
const BOARDS = [["W",4.0],["W",26.0],["E",12.0,4.6],["E",22.0],["E",31.0]]
const Shell = preload("res://scripts/hangar_shell.gd")
const Surfaces = preload("res://scripts/hangar_surfaces.gd")
# The rear walk is less than three metres from lamps aimed 15.5 m
# down at the hip. Keep the ordinary high-bay, key and window light.
const REAR_WALK := 1 << 17
## Deep aisle roofs sit right above their lamps.
const UNLIT_LAYER = 1 << 19
# Inner faces: axis, plane, inward sign.
const WALLS = {"W":["x",-13.85,1.0],"E":["x",25.85,-1.0],"S":["z",-8.85,1.0],"N":["z",38.85,-1.0]}
const DOOR = Vector2(2.25,23.75)
## Width of a bay's painted border.
const LINE = .1
const GANTRY_PAD = [3.5,22.5,24.0,37.5]
## The crane's landing, painted on the floor (design/game/workshop-look/kit.md):
## it holds both places where the empty crane's platform waits to be boarded.
## Banded on the side away from the teleporter.
const CRANE_LANDING = [7.46,10.36,19.21,21.61]
const PAINT_BAND = .25
var game: Node
var root: Node3D
var mats: Dictionary = {}
var browser := false

func _init(workshop: Node) -> void:
	game = workshop

func build(env: Environment, key: DirectionalLight3D) -> void:
	root = Node3D.new();root.name = "HangarDressing";game.add_child(root)
	browser = RenderingServer.get_current_rendering_method() == "gl_compatibility"
	_environment(env,key)
	_materials()
	var blockout: Node3D = game.leg_layout.blockout
	for id in blockout.pieces:
		if id.begins_with("floor") or id.begins_with("wall_"):blockout.pieces[id].visual.visible = false
	var roof: MeshInstance3D = blockout.pieces.roof.visual
	roof.material_override = mats.deck;Masks.set_layers(roof,Shell.LAYER)
	roof.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_DOUBLE_SIDED
	for id in blockout.pieces:
		if id.begins_with("truss"):blockout.pieces[id].visual.material_override = mats.frame
		# The painted borders replace the layout's thin corner ticks.
		if "_mark_" in id:blockout.pieces[id].visual.visible = false
		var visual: MeshInstance3D = blockout.pieces[id].visual
		if (visual.global_transform*visual.get_aabb()).position.y > SHADOW_CEILING:visual.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var bays: Array = []
	for id in game.leg_layout.layout().workshop.bays:bays.append([id]+Array(game.leg_layout.layout().workshop.bays[id].bounds))
	_floor(bays)
	_walls()
	for room in _deep_aisles():_deep_aisle(room)
	Shell.new(self).build()
	_services()
	_high_bays()
	_bay_lamps(bays)
	if not browser:_reflections()
	_walkway_strips(blockout)

func _environment(env: Environment, key: DirectionalLight3D) -> void:
	env.background_color = Color(PAINT.wall)
	env.sky = _hall_sky()
	env.ambient_light_source = Environment.AMBIENT_SOURCE_SKY
	env.ambient_light_sky_contribution = 1.0
	env.ambient_light_energy = AMBIENT
	env.reflected_light_source = Environment.REFLECTION_SOURCE_SKY
	env.tonemap_mode = Environment.TONE_MAPPER_LINEAR
	env.tonemap_exposure = 1.0
	# Contact shading under and between things, where the key's shadow is not.
	env.ssao_enabled = true
	env.ssao_radius = .9
	env.ssao_intensity = 1.5 if browser else 3.5 # Stronger, the browser's breaks into dots at edges.
	env.ssao_power = 1.6
	env.ssao_light_affect = .4
	env.ssr_enabled = not browser
	env.ssr_max_steps = 40
	# Windows, lenses and the sun's panes are brighter than white, and bleed a little.
	env.glow_enabled = not browser
	env.glow_intensity = .5
	env.glow_bloom = 0.0
	env.glow_hdr_threshold = 1.05
	# No haze: in a hall this deep it lays grey over every dark thing past ten metres.
	env.volumetric_fog_enabled = false
	# The key stands for all the lamps overhead: steep, so tops, sides and undersides differ.
	key.rotation_degrees = Vector3(-62,147,0)
	key.light_energy = KEY_COMPATIBILITY if browser else KEY
	key.light_color = Color("fff0dc")
	key.shadow_opacity = .85
	key.shadow_blur = 2.0
	for side in [-1,1]:
		var window := DirectionalLight3D.new();window.name = "WindowLight"
		window.rotation_degrees = Vector3(-24,side*78,0)
		window.light_energy = WINDOWS;window.light_color = Color("dce9f6")
		window.light_specular = 2.0;window.light_cull_mask = 1 | REAR_WALK
		root.add_child(window,true)

## What the hall gives back to its surfaces, painted once: a dark roof with lamp
## rows, the high windows east and west, blue walls, the floor. Mostly dark, for
## every surface mirrors a little of it: a pale one lies on dark paint as mist.
## Metal shows the windows and lamps, and so does the floor's sheen.
func _hall_sky() -> Sky:
	const SIZE = Vector2i(256,128)
	var image = Image.create_empty(SIZE.x,SIZE.y,false,Image.FORMAT_RGB8)
	for y in SIZE.y:
		var up: float = 90.0-(y+.5)*180.0/SIZE.y
		for x in SIZE.x:
			# South 0, east .25, north .5, west .75.
			var around: float = (x+.5)/SIZE.x
			var color: Color
			if up > 46.0:
				var lamp: bool = fposmod(around*8.0,1.0) < .5 and fposmod(up,16.0) < 6.0
				color = Color("ffffff") if lamp else Color("3a5068")
			elif up > 14.0 and absf(fposmod(around,.5)-.25) < .17:
				color = Color("4a5866") if fposmod(around*36.0,1.0) < .12 else Color("f0f6ff")
			elif up > -4.0:color = Color("45617f")
			else:color = Color("6a727b")
			image.set_pixel(x,y,color)
	image.generate_mipmaps()
	var panorama = PanoramaSkyMaterial.new();panorama.panorama = ImageTexture.create_from_image(image)
	var sky = Sky.new();sky.sky_material = panorama
	sky.radiance_size = Sky.RADIANCE_SIZE_128
	sky.process_mode = Sky.PROCESS_MODE_QUALITY
	return sky

func _materials() -> void:
	mats.slab = ShaderMaterial.new();mats.slab.shader = preload("res://scripts/hangar_floor.gdshader")
	var slab := {"paint":Color(PAINT.floor),"lamp":Color("fff0da"),"sky":Color("b4d6f4"),"grain_map":Surfaces.maps().albedo,
		"cloud_map":Surfaces.maps().roughness,"lamps":LAMPS,"lamp_height":LAMP_HEIGHT}
	for key in slab:mats.slab.set_shader_parameter(key,slab[key])
	mats.joint = _mat(PAINT.joint,.95)
	mats.epoxy = Surfaces.concrete(_mat(PAINT.floor,.40),5.0)
	mats.line = floor_line(Color(MARKING))
	mats.wall = ShaderMaterial.new();mats.wall.shader = preload("res://scripts/hangar_wall.gdshader")
	mats.wall.set_shader_parameter("paint",Color(PAINT.wall));mats.wall.set_shader_parameter("plinth",Color(PAINT.plinth))
	mats.wall.set_shader_parameter("grain_map",Surfaces.maps().coat)
	mats.glazing = _mat("101820",.3,0,"b4d6f4",1.12)
	mats.rooflight = _mat("202428",.3,0,"c4dcf2",1.0)
	mats.mullion = _mat("3a4653",.5,.2)
	mats.frame = _steel(PAINT.frame,.36,.3)
	mats.purlin = _steel(PAINT.purlin,.5,.2)
	mats.girt = _steel(PAINT.girt,.42,.3)
	mats.door = _steel(PAINT.door,.56,.36)
	mats.door.set_shader_parameter("shutter",true)
	mats.seal = _mat("1b2024",.88)
	mats.duct = _steel(PAINT.duct,.36,.7)
	mats.pipe = _steel("3c6f95",.35,.2)
	mats.conduit = _steel("8b949c",.4,.6)
	mats.bolt = _mat("6f7f90",.5,.4)
	mats.deck = _triplanar(_mat(PAINT.roof,.7),null,_rib_texture(),1.0/.5)
	mats.deck.metallic_specular = .15
	mats.fixture = _mat("2b3036",.5,.3)
	mats.shade = _mat("56616c",.42,.35)
	mats.lens = _mat("202020",.3,0,"fff1d8",2.6)
	mats.reflector = _mat("8a8578",.6,0,"ffd9a4",.5)
	mats.led = _mat("202020",.3,0,"f1f6fa",1.2)
	mats.hazard = _triplanar(_mat("ffffff",.6),hazard_texture(),null,1.0/.4)
	# On the floor the bands are as dull as the lines beside them.
	mats.floor_hazard = mats.hazard.duplicate();mats.floor_hazard.albedo_color = Color("aaaaaa")
	mats.panel = _mat(SLATE,.5,.2)
	mats.status = _mat("0a2010",.4,0,"3cf06e",1.0)
	# Muted and matte so fire points read as building fabric, not interactables.
	mats.fire = _mat("8c4d45",.85)
	mats.tray = _mat("7d878f",.4,.65)

## Worn paint for a line on the floor. Give the line the layer of the floor it lies on.
static func floor_line(paint: Color) -> ShaderMaterial:
	var mat := ShaderMaterial.new();mat.shader = preload("res://scripts/hangar_line.gdshader")
	mat.set_shader_parameter("paint",paint);mat.set_shader_parameter("floor_paint",Color(PAINT.floor))
	mat.set_shader_parameter("wear_map",Surfaces.maps().roughness)
	return mat

static var _paint_plane: PlaneMesh

static func paint_plane() -> PlaneMesh:
	if _paint_plane == null:
		_paint_plane = PlaneMesh.new()
		_paint_plane.size = Vector2.ONE
	return _paint_plane

static func floor_mark(parent: Node3D, at: Vector3, size: Vector2, mat: Material, mask: int = Shell.LAYER) -> MeshInstance3D:
	var mark := MeshInstance3D.new()
	mark.mesh = paint_plane()
	mark.position = at
	mark.scale = Vector3(size.x,1,size.y)
	mark.material_override = mat
	mark.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	Masks.set_layers(mark,mask)
	parent.add_child(mark)
	return mark

func _steel(color: String, gloss: float, metal: float) -> ShaderMaterial:
	var mat := ShaderMaterial.new();mat.shader = preload("res://scripts/hangar_steel.gdshader")
	mat.set_shader_parameter("paint",Color(color));mat.set_shader_parameter("gloss",gloss)
	mat.set_shader_parameter("metal",metal);mat.set_shader_parameter("grain_map",Surfaces.maps().coat)
	return mat

func _mat(color: String, rough: float, metal: float = 0.0, emit: String = "", energy: float = 0.0) -> StandardMaterial3D:
	var mat = StandardMaterial3D.new()
	mat.albedo_color = Color(color);mat.roughness = rough;mat.metallic = metal
	if not emit.is_empty():
		mat.emission_enabled = true;mat.emission = Color(emit);mat.emission_energy_multiplier = energy
	return mat

func _triplanar(mat: StandardMaterial3D, albedo: Texture2D, normal: Texture2D, scale: float) -> StandardMaterial3D:
	mat.uv1_triplanar = true;mat.uv1_world_triplanar = true;mat.uv1_scale = Vector3.ONE*scale
	if albedo != null:mat.albedo_texture = albedo
	if normal != null:
		mat.normal_enabled = true;mat.normal_texture = normal;mat.normal_scale = .8
	return mat

func _rib_texture() -> ImageTexture:
	# One profiled-sheet rib per tile, as a tangent-space normal map.
	var image = Image.create_empty(32,32,false,Image.FORMAT_RGB8)
	for y in 32:
		for x in 32:
			var slope = .8*cos(TAU*x/32.0)
			var n = Vector3(-slope,0,1).normalized()*.5+Vector3.ONE*.5
			image.set_pixel(x,y,Color(n.x,n.y,n.z))
	image.generate_mipmaps()
	return ImageTexture.create_from_image(image)

## The hangar's one hazard pattern: yellow and black bands at 45 degrees, two
## bands to the tile. Equipment that paints its own bands reads it from here.
const HAZARD_YELLOW = "f8a407"
static var _hazard_bands: ImageTexture
static func hazard_texture() -> ImageTexture:
	if _hazard_bands != null:return _hazard_bands
	var image = Image.create_empty(32,32,false,Image.FORMAT_RGB8)
	for y in 32:
		for x in 32:image.set_pixel(x,y,Color(HAZARD_YELLOW) if (x+y)%32 < 16 else Color("2b2d30"))
	image.generate_mipmaps()
	_hazard_bands = ImageTexture.create_from_image(image)
	return _hazard_bands

func _box(at: Vector3, size: Vector3, mat: Material, shadow: bool = false) -> MeshInstance3D:
	var mesh: MeshInstance3D = game.box(root,at,size,mat)
	mesh.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON if shadow else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	return mesh

func _multi(mesh: Mesh, transforms: Array, mat: Material, mask: int = 1) -> void:
	# Repeated fittings draw as one call; Compatibility has no auto-instancing.
	var multimesh = MultiMesh.new();multimesh.transform_format = MultiMesh.TRANSFORM_3D
	multimesh.mesh = mesh;multimesh.instance_count = transforms.size()
	for i in transforms.size():multimesh.set_instance_transform(i,transforms[i])
	var node = MultiMeshInstance3D.new();node.multimesh = multimesh;node.material_override = mat
	Masks.set_layers(node,mask)
	node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF;root.add_child(node)

static func _scaled(at: Vector3, size: Vector3, basis: Basis = Basis.IDENTITY) -> Transform3D:
	return Transform3D(basis*Basis.from_scale(size),at)

## A box on a wall's inner face, `offset` to `offset+depth` into the room.
func _wall_box(wall: String, a0: float, a1: float, y0: float, y1: float, offset: float, depth: float, mat: Material, shadow: bool = false) -> MeshInstance3D:
	return _box(_wall_at(wall,(a0+a1)/2,(y0+y1)/2,offset+depth/2),_wall_size(wall,a1-a0,y1-y0,depth),mat,shadow)

func _wall_at(wall: String, along: float, y: float, depth: float) -> Vector3:
	var spec: Array = WALLS[wall];var across: float = spec[1]+spec[2]*depth
	return Vector3(across,y,along) if spec[0] == "x" else Vector3(along,y,across)

func _wall_size(wall: String, length: float, height: float, depth: float) -> Vector3:
	return Vector3(depth,height,length) if WALLS[wall][0] == "x" else Vector3(length,height,depth)

## Spans along a wall: long walls run into the end walls; end walls stop at
## the long walls' fittings (`inset`), and the north wall skips the door.
func _runs(wall: String, inset: float) -> Array:
	if wall in ["W","E"]:return [[-9.0,39.0]]
	var runs = [[-13.85+inset,25.85-inset]]
	if wall == "N":runs = [[-13.85+inset,DOOR.x],[DOOR.y,25.85-inset]]
	return runs

## The parts hall's deep aisles, behind the south wall.
func _deep_aisles() -> Array:
	return game.leg_layout.layout().workshop.parts_hall.deep

## A wall's openings along it, each [along0, along1, y0, y1]: the orientation
## room's doorway in the west wall, and the deep aisles in the south wall.
func _openings(wall: String) -> Array:
	var result: Array = []
	if wall == "W":
		var door: Dictionary = game.leg_layout.layout().workshop.orientation.door
		result.append([door.z0,door.z1,door.y0,door.y1])
	if wall == "S":
		for room in _deep_aisles():result.append([room.x0,room.x1,0.0,room.roof])
	result.sort()
	return result

## Cladding pieces [a0, a1, y0, y1] for one wall panel, leaving its openings open.
func _cladding(wall: String, a0: float, a1: float) -> Array:
	var result: Array = []
	var at := a0
	for opening in _openings(wall):
		var b0: float = maxf(opening[0],a0);var b1: float = minf(opening[1],a1)
		if b1 <= b0:continue
		if b0 > at:result.append([at,b0,0.0,25.0])
		if opening[2] > 0:result.append([b0,b1,0.0,opening[2]])
		result.append([b0,b1,opening[3],25.0])
		at = b1
	if at < a1:result.append([at,a1,0.0,25.0])
	return result

## The kerb's spans: a wall's runs, broken where an opening starts at the floor.
func _kerb_runs(wall: String) -> Array:
	var result: Array = []
	for run in _runs(wall,.08):
		var at: float = run[0]
		for opening in _openings(wall):
			if opening[2] > 0:continue
			# Neighbouring deep aisles leave no wall between their openings.
			if opening[0] > at:result.append([at,opening[0]])
			at = opening[1]
		if run[1] > at:result.append([at,run[1]])
	return result

## A deep aisle of the parts hall: the same sealed floor and painted walls as
## the hall in front, a steel frame round its opening and one light strip under
## its low roof. A side has no wall where the next aisle is deep too.
## Two shadowless all-round lamps stand for the strip; they fall off as a line
## does, and make up for the key that the roof keeps out. With all six aisles
## deep that is 12, and every surface keeps its own aisle's two.
const DEEP_LAMP = 1.1
func _deep_aisle(room: Dictionary) -> void:
	var x: float = (room.x0+room.x1)/2;var z: float = (room.z0+room.z1)/2
	var width: float = room.x1-room.x0;var length: float = room.z1-room.z0
	_box(Vector3(x,-.04,z),Vector3(width,.086,length),mats.epoxy)
	for side in room.walls+["back"]:
		var wall: Dictionary = game.leg_layout.blockout.pieces["wall_%s_%s" % [room.aisle,side]].spec
		_box(AssemblyRuntime.vec(wall.position),AssemblyRuntime.vec(wall.size),mats.wall,true)
	# The roof keeps the hall's directional light out, so only the lamps light
	# it. They hang right under it, so it stays off their layer: no bright patch.
	var roof: MeshInstance3D = game.leg_layout.blockout.pieces["roof_%s" % room.aisle].visual
	roof.material_override = mats.deck
	Masks.set_layers(roof,UNLIT_LAYER)
	# One post between two openings: the west one's room leaves it to the east one's.
	var west := .12 if "west" in room.walls else .06
	var east := .12 if "east" in room.walls else -.06
	_box(Vector3(room.x0-west+.06,room.roof/2,room.z1+.07),Vector3(.12,room.roof,.14),mats.frame)
	if "east" in room.walls:_box(Vector3(room.x1+.06,room.roof/2,room.z1+.07),Vector3(.12,room.roof,.14),mats.frame)
	_box(Vector3((room.x0-west+room.x1+east)/2,room.roof+.08,room.z1+.07),Vector3(width+west+east,.16,.14),mats.frame)
	var strip := length-1.6
	_box(Vector3(x,room.roof-.03,z),Vector3(.16,.06,strip),mats.fixture)
	_box(Vector3(x,room.roof-.065,z),Vector3(.10,.01,strip-.08),mats.led)
	for side in [-1,1]:
		var lamp := OmniLight3D.new()
		lamp.name = "DeepAisleLamp"
		lamp.position = Vector3(x,room.roof-.08,z+side*length/4)
		lamp.light_energy = DEEP_LAMP;lamp.light_color = Color("fff6ea")
		lamp.omni_range = 8.0;lamp.omni_attenuation = 1.0
		lamp.light_cull_mask = 1
		lamp.set_meta("aisle",room.aisle)
		root.add_child(lamp,true)

## The west tray is recessed flush where the balcony and stair meet the wall.
func _tray_runs(wall: String) -> Array:
	var runs: Array = _runs(wall,.35)
	if wall != "W":return runs
	var recess: Array = game.leg_layout.layout().workshop.orientation.tray_recess
	return [[runs[0][0],recess[0]],[recess[1],runs[0][1]]]

## `area` of the floor (x and z) without `hole`, in up to four pieces.
static func _round_hole(area: Rect2, hole: Rect2) -> Array[Rect2]:
	var cut := area.intersection(hole)
	if not cut.has_area():return [area]
	var pieces: Array[Rect2] = [
		Rect2(area.position,Vector2(cut.position.x-area.position.x,area.size.y)),
		Rect2(cut.end.x,area.position.y,area.end.x-cut.end.x,area.size.y),
		Rect2(cut.position.x,area.position.y,cut.size.x,cut.position.y-area.position.y),
		Rect2(cut.position.x,cut.end.y,cut.size.x,area.end.y-cut.end.y)]
	return pieces.filter(func(piece):return piece.size.x > .001 and piece.size.y > .001)

static func _round_holes(area: Rect2, holes: Array) -> Array[Rect2]:
	var pieces: Array[Rect2] = [area]
	for hole: Rect2 in holes:
		var left: Array[Rect2] = []
		for piece in pieces:left.append_array(_round_hole(piece,hole))
		pieces = left
	return pieces

func _floor(bays: Array) -> void:
	# 4 m slabs with 15 mm sawcut joints over a darker base.
	# Both stop at the chest lift's pit, the wells of the stands behind it, the engine bed's and the engine cart's.
	var workshop: Dictionary = game.leg_layout.layout().workshop
	var holes: Array = ([workshop.chest_lift.hole]+workshop.chest_stands.holes+workshop.engine_bed.holes+workshop.engine_cart.holes).map(func(gap):return Rect2(gap[0],gap[2],gap[1]-gap[0],gap[3]-gap[2]))
	for part: Rect2 in _round_holes(Rect2(-14,-9,40,48),holes):
		_box(Vector3(part.get_center().x,-.1,part.get_center().y),Vector3(part.size.x,.16,part.size.y),mats.joint)
	var slab := BoxMesh.new();slab.size = Vector3(3.985,.08,3.985)
	for ix in 10:
		for iz in 12:
			# One mesh for all, so Forward+ draws them together. On the shell's layer, so
			# the window light passes over them to the equipment.
			var whole := Rect2(Vector2(-12+ix*4,-7+iz*4)-Vector2.ONE*3.985/2,Vector2.ONE*3.985)
			for part: Rect2 in _round_holes(whole,holes):
				var node := MeshInstance3D.new();node.name = "Slab";node.mesh = slab;node.material_override = mats.slab
				if part != whole:
					node.mesh = BoxMesh.new();node.mesh.size = Vector3(part.size.x,.08,part.size.y)
				node.position = Vector3(part.get_center().x,-.04,part.get_center().y);node.layers = Shell.LAYER
				node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF;root.add_child(node,true)
	# A painted yellow border round each work bay, 3 mm proud: under the 4 mm
	# cassette pads. The parts hall's own aisles need none. It is on the floor's layer:
	# the window light, meant for equipment, made it outshine the manual's amber.
	var lines: Array = []
	for bay in bays+[["gantry"]+GANTRY_PAD]:
		if bay[0] == "stock":continue
		var middle = Vector3((bay[1]+bay[2])/2,.003,(bay[3]+bay[4])/2)
		for x in [bay[1]+LINE/2,bay[2]-LINE/2]:lines.append(_scaled(Vector3(x,middle.y,middle.z),Vector3(LINE,1,bay[4]-bay[3])))
		for z in [bay[3]+LINE/2,bay[4]-LINE/2]:lines.append(_scaled(Vector3(middle.x,middle.y,z),Vector3(bay[2]-bay[1]-LINE*2,1,LINE)))
	_multi(paint_plane(),lines,mats.line,Shell.LAYER)
	var border: MultiMeshInstance3D = root.get_child(-1);border.name = "BayLines"

	_crane_landing()

func _crane_landing() -> void:
	var x0: float = CRANE_LANDING[0];var x1: float = CRANE_LANDING[1];var z0: float = CRANE_LANDING[2];var z1: float = CRANE_LANDING[3]
	_paint(x0,x1,z0,z0+PAINT_BAND,mats.floor_hazard)
	_paint(x0,x1,z1-LINE,z1,mats.line)
	for x in [x0,x1-LINE]:_paint(x,x+LINE,z0+PAINT_BAND,z1-LINE,mats.line)

## Paint on the floor, 6 mm up: over the bay pads' 3 mm.
func _paint(x0: float, x1: float, z0: float, z1: float, mat: Material) -> void:
	floor_mark(root,Vector3((x0+x1)/2,.006,(z0+z1)/2),Vector2(x1-x0,z1-z0),mat)

func _walls() -> void:
	for wall in WALLS:
		# A slate kerb, 80 mm proud. The ribbed sheet stands on it, all the way up.
		for run in _kerb_runs(wall):_wall_box(wall,run[0],run[1],0,Shell.KERB,-.08,.16,mats.wall)
		for run in _tray_runs(wall):_wall_box(wall,run[0],run[1],4.55,4.65,0,.35,mats.tray)

# Use the same boxes for the visible services and the collision queries
# made by every floor hoist route, including an empty return.
func _service(at: Vector3, size: Vector3, mat: Material) -> void:
	_box(at,size,mat)
	var body := StaticBody3D.new()
	var solid := CollisionShape3D.new()
	var box := BoxShape3D.new()
	box.size = size
	solid.shape = box
	body.position = at
	body.add_child(solid)
	root.add_child(body)

func _services() -> void:
	# Column hazard sleeves start on each foot plate.
	for x in [-12.5,25.3]:
		for z in [-7.0,1.0,19.0,37.0]:_service(Vector3(x,.84,z),Vector3(.44,1.2,.44),mats.hazard)
	for x in [8.8,17.2]:_service(Vector3(x,.9,31.1),Vector3(.64,1.2,.64),mats.hazard)
	# Distribution boards with one dim status lamp, and flush fire points.
	for item in BOARDS:
		var wall: String = item[0];var along: float = item[1]
		_service(_wall_at(wall,along,1.6,.08+.15),_wall_size(wall,1.2,1.8,.3),mats.panel)
		_service(_wall_at(wall,along-.4,2.35,.38+.015),_wall_size(wall,.08,.08,.03),mats.status)
		_service(_wall_at(wall,item[2] if item.size()>2 else along+1.6,1.25,.08+.05),_wall_size(wall,.4,.7,.1),mats.fire)

## The general lighting: three rows of high-bays between the trusses, hung on stems
## below them and .2 m above the crane's bridge. Each pools its own light; the ground
## between the rows stays darker.
const LAMP_HEIGHT := 23.5
const LAMPS := Vector4(-7,-2,13,8) # The first one's x and z, and the steps to the next.
const ROOF := 24.96
const WARM := Color("ffe6c2")
func _high_bays() -> void:
	var shades: Array = []
	for i in 15:
		var at := Vector3(LAMPS.x+LAMPS.z*floori(i/5.0),LAMP_HEIGHT,LAMPS.y+LAMPS.w*(i%5))
		shades.append(_scaled(at,Vector3.ONE*1.5))
		_spot(at,Vector3.DOWN,15,1.25,at.y,WARM)
	_shades(shades)

## A spun shade 1 m wide, its rim at the origin, under a gear case half as tall again:
## tall, so from the floor its dark side shows above the pale bowl and the lens in it.
const SHADE = [[.45,0.0],[.5,0.0],[.5,.05],[.45,.18],[.35,.31],[.21,.41],[.16,.44],[.16,.66],[.11,.72],[0.0,.72]]
const BOWL = [[.455,.0],[.42,.14],[.32,.27],[.2,.36]]
func _shades(transforms: Array) -> void:
	_multi(_lathe(SHADE,false),transforms,mats.shade)
	_multi(_lathe(BOWL,true),transforms,mats.reflector)
	_multi(_lathe([[.29,.27],[.0,.22]],true),transforms,mats.lens)
	var stem := CylinderMesh.new();stem.top_radius = .035;stem.bottom_radius = .035;stem.height = 1;stem.radial_segments = 6;stem.rings = 0
	_multi(stem,transforms.map(func(place):
		var foot: float = place.origin.y+.7*place.basis.y.length()
		return _scaled(Vector3(place.origin.x,(foot+ROOF)/2,place.origin.z),Vector3(1,ROOF-foot,1))),mats.shade)

func _lathe(profile: Array, inside: bool) -> ArrayMesh:
	const SIDES = 20
	var surface := SurfaceTool.new();surface.begin(Mesh.PRIMITIVE_TRIANGLES)
	for r in profile.size()-1:
		for k in SIDES:
			var corners: Array = []
			for c in [[r,k],[r+1,k],[r+1,k+1],[r,k+1]]:
				var turn: float = TAU*c[1]/SIDES
				corners.append(Vector3(cos(turn)*profile[c[0]][0],profile[c[0]][1],sin(turn)*profile[c[0]][0]))
			for index in ([0,1,2,0,2,3] if inside else [0,2,1,0,3,2]):surface.add_vertex(corners[index])
	surface.generate_normals()
	return surface.commit()

## A task lamp over each bay, long bays two, and two over the final assembly.
func _bay_lamps(bays: Array) -> void:
	var shades: Array = []
	for bay in bays:
		var lx: float = bay[2]-bay[1];var lz: float = bay[4]-bay[3]
		var n = 2 if maxf(lx,lz) > 2.5*minf(lx,lz) else 1
		for i in n:
			var f = (i+.5)/n
			var at = Vector3(bay[1]+lx*f if lx >= lz else (bay[1]+bay[2])/2,LAMP_HEIGHT,bay[3]+lz*f if lz > lx else (bay[3]+bay[4])/2)
			var reach: float = maxf(lx/(n if lx >= lz else 1),lz/(n if lz > lx else 1))/2
			shades.append(_scaled(at,Vector3.ONE))
			_spot(at,Vector3.DOWN,rad_to_deg(atan((reach+1.0)/at.y)),.55,at.y,WARM)
	for x in [10.0,16.0]:
		var at := Vector3(x,LAMP_HEIGHT,30.0)
		shades.append(_scaled(at,Vector3.ONE*1.2))
		_spot(at,Vector3(13,9,31)-at,24,.55,15.5,WARM,40.0,REAR_WALK)
	_shades(shades)

## `light` is what lands `landing` metres away, on a surface facing the lamp.
func _spot(at: Vector3, direction: Vector3, half_angle: float, light: float, landing: float, color: Color, reach: float = 40.0, exclude: int = 0) -> SpotLight3D:
	var lamp := SpotLight3D.new()
	lamp.transform = Transform3D(Basis.looking_at(direction,Vector3.FORWARD if absf(direction.normalized().y) > .9 else Vector3.UP),at)
	lamp.light_energy = light*landing*landing/pow(1.0-pow(landing/reach,4),2)
	lamp.light_color = color
	lamp.spot_range = reach;lamp.spot_attenuation = 2.0
	lamp.spot_angle = half_angle;lamp.spot_angle_attenuation = 1.0
	Masks.set_light_mask(lamp,lamp.light_cull_mask & ~exclude)
	root.add_child(lamp)
	return lamp

## What the floor and the steel mirror beyond the picture's edge: the shell alone,
## captured once. The layer keeps loads and equipment from leaving ghosts in it.
func _reflections() -> void:
	var probe := ReflectionProbe.new();probe.name = "HangarReflection"
	probe.position = Vector3(6,12.5,15);probe.size = Vector3(40.4,25.4,48.4)
	probe.origin_offset = Vector3(0,-8,0)
	probe.max_distance = 70.0
	probe.interior = true;probe.box_projection = true
	probe.ambient_mode = ReflectionProbe.AMBIENT_DISABLED
	probe.update_mode = ReflectionProbe.UPDATE_ONCE
	probe.cull_mask = Shell.LAYER
	root.add_child(probe)

func _walkway_strips(blockout: Node3D) -> void:
	# Attach to real deck visuals, including their authored thickness and moving
	# parent. No fixed-height remnants of the removed 11.2/14 m walkways.
	for id in ["wing_left_20.6_floor","wing_right_20.6_floor","rope_exit_floor",
		"rope_exit_landing_floor","rope_side_left_floor","rope_side_right_floor",
		"rope_corner_right_floor","rope_link_right_floor",
		"outer_left_8.4_floor","outer_right_8.4_floor"]:
		var deck: MeshInstance3D = blockout.pieces[id].visual
		var box: AABB = deck.mesh.get_aabb()
		var along_x: bool = box.size.x >= box.size.z
		var length: float = maxf(box.size.x,box.size.z)-.4
		var at = Vector3(box.get_center().x,box.position.y-.03,box.get_center().z)
		var size = Vector3(length,.06,.16) if along_x else Vector3(.16,.06,length)
		var housing: MeshInstance3D = game.box(deck,at,size,mats.fixture)
		housing.name = "WalkwayStripHousing"
		housing.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		var lens_size = Vector3(length-.08,.01,.10) if along_x else Vector3(.10,.01,length-.08)
		var lens: MeshInstance3D = game.box(housing,Vector3(0,-.035,0),lens_size,mats.led)
		lens.name = "WalkwayStripLens"
		lens.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
