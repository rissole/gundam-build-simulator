extends "res://scripts/equipment.gd"
## Operated scissor lift: one local button, vehicle steering and held height input.
## Shared support carries the operator and cargo through translation and rotation.
const CartModel = preload("res://assets/mobile-platform.glb")
const TIRE_RADIUS = .13
const Sweep = preload("res://scripts/motion_sweep.gd")
const Codec = preload("res://scripts/pose_codec.gd")
const Nudge = preload("res://scripts/loose_part_nudge.gd")
const ACCELERATION = 2.4
const BRAKING = 4.0
const TURN_SPEED = PI/3
const TURN_ACCELERATION = PI*4/3
const TURN_BRAKING = PI*2
const SCISSOR_LENGTH = 1.4
const SCISSOR_BASE = .18
const CALL_DURATION = 0.9
var spec: Dictionary
var height = .45
var moving = false
var mode = ""
var speed = 0.0
var turn_speed = 0.0
var blocked_reason = ""
## The drive hint prints the hold reason, so the registry does not toast it.
var reports_holds_itself := true
var call_remaining = 0.0
var deck: AnimatableBody3D
var base: StaticBody3D
var gate: CollisionShape3D
var wheels: Array[MeshInstance3D] = []
var rear_gate: MeshInstance3D
var scissors: Array[Dictionary] = []
var drive_controls: CanvasLayer
var operate_button: MeshInstance3D
var call_button: MeshInstance3D

func setup(workshop: Node3D, definition: Dictionary) -> void:
	game = workshop;spec = definition;equipment_id = "mobile_platform"
	height = spec.heights[0];position = AssemblyRuntime.vec(spec.parking)
	base = StaticBody3D.new();base.name = "MobilePlatformBase";add_child(base)
	deck = AnimatableBody3D.new();deck.name = "MobilePlatformDeck";deck.sync_to_physics = false;add_child(deck)
	var size = Vector2(spec.deck_size[0],spec.deck_size[1])
	# The Blender file is posed at full height. The physics bodies own the
	# live transforms, so take each mesh in its assembly's local coordinates.
	var model = CartModel.instantiate()
	# The parts leave the imported scene, so they must stop naming it as owner.
	for part in model.find_children("*","",true,false):
		part.owner = null
	var basket = model.get_node("Basket")
	for part in basket.get_children():
		part.reparent(deck,false)
	for part in model.get_children():
		if part != basket:
			part.reparent(base,false)
	model.free()
	operate_button = deck.get_node("Operate")
	operate_button.set_meta("control_bank",deck)
	rear_gate = deck.get_node("RearGate")

	_solid(deck,Vector3(0,-.06,0),Vector3(size.x,.12,size.y))
	for x in [-size.x/2+.035,size.x/2-.035]:
		for z in [-size.y/2+.035,size.y/2-.035]:
			_solid(deck,Vector3(x,.52,z),Vector3(.07,1.04,.07))
		for y in [.53,1.05]:
			_solid(deck,Vector3(x,y,0),Vector3(.07,.07,size.y-.14))
	for y in [.53,1.05]:
		_solid(deck,Vector3(0,y,-size.y/2+.035),Vector3(size.x,.07,.07))
	gate = _solid(deck,Vector3(0,.6,size.y/2-.035),Vector3(size.x-.14,1.0,.07))

	var width: float = spec.size[0]
	var nose: float = spec.size[1]/2
	var hull = PackedVector3Array()
	for y in [.07,.21]:
		for side in [-1,1]:
			hull.append(Vector3(side*.5,y,-nose))
			hull.append(Vector3(side*width/2,y,-size.y/2-.2))
			hull.append(Vector3(side*width/2,y,size.y/2))
	_convex(base,hull)
	for side in [-1,1]:
		for end in [-1,1]:
			var wheel: MeshInstance3D = base.get_node("Wheel_%d_%d" % [side,end])
			_solid(base,wheel.position,Vector3(.22,.26,.30))
			wheels.append(wheel)
		for tier in range(2):
			for direction in [-1,1]:
				var bar = _solid(base,Vector3.ZERO,Vector3(.055,.065,SCISSOR_LENGTH))
				var arm: MeshInstance3D = base.get_node("Arm_%d_%d_%d" % [side,tier,direction])
				scissors.append({"shape":bar,"visual":arm,"x":side*.43+direction*.035,"tier":tier,"sign":direction})
	# The walking hull is a wedge; its visible skin is a thin closed plate.
	var points = PackedVector3Array()
	for x in [-size.x/2,size.x/2]:
		points.append(Vector3(x,0,size.y/2));points.append(Vector3(x,height,size.y/2));points.append(Vector3(x,0,spec.size[1]/2))
	_convex(base,points)
	# The chassis carries this control when the platform is away from parking.
	_solid(base,Vector3(.69,.49,1.05),Vector3(.10,.80,.12))
	call_button = preload("res://scripts/equipment_button.gd").lift_key(base,Vector3(.78,.87,1.05),PI/2,"down")
	drive_controls = preload("res://scripts/platform_drive_controls.gd").new();add_child(drive_controls);drive_controls.setup(self)
	_make_parking_mark()
	_pose()

