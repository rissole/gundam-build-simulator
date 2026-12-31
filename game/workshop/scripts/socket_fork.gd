extends CraneParticipant
## Stand S. The web lies arm side up. The front-to-back shaft turns
## the fork and its load as one. The plate can also turn on the web.
const Kit = preload("res://scripts/rig_kit.gd")
const MODEL = "socket_stand"
const Copy = preload("res://scripts/finished_copy.gd")
var ID := "chest_turn"
var MOTOR := "chest_hub_motor"
var CENTER := Vector3(-.975,1.10,6.03)
const UP = Basis(Vector3.UP,Vector3.RIGHT,Vector3.FORWARD)
const WHEEL = ["teeth_up","race_up","carrier_up","hub_up","cup_up","mouth_up","upright"]
const BASE_LABELS = {"clamp":"Close the fork clamps","inner":"Tighten the inner race","teeth_up":"Turn the toothed side up",
	"race_up":"Turn the races up","feed":"Feed the balls","pump":"Pump grease","bolts":"Tighten the turning plate",
	"spin":"Spin the turning plate","stops":"Swing between the stops","carrier_up":"Turn the carrier side up",
	"walk":"Turn the carrier","secure":"Bolt the tongue head to the stand","hub_up":"Turn the arm side up",
	"push":"Push the turning plate","swing":"Hold the release and swing","cup_up":"Turn the saddle to the side",
	"mouth_up":"Turn the cup mouth up","lock_sensor":"Turn the lock nut","prime":"Pump grease","bleed":"Turn the bleed screw","glide":"Push the ball handle",
	"lower_first":"Lower the first half",
	"lower_second":"Lower the second half",
	"drive_ring":"Tighten the ring bolts",
	"hook_ball":"Hook the ball",
	"pull":"Pull to 500 kg",
	"slack":"Ease the rope",
	"undo_ring":"Withdraw the ring bolts",
	"lift_second":"Return the second half",
	"lift_first":"Return the first half",
	"recover":"Hoist the test ball",
	"park_pairs":"Start the four bolts",
	"press_cap":"Press the dust cap",
	"upright":"Turn the socket upright",
	"peg_screws":"Tighten the peg screws",
	"hang_inner":"Hang the inner half",
	"hang_outer":"Hang the outer half",
	"clamp_rack":"Clamp the rack",
	"stop_half":"Engage the stop",
	"sling_outer":"Sling the outer half",
	"tray_ring":"Remove the spring ring",
	"draw_outer":"Draw the outer half onto the rack",
	"lock_deep":"Lock the deep saddle",
	"clear_slide":"Clear the slide",
	"sling_inner":"Sling the inner half",
	"retract":"Retract the stop",
	"draw_inner":"Draw the inner half onto the rack",
	"lock_near":"Lock the outer saddle",
	"rack_ring":"Snap the spring ring onto the rack",
	"stow":"Park the rack",
	"shoe_screws":"Tighten the spine shoe",
	"mallet":"Drive the spine pin",
	"foot_pin":"Push the foot pin",
	"clamp_bridge":"Clamp the bridge",
	"bridge_screws":"Tighten the bridge screws",
	"fork_screws":"Tighten the clevis screws",
	"press_bush":"Press the bushes",
	"snap_pins":"Snap the spring rings",
	"plug_screws":"Tighten the plug arm",
	"arm_screws":"Tighten the bracket",
	"collar":"Turn the collar"}
const PART = {"collar":"CH-849","arm_screws":"C-12030","plug_screws":"H-16060","snap_pins":"R-40","press_bush":"CH-836","fork_screws":"C-12050","clamp_bridge":"CH-834","bridge_screws":"H-16060","foot_pin":"D-16080","mallet":"D-16080","shoe_screws":"H-16050","peg_screws":"C-12030","press_cap":"CH-825","bleed":"H-10050","lock_sensor":"N-10","inner":"CH-807","feed":"CH-808","pump":"G-01","bolts":"CH-827-R","spin":"CH-827-R","stops":"CH-827-R",
	"walk":"CH-818","push":"CH-827-R","swing":"CH-497"}
