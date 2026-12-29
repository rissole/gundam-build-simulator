extends WorkshopEquipment
## The power core's lid clamps on the heavy module rig (design/game/rig-redesign/core.md):
## two posts whose arms rise together off the lid, then turn aside toward the nose
## on the bar that joins them. Down and Up are the foot rig's pair of buttons on a
## post of their own; the bar is swung by its grip. Part of the core's inserts:
## with any other insert on the rig none of it is there, and fitted again it
## stands raised and aside. Saved: how far it is raised and how far it is aside.
const Codec = preload("res://scripts/pose_codec.gd")
const Sweep = preload("res://scripts/motion_sweep.gd")
const RigKit = preload("res://scripts/rig_kit.gd")
const RigShape = preload("res://scripts/rig_kit_shape.gd")
const RigTarget = preload("res://scripts/rig_target.gd")
const Marker = preload("res://scripts/manual_cue_marker.gd")
const Names = preload("res://scripts/player_names.gd")
const MODEL := "core_clamps"
const CORE := "core"
## Metres the clamps rise, how fast, and how far the arms turn aside.
const RISE := .25
const RISE_SPEED := .10
const TURN := 100.0
## The arm from its post to its head.
const ARM := .58
## The grip's path is drawn as chords this many degrees long (0.6 mm off the arc).
const CHORD := 5.0
## Shares of the turn: this near an end the arms run on to their stop, and what
## a "heavy" grab moves in a second (rig_controls.gd).
const STOP := .12
const SWING_SPEED := .3
## The button post on the floor, where its two buttons sit on it, and the two
## places the clamps are worked from: beside the buttons, and off the nose with
## the arms aside. World metres.
const POST := Vector3(4.15,0,12.20)
const BUTTONS := {"at":Vector3(.03,1.04,0),"lean":40.0}
## How much the kit's 0.63 m control post is stretched (rig_controls.gd takes up to this).
const POST_STRETCH := 1.2
const STAND := Vector3(4.68,.05,12.15)
const ASIDE_STAND := Vector3(3.95,.05,11.45)
## How far off the buttons a rise runs on.
const LEASH := 6.0
const NAMES := {"up":"Lid clamps","down":"Lid clamps","bar":"Lid clamps"}

const RAISE_FIRST := "Raise the clamps"
const OVER_FIRST := "Swing the clamps over"
const ASIDE_FIRST := "Swing the clamps aside"
const CORE_FIRST := "Power core first"
## Room INSERT wants round them, metres: a platform just brushing the post counts.
const PLACE_GAP := .02
## The manual's one row for them, while they stand over the core and the crane waits.
const CLEAR := "clear"
const MANUAL_COMMANDS := ["clear","press"]
var pressed := false

## The heavy module rig these stand on.
var supports: Node3D
var kit: RigControls
## 0 pressed onto the lid .. 1 raised; 0 over the lid .. 1 aside.
var lift := 1.0
var swing := 1.0
var moving := false
var rate := 0.0
var fitted := false
var rig: Node3D
var riser: Node3D
var arms: Array[Node3D] = []
var bar_mount: Node3D
## Every solid that moves: {"body","shapes": [{"shape","at"}]}, posed by _frames().
var solids: Array[Dictionary] = []
var own_rids: Array[RID] = []
## The joining bar where the manual's row wants it: raised, then aside.
var ghost: Node3D

func setup(workshop: Node3D, heavy_rig: Node3D) -> void:
	game = workshop;equipment_id = "core_clamps";supports = heavy_rig
	rig = Node3D.new();rig.name = "CoreClamps";supports.blockout.groups.bulky_insert_core.add_child(rig)
	rig.global_transform = preload("res://scripts/hangar_layout.gd").authored_pose(supports.spec.templates.core)
	RigKit.add(rig,MODEL,"Base",RigKit.at(MODEL,"Base"))
	riser = Node3D.new();riser.name = "Lift";rig.add_child(riser)
	RigKit.add(riser,MODEL,"Lift",RigKit.at(MODEL,"Lift"))
	for id in ["Arm_1","Arm_2"]:
		var arm := Node3D.new();arm.name = id;riser.add_child(arm);arm.position = RigKit.at(MODEL,id).origin
		RigKit.add(arm,MODEL,id);arms.append(arm)
	_solids()
	kit = RigControls.new();add_child(kit);kit.setup(game,self)
	_buttons()
	_bar()
	ghost = RigTarget.new(game.runtime);game.add_child(ghost)
	_stand(false)
	sync()
	_pose()

