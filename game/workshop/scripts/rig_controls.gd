class_name RigControls
extends Node3D
## The shared tactile control kit (rig design language, Part A). A machine adds
## handles as data; the kit builds them on their posts or mechanisms, offers
## them as hold-E controls and turns the player's hand into machine requests.
##
## Five types, chosen from the motion:
## - "jog": spring-centred valve lever for powered travel (hold-to-run);
## - "selector": gated lever between named notches; the machine drives there
##   after you let go;
## - "grab": a part you move yourself along its one path (pins, slides);
## - "wheel": handwheel or crank, turned with the view held (spin);
## - "toggle": over-centre clamp on its own pivot.
##
## Every type but the wheel is hand-follow: your hand is a point in front of
## your eye at the distance you grabbed from; looking and stepping move it and
## the handle chases the nearest point on its path at its weight's speed. The
## kit owns no motion and no `moving` flag: machines move through their own
## guarded sweeps, and handles are posed from machine state at rest, so save
## shapes do not change. Machine interface (only what its handle types use):
##   kit_error(id, direction) -> String    interlock refusal; direction 0 = any
##   kit_at_end(id, direction) -> bool     an end stop (clack, no toast)
##   kit_verb(id) -> String                 optional: the prompt verb, "" for the kit's
##   kit_rate(id, rate)                    jog: -1..1, 0 stops
##   kit_status(id) -> String              jog: "stop" once it reached a stop
##   kit_value(id) -> float                wheel/grab position, toggle 0/1, selector notch
##   kit_goal(id, value)                   wheel/grab: chase this position
##   kit_set(id, closed) -> String         toggle: over-centre snap or break
##   kit_select(id, notch) -> String       selector: drive to a notch (-1 halts);
##                                         its kit_error direction is notch+1
##   kit_lamp(id) -> int                   1 green, -1 red (held up), 0 dark
## Handle frame (spec.at, spec.basis in the mount's frame): +y is the shaft at
## centre (toggle: angle 0), +x the positive throw, +z the pivot axis; a
## wheel's face looks along +z. Angles run from +y toward +x.
const EquipmentButton = preload("res://scripts/equipment_button.gd")
const RigSounds = preload("res://scripts/rig_sounds.gd")
const SLATE = Color("506971")
const DEEP = Color("39464b")
const YELLOW = Color("f6ad22")
const GRIP = Color("1c2025")
const STEEL = Color("b3b9bf")
const GREEN = Color("7fd47a")
const RED = Color("e0402f")
const LAMP_OFF = Color("2f383c")
const DEAD = .15
const SLIP = .3
## Weight: speed cap at the grip, m/s (heavy grabs use 0.3 of their stroke per second).
const WEIGHT = {"snap":3.0,"light":1.5,"medium":.6,"heavy":.35}
const TOGGLE_SNAP = .85
const TOGGLE_BREAK = .8
## A wheel let go this close to one of its `settle` stops runs on exactly onto it.
const SETTLE = .008
const WHEEL_SLACK = deg_to_rad(12)
const WHEEL_PLAY = deg_to_rad(10)
const WHEEL_BREAKOUT = deg_to_rad(30)
var game: Node
var machine: Node
var specs: Dictionary = {}
var parts: Dictionary = {}
var live: Dictionary = {}
## The control in hand: {id, distance, offset, spent, ...}; empty when none.
var grab: Dictionary = {}
var _materials: Dictionary = {}
## Seconds of play time (physics ticks), for rate-limiting sounds.
var clock := 0.0

func setup(workshop: Node, owner: Node) -> void:
	game = workshop;machine = owner;name = "RigControls"

# ------------------------------------------------------------------ building
func mat(color: Color, emissive: bool = false) -> Material:
	var key := color.to_html()+str(emissive)
	if not _materials.has(key):_materials[key] = game.material(color,.55 if color==STEEL else 0.0,emissive)
	return _materials[key]

## Adds one handle. Common keys: id, type, label, mount (Node3D), at, basis,
## stand (world, where a person works it), lamp (offset in the mount frame),
## post (true: a slate post from the floor to `post_top` below the pivot),
## radius (aim). Per type: jog {throw, length, weight}, toggle {open, closed,
## length}, wheel {radius, units_per_turn, clockwise, range, detents, screw},
## selector {notches: [{angle}], length}, grab {path: [Vector3], weight, lock,
## form ("pin", "tbar"), guide, quiet_end (0 or 1: no end thud there; the
## machine sounds its own seat)}.
func add(spec: Dictionary) -> void:
	var id: String = spec.id
	# Toggles snap: you yank them; the resistance near the work is their weight.
	spec.merge({"length":.45,"throw":25.0,"weight":"snap" if spec.get("type","")=="toggle" else "medium","radius":.12,"basis":Basis.IDENTITY,"at":Vector3.ZERO},false)
	specs[id] = spec
	var mount: Node3D = spec.get("mount",machine)
	var root := Node3D.new();root.name = "Kit_"+id;mount.add_child(root)
	root.transform = Transform3D(spec.basis,spec.at)
	var arm := Node3D.new();arm.name = "Arm";root.add_child(arm)
	var grip := Node3D.new();grip.name = "Grip";arm.add_child(grip)
	var record := {"root":root,"arm":arm,"grip":grip,"lamp":null,"lamp_state":99,"wheel":null}
	parts[id] = record
	live[id] = {"theta":0.0,"p":0.0,"angle":0.0,"target":0.0,"rate":0.0,"cue":{},"ticks":0.0}
	match str(spec.type):
		"jog","selector":_build_lever(spec,record)
		"toggle":_build_toggle(spec,record)
		"wheel":_build_wheel(spec,record)
		"grab":_build_grab(spec,record)
	if spec.get("post",false):_build_post(spec,root,mount)
	if spec.has("lamp"):_build_lamp(spec,record,mount)
	EquipmentButton.set_hold_handler(grip,_hold.bind(id))
	var players := {}
	for sound in ["one","hum"]:
		var player := AudioStreamPlayer3D.new();player.unit_size = 4;player.max_distance = 30;root.add_child(player)
		players[sound] = player
	players.hum.stream = RigSounds.stream("hum");players.hum.volume_db = -80
	record["players"] = players;record["played"] = {}
	_pose_rest(id,true)

