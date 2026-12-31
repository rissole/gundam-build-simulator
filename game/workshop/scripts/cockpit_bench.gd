extends WorkshopEquipment
## Tests on the cockpit workbenches. Fittings and approach points come from
## chest_cockpit.py. Coordinates here are relative to the first part of each tray.
const DOOR = "pilot_door"
const GAS = "door_springs"
const ROCK = ["push","click","heavy","pull","forward"]
const SPRING_BACK = ["push","click","heavy","pull","forward","trigger","throw","outside","stretch","latch"]
const ROUND = ["tight","loose","screw","throw","outside","latch","flip"]
const PIVOT = Vector3(0,.0105,0)
# Door.py measures 558.1 mm between eyes closed and 494 mm level.
const GAS_STROKE = .064107
const LEVER = Vector3(.48,-.6195,0)
const Screen = preload("res://scripts/cockpit_display.gd")
var recipes := {}
var made := {}
var active := ""
var travel := 0.0
var demand := 0.0
var released := false
var returning := false
var lamps := {}
var pinions := {}
var door_rack: Node3D
var fittings: Node3D
var jaws: Node3D
var mat: MeshInstance3D

func setup(workshop: Node) -> void:
	game = workshop
	equipment_id = "cockpit_bench"
	for id in game.model.assemblies:
		var spec: Dictionary = game.runtime.definition(id)
		if not spec.has("cockpit"):continue
		recipes[id] = spec.cockpit
		for sid in spec.slots:
			game.runtime.mounted_poses[id+"."+sid] = _pose.bind(id,sid)
		resting_place(id+"_rack",id,_rack(id),Vector3(1.6,1.6,1.6),_rack_error)
	if recipes.is_empty():return
	# The door stands on edge at the free end of Workbench 4.
	var steel: Material = game.material(Color("32434b"))
	door_rack = Node3D.new()
	add_child(door_rack)
	game.box(door_rack,Vector3(22.635,.05,1.75),Vector3(.46,.1,1.06),steel,true)
	for end in [-1,1]:
		var foot := Vector3(22.635,.05,1.75+.48*end)
		for side in [-1,1]:
			game.box(door_rack,foot+Vector3(.06*side,.14,0),Vector3(.035,.22,.09),steel,true)
	# Rubber rests at both ends of each tongue keep the two test leads free.
	for i in 5:
		var x := -.024-.103*i
		var height := .245 if i<2 else .031
		for end in [-1,1]:
			var z: float = -10.65+end*(.32 if i==4 else .49)
			game.box(self,Vector3(x,1.15+height/2,z),Vector3(.085,height,.06),steel)
			for side in [-1,1]:
				game.box(self,Vector3(x+.044*side,1.18+height,z),Vector3(.008,.06,.06),steel)
	fittings = Node3D.new()
	add_child(fittings)
	Screen.bottle(fittings,game)
	var rubber: Material = game.material(Color("222c2f"))
	mat = game.box(self,Vector3(19.3,.859,4.4),Vector3(1.3,.014,.7),rubber)
	jaws = Node3D.new()
	game.stations.bench_3_span.add_child(jaws)
	jaws.transform = game.station_hold(GAS)
	for x in [0.0,-.76]:
		game.box(jaws,Vector3(x,-.11,-.044),Vector3(.114,.075,.035),steel)
		for side in [-1,1]:
			game.box(jaws,Vector3(x+.033*side,-.11,-.004),Vector3(.03,.064,.05),rubber)
	game.model.changed.connect(_tools)
	_tools()

func _tools() -> void:
	fittings.visible = game.model.assemblies[GAS].location=="station:bench_3_span"
	jaws.visible = fittings.visible
	mat.visible = recipes.keys().any(func(id):return id.begins_with("screen_") and game.model.assemblies[id].location=="station:bench_2_span")

