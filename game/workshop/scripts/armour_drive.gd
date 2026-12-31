extends CraneParticipant
## The three rolling stands share a single chest frame. The outer stands
## carry their fitted parts inwards together. Their travel is saved mid-push.
const BASE := "chest_base"
const FRONT := "chest_front"
const TOP := "chest_top"
const JOIN := "front_t4"
var recipes := {}
var made := {}
var turning := ""
var stroke := 0.0
var stands := {}
var web_forks := {}

func setup(workshop: Node, floor_hoist: Node) -> void:
	game = workshop
	equipment_id = "armour_drive"
	for id in game.model.assemblies:
		if not game.runtime.definition(id).has("armour"):continue
		recipes[id] = game.runtime.definition(id).armour
		for sid in game.model.assemblies[id].slots:
			game.runtime.mounted_poses[id+"."+sid] = _pose.bind(id,sid)
	recipes[BASE] = game.runtime.definition(BASE).facing
	for sid in game.runtime.definition(BASE).slots:
		if game.model.slot_definition(BASE,sid).has("start_offset"):
			game.runtime.mounted_poses[BASE+"."+sid] = _landing.bind(sid)
	hoist = floor_hoist
	straps = preload("res://scripts/load_straps.gd").new()
	add_child(straps)
	straps.setup(game,2)
	# The two webbing loops share one steel eye. The outline can follow
	# this grip independently of the MultiMesh used to draw the straps.
	var eye := TorusMesh.new()
	eye.inner_radius = .045
	eye.outer_radius = .06
	eye.rings = 24
	eye.ring_segments = 8
	strap_eye = MeshInstance3D.new()
	strap_eye.mesh = eye
	strap_eye.material_override = game.material(Color("99a7ad"),.36)
	strap_eye.rotation.x = PI/2
	straps.add_child(strap_eye)
	straps.hide()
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
	var high := 1.32 if roof else .425 if side==0 else .19
	if not roof and side!=0:
		web_forks[side] = Node3D.new()
		frame.add_child(web_forks[side])
	for sign_x in [-1,1]:
		var x: float = sign_x*width
		game.primitives.box(frame,Vector3(x,high-.04,0),Vector3(.085,.08,depth*2+.12),steel)
		for sign_z in [-1,1]:
			var z: float = sign_z*depth
			var leg := high-.18
			game.primitives.box(frame,Vector3(x,.1+leg/2,z),Vector3(.072,leg,.072),steel)
			if roof or side==0:game.primitives.box(frame,Vector3(x,high+.005,z),Vector3(.10,.01,.12),pad)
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
		# The nose hangs down in front of the back plate at z = -.70.
		# Keep the forward crossbar behind it, between the side rails.
		var cross_z: float = -.61 if roof and z<0 else z
		var bar := high-.03 if not roof and side!=0 else high-.05
		game.primitives.box(frame,Vector3(0,bar,cross_z),Vector3(width*2,.06,.06),steel)
		if roof:
			# Support the two neck beams before the outer beams go in.
			var rail := Vector3(0,high-.015,z*.60)
			game.primitives.box(frame,rail,Vector3(width*2,.03,.05),steel)
			# Keep the top millimetre of the bearing face clear for the final drop.
			_solid(frame,rail-Vector3.UP*.0005,Vector3(width*2,.029,.05))
			_solid(frame,Vector3(0,high-.05,cross_z),Vector3(width*2,.06,.06))
			for end in [-1,1]:
				game.primitives.box(frame,Vector3(end*1.47,high+.012,z),Vector3(.26,.024,.09),pad)
				game.primitives.box(frame,Vector3(end*1.60,high+.08,z),Vector3(.04,.16,.09),steel)
		if not roof and side!=0:
			var fork := Vector3(-.25*side,.19,z)
			game.primitives.box(web_forks[side],fork,Vector3(.22,.07,.14),pad)
			for jaw in [-1,1]:
				game.primitives.box(web_forks[side],fork+Vector3(jaw*.036,.09,0),Vector3(.04,.11,.12),steel)
	frame.set_meta("player_name","Armour stand")
	if roof:return
	var base := high
	_solid(frame,Vector3.UP*base/2,Vector3(2*width+.08,base,2*depth+.08))
	if side==0:
		# Stops outside the tunnel floor, below the spacer tubes.
		for end in [-1,1]:
			game.primitives.box(frame,Vector3(.525*end,.405,0),Vector3(.2,.04,.4),steel)
			game.primitives.box(frame,Vector3(.615*end,.51,0),Vector3(.03,.17,.15),pad)
		return
	# Stop 12 cm short of the old tips so the lower face clears both forks.
	# Fork tops 1.10 m above the floor. Leave a 32 mm throat for the
	# middle web and a clear path from the front for the slotted shelves.
	for end in [-1,1]:
		var x: float = -.25*side+end*.061
		game.primitives.box(frame,Vector3(x,.625,.56),Vector3(.065,.89,.07),steel)
		game.primitives.box(frame,Vector3(x,.155,.47),Vector3(.065,.07,.25),steel)
		game.primitives.box(frame,Vector3(x,1.07,.22),Vector3(.09,.06,.78),pad)
		# The solid stands 4 mm back from the pad, so the web slides down the throat without touching.
		_solid(frame,Vector3(x+.004*end,1.07,.22),Vector3(.09,.06,.78))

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
		if id.begins_with("cover_"):
			# A low bed under the bent ribs leaves both screw faces accessible.
			at.y -= .87
		if id=="belly_rails":
			# The middle slide reaches z = .313 at full extension. Keep the
			# posts behind both the lowered slide and the channel on approach.
			for side in [-1,1]:
				var leg := Vector3(.07,at.y,.07)
				var centre := Vector3(side*.65,at.y/2,.38)
				game.primitives.box(frame,centre,leg,steel)
				_solid(frame,centre,leg)
				game.primitives.box(frame,Vector3(side*.65,.04,.15),Vector3(.12,.08,.58),steel)
				game.primitives.box(frame,Vector3(side*.65,at.y,.21),Vector3(.09,.06,.39),pad)
		for sign_z in ([] if id=="belly_rails" else [-1,1]):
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
		if id==BASE:continue
		var body: AnimatableBody3D = game.runtime.node(id)
		if not is_instance_valid(body):continue
		# Armour boxes fill the collar opening, cam recesses, cover folds
		# and hook arm. Check sight against the actual mesh on these stands.
		var on_stand: bool = game.model.assemblies[id].location=="support:"+id+"_stand"
		if id in [TOP,FRONT] or id.begins_with("cover_") or recipes[id].has("sling"):
			body.set_meta("mesh_sight",on_stand)
		if not on_stand:
			# The joined left plate rests on its stand until the pair leaves.
			if id=="back_left" and game.model.assemblies.back_right.location=="support:back_right_stand":continue
			for side in ([-1,0,1] if id==FRONT else [2] if id==TOP else [id]):
				if stands.has(side):
					stands[side].visible = false
					stands[side].collision_layer = 0
			continue
		if id.begins_with("back_"):
			var spread: float = 1.0 if made.has("pair_backs") else stroke if turning=="pair_backs" else 0.0
			body.global_position.x = -7.28+.165*spread if id=="back_right" else -10.35-.165*spread
			body.global_position.z = 17.37+.04*spread
		var available: bool = game.model.milestone("cockpit_frame","ready") if id==FRONT else made.has("rail_return")
		if id=="back_right":available = game.model.milestone("cockpit_frame","panels")
		elif recipes[id].has("bed"):
			available = made.has(recipes[id].after)
			if id=="belly_rails":available = available and not game.model.assemblies.hatch_frame.slots["CH-895-C__001"].is_empty()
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
			if id==FRONT:
				at.x += side*(1.545+_spread())
				# Once the hooks hold the frame, retract the lower jaws into
				# the cross bars. The chin slides under the web at 196 mm.
				if side!=0:web_forks[side].position.y = -.15*_amount("front_r5" if side==1 else "front_l2")
			frame.global_position = at
			PhysicsServer3D.body_set_state(frame.get_rid(),PhysicsServer3D.BODY_STATE_TRANSFORM,frame.global_transform)

	if game.model.assemblies[FRONT].parent!=BASE:return
	for sid in game.runtime.definition(BASE).slots:
		if game.model.slot_definition(BASE,sid).has("start_offset"):_fork(sid)
	for id in ["intake_right","intake_left"]:
		if not game.model.assemblies[BASE].slots.has(id):continue
		var side := 1 if id=="intake_right" else -1
		var at: String = game.model.assemblies[id].location
		if not at in ["station:"+id+"_rack","support:crane_rigging","support:"+id+"_forks"]:continue
		if not stands.has(side):_stand(FRONT,side)
		var stand: AnimatableBody3D = stands[side]
		var seat: Transform3D = game.runtime.mount_pose(BASE,id,id)
		var offset := 1.50-.75*_amount("roll_"+id)
		stand.visible = true
		stand.collision_layer = PhysicsLayers.WORLD
		# The crane sets the intake down on it, so for that trip it is part of the lift.
		var lift = game.equipment.get_equipment("chest_lift")
		if lift!=null and at!="support:"+id+"_forks" and not lift.hardware.has(stand.get_rid()):lift.hardware.append(stand.get_rid())
		stand.global_position = Vector3(seat.origin.x+.25*side,0,seat.origin.z-offset+.18)
		if at=="support:"+id+"_forks":
			seat.origin.z -= offset-.75*_amount("push_"+id)
			game.runtime.node(id).global_transform = seat

