extends "res://scripts/equipment.gd"
## The hand rams that drive the knee axles home (rig redesign controls.md, Ram:
## knee axle), one on each of the leg rig's walkways: a davit clamped to the
## deck's outer edge, a trolley on its arm and the ram (kit type "ram",
## rig_ram.gd). A leg's axle goes into the bore by hand and stands PROUD of its
## seat; its ram then swings over by itself and comes down to it. Each full
## swing drives the axle a third of the way, a weak one less, and none past its
## seat. Home, or taken out again, the ram winds up under the arm and folds back
## over the walkway.
## Folded, the davit and ram are pieces of the walkway (leg_cradle.gd), so the
## table carries and sweeps them; out, they are this machine's own bodies.
## It is never `moving`: how far each axle is in is its whole saved state, and
## that holds at any moment.
const Codec = preload("res://scripts/pose_codec.gd")
const RigKit = preload("res://scripts/rig_kit.gd")
const Ram = preload("res://scripts/rig_ram.gd")
const Cradle = preload("res://scripts/leg_cradle.gd")
const RigTarget = preload("res://scripts/rig_target.gd")
const RigSounds = preload("res://scripts/rig_sounds.gd")
const Names = preload("res://scripts/player_names.gd")
const Sweep = preload("res://scripts/motion_sweep.gd")
const LEGS := {"left_leg":-1,"right_leg":1}
const SLOT := "axle"
## How far the axle stands out of its seat when it is put in by hand, and what
## one full swing drives.
const PROUD := .30
const BLOW := .10
## Less than this share of a full swing's energy doesn't move the axle; the last
## few millimetres go with the blow before them. Seconds a blow drives.
const LEAST := .05
const LAST := .008
const DRIVE := .15
## The seated axle's outer end from the leg's centre line, the clear gap in
## front of it at which the ram hangs, and how fast the trolley follows it in.
const FACE := .54
const GAP := .04
const CREEP := .16
## The bar backs off out of the fork's boss at this speed before it is hoisted.
const BACK := .4
## The hoisted bar's hang, and seconds for each move.
const HOISTED := .22
const TURN := 1.3
const LOWER := 1.1
## A finished axle is left in view this long before the ram winds up.
const PAUSE := .7
## Where a person stands, out from the leg's centre line and along the walkway:
## behind the bar and beside it, clear of its draw, with the axle in view.
const STAND := Vector2(2.45,14.08)
## The struck axle's shake (metres) and how fast it dies away.
const SHAKE := .004
const RING := 9.0
var rams := {}
var kit: RigControls
var layout: Node
var blocked_reason := ""
var ghost: RigTarget
var _boxes: Array[BoxShape3D] = []

static func command_ids() -> Array:return LEGS.keys().map(func(leg):return "drive:"+leg)

func setup(workshop: Node, leg_layout: Node) -> void:
	game = workshop;layout = leg_layout;equipment_id = "knee_ram"
	kit = RigControls.new();add_child(kit);kit.setup(game,self)
	for leg in LEGS:
		if not game.model.assemblies.has(leg):continue
		var side: int = LEGS[leg];var id: String = "ram_"+leg
		var mount := Node3D.new();mount.name = "KneeRam_"+leg;add_child(mount)
		RigKit.add(mount,"ram_davit","Mast")
		var arm := Node3D.new();arm.name = "Arm";mount.add_child(arm)
		RigKit.add(arm,"ram_davit","Arm")
		var seat := AudioStreamPlayer3D.new();seat.unit_size = 4;seat.max_distance = 30;seat.stream = RigSounds.stream("clunk");arm.add_child(seat)
		# driven: metres the axle is in from where the hand left it. turn, low: 0
		# folded and hoisted, 1 out and down. follow: the drive the trolley has
		# followed. blow: {from, go, t} while one moves the axle.
		var ram := {"leg":leg,"side":side,"id":id,"mount":mount,"arm":arm,"seat":seat,"driven":0.0,"blow":{},"turn":0.0,"low":0.0,"follow":0.0,"ring":0.0,"clock":0.0,"wait":0.0,"stuck":0.0,"out":false}
		rams[leg] = ram
		kit.add({"id":id,"type":"ram","label":"Knee ram","mount":arm,"at":Vector3(0,Cradle.RAM_PINS,-_reach(0.0)),"radius":.16,"lamp":true,
			"manual_command":"drive:"+leg,"stand_fn":_stand.bind(leg),"allow_body_hit":true})
		ram["bar"] = _body(kit.parts[id].grip,kit.own[id].boxes(0.0).slice(0,2),Vector3(0,Ram.HANG,0))
		ram["beam"] = _body(arm,[_beam()],Vector3.ZERO)
		kit.specs[id].allowed = [ram.bar,ram.beam]
		game.runtime.mounted_poses[leg+"."+SLOT] = axle_pose.bind(leg)
	ghost = RigTarget.new(game.runtime);ghost.name = "KneeAxleTarget";add_child(ghost)
	game.model.changed.connect(_model_changed)
	follow();_model_changed()