## The bar follows the hand along the arc its two pins run on.
func _bar() -> void:
	var hand: Vector3 = RigKit.at(MODEL,"Hand").origin
	var path: Array = []
	for step in int(TURN/CHORD)+1:path.append(_aside(step*CHORD/TURN))
	kit.add({"id":"bar","type":"grab","form":"tbar","label":NAMES.bar,"mount":riser,"at":hand,"path":path,"weight":"heavy","guide":false,
		"radius":.14,"allowed":own_bodies(),"allow_body_hit":true,"stand_fn":bar_stand})
	# The joining bar carries its own grip: it takes the kit's T-bar's place.
	var record: Dictionary = kit.parts.bar
	for child in record.grip.get_children():
		record.grip.remove_child(child);child.free()
	RigKit.add(record.grip,MODEL,"Bar",Transform3D(Basis.IDENTITY,RigKit.at(MODEL,"Bar").origin-hand))
	var mark := Node3D.new();mark.name = "Hand";record.grip.add_child(mark);record["hand"] = mark

## Where the heads stand from over the lid, at a share of the turn aside.
func _aside(share: float) -> Vector3:
	return Basis(Vector3.UP,deg_to_rad(TURN*share))*Vector3(ARM,0,0)-Vector3(ARM,0,0)

func bar_stand() -> Vector3:return STAND if swing < .5 else ASIDE_STAND

func buttons_frame() -> Transform3D:
	var lean := deg_to_rad(BUTTONS.lean)
	var face := Basis(Vector3.RIGHT,Vector3(0,sin(lean),cos(lean)),Vector3(0,-cos(lean),sin(lean)))
	return Transform3D(Basis(Vector3.UP,PI/2)*face,POST+BUTTONS.at)

func _buttons() -> void:
	var post := Node3D.new();post.name = "ClampPost";rig.add_child(post);post.global_transform = Transform3D(Basis.IDENTITY,POST)
	var face: Transform3D = buttons_frame()
	_post_look(post,post.global_transform.affine_inverse()*face)
	_solid(post,[[Vector3(.10,.80,.10),Vector3(0,.40,0)],[Vector3(.28,.02,.28),Vector3(0,.01,0)]])
	var box := Node3D.new();box.name = "LiftButtons";rig.add_child(box);box.global_transform = face
	RigKit.add(box,"lift_buttons","LiftButtons").cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON
	_solid(box,[[Vector3(.23,.07,.46),Vector3(0,.035,0)]])
	var lens: MeshInstance3D = RigKit.lens(box,"lift_buttons","Lamp")
	for id in ["up","down"]:
		var spot := {"id":id,"type":"run","label":NAMES[id],"mount":box,"at":RigKit.at("lift_buttons","Cap"+id.capitalize()).origin,
			"pair":"down" if id == "up" else "up","cap":"Cap"+id.capitalize(),"hand":"Hand"+id.capitalize(),"leash":LEASH,"radius":.10,"stand":STAND}
		if id == "up":spot.merge({"lamp":true,"lamp_node":lens})
		kit.add(spot)

