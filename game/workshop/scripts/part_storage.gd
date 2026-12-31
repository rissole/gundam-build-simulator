extends Node3D
## One bin per family, including empty locations after a save or stage load.
## Printed stock cards use the catalogue and generated source meshes.
const Masks = preload("res://scripts/render_masks.gd")
const Hangar = preload("res://scripts/hangar_dressing.gd")
const YAW = {"east":PI/2, "west":-PI/2, "south":0.0, "north":PI}
## A bay on the mouth end of the shelving, for a part taller than a shelf: its
## deck's height and depth.
const BAY_DECK = .16
const BAY_DEPTH = .44
## Upright slots, their stock edge on: how high over the deck the bar across them stands, with their number cards on it.
const SLOTS = ["f","g"]
const SLOT_BAR = .89
## The hardware bank's drawer fronts: how thick they are.
const FRONT = .025
var hall: Dictionary
var by_family := {}
const Signs = preload("res://scripts/primitives.gd")
const Builder = preload("res://scripts/rig_builder.gd")
const Kit = preload("res://scripts/rig_kit.gd")
var fittings := {}
var fitting_batches := []
var proxies := {}
var backs := {}
var stock_boxes := {}
var last_eye := Vector3.INF
var gate_meshes := {}
var cards := {}
var game: Node
var images: Dictionary = {}
var drawer_kinds: Array[String] = []
var shelf_kinds: Array[String] = []
## The kinds in bays you see through: open arms, or places between the framed dividers.
var see_through: Array[String] = []
var stock_counts: Dictionary = {}
## Kinds whose next copy waits till the last one is out of the bay (floor_hoist.gd).
var kept_back: Dictionary = {}
var _kept: Dictionary = {}
## The chest's largest pieces, on the open floor (chest_racks.gd).
var racks: Node3D
## The boosters' beams, on the open floor (engine_hand_rack.gd).
var beam_rack: Node3D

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
	for kind in game.model.definitions.parts:
		by_family[game.model.definitions.parts[kind].family] = kind
	for unit in hall.units:_unit(unit)
	for section in hall.sections:_aisle(section)
	for column in hall.columns:
		_column(column)
	for column in hall.end_bays:_column(column)
	_hardware_bank(hall.fasteners)
	# The orientation room's rack stands apart, so it can hide with the room.
	var room: Dictionary = preload("res://scripts/hangar_layout.gd").layout().workshop.orientation
	var rack := Node3D.new()
	rack.name = "OrientationRack"
	game.add_child(rack)
	for column in room.columns:_column(column,rack)
	_draw_cards(rack)
	racks = preload("res://scripts/chest_racks.gd").new()
	add_child(racks)
	racks.setup(self)
	beam_rack = preload("res://scripts/engine_hand_rack.gd").new()
	add_child(beam_rack)
	beam_rack.setup(self)
	add_child(preload("res://scripts/engine_stand.gd").new(self))
	_draw_fittings()
	_see_steel()
	refresh()

func _unit(unit: Dictionary) -> void:
	var size := Vector3(unit.x1-unit.x0,hall.height,unit.z1-unit.z0)
	var center := Vector3((unit.x0+unit.x1)/2,size.y/2,(unit.z0+unit.z1)/2)
	# The solid runs stay continuous even where the visible bays change pitch.
	var body := StaticBody3D.new()
	body.name = unit.id
	body.collision_layer = PhysicsLayers.WORLD
	add_child(body)
	# Shelving that goes on from another unit leaves no slot between them.
	var joint := .064 if unit.has("joins") else 0.0
	for solid in _around_rests(AABB(center+Vector3(0,0,joint/2)-(size-Vector3(.064,0,.064-joint))/2,size-Vector3(.064,0,.064-joint))):
		_collision(body,solid.get_center(),solid.size)

## A unit's solid, open over each deck that whole builds stand on (`rests`) and each bay the floor hoist reaches into (`hoisted`).
func _around_rests(whole: AABB) -> Array[AABB]:
	var solids: Array[AABB] = [whole]
	for column in hall.columns:
		var x := (float(column.x0)+float(column.x1))/2
		var open: Array = column.get("rests",{}).keys().map(func(level):return hall.decks[int(level)])
		if column.has("receives"):open.append(hall.decks[0])
		if column.get("hoisted",false):open.append(hall.furniture.shelves[column.type][0])
		var west: bool = column.facing == "east"
		for deck in open:
			var next: Array[AABB] = []
			for solid in solids:
				if x<solid.position.x or x>solid.end.x or column.z0>=solid.end.z or column.z1<=solid.position.z:next.append(solid);continue
				var a := maxf(solid.position.z,column.z0);var b := minf(solid.end.z,column.z1)
				# Its back: a sheet, and whatever stands back to back with it.
				var back: float = maxf(solid.position.x,column.x0)+.02 if west else minf(solid.end.x,column.x1)-.02
				for part in [[solid.position,Vector3(solid.end.x,solid.end.y,a)],[Vector3(solid.position.x,solid.position.y,b),solid.end],
					[Vector3(solid.position.x,solid.position.y,a),Vector3(solid.end.x,deck-.001,b)],[Vector3(solid.position.x,hall.height-.05,a),Vector3(solid.end.x,solid.end.y,b)],
					[Vector3(solid.position.x if west else back,deck,a),Vector3(back if west else solid.end.x,hall.height-.05,b)]]:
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
	# Let the concrete show through the coloured pigments. Deep slate already
	# sits close to the floor in value. Each strip stays on its floor's layer.
	var paint := Color(section.colour)
	if paint != Color("39464b"):paint = paint.lerp(Color(Hangar.PAINT.floor),.50)
	Hangar.floor_mark(self,Vector3(section.cx,.008,(section.z0+section.z1)/2),Vector2(hall.strip_width,section.z1-section.z0),Hangar.floor_line(paint),1 if section.has("sign_z") else Hangar.Shell.LAYER)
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
		Signs.lettering(side_face,str(int(section.n)),Vector3(-.53,0,0),.30,.29)
		Signs.lettering(side_face,section.title.to_upper(),Vector3(.16,.072,0),.98,.143)
		Signs.lettering(side_face,section.codes,Vector3(.16,-.102,0),.98,.083,Signs.SMALL_PRINT)

