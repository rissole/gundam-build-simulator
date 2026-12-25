extends Node3D
## One bin per family, including empty locations after a save or stage load.
## Catalogue images are baked from source meshes, shared with the hotbar.
const INK = Color("172c35")
const Hangar = preload("res://scripts/hangar_dressing.gd")
const YAW = {"east":PI/2, "west":-PI/2, "south":0.0, "north":PI}
## Compact cabinet drawer centres (the foot kit's cabinets in the hall).
const COMPACT_CENTRES = [.3,.6,.9,1.2,1.5,1.8]
## A bay on the mouth end of the shelving, for a part taller than a shelf: its
## deck's height and depth.
const BAY_DECK = .16
const BAY_DEPTH = .44
## The hardware bank's drawer fronts: how thick they are.
const FRONT = .025
var hall: Dictionary
var by_family := {}
const Signs = preload("res://scripts/primitives.gd")
const Builder = preload("res://scripts/rig_builder.gd")
var gate_meshes := {}
var card_meshes := {}
var steel: Material
var dark: Material
var face: Material
var game: Node
var images: Dictionary = {}
var drawer_kinds: Array[String] = []
var shelf_kinds: Array[String] = []
var stock_counts: Dictionary = {}
## Boxes of the bays with nothing in them yet: [section, material] -> transforms.
var empty: Dictionary = {}

func _init(workshop: Node) -> void:
	game = workshop

func picture(kind: String) -> Texture2D:
	if kind.is_empty():return null
	if not images.has(kind):
		var path: String = game.model.definitions.parts[kind].get("catalogue_image","res://assets/part-images/"+kind+".png")
		images[kind] = load(path)
	return images[kind]

func setup() -> void:
	name = "PartsHall"
	# Refusals name what a carried part hits (player_names.gd).
	set_meta("player_name","parts shelf")
	hall = preload("res://scripts/hangar_layout.gd").layout().workshop.parts_hall
	steel = game.material(Color("49626a"),.35)
	dark = game.material(Color("253b45"))
	face = game.material(Color("e0e6dd"))
	for kind in game.model.definitions.parts:
		by_family[game.model.definitions.parts[kind].family] = kind
	for unit in hall.units:_unit(unit)
	for section in hall.sections:_aisle(section)
	for column in hall.columns:_column(column)
	for column in hall.end_bays:_column(column)
	_hardware_bank(hall.fasteners)
	# The orientation room's rack stands apart, so it can hide with the room.
	var room: Dictionary = preload("res://scripts/hangar_layout.gd").layout().workshop.orientation
	var rack := Node3D.new()
	rack.name = "OrientationRack"
	game.add_child(rack)
	for column in room.columns:_column(column,rack)
	_draw_empty()
	refresh()

func _unit(unit: Dictionary) -> void:
	var size := Vector3(unit.x1-unit.x0,hall.height,unit.z1-unit.z0)
	var center := Vector3((unit.x0+unit.x1)/2,size.y/2,(unit.z0+unit.z1)/2)
	# A shared spine for back-to-back units. Leave the front 30 mm for
	# individual bin contacts so sightlines terminate on the selected bin.
	var spine := size
	var at := center
	if unit.get("spine","")=="z0":
		spine.z = .025
		at.z = unit.z0+.0125
	else:
		spine.x = .025
		if unit.has("spine"):at.x = unit[unit.spine]+(.0125 if unit.spine=="x0" else -.0125)
	game.box(self,at,spine,dark)
	for y in [.07,size.y-.025]:
		game.box(self,Vector3(center.x,y,center.z),Vector3(size.x,.05 if y>1 else .14,size.z),steel)
	var body := StaticBody3D.new()
	body.name = unit.id
	body.collision_layer = PhysicsLayers.WORLD
	add_child(body)
	# Shelving that goes on from another unit leaves no slot between them.
	var joint := .064 if unit.has("joins") else 0.0
	for solid in _around_rests(AABB(center+Vector3(0,0,joint/2)-(size-Vector3(.064,0,.064-joint))/2,size-Vector3(.064,0,.064-joint))):
		_collision(body,solid.get_center(),solid.size)