## The kit's post on its bolted foot, a neck up to the plate the buttons' box
## (`box`, in the post's frame) is bolted to, and their cable down the back of it
## into the floor duct that runs to the rig.
func _post_look(post: Node3D, box: Transform3D) -> void:
	var shape := RigShape.new()
	var top: float = .63*POST_STRETCH
	# The kit's duct runs out behind its post: here toward the rig.
	shape.mesh(RigKit.mesh("control_post",["ControlPost","Duct"]),Transform3D(Basis(Vector3.UP,PI)*Basis.from_scale(Vector3(1,POST_STRETCH,1)),Vector3.ZERO))
	shape.loft([Vector3(-.05,top,-.05),Vector3(.05,top,-.05),Vector3(.05,top,.05),Vector3(-.05,top,.05)],
		[Vector3(.06,-.024,-.09),Vector3(.06,-.024,.09),Vector3(-.06,-.024,.09),Vector3(-.06,-.024,-.09)].map(func(at):return box*at),"slate")
	shape.box(box*Transform3D(Basis.IDENTITY,Vector3(0,-.012,0)),Vector3(.20,.024,.38),"deep_slate")
	var gland: Vector3 = box*Vector3(0,-.05,-.155)
	shape.rod(box*Vector3(0,-.024,-.155),gland,.018,"steel")
	shape.tube([gland,gland+Vector3(-.01,-.10,0),Vector3(-.066,top-.08,0),Vector3(-.066,.24,0),Vector3(-.062,.13,.12),Vector3(-.05,.02,.24)],.012,"rubber")
	for y in [.30,.58]:shape.box(Transform3D(Basis.IDENTITY,Vector3(-.064,y,0)),Vector3(.036,.022,.11),"steel")
	shape.commit(post,"ClampPost").cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON

# -------------------------------------------------------------------- solids
func own_bodies() -> Array:return solids.map(func(solid):return solid.body)

func _solid(mount: Node3D, boxes: Array) -> void:
	var body := AnimatableBody3D.new();body.sync_to_physics = false;body.name = "Solid";mount.add_child(body)
	body.collision_layer = PhysicsLayers.WORLD;body.collision_mask = 0
	for box in boxes:
		var shape := CollisionShape3D.new();shape.shape = BoxShape3D.new();shape.shape.size = box[0];shape.position = box[1];body.add_child(shape)
	solids.append({"body":body,"mount":mount,"boxes":boxes});own_rids.append(body.get_rid())

## The clamps' solids as boxes, in the core's frame: the sleeves stand on the
## rail, the arms and heads turn with their posts. The bar's are the kit's grip.
func _solids() -> void:
	_solid(rig,[[Vector3(.10,1.01,.10),Vector3(-ARM,-.205,-.35)],[Vector3(.10,1.01,.10),Vector3(-ARM,-.205,.75)]])
	for arm in arms:
		_solid(arm,[[Vector3(.11,.14,.11),Vector3.ZERO],[Vector3(.44,.10,.10),Vector3(.26,0,0)],[Vector3(.15,.12,.15),Vector3(ARM-.005,.01,0)]])
	bar_mount = Node3D.new();bar_mount.name = "BarSolid";riser.add_child(bar_mount)
	_solid(bar_mount,[[Vector3(.06,.06,1.41),Vector3(0,.59,.045)],[Vector3(.03,.36,.03),Vector3(0,.38,-.645)]])

## Every moving solid with the clamps `up` and `out`.
func _shapes_at(up: float, out: float) -> Array[Dictionary]:
	var result: Array[Dictionary] = []
	var base: Transform3D = rig.global_transform*Transform3D(Basis.IDENTITY,Vector3(0,RISE*up,0))
	for solid in solids:
		var at: Transform3D
		if solid.mount in arms:at = base*Transform3D(Basis(Vector3.UP,deg_to_rad(TURN*out)),solid.mount.position)
		elif solid.mount == bar_mount:at = base*Transform3D(Basis.IDENTITY,_aside(out))
		else:continue
		for box in solid.boxes:
			var shape := BoxShape3D.new();shape.size = box[0]
			result.append({"shape":shape,"world":at*Transform3D(Basis.IDENTITY,box[1])})
	return result

