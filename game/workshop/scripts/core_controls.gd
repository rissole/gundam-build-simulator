extends WorkshopEquipment
## Each hand operation belongs to one build and the part under the hand.
const Core = preload("res://scripts/core_parts.gd")
const Kit = preload("res://scripts/rig_controls.gd")
const DOOR = "core_door"
const SHELL = "power_core"
const HEART = "core_heart"
const START = "core_heart:start.PC-435__001"
const HOME = "power_core:lean.heart"
const CLOSED = "power_core:shove.door"
const UNLOCK = "power_core:unlock.door"
const OPEN = "power_core:open.door"
const LOCKED = "power_core:lock.door"
const LABELS = {"unlock":"Lift the lever","open":"Swing the door","flick":"Flick the hook","push":"Push the arc tube","glass":"Slide the glass","start":"Turn the cartridge",
	"lean":"Lean","shove":"Swing the door","lock":"Throw the lever","spin":"Tighten","turn":"Turn","slide":"Slide","tap":"Tap","press":"Press","trace":"Seat the seal",
	"pinch":"Pinch","squeeze":"Squeeze","bend":"Bend the tab","hang":"Push the door","throw":"Haul the lever","raise":"Lift the lever"}
var lean = Kit.WORK.lean.new()
var glow := 0.0
var lamps: Array[OmniLight3D] = []
var lever = Kit.WORK.haul.new()
var door = Kit.WORK.shove.new()
var made := {}
var partial := {}
var articulated := {}
var active := ""
var hanging := .12
var pending := false

func setup(workshop: Node) -> void:
	game = workshop
	equipment_id = "core_controls"
	if not game.model.assemblies.has(DOOR):return
	game.runtime.mounted_poses["power_core.lid"] = _lid_pose
	game.runtime.mounted_poses["power_core.heart"] = _heart_pose
	for z in [-.60,.045]:
		var lamp := OmniLight3D.new()
		lamp.light_color = Color("ff9e28")
		lamp.omni_range = .75
		lamp.position.z = z
		lamp.light_energy = 0
		add_child(lamp)
		lamps.append(lamp)
	game.runtime.mounted_poses["power_core.door"] = _door_pose
	for id in game.model.assemblies:
		if id != DOOR and not id.begins_with("core_latch_"):continue
		for sid in game.runtime.definition(id).slots:
			if id == DOOR and sid not in ["shaft","lever"] and sid not in Core.data().motions.lever.sources:continue
			if id != DOOR and sid not in ["PC-522__001","PC-523__001","PC-D12X25__015","tail"]:continue
			game.runtime.mounted_poses[id+"."+sid] = _lever_pose.bind(id,sid)
			articulated.get_or_add(id,[]).append(sid)
	game.model.changed.connect(_queue)
	_queue()

func _queue() -> void:
	if pending or not is_inside_tree():return
	pending = true
	_draw.call_deferred()

func _lid_pose() -> Transform3D:
	var seat: Transform3D = game.runtime.local_slot_pose(SHELL,"lid",false)
	var clamps := game.equipment.get_equipment("core_clamps") as Node
	return seat if clamps.pressed else seat.translated(Vector3.UP*minf(.06,.25*clamps.lift))

func _hook(sid: String, amount: float) -> Transform3D:
	var motion: Dictionary = Core.data().motions.catch_1 if sid in Core.data().motions.catch_1.sources else Core.data().motions.catch_2
	var frame: Transform3D = game.runtime.source_to_local("core_lid")
	var pivot := Vector3(motion.pivot[0],motion.pivot[1],motion.pivot[2])
	var turn := Basis(Vector3.FORWARD,deg_to_rad(motion.travel[1]*amount))
	return frame*Transform3D(turn,pivot-turn*pivot)*frame.affine_inverse()*game.runtime.local_slot_pose("core_lid",sid,false)