## A unit's solid, open over each deck that whole builds stand on (`rests`, on an aisle's west side only).
func _around_rests(whole: AABB) -> Array[AABB]:
	var solids: Array[AABB] = [whole]
	for column in hall.columns:
		var x := (float(column.x0)+float(column.x1))/2
		for level in column.get("rests",{}):
			var next: Array[AABB] = []
			for solid in solids:
				if x<solid.position.x or x>solid.end.x or column.z0>=solid.end.z or column.z1<=solid.position.z:next.append(solid);continue
				var deck: float = hall.decks[int(level)]
				var a := maxf(solid.position.z,column.z0);var b := minf(solid.end.z,column.z1)
				# Its back: a sheet, and whatever stands back to back with it.
				var back: float = maxf(solid.position.x,column.x0)+.02
				for part in [[solid.position,Vector3(solid.end.x,solid.end.y,a)],[Vector3(solid.position.x,solid.position.y,b),solid.end],
					[Vector3(solid.position.x,solid.position.y,a),Vector3(solid.end.x,deck-.001,b)],[Vector3(solid.position.x,hall.height-.05,a),Vector3(solid.end.x,solid.end.y,b)],
					[Vector3(solid.position.x,deck,a),Vector3(back,hall.height-.05,b)]]:
					var size: Vector3 = part[1]-part[0]
					if size.x>.001 and size.y>.001 and size.z>.001:next.append(AABB(part[0],size))
			solids = next
	return solids

func _collision(body: StaticBody3D, at: Vector3, size: Vector3) -> void:
	var col := CollisionShape3D.new()
	var box := BoxShape3D.new()
	box.size = size
	col.shape = box
	col.position = at
	body.add_child(col)

func _aisle(section: Dictionary) -> void:
	# Deep signs stand at the openings, on the hall side of the wall.
	var face_z: float = section.get("sign_z",section.z1)
	var z := face_z-.04
	var bottom: float = hall.header[0]
	var top: float = hall.header[1]
	# Worn floor paint in the section's colour. In the hall it takes the floor's light, not
	# the windows' on top; a deep half's floor is on the equipment's layer, and so is its line.
	var strip: MeshInstance3D = game.box(self,Vector3(section.cx,.004,(section.z0+section.z1)/2),Vector3(hall.strip_width,.008,section.z1-section.z0),Hangar.floor_line(Color(section.colour)))
	if not section.has("sign_z"):strip.layers = Hangar.Shell.LAYER
	# The new half of an aisle nothing is planned for yet has no name.
	if section.title==null:return
	# Retain the original header solid, including the 3.40 m carry clearance.
	var at := Vector3(section.cx,(top+bottom)/2,z)
	var body := StaticBody3D.new()
	add_child(body)
	body.position = at
	_collision(body,Vector3.ZERO,Vector3(section.width+.16,top-bottom,.08))
	if not gate_meshes.has(section.width):
		gate_meshes[section.width] = _gate(section.width,bottom-hall.height)
	var meshes: Array = gate_meshes[section.width]
	for side in [-1,1]:
		var foot := Vector3(side*(section.width/2+.10),hall.height-at.y,0)
		_member(body,meshes[0],foot)
	var header := _member(body,meshes[1],Vector3.ZERO)
	header.name = "AisleSign"
	for side in [-1,1]:
		var side_face := Node3D.new()
		header.add_child(side_face)
		side_face.position.z = side*.064
		if side < 0:side_face.rotation.y = PI
		Signs.lettering(side_face,str(section.n),Vector3(-.53,0,0),.30,.29)
		Signs.lettering(side_face,section.title.to_upper(),Vector3(.16,.072,0),.98,.143)
		Signs.lettering(side_face,section.codes,Vector3(.16,-.102,0),.98,.083,Signs.SMALL_PRINT)

func _member(parent: Node3D, mesh: Mesh, at: Vector3) -> MeshInstance3D:
	var member := MeshInstance3D.new()
	member.mesh = mesh
	member.position = at
	parent.add_child(member)
	return member