func _member(parent: Node3D, mesh: Mesh, at: Vector3, mask: int = 1) -> MeshInstance3D:
	var member := MeshInstance3D.new()
	member.mesh = mesh
	member.position = at
	Masks.set_layers(member,mask)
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
		beam.block("enamel",normal*.060,Vector3(1.574,.424,.004),"pad","fold")
		for dx in [-.74,.74]:
			for y in [-.169,.169]:beam.bolt(Vector3(dx,y,side*.062),normal,1.65)
	return [post.baked_mesh(),beam.baked_mesh()]

## All stationary furniture is repeated. The per-place physics and cues live
## on the bins, so no bolt, pull or card can get its own contour.
func _fit(section: String, model: String, pose: Transform3D) -> void:
	fittings.get_or_add(section,{}).get_or_add(model,[]).append(pose)

func _draw_fittings() -> void:
	var meshes := {}
	var distant := {}
	for section in fittings:
		for model in fittings[section]:
			if not meshes.has(model):meshes[model] = _fitting_mesh(model)
			if not distant.has(model):distant[model] = _distant_mesh(model,meshes[model])
			# A single bounding box along a 13 m run keeps even the
			# far end at full detail behind the camera. Group the
			# expensive rows in lengths of three pitches instead.
			var groups := {}
			for pose: Transform3D in fittings[section][model]:
				var group := 0
				if model in ["upright","bay_shell","deck_160","deck_80","front_d","front_c","front_h","divider_166"]:
					group = floori(-pose.origin.z/2.4)
				groups.get_or_add(group,[]).append(pose)
			for group in groups:
				_repeat(section,model,groups[group],meshes[model],distant[model])

func _repeat(section: String, model: String, poses: Array, full: Mesh, low: Mesh) -> void:
	var batch := MultiMesh.new()
	batch.transform_format = MultiMesh.TRANSFORM_3D
	batch.mesh = full
	batch.instance_count = poses.size()
	var box := full.get_aabb()
	var bounds: AABB = poses[0]*box
	for i in poses.size():
		batch.set_instance_transform(i,poses[i])
		bounds = bounds.merge(poses[i]*box)
	var node := MultiMeshInstance3D.new()
	node.name = section+"_"+model
	node.multimesh = batch
	node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	node.set_meta("visual_only",true)
	var parent := game.get_node("OrientationRack") if section=="orientation" else self
	parent.add_child(node,true)
	fitting_batches.append({"section":section,"model":model,"poses":poses,"bounds":bounds,
		"batch":batch,"full":full,"low":low})

## The decks, arms, sheets and bars of each bay you see through, on its bins as "steel":
## [mesh, pose], what stops a look before the stock behind (targeting.gd).
func _see_steel() -> void:
	var bays := {}
	for kind in see_through:
		var bin: Node3D = game.bins[kind]
		var bay: Vector2 = bin.get_meta("bay")
		var middle: Vector3 = bin.global_transform*Vector3((bay.x+bay.y)/2,0,0)
		var key := Vector2(middle.x,middle.z).snappedf(.01)
		if not bays.has(key):
			var room: AABB = Transform3D(bin.global_basis,Vector3(middle.x,0,middle.z))*AABB(Vector3((bay.x-bay.y)/2-.02,0,-.30),Vector3(bay.y-bay.x+.04,3.2,.60))
			bays[key] = []
			for batch in fitting_batches:
				if not batch.bounds.intersects(room):continue
				var box: AABB = batch.full.get_aabb()
				for pose in batch.poses:
					if room.intersects(pose*box):bays[key].append([batch.full,pose])
		bin.set_meta("steel",bays[key])