## The rolling fork under a piece the crane has set down outside the chest: posts and wheels on the
## player's side, two arms reaching in under the piece. Gone once the piece is on.
func _fork(sid: String) -> void:
	var key := sid+"_fork"
	var under: bool = game.model.assemblies[BASE].slots.get(sid,"")!="" and not made.has("seat_"+sid)
	if not under:
		if stands.has(key):
			stands[key].visible = false
			stands[key].collision_layer = 0
		return
	# From where the piece belongs: its body moves there only after this runs.
	var pose: Transform3D = game.runtime.mount_pose(BASE,sid,sid)
	if not stands.has(key):
		var away := AssemblyRuntime.vec(game.model.slot_definition(BASE,sid).start_offset)*Vector3(1,0,1)
		var turn := Basis(Vector3.UP,atan2(-away.x,-away.z))
		var box := AABB()
		for mesh in game.runtime.node(sid).get_children():
			if not mesh is MeshInstance3D:continue
			var own: AABB = Transform3D(turn.inverse(),Vector3.ZERO)*Transform3D(pose.basis,Vector3.ZERO)*mesh.transform*mesh.get_aabb()
			box = own if box.size==Vector3.ZERO else box.merge(own)
		var frame := AnimatableBody3D.new()
		frame.sync_to_physics = false
		frame.set_meta("player_name","Rolling fork")
		add_child(frame)
		hardware.append(frame.get_rid())
		stands[key] = frame
		var steel: Material = game.material(Color("495766"),.48)
		var pad: Material = game.material(Color("c28a35"),.52)
		var rubber: Material = game.material(Color("262a32"),.83)
		var low: float = pose.origin.y+box.position.y
		var side := minf(.62,box.size.x*.36)
		var post := box.size.z/2+.07
		for x in [-side,side]:
			game.primitives.box(frame,Vector3(x,low/2+.20,-post),Vector3(.07,low+.20,.07),steel)
			game.primitives.box(frame,Vector3(x,low-.045,-.03),Vector3(.07,.07,box.size.z+.10),steel)
			game.primitives.box(frame,Vector3(x,low-.005,0),Vector3(.09,.01,box.size.z*.8),pad)
			game.primitives.box(frame,Vector3(x,.14,-post-.35),Vector3(.07,.07,.76),steel)
			for z in [-post-.66,-post-.02]:
				game.primitives.box(frame,Vector3(x,.06,z),Vector3(.05,.12,.12),rubber)
		for at in [Vector3(0,.14,-post-.70),Vector3(0,low+.26,-post)]:
			game.primitives.box(frame,at,Vector3(side*2+.07,.06,.06),steel)
		_solid(frame,Vector3(0,.12,-post-.35),Vector3(side*2+.10,.24,.80))
		frame.basis = turn
		frame.set_meta("under",turn*Vector3(box.get_center().x,0,box.get_center().z))
	var fork: AnimatableBody3D = stands[key]
	fork.visible = true
	fork.collision_layer = PhysicsLayers.WORLD
	fork.global_position = (pose.origin+fork.get_meta("under"))*Vector3(1,0,1)