## The posts bolt to the rack caps outside the clear aisle. Keep their bounds
## separate from the lintel so even a box query sees the opening under it.
func _gate(width: float, rise: float) -> Array:
	var post := Builder.new()
	post.block("foot",Vector3(0,.016,-.04),Vector3(.20,.032,.16),"foundation","cap")
	post.box("post",Vector3(0,rise/2+.016,0),Vector3(.12,rise-.032,.08),"frame","foot")
	for side in [-1,1]:
		post.bolt(Vector3(side*.071,.032,-.082),Vector3.UP,1.25)
		post.gusset("stay",Vector3(side*.045,.032,-.04),Vector3.FORWARD,Vector3.UP,.065,.13,.012,"frame","foot")
	var beam := Builder.new()
	beam.box("lintel",Vector3.ZERO,Vector3(width+.32,.50,.08),"frame","post")
	for side in [-1,1]:
		var x: float = side*(width/2+.10)
		beam.block("end",Vector3(x,0,0),Vector3(.14,.49,.094),"foundation","lintel")
		for y in [-.18,.18]:
			beam.bolt(Vector3(x,y,.047),Vector3.BACK,1.55)
		# Returned edges on both sides, fastened through the beam.
		var normal := Vector3(0,0,side)
		beam.box("fold",normal*.049,Vector3(1.60,.45,.018),"metal","lintel")
		beam.block("enamel",normal*.060,Vector3(1.574,.424,.004),"foundation","fold")
		for dx in [-.74,.74]:
			for y in [-.169,.169]:beam.bolt(Vector3(dx,y,side*.062),normal,1.65)
	return [post.baked_mesh(),beam.baked_mesh()]

func _column(column: Dictionary, parent: Node3D = self) -> void:
	var frame := Node3D.new()
	frame.position = Vector3((column.x0+column.x1)/2,column.get("y",0.0),(column.z0+column.z1)/2)
	frame.rotation.y = YAW[column.facing]
	parent.add_child(frame)
	var width: float = column.x1-column.x0 if column.face in ["back","end"] else column.z1-column.z0
	var drawer: bool = column.type in ["d","c"]
	var levels: Array = hall.shelves
	match column.type:
		"d":levels = hall.drawer_centres
		"c":levels = COMPACT_CENTRES
		"L","X":levels = hall.decks
		"P","T","t":levels = [hall.decks[0]]
		"F":levels = [BAY_DECK]
	if column.type=="m":
		_small_cabinet(column,frame,width)
		return
	if column.families.all(func(family):return family==null):
		_empty_bay(column,frame.transform,width,levels)
		frame.free()
		return
	if column.type=="F":
		_bay(frame,width)
		_bin(frame,column.families[0],column.section,Vector3(0,BAY_DECK,0),width,"F")
		return
	# Thin sheet sides give a standard shelf 795 mm clear for the braces.
	var sheet := .018 if drawer else .0025
	for side in [-1,1]:
		game.box(frame,Vector3(side*(width-sheet)/2,1.095,0),Vector3(sheet,1.91,.6),steel)
	if column.label:
		# The lintel meets the two sheet sides, immediately below the cap.
		var lintel: MeshInstance3D = game.box(frame,Vector3(0,1.96,.2755),Vector3(width-2*sheet,.18,.009),steel)
		Signs.plate(lintel,column.label,Vector3(0,0,.0045),.9 if width > 1 else .6)
	if column.type=="c":
		# A compact cabinet: two drawers per level, six levels.
		for i in column.families.size():
			# A family that left the kit keeps its drawer empty (fixed bin slots).
			if column.families[i] == null:
				_closed_drawer(column.section,frame.transform,Vector3((i%2-.5)*width/2,levels[i/2],0),width/2,true)
				continue
			_bin(frame,column.families[i],column.section,Vector3((i%2-.5)*width/2,levels[i/2],0),width/2,"c")
		return
	for i in levels.size():
		# The orientation room's rack hides with its room; its drawing stays its own.
		if drawer and parent==self and i<column.families.size() and column.families[i]==null:
			_closed_drawer(column.section,frame.transform,Vector3(0,levels[i],0),width,false)
			continue
		if i>=column.families.size() or column.families[i]==null:
			game.box(frame,Vector3(0,levels[i]-.02,0),Vector3(width-.036,.04,.58),steel)
			if column.get("rests",{}).has(str(i)):_rest(frame,column.rests[str(i)],levels[i],width)
			continue
		_bin(frame,column.families[i],column.section,Vector3(0,levels[i],0),width,column.type)