const VERB = {"collar":"Circle","arm_screws":"Tighten","plug_screws":"Tighten","snap_pins":"Snap","press_bush":"Press","fork_screws":"Tighten","bridge_screws":"Tighten","foot_pin":"Push","mallet":"Strike","shoe_screws":"Tighten","press_cap":"Press","glide":"Push","prime":"Pump","clamp":"Clamp","inner":"Tighten","feed":"Feed","pump":"Pump","bolts":"Tighten","spin":"Spin","stops":"Swing",
	"walk":"Turn","secure":"Bolt","push":"Push","swing":"Press"}
# A momentary brake test when the motor receives power. The pin stays in.
var LEAD := "CH-829__001"
var connected := false
var pulse := 0.0
var recipe := {}
var made := 0
var stroke := 0.0
var gesture := {}
var pressing := false
var wheel: MeshInstance3D
var spindle: MeshInstance3D
var arms: Array[MeshInstance3D] = []
var screws: MeshInstance3D
var fixed: StaticBody3D
var moving_solids := {}
var jaws: Array[MeshInstance3D] = []
var body: Node3D
var film: MeshInstance3D
var trial: Node
var fill := -1.0


var LABELS := BASE_LABELS
var side := ""

func setup(workshop: Node, prefix := "") -> void:
	side = prefix
	ID = side+ID
	game = workshop
	equipment_id = side+"socket_fork"
	if not game.model.assemblies.has(ID):return
	var definition: Dictionary = game.runtime.definition(ID)
	recipe = definition.joint
	if not side.is_empty():
		LABELS = Copy.commands(definition,equipment_id,BASE_LABELS)
		MOTOR = side+MOTOR
		CENTER = AssemblyRuntime.vec(recipe.centre)
		LEAD = part(LEAD)
	body = game.runtime.node(ID)
	for sid in recipe.moving:game.runtime.mounted_poses[ID+"."+sid] = _pose.bind(sid)
	position = CENTER
	trial = preload("res://scripts/socket_trial.gd").new()
	add_child(trial)
	trial.setup(self)
	fixed = StaticBody3D.new()
	add_child(fixed)
	hardware.append(fixed.get_rid())
	Kit.add(fixed,MODEL,"Pedestal")
	for pair in [[Vector3(0,-1.04,-.43),Vector3(1.2,.12,1.85)],[Vector3(0,-.46,-1.17),Vector3(.36,1.04,.3)]]:
		var solid := CollisionShape3D.new()
		solid.shape = BoxShape3D.new()
		solid.shape.size = pair[1]
		solid.position = pair[0]
		fixed.add_child(solid)
	wheel = Kit.add(self,MODEL,"HandWheel",Kit.at(MODEL,"HandWheel"))
	spindle = Kit.add(self,MODEL,"Spindle")
	screws = Kit.add(spindle,MODEL,"HeadBolts")
	for side in ["L","R"]:
		var arm := Kit.add(spindle,MODEL,"Fork"+side)
		arms.append(arm)
		jaws.append(Kit.add(arm,MODEL,"Jaw"+side))
	# Keep a single obstacle as the fork folds and the spindle rotates.
	for part in [wheel,spindle,screws]+arms+jaws:
		var solid := CollisionShape3D.new()
		solid.shape = part.mesh.create_trimesh_shape() if part in arms or part in jaws else part.mesh.create_convex_shape()
		fixed.add_child(solid)
		moving_solids[part] = solid
	visible = false
	fixed.collision_layer = 0
	_show()

func part(uid: String) -> String:return recipe.get("parts",{}).get(uid,uid)
func point(at: Vector3) -> Vector3:
	if side.is_empty():return at
	return CENTER+(at-Vector3(-.975,1.10,6.03))*Vector3(-1,1,1)

func _next() -> String:return LABELS.keys()[made] if made<LABELS.size() else ""
func _done(command: String) -> bool:return LABELS.has(command) and LABELS.keys().find(command)<made
func _on(slots: Array, model: AssemblyModel) -> bool:
	return slots.all(func(sid):return not str(model.assemblies[ID].slots[sid]).is_empty())
func _can_work() -> bool:
	if recipe.is_empty() or not visible or _next().is_empty():return false
	if _next() in ["cup_up","mouth_up"]:
		var crane = game.equipment.get_equipment("service_crane")
		if crane!=null and crane.task in [side+"socket_saddle",side+"socket_crown"] and crane.attached_count()>0:return false
	if _next()=="glide":
		var crane = game.equipment.get_equipment("service_crane")
		if not game.model.assemblies.has("socket_ball") or game.model.assemblies.socket_ball.location!="support:ball_bowl":return false
		if crane!=null and crane.task==side+"socket_ball" and crane.attached_count()>0:return false
	if _done("glide"):
		if not game.model.milestone(trial.B,"ready") or not game.model.milestone(trial.A,"ready"):return false
		var crane = game.equipment.get_equipment("service_crane")
		if crane!=null and crane.attached_count()>0:return false
	return _on(recipe.trials[_next()],game.model)