## Keep every opening, closed sheet, pull and mat in the distance. Omit
## bolt heads, slots, hook returns and chamfers. Print is a separate batch.
func _distant_mesh(model: String, original: Mesh) -> Mesh:
	var builder := Builder.new()
	var size := original.get_aabb().size
	if model=="upright":
		builder.block("web",Vector3(0,1.05,0),Vector3(.005,1.8,.57),"frame","shoe")
		builder.block("post",Vector3(0,.991,.2925),Vector3(.05,1.918,.015),"frame","web")
		builder.block("shoe",Vector3(0,.016,.2525),Vector3(.09,.032,.095),"foundation","floor")
	elif model=="bay_shell":
		builder.block("plinth",Vector3(0,.075,-.05),Vector3(.8,.15,.50),"frame","floor")
		builder.block("back",Vector3(0,1.05,-.294),Vector3(.8,1.8,.012),"frame","plinth")
		builder.block("cap",Vector3(0,2.025,-.001),Vector3(.8,.15,.598),"frame","back")
	elif model.begins_with("front_"):
		var card := _card_at(model)
		var width := _card_width(model)
		var height := width/(3 if model in SMALL_FRONTS else 2)
		var pull := _pull_height(size.y,card.y-height/2,model)
		builder.block("front",Vector3(0,0,.009),Vector3(size.x,size.y,.018),"frame","cabinet")
		builder.block("holder",Vector3(0,card.y,.0195),Vector3(width+.007,height+.007,.004),"metal","front")
		builder.block("field",Vector3(0,card.y,.0205),Vector3(width,height,.004),"foundation","holder")
		builder.block("pull",Vector3(0,pull,.030),Vector3(minf(.24,size.x*.44),minf(.029,size.y*.13),.024),"pad","front")
	elif model.begins_with("deck_"):
		builder.block("lip",Vector3(0,-.033,0),Vector3(size.x,.054,.58),"frame","web")
		builder.block("mat",Vector3(0,-.003,0),Vector3(size.x-.05,.006,.55),"pad","lip")
	elif model=="clip_200":
		builder.block("clip",Vector3(0,0,0),Vector3(.208,.108,.002),"metal","lip")
		builder.block("field",Vector3(0,.001,.001),Vector3(.200,.103,.002),"foundation","clip")
	elif model=="divider_166":
		builder.block("sheet",Vector3(0,.83,-.012),Vector3(size.x,1.66,.552),"frame","web")
		builder.block("edge",Vector3(0,.83,.272),Vector3(size.x,1.66,.016),"pad","sheet")
	elif model=="rack_arm":
		builder.block("plate",Vector3(0,-.028,-.002),Vector3(.044,.064,.016),"metal","web")
		builder.block("beam",Vector3(0,-.011,.280),Vector3(.044,.014,.550),"frame","plate")
		for x in [-.0148,.0148]:
			builder.block("web",Vector3(x,-.038,.146),Vector3(.008,.040,.280),"frame","beam")
		builder.block("mat",Vector3(0,-.002,.278),Vector3(.030,.004,.540),"pad","beam")
		builder.block("stop",Vector3(0,-.003,.556),Vector3(.044,.030,.008),"frame","beam")
	elif model.begins_with("end_panel_"):
		builder.block("pressing",original.get_aabb().get_center(),size,"frame","web")
	elif model in ["rack_strip","bar_80","bar_160"]:
		builder.block("support",original.get_aabb().get_center(),size,"frame","web")
	elif model.begins_with("cabinet_"):
		builder.block("carcass",original.get_aabb().get_center(),size,"frame","plinth")
	else:return null
	return builder.baked_mesh()

func _contact(bin: StaticBody3D, at: Vector3, size: Vector3) -> void:
	_collision(bin,at,size)
	if not proxies.has(size):
		var box := BoxMesh.new()
		box.size = size
		proxies[size] = box
	# Keep the source in the tree so its children can draw on the normal
	# camera layer. Only the contour and glow ever render this box.
	var source := _member(bin,proxies[size],at,0)
	source.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF

func _card_width(model: String) -> float:
	return {"front_m":.20,"front_m2":.20,"front_b2":.16,"front_b3":.114,"front_h":.114}.get(model,.30)

## The kit's smallest front, and the taller one made from it for the chest's 60 drawers a bay.
const SMALL_FRONTS = ["front_b3","front_h"]
const TALL_FRONT = Vector2(.141,.142)
func _card_at(model: String) -> Vector3:
	return Kit.at("front_b3","Card").origin+Vector3.UP*.040 if model=="front_h" else Kit.at(model,"Card").origin

## Drawn out through its flat field: the card goes up with the top edge, the pull stays under it.
func _tall_front() -> Mesh:
	var original := Kit.mesh("front_b3",Kit.parts("front_b3"))
	var wide := TALL_FRONT.x/original.get_aabb().size.x
	var front := ArrayMesh.new()
	for surface in original.get_surface_count():
		var arrays := original.surface_get_arrays(surface)
		var points: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
		for i in points.size():
			points[i].x *= wide
			points[i].y += .040 if points[i].y>-.0165 else -.040 if points[i].y<-.0268 else -.018
		arrays[Mesh.ARRAY_VERTEX] = points
		front.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,arrays)
		front.surface_set_material(surface,original.surface_get_material(surface))
	return front

func _pull_height(height: float, lower: float, model := "") -> float:
	if model=="front_h":return -.040
	return (lower-.004-height/2+minf(.01,height*.042))/2

