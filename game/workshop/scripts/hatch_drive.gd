extends CraneParticipant
## The catch and roller have their own bench frames. The hatch stays in
## chest coordinates so the same pivots work after both are fitted.
const CATCH := "hatch_catch"
const OPENER := "hatch_opener"
const FRAME := "hatch_frame"
const Sling = preload("res://scripts/hatch_sling.gd")
const Bands = preload("res://scripts/load_straps.gd")
var bands: Bands
var bearers: Node3D
const Layout = preload("res://scripts/hangar_layout.gd")
var sling: Node3D
var recipes := {}
var made := {}
var angle_open := 94.0
var turning := ""
var stroke := 0.0
var lit := false
var returning := false

func setup(workshop: Node) -> void:
	game = workshop
	equipment_id = "hatch_drive"
	for id in [CATCH,OPENER,FRAME]:
		if not game.model.assemblies.has(id):continue
		recipes[id] = game.runtime.definition(id).hatch
		for sid in game.model.assemblies[id].slots:
			game.runtime.mounted_poses[id+"."+sid] = _pose.bind(id,sid)

	if recipes.has(FRAME):
		game.runtime.mounted_poses["chest_base."+FRAME] = _hung
		# A loose pair of bearers bridges the two beams until the
		# crane lifts the tied frame. Every loose rib rests on both.
		bearers = Node3D.new()
		add_child(bearers)
		for side in [-1,1]:
			game.primitives.box(bearers,Vector3(-5.5+.39*side,1.055,19.6),Vector3(.065,.11,1.58),game.material(Color("695644"),.88))
		bands = Bands.new()
		bands.setup(game,2)
		game.runtime.node(FRAME).add_child(bands)
		sling = Sling.new()
		add_child(sling)
		sling.setup(self)
		game.model.changed.connect(_lay)
		_lay.call_deferred()

func _lay() -> void:
	var at: String = game.model.assemblies[FRAME].location
	bearers.visible = at=="support:hatch_front" and game.model.milestone("chest_gear","ready") and game.model.assemblies.chest_neck.parent=="chest_base" and game.model.assemblies.socket_half_1.location=="support:socket_half_1_saddle"
	if not at in ["support:hatch_front","support:hatch_back"]:return
	var body: AnimatableBody3D = game.runtime.node(FRAME)
	if not is_instance_valid(body):return
	body.visible = true
	body.collision_layer = PhysicsLayers.LOOSE_PARTS
	var task: Dictionary = Layout.layout().crane.tasks.hatch_over
	var pose: Transform3D = Layout.authored_pose(task.source_pose if at=="support:hatch_front" else task.receiver_pose)
	body.global_transform = pose
	var trestles: Node3D = game.runtime.node("chest_gear")
	if is_instance_valid(trestles):hardware = [trestles.get_rid()]
	body.force_update_transform()
	PhysicsServer3D.body_set_state(body.get_rid(),PhysicsServer3D.BODY_STATE_TRANSFORM,pose)

func _wrap() -> void:
	if bands==null:return
	bands.visible = not made.has("hatch_armour-bolts") and (made.has("hatch_armour") or turning=="hatch_armour")
	if not bands.visible:return
	var length := stroke if turning=="hatch_armour" else 1.0
	for i in 2:
		var path := PackedVector3Array()
		var x := Sling.BAND_AT*(-1 if i==0 else 1)
		var y := Sling.HALF_LENGTH
		for corner in [Vector2(-y,Sling.FACE),Vector2(y,Sling.FACE),Vector2(y,Sling.BACK),Vector2(-y,Sling.BACK),Vector2(-y,Sling.FACE)]:
			path.append(Vector3(x,corner.x,corner.y-Sling.SLOPE*corner.x))
		bands.lay(i,path,Vector3.RIGHT,Bands.length(path)*length)

func _next(id: String) -> String:
	for key in recipes[id].trials:
		if not made.has(key):return key
	return ""

func _ready_for(id: String, key: String) -> bool:
	if key.is_empty() or (turning!="" and turning!=key):return false
	var location: String = game.model.assemblies[id].location
	if id==FRAME:
		if location!=("support:hatch_back" if key=="hatch_armour-bolts" or made.has("hatch_armour-bolts") else "support:hatch_front"):return false
	elif location!="station:"+game.runtime.definition(id).only_station:return false
	for sid in recipes[id].trials[key].requires:
		if game.model.assemblies[id].slots[sid]=="":return false
	return true