## Why the chest can't leave yet: a piece still stands on its fork.
func waiting() -> String:
	for sid in game.runtime.definition(BASE).slots:
		var slot: Dictionary = game.model.slot_definition(BASE,sid)
		if slot.has("start_offset") and game.model.assemblies[BASE].slots.get(sid,"")!="" and not made.has("seat_"+sid):
			return "Push in the "+str(slot.label).to_lower()
	return ""

func _amount(key: String) -> float:
	return 1.0 if made.has(key) else smoothstep(0,1,stroke) if turning==key else 0.0

func _spread() -> float:
	return 0.0 if made.has(JOIN) else 1.02*(1.0-stroke) if turning==JOIN else 1.02

func _pose(id: String, sid: String) -> Transform3D:
	var pose: Transform3D = game.runtime.local_slot_pose(id,sid,false)
	var recipe: Dictionary = recipes[id]
	if id==slung and sid in recipe.sling.frame:pose.origin.z -= rise
	pose.origin.x += float(recipe.sides.get(sid,0))*_spread()
	if id=="belly_rails":pose = _slide(pose,sid,recipe)
	if id=="belly_panel" and sid.begins_with("CH-977-G") and game.model.assemblies[id].parent==BASE:
		var turn := smoothstep(.72,1,_amount("seat_belly_panel"))
		pose.basis = Basis(Vector3.UP,PI*.5*turn)*pose.basis
	if not recipe.moves.has(sid):return pose
	var move: Array = recipe.moves[sid]
	if made.has(move[0]):return pose
	var left := 1.0-stroke if turning==move[0] else 1.0
	var way := AssemblyRuntime.vec(move[1])
	var axis := way.normalized()
	var verb: String = recipe.trials[move[0]].verb
	if move[0]=="plate_bar":
		pose.origin += Vector3(0,-.01,.00375)*sin(PI*left)
	elif verb=="Turn":
		pose.basis = Basis(axis,-left*PI/2)*pose.basis
		pose.origin += axis*.012*left
	elif verb in ["Screw in","Tighten"]:
		pose.basis = Basis(axis,left*TAU)*pose.basis
		pose.origin += axis*.018*left
	else:
		pose.origin += way.limit_length(.32 if move[0] in ["plate_middle","plate_fixed","plate_shaft"] else .075)*left
	return pose

