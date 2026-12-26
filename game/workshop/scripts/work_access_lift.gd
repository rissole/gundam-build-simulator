class_name WorkAccessLift
extends "res://scripts/equipment.gd"
## Powered personnel platform. Heights describe the top of the walking deck.
const SPEED = 0.75
const CALL_DURATION = 0.9
const THICKNESS = 0.12
## Each tick reserves only the next stretch of travel. Anything further along
## the route holds the car when it gets there, not when it is called.
## A player standing at a landing may lean this far into the shaft; the arriving
## car nudges them back instead of refusing the call they just made.
const PLAYER_TOLERANCE = 0.2
const Sweep = preload("res://scripts/motion_sweep.gd")
## Short name used on controls and labels; the registry id is "<name>_lift".
var lift_name = ""
var deck: AnimatableBody3D
var gate: CollisionShape3D
var deck_size = Vector2(2, 5)
var stops: Array[float] = []
var height = 0.15
var destination = 0.15
var moving = false
## Only landing calls use a timed ease-out. Obstruction/pause time is excluded.
var _call_remaining = 0.0
var blocked_reason = ""
var _buttons: Array[Dictionary] = []
var _gate_mesh: MeshInstance3D
var _hardware: Array[RID] = []
var layout_options: Dictionary = {}
var side_gates: Array[CollisionShape3D] = []
const Finish = preload("res://scripts/lift_finish.gd")
var finish: Finish
var _guide_carriages: Array[AnimatableBody3D] = []

func setup(workshop: Node3D, id: String, origin: Vector3, size: Vector2, levels: Array[float], options: Dictionary = {}) -> void:
	game = workshop;layout_options = options
	equipment_id = id+"_lift"
	lift_name = id
	if options.has("guide_top") and options.get("side_doors",false):finish=Finish.new()
	position = origin
	deck_size = size
	stops.assign(levels)
	stops.sort()
	height = stops[0]
	destination = height
	var steel = game.material(Color("485f68"), 0.6)
	var yellow = game.material(Color("edbd59"), 0.2)
	deck = AnimatableBody3D.new()
	deck.name = id + "Deck"
	deck.collision_layer = PhysicsLayers.WORLD
	deck.collision_mask = 0
	deck.sync_to_physics = false
	add_child(deck)
	_hardware.append(deck.get_rid())
	_solid(deck, Vector3(0,-THICKNESS/2,0), Vector3(size.x,THICKNESS,size.y),steel)
	for x in [-size.x/2+0.04,size.x/2-0.04]:
		for z in [-size.y/2+0.04,size.y/2-0.04]:
			_solid(deck,Vector3(x,0.52,z),Vector3(0.06,1.04,0.06),yellow)
		if layout_options.get("side_doors",false):
			var center: float = layout_options.get("door_center_z",.25)
			var width: float = layout_options.get("door_width",1.5)
			var front = center-width/2
			var rear = center+width/2
			_solid(deck,Vector3(x,1.05,(-size.y/2+front)/2),Vector3(.06,.06,front+size.y/2),yellow)
			_solid(deck,Vector3(x,1.05,(size.y/2+rear)/2),Vector3(.06,.06,size.y/2-rear),yellow)
			var door = _solid(deck,Vector3(x,.62,center),Vector3(.06,1,width),yellow)
			door.set_meta("side",-1 if x<0 else 1)
			side_gates.append(door)
		else:_solid(deck,Vector3(x,1.05,0),Vector3(0.06,0.06,size.y),yellow)
	_solid(deck,Vector3(0,1.05,-size.y/2+0.04),Vector3(size.x,0.06,0.06),yellow)
	gate = _solid(deck,Vector3(0,0.62,size.y/2-0.04),Vector3(size.x-0.12,1.0,0.06),yellow)
	_gate_mesh = gate.get_meta("visual")
	if layout_options.get("side_doors",false):
		# Solid rear wall; the authored landing chooses which side opens.
		_make_side_landings(steel,yellow)
	else:_make_ground_ramp(size,steel)
	_make_guides(steel,yellow)
	if finish:finish.install(self)
	if layout_options.has("cantilever_beams"):
		var beams: Dictionary = layout_options.cantilever_beams
		for z in beams.z_positions:
			var member = _solid(deck,Vector3(beams.position_x,beams.position_y,z),Vector3(beams.span_x,beams.height,beams.depth),steel)
			member.name = "CantileverDeckBeam"
	var panel_at = Vector3(size.x/2-.07,1.1,0) if side_gates.is_empty() else Vector3(1.1,1.1,-1.12)
	if layout_options.has("panel_position"):panel_at=AssemblyRuntime.vec(layout_options.panel_position)
	_solid(deck,panel_at,Vector3(0.12,0.52,0.36) if side_gates.is_empty() else Vector3(.36,.52,.12),steel)
	for pair in [["up",.12],["down",-.12]]:
		_button(deck,panel_at+Vector3(-.09,float(pair[1]),0) if side_gates.is_empty() else panel_at+Vector3(0,float(pair[1]),.1),pair[0],yellow)
	if side_gates.is_empty():
		var call_post = StaticBody3D.new()
		add_child(call_post)
		_hardware.append(call_post.get_rid())
		_solid(call_post,Vector3(size.x/2+0.25,0.55,size.y/2+0.3),Vector3(0.08,1.1,0.08),steel)
		_button(self,Vector3(size.x/2+0.25,1.1,size.y/2+0.3),"ground",yellow)
	_pose()