## A deck whole builds lie on (the knee cylinders' rods): solid, with the part's label, but no bin.
func _rest(frame: Node3D, family: String, level: float, width: float) -> void:
	var deck := StaticBody3D.new()
	deck.name = "Rest_"+by_family[family]
	deck.collision_layer = PhysicsLayers.WORLD
	deck.position = Vector3(0,level,0)
	frame.add_child(deck)
	_collision(deck,Vector3(0,-.02,0),Vector3(width-.036,.04,.58))
	_label(deck,by_family[family],family,width,false,false,.29)

## A bay with nothing in it yet is still shelving: its sides and decks, or a
## cabinet's closed drawers with no label. Its unit's body is the solid.
func _empty_bay(column: Dictionary, frame: Transform3D, width: float, levels: Array) -> void:
	var cabinet: bool = column.type in ["d","c"]
	var sheet := .018 if cabinet else .0025
	for side in [-1,1]:_still(column.section,steel,frame,Vector3(side*(width-sheet)/2,1.095,0),Vector3(sheet,1.91,.6))
	if not cabinet:
		for level in levels:_still(column.section,steel,frame,Vector3(0,level-.02,0),Vector3(width-.036,.04,.58))
		return
	var across := 2 if column.type=="c" else 1
	for level in levels:
		for i in across:_closed_drawer(column.section,frame,Vector3((i-(across-1)/2.0)*width/across,level,0),width/across,across==2)

## A cabinet's drawer with nothing in it and no label.
func _closed_drawer(section: String, frame: Transform3D, at: Vector3, width: float, compact: bool) -> void:
	_still(section,face,frame,at,Vector3(width-.045,.26 if compact else .46,.54))
	_still(section,dark,frame,at+Vector3(0,-.09 if compact else -.155,.285),Vector3(.12 if compact else .21,.03,.03))

## A box of `_draw_empty`'s meshes, placed in `frame`.
func _still(section: String, finish: Material, frame: Transform3D, at: Vector3, size: Vector3) -> void:
	empty.get_or_add([section,finish],[]).append(frame*Transform3D(Basis.from_scale(size),at))

## One mesh for each aisle and colour, however many bays stand empty.
func _draw_empty() -> void:
	for key in empty:
		var mesh := MultiMesh.new()
		mesh.transform_format = MultiMesh.TRANSFORM_3D
		mesh.mesh = BoxMesh.new()
		mesh.instance_count = empty[key].size()
		for i in empty[key].size():mesh.set_instance_transform(i,empty[key][i])
		var node := MultiMeshInstance3D.new()
		node.name = "EmptyBays"
		node.multimesh = mesh
		node.material_override = key[1]
		node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		node.set_meta("section",key[0])
		add_child(node,true)

## An open end bay: a plinth, and the rail on the shelving's end that its part
## stands against.
func _bay(frame: Node3D, width: float) -> void:
	var body := StaticBody3D.new()
	body.name = "EndBay"
	body.collision_layer = PhysicsLayers.WORLD
	frame.add_child(body)
	for piece in [[Vector3(0,(BAY_DECK-.04)/2,0),Vector3(width-.005,BAY_DECK-.04,BAY_DEPTH)],[Vector3(0,1.4,-.213),Vector3(width-.1,.08,.024)]]:
		game.box(frame,piece[0],piece[1],steel)
		_collision(body,piece[0],piece[1])

