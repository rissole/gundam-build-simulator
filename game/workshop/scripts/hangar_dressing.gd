extends RefCounted
## The hangar's surfaces and light: a blue hall (SHADES) under bright, soft, even
## light. A static pale sky, seen by nothing but the materials, gives every surface its ambient light and every metal something
## to reflect; one shadowed key gives the contact shadows. Both renderers draw
## the same. Colours are authored as painted: under full light the linear tone
## mapping shows them as they are, so a lamp's lens stays at or below 1.0.
## Everything here is visual: the blockout floor and wall solids keep their
## collision, and nothing enters a bay, route or the crane envelope (fittings
## sit at walls, on the floor, below access decks or above 23.8 m).
## The fittings only glow. The one other light is the deep aisles' lamps, under
## roofs that keep the key out. Compatibility draws at most 32 all-round lamps a
## frame and 8 a mesh.
const SLATE: String = preload("res://scripts/platform_kit.gd").ROLES.frame[0]
## The hall's own colours, all of them here. `steel` is the roof's; `ink` the wall
## lettering. Equipment keeps the kit's palette (platform_kit.gd ROLES).
const SHADES = {
	"navy": {"wall":"2b4c71","plinth":"5c6570","floor":"828d9a","joint":"59626c","roof":"34506e","steel":SLATE,"door":"50647a","ink":"c4cfd8"},
	"navy_painted": {"wall":"2b4c71","plinth":"5c6570","floor":"505c6c","joint":"353d47","roof":"34506e","steel":SLATE,"door":"50647a","ink":"c4cfd8"},
	"blue": {"wall":"6996c1","plinth":"5c6570","floor":"505c6c","joint":"353d47","roof":"45607c","steel":SLATE,"door":"8aa8c2","ink":"eef3f7"},
}
## The user is choosing: try another with -- --hall=blue. `navy_painted` has the
## painting's own floor, the same shade as the slate.
const SHADE = "navy"
const KEY = 1.1
## Compatibility adds a shadowed light to the finished picture, past the screen's
## colour curve, where the same energy burns the floor out.
const KEY_COMPATIBILITY = 0.25
## Structure above this casts no shadow: from up there it only lays wide washes over
## the floor. Everything a player walks past keeps its own, tight at its feet.
const SHADOW_CEILING = 6.0
const Surfaces = preload("res://scripts/hangar_surfaces.gd")
## A layer no lamp lights: the deep aisles' roofs, right above their lamps.
const UNLIT_LAYER = 1 << 19
# Inner faces: axis, plane, inward sign.
const WALLS = {"W":["x",-13.85,1.0],"E":["x",25.85,-1.0],"S":["z",-8.85,1.0],"N":["z",38.85,-1.0]}
const DOOR = Vector2(2.25,23.75)
## Width of a bay's painted border.
const LINE = .1
const GANTRY_PAD = [3.5,22.5,24.0,37.5]
var game: Node
var root: Node3D
var mats: Dictionary = {}

func _init(workshop: Node) -> void:
	game = workshop

## Temporary, while tuning: -- --light=key:1.1,pitch:50
static func _try(name: String, value: float) -> float:
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--light="):
			for part in arg.trim_prefix("--light=").split(",",false):
				if part.get_slice(":",0) == name:return part.get_slice(":",1).to_float()
	return value

static func shade() -> Dictionary:
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--hall="):return SHADES.get(arg.trim_prefix("--hall="),SHADES[SHADE])
	return SHADES[SHADE]

func build(env: Environment, key: DirectionalLight3D) -> void:
	root = Node3D.new();root.name = "HangarDressing";game.add_child(root)
	_environment(env,key)
	_materials()
	var blockout: Node3D = game.leg_layout.blockout
	for id in blockout.pieces:
		if id.begins_with("floor") or id.begins_with("wall_"):blockout.pieces[id].visual.visible = false
	blockout.pieces.roof.visual.material_override = mats.deck
	for id in blockout.pieces:
		if id.begins_with("truss"):blockout.pieces[id].visual.material_override = mats.truss
		# The painted borders replace the layout's thin corner ticks.
		if "_mark_" in id:blockout.pieces[id].visual.visible = false
		var visual: MeshInstance3D = blockout.pieces[id].visual
		if (visual.global_transform*visual.get_aabb()).position.y > SHADOW_CEILING:visual.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var bays: Array = []
	for id in game.leg_layout.layout().workshop.bays:bays.append([id]+Array(game.leg_layout.layout().workshop.bays[id].bounds))
	_floor(bays)
	_walls()
	for room in _deep_aisles():_deep_aisle(room)
	_roof()
	_services()
	_door()
	_bay_lamps(bays)
	_walkway_strips(blockout)