func _pull() -> Basis:
	return Basis(Vector3.RIGHT,deg_to_rad(15)*stroke)

# The model is drawn shut. Extend only along the four-degree post,
# leaving the spring seat fixed. Keep this transform in the hatch frame.
const DOWN_POST := Vector3(0,-.99756405,.06975647)
const FREE := .245333
const LEVEL := .053599

func _spring(pose: Transform3D, extra: float) -> Transform3D:
	var axes := Basis(Vector3.RIGHT,-deg_to_rad(4))
	pose.basis = axes*Basis.from_scale(Vector3(1,1+extra/.870,1))*axes.inverse()*pose.basis
	pose.origin += DOWN_POST*extra*.5
	return pose

func _pose(id: String, sid: String) -> Transform3D:
	var pose: Transform3D = game.runtime.local_slot_pose(id,sid,false)
	if id==FRAME:
		# Before the chest takes the links, the forks bear against the
		# arm feet. Rotate each pair about its own fork pin (linkage(94)).
		# hatch.py linkage. The fork pin slides along the post while the
		# upper end of each link stays on the fixed pin above the lug.
		var a := deg_to_rad(angle_open-10)
		var across := .043-.056*sin(a)
		var along := sqrt(pow(.247+.056*cos(deg_to_rad(10)),2)+pow(.043+.056*sin(deg_to_rad(10)),2)-across*across)
		var shift := along-.056*cos(a)-.247
		var tilt := atan2(across,along)-atan2(.043+.056*sin(deg_to_rad(10)),.247+.056*cos(deg_to_rad(10)))
		var part := sid.get_slice("__",0)
		if turning in ["hatch_try-catch","hatch_seal"] and (part in ["CH-895-B","H-06080"] or (part=="CH-893-B" and pose.origin.y<0)):
			var shaft: Vector3 = game.runtime.local_slot_pose(FRAME,CATCH,false).origin
			return Transform3D(_pull(),shaft-_pull()*shaft)*pose
		if part in ["CH-889-F","CH-889-G","D-16042","CH-889-H","CH-883"]:
			if part=="CH-889-H" or (part=="CH-883" and absf(pose.origin.x)<.50):
				var pivot := Vector3(0,.648,-.006)
				var angle := Basis(Vector3.RIGHT,tilt)
				pose = Transform3D(angle,pivot-angle*pivot)*pose
				pose.origin += DOWN_POST*shift
			elif part!="CH-883":pose.origin += DOWN_POST*shift
		var winding := 1.0 if made.has("hatch_wind") else stroke if turning=="hatch_wind" else 0.0
		var extra := lerpf(FREE,shift,winding)
		if part=="N-16":
			pose.origin += DOWN_POST*extra
			pose.basis = Basis(DOWN_POST,TAU*96*winding)*pose.basis
		if sid.begins_with("CH-889-C"):return _spring(pose,extra)
		if sid.begins_with("CH-889-E"):pose.origin += DOWN_POST*extra
	if id==CATCH and turning in ["hatch_hooks-ends","hatch_try-catch","hatch_seal"]:
		if sid.begins_with("CH-881-") or sid.begins_with("D-06036"):
			return Transform3D(_pull(),Vector3.ZERO)*pose
	# Only the steel plates and output follow the cup against the brake.
	if id==OPENER and turning in ["hatch_cup","hatch_pinion"]:
		if sid.get_slice("__",0) in ["CH-886-C","CH-887-A","CH-887-B","D-06036","CH-889-A","CH-889-B","R-18"]:
			return Transform3D(Basis(Vector3.RIGHT,TAU*stroke),Vector3.ZERO)*pose
	if id==OPENER and turning=="hatch_planets":
		# The 18 tooth sun runs against a fixed 66 tooth ring. The
		# carrier of each round drives the next sun.
		var angle := TAU*12*((2-stroke) if returning else stroke)
		var family := sid.get_slice("__",0)
		if family=="CH-885-C":return Transform3D(Basis(Vector3.RIGHT,angle),Vector3.ZERO)*pose
		if family in ["CH-885-D","CH-885-E"]:
			var index := int(sid.get_slice("__",1))-1
			var stage := floori(index/3.0) if family=="CH-885-D" else index
			var orbit := angle*pow(18.0/84,stage+1)
			pose = Transform3D(Basis(Vector3.RIGHT,orbit),Vector3.ZERO)*pose
			if family=="CH-885-D":pose.basis = Basis(Vector3.RIGHT,-orbit*66/24)*pose.basis
			return pose
	# Hold the two demonstration wedges proud until the tap starts.
	if id==FRAME and sid.begins_with("CH-890-C") and turning=="":
		var pending := _next(id)
		if pending in ["hatch_first_wedge","hatch_wedges"] and recipes[id].trials[pending].target==sid:
			pose.origin.z -= .04
	if not recipes[id].trials.has(turning):return pose
	var trial: Dictionary = recipes[id].trials[turning]
	if sid!=trial.target:return pose
	match trial.motion:
		"pin","press":
			if turning=="hatch_rods":pose.origin.x -= .04*(1-stroke)
			else:pose.origin.z += .028*(1-stroke)*(-1 if turning=="hatch_recess" else 1)
		"tap":pose.origin.z -= .04*(1-stroke)
		"light":pose.origin.z -= .012*stroke
		"smooth":pose.origin.z -= .035*(1-stroke)
		"slide":pose.origin.x += (.21 if id==OPENER else -.08)*(1-stroke)
		"wind":pose.basis = Basis(Vector3.RIGHT,4*TAU*stroke)*pose.basis
		"wrench","long":pose.basis = pose.basis*Basis(Vector3.UP,TAU*stroke)
	return pose