func _box(parent: Node3D, at: Vector3, size: Vector3, color: Color) -> MeshInstance3D:
	var mesh := MeshInstance3D.new();var shape := BoxMesh.new();shape.size = size;mesh.mesh = shape
	mesh.material_override = mat(color);mesh.position = at;mesh.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	parent.add_child(mesh);return mesh

func _cylinder(parent: Node3D, at: Vector3, radius: float, height: float, color: Color, axis: Vector3 = Vector3.UP) -> MeshInstance3D:
	var mesh := MeshInstance3D.new();var shape := CylinderMesh.new();shape.top_radius = radius;shape.bottom_radius = radius;shape.height = height
	shape.radial_segments = 16;shape.rings = 1;mesh.mesh = shape;mesh.material_override = mat(color);mesh.position = at
	mesh.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	if not axis.is_equal_approx(Vector3.UP):mesh.basis = Basis(Quaternion(Vector3.UP,axis.normalized()))
	parent.add_child(mesh);return mesh

func _sphere(parent: Node3D, at: Vector3, radius: float, color: Color) -> MeshInstance3D:
	var mesh := MeshInstance3D.new();var shape := SphereMesh.new();shape.radius = radius;shape.height = radius*2
	shape.radial_segments = 16;shape.rings = 8;mesh.mesh = shape;mesh.material_override = mat(color);mesh.position = at
	mesh.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	parent.add_child(mesh);return mesh

## A spring-centred valve lever (or a gated selector): valve block at the
## pivot, yellow shaft, black ball knob. The cast gate plate shows the throw.
func _build_lever(spec: Dictionary, record: Dictionary) -> void:
	var length: float = spec.length
	_box(record.root,Vector3(0,-.07,0),Vector3(.16,.12,.15),DEEP).name = "ValveBlock"
	var gate := _box(record.root,Vector3(0,.0,0),Vector3(2*length*sin(deg_to_rad(float(spec.throw)))+.08,.012,.05),SLATE);gate.name = "GatePlate"
	if spec.type=="selector":
		for notch in spec.notches:
			var a: float = deg_to_rad(float(notch.angle))
			_box(record.root,Vector3(sin(a)*.06,.012,0),Vector3(.012,.01,.054),DEEP)
	_cylinder(record.arm,Vector3(0,length/2,0),.014,length,YELLOW).name = "Shaft"
	_sphere(record.grip,Vector3.ZERO,.028,GRIP).name = "Knob"
	record.grip.position = Vector3(0,length,0)

## An over-centre toggle clamp: a slate bracket, the yellow handle bar and a
## black grip sleeve at its end.
func _build_toggle(spec: Dictionary, record: Dictionary) -> void:
	var length: float = spec.get("length",.38)
	_box(record.root,Vector3(0,-.04,0),Vector3(.07,.1,.09),SLATE).name = "ToggleBracket"
	_cylinder(record.root,Vector3.ZERO,.022,.1,STEEL,Vector3.BACK).name = "TogglePin"
	_box(record.arm,Vector3(0,length*.45,0),Vector3(.028,length*.9,.036),YELLOW).name = "ToggleHandle"
	_cylinder(record.grip,Vector3.ZERO,.022,.13,GRIP).name = "GripSleeve"
	record.grip.position = Vector3(0,length,0)

## A handwheel: black rim, steel spokes and hub, a black spinner knob; a
## slate bearing block behind and, given `screw`, a steel lead screw from the
## hub along -z to the moving member.
func _build_wheel(spec: Dictionary, record: Dictionary) -> void:
	var r: float = spec.get("radius",.2)
	_box(record.root,Vector3(0,0,-.07),Vector3(.12,.14,.08),SLATE).name = "BearingBlock"
	if spec.has("screw"):_cylinder(record.root,Vector3(0,0,-float(spec.screw)/2),.018,float(spec.screw),STEEL,Vector3.BACK).name = "LeadScrew"
	# The grip is the whole wheel: the rim is what you hold; the spinner sits at the top.
	var wheel: Node3D = record.grip;record.grip.position = Vector3.ZERO
	var rim := MeshInstance3D.new();var torus := TorusMesh.new();torus.inner_radius = r-.018;torus.outer_radius = r+.018
	torus.rings = 32;torus.ring_segments = 8;rim.mesh = torus;rim.material_override = mat(GRIP);rim.basis = Basis(Vector3.RIGHT,PI/2)
	rim.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF;rim.name = "Rim";wheel.add_child(rim)
	_cylinder(wheel,Vector3.ZERO,.035,.07,STEEL,Vector3.BACK).name = "Hub"
	for k in 3:
		var spoke := _box(wheel,Vector3.ZERO,Vector3(.016,r,.014),STEEL);spoke.name = "Spoke"
		spoke.basis = Basis(Vector3.BACK,TAU*k/3.0);spoke.position = spoke.basis*Vector3(0,r/2,0)
	_cylinder(wheel,Vector3(0,r,.05),.016,.09,GRIP,Vector3.BACK).name = "Spinner"
	record.wheel = record.grip