func _solid(parent: CollisionObject3D, at: Vector3, size: Vector3) -> CollisionShape3D:
	var col = CollisionShape3D.new()
	col.position = at
	col.shape = BoxShape3D.new()
	col.shape.size = size
	parent.add_child(col)
	return col

func _convex(parent: CollisionObject3D, points: PackedVector3Array) -> void:
	var collision = CollisionShape3D.new()
	var shape = ConvexPolygonShape3D.new()
	shape.points = points
	collision.shape = shape
	parent.add_child(collision)

func _make_parking_mark() -> void:
	const Hangar = preload("res://scripts/hangar_dressing.gd")
	var mark := MultiMeshInstance3D.new()
	mark.name = "PlatformParking"
	mark.top_level = true
	add_child(mark)
	mark.global_position = position+Vector3.UP*.006
	mark.layers = Hangar.Shell.LAYER
	mark.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	mark.material_override = Hangar.floor_line(Color(Hangar.MARKING))
	var half := Vector2(spec.size[0]/2+.25,spec.size[1]/2+.25)
	var border := MultiMesh.new()
	border.transform_format = MultiMesh.TRANSFORM_3D
	border.mesh = Hangar.paint_plane()
	border.instance_count = 4
	for i in 2:
		var side := 2*i-1
		border.set_instance_transform(i,Transform3D(Basis.from_scale(Vector3(Hangar.LINE,1,half.y*2)),Vector3(side*half.x,0,0)))
		border.set_instance_transform(i+2,Transform3D(Basis.from_scale(Vector3(half.x*2-Hangar.LINE,1,Hangar.LINE)),Vector3(0,0,side*half.y)))
	mark.multimesh = border
	# Leave the direction visible beyond the nose even with the platform parked.
	var arrow := Hangar.floor_line(Color(Hangar.MARKING))
	arrow.set_shader_parameter("arrow",true)
	Hangar.floor_mark(mark,Vector3(0,0,-half.y-.39),Vector2(.48,.56),arrow)

func controls() -> Array[Dictionary]:
	var result: Array[Dictionary] = [control_entry(operate_button,"operate","Stop operating" if drive_controls.is_open else "Operate",.18,{"point":operate_button.global_position,"allowed":[deck],"success_toast":false})]
	if height>spec.heights[0]+.001:
		result.append(control_entry(call_button,"call","Call platform down",.14,{"point":call_button.global_position,"allowed":[base]}))
	return result

## Its Operate button glows while a refusal asks for the platform to be moved.
func refusal_controls(reason: String) -> Array[Dictionary]:
	return controls().filter(func(entry):return entry.action == "operate") if reason.begins_with("Move the mobile platform") else ([] as Array[Dictionary])

func operate_access_error() -> String:
	if rider() == null:return "Step onto the platform to operate it."
	if game.camera.global_position.distance_to(operate_button.global_position)>game.REACH:return "Move within reach of the platform control."
	if not game._visible(operate_button.global_position,[deck]):return "Move to see the platform control."
	return ""

func hardware() -> Array[RID]:
	var result: Array[RID] = [];Sweep.collect_rids(self,result);return result
func carries(body: CollisionObject3D) -> bool:return body == deck
func cargo_decks() -> Array[Dictionary]:
	return [{"body":deck,"bounds":AABB(Vector3(-spec.deck_size[0]/2,-.01,-spec.deck_size[1]/2),Vector3(spec.deck_size[0],.06,spec.deck_size[1]))}]