func _angle() -> float:
	match _next():
		"spin":return TAU*stroke
		"stops","swing":return deg_to_rad(130)*2*minf(stroke,1.0-stroke)
		"walk":return deg_to_rad(130)*sin(PI*stroke)
	return 0

func _pose(sid: String) -> Transform3D:
	var at: Transform3D = game.runtime.local_slot_pose(ID,sid,false)
	if recipe.get("strokes",{}).has(sid):return trial.fastener(sid,at,recipe.strokes[sid])
	if sid==part("R-40__CH004"):return trial.keeper(at)
	if sid==part("CH-825__001"):
		at.origin += trial.AXIS*.045*(0.0 if _done("press_cap") else (1.0-stroke if _next()=="press_cap" else 1.0))
		return at
	if sid.begins_with("W-24__") or sid.begins_with("H-24200__"):return trial.hardware(sid,at)
	if sid.begins_with("N-10__") or sid.begins_with("H-10050__"):
		var command := "lock_sensor" if sid.begins_with("N-10__") else "bleed"
		var left := 0.0 if _done(command) else (1.0-stroke if _next()==command else 1.0)
		var axis := AssemblyRuntime.vec(game.model.slot_definition(ID,sid).way).normalized()
		return Transform3D(Basis(axis,TAU*left)*at.basis,at.origin+axis*.008*left)
	var angle := _angle()
	if sid.begins_with("CH-810") or sid.begins_with("CH-809"):
		angle = floorf(stroke*24)*TAU/24 if _next()=="feed" else .5*angle
	elif sid.begins_with("CH-819"):
		at.basis = Basis(Vector3.RIGHT,-angle*66/24)*at.basis
	return at.rotated(Vector3.RIGHT,angle)

func _show() -> void:
	if recipe.is_empty():return
	var count := 0
	for command in WHEEL:count += int(command not in ["cup_up","mouth_up","upright"] and _done(command))
	var roll := float(count)
	if _done("cup_up"):roll += 105.0/180
	elif _next()=="cup_up":roll += stroke*105.0/180
	elif _next() in WHEEL and _next()!="upright":roll += stroke
	# Reverse over the top. Continuing under the spindle would hit the floor.
	if _done("mouth_up"):roll -= 1.0
	elif _next()=="mouth_up":roll -= stroke
	if _done("upright"):roll += 165.0/180
	elif _next()=="upright":roll += stroke*165.0/180
	wheel.rotation.z = TAU*3*roll
	var pivot := Basis(Vector3.BACK,PI*roll)
	var secure := 1.0 if _done("secure") else (stroke if _next()=="secure" else 0.0)
	var close := 1.0 if _done("clamp") else stroke
	# Seat all four bolts before releasing the pads. Each arm then
	# swings clear around its own pin, staying attached to the crosshead.
	spindle.basis = pivot
	screws.position = Vector3.FORWARD*.05*(1.0-minf(secure*2,1.0))
	var lift := maxf(1.0-close,clampf((secure-.5)*8,0,1))
	var fold := clampf((secure-.625)/.375,0,1)
	for i in 2:
		var side := 2*i-1
		var pin := Vector3(side*.31,0,-.965)
		var turn := Basis(Vector3.UP,side*PI*.5*fold)
		arms[i].transform = Transform3D(turn,pin-turn*pin)
		jaws[i].position = Vector3.UP*.06*lift
	for part in moving_solids:
		moving_solids[part].transform = fixed.global_transform.affine_inverse()*part.global_transform
	var frame := pivot*UP
	if not side.is_empty():
		var turn := Basis(Vector3.UP,PI)
		frame = turn*frame*turn
	if game.model.assemblies[ID].location=="support:"+side+"turn_stand":body.global_transform = Transform3D(frame,CENTER)
	_ball()
	trial.update(_next(),stroke)
	_grease(1.0 if _done("prime") else (stroke if _next()=="prime" else 0.0))
	for mesh in body.get_children():
		var sid := str(mesh.get_meta("slot_id",""))
		if mesh is MeshInstance3D and sid in recipe.moving:mesh.transform = _pose(sid)
	if not game.model.assemblies[MOTOR].parent.is_empty():
		var motor: Node3D = game.runtime.node(MOTOR)
		motor.transform = _pose("motor")
		game.equipment.get_equipment(side+"hub_drive").joint_turn(_angle(),(_next()=="swing" and pressing) or pulse>0)