## A grab handle: a black pull handle on a yellow slide block that rides its
## path, on a steel guide (`guide` false: none, the machine shows its own).
## `form` "pin": a robot-side plug or lock pin, a steel pin reaching into its
## bore (from path[0] toward path[1] is out) with a black ring where you hold
## it; nothing yellow touches the robot. `form` "tbar": a black T-bar
## (`bar` long) across the end of a pull arm the machine draws.
func _build_grab(spec: Dictionary, record: Dictionary) -> void:
	var path: Array = spec.path
	if spec.get("guide",true) and spec.get("form","")!="pin":
		for k in path.size()-1:
			var a: Vector3 = path[k];var b: Vector3 = path[k+1]
			var guide := _cylinder(record.root,(a+b)/2,.012,a.distance_to(b),STEEL,b-a);guide.name = "Guide"
	match str(spec.get("form","")):
		"pin":
			var out: Vector3 = ((path[1] as Vector3)-(path[0] as Vector3)).normalized()
			_cylinder(record.grip,-out*.05,.016,.1,STEEL,out).name = "Pin"
			_cylinder(record.grip,out*.012,.03,.024,GRIP,out).name = "PinRing"
		"tbar":
			_cylinder(record.grip,Vector3.ZERO,.02,float(spec.get("bar",.3)),GRIP,Vector3.RIGHT).name = "TBar"
		_:
			_box(record.grip,Vector3.ZERO,Vector3(.07,.06,.07),YELLOW).name = "Slide"
			_cylinder(record.grip,Vector3(0,.06,0),.016,.1,GRIP,Vector3.RIGHT).name = "PullHandle"

## A slate SHS 100 post from the floor (world y 0) up to the handle's root,
## on a deep-slate base plate with four anchors. The post is solid.
func _build_post(spec: Dictionary, root: Node3D, mount: Node3D) -> void:
	var post := Node3D.new();post.name = "Post";mount.add_child(post)
	var foot: Vector3 = mount.to_local(Vector3(root.global_position.x,0,root.global_position.z))
	post.position = foot
	var top: float = root.global_position.y-float(spec.get("post_gap",.13))
	var column := _box(post,Vector3(0,top/2,0),Vector3(.1,top,.1),SLATE);column.name = "Column"
	_box(post,Vector3(0,.01,0),Vector3(.3,.02,.3),DEEP).name = "BasePlate"
	_box(post,Vector3(0,top+.01,0),Vector3(.16,.02,.16),DEEP).name = "CapPlate"
	for x in [-1,1]:
		for z in [-1,1]:_cylinder(post,Vector3(x*.11,.03,z*.11),.012,.03,STEEL).name = "Anchor"
	var body := StaticBody3D.new();body.name = "PostCollision";post.add_child(body);body.position = Vector3(0,top/2,0)
	var shape := CollisionShape3D.new();shape.shape = BoxShape3D.new();shape.shape.size = Vector3(.1,top,.1);body.add_child(shape)
	parts[spec.id]["post"] = body

## One lamp per mechanism: a deep-slate housing standing on its surface at
## `lamp` (the face's outward `lamp_normal`, default up), its lens on top.
func _build_lamp(spec: Dictionary, record: Dictionary, mount: Node3D) -> void:
	var foot := Node3D.new();foot.name = "Lamp_"+str(spec.id);mount.add_child(foot);foot.position = spec.lamp
	var normal: Vector3 = spec.get("lamp_normal",Vector3.UP)
	if not normal.is_equal_approx(Vector3.UP):foot.basis = Basis(Quaternion(Vector3.UP,normal.normalized()))
	_box(foot,Vector3(0,.025,0),Vector3(.06,.05,.06),DEEP)
	record.lamp = _sphere(foot,Vector3(0,.055,0),.02,LAMP_OFF)

## Where a person stands to work a handle (feet, world): its declared stand, or
## an offset from its pivot for a handle that rides a moving member.
func stand(id: String) -> Vector3:
	var spec: Dictionary = specs[id]
	if spec.has("stand"):return spec.stand
	# A handle on a part that moves with the build (a brace on its leg): the
	# machine finds the stand where it is now.
	if spec.has("stand_fn"):return (spec.stand_fn as Callable).call()
	var at: Vector3 = parts[id].root.global_position+spec.get("stand_offset",Vector3.ZERO)
	# A handle on a deck you ride (a walkway lever): you stand on that deck.
	if spec.get("stand_on_mount",false):return Vector3(at.x,(spec.mount as Node3D).global_position.y+.05,at.z)
	return Vector3(at.x,.05,at.z)

# ------------------------------------------------------------------ entries
## Control entries for the machine's controls(): one per visible handle.
func controls() -> Array[Dictionary]:
	var result: Array[Dictionary] = []
	for id in specs:
		var entry := entry_for(id)
		if not entry.is_empty():result.append(entry)
	return result