func _kit_drawer(frame: Node3D, section: String, family, at: Vector3, model: String) -> void:
	var face := Vector3.BACK*.245
	_fit(section,model,frame.transform.translated_local(at+face))
	if family==null:return
	var bin := _new_bin(frame,by_family[family],section,at,true)
	var size := Vector3(TALL_FRONT.x,TALL_FRONT.y,0) if model=="front_h" else Kit.mesh(model,Kit.parts(model)).get_aabb().size
	bin.set_meta("front",Vector2(size.x,size.y))
	_contact(bin,Vector3(0,0,.27-FRONT/2),Vector3(size.x,size.y,FRONT))
	var card := _card_at(model)
	var small := model in SMALL_FRONTS
	var width := _card_width(model)
	_card(bin,section,family,face+card+Vector3.BACK*.001,width,small)
	# The pull is centred between the holder and the bottom return.
	var lower := card.y-width/(6 if small else 4)
	bin.set_meta("pull_y",_pull_height(size.y,lower,model))

func _fitting_mesh(model: String) -> Mesh:
	if model=="open_shell":
		# The shin harness stands above the back. Leave the top open.
		var shell := Builder.new()
		shell.block("plinth",Vector3(0,.075,-.05),Vector3(.8,.15,.50),"frame","floor")
		shell.block("back",Vector3(0,1.125,-.294),Vector3(.8,1.95,.012),"frame","plinth")
		return shell.baked_mesh()
	if model=="front_h":return _tall_front()
	if model=="cabinet_h":
		var closed := Builder.new()
		closed.block("carcass",Vector3(0,1.05,-.024),Vector3(.756,1.806,.53),"frame","plinth")
		return closed.baked_mesh()
	if model=="end_panel_120":
		# Extend the two pressings through the middle of their flat fields.
		# The edge returns, beads and bolt heads keep their original size.
		var original := Kit.mesh("end_panel_60",Kit.parts("end_panel_60"))
		var arrays := original.surface_get_arrays(0)
		var points: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
		for i in points.size():points[i].x += signf(points[i].x)*.30
		arrays[Mesh.ARRAY_VERTEX] = points
		var panel := ArrayMesh.new()
		panel.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,arrays)
		panel.surface_set_material(0,original.surface_get_material(0))
		return panel
	if model=="strip":
		var strip := BoxMesh.new()
		strip.size = Vector3(.60,.009,.023)
		strip.material = game.material(Color("fff1d9"),0,true)
		return strip
	if model in ["steel","rubber"]:
		return Builder.painted(Builder.plain_box(Vector3.ONE),"pad" if model=="rubber" else "frame")
	return Kit.mesh(model,Kit.parts(model))

func _bar(section: String, pose: Transform3D, at: Vector3, size: Vector3, finish := "steel") -> void:
	_fit(section,finish,pose*Transform3D(Basis.from_scale(size),at))