func _show(id: String) -> void:
	if id==FRAME:
		_wrap()
		if game.model.assemblies[CATCH].parent==FRAME:_show(CATCH)
	for mesh in game.runtime.node(id).get_children():
		var sid := str(mesh.get_meta("slot_id",""))
		if mesh is MeshInstance3D and not sid.is_empty():
			mesh.transform = game.runtime.local_slot_pose(id,sid)
			if sid.begins_with("CH-894-B"):
				mesh.material_override = game.material(Color("42e876"),.1,true) if lit or turning=="hatch_lamp" and stroke>.35 else null

func controls() -> Array[Dictionary]:
	var result: Array[Dictionary] = []
	for id in recipes:
		var key := _next(id)
		if not _ready_for(id,key):continue
		var trial: Dictionary = recipes[id].trials[key]
		for mesh in game.runtime.node(id).get_children():
			if not mesh is MeshInstance3D or mesh.get_meta("slot_id","")!=trial.target:continue
			var point: Vector3 = game.components.slot_point(id,trial.target)
			var extra := {"point":point,"on_build":id,"on_work":true,"allowed":[game.assembly_node(id)],"outline":true,
				"input":"drag","drag_verb":trial.verb}
			result.append(control_entry(mesh,key,game.runtime.definition(id).slots[trial.target].label,.06,extra))
	return result

func refresh_ghost() -> void:
	var guide = game.get("manual_control_guidance")
	if guide!=null and guide.machine==self:
		for entry in manual_control_entries(guide.objective):
			var mode: String = recipes[entry.on_build].trials[entry.action].motion
			show_arrows(entry.point,Vector2.DOWN if mode in ["pin","press","tap"] else Vector2.RIGHT,
				mode in ["wrench","long","wind","slip","spring","compress"],false)
			return
	clear_arrows()

func action_error(action: String) -> String:
	for id in recipes:
		if _next(id)==action and _ready_for(id,action):return ""
	return "Finish the fittings"

func drag(action: String, motion: Vector2, reset := false) -> void:
	if reset or returning or not action_error(action).is_empty():return
	for id in recipes:
		if _next(id)!=action:continue
		turning = action
		var mode: String = recipes[id].trials[action].motion
		var distance := absf(motion.y) if mode in ["tap","press","pin"] else motion.length()
		stroke = minf(1,stroke+distance/(520 if mode=="compress" else 40 if mode in ["pin","tap"] else 185 if mode in ["wind","long"] else 115))
		if stroke>=1:
			if mode in ["spring","catch","light","race"]:returning = true
			else:work(id,action)
		_show(id)

func physics(delta: float) -> void:
	if game.paused:return
	if sling!=null:sling.step(delta)
	if not returning:return
	stroke = move_toward(stroke,0,delta*4)
	for id in recipes:
		if recipes[id].trials.has(turning):
			if stroke==0:work(id,turning)
			_show(id)
			return

func work(id: String, key: String) -> void:
	if key!=_next(id) or not _ready_for(id,key):return
	made[key] = true
	turning = ""
	returning = false
	stroke = 0
	if id==FRAME:_show(id)

