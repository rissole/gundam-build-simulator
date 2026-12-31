extends CraneParticipant
## The three rolling stands share a single chest frame. The outer stands
## carry their fitted parts inwards together. Their travel is saved mid-push.
const FRONT := "chest_front"
const TOP := "chest_top"
const JOIN := "front_t4"
var recipes := {}
var made := {}
var turning := ""
var stroke := 0.0
var stands := {}

func setup(workshop: Node) -> void:
	game = workshop
	equipment_id = "armour_drive"
	for id in game.model.assemblies:
		if not game.runtime.definition(id).has("armour"):continue
		recipes[id] = game.runtime.definition(id).armour
		for sid in game.model.assemblies[id].slots:
			game.runtime.mounted_poses[id+"."+sid] = _pose.bind(id,sid)
	game.model.changed.connect(_lay)
	_lay.call_deferred()

func _stand(id: String, side: int) -> void:
	var frame := AnimatableBody3D.new()
	frame.sync_to_physics = false
	add_child(frame)
	hardware.append(frame.get_rid())
	stands[side] = frame
	var steel: Material = game.material(Color("495766"),.48)
	var pad: Material = game.material(Color("c28a35"),.52)
	var rubber: Material = game.material(Color("262a32"),.83)
	var roof := id==TOP
	var width := 1.32 if roof else .43 if side==0 else .49
	var depth := .85 if roof else .38
	var high := 1.32 if roof else .425 if side==0 else .285
	for sign_x in [-1,1]:
		var x: float = sign_x*width
		game.primitives.box(frame,Vector3(x,high-.04,0),Vector3(.085,.08,depth*2+.12),steel)
		for sign_z in [-1,1]:
			var z: float = sign_z*depth
			var leg := high-.18
			game.primitives.box(frame,Vector3(x,.1+leg/2,z),Vector3(.072,leg,.072),steel)
			game.primitives.box(frame,Vector3(x,high+.005,z),Vector3(.10,.01,.12),pad)
			if roof:
				_solid(frame,Vector3(x,high/2,z),Vector3(.14,high,.15))
				game.primitives.box(frame,Vector3(x,.05,z),Vector3(.14,.10,.15),rubber)
				continue
			var wheel := MeshInstance3D.new()
			var tyre := CylinderMesh.new()
			tyre.top_radius = .064
			tyre.bottom_radius = .064
			tyre.height = .045
			wheel.mesh = tyre
			wheel.material_override = rubber
			wheel.rotation.x = PI/2
			wheel.position = Vector3(x,.064,z)
			frame.add_child(wheel)
	for z in [-depth,depth]:
		game.primitives.box(frame,Vector3(0,high-.05,z),Vector3(width*2,.06,.06),steel)
		if roof:
			# Support the two neck beams before the outer beams go in.
			var rail := Vector3(0,high-.015,z*.75)
			game.primitives.box(frame,rail,Vector3(width*2,.03,.05),steel)
			_solid(frame,rail,Vector3(width*2,.03,.05))
			_solid(frame,Vector3(0,high-.05,z),Vector3(width*2,.06,.06))
			for end in [-1,1]:
				game.primitives.box(frame,Vector3(end*1.47,high+.012,z),Vector3(.26,.024,.09),pad)
				game.primitives.box(frame,Vector3(end*1.60,high+.08,z),Vector3(.04,.16,.09),steel)
		if not roof and side!=0:
			var fork := Vector3(-.25*side,high-.025,z)
			game.primitives.box(frame,fork,Vector3(.22,.07,.14),pad)
			for jaw in [-1,1]:
				game.primitives.box(frame,fork+Vector3(jaw*.036,.09,0),Vector3(.04,.11,.12),steel)
	frame.set_meta("player_name","Armour stand")
	if roof:return
	_solid(frame,Vector3.UP*high/2,Vector3(2*width+.08,high,2*depth+.08))
	if side==0:
		# Stops outside the tunnel floor, below the spacer tubes.
		for end in [-1,1]:
			game.primitives.box(frame,Vector3(.525*end,.405,0),Vector3(.2,.04,.4),steel)
			game.primitives.box(frame,Vector3(.615*end,.51,0),Vector3(.03,.17,.15),pad)
		return
	# Fork tops 1.10 m above the floor. Leave a 32 mm throat for the
	# middle web and a clear path from the front for the slotted shelves.
	for end in [-1,1]:
		var x: float = -.25*side+end*.061
		game.primitives.box(frame,Vector3(x,.66,.56),Vector3(.065,.82,.07),steel)
		game.primitives.box(frame,Vector3(x,.25,.47),Vector3(.065,.07,.25),steel)
		game.primitives.box(frame,Vector3(x,1.07,.16),Vector3(.09,.06,.9),pad)
		_solid(frame,Vector3(x,1.07,.16),Vector3(.09,.06,.9))