func _ball() -> void:
	if _done("recover") and game.model.assemblies.socket_ball.location!="support:ball_cradle":return
	if not side.is_empty() and not _done("bleed"):return
	if not game.model.assemblies.has("socket_ball"):return
	var where: String = game.model.assemblies.socket_ball.location
	if where not in ["support:ball_bowl","support:ball_cradle"]:return
	var globe: Node3D = game.runtime.node("socket_ball")
	var route: Dictionary = preload("res://scripts/hangar_layout.gd").layout().crane.tasks[side+"socket_ball"]
	var seated := where=="support:ball_bowl"
	var pose := Transform3D.IDENTITY
	pose.origin = AssemblyRuntime.vec((route.receiver_pose if seated else route.source_pose).position)
	# Push through a shallow arc while the ball centre stays on the grease.
	if seated:
		var fraction := 1.0 if _done("glide") else (stroke if _next()=="glide" else 0.0)
		pose.basis = Basis(Vector3.BACK,-.17*fraction)
	globe.global_transform = pose

func physics(_delta: float) -> void:
	if recipe.is_empty():return
	if _done("collar") and game.model.assemblies[ID].location!="support:"+side+"turn_stand":
		# The locked halves leave with their rack. Their saved supports
		# still own them, so a restore cannot put them on the flying joint.
		visible = false
		fixed.collision_layer = 0
		trial.rack.collision_layer = 0
		for id in [trial.A,trial.B]:
			var half: CollisionObject3D = game.runtime.node(id)
			half.visible = false
			half.collision_layer = 0
		return
	if trial.hoist==null:trial.hoist = game.equipment.get_equipment("floor_hoist")
	if trial.hoist!=null and trial.visible and trial.attached():
		trial.hoist.socket = trial
		trial.pose_load()
	if _done("glide") and not trial.visible and game.model.milestone(trial.B,"ready"):trial.update(_next(),stroke)
	var powered := _on([LEAD],game.model)
	if _done("stow") and trial.lamp!=null:trial.lamp.visible = _on([part("CH-824__001")],game.model)
	if powered != connected:
		connected = powered
		pulse = .36 if powered else 0.0
		_show()
	if pulse>0:
		pulse = maxf(0.0,pulse-_delta)
		if pulse==0:_show()
	var grip: Dictionary = game.desktop_input.dragged()
	var held: bool = grip.get("controller")==self and grip.get("action")==_next()
	if not held:gesture.clear()
	elif not gesture.is_empty():
		gesture.idle += _delta
		if gesture.idle>.16:gesture.clear()
	var down: bool = held and _next()=="swing"
	if pressing!=down:
		pressing = down
		_show()
	var present: bool = game.model.assemblies[ID].location=="support:"+side+"turn_stand" and (
		not game.model.assemblies[ID].history.is_empty() or game.equipment.get_equipment(side+"hub_drive")._done("power"))
	if present!=visible:
		visible = present
		fixed.collision_layer = PhysicsLayers.WORLD if visible else 0
		if visible:
			for id in ([trial.A,trial.B] if _done("collar") else []):
				var half: CollisionObject3D = game.runtime.node(id)
				half.visible = true
				half.collision_layer = PhysicsLayers.LOOSE_PARTS
			_show()