func _make_ground_ramp(size: Vector2, steel: Material) -> void:
	# Open ground entrance has a shallow solid ramp, usable without jumping.
	var ramp = StaticBody3D.new()
	add_child(ramp)
	_hardware.append(ramp.get_rid())
	var points = PackedVector3Array()
	for x in [-size.x/2+0.12,size.x/2-0.12]:
		points.append(Vector3(x,0,size.y/2))
		points.append(Vector3(x,stops[0],size.y/2))
		points.append(Vector3(x,0,size.y/2+1.2))
	var ramp_shape = ConvexPolygonShape3D.new()
	ramp_shape.points = points
	var ramp_collision = CollisionShape3D.new()
	ramp_collision.shape = ramp_shape
	ramp.add_child(ramp_collision)
	var surface = SurfaceTool.new()
	surface.begin(Mesh.PRIMITIVE_TRIANGLES)
	for index in [1,4,2,4,5,2,0,1,2,3,5,4,0,3,1,3,4,1,0,2,3,3,2,5]:surface.add_vertex(points[index])
	surface.generate_normals()
	var ramp_mesh = MeshInstance3D.new()
	ramp_mesh.mesh = surface.commit()
	ramp_mesh.material_override = steel
	ramp.add_child(ramp_mesh)

func _make_side_landings(steel: Material, yellow: Material) -> void:
	var center: float = layout_options.get("door_center_z",.25)
	var width: float = layout_options.get("door_width",1.5)
	for side in [-1,1]:
		var fixed = StaticBody3D.new();add_child(fixed);_hardware.append(fixed.get_rid())
		# A ramp only at a ground entrance; never make a false doorway.
		if _door_side(0) in [0,side]:
			var points = PackedVector3Array()
			for z in [center-width/2,center+width/2]:
				points.append(Vector3(side*deck_size.x/2,0,z))
				points.append(Vector3(side*deck_size.x/2,stops[0],z))
				points.append(Vector3(side*(deck_size.x/2+1.2),0,z))
			var ramp_shape = ConvexPolygonShape3D.new();ramp_shape.points=points
			var collision = CollisionShape3D.new();collision.shape=ramp_shape;fixed.add_child(collision)
			if not finish:
				var mesh = MeshInstance3D.new();mesh.mesh=ramp_shape.get_debug_mesh();mesh.material_override=steel;fixed.add_child(mesh)
		for index in range(stops.size()):
			if not _door_side(index) in [0,side]:continue
			_call_station(fixed,side,index,center-width/2-float(layout_options.get("door_call_margin",.1)),steel,yellow)