func _solid(frame: Node3D, at: Vector3, size: Vector3) -> void:
	var solid := CollisionShape3D.new()
	var box := BoxShape3D.new()
	box.size = size
	solid.shape = box
	solid.position = at
	frame.add_child(solid)

func _flat(id: String, at: Vector3, available: bool) -> void:
	if not stands.has(id):
		if not available:return
		var bed: Array = recipes[id].bed
		var frame := AnimatableBody3D.new()
		frame.sync_to_physics = false
		frame.set_meta("player_name","Armour stand")
		add_child(frame)
		hardware.append(frame.get_rid())
		stands[id] = frame
		var steel: Material = game.material(Color("495766"),.48)
		var pad: Material = game.material(Color("c28a35"),.52)
		for sign_z in [-1,1]:
			var z: float = bed[1]*sign_z
			var rail := Vector3(0,at.y-.05,z)
			var size := Vector3(2*bed[0]+.12,.08,.07)
			game.primitives.box(frame,rail,size,steel)
			_solid(frame,rail,size)
			for sign_x in [-1,1]:
				var x: float = bed[0]*sign_x
				var foot := Vector3(x,(at.y-.09)/2,z)
				var leg := Vector3(.075,at.y-.09,.075)
				game.primitives.box(frame,foot,leg,steel)
				_solid(frame,foot,leg)
				game.primitives.box(frame,Vector3(x,at.y-.005,z),Vector3(.12,.01,.10),pad)
				if sign_z==1:
					game.primitives.box(frame,Vector3(x,at.y-.06,0),Vector3(.06,.06,bed[1]*2),steel)
		frame.global_position = Vector3(at.x,0,at.z)
	stands[id].visible = available
	stands[id].collision_layer = PhysicsLayers.WORLD if available else 0

func _lay() -> void:
	for id in recipes:
		var body: AnimatableBody3D = game.runtime.node(id)
		if not is_instance_valid(body):continue
		if game.model.assemblies[id].location!="support:"+id+"_stand":continue
		var available: bool = game.model.assemblies.hatch_frame.location=="support:hatch_back" if id==FRONT else made.has("front_t7")
		if recipes[id].has("bed"):available = made.has(recipes[id].after)
		body.visible = available
		body.collision_layer = PhysicsLayers.LOOSE_PARTS if available else 0
		if recipes[id].has("bed"):
			_flat(id,body.global_position,available)
			continue
		for side in ([-1,0,1] if id==FRONT else [2]):
			if available and not stands.has(side):_stand(id,side)
			if not stands.has(side):continue
			var frame: AnimatableBody3D = stands[side]
			frame.visible = available
			frame.collision_layer = PhysicsLayers.WORLD if available else 0
			var at := body.global_position
			at.y = 0
			if id==FRONT:at.x += side*(1.545+_spread())
			frame.global_position = at
			PhysicsServer3D.body_set_state(frame.get_rid(),PhysicsServer3D.BODY_STATE_TRANSFORM,frame.global_transform)

func _spread() -> float:
	return 0.0 if made.has(JOIN) else 1.02*(1.0-stroke) if turning==JOIN else 1.02

func _pose(id: String, sid: String) -> Transform3D:
	var pose: Transform3D = game.runtime.local_slot_pose(id,sid,false)
	var recipe: Dictionary = recipes[id]
	pose.origin.x += float(recipe.sides.get(sid,0))*_spread()
	if not recipe.moves.has(sid):return pose
	var move: Array = recipe.moves[sid]
	if made.has(move[0]):return pose
	var left := 1.0-stroke if turning==move[0] else 1.0
	var way := AssemblyRuntime.vec(move[1])
	var axis := way.normalized()
	var verb: String = recipe.trials[move[0]].verb
	if verb=="Turn":
		pose.basis = Basis(axis,-left*PI/2)*pose.basis
		pose.origin += axis*.012*left
	elif verb in ["Screw in","Tighten"]:
		pose.basis = Basis(axis,left*TAU)*pose.basis
		pose.origin += axis*.018*left
	else:
		pose.origin += way.limit_length(.075)*left
	return pose