func _heart_pose() -> Transform3D:
	return game.runtime.local_slot_pose(SHELL,"heart",false).translated(Vector3.BACK*lean.gap)

## The arc shines only once the pins of the starter cartridge have turned.
## Each lamp travels with the drum. The last one lights the ring and windows.
func _light() -> void:
	var heart: Node3D = game.runtime.node(HEART)
	for lamp in lamps:
		if lamp.get_parent()!=heart:lamp.reparent(heart,false)
		lamp.light_energy = glow*.85
		lamp.visible = glow>0
	for sid in ["PC-413__001","PC-416__001","PC-427__001"]:
		var piece := _part(HEART,sid) as MeshInstance3D
		if not piece:continue
		for i in piece.mesh.get_surface_count():
			var source := piece.mesh.surface_get_material(i) as ShaderMaterial
			if source==null or source.resource_name not in ["K.CoreGlow","K.CoreGlass"]:continue
			var mat := piece.get_surface_override_material(i) as ShaderMaterial
			if not mat:
				mat = source.duplicate()
				piece.set_surface_override_material(i,mat)
			mat.set_shader_parameter("glow",glow*(.6 if source.resource_name=="K.CoreGlow" else .26))

func _door_pose() -> Transform3D:
	var pivot := Vector3(-.42,0,1.12)
	var rotation := Basis(Vector3.DOWN,deg_to_rad(door.angle))
	var swing := Transform3D(rotation,pivot-rotation*pivot+Vector3.BACK*hanging)
	return game.runtime.source_to_local(SHELL)*swing*Core.seat("PC-501__001")

func _lever_pose(id: String, sid: String) -> Transform3D:
	var seat: Transform3D = game.runtime.local_slot_pose(id,sid,false)
	var up: float = 112.5-lever.angle
	if id == DOOR:
		var frame: Transform3D = game.runtime.source_to_local(id)
		return frame*Transform3D(Basis(Vector3.BACK,deg_to_rad(up)),Vector3.ZERO)*frame.affine_inverse()*seat
	var travel := .05*clampf((up-12.5)/100,0,1)
	if sid == "PC-523__001":
		seat.basis = Basis.from_scale(Vector3(1+travel/.056,1,1))*seat.basis
		return seat.translated(Vector3.LEFT*travel*.5)
	return seat.translated(Vector3.LEFT*travel)

func _part(id: String, sid: String) -> Node3D:
	var uid: String = game.model.assemblies[id].slots.get(sid,"")
	if uid.is_empty():return null
	if game.model.assemblies.has(uid):return game.runtime.node(uid)
	for child in game.runtime.node(id).get_children():
		if child is MeshInstance3D and child.get_meta("slot_id","")==sid and not child.is_queued_for_deletion():return child
	return null

func _draw() -> void:
	pending = false
	if not is_instance_valid(game) or not game.is_inside_tree() or not game.runtime.node(DOOR):return
	var guide := game.equipment.get_equipment("core_guide") as Node
	if guide:
		for i in 4:
			var owner: String = guide.QUARTERS[i]
			for sid in ["PC-243__003","PC-H16-CAPTIVE__C003"] if i==0 else ["PC-243__001","PC-H16-CAPTIVE__C001"]:
				var part := _part(owner,sid)
				if part:
					var seat: Transform3D = game.runtime.local_slot_pose(owner,sid,false)
					part.transform = seat if guide.bolts[i] else seat.translated(Vector3.BACK*.02)
	if game.model.assemblies.core_lid.parent==SHELL:
		game.runtime.node("core_lid").transform = _lid_pose()
		for side in ["catch_1","catch_2"]:
			for sid in Core.data().motions[side].sources:
				var hook := _part("core_lid",sid)
				if hook:hook.transform = _hook(sid,0 if game.equipment.get_equipment("core_clamps").pressed else 1)
	if game.model.assemblies[DOOR].parent == SHELL:game.runtime.node(DOOR).transform = _door_pose()
	if game.model.assemblies[HEART].parent==SHELL:
		game.runtime.node(HEART).transform = _heart_pose()
		for sid in Core.data().motions.contact_pin.sources:
			var pin := _part("core_contact",sid)
			if pin:pin.transform = game.runtime.local_slot_pose("core_contact",sid).translated(Vector3.FORWARD*maxf(.006-lean.gap,0))
	_light()
	for id in articulated:
		for sid in articulated[id]:
			var piece := _part(id,sid)
			if piece != null:piece.transform = _lever_pose(id,sid)
	for key in partial:_show_hand(key,partial[key])