func _environment(env: Environment, key: DirectionalLight3D) -> void:
	var browser: bool = RenderingServer.get_current_rendering_method() == "gl_compatibility"
	env.background_color = Color(shade().wall)
	env.sky = _hall_sky()
	env.ambient_light_source = Environment.AMBIENT_SOURCE_SKY
	env.ambient_light_sky_contribution = 1.0
	env.reflected_light_source = Environment.REFLECTION_SOURCE_SKY
	env.tonemap_mode = Environment.TONE_MAPPER_LINEAR
	env.tonemap_exposure = 1.0
	# Contact shading under and between things, where the key's shadow is not.
	env.ssao_enabled = true
	env.ssao_radius = _try("ao_radius",.8)
	env.ssao_intensity = 1.5 if browser else _try("ao",5.0) # Stronger, the browser's breaks into dots at edges.
	env.ssao_power = _try("ao_power",1.8)
	env.ssao_light_affect = _try("ao_key",.7)
	# Down from the south-east windows: the top, hall side, east side and far sides
	# of a thing each get their own share, so its form reads.
	key.rotation_degrees = Vector3(-_try("pitch",50.0),147,0)
	key.light_energy = KEY_COMPATIBILITY if browser else _try("key",KEY)
	key.light_color = Color("fff6ea")
	key.shadow_opacity = _try("shadow",.7)
	key.shadow_blur = _try("blur",2.0)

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
				color = Color("ffffff") if lamp else Color("5f7389")
			elif up > 14.0 and absf(fposmod(around,.5)-.25) < .17:
				color = Color("4a5866") if fposmod(around*36.0,1.0) < .12 else Color("f0f6ff")
			elif up > -4.0:color = Color("5a7492")
			else:color = Color("66707d")
			image.set_pixel(x,y,color)
	image.generate_mipmaps()
	var panorama = PanoramaSkyMaterial.new();panorama.panorama = ImageTexture.create_from_image(image)
	var sky = Sky.new();sky.sky_material = panorama
	sky.radiance_size = Sky.RADIANCE_SIZE_128
	sky.process_mode = Sky.PROCESS_MODE_QUALITY
	return sky

func _materials() -> void:
	var paint: Dictionary = shade()
	# Slabs differ a touch, as poured.
	for i in 4:
		mats["slab%d" % i] = Surfaces.concrete(_mat(paint.floor,_try("floor_rough",.32)))
		mats["slab%d" % i].albedo_color = Color(paint.floor)*[1.0,.96,1.035,.98][i]
	mats.joint = _mat(paint.joint,.95)
	mats.epoxy = Surfaces.concrete(_mat(paint.floor,.45),5.0)
	mats.line = _mat("f8a407",.7)
	mats.wall = ShaderMaterial.new();mats.wall.shader = preload("res://scripts/hangar_wall.gdshader")
	mats.wall.set_shader_parameter("paint",Color(paint.wall));mats.wall.set_shader_parameter("plinth",Color(paint.plinth))
	mats.glazing = _mat("30383e",.3,0,"cfe2ef",.9)
	mats.mullion = _mat(paint.steel,.6)
	mats.truss = Surfaces.coating(_mat(paint.steel,.6))
	mats.deck = _triplanar(_mat(paint.roof,.8),null,_rib_texture(false),1.0/.8)
	mats.fixture = _mat("393e44",.6)
	mats.lens = _mat("202020",.3,0,"fff3dc",1.0)
	mats.led = _mat("202020",.3,0,"f1f6fa",1.0)
	mats.door = _triplanar(_mat(paint.door,.7),null,_rib_texture(true),1.0)
	mats.frame = _mat(SLATE,.6)
	mats.hazard = _triplanar(_mat("ffffff",.6),hazard_texture(),null,1.0/.4)
	mats.panel = _mat(SLATE,.6)
	mats.status = _mat("0a2010",.4,0,"3cf06e",1.0)
	mats.amber = _mat("201404",.4,0,"ffb040",1.0)
	# Muted and matte so fire points read as building fabric, not interactables.
	mats.fire = _mat("8c4d45",.85)
	mats.tray = _mat("6f7778",.45,.6)
	mats.duct = _mat("9aa1a2",.35,.7)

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

func _rib_texture(horizontal: bool) -> ImageTexture:
	# One profiled-sheet rib per tile, as a tangent-space normal map.
	var image = Image.create_empty(32,32,false,Image.FORMAT_RGB8)
	for y in 32:
		for x in 32:
			var slope = .6*cos(TAU*(y if horizontal else x)/32.0)
			var n = (Vector3(0,-slope,1) if horizontal else Vector3(-slope,0,1)).normalized()*.5+Vector3.ONE*.5
			image.set_pixel(x,y,Color(n.x,n.y,n.z))
	image.generate_mipmaps()
	return ImageTexture.create_from_image(image)