func entry_for(id: String) -> Dictionary:
	var spec: Dictionary = specs[id];var record: Dictionary = parts[id]
	if not record.grip.is_visible_in_tree():return {}
	var extra := {"point":grip_point(id),"verb":verb(id),"kit":self,"kit_id":id,"allowed":spec.get("allowed",[]),"allow_body_hit":spec.get("allow_body_hit",false)}
	if spec.type=="wheel":extra.merge({"input":"spin","drag_target":self},true)
	if spec.has("manual_command"):extra["manual_command"] = spec.manual_command
	return machine.control_entry(record.grip,"kit:"+id,str(spec.label),float(spec.radius),extra)

## Where you aim and grip: the knob, sleeve or handle; a wheel's rim at its spinner.
func grip_point(id: String) -> Vector3:
	var record: Dictionary = parts[id]
	if specs[id].type=="wheel":return record.root.global_transform*Vector3(0,float(specs[id].get("radius",.2))*.7,0)
	return record.grip.global_position

func verb(id: String) -> String:
	var spec: Dictionary = specs[id]
	# A machine may name the way its handle goes now (the keel slide pushes at
	# its in end while the keel still waits to seat).
	if machine.has_method("kit_verb") and not str(machine.kit_verb(id)).is_empty():return str(machine.kit_verb(id))
	match str(spec.type):
		"wheel":return "Turn"
		"toggle":return "Open" if _closed(id) else "Close"
		"grab":return "Push" if float(machine.kit_value(id))>=.5 else "Pull"
	return "Move"

## The control id held now, or "".
func held_id() -> String:return str(grab.get("id",""))

# ------------------------------------------------------------------ the grab
func _eye() -> Transform3D:return game.camera.global_transform

## Hand point: in front of the eye at the grab distance, plus the grab's offset.
func hand() -> Vector3:
	var eye := _eye()
	return eye.origin-eye.basis.z*float(grab.distance)+grab.offset

## Handler from desktop input: (held, delta) every tick, (false, 0) on release.
func _hold(held: bool, delta: float, id: String) -> void:
	if not held:
		if held_id()==id:_release()
		return
	if grab.is_empty():_begin(id)
	if held_id()!=id or grab.get("spent",false):return
	# Walking out of reach lets go; so do pausing and menus (desktop input).
	if game.camera.global_position.distance_to(grip_point(id))>float(game.REACH)+SLIP:
		_release();grab = {"id":id,"spent":true};return
	match str(specs[id].type):
		"jog":_jog_tick(id,delta)
		"selector":_selector_tick(id,delta)
		"toggle":_toggle_tick(id,delta)
		"wheel":_wheel_tick(id,delta)
		"grab":_grab_tick(id,delta)

func _begin(id: String) -> void:
	var eye := _eye();var point := grip_point(id);var forward := -eye.basis.z
	# The offset keeps the grab point where you aimed, not at the grip's centre.
	var depth := clampf((point-eye.origin).dot(forward),.35,1.4)
	grab = {"id":id,"distance":depth,"offset":point-(eye.origin+forward*depth),"spent":false,"side":0,"latched":0,"told":false,"input":0.0,"push":0.0}
	var lv: Dictionary = live[id]
	grab["goal"] = lv.theta
	match str(specs[id].type):
		"toggle":
			# Taken from where it is (still easing to rest after a change elsewhere).
			grab["closing"] = not _closed(id)
			grab.goal = lerpf(float(specs[id].get("open",0.0)),float(specs[id].get("closed",90.0)),lv.p)
		"wheel":
			lv.target = float(machine.kit_value(id))
			grab["cursor"] = game.camera.unproject_position(point)
			if game.get("hud")!=null and game.hud.has_method("show_grip"):game.hud.show_grip(grab.cursor)
		"selector":machine.kit_select(id,-1)

func _release() -> void:
	var id := held_id()
	if id.is_empty():grab = {};return
	var spec: Dictionary = specs[id];var lv: Dictionary = live[id]
	match str(spec.type):
		"selector":
			if not grab.get("spent",false):_selector_release(id)
		"wheel":
			lv.target = float(machine.kit_value(id))
			for stop in spec.get("settle",[]):
				if absf(lv.target-float(stop))<=SETTLE:lv.target = float(stop)
			machine.kit_goal(id,lv.target)
			if game.get("hud")!=null and game.hud.has_method("show_grip"):game.hud.show_grip(Vector2(-1,-1))
		"grab":machine.kit_goal(id,float(machine.kit_value(id)))
	grab = {}

## A refused direction: the handle clacks against its lock and the reason
## shows once per grab (end stops only clack).
func _refuse(id: String, direction: int, reason: String) -> void:
	_play(id,"clack")
	if grab.get("told",false):return
	grab.told = true
	if machine.has_method("kit_at_end") and machine.kit_at_end(id,direction):return
	if game.get("hud")!=null:game.hud.toast(reason)

func _cap(id: String, radius: float) -> float:return float(WEIGHT.get(str(specs[id].weight),.6))/maxf(.05,radius)

