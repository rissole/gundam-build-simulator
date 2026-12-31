extends WorkshopEquipment
## Work on stand D. The axle is local X. A turn of the cap precedes turning
## the whole housing over, leaving the gear end up for the bench supply.
const Copy = preload("res://scripts/finished_copy.gd")
const Shape = preload("res://scripts/rig_kit_shape.gd")
var ID := "chest_hub_motor"
const BASE_LABELS = {"coils":"Sweep the copper coils round","magnets":"Slide the magnets round","turn":"Turn the rotor",
	"try":"Try the rotor","release":"Press the yellow button and turn","twist":"Twist the end cap",
	"flip":"Turn the motor over","power":"Switch on bench power"}
const ACTIONS = {"coils":"Sweep","magnets":"Slide","turn":"Turn","try":"Turn","release":"Press","twist":"Twist","flip":"Flip","power":"Switch on"}
const PARTS = {"coils":"CH-484","magnets":"CH-487","turn":"CH-486","try":"CH-486","release":"CH-497","twist":"CH-489-A","flip":"CH-489-A"}
const ROTATES = ["CH-486","CH-487","CH-488","CH-491","CH-486-A","CH-486-B","CH-486-C"]
var recipe := {}
var made := 0
var stroke := 0.0
var running := false
var pressing := false
var supply: MeshInstance3D
var cable: MeshInstance3D

var LABELS := BASE_LABELS
var side := ""

func setup(workshop: Node, prefix := "") -> void:
	side = prefix
	ID = side+ID
	game = workshop
	equipment_id = side+"hub_drive"
	if not game.model.assemblies.has(ID):return
	var definition: Dictionary = game.runtime.definition(ID)
	recipe = definition.hub
	if not side.is_empty():
		LABELS = Copy.commands(definition,equipment_id,BASE_LABELS)
	for sid in game.model.assemblies[ID].slots:
		if sid.get_slice("__",0) in ROTATES+["CH-490","CH-493","CH-497","CH-489-A"]:
			game.runtime.mounted_poses[ID+"."+sid] = _pose.bind(sid)
	var shape := Shape.new()
	shape.box(Transform3D.IDENTITY,Vector3(.115,.055,.12),"slate")
	shape.rod(Vector3.UP*.027,Vector3.UP*.045,.032,"yellow")
	supply = shape.commit(self,"BenchPower")
	supply.position = game.stations.prep4.global_position+Vector3(.28,-.6225,.16)
	supply.visible = false

func _next() -> String:return LABELS.keys()[made] if made < LABELS.size() else ""
func _done(key: String) -> bool:return LABELS.has(key) and LABELS.keys().find(key)<made
func _on(sids: Array, model: AssemblyModel) -> bool:
	return sids.all(func(sid):return not str(model.assemblies[ID].slots[sid]).is_empty())
func _here() -> bool:return not recipe.is_empty() and game.model.assemblies[ID].location=="station:prep4"
func _can_work() -> bool:return _here() and not _next().is_empty() and _on(recipe.trials[_next()],game.model)

func _pose(sid: String) -> Transform3D:
	var seat: Transform3D = game.runtime.local_slot_pose(ID,sid,false)
	var family := sid.get_slice("__",0)
	var key := _next()
	var release := float(pressing) if key=="release" else float(running)
	if family in ROTATES:
		var steps := 3.0 if _done("turn") else 0.0
		if key=="turn":steps = roundf(stroke*3)
		if key=="release":steps += maxf(0,stroke-.2)*2.5
		if _done("release"):steps += 2
		if running:steps += stroke*10
		return seat.rotated(Vector3.RIGHT,steps*TAU/10)
	if family=="CH-489-A" and not _done("twist"):
		return seat.rotated(Vector3.RIGHT,-.24*(1-stroke)).translated(Vector3.RIGHT*.008*maxf(0,1-stroke*4))
	if family=="CH-493":return seat.translated(Vector3.RIGHT*.0015*release)
	return seat.translated(Vector3(0,.5,.866)*.006*release)

