extends "res://scripts/head_drive.gd"
## Fixed parent at the neck datum. The bench and the stand share the same
## assembly, including during a partial stroke and while restoring a save.
const M = preload("res://scripts/head_motion.gd")
const ID := "head_frame"
var strokes := {}
var loose := {}
var groups := {}
var poses := {}
var stock: Dictionary
var ghost: Node3D
var coast := 0.0
var bench: StaticBody3D
var trolley: Node3D
var line: MeshInstance3D
var clamp: Node3D
var hub_grab: Node3D
var fall: MeshInstance3D
var block: Node3D
var spreader: Node3D
var solids := {}

func setup(workshop: Node) -> void:
	equipment_id = "head_hoist"
	build_id = ID
	setup_drive(workshop)
	if not game.model.assemblies.has(ID):return
	stock = Core.data(Core.EYE).sources
	strokes = game.runtime.definition(ID).strokes
	for cmd in strokes:labels[cmd] = strokes[cmd].label
	for sid in game.runtime.definition(ID).slots:
		groups[sid] = game.model.slot_definition(ID,sid).page
	ghost = Target.new(game.runtime)
	add_child(ghost)
	_unpack()

func _on_stand() -> bool:
	return not strokes.is_empty() and game.model.milestone("chest","head_crown_retained")

func _unpack() -> void:
	if not _on_stand():return
	if bench==null:
		bench = StaticBody3D.new()
		bench.name = "HeadBench"
		bench.collision_layer = PhysicsLayers.WORLD
		add_child(bench)
		bench.global_transform = game.runtime.node(ID).global_transform
		_build_bench()
	for cmd in ["take_501","take_502","take_747"]:
		var uid: String = strokes[cmd].load
		var show_piece: bool = not made.has(cmd) and (cmd!="take_747" or made.has("shelf"))
		if show_piece and not loose.has(uid):
			var node := MeshInstance3D.new()
			node.mesh = Core.mesh(uid)
			bench.add_child(node)
			loose[uid] = node
			if cmd!="take_747":
				var col := CollisionShape3D.new()
				col.shape = node.mesh.create_trimesh_shape()
				bench.add_child(col)
				solids[uid] = col
		if loose.has(uid):
			loose[uid].visible = show_piece
			if show_piece:loose[uid].transform = pose(uid)
			if solids.has(uid):
				solids[uid].disabled = not show_piece
				solids[uid].transform = pose(uid)

	_rig()