## Hand-follow on an arc: the handle goes to the angle whose knob sits under
## the crosshair (where your hand is), so a lever you look down on swings as
## far as your aim moves, from either side. Where the knob's path runs along
## your view its distance decides instead, so such a throw is worked by
## stepping into it or back. Searched near the handle's angle, so it never
## jumps to a far branch of its arc; and the knob never moves more than twice
## as far as your hand, so a knob whose path runs at your eye (a toggle you
## pull toward you) does not leap at a small nudge.
func _follow(id: String, theta: float, lo: float, hi: float) -> float:
	var record: Dictionary = parts[id]
	if not grab.has("arm_grip"):grab.arm_grip = record.arm.global_transform.affine_inverse()*record.grip.global_position
	var eye := _eye().origin
	var to_hand: Vector3 = hand()-eye
	var reach: float = maxf(to_hand.length(),.01)
	var aim: Vector3 = to_hand/reach
	var from := maxf(lo,theta-60.0);var to := minf(hi,theta+60.0)
	var best := clampf(theta,lo,hi);var best_cost := INF
	var count: int = maxi(1,ceili(to-from))
	for k in count+1:
		var angle: float = lerpf(from,to,float(k)/count)
		var cost := _knob_cost(record,angle,theta,eye,aim,reach)
		if cost<best_cost:best_cost = cost;best = angle
	for k in 21:
		var angle: float = clampf(best+(k-10)*.1,from,to)
		var cost := _knob_cost(record,angle,theta,eye,aim,reach)
		if cost<best_cost:best_cost = cost;best = angle
	var now := hand()
	var moved: float = now.distance_to(grab.get("hand_prev",now))
	grab.hand_prev = now
	var record_r: float = maxf(.05,Vector2(grab.arm_grip.x,grab.arm_grip.y).length())
	# A toggle you yank may run three times your hand; a lever twice.
	var gain: float = 3.0 if specs[id].type=="toggle" else 2.0
	var limit: float = rad_to_deg(gain*moved/record_r)+.05
	var last: float = float(grab.get("goal",theta))
	grab.goal = clampf(best,last-limit,last+limit)
	return grab.goal

func _knob_cost(record: Dictionary, angle: float, theta: float, eye: Vector3, aim: Vector3, reach: float) -> float:
	var knob: Vector3 = record.root.global_transform*(Transform3D(Basis(Vector3.BACK,-deg_to_rad(angle)),record.arm.position)*grab.arm_grip)
	var to_knob: Vector3 = knob-eye
	var distance: float = maxf(to_knob.length(),.01)
	return (to_knob/distance-aim).length_squared()+.05*pow(distance-reach,2)+.0001*pow((angle-theta)/60.0,2)

# --- jog lever: deflection creeps, full throw latches, stops kick it back.
func _jog_tick(id: String, delta: float) -> void:
	var spec: Dictionary = specs[id];var lv: Dictionary = live[id]
	# At a stop the machine halts and the lever kicks back, before anything asks
	# about the stop beyond (whose interlock is not this hold's business).
	if machine.kit_status(id)=="stop":
		lv.rate = 0.0;machine.kit_rate(id,0.0);grab.spent = true;_play(id,"clunk");return
	var throw: float = spec.throw
	var goal := _follow(id,lv.theta,-throw,throw)
	if grab.latched!=0:goal = grab.latched*throw
	# One direction per grab: once thrown, the lever won't cross centre.
	if grab.side!=0:goal = maxf(goal,0.0) if grab.side>0 else minf(goal,0.0)
	var direction := int(signf(goal))
	if direction!=0 and absf(goal)>throw*DEAD*.5:
		var refusal: String = machine.kit_error(id,direction)
		if not refusal.is_empty():
			goal = clampf(goal,-3.0,3.0)
			if absf(lv.theta)>=2.9:_refuse(id,direction,refusal)
	lv.theta = move_toward(lv.theta,goal,rad_to_deg(_cap(id,spec.length))*delta)
	var d: float = lv.theta/throw
	if absf(d)>DEAD and grab.side==0:grab.side = int(signf(d))
	if absf(d)>=.97 and grab.latched==0:grab.latched = int(signf(d));_play(id,"clunk",-8)
	var want: float = signf(d)*pow((absf(d)-DEAD)/(1-DEAD),1.5) if absf(d)>DEAD else 0.0
	lv.rate = move_toward(lv.rate,want,delta/(.25 if absf(want)>absf(lv.rate) else .3))
	machine.kit_rate(id,lv.rate)
	if machine.kit_status(id)=="stop":
		# At a stop the machine halts and the lever kicks back: grab again to go on.
		lv.rate = 0.0;machine.kit_rate(id,0.0);grab.spent = true;_play(id,"clunk")

# --- selector: notch to notch through its gate; the machine drives on release.
func _selector_tick(id: String, delta: float) -> void:
	var spec: Dictionary = specs[id];var lv: Dictionary = live[id]
	var angles: Array = spec.notches.map(func(n):return float(n.angle))
	var goal := _follow(id,lv.theta,angles.min(),angles.max())
	# A locked notch blocks the lever at the gate edge.
	var current: int = _nearest_notch(id,lv.theta)
	for k in angles.size():
		if k==current or machine.kit_error(id,k+1).is_empty():continue
		var edge: float = lerpf(angles[current],angles[k],.45)
		if (angles[k]>angles[current] and goal>edge) or (angles[k]<angles[current] and goal<edge):
			goal = edge
			if absf(lv.theta-edge)<1.0:_refuse(id,k+1,machine.kit_error(id,k+1))
	var before := _nearest_notch(id,lv.theta)
	lv.theta = move_toward(lv.theta,goal,rad_to_deg(_cap(id,spec.length))*delta)
	if _nearest_notch(id,lv.theta)!=before:_play(id,"clunk",-6)