## Each post spans the seam. A double-width deck omits the middle
## post, and each pair of tall slots shares one divided 800 mm deck.
func _fitted_column(column: Dictionary, frame: Node3D, width: float) -> void:
	var section: String = column.section
	var pose := frame.transform
	var kind: String = column.type
	var tall := kind=="t"
	var levels: Array = column.get("levels",hall.furniture.shelves.get(kind,[]))
	if not column.get("shared_deck",false):
		var span := .8 if tall else width
		var bay := pose.translated_local(Vector3.RIGHT*(span-width)/2)
		for i in roundi(span/.8):
			var shell := bay.translated_local(Vector3.RIGHT*(.4+.8*i-span/2))
			_fit(section,"open_shell" if column.get("open_top",false) else "bay_shell",shell)
			if absf(shell.basis.z.x)>.99:
				_back((shell*(Vector3.FORWARD*.30)).x,shell.origin.z-.4,shell.origin.z+.4)
		var opening := bay.translated_local(Vector3.RIGHT*float(column.get("deck_x",0)))
		var clear_span: float = column.get("span",span)
		for side in [-1,1]:
			var end: bool = column.get("left_end" if side<0 else "right_end",false)
			var seam := opening.translated_local(Vector3.RIGHT*side*clear_span/2)
			if side>0 and column.get("rail_end",false):
				_rail_end(section,seam)
				continue
			if side<0 or end:_fit(section,"upright",seam)
			var gap: float = column.get("return_left" if side<0 else "return_right",0)
			if gap>0:
				_corner(section,seam,side,gap)
			elif end and not (side<0 and column.get("covered_end",false)):
				var paired: bool = column.get("paired_end",false) and side>0
				var depth := -.30 if paired else -.0075
				_fit(section,"end_panel_120" if paired else "end_panel_60",seam*Transform3D(Basis(Vector3.UP,side*PI/2),Vector3(side*.0025,0,depth)))
		if column.label and not column.get("open_top",false):
			# Low relief on the rolled cap, inside the clear aisle line.
			var plate := Signs.plate(frame,column.label,Vector3(0,2.025,.298),.9 if width>1 else .6)
			plate.scale = Vector3(1,.8,.1)
		if hall.furniture.drawers.has(kind):
			_cabinet(column,frame)
			return
		var arms: bool = column.get("arms",false)
		if arms:
			for x in [-.8,0,.8]:_fit(section,"rack_strip",bay.translated_local(Vector3.RIGHT*x))
		for level in levels:
			var deck := opening.translated_local(Vector3.UP*level)
			if arms:
				for x in [-.8,0,.8]:_fit(section,"rack_arm",deck.translated_local(Vector3(x,0,-.273)))
			else:
				var cut := Transform3D(Basis.from_scale(Vector3((clear_span-.005)/(span-.005),1,1)),Vector3.ZERO)
				_fit(section,"deck_%d"%roundi(span*100),deck*cut)
			# The light sits under a deck's front lip; open arms have none to carry it.
			if level>.8 and not arms:
				for i in roundi(span/.8):
					_fit(section,"strip",deck.translated_local(Vector3((.4+.8*i-span/2)*clear_span/span,-.064,.276)))
			if tall:_fit(section,"divider_166",deck)
			# Sheets between places side by side, as high as the room over this shelf.
			var across: Array = hall.furniture.across.get(kind,[])
			var above: Array = levels.filter(func(other):return other>level)
			var sheet := Basis.from_scale(Vector3(1,((above[0]-.06 if not above.is_empty() else 1.95)-level)/1.66,1))
			for i in range(1,across.size()):
				_fit(section,"divider_166",deck*Transform3D(sheet,Vector3((across[i-1]+across[i])/2,0,0)))
			if tall or kind in ["T","P","f","g"] and not (kind=="P" and _lies(column.families[0])):
				var bar := deck.translated_local(Vector3(0,SLOT_BAR,-.010) if kind in SLOTS else Vector3(0,.45,-.006))
				# None before the bay beside this one, which the hoist takes its part out of.
				if column.get("half_bar",false):bar = bar.translated_local(Vector3.LEFT*span/4)*Transform3D(Basis.from_scale(Vector3(.5,1,1)),Vector3.ZERO)
				_fit(section,"bar_160" if kind=="P" else "bar_80",bar)
	var beside: Array = hall.furniture.across.get(kind,[0.0])
	for i in levels.size()*beside.size():
		var row := i/beside.size()
		if column.get("rests",{}).has(str(i)):
			_rest(frame,column.rests[str(i)],levels[i],width,section)
		elif i<column.families.size() and column.families[i]!=null:
			var ceiling: float = levels[row+1]-.06 if row+1<levels.size() else 3.2 if column.get("open_top",false) else 1.95
			var place: float = beside[1]-beside[0] if beside.size()>1 else width
			var x: float = beside[i%beside.size()]
			_shelf(frame,column,i,place,ceiling,Vector3(x,levels[row],0))
			# A broad cockpit sheet can fill the view while the centre of
			# its card is well outside it. Use the stock mesh and deck edges.
			var panel: bool = section in ["core_shell","cockpit"] and kind in ["P","L","T"] and column.families[i].begins_with("CH-")
			if column.get("arms",false) or beside.size()>1 or panel:
				var kind_here: String = by_family[column.families[i]]
				game.bins[kind_here].set_meta("bay",Vector2(-width/2-x,width/2-x))
				see_through.append(kind_here)

## The rear wall spans 2.85 m. Continue the shell behind the last side
## panel and close the odd width beside the rear bay with a pressed face.
func _corner(section: String, seam: Transform3D, side: int, gap: float) -> void:
	var span := gap+.60
	var shell := Transform3D(Basis.from_scale(Vector3(span/.8,1,1)),Vector3(side*span/2,0,0))
	_fit(section,"bay_shell",seam*shell)
	var face := Transform3D(Basis.from_scale(Vector3((gap-.05)/.585,1,1)),Vector3(side*gap/2,0,.271))
	_fit(section,"end_panel_60",seam*face)

## The two long rails project through the mouth end. Split the pressed
## panel at the stock openings and tie it between two continuous stiles.
func _rail_end(section: String, seam: Transform3D) -> void:
	for z in [-.265,.265]:
		_bar(section,seam,Vector3(0,1.05,z),Vector3(.04,2.10,.045))
	for interval in [Vector2(.035,.20),Vector2(.58,1.10),Vector2(1.49,2.10)]:
		var height: float = (interval.y-interval.x)/2.065
		var cut := Basis(Vector3.UP,PI/2)*Basis.from_scale(Vector3(1,height,1))
		_fit(section,"end_panel_60",seam*Transform3D(cut,Vector3(.0025,interval.x-.035*height,-.0075)))

func _cabinet(column: Dictionary, frame: Node3D) -> void:
	var kind: String = column.type
	var section: String = column.section
	_fit(section,"cabinet_"+kind,frame.transform)
	if kind=="d":
		var blank := Transform3D(Basis.from_scale(Vector3(1,.419/.444,1)),Vector3(0,hall.furniture.spare_y,.245))
		_fit(section,"front_d",frame.transform*blank)
		_bar(section,frame.transform,Vector3(0,.1625,.254),Vector3(.75,.025,.02))
	var places: Array = hall.furniture.drawers[kind]
	for i in places.size():
		var at := Vector3(places[i][0],places[i][1],0)
		var model := "front_m2" if kind=="m" and i>=21 else "front_"+kind
		_kit_drawer(frame,section,column.families[i] if i<column.families.size() else null,at,model)

func _stock_aim(bin: Node3D, prop: MeshInstance3D, width: float, height: float) -> void:
	# Sight the actual stock centre through the opening. The filled unit
	# solid is for handling, so the pickup point stays at the front.
	bin.set_meta("stock_centre",(prop.transform*prop.mesh.get_aabb()).get_center())
	bin.set_meta("opening",Vector2(width/2-.005,height))

