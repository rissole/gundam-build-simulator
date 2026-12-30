extends WorkshopEquipment
## Stand S. The web lies arm side up. The front-to-back shaft turns
## the fork and its load as one. The plate can also turn on the web.
const Shape = preload("res://scripts/rig_kit_shape.gd")
const Copy = preload("res://scripts/finished_copy.gd")
const ID = "chest_turn"
const MOTOR = "chest_hub_motor"
const CENTER = Vector3(-.975,1.10,6.03)
const UP = Basis(Vector3.UP,Vector3.RIGHT,Vector3.FORWARD)
const WHEEL = ["teeth_up","race_up","carrier_up","hub_up"]
const LABELS = {"clamp":"Close the fork clamps","inner":"Tighten the inner race","teeth_up":"Turn the toothed side up",
	"race_up":"Turn the races up","feed":"Feed the balls","pump":"Pump grease","bolts":"Tighten the turning plate",
	"spin":"Spin the turning plate","stops":"Swing between the stops","carrier_up":"Turn the carrier side up",
	"walk":"Turn the carrier","secure":"Bolt the tongue head to the stand","hub_up":"Turn the arm side up",
	"push":"Push the turning plate","swing":"Hold the release and swing"}
const PART = {"inner":"CH-807","feed":"CH-808","pump":"G-01","bolts":"CH-827-R","spin":"CH-827-R","stops":"CH-827-R",
	"walk":"CH-818","push":"CH-827-R","swing":"CH-497"}
const VERB = {"clamp":"Clamp","inner":"Tighten","feed":"Feed","pump":"Pump","bolts":"Tighten","spin":"Spin","stops":"Swing",
	"walk":"Turn","secure":"Bolt","push":"Push","swing":"Press"}
var recipe := {}
var made := 0
var stroke := 0.0
var wheel: MeshInstance3D
var fork: MeshInstance3D
var screws: MeshInstance3D
var fixed: StaticBody3D
var jaw: MeshInstance3D
var body: Node3D


func setup(workshop: Node) -> void:
	game = workshop
	equipment_id = "socket_fork"
	if not game.model.assemblies.has(ID):return
	recipe = game.runtime.definition(ID).joint
	body = game.runtime.node(ID)
	for sid in recipe.moving:game.runtime.mounted_poses[ID+"."+sid] = _pose.bind(sid)
	position = CENTER
	fixed = StaticBody3D.new()
	add_child(fixed)
	var frame := Shape.new()
	for pair in [[Vector3(0,-1.04,-.43),Vector3(1.2,.12,1.85)],[Vector3(0,-.46,-1.17),Vector3(.36,1.04,.3)]]:
		var solid := CollisionShape3D.new()
		solid.shape = BoxShape3D.new()
		solid.shape.size = pair[1]
		solid.position = pair[0]
		fixed.add_child(solid)
		frame.box(Transform3D(Basis.IDENTITY,pair[0]),pair[1],"slate")
	frame.rod(Vector3.FORWARD*1.36,Vector3.FORWARD*1.01,.21,"deep_slate",24)
	frame.rod(Vector3.FORWARD*1.46,Vector3.FORWARD*.91,.075,"steel",24)
	frame.commit(fixed,"Pedestal")
	var hand := Shape.new()
	for i in 32:
		var a := Vector3.RIGHT.rotated(Vector3.BACK,i*TAU/32)*.235
		var b := Vector3.RIGHT.rotated(Vector3.BACK,(i+1)*TAU/32)*.235
		hand.rod(a,b,.018,"yellow")
		if i%8==0:hand.rod(Vector3.ZERO,a,.014,"steel")
	hand.rod(Vector3.RIGHT*.235,Vector3(.235,0,-.10),.018,"gunmetal")
	wheel = hand.commit(self,"HandWheel")
	wheel.position = Vector3.FORWARD*1.445
	var arms := Shape.new()
	var clamps := Shape.new()
	for side in [-1,1]:
		arms.box(Transform3D(Basis.IDENTITY,Vector3(.20*side,-.045,-.946)),Vector3(.44,.12,.075),"slate")
		arms.box(Transform3D(Basis.IDENTITY,Vector3(.413*side,-.04,-.703)),Vector3(.07,.10,.545),"slate")
		for z in [-.67,-.485]:
			arms.box(Transform3D(Basis.IDENTITY,Vector3(side*.365,-.040,z)),Vector3(.15,.055,.083),"steel")
			arms.box(Transform3D(Basis.IDENTITY,Vector3(side*.413,.042,z)),Vector3(.06,.12,.065),"slate")
			clamps.box(Transform3D(Basis.IDENTITY,Vector3(side*.365,.0325,z)),Vector3(.15,.04,.065),"yellow")
			clamps.rod(Vector3(side*.413,.03,z),Vector3(side*.413,.13,z),.022,"steel")
	fork = arms.commit(self,"SocketFork")
	jaw = clamps.commit(self,"Clamps")
	var hold := Shape.new()
	hold.box(Transform3D(Basis.IDENTITY,Vector3(0,-.0725,-.89)),Vector3(.44,.18,.06),"slate")
	for x in [-.15,.15]:
		for y in [-.12,-.025]:
			hold.rod(Vector3(x,y,-.97),Vector3(x,y,-.855),.012,"steel")
			hold.rod(Vector3(x,y,-.99),Vector3(x,y,-.96),.024,"yellow",6)
	screws = hold.commit(self,"HeadBolts")
	visible = false
	fixed.collision_layer = 0
	_show()

func _next() -> String:return LABELS.keys()[made] if made<LABELS.size() else ""
func _done(command: String) -> bool:return LABELS.has(command) and LABELS.keys().find(command)<made
func _on(slots: Array, model: AssemblyModel) -> bool:
	return slots.all(func(sid):return not str(model.assemblies[ID].slots[sid]).is_empty())