func _nearest_notch(id: String, theta: float) -> int:
	var best := 0
	var notches: Array = specs[id].notches
	for k in notches.size():
		if absf(float(notches[k].angle)-theta)<absf(float(notches[best].angle)-theta):best = k
	return best

func _selector_release(id: String) -> void:
	var lv: Dictionary = live[id]
	var notches: Array = specs[id].notches
	var notch := -1
	for k in notches.size():
		if not machine.kit_error(id,k+1).is_empty():continue
		if notch<0 or absf(float(notches[k].angle)-lv.theta)<absf(float(notches[notch].angle)-lv.theta):notch = k
	if notch<0:return
	var error: String = machine.kit_select(id,notch)
	if not error.is_empty():_refuse(id,notch+1,error)

# --- toggle: heavier as the pad meets the work, then over centre it snaps.
func _toggle_tick(id: String, delta: float) -> void:
	var spec: Dictionary = specs[id];var lv: Dictionary = live[id]
	var open: float = spec.get("open",0.0);var closed: float = spec.get("closed",90.0)
	var goal := inverse_lerp(open,closed,_follow(id,lerpf(open,closed,lv.p),minf(open,closed),maxf(open,closed)))
	var closing: bool = grab.closing
	var direction := 1 if closing else -1
	var refusal: String = machine.kit_error(id,direction)
	var rest := 0.0 if closing else 1.0
	if not refusal.is_empty():
		goal = clampf(goal,rest-.035,rest+.035)
		if absf(lv.p-rest)>=.03:_refuse(id,direction,refusal)
	# Light to 60%, up to 2.5x by 80% (the pad meets the work); opening is 2.5x until it breaks.
	var stiff := 1.0
	if closing and lv.p>.6:stiff = lerpf(1.0,2.5,clampf((lv.p-.6)/.2,0,1))
	elif not closing and lv.p>TOGGLE_BREAK:stiff = 2.5
	var arc := deg_to_rad(absf(closed-open))*float(spec.get("length",.38))
	lv.p = move_toward(lv.p,goal,_cap(id,1.0)/stiff/maxf(.05,arc)*delta*1.0)
	if closing and lv.p>=TOGGLE_SNAP and refusal.is_empty():
		var error: String = machine.kit_set(id,true)
		if error.is_empty():lv.p = 1.0;_play(id,"snap");grab.spent = true
		else:lv.p = 0.0;_refuse(id,direction,error);grab.spent = true
	elif not closing and lv.p<=TOGGLE_BREAK and refusal.is_empty():
		# Broken over centre, it springs open (posed from the machine's state).
		var error: String = machine.kit_set(id,false)
		if error.is_empty():_play(id,"snap",-4);grab.spent = true
		else:lv.p = 1.0;_refuse(id,direction,error);grab.spent = true

# --- wheel: you are the motor; the view holds while mouse circles turn it.
## Spin input from desktop input: mouse motion while E holds a wheel.
func drag(action: String, motion: Vector2, _reset: bool = false) -> void:
	var id := action.trim_prefix("kit:")
	if held_id()!=id or grab.get("spent",false) or not grab.has("cursor"):return
	# The turn is the rotation of the mouse's own heading, so one circle of any
	# size anywhere on screen is one turn (screen y points down: a heading
	# turning positive is clockwise as you see it). Motion gathers until it is
	# 2 px long, so a jittery hand reads as a heading, not noise.
	grab.idle = 0.0
	var pending: Vector2 = grab.get("pending",Vector2.ZERO)+motion
	if pending.length()<2.0:grab.pending = pending;return
	grab.pending = Vector2.ZERO
	var heading: float = pending.angle()
	# A heading flipping more than 120° is a reversal (a wiggle), not a turn.
	if grab.has("heading"):
		var turned: float = wrapf(heading-float(grab.heading),-PI,PI)
		if absf(turned)<deg_to_rad(120.0):grab.input = float(grab.input)+turned
	grab.heading = heading