## The hangar's one hazard pattern: yellow and black bands at 45 degrees, two
## bands to the tile. Equipment that paints its own bands reads it from here.
static var _hazard_bands: ImageTexture
static func hazard_texture() -> ImageTexture:
	if _hazard_bands != null:return _hazard_bands
	var image = Image.create_empty(32,32,false,Image.FORMAT_RGB8)
	for y in 32:
		for x in 32:image.set_pixel(x,y,Color("f8a407") if (x+y)%32 < 16 else Color("2b2d30"))
	image.generate_mipmaps()
	_hazard_bands = ImageTexture.create_from_image(image)
	return _hazard_bands

func _box(at: Vector3, size: Vector3, mat: Material, shadow: bool = false) -> MeshInstance3D:
	var mesh: MeshInstance3D = game.box(root,at,size,mat)
	mesh.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON if shadow else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	return mesh

func _multi(mesh: Mesh, transforms: Array, mat: Material) -> void:
	# Repeated fittings draw as one call; Compatibility has no auto-instancing.
	var multimesh = MultiMesh.new();multimesh.transform_format = MultiMesh.TRANSFORM_3D
	multimesh.mesh = mesh;multimesh.instance_count = transforms.size()
	for i in transforms.size():multimesh.set_instance_transform(i,transforms[i])
	var node = MultiMeshInstance3D.new();node.multimesh = multimesh;node.material_override = mat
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

## The dado's spans: a wall's runs, broken where an opening starts at the floor.
func _dado_runs(wall: String) -> Array:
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
	roof.layers = UNLIT_LAYER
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

func _floor(bays: Array) -> void:
	# 4 m slabs with 15 mm sawcut joints over a darker base.
	_box(Vector3(6,-.1,15),Vector3(40,.16,48),mats.joint)
	for ix in 10:
		for iz in 12:
			_box(Vector3(-12+ix*4,-.04,-7+iz*4),Vector3(3.985,.08,3.985),mats["slab%d" % ((ix*3+iz*5)%4)])
	# A painted yellow border round each work bay, 3 mm proud: under the 4 mm
	# cassette pads. The parts hall's own aisles need none.
	var lines: Array = []
	for bay in bays+[["gantry"]+GANTRY_PAD]:
		if bay[0] == "stock":continue
		var middle = Vector3((bay[1]+bay[2])/2,.0015,(bay[3]+bay[4])/2)
		for x in [bay[1]+LINE/2,bay[2]-LINE/2]:lines.append(_scaled(Vector3(x,.0015,middle.z),Vector3(LINE,.003,bay[4]-bay[3])))
		for z in [bay[3]+LINE/2,bay[4]-LINE/2]:lines.append(_scaled(Vector3(middle.x,.0015,z),Vector3(bay[2]-bay[1]-LINE*2,.003,LINE)))
	_multi(BoxMesh.new(),lines,mats.line)

func _walls() -> void:
	for wall in WALLS:
		var long = wall in ["W","E"]
		# Cladding replaces the hidden wall visual in panels. It casts no shadow:
		# the key comes in through the walls and roof, evenly over the floor.
		var a0 = -9.0 if long else -13.85;var a1 = 39.0 if long else 25.85
		var count = 6 if long else 5
		for i in count:
			var p0 = a0+(a1-a0)*i/count
			for piece in _cladding(wall,p0,p0+(a1-a0)/count):
				_wall_box(wall,piece[0],piece[1],piece[2],piece[3],-.3,.3,mats.wall)
		# Lower panels to 3.2 m, 80 mm proud, with the plinth at their foot.
		for run in _dado_runs(wall):_wall_box(wall,run[0],run[1],0,3.2,0,.08,mats.wall)
		for run in _tray_runs(wall):_wall_box(wall,run[0],run[1],4.55,4.65,0,.35,mats.tray)
		if long:_clerestory(wall)

func _clerestory(wall: String) -> void:
	_wall_box(wall,-8,38,17.4,21.2,0,.03,mats.glazing)
	var bars: Array = []
	for i in 24:bars.append(_scaled(_wall_at(wall,-8+i*2,19.3,.05),_wall_size(wall,.12,3.8,.10)))
	# Transoms sit 1 cm behind the mullion faces so the crossings never coincide.
	for y in [17.35,19.3,21.25]:bars.append(_scaled(_wall_at(wall,15,y,.045),_wall_size(wall,46,.12,.09)))
	_multi(BoxMesh.new(),bars,mats.mullion)
	# Supply duct, slim enough to pass inside the east crane columns.
	var duct = CylinderMesh.new();duct.top_radius = .3;duct.bottom_radius = .3;duct.height = 48;duct.radial_segments = 16
	_multi(duct,[Transform3D(Basis(Vector3.RIGHT,PI/2),_wall_at(wall,15,15,.42))],mats.duct)
	var straps: Array = []
	for z in range(-6,38,6):straps.append(_scaled(_wall_at(wall,z,15.32,.21),_wall_size(wall,.08,.06,.42)))
	_multi(BoxMesh.new(),straps,mats.mullion)