## A landing's call box (decision C3): bolted to the guide mast on the door's
## side, on the mast's free face clear of the car's sleeve; where that side has
## no mast, on a post standing on the landing. Its key faces the landing.
func _call_station(fixed: StaticBody3D, side: int, index: int, door_edge: float, steel: Material, yellow: Material) -> void:
	var h: float = stops[index]+1.0
	var posts: Array = layout_options.get("call_posts",[])
	var post = posts[index] if index<posts.size() else [side*(deck_size.x/2+.22),door_edge-.12]
	var mast = null
	if post==null:
		for placement in layout_options.get("guide_positions",[]):
			if signf(float(placement[0]))==side and (mast==null or float(placement[1])>float(mast[1])):mast = placement
	var at: Vector3
	if mast!=null:
		# The mast is 0.16 m deep; the box sits on its +z face.
		at = Vector3(float(mast[0]),h,float(mast[1])+.08+.12)
		_solid(fixed,at,Vector3(.10,.30,.24),steel)
	else:
		at = Vector3(float(post[0]),h,float(post[1]))
		_solid(fixed,at,Vector3(.10,.30,.24),steel)
		var base: float = 0.0 if index==0 else stops[index]
		_solid(fixed,Vector3(at.x,(base+h-.15)/2,at.z),Vector3(.08,h-.15-base,.08),steel)
	_button(self,at+Vector3(side*(.05+.0275),0,0),"stop"+str(index),yellow,side*PI/2)

## Zero preserves the generic lift's two-door behavior; the workshop supplies
## one signed X side per stop. Doors stay closed if stopped between landings.
func _door_side(index: int) -> int:
	var sides: Array = layout_options.get("door_sides",[])
	return int(sides[index]) if index>=0 and index<sides.size() else 0

func door_open(side: int) -> bool:
	if moving:return false
	for index in stops.size():
		if is_equal_approx(height,stops[index]):return _door_side(index) in [0,side]
	return false

func _make_guides(steel: Material, yellow: Material) -> void:
	# Twin rack drives carry the platform into floor-anchored guides. Both live
	# beside the far corners; the central +Z boarding opening remains clear.
	var supports = StaticBody3D.new()
	supports.name = "FloorAnchoredLiftGuides"
	add_child(supports)
	_hardware.append(supports.get_rid())
	var top: float = layout_options.get("guide_top",stops[-1]+1.4)
	var placements: Array = layout_options.get("guide_positions",[[-(deck_size.x/2+.04),deck_size.y/2-.4],[deck_size.x/2+.04,deck_size.y/2-.4]])
	for placement in placements:
		var x: float = placement[0]
		var z: float = placement[1]
		_solid(supports,Vector3(x,0.10,z),Vector3(0.10,0.20,0.55),steel)
		_solid(supports,Vector3(x,top/2,z),Vector3(0.10,top,0.16),steel)
		if not finish:game.box(supports,Vector3(x,top/2,z-0.09),Vector3(0.04,top-0.20,0.02),yellow)
		var carrier: CollisionObject3D = deck
		var shoe_y = .20
		if layout_options.has("guide_top"):
			# A short sliding mast connects the car to the rack carriage. At
			# the final .6 m of travel the carriage stays on the guide while
			# the car sleeve rises along its mast. At ground nothing enters
			# the floor. Both are open above, below the crane bridge.
			var carriage = AnimatableBody3D.new()
			carriage.name = "GuideCarriageFrame_"+str(x)+"_"+str(z)
			carriage.sync_to_physics = false
			carriage.collision_layer = PhysicsLayers.WORLD;carriage.collision_mask = 0
			add_child(carriage);_hardware.append(carriage.get_rid())
			_guide_carriages.append(carriage)
			carrier = carriage;shoe_y = 0
			_solid(carriage,Vector3(x,.35,z-.08),Vector3(.12,.70,.12),steel)
			_solid(deck,Vector3(x,.40,z-.08),Vector3(.22,.80,.22),steel)
			var connector = _solid(deck,Vector3(x*.92,.12,z*.92),Vector3(.30,.24,.30),steel)
			if not finish:
				var connector_visual: MeshInstance3D = connector.get_meta("visual")
				connector_visual.mesh.size = Vector3(.29,.23,.29);connector_visual.position.y += .005
		var shoe = _solid(carrier,Vector3(x,shoe_y,z-0.08),Vector3(.22,.40,.22),steel)
		if not finish and layout_options.has("guide_top"):
			# The outer car sleeve shares this footprint at the lower stops.
			# Keep the solid shoe, but recess its visual inside the sleeve.
			var visual: MeshInstance3D = shoe.get_meta("visual")
			visual.mesh.size = Vector3(.21,.396,.21);visual.position.y += .006
		shoe.name = ("GuideCarriage_"+str(x)+"_"+str(z)) if layout_options.has("guide_positions") else ("GuideCarriageLeft" if x < 0 else "GuideCarriageRight")
		if finish:continue
		var drive = MeshInstance3D.new()
		var pinion = CylinderMesh.new()
		pinion.top_radius = 0.10
		pinion.bottom_radius = 0.10
		pinion.height = 0.10
		drive.mesh = pinion
		drive.material_override = yellow
		drive.position = Vector3(x,shoe_y,z-0.20)
		drive.rotation.z = PI/2
		carrier.add_child(drive)