## `solids` false leaves the refresh of the body's solids to the caller, who has more to show.
func _show(id: String, solids := true) -> void:
	if id==BASE:
		if game.model.assemblies.hatch_frame.parent==BASE:
			game.equipment.get_equipment("hatch_drive").close_to(_amount("close_hatch"))
		for sid in game.runtime.assembly_slots(BASE):
			if game.model.assemblies[BASE].slots[sid]=="" or not game.model.slot_definition(BASE,sid).has("start_offset"):continue
			game.runtime.node(sid).global_transform = game.runtime.mount_pose(BASE,sid,sid)
			if sid=="belly_panel":
				for mesh in game.runtime.node(sid).get_children():
					var pin: String = mesh.get_meta("slot_id","")
					if mesh is MeshInstance3D and pin.begins_with("CH-977-G"):mesh.transform = _pose(sid,pin)
		if turning=="slack":game.equipment.get_equipment("hatch_drive").refresh_rig()
		if turning=="belly_down" or made.has("belly_down"):_show("belly_rails",solids)
		_lay()
		return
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
	elif solids:game.refresh_assembly_collision(id)
	if id==FRONT:_lay()

func _next(id: String) -> String:
	for key in recipes[id].trials:
		if not made.has(key):return key
	return ""

func _ready_for(id: String, key: String) -> bool:
	if key=="pair_backs" and not made.has("plate_e3"):return false
	if key.is_empty() or (turning!="" and turning!=key):return false
	var trial: Dictionary = recipes[id].trials[key]
	if key=="close_hatch" and not game.equipment.get_equipment("service_crane").manual_proves({"task":"mount_hatch_frame","phase":"released"}):return false
	if trial.get("forks",false):
		if game.model.assemblies[trial.target].location!="support:"+trial.target+"_forks":return false
		if not game.equipment.get_equipment("service_crane").manual_proves({"task":"lift_"+trial.target,"phase":"released"}):return false
	if trial.has("released") and not game.equipment.get_equipment("service_crane").manual_proves({"task":trial.released,"phase":"released"}):return false
	for first in trial.get("after",[]):
		if not game.model.milestone(first.owner,first.milestone):return false
	for sid in trial.requires:
		if game.model.assemblies[id].slots[sid]=="":return false
	return true