func _roof() -> void:
	# Bottom chords and Warren webs stay above the crane bridge (top 23.3 m).
	var parts: Array = []
	var rise = 24.5-23.95;var bay = 1.98;var tilt = atan2(rise,bay)
	for z in [-6,2,10,18,26,34]:
		parts.append(_scaled(Vector3(6,23.95,z),Vector3(39.6,.22,.22)))
		for i in 20:
			var x = -13.8+(i+.5)*bay
			parts.append(_scaled(Vector3(x,(23.95+24.5)/2,z),Vector3(Vector2(bay,rise).length(),.1,.1),Basis(Vector3.BACK,tilt if i%2 else -tilt)))
	_multi(BoxMesh.new(),parts,mats.truss)
	# General high-bays glow between trusses.
	var bodies: Array = [];var lenses: Array = []
	for x in [-7.0,6.0,19.0]:
		for z in [-2.0,6.0,14.0,22.0,30.0]:
			bodies.append(_scaled(Vector3(x,24.55,z),Vector3(.76,.5,.76)))
			lenses.append(_scaled(Vector3(x,24.29,z),Vector3(.68,.02,.68)))
	var cylinder = CylinderMesh.new();cylinder.top_radius = .5;cylinder.bottom_radius = .5;cylinder.height = 1;cylinder.radial_segments = 20
	_multi(cylinder,bodies,mats.fixture)
	_multi(cylinder,lenses,mats.lens)

func _services() -> void:
	# Column hazard sleeves start on each foot plate.
	for x in [-12.5,25.3]:
		for z in [-7.0,1.0,19.0,37.0]:_box(Vector3(x,.84,z),Vector3(.44,1.2,.44),mats.hazard)
	for x in [8.8,17.2]:_box(Vector3(x,.9,31.1),Vector3(.64,1.2,.64),mats.hazard)
	# Distribution boards with one dim status lamp, and flush fire points.
	for item in [["W",4.0],["W",26.0],["E",3.0],["E",22.0],["E",31.0]]:
		var wall: String = item[0];var along: float = item[1]
		_box(_wall_at(wall,along,1.6,.08+.15),_wall_size(wall,1.2,1.8,.3),mats.panel)
		_box(_wall_at(wall,along-.4,2.35,.38+.015),_wall_size(wall,.08,.08,.03),mats.status)
		_box(_wall_at(wall,along+1.6,1.25,.08+.05),_wall_size(wall,.4,.7,.1),mats.fire)

func _door() -> void:
	# The final bay's hangar door: the finished robot's way out.
	for x in [2.6,23.4]:
		_box(Vector3(x,10.5,38.6),Vector3(.7,21,.5),mats.frame)
		_box(Vector3(x,1.0,38.32),Vector3(.72,2.0,.06),mats.hazard)
	_box(Vector3(13,21.3,38.6),Vector3(21.5,.8,.5),mats.frame)
	_box(Vector3(13,10.45,38.78),Vector3(20.1,20.9,.12),mats.door)
	_box(Vector3(13,21.85,38.3),Vector3(.6,.3,.1),mats.amber)

## A task lamp over each bay, long bays two: fittings that glow.
func _bay_lamps(bays: Array) -> void:
	var lamps: Array = [];var lenses: Array = []
	for bay in bays:
		var lx: float = bay[2]-bay[1];var lz: float = bay[4]-bay[3]
		var n = 2 if maxf(lx,lz) > 2.5*minf(lx,lz) else 1
		for i in n:
			var f = (i+.5)/n
			var at = Vector3(bay[1]+lx*f if lx >= lz else (bay[1]+bay[2])/2,24.35,bay[3]+lz*f if lz > lx else (bay[3]+bay[4])/2)
			lamps.append(_scaled(at+Vector3(0,.25,0),Vector3(.56,.4,.56)))
			lenses.append(_scaled(at+Vector3(0,.04,0),Vector3(.48,.02,.48)))
	var cylinder = CylinderMesh.new();cylinder.top_radius = .5;cylinder.bottom_radius = .5;cylinder.height = 1;cylinder.radial_segments = 16
	_multi(cylinder,lamps,mats.fixture)
	_multi(cylinder,lenses,mats.lens)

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