func _show() -> void:
	if not _here():return
	var body: Node3D = game.runtime.node(ID)
	var flip := 1.0 if _done("flip") else (stroke if _next()=="flip" else 0.0)
	body.transform = game.station_hold(ID)*Transform3D(Basis(Vector3.UP,PI*flip),Vector3.ZERO)
	for mesh in body.get_children():
		var sid := str(mesh.get_meta("slot_id",""))
		if mesh is MeshInstance3D and game.runtime.mounted_poses.has(ID+"."+sid):mesh.transform = _pose(sid)

func controls() -> Array[Dictionary]:
	var result: Array[Dictionary] = []
	if not _can_work() or running:return result
	var key := _next()
	if key=="power":
		result.append(control_entry(supply,key,"Bench power",.055,{"verb":"Switch on","point":supply.global_position+Vector3.UP*.045,"outline":true}))
		return result
	for mesh in game.runtime.node(ID).get_children():
		if not mesh is MeshInstance3D:continue
		var sid := str(mesh.get_meta("slot_id",""))
		if key.begins_with("run_"):
			if sid!=key.trim_prefix("run_"):continue
		elif sid.get_slice("__",0)!=PARTS[key]:continue
		var point: Vector3 = mesh.global_transform*mesh.mesh.get_aabb().get_center()
		if key in ["coils","magnets"]:point += game.runtime.node(ID).global_basis.x*.034
		if key in ["turn","try"]:point = mesh.global_transform*Vector3(.073,.024,0)
		if key in ["flip","twist"]:point = mesh.global_transform*Vector3(.014,.065,0)
		result.append(control_entry(mesh,key,game.runtime.definition(ID).slots[mesh.get_meta("slot_id")].label,.05,{"input":"drag","drag_verb":ACTIONS.get(key,"Tighten"),"point":point,"on_build":ID,"on_work":true,
			"allowed":[game.assembly_node(ID)],"outline":true}))
		break
	return result

func action_error(action: String) -> String:
	if not _can_work() or action!=_next() or running:return "Finish the motor"
	if recipe.sweeps.has(action):return Copy.new(game,recipe.sweeps[action]).shortage(ID)
	return ""

func request(action: String) -> String:
	var error := action_error(action)
	if error.is_empty() and action=="power":running = true
	return error

func drag(action: String, motion: Vector2, reset := false) -> void:
	if reset or action!=_next() or not _can_work() or action=="power":return
	var pixels := absf(motion.x) if action not in ["flip","release"] else motion.length()
	stroke = minf(1.0,stroke+pixels/(45 if action=="try" else 150))
	if stroke>=1.0:work(ID,action)
	_show()

# CH-499 faces 150 degrees round the shaft. Keep the flexible
# bench lead clear of the free end and unplug it after the test.
func _bench_lead() -> void:
	if not _here() or _next()!="power" or not _can_work():
		if cable!=null:
			cable.queue_free()
			cable = null
		return
	if cable!=null:return
	var body: Node3D = game.runtime.node(ID)
	var normal := Vector3(0,.5,.8660254)
	var tip := to_local(body.to_global(Vector3(.0955,0,0)+normal*.146))
	var outer := tip+body.global_basis*normal*.044
	var start := supply.position+Vector3.LEFT*.055
	var bend := outer+body.global_basis*normal*.065
	var lead := Shape.new()
	lead.rod(tip,outer,.011,"graphite")
	lead.tube([outer,bend,Vector3(bend.x,start.y+.06,bend.z),start+Vector3.LEFT*.08,start],.006,"rubber",8)
	cable = lead.commit(self,"BenchLead")