func _show_hand(key: String, fraction: float) -> void:
	var id := key.get_slice(":",0)
	var sid := key.get_slice(".",1)
	var piece := _part(id,sid)
	if piece == null:return
	var seat: Transform3D = game.runtime.local_slot_pose(id,sid)
	var left := 1.0-fraction
	match key.get_slice(":",1).get_slice(".",0):
		"push","glass":
			piece.transform = seat.translated(Vector3.FORWARD*left*(.6 if sid=="PC-413__001" else .8))
		"start":
			var twist := PI/2*minf(left*2,1)
			piece.transform = seat.rotated_local(Vector3.FORWARD,twist).translated(Vector3.FORWARD*.137*maxf(0,left*2-1))
		"spin","turn","trace":piece.transform = seat.rotated_local(Vector3.UP,-TAU*left)
		"flick":piece.transform = _hook(sid,sin(PI*fraction))
		"pinch":
			for pin in ["PC-508__001","PC-508__002","PC-510__001","PC-510__002"]:
				var node := _part(id,pin)
				if node:node.transform = game.runtime.local_slot_pose(id,pin).translated(Vector3.BACK*(1 if pin.ends_with("1") else -1)*.008*sin(PI*fraction))
		"hang":
			hanging = .12*left
			# The last few millimetres of the ramps pinch both studs of
			# each barrel until the four pins spring into their bushes.
			for hinge in ["core_hinge_1","core_hinge_2"]:
				_show_hand(hinge+":pinch.PC-510__001",clampf((fraction-.82)/.18,0,1))
		_:piece.transform = seat.translated(Vector3.UP*.022*left)

func manual_commands() -> Array:return LABELS.keys()
func command_label(action: String, _task: String = "") -> String:
	if action=="start" and partial.get(START,0.0)<.5:return "Push the cartridge"
	return LABELS.get(action,"")
func manual_effect(_objective: Dictionary) -> Dictionary:return {"unproven":true}
func manual_state() -> Dictionary:
	var state := {"done":",".join(made.keys()),"started":made.has(START),"locked":made.has(LOCKED),"tested":made.has("core_door:raise.lever")}
	for owner in [DOOR,"core_hinge_block"]:
		var build: Dictionary = game.model.assemblies[owner]
		state[owner+"_bench"] = str(build.location).begins_with("station:") or not build.history.is_empty()
	return state

func manual_proves(condition: Dictionary) -> bool:
	return made.has(str(condition.owner)+":"+str(condition.turned))

func _current() -> String:
	if not is_instance_valid(game.manual_progress):return ""
	var row: Dictionary = game.manual_progress.tracked()
	if row.is_empty():return ""
	var i: int = game.manual_progress.evaluation(row.owner,row.page).get("current",-1)
	var objectives: Array = row.definition.get("objectives",[])
	if i<0 or i>=objectives.size() or objectives[i].get("machine","")!=equipment_id:return ""
	return row.owner+":"+objectives[i].completed_by.turned

func _grip(key: String) -> Node3D:
	var id := key.get_slice(":",0)
	var sid := key.get_slice(".",1)
	if sid=="tail":return _part(game.model.assemblies[id].slots.tail,"PC-525__001")
	if key==HOME:return _part(HEART,"PC-429__001")
	if key in [LOCKED,UNLOCK] or sid == "lever":return _part("core_lever","PC-553__003")
	if sid == "door":return _part("core_grab_block","PC-505__001")
	var part := _part(id,sid)
	if part and not part is MeshInstance3D:
		for child in part.get_children():
			if child is MeshInstance3D and child.visible:return child
	return part