func _body(parent: Node3D, boxes: Array, shift: Vector3) -> StaticBody3D:
	var body := StaticBody3D.new();body.collision_layer = 0;parent.add_child(body)
	for piece in boxes:
		var shape := CollisionShape3D.new();shape.shape = BoxShape3D.new();shape.shape.size = piece[1]
		shape.position = piece[2].origin+shift;body.add_child(shape)
	body.set_meta("player_name","knee ram")
	return body

static func _beam() -> Array:
	return ["Arm",Vector3(.14,.18,Cradle.RAM_REACH),Transform3D(Basis.IDENTITY,Vector3(0,Cradle.RAM_PINS+.17,-Cradle.RAM_REACH/2))]

# ------------------------------------------------------------------ the axle
func fitted(leg: String) -> bool:return not str(game.model.assemblies[leg].slots.get(SLOT,"")).is_empty()
func home(leg: String) -> bool:return fitted(leg) and rams[leg].driven >= PROUD

## Where the axle belongs now, in its leg's frame: its seat, less what is still
## to be driven. An axle not yet in the bore is offered PROUD of it.
func axle_pose(leg: String) -> Transform3D:
	var ram: Dictionary = rams[leg]
	var pose: Transform3D = game.runtime.local_slot_pose(leg,SLOT,false)
	pose.origin.x += ram.side*(PROUD-(ram.driven if fitted(leg) else 0.0))
	return pose

func _axle_mesh(leg: String) -> MeshInstance3D:
	for child in game.runtime.node(leg).get_children():
		if child is MeshInstance3D and child.get_meta("slot_id","") == SLOT:return child
	return null

## Shows the axle where the drive has it. `solid`: its collision too, once it
## has stopped there.
func _pose_axle(leg: String, solid: bool, shaken := 0.0) -> void:
	var mesh := _axle_mesh(leg)
	if mesh == null:return
	var pose := axle_pose(leg)
	pose.origin.y += shaken
	if mesh.transform.is_equal_approx(pose) and not solid:return
	mesh.transform = pose
	if solid:game.refresh_assembly_collision(leg)

## Progress a stage supplies (supplied_progress.gd) comes with its axle home.
func supplied(owner: String, slot: String) -> void:
	if slot == SLOT and rams.has(owner):rams[owner].driven = PROUD

func _model_changed() -> void:
	for leg in rams:
		if fitted(leg):continue
		rams[leg].driven = 0.0;rams[leg].blow = {};rams[leg].ring = 0.0
		if kit.held_id() == rams[leg].id:game.desktop_input.release_control()

# ------------------------------------------------------------------ the davit
## The trolley's place on the arm: the ram's nose hangs GAP off the axle's end.
static func _reach(followed: float) -> float:
	return Cradle.RAM_MAST-(FACE+PROUD-followed+GAP+Ram.NOSE)

## The table moved: both davits stand on their walkways.
func follow() -> void:
	for leg in rams:
		var ram: Dictionary = rams[leg]
		var deck: Dictionary = layout.cradle.pieces["Gallery%s_Deck"%("L" if ram.side < 0 else "R")]
		var at: Transform3D = Cradle.ram_frame(ram.side,layout.cradle.pieces.TransferTable.body.global_position.x,deck.body.global_position.y+deck.shape.shape.size.y/2)
		if not ram.mount.global_transform.is_equal_approx(at):ram.mount.global_transform = at
		_pose_arm(ram)

func _pose_arm(ram: Dictionary) -> void:
	ram.arm.basis = Cradle.ram_turn(ram.side,smoothstep(0.0,1.0,ram.turn))
	(kit.parts[ram.id].root as Node3D).position.z = -_reach(ram.follow)
	var hang := lerpf(HOISTED,Ram.HANG,smoothstep(0.0,1.0,ram.low))
	if kit.own[ram.id].length != hang:kit.own[ram.id].rest(hang)
	var out: bool = ram.turn > 0.0
	if ram.out == out:return
	ram.out = out
	for body in [ram.bar,ram.beam]:body.collision_layer = PhysicsLayers.WORLD if out else 0
	var rail = game.equipment.get_equipment("leg_rail")
	if rail != null:rail.sync_rams()