func controls() -> Array[Dictionary]:
	var result: Array[Dictionary] = []
	for id in recipes:
		var key := _next(id)
		if not _ready_for(id,key):continue
		var trial: Dictionary = recipes[id].trials[key]
		if id==BASE:
			var body: Node3D = game.runtime.node(trial.target)
			for grip in body.get_children():
				if not grip is MeshInstance3D:continue
				var sid: String = grip.get_meta("slot_id","")
				if not sid.begins_with(trial.get("grip","CH-981")):continue
				var clear: Array = trial.get("through",[trial.target]).map(game.runtime.node)
				if game.model.assemblies[trial.target].parent==BASE:
					# The chest's one collision body holds the piece as plain boxes: judge what the player sees.
					grip.set_meta("sight_build",BASE)
					clear = [grip]
					if stands.has(str(trial.target)+"_fork"):clear.append(stands[trial.target+"_fork"])
				result.append(control_entry(grip,key,trial.label,.12,{"point":grip.global_transform*AssemblyRuntime.vec(trial.get("grip_at",[0,0,0])),
					"allowed":clear,"allow_body_hit":true,"on_build":id,"on_work":true,
					"outline":true,"input":"drag","drag_verb":trial.verb}))
			continue
		if trial.verb=="Raise":continue
		for mesh in game.runtime.node(id).get_children():
			if not mesh is MeshInstance3D or mesh.get_meta("slot_id","")!=trial.target:continue
			var point: Vector3 = game.components.slot_point(id,trial.target)
			if key=="plate_pull0":
				# Exposed end of the bottom strap, clear of the roller channel.
				point.x -= .051
			if key=="rail_return":
				point += Vector3(0,-.026,.00975)
				preload("res://scripts/equipment_button.gd").set_hold_handler(mesh,_return_rails)
				result.append(control_entry(mesh,key,"Thumb tab",.075,{"point":point,"verb":"Hold",
					"allowed":[game.assembly_node(id)],"on_build":id,"on_work":true,"outline":true}))
				continue
			if key==JOIN:point.z += .545
			# The four folded plates are gripped at the upper lip.
			if key=="roof_r1":point.y += .125
			if key=="roof_n2":point.y += .33
			if trial.verb in ["Hook on","Unhook"]:
				point = hoist.hook() if id==slung else _apex(id)
				result.append(control_entry(strap_eye,key,"Straps",.12,{"point":point,"outline":true,
					"allowed":[hoist.body,game.assembly_node(id)],"allow_body_hit":true,
					"on_build":id,"on_work":true,"input":"drag","drag_verb":trial.verb}))
				continue
			var extra := {"point":point,"on_build":id,"on_work":true,"allowed":[game.assembly_node(id)],
				"outline":true,"input":"drag","drag_verb":trial.verb}
			if key=="plate_pull0":
				mesh.set_meta("sight_build",id)
				extra.allowed = [mesh]
				extra.allow_body_hit = true
			result.append(control_entry(mesh,key,game.runtime.definition(id).slots[trial.target].label,.065,extra))
	return result

func refresh_ghost() -> void:
	var guide = game.get("manual_control_guidance")
	if guide!=null and guide.machine==self:
		for entry in manual_control_entries(guide.objective):
			if not entry.has("on_build"):
				clear_arrows()
				return
			var verb: String = recipes[entry.on_build].trials[entry.action].verb
			show_arrows(entry.point,Vector2.DOWN if verb in ["Tap","Drive","Press","Pull"] else Vector2.RIGHT,
				verb in ["Turn","Tighten","Screw in"],false)
			return
	clear_arrows()