## What the car and its guides take of the hall, floor to the head of a person in the
## car at its height or the top of the guides, in the world. Open air inside.
const HEADROOM = 2.0
func shaft() -> AABB:
	var ground: Array = layout_options.get("shaft_size",[deck_size.x,deck_size.y])
	var top: float = maxf(layout_options.get("guide_top",stops[-1]+1.4),height+HEADROOM)
	return global_transform*AABB(Vector3(-ground[0]/2.0,0,-ground[1]/2.0),Vector3(ground[0],top,ground[1]))

func _solid(parent: CollisionObject3D, at: Vector3, size: Vector3, mat: Material) -> CollisionShape3D:
	var visual: MeshInstance3D
	if size in [Vector3(.10,.30,.24),Vector3(.36,.52,.12),Vector3(.12,.52,.36)]:
		visual = game.box(parent,at,size,mat)
		visual.mesh = preload("res://scripts/control_finish.gd").mesh("car" if parent==deck else "call",size)
		visual.material_override = null
	elif finish:
		# Only the independently switched gates need a visual per shape.
		if parent==deck and size.y==1.0:
			visual=Finish.mount(deck,"rear" if size.x>1 else "side")
			visual.position=Vector3(at.x,.56,at.z)
	else:
		visual=game.box(parent,at,size,mat)
		# Rail uprights end at the underside of the handrail. Only the visible
		# joint changes; the accepted collision and passenger envelope stays intact.
		if size.is_equal_approx(Vector3(.06,1.04,.06)):
			visual.mesh.size.y = 1.02;visual.position.y -= .01
		elif is_equal_approx(size.y,.06):
			if size.z>.1:visual.mesh.size.z -= .08
			else:visual.mesh.size.x -= .16
		elif is_equal_approx(size.y,1.0) and size.x>1.0:
			visual.mesh.size.x -= .025
		elif size.is_equal_approx(Vector3(.10,.20,.55)):
			visual.mesh.size.x = .14
		# Car wall and gate panels reach down to the car floor (decision C3); the
		# accepted collision envelope stays as it is.
		if is_equal_approx(size.y,1.0) and parent==deck:
			visual.mesh.size.y = at.y+size.y/2;visual.position.y = visual.mesh.size.y/2
	var shape = CollisionShape3D.new()
	var box = BoxShape3D.new()
	box.size = size
	shape.shape = box
	shape.position = at
	parent.add_child(shape)
	if visual:shape.set_meta("visual",visual)
	return shape

func _button(parent: Node3D, at: Vector3, action: String, _mat: Material, yaw: float = NAN) -> void:
	var kind := action if action in ["up","down"] else "landing"
	var title = lift_name.capitalize()+" lift · "+(action.capitalize() if action in ["up","down"] else "Call to this landing")
	if is_nan(yaw):yaw = -PI/2 if side_gates.is_empty() else 0.0
	var node = preload("res://scripts/equipment_button.gd").lift_key(parent,at,yaw,kind)
	_buttons.append(control_entry(node,action,title,.11,{"equipment_id":equipment_id,"title":title}))

func controls() -> Array[Dictionary]:
	var result: Array[Dictionary] = []
	for button in _buttons:
		var entry = button.duplicate()
		entry.point = entry.node.global_position
		result.append(entry)
	return result