## Which rams are out over a leg, left then right (leg_cradle.gd).
func out_states() -> Array:
	return LEGS.keys().map(func(leg):return rams.has(leg) and rams[leg].out)

## Out, down and ready to swing at an axle still to be driven.
func standing(leg: String) -> bool:
	var ram: Dictionary = rams[leg]
	return fitted(leg) and ram.driven < PROUD and ram.turn >= 1.0 and ram.low >= 1.0

func physics(delta: float) -> void:
	if game.paused:return
	blocked_reason = ""
	for leg in rams:
		var ram: Dictionary = rams[leg]
		_drive(ram,delta)
		if fitted(leg) and ram.driven < PROUD:
			ram.wait = PAUSE
			if ram.turn < 1.0:_move(ram,"turn",1.0,delta/TURN)
			elif ram.low < 1.0:_move(ram,"low",1.0,delta/LOWER)
		elif ram.out:
			ram.wait = move_toward(ram.wait,0.0,delta) if fitted(leg) else 0.0
			if ram.wait > 0.0 or not ram.blow.is_empty() or ram.low >= 1.0 and not kit.own[ram.id].still():continue
			if ram.low >= 1.0 and ram.follow > 0.0:_move(ram,"follow",0.0,delta*BACK);continue
			if ram.low > 0.0:_move(ram,"low",0.0,delta/LOWER)
			else:_move(ram,"turn",0.0,delta/TURN)
		if ram.out and ram.low < 1.0 or ram.follow != ram.driven:
			# In the air the trolley is already where this axle needs it.
			var driving: bool = fitted(leg) and ram.driven < PROUD
			var next: float = ram.driven if ram.low < 1.0 and driving else move_toward(ram.follow,ram.driven if fitted(leg) and (driving or ram.low >= 1.0) else 0.0,CREEP*delta)
			if next != ram.follow:ram.follow = next;_pose_arm(ram)

## One step of the arm's turn, the hoist or the trolley, held while something is in the way.
func _move(ram: Dictionary, axis: String, goal: float, step: float) -> void:
	var from: float = ram[axis];var to := move_toward(from,goal,step)
	var reason := _arm_error(ram,axis,from,move_toward(from,goal,maxf(step,.08)))
	if not reason.is_empty():
		ram.stuck += step
		if ram.stuck > .3:blocked_reason = reason
		return
	if from == 1.0-goal:kit._play(ram.id,"hiss",-6)
	ram.stuck = 0.0;ram[axis] = to
	if axis == "low" and to == goal or axis == "turn" and to == 0.0:kit._play(ram.id,"clunk",-8)
	_pose_arm(ram)

func _arm_error(ram: Dictionary, axis: String, from: float, to: float) -> String:
	var own = kit.own[ram.id]
	var shapes_at := func(_pose: Transform3D, t: float) -> Array:
		var now := {"turn":ram.turn,"low":ram.low,"follow":ram.follow};now[axis] = lerpf(from,to,t)
		var arm: Transform3D = ram.mount.global_transform*Transform3D(Cradle.ram_turn(ram.side,smoothstep(0.0,1.0,now.turn)),Vector3.ZERO)
		var hang := Vector3(0,Ram.HANG-lerpf(HOISTED,Ram.HANG,smoothstep(0.0,1.0,now.low)),0)
		var pins := arm*Transform3D(Basis.IDENTITY,Vector3(0,Cradle.RAM_PINS,-_reach(now.follow))+hang)
		return _shapes([[_beam(),arm]]+own.boxes(0.0).slice(0,2).map(func(piece):return [piece,pins]))
	return _hit(ram,shapes_at,3,false,to < from)

## What is in the bar's way between two swings (rig_ram.gd).
func kit_way(id: String, from: float, to: float) -> String:
	var ram := _by_kit(id)
	var root: Transform3D = kit.parts[id].root.global_transform
	var shapes_at := func(_pose: Transform3D, t: float) -> Array:
		return _shapes(kit.own[id].boxes(lerpf(from,to,t)).slice(0,2).map(func(piece):return [piece,root]))
	return _hit(ram,shapes_at,1,true,false)

func _shapes(pieces: Array) -> Array:
	var result := []
	for k in pieces.size():
		if _boxes.size() <= k:_boxes.append(BoxShape3D.new())
		if _boxes[k].size != pieces[k][0][1]:_boxes[k].size = pieces[k][0][1]
		result.append({"shape":_boxes[k],"world":pieces[k][1]*pieces[k][0][2]})
	return result

