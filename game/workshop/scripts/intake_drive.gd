extends WorkshopEquipment
## One cartridge at a time on the long hold. Pivots in root-rail coordinates
## from intake.py, reflected across the chest on the second pass.
const IDS = ["intake_right","intake_left"]
const BENCH = "bench_2_span"
const ROTOR = ["CH-874","CH-876","CH-878-A","CH-878-B","CH-878-C","CH-759","R-20","H-08030"]
var recipes := {}
var made := {}
var stroke := 0.0
var active := ""
var powered := false
var phase := 0.0
var coast := 0.0

func setup(workshop: Node) -> void:
	game = workshop
	equipment_id = "intake_drive"
	for id in IDS:
		if not game.model.assemblies.has(id):continue
		var recipe: Dictionary = game.runtime.definition(id).intake
		recipes[id] = recipe
		var at := Transform3D(Basis.from_euler(AssemblyRuntime.vec(recipe.rest.rotation_degrees)*PI/180),AssemblyRuntime.vec(recipe.rest.position))
		_stand(at.origin,float(recipe.sign))
		resting_place(id+"_rack",id,at,Vector3(1.0,1.4,1.0),_rack_error)
		var index := 0
		for sid in game.model.assemblies[id].slots:
			game.runtime.mounted_poses[id+"."+sid] = _pose.bind(id,sid,index)
			if sid.begins_with("CH-858"):index += 1

## The half of the low waiting stand under one intake: two rails on four feet (chest_intake.py BED).
func _stand(at: Vector3, side_x: float) -> void:
	var steel: Material = game.material(Color("495766"),.48)
	var pad: Material = game.material(Color("c28a35"),.52)
	var middle := Vector3(at.x+.075*side_x,0,at.z+.31)
	for side in [-1,1]:
		var rail := middle+Vector3(0,.20,.30*side)
		game.primitives.box(self,rail,Vector3(.95,.08,.09),steel)
		game.primitives.box(self,rail+Vector3.UP*.045,Vector3(.74,.01,.09),pad)
		for end in [-1,1]:game.primitives.box(self,rail+Vector3(.36*end,-.12,0),Vector3(.08,.16,.08),steel)
	for end in [-1,1]:game.primitives.box(self,middle+Vector3(.36*end,.19,0),Vector3(.06,.06,.6),steel)
	var body := StaticBody3D.new()
	body.set_meta("player_name","Intake stand")
	var solid := CollisionShape3D.new()
	var box := BoxShape3D.new()
	box.size = Vector3(.95,.24,.69)  # a centimetre under the pads: the intake must lift off them
	solid.shape = box
	body.add_child(solid)
	body.position = middle+Vector3.UP*.12
	add_child(body)

func _rack_error(_id: String) -> String:return "Use the bench"

func _next(id: String) -> String:
	for key in recipes[id].trials:
		if not made.has(key):return key
	return ""

func _ready_for(id: String, key: String) -> bool:
	if key.is_empty() or game.model.assemblies[id].location!="station:"+BENCH:return false
	for sid in recipes[id].trials[key].requires:
		if game.model.assemblies[id].slots[sid]=="":return false
	return true

func _pose(id: String, sid: String, index: int) -> Transform3D:
	var pose: Transform3D = game.runtime.local_slot_pose(id,sid,false)
	if not powered and (active.is_empty() or not recipes[id].trials.has(active)):return pose
	var trial: Dictionary = {"motion":"vanes","target":""} if powered else recipes[id].trials[active]
	var family := sid.get_slice("__",0)
	var s := float(recipes[id].sign)
	var centre := Vector3(.09*s,.6084,0)
	if (powered or trial.motion=="spin") and family in ROTOR:
		var turn := Basis(Vector3.BACK,TAU*(phase*5 if powered else stroke+12*coast*(2-coast)))
		return Transform3D(turn,centre-turn*centre)*pose
	if trial.motion=="vanes":
		var axis := Vector3(.146011*s,.989076,-.020252).normalized()
		var angle := deg_to_rad(35)*sin(TAU*(phase if powered else stroke))*s
		var turn := Basis(axis,angle)
		if family in ["CH-857","CH-858"]:
			var pivot := Vector3(.006082*s,.04938,.043588)+Vector3(.969697*s,-.139037,.200891)*(.12*(index-1))
			if index==3:pivot = Vector3(-.121152*s,.069815,.124328)
			return Transform3D(turn,pivot-turn*pivot)*pose
		if family in ["CH-864-R","CH-864-L","CH-879-F","P-02016"]:
			var arm := Vector3(-.195881*s,.048970,.979404)*.08
			return pose.translated(turn*arm-arm)
	# The mesh, paper and wire ride the drawer along the inclined runs.
	if trial.motion=="drawer" and family in ["CH-873-R","CH-873-L","CH-879-G","CH-879-H","CH-879-J"]:
		return pose.translated(Vector3(.138739*s,.939815,0)*(1-stroke))
	if sid!=trial.target:return pose
	match trial.motion:
		"slide":pose.origin.x += .035*s*(1-stroke)
		"press","tap":pose.origin.z += .018*(1-stroke)
		"guard":
			var turn := Basis(Vector3.BACK,PI/2*(1-stroke))
			return Transform3D(turn,centre-turn*centre)*pose
		"turn","long","wrench":pose.basis = Basis(Vector3.BACK,TAU*(1-stroke))*pose.basis
	return pose

func _show(id: String) -> void:
	for mesh in game.runtime.node(id).get_children():
		var sid := str(mesh.get_meta("slot_id",""))
		if mesh is MeshInstance3D and not sid.is_empty():
			mesh.transform = game.runtime.local_slot_pose(id,sid)