func _rack(id: String) -> Transform3D:
	# Two stick trays flank the pedals. Five screens stand edge-on above.
	if id==DOOR:return Transform3D(Basis(Vector3.UP,PI/2),Vector3(22.635,.8185,2.23))
	if id==GAS:return Transform3D(Basis(Vector3.UP,PI/2),Vector3(-.526,1.483,-11.03))
	var i := int(recipes[id].unit)
	if id.begins_with("stick_"):
		return Transform3D(Basis.IDENTITY,Vector3(-.14,.436,-10.65+(.54 if i==1 else -.54)))
	return Transform3D(Basis.IDENTITY,Vector3(-.024-.103*(i-1),1.956 if i<=2 else 1.806 if i==5 else 1.716,-10.65))

func _rack_error(_id: String) -> String:return "Use the bench"

func _next(id: String) -> String:
	for key in recipes[id].trials:
		if not made.has(key):return key
	return ""

func _ready_for(id: String, key: String) -> bool:
	if key.is_empty() or game.model.assemblies[id].location!="station:"+game.runtime.definition(id).only_station:return false
	for sid in recipes[id].trials[key].requires:
		if game.model.assemblies[id].slots[sid]=="":return false
	return true

func _rotate(pose: Transform3D, pivot: Vector3, axis: Vector3, angle: float) -> Transform3D:
	var turn := Basis(axis,angle)
	return Transform3D(turn,pivot-turn*pivot)*pose

func _stick(id: String, sid: String, pose: Transform3D, motion: String, t: float) -> Transform3D:
	var part := sid.get_slice("__",0)
	var rows: Dictionary = recipes[id].rows
	var drive_pin: String = rows.get("yoke",rows.arms)[-1]
	var clamp_screw: String = rows.get("sector",rows.sensor)[-1]
	if part=="CH-769":
		var tight := 1.0 if made.has(id+"_drag_tight") and not made.has(id+"_drag_loose") else 0.0
		if motion=="tight":tight = t
		if motion=="loose":tight = 1-t
		pose.origin.x += .002*tight
		pose.basis = Basis(Vector3.RIGHT,PI*1.5*tight)*pose.basis
	if motion=="trigger" and part=="CH-775":
		return _rotate(pose,Vector3(0,.3765,-.183),Vector3.RIGHT,-deg_to_rad(7)*t)
	if not motion in ROCK and motion!="stretch":return pose
	var angle := deg_to_rad(5 if motion=="stretch" else 15.2)*t
	if motion=="pull":angle = -angle
	if part=="CH-756":
		# Each arm rests against the fixed pin until the other pin takes it.
		if pose.origin.z*angle>0:return pose
	elif part=="CH-757":
		var reach := .086*sin(angle)
		pose.origin.z -= reach/2
		pose.basis = Basis.from_scale(Vector3(1,1,1+absf(reach)/.070))*pose.basis
		return pose
	elif part=="CH-763":
		pose.origin.x -= .002*minf(1,t*10)
		return pose
	elif not (part in ["CH-754","R-20","CH-759","CH-758","CH-767","CH-768","CH-769","CH-770","CH-773","D-08050"] or sid in [drive_pin,clamp_screw]):
		return pose
	return _rotate(pose,PIVOT,Vector3.RIGHT,angle)

func _door(sid: String, pose: Transform3D, t: float) -> Transform3D:
	var part := sid.get_slice("__",0)
	var rows: Dictionary = recipes[DOOR].rows
	var side := signf(pose.origin.x-.48)
	if part in ["CH-613","CH-614","CH-615","R-16","CH-620","H-08012"]:
		return _rotate(pose,LEVER,Vector3.BACK,-PI*.5*t)
	if part=="CH-610":
		pose.origin.x -= side*.02*t
		pose.basis = Basis.from_scale(Vector3(1-.04*t/.105,1,1))*pose.basis
	elif part in ["CH-609","CH-611","CH-616","CH-618","CH-619","N-08","CH-640","P-02012"] or (sid in rows.bolts and part=="D-06030"):
		pose.origin.x -= side*.04*t
	return pose