func controls() -> Array[Dictionary]:
	var result: Array[Dictionary] = []
	var key := _current()
	if not key.is_empty() and not made.has(key):_offer(result,key)
	if made.has(LOCKED):_offer(result,UNLOCK)
	elif made.has(CLOSED):_offer(result,OPEN)
	return result

func _offer(result: Array[Dictionary], key: String) -> void:
	var id := key.get_slice(":",0)
	var hand := key.get_slice(":",1).get_slice(".",0)
	var piece := _grip(key) as MeshInstance3D
	if not piece or not piece.mesh:return
	var point := piece.global_transform*piece.mesh.get_aabb().get_center()
	var label := "Heart bar" if hand=="lean" else "Door lever" if hand in ["throw","raise","lock","unlock"] else "Heavy door" if hand in ["hang","shove","open"] else ""
	if label.is_empty():
		var slot: Dictionary = game.model.slot_definition(id,key.get_slice(".",1))
		label = slot.label if slot.has("label") else game.components.title(slot.accepts)
	var extra := {"point":point,"input":"spin","manual_command":hand,"on_build":id,"on_work":true,"verb":command_label(hand),"allow_body_hit":not id.begins_with("core_latch_"),
		"allowed":game.runtime.descendants(id).map(func(owner):return game.runtime.node(owner))}
	if key in [OPEN,CLOSED,UNLOCK,LOCKED] and not game.model.assemblies[SHELL].parent.is_empty():
		# Mounted solids belong to the robot. Resolve the grip against the
		# actual door and shell, including the lever's current rotation.
		piece.set_meta("sight_build",SHELL)
		extra.allowed = [piece]
	if hand=="lean":
		extra.input = "hold"
		extra.stands = true
	piece.set_meta("hold_handler",_hold.bind(key))
	result.append(control_entry(piece,key,label,.075,extra))

func action_error(action: String) -> String:
	if action in [OPEN,UNLOCK]:
		if game.model.assemblies.backpack.parent!="":return "Take off the backpack"
		var crane := game.equipment.get_equipment("service_crane") as Node
		if (crane.uid in [SHELL,"backpack"] and crane.attached_count()>0) or game.model.assemblies[SHELL].location not in ["parent","support:core_saddles"]:return "Unhook the crane"
		if action==OPEN and lever.home:return "Lift the door lever"
		return ""
	if action==CLOSED and lean.index!=3:return "Push the heart home"
	if action==LOCKED and door.angle>0:return "Shut the door"
	return "" if action==_current() else "Check the manual"

func _hold(held: bool, _delta: float, key: String) -> void:
	active = key if held and not made.has(key) else ""

func drag(key: String, motion: Vector2, reset := false) -> void:
	if reset or key!=active or made.has(key):return
	var hand := key.get_slice(":",1).get_slice(".",0)
	if hand in ["shove","open"]:
		door.pull(motion.x)
		game.player_controller.look(motion/3)
		return
	if hand in ["throw","raise","lock","unlock"]:
		var radians := deg_to_rad(float(lever.angle))
		lever.pull(motion.dot(Vector2(cos(radians),sin(radians))))
		game.player_controller.look(motion/3)
		return
	var by := motion.x if hand in ["spin","turn","trace","pinch","squeeze"] else motion.y
	if hand=="hang":by = -motion.y
	if hand in ["push","glass"]:by = motion.x*.32
	if hand=="start":
		by = -motion.y if partial.get(key,0.0)<.5 else motion.x
		if partial.get(key,0.0)<.5:by = minf(by,(.5-partial.get(key,0.0))*85)
	var fraction := clampf(partial.get(key,0.0)+by/(180 if hand in ["spin","trace"] else 85),0,1)
	partial[key] = fraction
	_show_hand(key,fraction)
	if hand=="hang":_draw()
	if fraction>=1:finish(key)