func _wheel_tick(id: String, delta: float) -> void:
	var spec: Dictionary = specs[id];var lv: Dictionary = live[id]
	var turn: float = grab.input;grab.input = 0.0
	# A pause (a sixth of a second without circling) starts a fresh gesture: the
	# next stroke's heading is not counted against the last one's.
	grab.idle = float(grab.get("idle",0.0))+delta
	if grab.idle>.16:grab.erase("heading");grab.pending = Vector2.ZERO
	var per_rad: float = float(spec.units_per_turn)/TAU
	var sense: float = spec.get("clockwise",1.0)
	var value: float = machine.kit_value(id)
	var limits: Array = spec.get("range",[-INF,INF])
	# Spinning faster than a turn a second scales up, to 4x at 2.5 turns a second.
	lv.rate = lerpf(lv.rate,absf(turn)/maxf(delta,.001)/TAU,clampf(delta*8,0,1))
	var gain := 1.0+3.0*clampf((lv.rate-1.0)/1.5,0,1)
	var step := turn*gain*per_rad*sense
	var direction := int(signf(step))
	if direction!=0:
		# Half again as stiff over the last stretch before an end (`stiff`, default 5%).
		var span: float = absf(float(limits[1])-float(limits[0])) if limits.size()==2 and is_finite(float(limits[0])) and is_finite(float(limits[1])) else 1.0
		var ahead: float = float(limits[1]) if direction>0 else float(limits[0])
		if absf(ahead-value)<float(spec.get("stiff",span*.05)):step /= 1.5
		var refusal: String = machine.kit_error(id,direction)
		if not refusal.is_empty():
			# Ten degrees of free play, then it clacks.
			lv.target = clampf(lv.target+step,value-WHEEL_PLAY*per_rad,value+WHEEL_PLAY*per_rad)
			if absf(lv.target-value)>=WHEEL_PLAY*per_rad*.95:_refuse(id,direction,refusal)
			_wheel_pose(id);return
	var target: float = lv.target+step
	# The wheel never gets far ahead of the screw (a quarter turn at most): it
	# turns as the member moves, and spinning faster than it can go feels heavy.
	var lead: float = maxf(WHEEL_SLACK,TAU/4)*per_rad
	target = clampf(target,value-lead,value+lead)
	if limits.size()==2:
		var clamped := clampf(target,float(limits[0]),float(limits[1]))
		if clamped!=target and not is_equal_approx(lv.target,clamped):_play(id,"clunk")
		elif clamped!=target and absf(step)>0 and absf(value-clamped)<.0005 and grab.get("bumped",0.0)<=0:_play(id,"thud",-6);grab.bumped = .4
		target = clamped
	grab.bumped = maxf(0.0,float(grab.get("bumped",0.0))-delta)
	# A detent holds the member until the wheel is pushed on through it.
	var resting := false
	for detent in spec.get("detents",[]):
		var at := float(detent)
		if absf(value-at)<=.0005:
			resting = true
			if direction==0:continue
			grab.push = float(grab.push)+absf(step)/per_rad
			if grab.push<WHEEL_BREAKOUT:target = at
			elif grab.push-absf(step)/per_rad<WHEEL_BREAKOUT:_play(id,"tick",2)
		elif (value<at and target>at) or (value>at and target<at):
			target = at;grab.push = 0.0;resting = true
			if not is_equal_approx(lv.target,at):_play(id,"clunk",-4)
	if not resting:grab.push = 0.0
	lv.target = target
	machine.kit_goal(id,target)
	_wheel_pose(id)

## Ratchet ticks every eighth of a turn of the wheel.
func _wheel_pose(id: String) -> void:
	var spec: Dictionary = specs[id];var lv: Dictionary = live[id]
	var angle: float = lv.target/(float(spec.units_per_turn)/TAU)*float(spec.get("clockwise",1.0))
	if floori(angle/(TAU/8))!=floori(lv.angle/(TAU/8)):_play(id,"tick",-2)
	lv.angle = angle

# --- grab handle: the part follows the hand along its path; locks click.
func _grab_tick(id: String, delta: float) -> void:
	var spec: Dictionary = specs[id]
	var path: Array = spec.path
	var local: Vector3 = parts[id].root.global_transform.affine_inverse()*hand()
	var total := 0.0;var lengths: Array = []
	for k in path.size()-1:lengths.append((path[k] as Vector3).distance_to(path[k+1]));total += lengths[k]
	var best := INF;var goal := 0.0;var walked := 0.0
	for k in path.size()-1:
		var a: Vector3 = path[k];var b: Vector3 = path[k+1]
		var u := clampf((local-a).dot(b-a)/maxf(.0001,(b-a).length_squared()),0,1)
		var d := local.distance_to(a.lerp(b,u))
		if d<best:best = d;goal = (walked+u*lengths[k])/maxf(.0001,total)
		walked += lengths[k]
	var value: float = machine.kit_value(id)
	# Where the hand is on the path, before the weight's speed cap: a machine
	# with a latch (a brace's snap zone) tells a wavering hand from a pull.
	grab["want"] = goal
	var direction := int(signf(goal-value)) if absf(goal-value)>.002 else 0
	if direction!=0:
		var refusal: String = machine.kit_error(id,direction)
		if not refusal.is_empty():
			# 2-3 mm of play from where it stopped, then the clack.
			if not grab.has("anchor"):grab.anchor = value
			goal = clampf(goal,float(grab.anchor)-.003/total,float(grab.anchor)+.003/total);_refuse(id,direction,refusal)
		else:grab.erase("anchor")
	var cap: float = (float(WEIGHT.get(str(spec.weight),.6))/maxf(.05,total)) if spec.weight!="heavy" else .3
	var next := move_toward(value,goal,cap*delta)
	machine.kit_goal(id,next)
	var lock = spec.get("lock",null)
	if lock!=null and absf(next-float(lock))<.01 and absf(value-float(lock))>=.01:_play(id,"clunk")
	elif (next<=0.0 or next>=1.0) and absf(value-next)>.0005 and next!=float(spec.get("quiet_end",-1.0)):_play(id,"thud",-6)
	elif absf(next-value)>.001:_play(id,"scrape",-14)

# ------------------------------------------------------------------ posing
func _physics_process(delta: float) -> void:
	if game==null or (game.get("paused")==true):return
	clock += delta
	for id in specs:
		if held_id()==id and not grab.get("spent",false):_pose_held(id)
		else:
			_ease_rest(id,delta)
		_lamp(id)
		_hum(id,delta)