func action_error(action: String) -> String:
	for id in recipes:
		if _next(id)!=action or not _ready_for(id,action):continue
		return _hook_error(id,action)
	return "Finish the fittings"

func drag(action: String, motion: Vector2, reset := false) -> void:
	if reset or not action_error(action).is_empty():return
	for id in recipes:
		if _next(id)!=action:continue
		turning = action
		var distance := 440 if action in [JOIN,"plate_pull0"] else 115
		if id==BASE:distance = 640 if action.begins_with("push_") or action.begins_with("seat_") or action=="belly_down" else 360
		stroke = minf(1,stroke+motion.length()/distance)
		if stroke>=1:work(id,action)
		elif action=="pair_backs":_lay()
		else:_show(id)

func work(id: String, key: String) -> void:
	if key!=_next(id) or not _ready_for(id,key):return
	if key=="pair_backs":
		if not game.model.install_supported(id,"back_left","back_left","back_left_stand").ok:return
		game.runtime.mount(id,"back_left","back_left")
	if key.begins_with("push_intake_"):
		var owner := key.trim_prefix("push_")
		var result: Dictionary = game.model.install_supported(BASE,owner,owner,owner+"_forks")
		if not result.ok:return
		game.runtime.mount(BASE,owner,owner)
		game.refresh_assembly_collision(BASE)
	made[key] = true
	turning = ""
	stroke = 0
	_sync_hook()
	_show(id)
	_lay()
	if key.begins_with("seat_"):game.refresh_assembly_collision(id)
	game.components.invalidate_candidate_geometry()

## The roof's lower lip hangs over the edge of the empty hatch trestles beside it, up to its first centimetres of lift.
func source_rests() -> Array[RID]:
	var rests: Array[RID] = hardware.duplicate()
	var beside: Node = game.runtime.node("chest_gear")
	if is_instance_valid(beside):rests.append(beside.get_rid())
	return rests

func source_error(uid: String = "") -> String:
	if uid=="back_right" and not made.has("pair_backs"):return "Spread the plates"
	if uid.begins_with("intake_"):
		if game.model.assemblies[FRONT].parent!=BASE:return "Hang the front"
		for sid in game.runtime.definition(BASE).slots[uid].requires:
			if game.model.assemblies[BASE].slots[sid]=="":return "Fit the bolts"
			if game.equipment.get_equipment("thread_wind").home.get(BASE+"."+sid,1.0)<1:return "Tighten the bolts"
	if uid==TOP and not made.has("close_hatch"):return "Close the hatch"
	var first: String = recipes[BASE].gates.get(uid,"")
	if first!="" and not made.has(first):return ask(first,command_label(first))
	if recipes.has(uid) and _next(uid)!="":return "Finish the armour"
	return ""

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
			if id==BASE:return trial.verb+" "+trial.label
			return trial.verb+" "+game.runtime.definition(id).slots[trial.target].label
	return ""

func manual_effect(_objective: Dictionary) -> Dictionary:return {"unproven":true}
func manual_proves(condition: Dictionary) -> bool:
	var id: String = condition.get("owner","")
	var key: String = condition.get("turned","")
	return recipes.has(id) and recipes[id].trials.has(key) and made.has(key)