func _build_bench() -> void:
	var builder = preload("res://scripts/rig_builder.gd").new()
	builder.begin(bench,"HeadBench")
	for x in [.87,2.41]:
		for z in [-.52,.62]:
			builder.box("leg"+str(x)+str(z),Vector3(x,-.4,z),Vector3(.09,.7,.09),"frame","floor")
	builder.box("deck",M.BENCH+Vector3(0,-.025,.05),Vector3(1.78,.05,1.30),"deck","leg0.87-0.52")
	builder.box("post",Vector3(2.47,.995,.82),Vector3(.13,3.49,.13),"frame","floor")
	builder.box("arm",Vector3(2.47,2.67,.37),Vector3(.13,.14,.77),"frame","post")
	builder.box("track",Vector3(.87,2.53,.045),Vector3(3.33,.14,.13),"foundation","arm")
	# The bench bolts to the stand foot. A continuous sole closes the
	# unusable gap under the load, leaving the front and rear aisles free.
	builder.box("sole",Vector3(.70,-.683,0),Vector3(.46,.11,1.1),"foundation","floor")
	builder.finish()
	_block(Vector3(.70,-.683,0),Vector3(.46,.11,1.1))
	_block(Vector3(2.47,.995,.82),Vector3(.13,3.49,.13))
	trolley = Node3D.new()
	bench.add_child(trolley)
	builder.begin(trolley,"HeadTrolley")
	builder.box("motor",Vector3.ZERO,Vector3(.28,.15,.21),"moving","host")
	builder.finish()
	line = MeshInstance3D.new()
	var wire := CylinderMesh.new()
	wire.top_radius = .009
	wire.bottom_radius = .009
	wire.height = 1
	wire.material = Core.Finish.material("K.Steel")
	line.mesh = wire
	trolley.add_child(line)
	clamp = Node3D.new()
	bench.add_child(clamp)
	builder.begin(clamp,"HeadClamp")
	builder.box("beam",Vector3.ZERO,Vector3(1.53,.06,.065),"moving","host")
	for side in [-1,1]:
		builder.box("jaw"+str(side),Vector3(.75*side,-M.DROP*.5,0),Vector3(.06,M.DROP,.10),"metal","beam")
	builder.finish()
	hub_grab = Node3D.new()
	bench.add_child(hub_grab)
	builder.begin(hub_grab,"HubGrab")
	builder.box("mandrel",Vector3.ZERO,Vector3(.316,.06,.04),"moving","host")
	builder.finish()
	fall = MeshInstance3D.new()
	fall.mesh = wire
	bench.add_child(fall)
	block = Node3D.new()
	bench.add_child(block)
	builder.begin(block,"Hook")
	builder.box("block",Vector3(0,.09,0),Vector3(.10,.16,.06),"moving","host")
	builder.finish()
	spreader = Node3D.new()
	bench.add_child(spreader)
	builder.begin(spreader,"Spreader")
	builder.box("bar",Vector3.ZERO,Vector3(.055,.048,.54),"moving","host")
	for side in [-1,1]:
		builder.box("link"+str(side),Vector3(0,-M.GATE_DROP*.5,.205*side),Vector3(.03,M.GATE_DROP,.045),"metal","bar")
	builder.finish()
	_block(M.BENCH+Vector3(0,-.375,.05),Vector3(1.78,.75,1.30))

func _block(at: Vector3, size: Vector3) -> void:
	var shape := BoxShape3D.new()
	shape.size = size
	var solid := CollisionShape3D.new()
	solid.shape = shape
	solid.position = at
	bench.add_child(solid)

func _rig() -> void:
	var cmd := pending()
	var point := Vector3(2.31,2.07,.045)
	hub_grab.visible = not made.has("take_501")
	fall.visible = hub_grab.visible
	clamp.visible = not made.has("turn_base")
	spreader.visible = cmd in ["lower_left","lower_right"]
	if clamp.visible:
		var roll := .35*_stroke("tip")+.65*_stroke("turn_base")
		var plate := _stroke("take_502")
		point = M.pick(roll,plate,made.has("take_501"))
		clamp.position = M.base(roll)*M.BASE_CENTRE+Vector3.UP*(M.DROP+.43*(1-plate))
		if hub_grab.visible:
			hub_grab.position = pose(strokes.take_501.load).origin
			var end := M.base(0)*M.HUB_CENTRE+Vector3.UP*.16*(1-_stroke("take_501"))
			fall.position = Vector3(end.x,(end.y+point.y)*.5,end.z)
			fall.scale.y = point.y-end.y
	elif spreader.visible:
		var left := cmd=="lower_left"
		point = M.gate_pick(left,amount)
		spreader.position = point
		spreader.rotation.y = atan2(.135,.85)*(1 if left else -1)
	block.position = point
	trolley.position = Vector3(point.x,2.385,.045)
	line.scale.y = trolley.position.y-point.y-.17
	line.position = Vector3(0,-line.scale.y*.5,point.z-.045)

func pending() -> String:
	for cmd in strokes:
		if made.has(cmd):continue
		var sid: String = strokes[cmd].after
		return cmd if sid.is_empty() or not game.model.assemblies[ID].slots[sid].is_empty() else ""
	return ""

func _stroke(cmd: String) -> float:
	if made.has(cmd):return 1.0
	return amount if cmd==pending() else 0.0

func pose(sid: String) -> Transform3D:
	if not poses.has(sid):poses[sid] = _moving_pose(sid)
	return poses[sid]