func _pose(id: String, sid: String) -> Transform3D:
	var pose: Transform3D = game.runtime.local_slot_pose(id,sid,false)
	var trial: Dictionary = recipes[id].trials.get(active,{})
	var mode: String = trial.get("motion","")
	var rows: Dictionary = recipes[id].rows
	if game.model.assemblies[id].parent=="cockpit_frame":
		var work = game.equipment.get_equipment("cockpit_work")
		if id.begins_with("screen_"):
			if sid.begins_with("CH-655") or sid.begins_with("CH-656"):
				var key := sid.replace("CH-656","CH-655")
				pose.basis = Basis(Vector3.RIGHT,PI*.5*work._progress("catch:"+key))*pose.basis
			if sid.begins_with("CH-675"):pose.origin.y -= .04*(1-work._progress("feed_"+id.right(1)))
			return pose
		if id==DOOR:
			return _door(sid,pose,smoothstep(0,.055,work._opening()))
		if id==GAS:
			if sid in rows.piston or sid.begins_with("CH-637"):return pose
			var root: Transform3D = game.runtime.local_slot_pose("cockpit_frame",GAS,false)
			return (work._spring(true)*root).affine_inverse()*work._spring(false)*root*pose
	if id==GAS and (sid in rows.piston or sid.begins_with("CH-637")):
		var gas := "gas1" if pose.origin.x>-.38 else "gas2"
		var amount := travel if mode==gas else 1.0 if made.has("door_springs_charge_"+gas) else 0.0
		pose.origin -= Vector3(0,1,.019713).normalized()*GAS_STROKE*amount
	if id.begins_with("stick_"):
		if game.model.assemblies[id].parent=="cockpit_frame":
			var lever: float = game.equipment.get_equipment("cockpit_work").ride.lever
			# The second wall plate faces the other way. The grip still
			# moves towards the pilot on both sides.
			var angle := deg_to_rad(15.2)*lever*(1 if id=="stick_1" else -1)
			if sid in rows.trigger or sid in rows.grip or sid in rows.tube:
				return _rotate(pose,PIVOT,Vector3.RIGHT,angle)
			return _stick(id,sid,pose,"forward" if angle>0 else "pull",absf(lever))
		pose = _stick(id,sid,pose,mode,travel)
	if id==DOOR and mode in ["throw","outside"]:return _door(sid,pose,travel)
	if mode=="latch" and (sid==trial.target or sid==rows.latch[4]):
		return _rotate(pose,Vector3(0,-.0055,.375),Vector3.RIGHT,PI*.5*travel)
	if trial.get("target")!=sid:return pose
	match mode:
		"screw":
			pose.basis = pose.basis*Basis(Vector3.UP,TAU*travel)
			pose.origin += pose.basis.y*.012*(1-travel)
		"bearing","snap":pose.origin.x -= .025*(1-travel)
		"pin","seal":pose.origin.z += .025*(1-travel)
		"join":pose.origin.x += .05*(1-travel)
	return pose

func _show(id: String) -> void:
	for mesh in game.runtime.node(id).get_children():
		var sid := str(mesh.get_meta("slot_id",""))
		if mesh is MeshInstance3D and not sid.is_empty():
			mesh.transform = game.runtime.local_slot_pose(id,sid)
			if sid.begins_with("CH-771") and id.begins_with("stick_"):
				if not pinions.has(id):pinions[id] = Screen.pinion(mesh)
				if pinions[id]==null:continue
				var gear: ShaderMaterial = pinions[id]
				var mode: String = recipes[id].trials.get(active,{}).get("motion","")
				gear.set_shader_parameter("turn",(1 if mode=="pull" else -1)*deg_to_rad(15.2)*travel*5.75 if mode in ROCK else 0.0)