## What stands in the way of that move, as the player is told it. Pressing down
## and rising, the rubber heads rest on the core itself.
func _way_error(to_lift: float, to_swing: float) -> String:
	var ignored: Array[RID] = own_rids.duplicate();ignored.append_array(supports.hardware)
	if to_lift != lift:
		Sweep.collect_rids(game.runtime.node(CORE),ignored)
		if game.model.support_occupant("core_saddles")=="power_core":
			for id in game.runtime.descendants("power_core")+["power_core"]:Sweep.collect_rids(game.runtime.node(id),ignored)
	var steps := maxi(1,ceili(maxf(absf(to_lift-lift)*RISE,absf(to_swing-swing)*deg_to_rad(TURN)*ARM)/.02))
	var from_lift := lift;var from_swing := swing
	var hit: Dictionary = Sweep.sweep(get_world_3d().direct_space_state,[{"margin":.001,"error":"blocked",
		"shapes_at":func(_pose: Transform3D, p: float) -> Array:return _shapes_at(lerpf(from_lift,to_lift,p),lerpf(from_swing,to_swing,p))}],
		steps,func(_p: float) -> Transform3D:return Transform3D.IDENTITY,PhysicsLayers.ALL,ignored,equipment_id)
	if hit.is_empty():return ""
	var collider: Variant = hit.get("collider")
	if collider == game.player:return Refusal.STEP_BACK
	var platform: Node = game.equipment.get_equipment("mobile_platform")
	if collider is Node and platform != null and platform.is_ancestor_of(collider):return Refusal.move(Names.EQUIPMENT.mobile_platform)
	return Refusal.IN_THE_WAY

## What stands where the clamps and their button post come up, before the core's
## inserts are fitted: a machine left there would be shut in by them.
func place_error() -> String:
	var query := PhysicsShapeQueryParameters3D.new()
	query.collision_mask = PhysicsLayers.ALL;query.exclude = own_rids
	for solid in solids:
		for box in solid.boxes:
			query.shape = BoxShape3D.new();query.shape.size = box[0]+Vector3.ONE*2*PLACE_GAP
			query.transform = solid.mount.global_transform*Transform3D(Basis.IDENTITY,box[1])
			for hit in get_world_3d().direct_space_state.intersect_shape(query):
				for machine in game.equipment.all():
					if machine not in [self,supports] and machine.is_ancestor_of(hit.collider):return _away(machine)
	return ""

func _away(machine: Node) -> String:
	return Refusal.move(Names.EQUIPMENT.get(machine.equipment_id,"machine"))

# --------------------------------------------------------------------- state
func core_here() -> bool:
	return game.model.support_occupant("bulky_fixture") == CORE or (game.model.support_occupant("core_saddles")=="power_core" and game.model.assemblies.power_core.slots.lid=="core_lid")

func press_lid() -> void:
	pressed = true
	game.manual_progress.mark_dirty()
	game.equipment.get_equipment("core_controls")._queue()

func clear() -> bool:return not fitted or (lift >= 1.0 and swing >= 1.0)

## Why the crane may not bring the core to the rig, or take it off: the first
## thing to do about the clamps.
func crane_error() -> String:
	if clear():return ""
	return ask("kit:up",RAISE_FIRST) if lift < 1.0 else ask("kit:bar",ASIDE_FIRST)

## The crane is over the core on this rig: hooked on, coming down or not yet
## raised again.
func _crane_over() -> bool:
	var crane: Node = game.equipment.get_equipment("service_crane")
	if crane == null or crane.uid != CORE:return false
	if crane.station != ("receiver" if crane.receiver_support == "bulky_fixture" else "source"):return false
	return crane.attached_count() > 0 or not crane.raised or crane.motion in ["up","down"]

## Fitted with the core's inserts, always raised and aside; without them no
## solid of it stands on the rig. The rig calls this as its inserts change.
func sync() -> void:
	var here: bool = supports.template == CORE
	if here == fitted:return
	fitted = here;_stand(here)
	kit.halt();lift = 1.0;swing = 1.0;rate = 0.0;moving = false;blocked_reason = "";_pose()

func _stand(here: bool) -> void:
	rig.process_mode = PROCESS_MODE_INHERIT if here else PROCESS_MODE_DISABLED
	for solid in solids:
		var body: AnimatableBody3D = solid.body
		body.collision_layer = PhysicsLayers.WORLD if here else 0
		for shape in body.get_children():shape.disabled = not here