func _moving_pose(sid: String) -> Transform3D:
	var seat := Core.seat(sid)
	var number: String = stock[sid].family
	var side := "left" if seat.origin.x<0 else "right"
	var at := Transform3D.IDENTITY
	match groups[sid]:
		"hub":
			at = M.base(.35*_stroke("tip")+.65*_stroke("turn_base"))
			if number=="HD-501":at.origin.y += .16*(1-_stroke("take_501"))
			if number=="HD-502":at.origin.y += .43*(1-_stroke("take_502"))
		"dress","feet","lintel","slide","brace":
			at = M.gate(_stroke("lower_"+side))
			if groups[sid]=="brace":
				at *= M.brace(number,signf(seat.origin.x),_stroke("swing_"+side),_stroke("wind_"+side))
		"tub","nose","inlet","boards","coils","rotor","fanon","lid":
			at = M.box(_stroke("shelf"))
			if groups[sid] in ["coils","rotor"]:
				var spin := _stroke("spin")+2*(1-coast)*(1-coast) if made.has("spin") else _stroke("spin")
				at *= M.fan(groups[sid]=="rotor",spin,_stroke("fan"))
			if number=="HD-782":seat.basis = Basis(Vector3.UP,PI*.5*_stroke("lock"))*seat.basis
		"ends","socket":
			var t := _stroke("draw")
			at.origin = M.cable(t)+Vector3.UP*.12*(1-_stroke("take_747"))
			if seat.origin.y>.70:at.origin.x -= M.slack(t)
	return at*seat

# Bend only the exposed return above the rear post. Each connector and
# the cores inside it move as one. Never modify a shared source mesh.
func _bend() -> void:
	var uid: String = strokes.take_747.load
	var node := _mesh(uid)
	var pull := M.slack(_stroke("draw"))
	if node==null or node.get_meta("pull",0.0)==pull:return
	node.set_meta("pull",pull)
	var source := Core.mesh(uid)
	if pull==0:
		node.mesh = source
		node.remove_meta("moving_solids")
		return
	var shaped := ArrayMesh.new()
	var origin := Core.seat(uid).origin
	for surface in source.get_surface_count():
		var arrays := source.surface_get_arrays(surface)
		var points: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
		for i in points.size():points[i] = M.flex(origin+points[i],pull)-origin
		arrays[Mesh.ARRAY_VERTEX] = points
		shaped.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,arrays)
		shaped.surface_set_material(surface,source.surface_get_material(surface))
	node.mesh = shaped
	var shapes: Array = game.model.slot_definition(ID,uid).collision_shapes.duplicate(true)
	for shape in shapes:
		var p := M.flex(origin+AssemblyRuntime.vec(shape.position),pull)-origin
		shape.position = [p.x,p.y,p.z]
	node.set_meta("moving_solids",shapes)

func show_motion() -> void:
	poses.clear()
	_bend()
	_unpack()
	super()

func direction(cmd: String) -> Vector3:return AssemblyRuntime.vec(strokes[cmd].axis)

func turns_needed(cmd: String) -> float:
	if cmd.begins_with("wind_"):return 4
	return .25

func controls() -> Array[Dictionary]:
	if not _on_stand() or coast>0:return []
	var cmd := pending()
	if cmd.is_empty():return []
	var stroke: Dictionary = strokes[cmd]
	var sid: String = seats[stroke.grip][0]
	if cmd.ends_with("_left") and seats[stroke.grip].size()>1:sid = seats[stroke.grip][1]
	var node: MeshInstance3D = loose[sid] if not stroke.load.is_empty() else _mesh(sid)
	if node==null:return []
	# The tub origin is inside the closed box. Use the front rim,
	# visible both above the bench and from below during the lift.
	var point := node.global_position
	if cmd=="take_501":point = node.to_global(Vector3(0,0,.22))
	if cmd in ["tip","turn_base","take_502"]:point = node.to_global(Vector3(0,0,.56))
	if cmd=="shelf":point = node.to_global(Vector3(.013,.108,-.1975))
	# The formed lead surrounds empty space. Grab the jacket just
	# behind the socket nut, including when regripping in mid-air.
	if cmd in ["take_747","draw"]:point = node.to_global(Vector3(-.0757,.0002,-.2429))
	var extra := {"allowed":[game.assembly_node(ID),bench],"on_work":true,"point":point,
		"input":"drag","manual_command":cmd,"verb":labels[cmd].get_slice(" ",0)}
	var kind: String = game.model.slot_definition(ID,sid).accepts
	var entry := control_entry(node,cmd+":"+ID,Names.brief(Names.part(game.model,kind)),.085,extra)
	# This fixed bench has no turning stand. Mark the actual part from the aisle.
	entry.guide_grip = false
	return [entry]