## The hardware bank on the end of the shelving: a closed cabinet of drawers in
## three sizes, set edge to edge. Its bins say how big their front is, so they
## are aimed at on it (targeting.gd _bin_point), not at a board above them.
func _hardware_bank(bank: Dictionary) -> void:
	var frame := Node3D.new()
	frame.name = "HardwareBank"
	frame.position = Vector3((bank.x0+bank.x1)/2,0,bank.z1-.3) # As a bin's: fronts at .27.
	add_child(frame)
	var width: float = bank.x1-bank.x0
	var back: float = bank.z0-frame.position.z
	var middle := (back+.27)/2
	var depth := .27-back
	var low: float = bank.drawers.map(func(d):return d.y-d.h/2).min()-.004
	game.box(frame,Vector3(0,(low+bank.header)/2,(back+.27-FRONT)/2),Vector3(width-.036,bank.header-low,depth-FRONT),dark)
	for side in [-1,1]:game.box(frame,Vector3(side*(width-.018)/2,(low+hall.height)/2,middle),Vector3(.018,hall.height-low,depth),steel)
	game.box(frame,Vector3(0,low/2,middle),Vector3(width,low,depth),steel)
	game.box(frame,Vector3(0,hall.height-.025,middle),Vector3(width,.05,depth),steel)
	game.box(frame,Vector3(0,(bank.header+hall.height-.05)/2,middle),Vector3(width-.036,hall.height-.05-bank.header,depth),steel)
	Signs.plate(frame,"FASTENERS",Vector3(0,(bank.header+hall.height-.05)/2,.27),.9)
	var body := StaticBody3D.new()
	body.name = "HardwareBankBody"
	body.collision_layer = PhysicsLayers.WORLD
	frame.add_child(body)
	# Just behind the fronts, so a sightline ends on the drawer aimed at.
	_collision(body,Vector3(0,hall.height/2,middle-.0025),Vector3(width,hall.height,depth-.005))
	for drawer in bank.drawers:
		if drawer.family!=null:
			_front_drawer(frame,drawer)
			continue
		for piece in _front(drawer):_still("fasteners",piece[2],frame.transform,Vector3(drawer.x,drawer.y,0)+piece[0],piece[1])

## A cabinet of 21 small drawers over two wide ones, set edge to edge and taken by
## their fronts, like the hardware bank's.
func _small_cabinet(column: Dictionary, frame: Node3D, width: float) -> void:
	for side in [-1,1]:game.box(frame,Vector3(side*(width-.018)/2,1.095,0),Vector3(.018,1.91,.6),steel)
	game.box(frame,Vector3(0,1.095,-.015),Vector3(width-.036,1.9,.51),dark)
	for i in hall.small_cabinet.size():
		var drawer: Dictionary = hall.small_cabinet[i].duplicate()
		drawer.family = column.families[i]
		if drawer.family!=null:
			_front_drawer(frame,drawer,column.section)
			continue
		for piece in _front(drawer):_still(column.section,piece[2],frame.transform,Vector3(drawer.x,drawer.y,0)+piece[0],piece[1])

## A bank drawer's front and the lip it is pulled by: [centre, size, finish].
func _front(drawer: Dictionary) -> Array:
	return [[Vector3(0,0,.27-FRONT/2),Vector3(drawer.w,drawer.h,FRONT),face],[Vector3(0,.012-drawer.h/2,.278),Vector3(drawer.w*.4,.008,.016),dark]]

func _front_drawer(frame: Node3D, drawer: Dictionary, section: String = "fasteners") -> void:
	var kind: String = by_family[drawer.family]
	var bin := _new_bin(frame,kind,section,Vector3(drawer.x,drawer.y,0),true)
	bin.set_meta("front",Vector2(drawer.w,drawer.h))
	var front: Array = _front(drawer)
	_collision(bin,front[0][0],front[0][1])
	game.box(bin,front[0][0],front[0][1],face)
	# The outline and the manual's glow trace the front alone: with the lip and a
	# label board in it, a front this small would be all outline.
	game.box(bin,front[1][0],front[1][1],dark).set_meta("visual_only",true)
	# The picture, the part number and, where it can be read, the name, above the lip.
	var height: float = drawer.h-.022
	var y := .007
	_picture(bin,kind,minf(height*.9,drawer.w*.3),Vector3(-drawer.w*.32,y,.273))
	var x: float = drawer.w*.165
	var room: float = drawer.w*.62
	var named: bool = drawer.size!="small"
	# Saira's ascenders and descenders need the full line, even for part numbers.
	var number := _drawer_line(bin,drawer.family,Vector3(x,y+height*(.19 if named else 0.0),.273),
		room,height*(.53 if named else .92),26)
	number.name = "PartID"
	if named:_drawer_line(bin,_short_title(kind),Vector3(x,y-height*.295,.273),room,height*.37,16)