## `striking`: the bar's own leg is what it is there to hit. `leaving`: a part in
## the hands gives way to it (the axle just taken out from under its nose).
func _hit(ram: Dictionary, shapes_at: Callable, samples: int, striking: bool, leaving: bool) -> String:
	var excluded: Array[RID] = [ram.bar.get_rid(),ram.beam.get_rid()]
	var side := "GalleryL_Ram" if ram.side < 0 else "GalleryR_Ram"
	for id in layout.cradle.pieces:
		if str(id).begins_with(side):excluded.append(layout.cradle.pieces[id].body.get_rid())
	if leaving and is_instance_valid(game.components.held_body):excluded.append(game.components.held_body.get_rid())
	if striking:Sweep.collect_rids(game.runtime.node(game.model.top_level(ram.leg)),excluded)
	var hit: Dictionary = EquipmentRegistry.Motion.sweep(self,[{"shapes_at":shapes_at}],samples,func(_t):return Transform3D.IDENTITY,excluded)
	match str(hit.get("kind","")):
		"player":return "Step back from the knee ram."
		"hand_load":return "Move the %s away from the knee ram." % Names.inline(Names.body(game.model,hit.collider))
	return str(hit.get("error",""))

# ------------------------------------------------------------------ a blow
func kit_gap(id: String) -> float:
	var ram := _by_kit(id)
	return GAP+ram.driven-ram.follow

func kit_strike(id: String, power: float) -> bool:
	var ram := _by_kit(id)
	var left: float = PROUD-ram.driven
	if power < LEAST or left <= 0.0 or not fitted(ram.leg):return false
	var go := minf(BLOW*power,left)
	if left-go < LAST:go = left
	ram.blow = {"from":ram.driven,"go":go,"t":0.0}
	ram.ring = power;ram.clock = 0.0
	# Less of the axle stands free after each blow: it rings higher.
	kit._play(id,"toll",lerpf(-12.0,0.0,sqrt(power)),pow(1.85,ram.driven/PROUD))
	return true

func kit_status(id: String) -> String:return "driving" if not _by_kit(id).blow.is_empty() else ""

func _drive(ram: Dictionary, delta: float) -> void:
	if ram.blow.is_empty() and ram.ring <= 0.0:return
	var landed := false
	if not ram.blow.is_empty():
		ram.blow.t = minf(ram.blow.t+delta/DRIVE,1.0)
		ram.driven = ram.blow.from+ram.blow.go*(1.0-pow(1.0-ram.blow.t,2))
		landed = ram.blow.t >= 1.0
		if landed:
			ram.blow = {}
			if PROUD-ram.driven < LAST/2:
				ram.driven = PROUD;ram.seat.play()
				# The axle is home: nothing left to hold. An S meant for one more
				# swing doesn't walk them back off the walkway.
				if kit.held_id() == ram.id:
					game.player_controller.ignore_until_up(KEY_S);game.desktop_input.release_control()
	ram.clock += delta
	if exp(-RING*ram.clock) < .03:ram.ring = 0.0
	_pose_axle(ram.leg,landed,0.0 if landed else SHAKE*ram.ring*exp(-RING*ram.clock)*sin(TAU*23.0*ram.clock))

# ------------------------------------------------------------------ hand controls
func _by_kit(id: String) -> Dictionary:return rams[id.trim_prefix("ram_")]

func _stand(leg: String) -> Vector3:
	var ram: Dictionary = rams[leg]
	var base: Vector3 = ram.mount.global_position
	return Vector3(base.x-ram.side*(Cradle.RAM_MAST-STAND.x),base.y+.05,STAND.y)

func controls() -> Array[Dictionary]:
	var result: Array[Dictionary] = []
	for leg in rams:
		if not standing(leg):continue
		var entry: Dictionary = kit.entry_for(rams[leg].id)
		if not entry.is_empty():result.append(entry)
	return result

func action_error(action: String) -> String:
	var id := action.trim_prefix("kit:")
	if not kit.specs.has(id):return "Unknown knee ram control."
	if not standing(_by_kit(id).leg):return "Put the knee axle in first."
	return kit_error(id,1)

func kit_error(_id: String, _direction: int) -> String:
	return "Resume before swinging the knee ram." if game.paused else game.hands.error(equipment_id)
func kit_value(id: String) -> float:return _by_kit(id).driven
func kit_lamp(id: String) -> int:
	if not standing(_by_kit(id).leg):return 0
	return 1 if blocked_reason.is_empty() else -1
## A folded ram is not in its working place (the geometry review sweeps it out
## over the leg it drives).
func kit_sweepable(id: String) -> bool:return standing(_by_kit(id).leg)