func controls() -> Array[Dictionary]:
	var result: Array[Dictionary] = []
	if not _can_work():return result
	var key := _next()
	if key in trial.CRANE:return result
	if key in trial.FLOOR:
		if trial.hoist==null:return result
		var load: Node3D = game.runtime.node(trial.selected(key))
		var verb := "Hook on" if not trial.attached() else ("Seat" if key.begins_with("draw") else "Unhook")
		# The casting origin can be hidden inside the seated test ball.
		# Aim at the free end of the sling once the hook is in place.
		var at: Vector3 = load.global_position
		if trial.attached() or trial.floor_error(key).is_empty():at = trial.hoist.hook()
		result.append(control_entry(load,key,"Test ball" if trial.selected(key)==trial.BALL else "Ring half",.16,
			{"verb":verb,"on_work":true,"outline":true,"point":at,
			"allowed":[body,load,trial.hoist.body,trial.rack],"allow_body_hit":true}))
		return result
	var node: MeshInstance3D
	var point: Vector3
	var title := "Hand wheel"
	if key.begins_with("run_"):
		var sid := key.trim_prefix("run_")
		for mesh in body.get_children():
			if mesh is MeshInstance3D and mesh.get_meta("slot_id","")==sid:node = mesh;break
		if node==null:return result
		title = game.runtime.definition(ID).slots[sid].label
		point = game.components.slot_point(ID,sid)
	elif _done("glide") and key not in WHEEL and key not in PART:
		node = trial.handle
		title = "Socket stand"
		point = node.global_position
	elif key=="glide":
		var globe: Node3D = game.runtime.node("socket_ball")
		for piece in globe.get_children():
			if piece is MeshInstance3D and piece.has_meta("slot_id"):node = piece
		if node==null:return result
		title = "Test ball"
		point = globe.global_transform*Vector3(0,.48,0)
	elif key in WHEEL:
		node = wheel
		point = wheel.global_position+Vector3.UP*.235
	elif key=="clamp":
		node = jaws[1]
		point = node.global_transform*Vector3(.207,.0525,-.485)
		title = "Fork clamps"
	elif key=="secure":
		node = screws
		point = screws.global_transform*Vector3(.13,-.1175,-1.026)
		title = "Tongue bolts"
	else:
		var owner := MOTOR if key=="swing" else ID
		for mesh in game.runtime.node(owner).get_children():
			var sid := str(mesh.get_meta("slot_id",""))
			if not mesh is MeshInstance3D:continue
			if key=="prime":
				if sid!=recipe.nipple:continue
			elif key in recipe.strokes.values():
				if recipe.strokes.get(sid,"")!=key:continue
			elif sid.get_slice("__",0)!=(PART[key] if side.is_empty() else PART[key].replace("-R","-L")):continue
			node = mesh
			title = game.runtime.definition(owner).slots[sid].label
			break
		if node==null:return result
		point = node.global_transform*node.mesh.get_aabb().get_center()
		if key=="clamp_bridge":point = self.point(Vector3(-1.76,.39,5.72))
		if key in ["bridge_screws","plug_screws"]:point += Vector3(-.16,.12,0)
		if key=="press_cap":point += Vector3(.29,.035,0)
		if key=="shoe_screws":point = game.components.slot_point(ID,str(node.get_meta("slot_id")))
		if not _done("glide") and key not in ["swing","pump","lock_sensor","prime","bleed"]:point += body.global_basis.y*(.295 if key=="walk" else .205)
	result.append(control_entry(node,key,title,.07,{"input":"drag","drag_verb":VERB.get(key,"Drag" if _done("glide") and key not in WHEEL else "Circle"),"on_work":true,
		"on_build":ID,"outline":true,"point":point,"allowed":[body,fixed,game.runtime.node(MOTOR),game.runtime.node("socket_ball")]}))
	return result

# Reserve the complete sweep before moving, including when regripping
# a saved stroke. The wide folded arms only sweep beside the crosshead.
func _sweep_blocked(action: String) -> bool:
	if action != "secure" and action not in WHEEL:return false
	var query := PhysicsShapeQueryParameters3D.new()
	var shape := BoxShape3D.new()
	query.shape = shape
	query.collision_mask = PhysicsLayers.ALL
	var own: Array[RID] = [fixed.get_rid()]
	var carried := [body,game.runtime.node(MOTOR)]
	if action in ["mouth_up","upright"]:carried.append(game.runtime.node(side+"chest_cup"))
	for node in carried:
		if node is CollisionObject3D:own.append(node.get_rid())
		for child in node.find_children("*","CollisionObject3D",true,false):
			own.append(child.get_rid())
	query.exclude = own
	var space := get_world_3d().direct_space_state
	var bounds := [[Vector3(0,0,-.75),Vector3(1.78,.42,.66)]]
	if action in WHEEL:
		bounds = [[Vector3(0,0,-.32),Vector3(.86,.86,1.52)]]
		if action in ["mouth_up","upright"]:
			bounds.append([Vector3(0,.39,0),Vector3(2.6,1.82,1.1)])
		if action=="cup_up":bounds.append([Vector3(0,0,-.05),Vector3(1.5,1.5,1.25)])
		if _done("secure"):bounds.append([Vector3(0,0,-.92),Vector3(1.78,1.78,.36)])
	for box in bounds:
		shape.size = box[1]
		query.transform = Transform3D(Basis.IDENTITY,CENTER+box[0])
		if not space.intersect_shape(query,1).is_empty():return true
	return false