func controls() -> Array[Dictionary]:
	var result: Array[Dictionary] = []
	if returning:return result
	for id in recipes:
		var key := _next(id)
		if not _ready_for(id,key) or (active!="" and active!=key):continue
		var trial: Dictionary = recipes[id].trials[key]
		for mesh in game.runtime.node(id).get_children():
			if not mesh is MeshInstance3D or mesh.get_meta("slot_id","")!=trial.target:continue
			var point: Vector3 = mesh.global_position
			if trial.motion in ["light","seal"]:point = game.components.slot_point(id,trial.target)
			if trial.motion in ["click","heavy","push"]:point += game.runtime.node(id).global_basis.y*.075
			if trial.motion in ["pull","forward"]:point += mesh.global_basis.y*.103-mesh.global_basis.z*.085
			var extra := {"point":point,"on_build":id,"on_work":true,"allowed":[game.assembly_node(id)],"outline":true}
			if trial.motion in ["light","gas1","gas2","store"]:extra.verb = trial.verb
			else:extra.merge({"input":"drag","drag_verb":trial.verb})
			result.append(control_entry(mesh,key,game.runtime.definition(id).slots[trial.target].label,.05,extra))
	return result

func _way(mode: String) -> Vector2:
	if mode in ["pull","loose"]:return Vector2.LEFT
	if mode in ["pin","snap","bearing","trigger","seal"]:return Vector2.DOWN
	return Vector2.RIGHT

func refresh_ghost() -> void:
	var guide = game.get("manual_control_guidance")
	if guide!=null and guide.machine==self:
		for entry in manual_control_entries(guide.objective):
			var mode: String = recipes[entry.on_build].trials[entry.action].motion
			if mode in ["store","light","gas1","gas2"]:break
			show_arrows(entry.point,_way(mode),mode in ROUND,travel>=1)
			return
	clear_arrows()

func action_error(action: String) -> String:
	if game.hands.occupied():return Refusal.HANDS_FULL
	for id in recipes:
		if _next(id)==action and _ready_for(id,action) and not returning and active in ["",action]:return ""
	return "Finish the test"

func request(action: String) -> String:
	var error := action_error(action)
	if not error.is_empty():return error
	for id in recipes:
		if _next(id)!=action:continue
		var mode: String = recipes[id].trials[action].motion
		if mode=="store":work(id,action)
		elif mode in ["light","gas1","gas2"]:
			active = action
			demand = 1
			released = true
	return ""

func drag(action: String, motion: Vector2, reset := false) -> void:
	if reset or not action_error(action).is_empty():return
	for id in recipes:
		if _next(id)!=action:continue
		active = action
		var mode: String = recipes[id].trials[action].motion
		demand = clampf(demand+motion.dot(_way(mode))/(210 if mode=="heavy" else 115),0,1)

func physics(delta: float) -> void:
	if active=="" or game.paused:return
	for id in recipes:
		if not recipes[id].trials.has(active):continue
		var mode: String = recipes[id].trials[active].motion
		var held: Dictionary = game.desktop_input.dragged()
		if held.get("controller")!=self or held.get("action")!=active:released = true
		var speed := 5.0
		match mode:
			"heavy":speed = .95
			"light":speed = .56
			"gas1","gas2","flip":speed = 1.5
			"pull","forward":speed = 2.0 if travel>.85 and not returning else 5.0
			"throw","outside":speed = 8.0 if returning else 3.0
		travel = move_toward(travel,demand,delta*speed)
		if returning and mode in ROCK and mode!="push" and travel<.09:travel = 0
		if mode=="flip":game.equipment.get_equipment("work_stands").set_pose("bench_2_span",Basis(Vector3.RIGHT,PI*travel))
		if mode=="light":_light(id,travel)
		if mode in ["gas1","gas2"]:Screen.connect_hose(fittings,game.runtime.node(id),recipes[id].trials[active].target)
		_show(id)
		if released and travel==demand:
			if returning:work(id,active)
			elif travel<1:
				active = ""
				travel = 0
				_reset_stroke()
				if mode=="flip":game.equipment.get_equipment("work_stands").set_pose("bench_2_span",Basis.IDENTITY)
				_show(id)
			elif mode in SPRING_BACK:
				returning = true
				demand = 0
			else:work(id,active)
		return