func busy_reason(subject: String) -> String:
	var id := subject.trim_prefix("build:")
	if not recipes.has(id) or id==FRAME or game.model.bare_piece(id) or _next(id)=="":return ""
	return "Finish the catch" if id==CATCH else "Finish the opener"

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
func manual_state() -> Dictionary:
	# The crane leaves the hatch rear face up on its trestles.
	return made.merged({"flipped":game.model.assemblies.has(FRAME) and game.model.assemblies[FRAME].location=="support:hatch_back"})
func manual_control_entries(objective: Dictionary) -> Array[Dictionary]:
	return controls().filter(func(entry):return entry.action==objective.get("command",""))
func capture() -> Dictionary:return {"made":made.duplicate(),"turning":turning,"stroke":stroke,"returning":returning}
func validate(data: Variant, candidate: AssemblyModel = null, _world: Dictionary = {}) -> Array[String]:
	var bad: Array[String] = ["Invalid hatch state."]
	if not data is Dictionary or not data.get("made") is Dictionary or not data.get("turning") is String:return bad
	for k in ["stroke"]:
		if not typeof(data.get(k)) in [TYPE_INT,TYPE_FLOAT] or not is_finite(data[k]) or data[k]<0 or data[k]>1:return bad
	var model: AssemblyModel = game.model if candidate==null else candidate
	var count := 0
	for id in recipes:
		var pending := false
		for key in recipes[id].trials:
			if data.made.has(key) or key==data.turning:
				if pending:return bad
				for sid in recipes[id].trials[key].requires:
					if model.assemblies[id].slots[sid]=="":return bad
				count += 1
			if not data.made.has(key):pending = true
	if count!=data.made.size()+int(data.turning!=""):return bad
	if not data.get("returning") is bool:return bad
	if data.turning=="" and (data.stroke>0 or data.returning):return bad

	return []

func apply(data: Dictionary) -> void:
	made = data.made.duplicate()
	turning = data.turning
	stroke = data.stroke
	returning = data.returning
	for id in recipes:_show(id)

# Both supports are the same pair of trestles. The crane can unhook
# on landing. The two bands stay on until the plate bolts are tight.
func receiving_error(uid: String = "", _destination: String = "") -> String:
	return "" if uid==FRAME else Refusal.WRONG_LOAD

func seat_holds(_uid: String = "") -> bool:return true

func source_error(_uid: String = "") -> String:
	if game.model.assemblies[FRAME].location=="support:hatch_back":
		return "" if _next(FRAME)=="" else "Finish the hatch"
	return "" if made.has("hatch_recess") and game.model.milestone(FRAME,"strapped") else "Fit both recesses"

func beam_for_load(frame: Transform3D) -> Transform3D:return sling.beam_for_load(frame)
func end_transform(frame: Transform3D,index: int) -> Transform3D:return sling.end_transform(frame,index)
func cable_position(frame: Transform3D,index: int) -> Vector3:return sling.end_transform(frame,index).origin+Vector3.UP*.045
func rig_solids(frame: Transform3D,_amount: float = 0.0) -> Array[Dictionary]:return sling.solids(frame)
func refresh_rig() -> void:sling.pose()
func settle() -> void:sling.settle()

const HINGE := Vector3(0,.897,.02)

func _hung() -> Transform3D:
	var anchor: String = game.model.slot_definition("chest_base",FRAME).child_anchor_slot
	var turn := Basis(Vector3.RIGHT,deg_to_rad(angle_open))
	var closed: Transform3D = game.runtime.local_slot_pose("chest_base",FRAME,false)
	var local: Transform3D = game.runtime.local_slot_pose(FRAME,anchor,false)
	return closed*local.affine_inverse()*Transform3D(turn,HINGE-turn*HINGE)*local

func release_error(uid: String = "") -> String:
	if uid==FRAME and game.model.assemblies[FRAME].parent=="chest_base":
		if not game.equipment.get_equipment("armour_drive").made.has("slack"):return "Ease the strap"
	return ""

func close_to(fraction: float) -> void:
	angle_open = 94*(1-fraction)
	var body: Node3D = game.runtime.node(FRAME)
	body.global_transform = game.runtime.mount_pose("chest_base",FRAME,FRAME)
	_show(FRAME)
	if fraction==1:game.refresh_assembly_collision("chest_base")

func light(live: bool) -> void:
	if live==lit:return
	lit = live
	_show(FRAME)