func _can_work() -> bool:return not recipe.is_empty() and visible and not _next().is_empty() and _on(recipe.trials[_next()],game.model)

func _angle() -> float:
	match _next():
		"spin":return TAU*stroke
		"stops","walk","swing":return deg_to_rad(130)*sin(PI*stroke)
	return 0

func _pose(sid: String) -> Transform3D:
	var at: Transform3D = game.runtime.local_slot_pose(ID,sid,false)
	var angle := _angle()
	if sid.begins_with("CH-810") or sid.begins_with("CH-809"):
		angle = floorf(stroke*24)*TAU/24 if _next()=="feed" else .5*angle
	elif sid.begins_with("CH-819"):
		at.basis = Basis(Vector3.RIGHT,-angle*66/24)*at.basis
	return at.rotated(Vector3.RIGHT,angle)

func _show() -> void:
	if recipe.is_empty():return
	var count := 0
	for command in WHEEL:count += int(_done(command))
	var roll := float(count%2)
	if _next() in WHEEL:roll = lerpf(roll,1.0-roll,stroke)
	wheel.rotation.z = TAU*3*roll
	var pivot := Basis(Vector3.BACK,PI*roll)
	var secure := 1.0 if _done("secure") else (stroke if _next()=="secure" else 0.0)
	var close := 1.0 if _done("clamp") else stroke
	fork.visible = secure<1
	jaw.visible = fork.visible
	fork.transform = Transform3D(pivot,Vector3.ZERO)
	jaw.transform = fork.transform.translated_local(Vector3.UP*.06*(1.0-close))
	screws.transform = fork.transform.translated_local(Vector3.FORWARD*.045*(1-secure))
	body.global_transform = Transform3D(pivot*UP,CENTER)
	for mesh in body.get_children():
		var sid := str(mesh.get_meta("slot_id",""))
		if mesh is MeshInstance3D and sid in recipe.moving:mesh.transform = _pose(sid)
	if not game.model.assemblies[MOTOR].parent.is_empty():
		var motor: Node3D = game.runtime.node(MOTOR)
		motor.transform = _pose("motor")
		game.equipment.get_equipment("hub_drive").joint_turn(_angle(),_next()=="swing" and stroke>0)

func physics(_delta: float) -> void:
	if recipe.is_empty():return
	var present: bool = game.model.assemblies[ID].location=="support:turn_stand" and (
		not game.model.assemblies[ID].history.is_empty() or game.equipment.get_equipment("hub_drive")._done("power"))
	if present!=visible:
		visible = present
		fixed.collision_layer = PhysicsLayers.WORLD if visible else 0
		if visible:_show()

func controls() -> Array[Dictionary]:
	var result: Array[Dictionary] = []
	if not _can_work():return result
	var key := _next()
	var node: MeshInstance3D
	var point: Vector3
	var title := "Hand wheel"
	if key in WHEEL:
		node = wheel
		point = wheel.global_position+Vector3.UP*.235
	elif key=="clamp":
		node = jaw
		point = jaw.global_transform*Vector3(.35,.05,-.485)
		title = "Fork clamps"
	elif key=="secure":
		node = screws
		point = screws.global_transform*Vector3(.15,-.12,-.97)
		title = "Tongue bolts"
	else:
		var owner := MOTOR if key=="swing" else ID
		for mesh in game.runtime.node(owner).get_children():
			var sid := str(mesh.get_meta("slot_id",""))
			if mesh is MeshInstance3D and sid.get_slice("__",0)==PART[key]:
				node = mesh
				title = game.runtime.definition(owner).slots[sid].label
				break
		if node==null:return result
		point = node.global_transform*node.mesh.get_aabb().get_center()
		if key!="swing" and key!="pump":point += body.global_basis.y*(.295 if key=="walk" else .205)
	result.append(control_entry(node,key,title,.07,{"input":"drag","drag_verb":VERB.get(key,"Turn"),"on_work":true,
		"on_build":ID,"outline":true,"point":point,"allowed":[body,fixed,game.runtime.node(MOTOR)]}))
	return result

func action_error(action: String) -> String:
	if not _can_work() or action!=_next():return "Finish the joint"
	if recipe.runs.has(action):return Copy.new(game,recipe.runs[action]).shortage(ID)
	return ""

func drag(action: String, motion: Vector2, reset := false) -> void:
	if reset or action!=_next() or not _can_work():return
	var length := 540.0 if action in WHEEL or action=="feed" else (40.0 if action=="push" else 180.0)
	stroke = minf(1.0,stroke+motion.length()/length)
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
	made += 1
	stroke = 0
	_show()

func placement_error(owner: String, sid: String) -> String:
	if owner!=ID or not recipe.gates.has(sid) or _done(recipe.gates[sid]):return ""
	return ask(_next(),LABELS[_next()])

func manual_commands() -> Array:return LABELS.keys()
func command_label(action: String, _task: String = "") -> String:return LABELS.get(action,"")
func manual_effect(_objective: Dictionary) -> Dictionary:return {"unproven":true}
func manual_proves(condition: Dictionary) -> bool:return condition.get("owner","")==ID and _done(condition.get("turned",""))
func manual_state() -> Dictionary:return {"made":made}
func manual_control_entries(objective: Dictionary) -> Array[Dictionary]:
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
	for i in int(data.made)+int(data.stroke>0):
		var key: String = LABELS.keys()[i]
		if not _on(recipe.trials[key],model):return bad
		if i<data.made and recipe.runs.has(key) and not _on(recipe.runs[key],model):return bad
	return []

func apply(data: Dictionary) -> void:
	made = int(data.made)
	stroke = data.stroke
	_show()