func action_error(action: String) -> String:
	if action=="tray_ring" and not _done("sling_outer"):return "Sling the outer half"
	if action=="sling_inner" and not _done("lock_deep"):return "Outer half first"
	if action in ["lock_deep","lock_near"] and _done(action):return "Saddle locked"
	if not _can_work() or action!=_next():return "Finish the joint"
	if action in trial.FLOOR:return trial.floor_error(action)
	if _sweep_blocked(action):return "Path blocked"
	if recipe.runs.has(action):return Copy.new(game,recipe.runs[action]).shortage(ID)
	return ""

func request(action: String) -> String:
	var reason := action_error(action)
	if reason.is_empty() and action in trial.FLOOR:trial.handle_floor(action)
	return reason

func drag(action: String, motion: Vector2, reset := false) -> void:
	if action in trial.CRANE or action in trial.FLOOR:return
	if reset or action!=_next() or not _can_work() or _sweep_blocked(action):return
	if action=="collar":
		stroke = clampf(stroke+RigControls.circle_travel(gesture,motion)/(PI*.5),0,1)
	elif _done("glide") and action not in WHEEL:
		var next: float = RigControls.linear(stroke,motion,trial.direction(action),300.0 if action=="pull" else 180.0)
		if next<=stroke:return
		if next<1 and not trial.load_path(action,next):return
		stroke = next
	elif action in WHEEL:
		stroke = clampf(stroke+RigControls.circle_travel(gesture,motion)/(TAU*(1.75 if action=="cup_up" else 3.0)),0,1)
		if is_equal_approx(stroke,1.0):stroke = 1.0
	elif action=="glide":
		stroke = clampf(stroke+motion.x/120,0,1)
	elif action=="prime":
		stroke = minf(1.0,stroke+absf(motion.y)/240.0)
	elif action in ["lock_sensor","bleed"]:
		stroke = clampf(stroke+RigControls.circle_travel(gesture,motion)/TAU,0,1)
	elif action in ["swing","stops"]:
		# Push to the far stop, then pull back. Backtracking before
		# the stop gives back the same travel.
		if stroke<.5:stroke = clampf(stroke+motion.x/240,0,.5)
		else:stroke = clampf(stroke-motion.x/240,.5,1)
	else:
		var length := 540.0 if action=="feed" else (40.0 if action=="push" else 180.0)
		stroke = minf(1.0,stroke+motion.length()/length)
	if action.begins_with("run_") or not side.is_empty() and recipe.runs.has(action) and _done("glide"):
		var lot: Array = recipe.runs[action]
		var fitted := floori(stroke*lot.size())
		if fitted>0 and not _on(lot.slice(0,fitted),game.model):
			if not Copy.new(game,lot.slice(0,fitted)).complete(ID).is_empty():return
	if action=="feed":
		var group: Array = recipe.runs.feed
		var count := mini(group.size()-1,int(stroke*24))
		if count>0 and not _on(group.slice(0,count),game.model):
			var error := Copy.new(game,group.slice(0,count)).complete(ID)
			if not error.is_empty():return
	if stroke>=1:work(ID,action)
	_show()

func work(owner: String, command: String) -> void:
	if owner!=ID or command!=_next() or not _on(recipe.trials[command],game.model):return
	if recipe.runs.has(command) and not _on(recipe.runs[command],game.model):
		if not Copy.new(game,recipe.runs[command]).complete(ID).is_empty():return
	if _done("glide"):
		if not game.model.milestone(trial.A,"ready") or not game.model.milestone(trial.B,"ready"):return
		if not trial.load_path(command,1):return
	gesture.clear()
	pressing = false
	made += 1
	stroke = 0
	_show()