func _target(action: String) -> float:
	if action == "ground":return stops[0]
	if action == "up":
		for level in stops:
			if level > height+0.01:return level
	if action == "down":
		for index in range(stops.size()-1,-1,-1):
			if stops[index] < height-0.01:return stops[index]
	if action.begins_with("stop") and action.substr(4).is_valid_int():
		var index = int(action.substr(4))
		if index >= 0 and index < stops.size():return stops[index]
	return height

func _is_call(action: String) -> bool:
	return action == "ground" or action.begins_with("stop")

## Landing calls interrupt any trip at its current height. Onboard controls can
## retarget a held trip, so a rider is never trapped by an obstruction.
func action_error(action: String) -> String:
	if game.paused:return "Resume the workshop before operating the lift."
	if moving:return "Wait for the lift to stop." if blocked_reason.is_empty() and not _is_call(action) else ""
	if is_equal_approx(_target(action),height):return "Step into the lift." if _is_call(action) else "Choose another level."
	return ""

## Obstructions never refuse a request: the trip waits until they clear, and
## the confirmation names what it is waiting for.
func request(action: String) -> String:
	var error = action_error(action)
	if not error.is_empty():return error
	motion_obstruction = {}
	destination = _target(action)
	moving = not is_equal_approx(destination,height)
	_call_remaining = CALL_DURATION if moving and _is_call(action) else 0.0
	blocked_reason = _sweep_error(height,_ahead(0.0)) if moving else ""
	_pose()
	return ""

func status_text() -> String:
	if not blocked_reason.is_empty():return "%s LIFT WAITING\n%s" % [lift_name.to_upper(),blocked_reason]
	return "%s LIFT — %.2f m%s" % [lift_name.to_upper(),height," / moving" if moving else ""]

func physics(delta: float) -> void:
	if not moving or game.paused:return
	motion_obstruction = {}
	var next = move_toward(height,destination,SPEED*delta)
	if _call_remaining > 0.0:
		# Cubic ease-out reaches zero speed at the landing in a fixed duration,
		# regardless of distance. Rebase on the current pose after a held tick.
		var remaining_fraction = maxf(0.0,1.0-delta/_call_remaining)
		next = destination+(height-destination)*pow(remaining_fraction,3)
	blocked_reason = _sweep_error(height,_ahead(absf(next-height)))
	if not blocked_reason.is_empty():
		return
	height = next
	_call_remaining = maxf(0.0,_call_remaining-delta)
	if is_equal_approx(height,destination):
		height = destination
		moving = false
		_call_remaining = 0.0
	_pose()

## The end of the stretch reserved this tick, covering at least one step.
func _ahead(step: float) -> float:
	return EquipmentRegistry.Motion.ahead(height,destination,step)

## Only the deck rides; landings and ramps stay put.
func carries(body: CollisionObject3D) -> bool:return body == deck

func cargo_decks() -> Array[Dictionary]:
	return [{"body":deck,"bounds":AABB(Vector3(-deck_size.x/2,-.01,-deck_size.y/2),Vector3(deck_size.x,.06,deck_size.y))}]

## Fixed and deck-mounted bodies that travel with, or guide, this lift.
func hardware() -> Array[RID]:
	var excluded: Array[RID] = _hardware.duplicate()
	# Work controls may be mounted after setup by another equipment controller.
	Sweep.collect_rids(deck,excluded)
	return excluded

func busy_reason(subject: String) -> String:
	return "Wait for the lift to stop." if subject == equipment_id and moving else ""