func action_error(action: String) -> String:
	if game.paused:return "Resume the workshop before operating the work platform."
	if action=="operate":
		if mode=="call":return "Wait for the platform to lower."
		return operate_access_error()
	if action=="call":
		if height<=spec.heights[0]+.001:return "Ride the platform up first."
		if drive_controls.is_open:return "Leave the controls before calling the platform."
		return ""
	return "Unknown work platform control."
func request(action: String) -> String:
	var error = action_error(action)
	if not error.is_empty():return error
	if action=="call":
		speed = 0;turn_speed = 0;moving = true;mode = "call"
		call_remaining = CALL_DURATION
		blocked_reason = "";motion_obstruction = {}
		_pose();return ""
	# Operate toggles: pressed while driving, it hands the controls back.
	if drive_controls.is_open:drive_controls.shut();return ""
	return drive_controls.open()

## Halt is also used on operation exit, pause and collision: no stored momentum.
func halt() -> void:
	speed = 0;turn_speed = 0;moving = false;mode = ""
	call_remaining = 0
	blocked_reason = "";motion_obstruction = {};_pose()

func ground_drive_error() -> String:
	var rail = game.equipment.get_equipment("leg_rail")
	if rail!=null:
		var reason: String = rail.busy_reason("mobile_platform")
		if not reason.is_empty():return reason
	return game.equipment.travel_error(equipment_id,0,0)

## x steers right/left; y drives back/forward, always in the vehicle's frame.
## Turning in place is intentional for positioning in the workshop's tight bays.
func drive(input: Vector2, delta: float) -> void:
	motion_obstruction = {};blocked_reason = ""
	if game.paused:halt();return
	var dt = clampf(delta,0,.05)
	speed = move_toward(speed,clampf(-input.y,-1,1)*spec.speed,(BRAKING if is_zero_approx(input.y) else ACCELERATION)*dt)
	turn_speed = move_toward(turn_speed,clampf(-input.x,-1,1)*TURN_SPEED,(TURN_BRAKING if is_zero_approx(input.x) else TURN_ACCELERATION)*dt)
	moving = not is_zero_approx(speed) or not is_zero_approx(turn_speed);mode = "drive" if moving else ""
	if not moving:_pose();return
	blocked_reason = ground_drive_error()
	if not blocked_reason.is_empty():_blocked();return
	var from = global_transform
	var destination = from
	destination.basis = (Basis(Vector3.UP,turn_speed*dt)*from.basis).orthonormalized()
	destination.origin += -(from.basis.z+destination.basis.z).normalized()*speed*dt
	var shapes: Array[Dictionary] = []
	Sweep.collect_shapes(self,from.affine_inverse(),shapes)
	for body in passengers():Sweep.collect_shapes(body,from.affine_inverse(),shapes)
	var hit = Nudge.move(self,shapes,destination,without_passengers(hardware()))
	blocked_reason = hit.get("error","")
	var chest_lift = game.equipment.get_equipment("chest_lift")
	if hit.is_empty() and chest_lift != null:
		blocked_reason = chest_lift.pit_error(AABB(Vector3(-spec.size[0]/2,0,-spec.size[1]/2),Vector3(spec.size[0],0,spec.size[1])),destination)
	if blocked_reason.is_empty():
		global_transform = destination
		for wheel in wheels:
			wheel.rotate_x(-(speed+turn_speed*wheel.position.x)*dt/TIRE_RADIUS)
	else:speed = 0;turn_speed = 0;moving = false
	_pose()

func _blocked() -> void:
	speed = 0;turn_speed = 0;moving = false;_pose()

## Only the held input moves the deck; releasing holds any intermediate height.
func lift(direction: float, delta: float) -> void:
	speed = 0;turn_speed = 0;moving = false;mode = "";motion_obstruction = {};blocked_reason = ""
	if game.paused or is_zero_approx(direction):_pose();return
	var next = clampf(height+clampf(direction,-1,1)*spec.lift_speed*clampf(delta,0,.05),spec.heights[0],spec.heights[-1])
	if is_equal_approx(next,height):_pose();return
	blocked_reason = _height_error(next)
	if not blocked_reason.is_empty():_pose();return
	height = next;moving = true;mode = "height";_pose()