func controls() -> Array[Dictionary]:
	var result: Array[Dictionary] = []
	if coast>0:return result
	for id in recipes:
		var key := _next(id)
		if not _ready_for(id,key):continue
		var trial: Dictionary = recipes[id].trials[key]
		for mesh in game.runtime.node(id).get_children():
			if not mesh is MeshInstance3D or mesh.get_meta("slot_id","")!=trial.target:continue
			var point: Vector3 = game.components.slot_point(id,trial.target)
			# Grip the rim, away from the next fastener on the same axis.
			if trial.motion in ["slide","tap","wrench","long","turn","guard","store"]:
				point += game.runtime.node(id).global_basis.y*.025
			if trial.motion=="vanes":
				point = game.runtime.node(id).to_global(Vector3(.07*recipes[id].sign,.47,.31))
			var extra := {"point":point,"on_build":id,"on_work":true,"allowed":[game.assembly_node(id)],"outline":true}
			if trial.motion=="store":extra.verb = trial.verb
			else:extra.merge({"input":"drag","drag_verb":trial.verb})
			result.append(control_entry(mesh,key,game.runtime.definition(id).slots[trial.target].label,.055,extra))
	return result

func refresh_ghost() -> void:
	var guide = game.get("manual_control_guidance")
	if guide!=null and guide.machine==self:
		for entry in manual_control_entries(guide.objective):
			var mode: String = recipes[entry.on_build].trials[entry.action].motion
			if mode=="store":break
			var way := Vector2.DOWN if mode in ["press","tap"] else Vector2.RIGHT
			if mode=="vanes" and stroke>=.5:way = Vector2.LEFT
			show_arrows(entry.point,way,mode in ["spin","guard","turn","wrench","long"],false)
			return
	clear_arrows()

func action_error(action: String) -> String:
	for id in recipes:
		if _next(id)==action and _ready_for(id,action) and coast==0:return ""
	return "Finish the intake"

func request(action: String) -> String:
	var error := action_error(action)
	if not error.is_empty():return error
	for id in recipes:
		if _next(id)==action and recipes[id].trials[action].motion=="store":work(id,action)
	return ""

func drag(action: String, motion: Vector2, reset := false) -> void:
	if reset or not action_error(action).is_empty():return
	for id in recipes:
		if _next(id)!=action:continue
		active = action
		var mode: String = recipes[id].trials[action].motion
		match mode:
			"press","tap":stroke += absf(motion.y)/(32 if mode=="tap" else 75)
			"slide","drawer":stroke += absf(motion.x)/(160 if mode=="drawer" else 80)
			"vanes":
				if stroke<.5:stroke = minf(.5,stroke+maxf(0,motion.x)/200)
				else:stroke += maxf(0,-motion.x)/200
			_:stroke += motion.length()/(180 if mode=="long" else 120)
		if stroke>=1:
			if mode=="spin":
				stroke = 1
				coast = .00001
			else:work(id,action)
		_show(id)

func physics(delta: float) -> void:
	if powered or phase!=0:
		phase = fmod(phase+delta*.7,1.0) if powered else 0.0
		for id in recipes:_show(id)
		return
	if coast==0 or game.paused:return
	coast = minf(1,coast+delta/10)
	for id in recipes:
		if recipes[id].trials.has(active):
			if coast>=1:work(id,active)
			_show(id)

# Drag and coast refresh their own poses after advancing. Supplied progress
# installs the meshes at rest, so it needs no pass over the fitted pieces.
func work(id: String, key: String) -> void:
	if key!=_next(id) or not _ready_for(id,key):return
	if recipes[id].trials[key].motion=="store":
		var error: String = game.model.move_assembly(id,"station:"+id+"_rack")
		if not error.is_empty():return
		game.suspend_build(id,id+"_rack")
	made[key] = true
	active = ""
	stroke = 0
	coast = 0

func busy_reason(subject: String) -> String:
	var id := subject.trim_prefix("build:")
	if not recipes.has(id) or game.model.bare_piece(id):return ""
	return "Use the crane" if _next(id).is_empty() else "Finish the intake"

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
func capture() -> Dictionary:return {"made":made.duplicate(),"active":active,"stroke":stroke,"coast":coast}
func validate(data: Variant, candidate: AssemblyModel = null, _world: Dictionary = {}) -> Array[String]:
	var bad: Array[String] = ["Invalid intake state."]
	if not data is Dictionary or not data.get("made") is Dictionary or not data.get("active") is String:return bad
	for k in ["stroke","coast"]:
		if not typeof(data.get(k)) in [TYPE_INT,TYPE_FLOAT] or not is_finite(data[k]) or data[k]<0 or data[k]>1:return bad
	var model: AssemblyModel = game.model if candidate==null else candidate
	var count := 0
	for id in recipes:
		var pending := false
		for key in recipes[id].trials:
			if data.made.has(key) or key==data.active:
				if pending:return bad
				for sid in recipes[id].trials[key].requires:
					if model.assemblies[id].slots[sid]=="":return bad
				count += 1
			if not data.made.has(key):pending = true
	if count!=data.made.size()+int(data.active!=""):return bad
	if data.active=="" and (data.stroke>0 or data.coast>0):return bad
	if data.coast>0 and (not data.active.ends_with("try-fan") or data.stroke!=1):return bad
	return []

func apply(data: Dictionary) -> void:
	made = data.made.duplicate()
	active = data.active
	stroke = data.stroke
	coast = data.coast
	for id in recipes:_show(id)