func _light(id: String, amount: float) -> void:
	if not lamps.has(id):lamps[id] = Screen.new()
	lamps[id].illuminate(game.runtime.node(id),id=="screen_main",amount)

func _reset_stroke() -> void:
	travel = 0
	demand = 0
	released = false
	returning = false
	active = ""

func work(id: String, key: String) -> void:
	if key!=_next(id) or not _ready_for(id,key):return
	var mode: String = recipes[id].trials[key].motion
	if mode=="flip":game.equipment.get_equipment("work_stands").set_pose("bench_2_span",Basis(Vector3.RIGHT,PI))
	if mode=="light":_light(id,1)
	if mode in ["gas1","gas2"]:fittings.get_node("Hose").hide()
	if mode=="store":
		var error: String = game.model.move_assembly(id,"station:"+id+"_rack")
		if not error.is_empty():return
		game.suspend_build(id,id+"_rack")
	made[key] = true
	_reset_stroke()
	_show(id)

func busy_reason(subject: String) -> String:
	var id := subject.trim_prefix("build:")
	if not recipes.has(id) or game.model.bare_piece(id):return ""
	if _next(id)=="":
		if id.begins_with("stick_") or id==GAS or id.begins_with("screen_"):return ""
		return "Use the crane" if id==DOOR else "On the rack"
	return "Finish the test" if _ready_for(id,_next(id)) else "Finish the build"

func placement_error(owner: String, sid: String) -> String:
	if not recipes.has(owner):return ""
	var key: String = recipes[owner].gates.get(sid,"")
	return "" if key=="" or made.has(key) else ask(key,command_label(key))

func manual_commands() -> Array:
	var all := []
	for id in recipes:all.append_array(recipes[id].trials.keys())
	return all

func command_label(action: String, _task: String = "") -> String:
	for id in recipes:
		if recipes[id].trials.has(action):
			var trial: Dictionary = recipes[id].trials[action]
			return trial.verb+" "+game.runtime.definition(id).slots[trial.target].label
	return ""

func manual_effect(_objective: Dictionary) -> Dictionary:return {"unproven":true}
func manual_proves(condition: Dictionary) -> bool:
	var id: String = condition.get("owner","")
	var key: String = condition.get("turned","")
	return recipes.has(id) and recipes[id].trials.has(key) and made.has(key)
func manual_state() -> Dictionary:return made.duplicate()
func manual_control_entries(objective: Dictionary) -> Array[Dictionary]:
	return controls().filter(func(entry):return entry.action==objective.get("command",""))
func capture() -> Dictionary:return {"made":made.duplicate()}

func validate(data: Variant, candidate: AssemblyModel = null, _world: Dictionary = {}) -> Array[String]:
	var bad: Array[String] = ["Invalid cockpit test."]
	if not data is Dictionary or not data.get("made") is Dictionary:return bad
	var model: AssemblyModel = game.model if candidate==null else candidate
	var count := 0
	for id in recipes:
		var pending := false
		for key in recipes[id].trials:
			if not data.made.has(key):
				pending = true
				continue
			if pending or data.made[key]!=true:return bad
			for sid in recipes[id].trials[key].requires:
				if model.assemblies[id].slots[sid]=="":return bad
			count += 1
		var tray: Dictionary = model.assemblies[id]
		var racked: bool = tray.location=="station:"+id+"_rack"
		var installed: bool = tray.parent=="cockpit_frame" and tray.parent_slot==id
		var travelling: bool = tray.location=="support:crane_rigging" if id==DOOR else tray.location in ["loose","held"]
		if pending:
			if racked or installed or tray.location=="support:crane_rigging":return bad
		elif not (racked or installed or travelling):return bad
	if count!=data.made.size():return bad
	return []

func apply(data: Dictionary) -> void:
	made = data.made.duplicate()
	_reset_stroke()
	for id in recipes:
		_show(id)
		if id.begins_with("screen_") and made.has(id+"_test_light"):_light(id,1)
	if fittings!=null:_tools()