func _shelf(frame: Node3D, column: Dictionary, index: int, width: float, ceiling: float, at: Vector3) -> void:
	var family: String = column.families[index]
	var section: String = column.section
	var level := at.y
	var kind: String = by_family[family]
	var bin := _new_bin(frame,kind,section,at,false)
	var pose := frame.transform*bin.transform
	var span: float = column.get("span",width)
	var dx: float = column.get("deck_x",0)
	_contact(bin,Vector3(dx,-.03,.002),Vector3(span-.009,.06,.58))
	var prop := _display(bin,kind,family,span,column.get("stock_x",0.0),dx)
	_stock_aim(bin,prop,span,ceiling-level)
	bin.set_meta("deck_x",dx)
	if column.type=="P" and not hall.rails.has(family) and not _lies(family):_panel_rail(bin,prop,width-.005)
	# Upright plates on the upper decks need a keeper across the front
	# and a padded stop behind them, even when they stand above the cap.
	if family in ["FA-300","FA-301","FA-403-L","FA-404-L","PV-103"]:
		var box := prop.transform*prop.mesh.get_aabb()
		_fit(section,"bar_160",pose.translated_local(Vector3(dx,.45,-.006))*Transform3D(Basis.from_scale(Vector3(span/1.6,1,1)),Vector3.ZERO))
		var depth := box.position.z+.288
		for side in [-1,1]:
			_bar(section,pose,Vector3(side*.32,.68,-.288+(depth-.015)/2),Vector3(.03,.035,depth-.015))
		_bar(section,pose,Vector3(0,.68,box.position.z-.0075),Vector3(.86,.045,.015),"rubber")
	if column.get("hoisted",false):
		var stands := prop.transform*prop.mesh.get_aabb()
		_collision(bin,stands.get_center(),stands.size);bin.get_child(-1).name = "Standing"
	if column.type in ["P","T","t","f","g"]:
		bin.set_meta("stands",(prop.transform*prop.mesh.get_aabb()).end.y)
		_bar(section,pose,Vector3(0,.015,.261),Vector3(width-.009,.03,.018))
	var rail: Array = hall.rails.get(family,[])
	if not rail.is_empty():
		# Rubber makes contact with the part. Two arms reach the back sheet.
		var support := Node3D.new()
		support.name = "LeanRail"
		support.position = Vector3(0,rail[0],rail[1])
		support.set_meta("width",width-.01)
		bin.add_child(support)
		var tip := pose*support.transform
		_bar(section,tip,Vector3(0,0,-.02),Vector3(width-.01,.03,.03))
		_bar(section,tip,Vector3(0,0,-.0025),Vector3(width-.01,.03,.005),"rubber")
		var depth: float = .288+rail[1]-.035
		for side in [-1,1]:
			_bar(section,tip,Vector3(side*width*.32,0,-.035-depth/2),Vector3(.025,.03,depth))
	var clip := Vector3(dx,-.06,.292)
	if column.get("arms",false):
		# Span the centre arm with a shoe for the full illustrated card.
		_bar(section,pose,Vector3(0,-.03,.2895),Vector3(.21,.06,.005))
	# A slot narrower than the shelf card has a small one, on the deck's lip.
	var print := minf(.114,width-.006) if width<.21 else .20
	if column.type in SLOTS:clip = Vector3(dx,SLOT_BAR,.2935)
	elif width<.21:clip.y = -.035
	_fit(section,"clip_200",pose.translated_local(clip)*Transform3D(Basis.from_scale(Vector3(print/.20,print/3/.10 if width<.21 else 1.0,1)),Vector3.ZERO))
	_card(bin,section,family,clip+Kit.at("clip_200","Card").origin,print,width<.21)

func _column(column: Dictionary, parent: Node3D = self) -> void:
	var frame := Node3D.new()
	frame.position = Vector3((column.x0+column.x1)/2,column.get("y",0.0),(column.z0+column.z1)/2)
	frame.rotation.y = YAW[column.facing]
	parent.add_child(frame)
	var width: float = column.x1-column.x0 if column.face in ["back","end"] else column.z1-column.z0
	if column.type=="F":
		_end_bay(column,frame,width)
		return
	_fitted_column(column,frame,width)

## A deck whole builds lie on (the knee cylinders' rods): solid, with the part's label, but no bin.
func _rest(frame: Node3D, family: String, level: float, width: float, section: String) -> void:
	var deck := StaticBody3D.new()
	deck.name = "Rest_"+by_family[family]
	game.components.rests[family] = deck
	deck.collision_layer = PhysicsLayers.WORLD
	deck.position = Vector3(0,level,0)
	frame.add_child(deck)
	_collision(deck,Vector3(0,-.02,0),Vector3(width-.036,.04,.58))
	# A finished build's own deck has no card (tools/author_lettering.py leaves it out too).
	if game.config.builds.any(func(build):return build.get("finished_rest","")==family):return
	var clip := Vector3(0,-.06,.292)
	_fit(section,"clip_200",frame.transform.translated_local(deck.position+clip))
	_card(deck,section,family,clip+Kit.at("clip_200","Card").origin,.20)