# ------------------------------------------------------------------ the manual
func manual_commands() -> Array:return command_ids()
func command_label(_action: String, _task: String = "") -> String:return "drive the axle home"
func manual_subject(_objective: Dictionary) -> String:return "Knee ram"
func manual_state() -> Dictionary:
	var result := {}
	for leg in rams:result[leg] = "home" if home(leg) else ("started" if fitted(leg) else "out")
	return result
func manual_effect(objective: Dictionary) -> Dictionary:return {str(objective.get("command","")).trim_prefix("drive:"):"home"}
func action_effect(action: String) -> Dictionary:
	return {action.trim_prefix("kit:").trim_prefix("ram_").trim_prefix("drive:"):"home"}

## The axle in its seat: its shoulder glows on the fork until it gets there.
func refresh_ghost() -> void:
	if not is_instance_valid(ghost):return
	var guide = game.get("manual_control_guidance")
	var leg := str(guide.objective.get("command","")).trim_prefix("drive:") if guide is Object and guide.get("machine") == self else ""
	if not rams.has(leg) or not fitted(leg) or _axle_mesh(leg) == null:ghost.clear();return
	ghost.show_node(_axle_mesh(leg),leg,game.runtime.node(leg).global_transform*game.runtime.local_slot_pose(leg,SLOT,false))
	RigTarget.show_ready(ghost.material,home(leg))

## The marker stands over the bar once the ram is down; until then, the axle.
func manual_target(objective: Dictionary) -> Variant:
	var leg := str(objective.get("command","")).trim_prefix("drive:")
	return ghost.bounds() if rams.has(leg) and not standing(leg) else null

# ------------------------------------------------------------------ other machines
## The ram's davit stands over the leg until its axle is home.
func busy_reason(subject: String) -> String:
	if not subject in ["rail","source_roll"]:return ""
	for leg in rams:
		if fitted(leg) and rams[leg].driven < PROUD:return "Drive the knee axle home first."
		if rams[leg].out:return "Wait for the knee ram to fold away."
	return ""

## An axle not yet home comes back to the hands past its ram, which hangs right
## in front of it and then folds away.
func undo(owner: String) -> Dictionary:
	if not rams.has(owner) or not rams[owner].out:return {"handled":false,"error":""}
	var ram: Dictionary = rams[owner]
	# Out of the bore the axle would be in the way of a ram still moving.
	if kit.held_id() == ram.id:return {"handled":true,"error":"Let go of the knee ram first."}
	if not ram.blow.is_empty() or not kit.own[ram.id].still():return {"handled":true,"error":"Let the knee ram hang still first."}
	var history: Array = game.model.assemblies[owner].history
	if history.is_empty() or history.back().slot != SLOT:return {"handled":false,"error":""}
	for body in [ram.bar,ram.beam]:body.collision_layer = 0
	game._undo_to_hands(owner)
	for body in [ram.bar,ram.beam]:body.collision_layer = PhysicsLayers.WORLD
	return {"handled":true,"error":""}

# ------------------------------------------------------------------ saves
func capture() -> Dictionary:
	var driven := {}
	for leg in LEGS:driven[leg] = float(rams[leg].driven) if rams.has(leg) else 0.0
	return {"version":1,"driven":driven}

func validate(data: Variant, candidate: AssemblyModel = null, _world: Dictionary = {}) -> Array[String]:
	if not Codec.same_keys(data,["version","driven"]) or data.version != 1 or not Codec.same_keys(data.driven,LEGS.keys()):return ["Invalid knee ram state."]
	var model: AssemblyModel = game.model if candidate == null else candidate
	for leg in LEGS:
		var driven: Variant = data.driven[leg]
		if not driven is float or driven < 0.0 or driven > PROUD:return ["Invalid knee axle drive."]
		if driven > 0.0 and (not model.assemblies.has(leg) or str(model.assemblies[leg].slots.get(SLOT,"")).is_empty()):return ["A driven knee axle is not fitted."]
	return []

## A part-driven axle comes back with its ram already out and hanging still.
func apply(data: Dictionary) -> void:
	blocked_reason = ""
	for leg in rams:
		var ram: Dictionary = rams[leg]
		ram.driven = float(data.driven[leg]);ram.blow = {};ram.ring = 0.0;ram.wait = 0.0;ram.stuck = 0.0
		var out: bool = fitted(leg) and ram.driven < PROUD
		ram.turn = 1.0 if out else 0.0;ram.low = ram.turn;ram.follow = ram.driven if out else 0.0
		kit.own[ram.id].rest(Ram.HANG if out else HOISTED)
		if fitted(leg):_pose_axle(leg,true)
	follow()