func physics(delta: float) -> void:
	if recipe.is_empty() or game.paused:return
	var grip: Dictionary = game.desktop_input.dragged()
	var down: bool = _next()=="release" and grip.get("controller")==self and grip.get("action")=="release"
	if down!=pressing:
		pressing = down
		_show()
	supply.visible = _here()
	_bench_lead()
	if not running:return
	stroke = minf(1.0,stroke+delta/2)
	if stroke>=1:work(ID,"power")
	_show()

func work(owner: String, command: String) -> void:
	if owner!=ID or command!=_next() or not _can_work():return
	if recipe.sweeps.has(command) and not _on(recipe.sweeps[command],game.model):
		var error := Copy.new(game,recipe.sweeps[command]).complete(ID)
		if not error.is_empty():
			stroke = 0
			return
	made += 1
	stroke = 0
	running = false
	_show()

func placement_error(owner: String, sid: String) -> String:
	if owner!=ID or not recipe.gates.has(sid) or _done(recipe.gates[sid]):return ""
	return ask(_next(),LABELS[_next()])

func busy_reason(subject: String) -> String:
	if subject.trim_prefix("build:")==ID and _here() and not game.model.bare_piece(ID) and not _done("power"):
		return ask(_next(),LABELS[_next()] if _can_work() else "Finish the motor")
	return ""

func manual_commands() -> Array:return LABELS.keys()
func command_label(action: String, _task: String = "") -> String:return LABELS.get(action,"")
func manual_effect(_objective: Dictionary) -> Dictionary:return {"unproven":true}
func manual_proves(condition: Dictionary) -> bool:return condition.get("owner","")==ID and _done(condition.get("turned",""))
func manual_state() -> Dictionary:return {"made":made}
func manual_control_entries(objective: Dictionary) -> Array[Dictionary]:
	return controls().filter(func(entry):return entry.action==objective.get("command",""))

func capture() -> Dictionary:return {"made":made,"stroke":stroke,"running":running}
func validate(data: Variant, candidate: AssemblyModel = null, _world: Dictionary = {}) -> Array[String]:
	var bad: Array[String] = ["Invalid shoulder motor state."]
	if not data is Dictionary or data.size()!=3 or not data.get("running") is bool:return bad
	for key in ["made","stroke"]:
		if not typeof(data.get(key)) in [TYPE_INT,TYPE_FLOAT] or not is_finite(data[key]):return bad
	if data.made!=floor(data.made) or data.made<0 or data.made>LABELS.size() or data.stroke<0 or data.stroke>=1:return bad
	if recipe.is_empty():return [] if data.made==0 and data.stroke==0 and not data.running else bad
	var model: AssemblyModel = game.model if candidate==null else candidate
	var active: bool = data.stroke>0 or data.running
	if data.running and data.made!=LABELS.size()-1:return bad
	if active and (data.made==LABELS.size() or model.assemblies[ID].location!="station:prep4"):return bad
	for i in int(data.made)+int(active):
		var key: String = LABELS.keys()[i]
		if not _on(recipe.trials[key],model):return bad
		if i<data.made and recipe.sweeps.has(key) and not _on(recipe.sweeps[key],model):return bad
	return []

func apply(data: Dictionary) -> void:
	pressing = false
	made = int(data.made)
	stroke = data.stroke
	running = data.running
	_show()

## With the ring fixed the sun makes 1+66/18 turns per carrier turn.
## The motor housing already follows the carrier.
func joint_turn(angle: float, released: bool) -> void:
	for mesh in game.runtime.node(ID).get_children():
		var sid := str(mesh.get_meta("slot_id",""))
		if not mesh is MeshInstance3D or not game.runtime.mounted_poses.has(ID+"."+sid):continue
		var seat := _pose(sid)
		var part := sid.get_slice("__",0)
		if part in ROTATES:seat = seat.rotated(Vector3.RIGHT,angle*66/18)
		if released and part in ["CH-490","CH-497"]:seat.origin += Vector3(0,.5,.866)*.006
		if released and part=="CH-493":seat.origin.x += .0015
		mesh.transform = seat