func _drawer_line(bin: Node3D, text: String, at: Vector3, width: float, height: float, size: int) -> Label3D:
	var label: Label3D = game.sign_text(bin,text,at,size,INK,.0028)
	var bounds := label.font.get_string_size(text,HORIZONTAL_ALIGNMENT_LEFT,-1,label.font_size)
	label.pixel_size = minf(label.pixel_size,minf(width/maxf(1,bounds.x),height/bounds.y))
	Signs.print_range(label)
	return label

func _bin(parent: Node3D, family: String, section: String, at: Vector3, width: float, column_type: String) -> void:
	var drawer := column_type in ["d","c"]
	var compact := column_type=="c"
	var kind: String = by_family[family]
	var bin := _new_bin(parent,kind,section,at,drawer)
	if drawer:
		bin.set_meta("compact",compact)
		var pos := Vector3.ZERO
		var size := Vector3(width-.045,.26 if compact else .46,.54)
		_collision(bin,pos,size)
		game.box(bin,pos,size,face)
		game.box(bin,Vector3(0,-.09 if compact else -.155,.285),Vector3(.12 if compact else .21,.025 if compact else .033,.03),dark)
	else:
		var bay := column_type=="F"
		var size := Vector3(width-.005,.04,BAY_DEPTH if bay else .56)
		var deck := Vector3(0,-.02,0 if bay else .01)
		_collision(bin,deck,size)
		game.box(bin,deck,size,steel)
		var prop := _display(bin,kind,family)
		if column_type=="P":
			_panel_rail(bin,prop,size.x)
			bin.set_meta("stands",(prop.transform*prop.mesh.get_aabb()).end.y)
		elif column_type=="F":
			# Solid while it stands there; nothing else closes an open bay.
			var part := prop.transform*prop.mesh.get_aabb()
			bin.set_meta("stands",part.end.y)
			_collision(bin,part.get_center(),part.size)
			bin.get_child(-1).name = "Standing"
		elif column_type in ["T","t"]:
			bin.set_meta("stands",(prop.transform*prop.mesh.get_aabb()).end.y)
			game.box(bin,Vector3(0,.015,.27),Vector3(size.x,.03,.02),steel) # Its toe stop.
		var rail: Array = hall.get("rails",{}).get(family,[])
		if not rail.is_empty():game.box(bin,Vector3(0,rail[0],rail[1]-.02),Vector3(size.x,.03,.03),steel).name = "LeanRail"
	_label(bin,kind,family,width,drawer,compact,.27 if drawer else BAY_DEPTH/2 if column_type=="F" else .29)

func _new_bin(parent: Node3D, kind: String, section: String, at: Vector3, drawer: bool) -> StaticBody3D:
	var bin := StaticBody3D.new()
	bin.name = ("Drawer_" if drawer else "Shelf_")+kind
	bin.collision_layer = PhysicsLayers.WORLD
	bin.position = at
	bin.set_meta("bin_kind",kind)
	bin.set_meta("drawer",drawer)
	bin.set_meta("cabinet",true)
	bin.set_meta("section",section)
	parent.add_child(bin)
	game.bins[kind] = bin
	(drawer_kinds if drawer else shelf_kinds).append(kind)
	return bin