## While held, the handle shows the hand's pose (the wheel: the turned angle).
func _pose_held(id: String) -> void:
	var spec: Dictionary = specs[id];var lv: Dictionary = live[id];var record: Dictionary = parts[id]
	match str(spec.type):
		"jog","selector":record.arm.basis = Basis(Vector3.BACK,-deg_to_rad(lv.theta))
		"toggle":_pose_toggle(id)
		"wheel":
			record.arm.basis = Basis(Vector3.BACK,-lv.angle)
			# The grip ring rides the spinner knob as the wheel turns.
			if game.get("hud")!=null and game.hud.has_method("show_grip"):
				var spinner: Vector3 = record.grip.global_transform*Vector3(0,float(spec.get("radius",.2)),.05)
				game.hud.show_grip(game.camera.unproject_position(spinner))
		"grab":record.arm.position = _path_point(id,float(machine.kit_value(id)))

## A toggle's handle and the clamp arms it drives (the machine's kit_pose),
## posed only when its throw changed.
func _pose_toggle(id: String) -> void:
	var spec: Dictionary = specs[id];var lv: Dictionary = live[id]
	if is_equal_approx(float(lv.get("posed",-1.0)),float(lv.p)):return
	lv.posed = lv.p
	parts[id].arm.basis = Basis(Vector3.BACK,-deg_to_rad(lerpf(float(spec.get("open",0.0)),float(spec.get("closed",90.0)),lv.p)))
	if machine.has_method("kit_pose"):machine.kit_pose(id,lv.p)

## Let go: a jog lever springs to centre and its machine ramps down; a
## selector shows its notch; a toggle springs to its state; a wheel and a grab
## handle stay with their machine.
func _ease_rest(id: String, delta: float) -> void:
	var spec: Dictionary = specs[id];var lv: Dictionary = live[id];var record: Dictionary = parts[id]
	match str(spec.type):
		"jog":
			if absf(lv.rate)>0:
				lv.rate = move_toward(lv.rate,0.0,delta/.3)
				machine.kit_rate(id,lv.rate)
			lv.theta = move_toward(lv.theta,0.0,float(spec.throw)/.15*delta)
			record.arm.basis = Basis(Vector3.BACK,-deg_to_rad(lv.theta))
		"selector":
			var notch: int = clampi(int(machine.kit_value(id)),0,spec.notches.size()-1)
			lv.theta = move_toward(lv.theta,float(spec.notches[notch].angle),120.0*delta)
			record.arm.basis = Basis(Vector3.BACK,-deg_to_rad(lv.theta))
		"toggle":
			lv.p = move_toward(lv.p,1.0 if _closed(id) else 0.0,delta/.2)
			_pose_toggle(id)
		"wheel":
			lv.target = float(machine.kit_value(id))
			_wheel_pose(id)
			record.arm.basis = Basis(Vector3.BACK,-lv.angle)
		"grab":record.arm.position = _path_point(id,float(machine.kit_value(id)))

func _pose_rest(id: String, _instant: bool) -> void:
	var lv: Dictionary = live[id]
	match str(specs[id].type):
		"toggle":lv.p = 1.0 if _closed(id) else 0.0
		"wheel":lv.target = float(machine.kit_value(id));lv.angle = lv.target/(float(specs[id].units_per_turn)/TAU)*float(specs[id].get("clockwise",1.0))
	_ease_rest(id,0.0)

func _path_point(id: String, param: float) -> Vector3:
	var path: Array = specs[id].path
	var total := 0.0
	for k in path.size()-1:total += (path[k] as Vector3).distance_to(path[k+1])
	var left := clampf(param,0,1)*total
	for k in path.size()-1:
		var length := (path[k] as Vector3).distance_to(path[k+1])
		if left<=length or k==path.size()-2:return (path[k] as Vector3).lerp(path[k+1],clampf(left/maxf(.0001,length),0,1))
		left -= length
	return path.back()

func _closed(id: String) -> bool:return float(machine.kit_value(id))>=.5

## The toggle handle's travel 0 (open) .. 1 (closed), for machines that pose
## their clamp arms with it; at rest it is the machine's own state.
func param(id: String) -> float:return float(live[id].p) if specs[id].type=="toggle" else float(live[id].theta)

func _lamp(id: String) -> void:
	var record: Dictionary = parts[id]
	if record.lamp==null:return
	var state: int = machine.kit_lamp(id)
	if state==record.lamp_state:return
	record.lamp_state = state
	record.lamp.material_override = mat(GREEN if state>0 else (RED if state<0 else LAMP_OFF),state!=0)

## The hydraulic hum follows a jog lever's machine speed.
func _hum(id: String, _delta: float) -> void:
	if specs[id].type!="jog":return
	var player: AudioStreamPlayer3D = parts[id].players.hum
	var rate: float = absf(live[id].rate)
	var running: bool = rate>.01 and machine.kit_lamp(id)>=0
	if running and not player.playing:player.play()
	elif not running and player.playing:player.stop()
	if running:player.volume_db = lerpf(-24.0,-8.0,rate);player.pitch_scale = lerpf(.7,1.25,rate)

## One-shots are rate-limited per control so a held stop does not machine-gun.
func _play(id: String, sound: String, volume: float = 0.0) -> void:
	var record: Dictionary = parts[id]
	if clock-float(record.played.get(sound,-1.0))<(.03 if sound=="tick" else .09):return
	record.played[sound] = clock
	live[id].cue[sound] = int(live[id].cue.get(sound,0))+1
	var player: AudioStreamPlayer3D = record.players.one
	player.stream = RigSounds.stream(sound);player.volume_db = volume;player.play()

## How many times each sound has played on a control (tests read this).
func cues(id: String) -> Dictionary:return live[id].cue