## Freestanding end plinths. Keep both the load-dependent standing
## collider and the exact two fixed solids of the old end bay.
func _end_bay(column: Dictionary, frame: Node3D, width: float) -> void:
	var section: String = column.section
	var family: String = column.families[0]
	var body := StaticBody3D.new()
	body.name = "EndBay"
	body.collision_layer = PhysicsLayers.WORLD
	frame.add_child(body)
	_collision(body,Vector3(0,.06,0),Vector3(width-.005,.12,BAY_DEPTH))
	_collision(body,Vector3(0,1.4,-.213),Vector3(width-.1,.08,.024))
	var bin := _new_bin(frame,by_family[family],section,Vector3.UP*BAY_DECK,false)
	_contact(bin,Vector3(0,-.02,0),Vector3(width-.005,.04,BAY_DEPTH))
	var prop := _display(bin,by_family[family],family,width)
	var part := prop.transform*prop.mesh.get_aabb()
	bin.set_meta("stands",part.end.y)
	_collision(bin,part.get_center(),part.size)
	bin.get_child(-1).name = "Standing"
	var pose := frame.transform
	_bar(section,pose,Vector3(0,.05,0),Vector3(width-.05,.10,.40))
	_fit(section,"deck_160",pose*Transform3D(Basis.from_scale(Vector3((width-.005)/1.595,1,BAY_DEPTH/.58)),bin.position))
	var rail := Transform3D(Basis.from_scale(Vector3((width-.10)/1.6,1,1)),Vector3(0,1.4,-.508))
	_fit(section,"bar_160",pose*rail)
	var clip := Vector3(0,-.06,BAY_DEPTH/2)
	_fit(section,"clip_200",pose.translated_local(bin.position+clip))
	_card(bin,section,family,clip+Kit.at("clip_200","Card").origin,.20)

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
	_fit("fasteners","bank_body",frame.transform)
	Signs.plate(frame,"FASTENERS",Vector3(0,1.95,.298),.9)
	var body := StaticBody3D.new()
	body.name = "HardwareBankBody"
	body.collision_layer = PhysicsLayers.WORLD
	frame.add_child(body)
	# Just behind the fronts, so a sightline ends on the drawer aimed at.
	_collision(body,Vector3(0,hall.height/2,middle-.0025),Vector3(width,hall.height,depth-.005))
	for drawer in bank.drawers:
		var model: String = {"large":"front_b1","medium":"front_b2","small":"front_b3"}[drawer.size]
		_kit_drawer(frame,"fasteners",drawer.family,Vector3(drawer.x,drawer.y,0),model)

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

func _display(bin: Node3D, kind: String, family: String, width: float, stock_x := 0.0, deck_x := 0.0) -> MeshInstance3D:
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
	prop.position.x += stock_x
	prop.position.z += hall.furniture.forward.get(family,0.0)
	if bounds.size[bounds.size.max_axis_index()] < LegSourceGeometry.SMALL_SIZE:
		prop.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	bin.add_child(prop)
	# Only stock fully enclosed by a side bay is eligible. The end stands
	# are open, and some long or tall parts overhang their nominal bay.
	var bounds_world := prop.global_transform*prop.mesh.get_aabb()
	var local := bin.transform*prop.transform*prop.mesh.get_aabb()
	if bin.get_meta("section")!="orientation" and absf(bin.global_basis.z.x)>.99 \
			and absf(local.position.x-bin.position.x-deck_x)<width/2 and absf(local.end.x-bin.position.x-deck_x)<width/2 \
			and local.position.z>-.288 and local.end.z<.30 \
			and bounds_world.position.y>.15 and bounds_world.end.y<1.95:
		stock_boxes[prop] = bounds_world
	return prop

## Side backs are continuous sheets from .15 to 1.95 m. Join only sheets
## that meet on the same plane. No inference from the aisle the eye is in.
func _back(x: float, start: float, end: float) -> void:
	var spans: Array = backs.get_or_add(snappedf(x,.0001),[])
	for i in range(spans.size()-1,-1,-1):
		var span: Vector2 = spans[i]
		if start>span.y+.00001 or end<span.x-.00001:continue
		start = minf(start,span.x)
		end = maxf(end,span.y)
		spans.remove_at(i)
	spans.append(Vector2(start,end))

func _process(_delta: float) -> void:
	_cull_stock()

func _cull_stock() -> void:
	var camera := get_viewport().get_camera_3d()
	if camera==null:return
	var eye := camera.global_position
	if eye==last_eye:return
	last_eye = eye
	for item in fitting_batches:
		if not item.low:continue
		var bounds: AABB = item.bounds
		var distance := eye.distance_squared_to(eye.clamp(bounds.position,bounds.end))
		var batch: MultiMesh = item.batch
		if distance>2.6*2.6 and batch.mesh==item.full:batch.mesh = item.low
		elif distance<2.4*2.4 and batch.mesh==item.low:batch.mesh = item.full
	for prop: MeshInstance3D in stock_boxes:
		var layer := 0 if eye.y>.15 and eye.y<1.95 and _behind_back(eye,stock_boxes[prop]) else 1
		if prop.layers != layer:Masks.set_layers(prop,layer)