func _display(bin: Node3D, kind: String, family: String) -> MeshInstance3D:
	var prop: MeshInstance3D = game._mesh(game.type_sources[kind])
	prop.name = "ShelfPart"
	prop.rotation_degrees = AssemblyRuntime.vec(hall.rotations.get(family,[0,0,0]))
	var bounds := prop.transform*prop.mesh.get_aabb()
	# Use actual contact points for diagonal harnesses and leaning panels.
	if not (is_zero_approx(fmod(prop.rotation_degrees.x,90.0)) and is_zero_approx(fmod(prop.rotation_degrees.z,90.0))):
		bounds = AABB()
		var first := true
		for surface in prop.mesh.get_surface_count():
			for vertex in prop.mesh.surface_get_arrays(surface)[Mesh.ARRAY_VERTEX]:
				var point: Vector3 = prop.basis*vertex
				bounds = AABB(point,Vector3.ZERO) if first else bounds.expand(point)
				first = false
	prop.position = -bounds.get_center()
	prop.position.y = -bounds.position.y
	if bounds.size[bounds.size.max_axis_index()] < LegSourceGeometry.SMALL_SIZE:
		prop.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	bin.add_child(prop)
	return prop

func _panel_rail(bin: Node3D, prop: MeshInstance3D, width: float) -> void:
	# The rear (+Z in source space) bears on the rail two thirds of the way up.
	# Keep the rail on the bin so it remains when the last panel is collected.
	var panel := prop.mesh.get_aabb()
	var contact := Vector3(panel.get_center().x,panel.position.y+panel.size.y*2/3,panel.end.z)
	var rail: MeshInstance3D = game.box(bin,prop.transform*(contact+Vector3.BACK*.02),Vector3(width,.06,.04),steel)
	rail.name = "PanelRail"
	rail.basis = prop.basis

func _label(bin: Node3D, kind: String, family: String, width: float, drawer: bool, compact: bool, z: float) -> void:
	var y := (.02 if compact else .055) if drawer else -.067
	var height := (.17 if compact else .295) if drawer else .13
	var w := minf(width-.06,.74)
	# Shelf cards clip to the lip. Drawer fronts already supply the writing surface.
	if not drawer:
		if not card_meshes.has(w):
			var card := QuadMesh.new()
			card.size = Vector2(w,height)
			card.material = face
			card_meshes[w] = card
		var paper := _member(bin,card_meshes[w],Vector3(0,y,z+.001))
		paper.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_picture(bin,kind,minf(height*.88,w*.29),Vector3(-w*.30,y,z+.003))
	var title := _short_title(kind)
	var x := w*.15
	var size := .0018 if drawer else .0013
	var number: Label3D = game.sign_text(bin,family,Vector3(x,y+height*.30,z+.003),26,INK,size)
	number.name = "PartID"
	# Part number and name only: the stock itself shows what is left, and aiming
	# at the bin gives the count.
	game.sign_text(bin,title,Vector3(x,y-height*.12,z+.003),16,INK,minf(size,w*.62/(title.length()*10)))

func _picture(bin: Node3D, kind: String, size: float, at: Vector3) -> void:
	var icon := Sprite3D.new()
	icon.name = "PartImage"
	icon.texture = picture(kind)
	icon.pixel_size = size/maxi(icon.texture.get_width(),icon.texture.get_height())
	icon.position = at
	icon.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	bin.add_child(icon)

func _short_title(kind: String) -> String:
	var definition: Dictionary = game.model.definitions.parts[kind]
	return definition.get("short_title",definition.title.split(" · ")[-1])

## The middle of what the player aims at to take from a bin: the board on its
## front, or a bank drawer's whole front.
static func aim_point(bin: Node3D) -> Vector3:
	return bin.global_transform*Vector3(0,0.0 if bin.has_meta("front") else .13,.27)

func refresh() -> void:
	# One pass over the stock, not one per bin (called on every model change).
	var counts: Dictionary = {}
	for item in game.model.items.values():
		if item.location == "bin":counts[item.kind] = counts.get(item.kind,0)+1
	for kind in game.bins:
		var count: int = counts.get(kind,0)
		if stock_counts.get(kind,-1) == count:continue
		stock_counts[kind] = count
		var prop = game.bins[kind].get_node_or_null("ShelfPart")
		if prop:prop.visible = count>0
		var standing: CollisionShape3D = game.bins[kind].get_node_or_null("Standing")
		if standing:standing.disabled = count==0