func manual_state() -> Dictionary:return made.duplicate()
func manual_control_entries(objective: Dictionary) -> Array[Dictionary]:
	var key: String = objective.get("command","")
	for id in recipes:
		if not recipes[id].has("sling") or _next(id)!=key:continue
		var sling: Dictionary = recipes[id].sling
		if key==sling.raised:return [_hoist_entry("pump")]
		var error := _hook_error(id,key)
		if error=="Align the hook":return [_hoist_entry("push")]
		if error=="Raise the hook":return [_hoist_entry("pump")]
		if error=="Lower the hook":return [_hoist_entry("lower")]
	return controls().filter(func(entry):return entry.action==key)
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
				var trial: Dictionary = recipes[id].trials[key]
				for sid in trial.requires:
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
	# A load mounts every build before this knows which strokes are made. The front
	# hangs by a side that starts 1.02 m out: seat it again now its halves are together.
	for id in recipes:
		var build: Dictionary = game.model.assemblies[id]
		if not build.parent.is_empty() and id!=BASE:game.runtime.mount(build.parent,build.parent_slot,id)
	_sync_hook()
	_lay()
	_lay.call_deferred()  # the chest lift may still move the chest
	# Many of them hang on one body, whose solids are looked over once.
	var bodies := {}
	for id in recipes:
		_show(id,false)
		bodies[game.model.top_level(id)] = true
	for root in bodies:game.refresh_assembly_collision(root)
	game.components.invalidate_candidate_geometry()

# Two webbing loops support the frame while the skins go underneath.
# The pump and valve remain the floor hoist's. The straps only allow a
# vertical lift at this stand. Attachment follows the saved manual strokes.
var hoist: Node
var previous_fixture: Node
var straps: MultiMeshInstance3D
var strap_eye: MeshInstance3D
var slung := ""
var rise := 0.0

func _apex(id: String) -> Vector3:
	return game.assembly_node(id).global_position+Vector3(0,1.02,.65)

func _hook_error(id: String, key: String) -> String:
	if not recipes[id].has("sling"):return ""
	var sling: Dictionary = recipes[id].sling
	if key==sling.hook:
		if hoist.load_uid!="" or hoist.carrying_fixture():return "Hook occupied"
		var off: Vector3 = hoist.hook()-_apex(id)
		if Vector2(off.x,off.z).length()>.09:return "Align the hook"
		if off.y<-.13:return "Raise the hook"
		if off.y>.002:return "Lower the hook"
	if key==sling.release and rise>.001:return "Lower the hook"
	return ""

func _hoist_entry(action: String) -> Dictionary:
	if action=="push":return hoist.entry_for("bar")
	var node: Node3D = hoist.parts.Handle if action=="pump" else hoist.parts.Knob
	return hoist.control_entry(node,action,"Floor hoist",.09,{"outline":true,"allowed":[hoist.body],
		"point":node.to_global(Vector3.UP*.47) if action=="pump" else node.global_position})

func _sync_hook() -> void:
	var waiting := ""
	var load := ""
	for id in recipes:
		if not recipes[id].has("sling"):continue
		var sling: Dictionary = recipes[id].sling
		if _next(id)==sling.hook:waiting = id
		if made.has(sling.hook) and not made.has(sling.release):load = id
	if load!=slung:
		if load=="":
			hoist.fixture = previous_fixture
			rise = 0
		elif slung=="":
			previous_fixture = hoist.fixture
			hoist.fixture = self
		slung = load
	straps.visible = waiting!="" or attached()
	if attached():pose_load()
	elif waiting!="":_loops(waiting,_apex(waiting))

func _loops(id: String, top: Vector3) -> void:
	strap_eye.global_position = top-Vector3.UP*.045
	top -= Vector3.UP*.098
	var side: float = recipes[id].sling.side
	for i in 2:
		var base: Vector3 = game.assembly_node(id).global_position+Vector3((-.475 if i==0 else .47)*side,rise+.048,.65)
		var span := .16 if i==0 else .025
		var way := PackedVector3Array([top])
		for pair in [Vector2(-span,.08),Vector2(-span,-.025),Vector2(span,-.025),Vector2(span,.08)]:
			way.append(base+Vector3(pair.x,pair.y,0))
		way.append(top)
		straps.lay(i,way,Vector3.BACK)

func transferring() -> bool:return attached()
func attached() -> bool:return slung!=""
func mass() -> float:return 229.0
func frame_rid() -> RID:return game.assembly_node(slung).get_rid()
func hoist_error(action: String) -> String:
	if action=="push":return "Unhook the straps"
	if action=="lower" and made.has(recipes[slung].sling.raised) and not _ready_for(slung,recipes[slung].sling.release):
		return "Fit the skins"
	return ""

func drop_room() -> float:return rise
func lower_error() -> String:return "Unhook the straps"