func action_error(action: String) -> String:
	if not _on_stand() or action!=pending()+":"+ID:return "Fit the head parts"
	if game.model.hands_occupied():return Refusal.HANDS_FULL
	if M.blocked(pending(),bench.to_local(game.player.global_position)):return Refusal.STEP_BACK
	return ""

func placement_error(owner: String, sid: String) -> String:
	if owner==ID and not _on_stand():return "Fit the crown"
	return super(owner,sid)

func physics(delta: float) -> void:
	if game.paused or not _on_stand():return
	if coast>0:
		coast = maxf(0,coast-delta/1.25)
		show_motion()
		if coast==0:game.model.changed.emit()
	else:handle_grip(delta)

func released(cmd: String) -> void:
	if cmd=="spin" and amount>=1:coast = 1
	super(cmd)

func work(owner: String, cmd: String) -> void:
	var uid: String = strokes[cmd].load
	if not uid.is_empty() and game.model.assemblies[ID].slots[uid].is_empty():
		var support: String = game.model.slot_definition(ID,uid).source_supports[0]
		var result: Dictionary = game.model.install_supported(ID,uid,uid,support)
		if not result.ok:
			push_error(result.error)
			return
		game.components.sync(ID)
	super(owner,cmd)

func refresh_ghost() -> void:
	super()
	if ghost==null:return
	ghost.clear()
	if not arrows.visible:return
	var cmd := pending()
	if cmd.is_empty() or cmd=="spin":return
	var before := amount
	var pieces := []
	for node in game.runtime.node(ID).get_children():
		var sid: String = node.get_meta("slot_id","")
		if sid.is_empty() or not node is MeshInstance3D:continue
		amount = 0
		var start := _moving_pose(sid)
		amount = 1
		var target := _moving_pose(sid)
		if not target.is_equal_approx(start):pieces.append({"node":node,"pose":bench.global_transform*target})
	var uid: String = strokes[cmd].load
	amount = 1
	if not uid.is_empty():pieces.append({"node":loose[uid],"pose":bench.global_transform*_moving_pose(uid)})
	amount = before
	if not pieces.is_empty():
		ghost.show_parts(pieces,cmd)
		Target.show_ready(ghost.material,amount>=1)

func capture() -> Dictionary:
	return {"made":made.duplicate(),"amount":amount,"coast":coast}

func validate(data: Variant, candidate: AssemblyModel = null, _world: Dictionary = {}) -> Array[String]:
	var bad: Array[String] = ["Invalid head hoist"]
	if not data is Dictionary or not data.get("made") is Dictionary:return bad
	for key in ["amount","coast"]:
		if typeof(data.get(key)) not in [TYPE_FLOAT,TYPE_INT] or not (data[key]>=0 and data[key]<=1):return bad
	if data.made.size()>strokes.size():return bad
	for cmd in strokes.keys().slice(0,data.made.size()):
		if data.made.get(cmd)!=true:return bad
		for sid in [strokes[cmd].after,strokes[cmd].load]:
			if candidate!=null and sid!="" and candidate.assemblies[ID].slots[sid]=="":return bad
	return []

func apply(data: Dictionary) -> void:
	made = data.made.duplicate()
	amount = data.amount
	coast = data.coast
	grip = ""
	winding.let_go()
	show_motion()