func _pose() -> void:
	riser.position = Vector3(0,RISE*lift,0)
	for arm in arms:arm.basis = Basis(Vector3.UP,deg_to_rad(TURN*swing))
	bar_mount.position = _aside(swing)
	for solid in solids:
		var body: AnimatableBody3D = solid.body
		body.force_update_transform();PhysicsServer3D.body_set_state(body.get_rid(),PhysicsServer3D.BODY_STATE_TRANSFORM,body.global_transform)
	refresh_ghost()

func physics(delta: float) -> void:
	if game.paused:return
	sync()
	moving = not is_zero_approx(rate)
	if not moving:return
	var next := move_toward(lift,1.0 if rate > 0 else 0.0,absf(rate)*delta*RISE_SPEED/RISE)
	blocked_reason = _way_error(next,swing)
	if blocked_reason.is_empty():
		lift = next
		_pose()
		if lift==0 and not pressed and game.model.assemblies.power_core.slots.lid=="core_lid":press_lid()
		elif not pressed:game.equipment.get_equipment("core_controls")._queue()

# ------------------------------------------------------------------ controls
func controls() -> Array[Dictionary]:
	var result: Array[Dictionary] = []
	if not fitted:return result
	for id in ["bar","up","down"]:
		var entry: Dictionary = kit.entry_for(id)
		if not entry.is_empty():result.append(entry)
	return result

func _entry(action: String) -> Array[Dictionary]:
	return controls().filter(func(entry):return entry.action == action)

# -------------------------------------------------------------------- manual
func manual_commands() -> Array:return MANUAL_COMMANDS
func command_label(action: String, _task: String = "") -> String:
	return "Raise the clamps and swing them aside" if action == CLEAR else "Press the lid"
func manual_subject(_objective: Dictionary) -> String:return "Lid clamps"
func manual_state() -> Dictionary:return {CLEAR:clear(),"pressed":pressed}
func manual_effect(objective: Dictionary) -> Dictionary:return {CLEAR:true} if objective.get("command","") == CLEAR else {"pressed":true,CLEAR:false}

## Up until they rise, then the bar: pressed again on the way, Up would stop them.
func manual_control_entries(objective: Dictionary) -> Array[Dictionary]:
	if objective.get("command","")=="press" and not pressed and not game.paused:
		return _entry("kit:bar" if swing>0 else "kit:down")
	if objective.get("command","") != CLEAR or clear() or game.paused:return []
	return _entry("kit:up" if lift < 1.0 and rate <= 0.0 else "kit:bar")

func manual_target(objective: Dictionary) -> Variant:
	return manual_target_after_control(objective,Marker.bounds_of(ghost)) if ghost.visible else null

func refresh_ghost() -> void:
	if not is_instance_valid(ghost) or not kit.parts.has("bar"):return
	var guide: Variant = game.get("manual_control_guidance")
	if not is_instance_valid(guide) or guide.machine != self or guide.objective.get("command","") != CLEAR or clear():ghost.clear();return
	var hand: Vector3 = RigKit.at(MODEL,"Hand").origin
	ghost.show_node(kit.parts.bar.grip,"bar",rig.global_transform*Transform3D(Basis.IDENTITY,Vector3(0,RISE,0)+hand+_aside(swing if lift < 1.0 else 1.0)))
	RigTarget.show_ready(ghost.material,false)

func action_error(action: String) -> String:
	if game.paused:return Refusal.PAUSED
	if not action.begins_with("kit:") or not NAMES.has(action.trim_prefix("kit:")):return "Unknown clamp control."
	return kit_error(action.trim_prefix("kit:"),0)

func request(action: String) -> String:
	var error := action_error(action)
	if error.is_empty() and action in ["kit:up","kit:down"]:error = kit.press(action.trim_prefix("kit:"))
	return error

func neutral_action(_action: String) -> bool:return true

func _running() -> bool:return kit.own.up.running or kit.own.down.running