func placement_error(owner: String, sid: String) -> String:
	if owner==ID and sid==part("CH-831__001") and not _done("stow"):return "Lock the rack"
	if owner==ID and sid==part("OR-754__CH001") and (not game.model.milestone(trial.A,"ready") or not game.model.milestone(trial.B,"ready")):return "Finish the ring"
	if owner!=ID or not recipe.gates.has(sid) or _done(recipe.gates[sid]):return ""
	if _done("glide") and not game.model.milestone(trial.B,"ready"):return "Finish the ring"
	return ask(_next(),LABELS[_next()])

func manual_commands() -> Array:return LABELS.keys()
func command_label(action: String, _task: String = "") -> String:return LABELS.get(action,"")
func manual_effect(_objective: Dictionary) -> Dictionary:return {"unproven":true}
func proof_attached() -> bool:
	var crane = game.equipment.get_equipment("service_crane")
	return crane!=null and crane.task==side+"trial_pull" and crane.attached_count()>0

func manual_proves(condition: Dictionary) -> bool:
	if condition.get("owner","")!=ID or not _done(condition.get("turned","")):return false
	return condition.turned!="slack" or not proof_attached()
func manual_state() -> Dictionary:return {"made":made}
func manual_target(objective: Dictionary) -> Variant:
	if recipe.is_empty() or objective.get("command","")!=_next():return null
	if _next() in trial.CRANE:
		var crane = game.equipment.get_equipment("service_crane")
		if crane.task==trial.CRANE[_next()]:return crane.ride.manual_target()
	return null

func manual_control_entries(objective: Dictionary) -> Array[Dictionary]:
	if objective.get("command","")=="slack" and _done("slack") and proof_attached():
		return game.equipment.get_equipment("service_crane").ride.manual_control_entries("ride_release")
	if objective.get("command","")==_next() and _next() in trial.FLOOR and trial.hoist!=null:
		var why: String = trial.floor_error(_next())
		if not why.is_empty():
			var action := "lower" if why=="Lower the hook" else ("pump" if why=="Raise the hook" else "push")
			return trial.hoist.way_controls([action])
	if objective.get("command","")==_next() and _next() in trial.CRANE:return trial.crane_cues()
	return controls().filter(func(entry):return entry.action==objective.get("command",""))

func capture() -> Dictionary:return {"made":made,"stroke":stroke}
func validate(data: Variant, candidate: AssemblyModel = null, _world: Dictionary = {}) -> Array[String]:
	var bad: Array[String] = ["Invalid shoulder joint state."]
	if not data is Dictionary or data.size()!=2:return bad
	for key in ["made","stroke"]:
		if not typeof(data.get(key)) in [TYPE_INT,TYPE_FLOAT] or not is_finite(data[key]):return bad
	if data.made!=floor(data.made) or data.made<0 or data.made>LABELS.size() or data.stroke<0 or data.stroke>=1:return bad
	if recipe.is_empty():return [] if data.made==0 and data.stroke==0 else bad
	var model: AssemblyModel = game.model if candidate==null else candidate
	if data.stroke>0 and data.made==LABELS.size():return bad
	if (data.made>LABELS.keys().find("glide") or data.made==LABELS.keys().find("glide") and data.stroke>0) :
		var position_index: int = LABELS.keys().find("recover")
		var support: String = "ball_cradle" if data.made>position_index else (trial.HOOK if data.made==position_index and data.stroke>0 else "ball_bowl")
		if (data.made<=position_index or not side.is_empty()) and model.assemblies.socket_ball.location!="support:"+support:return bad
	if data.made>LABELS.keys().find("lower_first") or data.made==LABELS.keys().find("lower_first") and data.stroke>0:
		for half in [trial.A,trial.B]:
			var rest: String = half+"_bed"
			for i in int(data.made)+int(data.stroke>0):
				var route: Array = trial.ROUTES.get(LABELS.keys()[i],[])
				if not route.is_empty() and route[0]==half:rest = route[2] if i<data.made else trial.HOOK
			var actual: String = model.assemblies[half].location
			if data.made<LABELS.size():
				var key: String = LABELS.keys()[int(data.made)]
				if key in trial.CRANE and trial.selected(key)==half and actual in ["support:crane_rigging","support:"+half+"_rim"]:continue
			if actual!="support:"+rest:return bad
	for i in int(data.made)+int(data.stroke>0):
		var key: String = LABELS.keys()[i]
		if not _on(recipe.trials[key],model):return bad
		if i<data.made and recipe.runs.has(key) and not _on(recipe.runs[key],model):return bad
	return []