func add_load_hulls(hulls: Array, _at: Transform3D, change: float) -> void:
	var centre: Vector3 = game.assembly_node(slung).global_position+Vector3.UP*(rise+change+.40)
	var pose := Transform3D(Basis.IDENTITY,centre)
	hulls.append([Vector3(1.38,.74,2.41),pose,pose])

func pose_load() -> void:
	var next := maxf(0,hoist.height-_apex(slung).y)
	_loops(slung,hoist.hook())
	if is_equal_approx(next,rise):return
	rise = next
	_show(slung)
	var key: String = recipes[slung].sling.raised
	if rise>=.49 and _next(slung)==key:work(slung,key)

# Pull down the slope. The rubber picks up the middle runner halfway.
# Hold the tab to keep both square bolts retracted on the return.
func _return_rails(held: bool, delta: float) -> void:
	if not held or not action_error("rail_return").is_empty():return
	turning = "rail_return"
	stroke = minf(1,stroke+delta/.95)
	if stroke>=1:work("belly_rails",turning)
	else:_show("belly_rails")

func _slide(pose: Transform3D, sid: String, recipe: Dictionary) -> Transform3D:
	var amount := 0.0
	if turning=="plate_pull0":amount = stroke
	elif turning=="rail_return":amount = 1-stroke
	elif made.has("plate_pull0") and not made.has("rail_return"):amount = 1
	elif made.has("belly_down"):amount = 1
	elif turning=="belly_down":amount = stroke
	if amount<=0:return pose
	var travel := _drop(int(recipe.slides.get(sid,0)),amount)
	pose.origin += Vector3(0,-1,.375)*travel
	if sid.begins_with("CH-965__"):
		pose.basis = Basis(Vector3.RIGHT,travel/.0135)*pose.basis
	if sid.begins_with("CH-970-B__"):
		pose.basis = Basis(Vector3.RIGHT,-.8*amount/.038)*pose.basis
	var release := minf(1,minf(amount,1-amount)*40)
	if sid.begins_with("CH-972__") or sid.begins_with("D-06025__"):
		pose.origin.z += .010*release
	if sid.begins_with("CH-973-") or sid.begins_with("D-04030__"):
		var pivot := Vector3(0,-.156,.118)
		var turn := Basis(Vector3.RIGHT,-.10*release)
		pose.origin = pivot+turn*(pose.origin-pivot)
		pose.basis = turn*pose.basis
	return pose

## How far a belly plate hangs down: the bottom one first, the middle one from halfway.
func _drop(lot: int, amount: float) -> float:
	return .8*amount if lot==2 else maxf(0,.8*amount-.4) if lot==1 else 0.0

func release_error(uid: String = "") -> String:
	if uid==TOP and game.model.assemblies[TOP].parent==BASE:
		var wind: Node = game.equipment.get_equipment("thread_wind")
		for sid in game.runtime.definition(BASE).milestones.get("roof_secured",[]):
			if wind.home[BASE+"."+sid]<1:return "Tighten the bolts"
	return ""

func _landing(sid: String) -> Transform3D:
	var spec: Dictionary = game.model.slot_definition(BASE,sid)
	var offset := AssemblyRuntime.vec(spec.start_offset)
	var amount := _amount("seat_"+sid)
	if sid=="belly_rails":
		# In above the floor edge, a little past it, then down over it.
		offset = Vector3(0,offset.y,lerpf(offset.z,.01125,minf(1,amount/.9))) if amount<.9 else Vector3(0,offset.y,.01125)*(1-amount)/.1
	elif sid.begins_with("belly_") and sid!="belly_panel":
		var lip := Vector3(0,.015,-.005625)
		offset = offset.lerp(lip,minf(1,amount/.85)) if amount<.85 else lip*(1-amount)/.15
		var down := 1.0 if made.has("belly_down") else stroke if turning=="belly_down" else 0.0
		offset += Vector3(0,-1,.375)*_drop({"belly_bottom":2,"belly_middle":1}.get(sid,0),down)
	elif sid=="belly_panel":offset *= 1-minf(1,amount/.72)
	else:offset *= 1-amount
	return game.runtime.local_slot_pose(BASE,sid,false).translated(offset)