func kit_error(id: String, direction: int) -> String:
	if not fitted:return "Press INSERT"
	if id != "bar" and direction == 0 and _running():return ""
	if _crane_over():return Refusal.crane(Refusal.RAISE_CRANE)
	if not core_here() and clear():return CORE_FIRST
	match id:
		"bar":
			if lift < 1.0:return ask("kit:up",RAISE_FIRST)
			if direction != 0:return "" if kit_at_end(id,direction) else _way_error(lift,clampf(swing+direction*.02,0.0,1.0))
			var held := ""
			for way in [-1,1]:
				if kit_at_end(id,way):continue
				held = kit_error(id,way)
				if held.is_empty():return ""
			return held
		"down":
			if swing > 0.0:return ask("kit:bar",OVER_FIRST)
			return Refusal.OTHER_WAY if direction == 0 and lift <= 0.0 else ""
		"up":return "Use the bar" if direction == 0 and lift >= 1.0 else ""
	return ""

func kit_at_end(id: String, direction: int) -> bool:
	var value: float = swing if id == "bar" else lift
	return value >= 1.0 if direction > 0 else value <= 0.0
func kit_value(_id: String) -> float:return swing
func kit_verb(id: String) -> String:
	if id == "bar":return "Swing"
	return "Stop" if _running() else ("Raise" if id == "up" else "Press down")
func kit_way(id: String) -> int:return -1 if id == "down" else 1
func kit_status(id: String) -> String:return "stop" if kit_at_end(id,kit_way(id)) else ""
func kit_rate(_id: String, value: float) -> void:
	if value != 0.0 and is_zero_approx(rate):blocked_reason = ""
	rate = value
func kit_blocked(_id: String) -> String:return hold_reason()
func kit_left(_id: String) -> String:return Refusal.STAY_CLOSE
func kit_halt(_id: String, reason: String) -> void:rate = 0.0;blocked_reason = reason
## Green down on the lid and up at the top, red held up.
func kit_lamp(id: String) -> int:
	if id == "bar":return 0
	return -1 if not blocked_reason.is_empty() else 1 if lift <= 0.0 or lift >= 1.0 else 0

func kit_goal(_id: String, value: float) -> void:
	# A hand near either end takes the arms all the way to their stop.
	var hand: float = kit.grab.get("want",value) if kit.held_id() == "bar" else value
	var end := 0.0 if hand < STOP else 1.0 if hand > 1.0-STOP else -1.0
	var next := clampf(value if end < 0 else move_toward(swing,end,SWING_SPEED*get_physics_process_delta_time()),0.0,1.0)
	if is_equal_approx(next,swing):return
	if not kit_error("bar",int(signf(next-swing))).is_empty() or not _way_error(lift,next).is_empty():return
	swing = 1.0 if next > .9995 else 0.0 if next < .0005 else next
	_pose()

## Geometry review: what the clamps pass by design.
func kit_sweep_exclusions(_id: String) -> Array[RID]:
	var result: Array[RID] = own_rids.duplicate();result.append_array(supports.hardware);return result

# ---------------------------------------------------------------------- save
func capture() -> Dictionary:return {"version":1,"pressed":pressed,"lift":lift,"swing":swing}

func validate(data: Variant, candidate: AssemblyModel = null, world: Dictionary = {}) -> Array[String]:
	if not Codec.same_keys(data,capture().keys()) or data.version != 1 or not data.pressed is bool:return ["Invalid lid clamp state."]
	for key in ["lift","swing"]:
		if not Codec.number(data[key],1) or data[key] < 0:return ["Invalid lid clamp travel."]
	if data.lift < 1 and data.swing > 0:return ["Lid clamps are down beside the core."]
	if world.has("equipment"):
		var model: AssemblyModel = game.model if candidate == null else candidate
		var parked: bool = data.lift == 1 and data.swing == 1
		if not parked and (world.equipment.module_supports.template != CORE or (model.support_occupant("bulky_fixture") != CORE and model.assemblies.power_core.slots.lid!="core_lid")):return ["Lid clamps need the power core on its rig."]
	return []

func apply(data: Dictionary) -> void:
	rate = 0.0;moving = false;blocked_reason = ""
	sync()
	pressed = data.pressed;lift = data.lift;swing = data.swing;_pose()