func physics(delta: float) -> void:
	if game.paused:return
	if made.has(START) and glow<1:
		glow = minf(1,glow+delta*1.9)
		_light()
	if active==HOME or lean.snatch>0 or lean.gap!=lean.REST[lean.index]:
		var direction := 0
		if active==HOME:
			direction = int(game.player_controller.movement_pressed(KEY_W))-int(game.player_controller.movement_pressed(KEY_S))
		lean.tick(delta,direction)
		if lean.index==3:finish(HOME)
		_draw()
	if active in [CLOSED,OPEN] or door.speed!=0:
		door.tick(delta,active in [CLOSED,OPEN])
		if door.angle>0 and made.has(CLOSED):
			made.erase(CLOSED)
			game.manual_progress.mark_dirty()
			active = CLOSED
		if door.angle==0 and active!=OPEN:finish(CLOSED)
		_draw()
	var before: float = lever.angle
	lever.tick(delta,active in ["core_door:throw.lever","core_door:raise.lever",LOCKED,UNLOCK])
	if before!=lever.angle:
		_draw()
		if not lever.home and made.has(LOCKED):
			made.erase(LOCKED)
			active = ""
			game.manual_progress.mark_dirty()
		elif lever.home and made.has(CLOSED) and not made.has(LOCKED):finish(LOCKED)
		elif lever.home and not made.has("core_door:throw.lever"):finish("core_door:throw.lever")
		elif not lever.home and made.has("core_door:throw.lever"):finish("core_door:raise.lever")

func finish(key: String) -> void:
	partial.erase(key)
	made[key] = true
	if key=="power_core:hang.door":hanging = 0
	if key==HOME:lean.restore(3)
	if key==CLOSED:
		door.angle = 0
		door.demand = 0
	if key==LOCKED:lever.restore(true)
	if active==key:active = ""
	if game.get("manual_progress")!=null:game.manual_progress.mark_dirty()
	_queue()

func capture() -> Dictionary:
	return {"made":made.duplicate(),"partial":partial.duplicate(),"down":lever.home,"angle":door.angle,"rest":lean.index}

func validate(data: Variant, _candidate: AssemblyModel = null, _world: Dictionary = {}) -> Array[String]:
	var errors: Array[String] = []
	if not data is Dictionary or not data.get("made") is Dictionary or not data.get("partial") is Dictionary or not data.get("down") is bool or not data.get("angle") is float and not data.get("angle") is int or data.angle<0 or data.angle>100:
		errors.append("Invalid door position")
		return errors
	if typeof(data.get("rest",0)) not in [TYPE_INT,TYPE_FLOAT] or not data.get("rest",0) in [0,1,2,3]:
		errors.append("Invalid heart position")
	for key in data.made.keys()+data.partial.keys():
		var owner := str(key).get_slice(":",0)
		if not game.model.assemblies.has(owner) or not game.model.assemblies[owner].slots.has(str(key).get_slice(".",1)) or not LABELS.has(str(key).get_slice(":",1).get_slice(".",0)):
			errors.append("Invalid hand movement")
	for value in data.partial.values():
		if typeof(value) not in [TYPE_INT,TYPE_FLOAT] or value<0 or value>1:errors.append("Invalid hand position")
	return errors

func apply(data: Dictionary) -> void:
	made = data.made.duplicate()
	partial = data.partial.duplicate()
	lever.restore(data.down)
	door.angle = data.angle
	door.speed = 0
	door.demand = 0
	lean.restore(int(data.get("rest",0)))
	glow = 1 if made.has(START) else 0
	hanging = 0 if made.has("power_core:hang.door") else .12
	active = ""
	_queue()