func _sweep_error(from: float, to: float) -> String:
	# Reserve this short stretch continuously; thin obstacles cannot fall between samples.
	var current_rider = rider()
	var clearance = 1.12
	if current_rider != null:
		# A jumping rider is carried at their height above the deck; reserve it too.
		var lifted = maxf(0.0,current_rider.global_position.y-deck.global_position.y)
		for child in current_rider.get_children():
			if child is CollisionShape3D and not child.disabled:
				clearance = maxf(clearance,lifted+child.position.y+child.shape.get_debug_mesh().get_aabb().end.y+0.06)
	var low = minf(from,to)-THICKNESS+0.008
	var high = maxf(from,to)+clearance
	var box = BoxShape3D.new()
	box.size = Vector3(deck_size.x-0.006,high-low,deck_size.y-0.006)
	var excluded: Array[RID] = without_passengers(hardware())
	var riders = passengers()
	var route = global_transform*Transform3D(Basis.IDENTITY,Vector3(0,(high+low)/2,0))
	var player = game.get("player") as CollisionObject3D
	var others = excluded.duplicate()
	if is_instance_valid(player) and not others.has(player.get_rid()):
		others.append(player.get_rid())
		var inset = BoxShape3D.new()
		inset.size = box.size-Vector3(2*PLAYER_TOLERANCE,0,2*PLAYER_TOLERANCE)
		if not EquipmentRegistry.Motion.overlap(self,inset,route,excluded,0.002,EquipmentRegistry.Motion.PLAYER).is_empty():return "Step back out of the lift doorway."
	var hit = EquipmentRegistry.Motion.overlap(self,box,route,others,0.002)
	if not hit.is_empty():return hit.error
	# Every payload reserves its actual solid, including overhang outside the deck.
	var shapes: Array[Dictionary] = []
	for body in riders:
		if body != current_rider:Sweep.collect_shapes(body,Transform3D.IDENTITY,shapes)
	if not shapes.is_empty():
		hit = EquipmentRegistry.Motion.sweep(self,[{"shapes":shapes,"linear":true,"margin":.001}],1,func(p):return Transform3D(Basis.IDENTITY,Vector3.UP*(to-from)*p),excluded)
		if not hit.is_empty():return hit.error
	# Equipment riding the deck reserves its own cargo route.
	var registry = game.get("equipment")
	return registry.travel_error(equipment_id,from,to) if registry != null else ""

func _pose() -> void:
	deck.position.y = height
	for carriage in _guide_carriages:
		carriage.position.y = minf(height+.20,float(layout_options.guide_top)-.20)
	if finish:finish.follow(_guide_carriages[0].position.y)
	var closed = not side_gates.is_empty() or moving or height > stops[0]+0.01
	gate.disabled = not closed
	_gate_mesh.visible = closed
	for door in side_gates:
		var open = door_open(door.get_meta("side"))
		door.disabled = open
		door.get_meta("visual").visible = not open
	var registry = game.get("equipment")
	if registry != null:registry.carrier_moved(equipment_id)

func capture() -> Dictionary:
	return {"height":height,"destination":destination,"moving":moving,"call_remaining":_call_remaining}

func validate(snapshot: Variant, _candidate: AssemblyModel = null, _world: Dictionary = {}) -> Array[String]:
	var errors: Array[String] = []
	for key in ["height","destination"]:
		if not snapshot.has(key) or not (snapshot[key] is float or snapshot[key] is int):
			errors.append("Lift %s requires numeric %s." % [lift_name,key])
		elif not is_finite(float(snapshot[key])) or float(snapshot[key]) < stops[0]-0.001 or float(snapshot[key]) > stops[-1]+0.001:
			errors.append("Lift %s has out-of-range %s." % [lift_name,key])
	if not snapshot.get("moving") is bool:errors.append("Lift %s requires a motion flag." % lift_name)
	var call_remaining: Variant = snapshot.get("call_remaining",0.0)
	if not (call_remaining is float or call_remaining is int) or not is_finite(float(call_remaining)) or float(call_remaining) < 0.0 or float(call_remaining) > CALL_DURATION:
		errors.append("Lift call time must be within its arrival duration.")
	if errors.is_empty():
		var target_is_stop = false
		for stop in stops:target_is_stop = target_is_stop or is_equal_approx(float(snapshot.destination),stop)
		if not target_is_stop:errors.append("Lift destination must be a configured stop.")
		if not snapshot.moving and not is_equal_approx(float(snapshot.height),float(snapshot.destination)):errors.append("A stopped lift must be at its destination.")
	return errors

func apply(snapshot: Dictionary) -> void:
	motion_obstruction = {}
	if not validate(snapshot).is_empty():return
	height = float(snapshot.height)
	destination = float(snapshot.destination)
	moving = snapshot.moving
	_call_remaining = float(snapshot.get("call_remaining",0.0)) if moving else 0.0
	blocked_reason = ""
	_pose()
