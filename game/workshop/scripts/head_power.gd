extends RefCounted
## Stand cable, plug and bayonet. All distances are in the neck frame.
const Core = preload("res://scripts/core_parts.gd")
const M = preload("res://scripts/head_motion.gd")
const SOCKET := Vector3(-.48,.52,-.30)
const PUSH := .050
const THREAD := .105

static func _feed(drive: Node) -> float:
	return THREAD*(1-drive._stroke("thread_neck_cable"))+.065*(1-drive._stroke("offer_neck_cable"))

static func pose(drive: Node, _sid: String, _spec: Dictionary, seat: Transform3D, number: String) -> Transform3D:
	var push: float = drive._stroke("push_neck_plug")
	if number in ["HD-739","HD-740"]:
		# The studs follow the straight slots, then the forty-degree track.
		# Let the wave spring throw the ring back into the two mm notches.
		var turn: float = drive._stroke("couple_neck")
		seat = M.about(SOCKET,Vector3.FORWARD,deg_to_rad(40)*(1-minf(turn/.8,1)))*seat
		seat.origin.z += .002*(1-smoothstep(.8,1,turn))
	if number in ["HD-731","HD-732","HD-733"]:
		seat.origin.z -= _feed(drive)
		var slack: float = 1-drive._stroke("wind_cable_nut")
		if number=="HD-732":seat.origin.z -= .040*slack
		if number=="HD-733":
			seat.origin.z -= .025*slack
			seat.basis = Basis(Vector3.FORWARD,TAU*slack)*seat.basis
	seat.origin.z -= PUSH*(1-push)
	return seat

static func _bend(point: Vector3, pull: float) -> Vector3:
	# The pilot end stays at the hub. Take up the movement in the U bend
	# and keep the jacket straight under the boot, nut and clamp.
	var shift := pull*(1-smoothstep(.09,.43,-point.x))
	if point.x<-.44 and point.z>-.35:
		# Bunch the five cores to clear the bore, then spread them for the pins.
		var radius := smoothstep(PUSH,PUSH+.032,pull)*smoothstep(-.35,-.331,point.z)
		point.x = lerpf(point.x,SOCKET.x,.75*radius)
		point.y = lerpf(point.y,SOCKET.y,.75*radius)
	point.z += shift
	return point

static func _cable(drive: Node) -> void:
	var sid: String = drive.strokes.offer_neck_cable.load
	var held: bool = not drive.made.has("offer_neck_cable")
	var node: MeshInstance3D = drive.loose.get(sid) if held else drive._mesh(sid)
	if not node or not node.visible:return
	var pull: float = PUSH*(1-drive._stroke("push_neck_plug"))+_feed(drive)
	if node.get_meta("neck_pull",0.0)==pull:return
	node.set_meta("neck_pull",pull)
	if pull==0:
		node.mesh = Core.mesh(sid)
		node.remove_meta("moving_solids")
		return
	drive._deform(node,sid,_bend,pull)
	if held:
		drive.solids[sid].shape = node.mesh.create_trimesh_shape()
		return
	var origin := Core.seat(sid).origin
	var shapes: Array = drive.game.model.slot_definition("head_frame",sid).collision_shapes.duplicate(true)
	for shape in shapes:
		var p := _bend(origin+AssemblyRuntime.vec(shape.position),pull)-origin
		shape.position = [p.x,p.y,p.z]
	node.set_meta("moving_solids",shapes)

# The cradle stands on the front lip of the baseplate. The jaws open for
# the larger grip, then the post retracts as the socket takes the load.
static func _cradle(drive: Node) -> void:
	var rest: Node3D = drive.bench.get_node_or_null("PlugRest")
	if not drive.made.has("mast_up") or drive.made.has("push_neck_plug"):
		if rest:rest.hide()
		return
	if not rest:
		rest = Node3D.new()
		rest.name = "PlugRest"
		drive.bench.add_child(rest)
		rest.position = Vector3(SOCKET.x,.03,-.408)
		var steel := Core.Finish.material("K.Steel")
		drive.game.primitives.box(rest,Vector3(0,.01,0),Vector3(.108,.020,.084),steel)
		drive.game.primitives.box(rest,Vector3(0,.22,0),Vector3(.038,.40,.038),steel)
		drive.game.primitives.box(rest,Vector3(0,.427,0),Vector3(.096,.036,.034),steel)
		for side in [-1,1]:
			var jaw: MeshInstance3D = drive.game.primitives.box(rest,Vector3(side*.028,.436,0),Vector3(.049,.014,.033),steel)
			jaw.rotation.z = side*PI*.25
	rest.show()
	var grip: String = drive.strokes.push_neck_plug.contact
	var open: bool = drive.game.model.assemblies.head_frame.slots[grip]!=""
	var radius := .0445 if open else .036
	for index in [3,4]:
		rest.get_child(index).position.y = .49+.028-sqrt(2.0)*(radius+.007)
	rest.scale.y = 1-.94*smoothstep(.6,1,drive._stroke("push_neck_plug"))

static func update(drive: Node) -> void:
	_cradle(drive)
	if drive.made.has("mast_up") and not drive.made.has("couple_neck"):_cable(drive)
	if not drive.made.has("couple_neck"):
		if not drive.powered.is_empty():
			for lamp in drive.powered.lamps:
				if is_instance_valid(lamp):lamp.material_override = null
			drive.powered.clear()
		return
	if not drive.powered.is_empty() and is_instance_valid(drive.powered.lamps[0]):return
	# Cache only the powered parts. The fan can now run without rebuilding
	# the stand, its collision shapes or the rest of the head each frame.
	var rotor := {}
	var lamps := []
	for node in drive.game.runtime.node("head_frame").get_children():
		if not node is MeshInstance3D:continue
		var sid: String = node.get_meta("slot_id","")
		if sid in drive.seats["HD-778"]:lamps.append(node)
		if drive.groups.get(sid)=="rotor":rotor[node] = Core.seat(sid)
	if lamps.size()!=3 or rotor.is_empty():return
	var green := StandardMaterial3D.new()
	green.albedo_color = Color("5eff83")
	green.emission_enabled = true
	green.emission = green.albedo_color
	green.emission_energy_multiplier = 2.0
	drive.powered = {"rotor":rotor,"lamps":lamps,"green":green,"age":0.0,"turns":0.0,"lit":0}

static func tick(drive: Node, delta: float) -> void:
	var state: Dictionary = drive.powered
	if state.is_empty():return
	state.age = minf(1,state.age+delta)
	while state.lit<state.lamps.size() and state.age>=state.lit*.14:
		state.lamps[state.lit].material_override = state.green
		state.lit += 1
	state.turns = fmod(state.turns+delta*2.6*smoothstep(.18,1,state.age),1)
	var spin := M.fan(true,state.turns,1)
	for node in state.rotor:
		node.transform = spin*state.rotor[node]