func _show(id: String) -> void:
	for mesh in game.runtime.node(id).get_children():
		var sid := str(mesh.get_meta("slot_id",""))
		if mesh is MeshInstance3D and not sid.is_empty():
			mesh.transform = _pose(id,sid)
	# Refresh the solids on release and after restore. During the push
	# the stands carry their own collision and the web follows the drag.
	if turning==JOIN and id==FRONT:
		for col in game.runtime.node(id).get_children():
			if not col is CollisionShape3D:continue
			var uid: String = col.get_meta("physical_uid","")
			if uid.is_empty():continue
			var sid: String = game.model.assemblies[id].slots.find_key(uid)
			if not recipes[id].sides.has(sid):continue
			if not col.has_meta("closed_x"):
				var side: float = recipes[id].sides[sid]
				col.set_meta("closed_x",col.position.x-side*1.02)
			col.position.x = col.get_meta("closed_x")+recipes[id].sides[sid]*_spread()
	else:game.refresh_assembly_collision(id)
	if id==FRONT:_lay()

func _next(id: String) -> String:
	for key in recipes[id].trials:
		if not made.has(key):return key
	return ""

func _ready_for(id: String, key: String) -> bool:
	if key.is_empty() or (turning!="" and turning!=key):return false
	for sid in recipes[id].trials[key].requires:
		if game.model.assemblies[id].slots[sid]=="":return false
	return true

func controls() -> Array[Dictionary]:
	var result: Array[Dictionary] = []
	for id in recipes:
		var key := _next(id)
		if not _ready_for(id,key):continue
		var trial: Dictionary = recipes[id].trials[key]
		for mesh in game.runtime.node(id).get_children():
			if not mesh is MeshInstance3D or mesh.get_meta("slot_id","")!=trial.target:continue
			var point: Vector3 = game.components.slot_point(id,trial.target)
			if key==JOIN:point.z += .545
			# The four folded plates are gripped at the upper lip.
			if key=="roof_r1":point.y += .125
			if key=="roof_n2":point.y += .33
			var extra := {"point":point,"on_build":id,"on_work":true,"allowed":[game.assembly_node(id)],
				"outline":true,"input":"drag","drag_verb":trial.verb}
			result.append(control_entry(mesh,key,game.runtime.definition(id).slots[trial.target].label,.065,extra))
	return result

func refresh_ghost() -> void:
	var guide = game.get("manual_control_guidance")
	if guide!=null and guide.machine==self:
		for entry in manual_control_entries(guide.objective):
			var verb: String = recipes[entry.on_build].trials[entry.action].verb
			show_arrows(entry.point,Vector2.DOWN if verb in ["Tap","Drive","Press"] else Vector2.RIGHT,
				verb in ["Turn","Tighten","Screw in"],false)
			return
	clear_arrows()

func action_error(action: String) -> String:
	for id in recipes:
		if _next(id)==action and _ready_for(id,action):return ""
	return "Finish the fittings"

func drag(action: String, motion: Vector2, reset := false) -> void:
	if reset or not action_error(action).is_empty():return
	for id in recipes:
		if _next(id)!=action:continue
		turning = action
		stroke = minf(1,stroke+motion.length()/(440 if action==JOIN else 115))
		if stroke>=1:work(id,action)
		else:_show(id)

func work(id: String, key: String) -> void:
	if key!=_next(id) or not _ready_for(id,key):return
	made[key] = true
	turning = ""
	stroke = 0
	_show(id)
	_lay()
	game.components.invalidate_candidate_geometry()

func receiving_error(uid: String = "", _destination: String = "") -> String:
	for id in recipes:
		if game.model.assemblies[id].slots.has(uid):
			if id==TOP and not made.has("front_t7"):return "Join the front"
			return placement_error(id,uid)
	return Refusal.WRONG_LOAD

func seat_holds(uid: String = "") -> bool:
	return recipes.keys().any(func(id):return game.model.assemblies[id].slots.has(uid))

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
func capture() -> Dictionary:return {"made":made.duplicate(),"turning":turning,"stroke":stroke}
func validate(data: Variant, candidate: AssemblyModel = null, _world: Dictionary = {}) -> Array[String]:
	var bad: Array[String] = ["Invalid armour state."]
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
	if data.turning=="" and data.stroke>0:return bad

	return []

func apply(data: Dictionary) -> void:
	made = data.made.duplicate()
	turning = data.turning
	stroke = data.stroke
	_lay()
	for id in recipes:
		_show(id)
		game.refresh_assembly_collision(id)
	game.components.invalidate_candidate_geometry()