func apply(data: Dictionary) -> void:
	pulse = 0.0
	connected = not recipe.is_empty() and _on([LEAD],game.model)
	gesture.clear()
	pressing = false
	made = int(data.made)
	stroke = data.stroke
	_show()

# Four 8 mm gaps on the 345 mm spherical seat. Stop at the tab ring.
# The open bleed port is .434 m from the centre of the ball.
func _grease(progress: float) -> void:
	if fill==progress:return
	fill = progress
	if film==null:
		if fill==0:return
		film = MeshInstance3D.new()
		var oil := StandardMaterial3D.new()
		oil.albedo_color = Color("db9227")
		oil.roughness = .13
		oil.cull_mode = BaseMaterial3D.CULL_DISABLED
		film.material_override = oil
		add_child(film)
	film.visible = fill>0
	if not film.visible:return
	var centre := Vector3(.7625 if side.is_empty() else -.7625,0,0)
	film.global_transform = body.global_transform*Transform3D(Basis(Vector3.BACK,deg_to_rad(15 if side.is_empty() else -15)),centre)
	var mesh := ImmediateMesh.new()
	film.mesh = mesh
	for i in 4:
		var radial := Vector3.RIGHT.rotated(Vector3.UP,i*PI/2)
		var across := radial.cross(Vector3.UP)*.0038
		mesh.surface_begin(Mesh.PRIMITIVE_TRIANGLE_STRIP)
		for j in 25:
			var angle := lerpf(.22,1.54,minf(1,progress/.93)*j/24)
			var point := .344*(Vector3.UP*cos(angle)+radial*sin(angle))
			mesh.surface_set_normal(-point.normalized())
			mesh.surface_add_vertex(point-across)
			mesh.surface_add_vertex(point+across)
		mesh.surface_end()
	if progress>.93:
		var bead := SphereMesh.new()
		bead.radius = .007*(progress-.93)/.07
		bead.height = 2*bead.radius
		var drop := Vector3(.403,.172,0)
		mesh.surface_begin(Mesh.PRIMITIVE_TRIANGLES)
		for v in bead.get_faces():
			mesh.surface_set_normal(v.normalized())
			mesh.surface_add_vertex(drop+v)
		mesh.surface_end()

var trial_target: Node3D

func manual_offers(objective: Dictionary, owner: String) -> Array[Dictionary]:
	var result: Array[Dictionary] = []
	if owner!=ID or not _done("glide") or objective.get("command","")!=_next():return result
	var load_id: String = trial.selected(_next())
	if not load_id.is_empty():
		var load: Node3D = game.runtime.node(load_id)
		result.append(control_entry(load,"load","",.08,{"point":load.global_position}))
	return result

func refresh_ghost() -> void:
	if recipe.is_empty() or not _done("glide"):return
	var guide = game.get("manual_control_guidance")
	var key := _next()
	if guide==null or guide.machine!=self or guide.objective.get("command","")!=key or key in WHEEL or key in trial.CRANE or key.is_empty():
		clear_arrows()
		if trial_target!=null:trial_target.clear()
		return
	var entries := controls()
	if entries.is_empty():return
	if key in trial.FLOOR:clear_arrows()
	else:show_arrows(entries[0].point,trial.direction(key),key=="collar",false)
	if trial.destination(key).is_empty():
		if trial_target!=null:trial_target.clear()
		return
	if trial_target==null:
		trial_target = preload("res://scripts/rig_target.gd").new(game.runtime)
		add_child(trial_target)
	trial_target.show_target(trial.selected(key),trial.target_pose(key))
	var seated: bool = key in trial.FLOOR and trial.attached() and trial.floor_error(key).is_empty()
	trial_target.material.set_shader_parameter("glow_color",Color("79ef94") if seated else Color("edc378"))

# The first tenth of the pickup stroke takes the weight with all three
# eyes engaged. The crane transfers ownership only after this contact.
func source_error(_uid: String = "") -> String:
	return "" if _done("collar") else "Lock the plug collar"

func source_contact(value: float, _uid: String = "") -> String:
	screws.position = Vector3.FORWARD*.32*value
	moving_solids[screws].transform = fixed.global_transform.affine_inverse()*screws.global_transform
	return ""