## Eye and box are both inside the sheet's vertical range. In plan the
## four corner rays must all cross the SAME sheet, clear of both ends.
func _behind_back(eye: Vector3, box: AABB) -> bool:
	for x: float in backs:
		# Stay past the near clip plane, even when close to the back.
		if not (eye.x<x-.1 and x<box.position.x or eye.x>x+.1 and x>box.end.x):continue
		var a := (x-eye.x)/(box.position.x-eye.x)
		var b := (x-eye.x)/(box.end.x-eye.x)
		var lo := minf(lerpf(eye.z,box.position.z,a),lerpf(eye.z,box.position.z,b))
		var hi := maxf(lerpf(eye.z,box.end.z,a),lerpf(eye.z,box.end.z,b))
		for span: Vector2 in backs[x]:
			if lo>span.x+.001 and hi<span.y-.001:return true
	return false

## A panel rack's part on its side leans on no rail, and is as deep as the rack: no bar keeps it in.
func _lies(family: Variant) -> bool:
	return family!=null and is_equal_approx(absf(hall.rotations.get(family,[0,0,0])[0]),90.0)

func _panel_rail(bin: Node3D, prop: MeshInstance3D, width: float) -> void:
	# The rear (+Z in source space) bears on the rail two thirds of the way up.
	# Keep the rail on the bin so it remains when the last panel is collected.
	var panel := prop.mesh.get_aabb()
	var contact := Vector3(panel.get_center().x,panel.position.y+panel.size.y*2/3,panel.end.z)
	var shoe := Builder.painted(Builder.plain_box(Vector3(width,.06,.04)),"pad")
	var rail := _member(bin,shoe,prop.transform*(contact+Vector3.BACK*.02))
	rail.name = "PanelRail"
	rail.set_meta("width",width)
	rail.basis = prop.basis
	var section: String = bin.get_meta("section")
	var pose := bin.global_transform
	var tip := prop.transform*(contact+Vector3.BACK*.04)
	var reach := tip.z+.288
	if reach>0:
		for side in [-1,1]:
			_bar(section,pose,Vector3(side*width*.32,tip.y,tip.z-reach/2),Vector3(.025,.04,reach))

## One opaque quad per place. Keep it out of the bin subtree so both the
## pickup outline and the manual glow see just the same front as before.
func _card(bin: Node3D, section: String, family: String, at: Vector3, width: float, small := false) -> void:
	var size := Vector2(width,width/(3 if small else 2))
	bin.set_meta("print_centre",at)
	bin.set_meta("card",Rect2(Vector2(at.x,at.y)-size/2,size))
	var pose := Transform3D(Basis.from_scale(Vector3(size.x,size.y,1)),at)
	cards.get_or_add(section,{})[family] = bin.global_transform*pose

func _draw_cards(rack: Node3D) -> void:
	var quad := QuadMesh.new()
	quad.size = Vector2.ONE
	for section in cards:
		var parent: Node3D = rack if section=="orientation" else get_node("HardwareBank") if section=="fasteners" else self
		var sheet: Texture2D = load("res://assets/lettering/"+section+".png")
		var finish := ShaderMaterial.new()
		finish.shader = preload("res://scripts/card_sheet.gdshader")
		finish.set_shader_parameter("sheet",sheet)
		var batch := MultiMesh.new()
		batch.transform_format = MultiMesh.TRANSFORM_3D
		batch.use_custom_data = true
		batch.mesh = quad
		batch.instance_count = cards[section].size()
		var local := parent.global_transform.affine_inverse()
		var i := 0
		for family in cards[section]:
			batch.set_instance_transform(i,local*cards[section][family])
			batch.set_instance_custom_data(i,Signs.region(section,family,sheet))
			i += 1
		var node := MultiMeshInstance3D.new()
		# At the far end even 300 mm cards are only a dozen pixels wide.
		# Allow for the radius of the whole batch, including the deep aisles.
		node.visibility_range_end = 14.0
		node.name = "Cards_"+section
		node.multimesh = batch
		node.material_override = finish
		node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		node.set_meta("visual_only",true)
		parent.add_child(node)

## The middle of what the player aims at to take from a bin: the board on its
## front, a bank drawer's whole front, or in a bay you see through its card.
static func aim_point(bin: Node3D) -> Vector3:
	if bin.has_meta("bay"):return bin.global_transform*bin.get_meta("print_centre")
	return bin.global_transform*Vector3(0,0.0 if bin.has_meta("front") else .13,.27)

func refresh() -> void:
	# One pass over the stock, not one per bin (called on every model change).
	var counts: Dictionary = {}
	for item in game.model.items.values():
		if item.location == "bin":counts[item.kind] = counts.get(item.kind,0)+1
	for kind in game.bins:
		var count: int = counts.get(kind,0)
		if stock_counts.get(kind,-1) == count and _kept.has(kind) == kept_back.has(kind):continue
		stock_counts[kind] = count
		var prop = game.bins[kind].get_node_or_null("ShelfPart")
		if prop:prop.visible = count>0 and not kept_back.has(kind)
		if racks != null:racks.restock(kind,count)
		if beam_rack != null:beam_rack.restock(kind,count)
		var standing: CollisionShape3D = game.bins[kind].get_node_or_null("Standing")
		if standing:standing.disabled = count==0 or kept_back.has(kind)
	_kept = kept_back.duplicate()
	if racks != null:racks.refresh()