func physics(delta: float) -> void:
	if drive_controls.is_open:drive_controls.physics(delta)
	elif mode=="call" and moving and not game.paused:
		var step = minf(delta,.05)
		var fraction = maxf(0.0,1.0-step/call_remaining)
		var next = spec.heights[0]+(height-spec.heights[0])*pow(fraction,3)
		motion_obstruction = {};blocked_reason = _height_error(next)
		if blocked_reason.is_empty():
			height = next
			call_remaining = maxf(0.0,call_remaining-step)
		if is_equal_approx(height,spec.heights[0]):moving = false;mode = "";call_remaining = 0
		_pose()

func _scissor_pose(entry: Dictionary, value: float) -> Transform3D:
	var rise = (value-.12-SCISSOR_BASE)/2
	var span = sqrt(maxf(.001,SCISSOR_LENGTH*SCISSOR_LENGTH-rise*rise))
	var angle = -float(entry.sign)*atan2(rise,span)
	return Transform3D(Basis(Vector3.RIGHT,angle),Vector3(entry.x,SCISSOR_BASE+(entry.tier+.5)*rise,0))

func _height_error(next: float) -> String:
	var interlock: String = game.equipment.travel_error(equipment_id,height,next)
	if not interlock.is_empty():return interlock
	var shapes: Array[Dictionary] = [];var inverse = global_transform.affine_inverse()
	Sweep.collect_shapes(deck,inverse,shapes)
	for body in passengers():Sweep.collect_shapes(body,inverse,shapes)
	var groups = [{"shapes":shapes,"linear":true,"margin":-.002,"frame":func(pose):return pose},
		{"shapes_at":func(_pose,p):
			var bars: Array = []
			for entry in scissors:bars.append({"shape":entry.shape.shape,"world":global_transform*_scissor_pose(entry,lerpf(height,next,p))})
			return bars,"margin":-.002}]
	var destination = global_transform.translated(Vector3.UP*(next-height))
	var samples = maxi(2,ceili(absf(next-height)*3/.025))
	return EquipmentRegistry.Motion.sweep(self,groups,samples,func(p):return global_transform.interpolate_with(destination,p),without_passengers(hardware())).get("error","")

func _pose() -> void:
	deck.position.y = height
	gate.disabled = not moving and not drive_controls.is_open and is_equal_approx(height,spec.heights[0]);rear_gate.visible = not gate.disabled
	for entry in scissors:
		var pose = _scissor_pose(entry,height);entry.shape.transform = pose;entry.visual.transform = pose
	base.force_update_transform();PhysicsServer3D.body_set_state(base.get_rid(),PhysicsServer3D.BODY_STATE_TRANSFORM,base.global_transform)

func status_text() -> String:
	if not blocked_reason.is_empty():return "Platform waiting\n"+blocked_reason
	if drive_controls.is_open:return "W/S drive · A/D steer\nSpace up · C down · E leave"
	return "Platform · %.2f m"%height+("\nParking bay" if parked() else "\nOperate")

func parked() -> bool:
	# Fit the actual rotated footprint inside the marked berth, including the ramp.
	var size = Vector3(spec.size[0],.1,spec.size[1])
	var bounds: AABB = transform*AABB(-size/2,size)
	var centre = AssemblyRuntime.vec(spec.parking)
	return bounds.position.x>=centre.x-size.x/2-.25 and bounds.end.x<=centre.x+size.x/2+.25 and bounds.position.z>=centre.z-size.z/2-.25 and bounds.end.z<=centre.z+size.z/2+.25 and is_equal_approx(height,spec.heights[0])
func busy_reason(subject: String) -> String:
	if subject in ["source_roll","arm_upend","bulky_tilt"] and (not parked() or moving):return "Return the movable work platform to parking first."
	return ""
func capture() -> Dictionary:
	return {"version":3,"position":Codec.vector(position),"yaw":rotation.y,"height":height}
func validate(data: Variant, _candidate: AssemblyModel = null, _world: Dictionary = {}) -> Array[String]:
	if not Codec.same_keys(data,["version","position","yaw","height"]) or data.version!=3:return ["Invalid mobile platform snapshot."]
	if not Codec.valid_vector(data.position) or not is_zero_approx(data.position[1]) or not Codec.number(data.yaw):return ["Invalid work platform pose."]
	if not Codec.number(data.height) or data.height<spec.heights[0] or data.height>spec.heights[-1]:return ["Work platform height exceeds its limits."]
	return []
func apply(data: Dictionary) -> void:
	if not validate(data).is_empty():return
	drive_controls.shut();halt();position = Codec.to_vector(data.position);rotation.y = data.yaw;height = data.height;_pose()
