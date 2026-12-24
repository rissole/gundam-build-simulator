extends "res://scripts/equipment.gd"
## Captive telescopic transport bridges. Retention enables their local handles;
## only arriving at the engaged stop locks a joint. Every side is independent.
## Each brace is slid by hand (rig redesign ⑧): a grab handle on its sliding
## shoe (rig kit, light), held with E and carried along the joint; the last
## 5 cm snap home and the lock pin pops in. The stage runner still requests
## engage:/stow: strokes.
const Sweep = preload("res://scripts/motion_sweep.gd")
const Codec = preload("res://scripts/pose_codec.gd")
## Draws each brace; the pieces here are its solids only.
const HolderLook = preload("res://scripts/leg_holder_look.gd")
var fixtures: Array[Dictionary] = []
var moving = false
var active = ""
var blocked_reason = ""
var kit: RigControls
## The shoe snaps home over its last 5 cm (leg.md ⑧).
const SNAP_M := .05
## Stroke fractions per second while a hand carries a shoe (the kit caps the
## hand itself at its light speed).
const HAND_RATE := 3.0
## Each joint's hardware a brace waits for, and its braces' name in plurals.
const FASTEN := {"ankle":"Fasten the ankle flange first.","knee":"Fasten the knee axle cap first.","beam":"Fasten the beam flange first."}
const PAIR := {"ankle":"ankle braces","knee":"knee braces","beam":"beam flange braces"}

static func command_ids(specs: Array) -> Array:
	var result: Array = []
	for owner in ["left_leg","right_leg"]:
		for spec in specs:
			for side in ["outboard","inboard"]:result.append("engage:"+owner+":"+spec.key+":"+side)
	return result

func setup(workshop: Node) -> void:
	game = workshop;equipment_id = "joint_restraints"
	var look := HolderLook.new()
	kit = RigControls.new();add_child(kit);kit.setup(game,self)
	for owner in ["left_leg","right_leg"]:
		if not game.model.assemblies.has(owner):continue
		for spec in preload("res://scripts/hangar_layout.gd").layout().restraints:
			for side in ["outboard","inboard"]:
				var root = Node3D.new();root.name = owner+"_"+spec.key+"_"+side;add_child(root)
				var sign_x = -1 if side=="outboard" else 1
				var fixture = {"id":owner+":"+spec.key+":"+side,"owner":owner,"spec":spec,"side":side,"node":root,"pieces":[],"progress":0.0,"goal":0.0,"locked":false,"posed":-1.0,"physics_pose":null,"dirty":true}
				for piece in spec.pieces:
					if signf(piece.position[0])!=sign_x:continue
					var body := StaticBody3D.new();root.add_child(body)
					var shape := CollisionShape3D.new();shape.shape = BoxShape3D.new();shape.shape.size = AssemblyRuntime.vec(piece.size);body.add_child(shape)
					body.set_meta("brace_id",fixture.id)
					body.set_meta("player_name",str(spec.key)+" brace")
					fixture.pieces.append({"spec":piece,"body":body})
				# The handle rides on the sliding shoe, its plate bolted to the lock
				# link's outer face (left-leg frame): its path runs the shoe's stroke
				# 0.06 off that face.
				for piece in spec.pieces:
					if piece.id=="RigidLockLink":fixture["handle_x"]=absf(float(piece.position[0]))+float(piece.size[0])/2+.06
				var mount := Node3D.new();mount.name = "BraceHandleMount";root.add_child(mount)
				var out_x: float = (-1.0 if side=="outboard" else 1.0)*(-1.0 if owner=="right_leg" else 1.0)
				mount.position = Vector3(out_x*float(fixture.handle_x),0,-.5)
				fixture["mount"] = mount
				fixture["kit_id"] = "brace_"+owner+"_"+str(spec.key)+"_"+side
				look.dress_brace(fixture)
				fixtures.append(fixture)
				kit.add({"id":fixture.kit_id,"type":"grab","form":"brace","out":Vector3(out_x,0,0),"inset":.06,"label":_label(fixture),"mount":mount,"weight":"light","radius":.11,
					"path":[Vector3(0,float(spec.parked_y),0),Vector3(0,float(spec.moving_y),0)],"lock":1.0,
					"manual_command":"engage:"+fixture.id,"allowed":[game.runtime.node(owner)],"allow_body_hit":true,
					"stand_fn":_brace_stand.bind(fixture)})
	game.model.changed.connect(sync)
	sync()

func _fixture(id: String) -> Dictionary:
	for fixture in fixtures:
		if fixture.id==id:return fixture
	return {}

## Braces start on real crane stock, never the empty logical leg. Installed roots
## become direct leg children, so rail release and later mounting keep them.
func sync() -> void:
	var crane = game.equipment.get_equipment("service_crane")
	for fixture in fixtures:
		var spec: Dictionary=fixture.spec
		var fitted: bool=not game.model.assemblies[fixture.owner].slots[spec.attachment].is_empty()
		var parent: Node3D = game.runtime.node(fixture.owner) if fitted else null
		var pose = Transform3D.IDENTITY
		if not fitted and crane!=null:
			var uid: String=game.model.slot_definition(fixture.owner,spec.attachment).pose_source
			parent=crane.stock_bodies.get(uid)
			pose=game.runtime.local_slot_pose(fixture.owner,spec.attachment).affine_inverse()
		if parent!=null:
			if fixture.node.get_parent()!=parent:fixture.node.reparent(parent,false)
			if not fixture.node.transform.is_equal_approx(pose):fixture.node.transform=pose
		fixture.node.visible=parent!=null
		_pose(fixture)
	sync_pose()

func _piece_pose(fixture: Dictionary, piece: Dictionary, progress: float) -> Dictionary:
	var spec: Dictionary=fixture.spec
	var point = AssemblyRuntime.vec(piece.position)
	var size = AssemblyRuntime.vec(piece.size)
	var moving_y: float=lerpf(spec.parked_y,spec.moving_y,progress)
	if piece.id=="RigidLockLink":
		point.y=(moving_y+float(spec.fixed_y))*.5
		size.y=absf(moving_y-float(spec.fixed_y))+.24
	elif HolderLook.rides_shoe(spec,piece):point.y+=moving_y-float(spec.moving_y)
	if piece.get("sprung",false):point.z-=HolderLook.plunge(spec,moving_y)
	if fixture.owner=="right_leg":point.x=-point.x
	return {"point":point,"size":size}

func _pose(fixture: Dictionary) -> void:
	HolderLook.pose_brace(fixture)
	for piece in fixture.pieces:
		var layer=1 if fixture.node.visible else 0
		if piece.body.collision_layer!=layer:piece.body.collision_layer=layer
	if fixture.posed==fixture.progress:return
	fixture.posed=fixture.progress;fixture.dirty=true
	for piece in fixture.pieces:
		var at = _piece_pose(fixture,piece.spec,fixture.progress)
		piece.body.position=at.point;piece.body.get_child(0).shape.size=at.size
		piece.body.collision_layer=PhysicsLayers.WORLD if fixture.node.visible else 0

func sync_pose() -> void:
	for fixture in fixtures:
		var pose: Transform3D=fixture.node.global_transform
		if not fixture.dirty and fixture.physics_pose!=null and fixture.physics_pose.is_equal_approx(pose):continue
		fixture.physics_pose=pose;fixture.dirty=false
		for piece in fixture.pieces:
			piece.body.force_update_transform()
			PhysicsServer3D.body_set_state(piece.body.get_rid(),PhysicsServer3D.BODY_STATE_TRANSFORM,piece.body.global_transform)

## One grab handle per brace, on its shoe: Push slides it home, Pull draws a
## locked or part-slid shoe back.
func controls() -> Array[Dictionary]:
	var result: Array[Dictionary]=[]
	for fixture in fixtures:
		if not fixture.node.visible:continue
		var entry: Dictionary=kit.entry_for(fixture.kit_id)
		if entry.is_empty():continue
		entry.control_id=fixture.id
		entry.verb="Pull" if fixture.locked else "Push"
		result.append(entry)
	return result

## The brace's name on its handle and in its manual row: "Outer ankle brace".
func _label(fixture: Dictionary) -> String:
	return ("Outer " if fixture.side=="outboard" else "Inner ")+str(fixture.spec.label).to_lower()
func _subject(fixture: Dictionary) -> String:return _label(fixture)
func manual_commands() -> Array:return command_ids(preload("res://scripts/hangar_layout.gd").layout().restraints)
func command_label(action: String, _task: String="") -> String:return "pull it back" if action.begins_with("stow:") else "slide it home"
func manual_subject(objective: Dictionary) -> String:
	var fixture = _fixture(str(objective.get("command","")).trim_prefix("engage:"))
	return _subject(fixture) if not fixture.is_empty() else ""
func manual_hint(_objective: Dictionary) -> String:return ""
## The runner names a stroke (engage:/stow:); the player's control is the handle.
func control_action(action: String) -> String:
	var fixture = _fixture(action.substr(action.find(":")+1))
	return "kit:"+str(fixture.kit_id) if (action.begins_with("engage:") or action.begins_with("stow:")) and not fixture.is_empty() else action
## The shoe at its engaged stop, shown once the player holds or aims at the
## handle (the marker finds the handle first).
func manual_target(objective: Dictionary) -> Variant:
	var fixture = _fixture(str(objective.get("command","")).trim_prefix("engage:"))
	if fixture.is_empty() or not fixture.node.visible or fixture.locked:return null
	var bounds = null
	for piece in fixture.pieces:
		if not HolderLook.rides_shoe(fixture.spec,piece.spec):continue
		var at: Dictionary=_piece_pose(fixture,piece.spec,1.0)
		var box: AABB=fixture.node.global_transform*AABB(at.point-at.size/2,at.size)
		bounds=box if bounds==null else bounds.merge(box)
	return manual_target_after_control(objective,bounds)
func manual_state() -> Dictionary:
	var result: Dictionary={}
	for fixture in fixtures:result[fixture.id]=fixture.locked
	return result
func manual_effect(objective: Dictionary) -> Dictionary:return {str(objective.command).trim_prefix("engage:"):true}
## Slot state gates: stowing unlocks a brace, engaging locks it. The handle
## goes the way it can: back once locked, home otherwise.
func action_effect(action: String) -> Dictionary:
	if action.begins_with("kit:"):
		var fixture=_by_kit(action.trim_prefix("kit:"))
		return {} if fixture.is_empty() else {fixture.id:not fixture.locked}
	if action.begins_with("stow:"):return {action.trim_prefix("stow:"):false}
	if action.begins_with("engage:"):return {action.trim_prefix("engage:"):true}
	return {}

func _supported(owner: String) -> bool:
	var rail = game.equipment.get_equipment("leg_rail")
	return game.model.assemblies[owner].location=="support:leg_holder" and rail!=null and rail.supports_construction(owner)

func action_error(action: String) -> String:
	if action.begins_with("kit:"):return kit_error(action.trim_prefix("kit:"),0)
	return _brace_error(action,false)

## `hand`: the handle in hand may keep carrying its own shoe mid-stroke.
func _brace_error(action: String, hand: bool) -> String:
	if not action.begins_with("engage:") and not action.begins_with("stow:"):return "Unknown brace control."
	var fixture = _fixture(action.substr(action.find(":")+1))
	if fixture.is_empty():return "Unknown brace handle."
	if game.paused:return "Resume before operating a brace."
	var carrying: bool=hand and active==fixture.id
	if moving and not carrying and (active!=fixture.id or blocked_reason.is_empty()):return "Wait for the brace to reach its stop."
	var rail = game.equipment.get_equipment("leg_rail")
	# Raised or rolled, the leg is at its station: it only has to come down.
	if rail!=null and rail.active_assembly==fixture.owner and not rail.lower_next().is_empty():return rail.lower_next()
	if action.begins_with("stow:"):
		# The braces carry the joint to the hip and back: only the leg back at
		# its build station, its foot clamp in, lets them go (an unlock on the
		# way to the dock would leave the cart and tower refusing).
		if not _supported(fixture.owner):return "Return the "+fixture.owner.replace("_"," ")+" to the build station first."
		if rail!=null and rail.tailstock_state()=="hold":return "Push the foot clamp in first."
	if not _supported(fixture.owner):return "Return the leg rig to build height first."
	if action.begins_with("engage:") and not game.model.milestone(fixture.owner,fixture.spec.milestone):return _fasten_error(fixture)
	var crane = game.equipment.get_equipment("service_crane")
	if crane!=null and crane.moving:return "Stop the crane before operating a brace."
	# The upper yoke contacts the beam at Y6.10; a bare fork stops at Y5.92.
	# Until the beam is retained, its knee bridge can only open under the crane.
	if action.begins_with("stow:") and fixture.spec.key=="knee" and not game.model.milestone(fixture.owner,"spar_secured"):
		var supported: bool=crane!=null and crane.has_method("attached_count") and crane.load_owner==fixture.owner and crane.slot=="fork" and crane.station=="receiver" and not crane.raised and crane.motion.is_empty() and crane.attached_count()==crane.required_ends
		if not supported:return "Reattach both magnetic connectors first."
	return game.hands.error(equipment_id)

## The joint's hardware still missing; the left knee's stops go on after its cap.
func _fasten_error(fixture: Dictionary) -> String:
	var slots: Dictionary=game.model.assemblies[fixture.owner].slots
	var missing: Array=game.runtime.definition(fixture.owner).milestones[fixture.spec.milestone].filter(func(sid):return str(slots[sid]).is_empty())
	if missing.all(func(sid):return sid.get_slice("/",0).ends_with("_stop")):return "Bolt on both knee stops first."
	return FASTEN.get(str(fixture.spec.key),"Fasten the joint first.")

func request(action: String) -> String:
	var error = action_error(action)
	if not error.is_empty():return error
	var fixture = _fixture(action.substr(action.find(":")+1))
	fixture.goal=0.0 if action.begins_with("stow:") else 1.0
	if fixture.progress==fixture.goal:return ""
	# Unlock at the start of withdrawal; partial travel never proves retention.
	fixture.locked=false;active=fixture.id;moving=true;blocked_reason=""
	return ""

func physics(delta: float) -> void:
	sync()
	if not moving or game.paused:return
	var fixture = _fixture(active)
	var next: float=move_toward(fixture.progress,fixture.goal,delta*(HAND_RATE if fixture.get("hand",false) else .8))
	var ahead = EquipmentRegistry.Motion.ahead(fixture.progress,fixture.goal,next-fixture.progress,absf(float(fixture.spec.moving_y)-float(fixture.spec.parked_y)))
	blocked_reason=motion_error(fixture,fixture.progress,ahead)
	if not blocked_reason.is_empty():return
	motion_obstruction={};fixture.progress=next;_pose(fixture);sync_pose()
	if is_equal_approx(next,fixture.goal):
		fixture.progress=fixture.goal;fixture.locked=fixture.goal==1;moving=false;active="";fixture.hand=false
	var rail = game.equipment.get_equipment("leg_rail")
	if rail!=null:rail.articulation_changed()

func motion_error(fixture: Dictionary, from: float, to: float) -> String:
	var excluded: Array[RID]=[]
	# These bridges intentionally seat onto this leg's contact pads and telescope
	# through their own captive sleeves. Unrelated equipment and people stay live.
	Sweep.collect_rids(game.runtime.node(fixture.owner),excluded)
	var shapes_at=func(_pose: Transform3D,t: float) -> Array:
		var result: Array=[]
		for piece in fixture.pieces:
			var at=_piece_pose(fixture,piece.spec,lerpf(from,to,t))
			var shape=BoxShape3D.new();shape.size=at.size
			result.append({"shape":shape,"world":fixture.node.global_transform*Transform3D(Basis.IDENTITY,at.point)})
		return result
	var distance=absf(to-from)*absf(float(fixture.spec.moving_y)-float(fixture.spec.parked_y))
	return EquipmentRegistry.Motion.sweep(self,[{"shapes_at":shapes_at}],maxi(1,ceili(distance/.025)),func(_t):return Transform3D.IDENTITY,excluded).get("error","")

func required_error(owner: String, milestone: String="") -> String:
	for fixture in fixtures:
		if fixture.owner!=owner or (not milestone.is_empty() and fixture.spec.milestone!=milestone):continue
		if game.model.milestone(owner,fixture.spec.milestone) and not fixture.locked:return "Slide the "+_subject(fixture).to_lower()+" home first."
	return ""

## A retained joint keeps crane support until its braces lock.
func detach_error(owner: String, milestone: String = "") -> String:return required_error(owner,milestone)

func busy_reason(subject: String) -> String:
	if moving and subject in ["rail","source_roll","crane"]:return "Wait for the transport brace to lock."
	return ""
func access_error(owner: String) -> String:
	if moving and _fixture(active).owner==owner:return "Wait for the transport brace to reach its stop."
	return ""
func undo(owner: String) -> Dictionary:
	var history: Array=game.model.assemblies[owner].history
	if history.is_empty():return {"handled":false,"error":""}
	for fixture in fixtures:
		if fixture.owner!=owner or (not fixture.locked and fixture.progress==0):continue
		var protected: Array=game.runtime.definition(owner).milestones[fixture.spec.milestone].duplicate()
		protected.append(fixture.spec.attachment)
		if history.back().slot in protected:return {"handled":true,"error":"Pull back the "+str(PAIR.get(str(fixture.spec.key),"braces"))+" first."}
	return {"handled":false,"error":""}
func status_text() -> String:return blocked_reason

# ------------------------------------------------------------------ hand controls (rig_controls.gd)
func _by_kit(id: String) -> Dictionary:
	for fixture in fixtures:
		if str(fixture.get("kit_id",""))==id:return fixture
	return {}
func kit_value(id: String) -> float:
	var fixture=_by_kit(id)
	return 0.0 if fixture.is_empty() else float(fixture.progress)
## Direction +1 slides the shoe home (engage), -1 draws it back (stow).
func kit_error(id: String, direction: int) -> String:
	var fixture=_by_kit(id)
	if fixture.is_empty():return "Unknown brace handle."
	if direction==0:direction=-1 if fixture.locked else 1
	return _brace_error(("engage:" if direction>0 else "stow:")+str(fixture.id),true)
func kit_at_end(id: String, direction: int) -> bool:
	var fixture=_by_kit(id)
	if fixture.is_empty():return false
	return bool(fixture.locked) if direction>0 else float(fixture.progress)<=0.0
func kit_lamp(_id: String) -> int:return 0
## A brace is worked only on its fitted leg; parked with its member on crane
## stock its handle is not in its working place (the geometry review sweeps it
## in the stages that fit it).
func kit_sweepable(id: String) -> bool:
	var fixture=_by_kit(id)
	return not fixture.is_empty() and fixture.node.get_parent()==game.runtime.node(fixture.owner)
## The handle (rig kit brace pull handle) at `progress`, in the brace root's
## frame: for clearance checks against the leg and foot. Its plate's back is on
## the lock link's face (0.06 inboard of the path), its bar 0.053 outboard and
## 0.18 tall across the stroke.
func handle_box(fixture: Dictionary, progress: float) -> AABB:
	var at: Vector3=(fixture.mount as Node3D).position+Vector3(0,lerpf(float(fixture.spec.parked_y),float(fixture.spec.moving_y),progress),0)
	return AABB(at+Vector3(-.06 if (fixture.mount as Node3D).position.x>0 else -.053,-.048,-.09),Vector3(.113,.096,.18))
## The hand's place along the stroke: the shoe chases it through its guarded
## sweep. Within 5 cm of home it runs on and locks; drawn back, it unlocks.
func kit_goal(id: String, value: float) -> void:
	var fixture=_by_kit(id)
	if fixture.is_empty():return
	var stroke: float=maxf(absf(float(fixture.spec.moving_y)-float(fixture.spec.parked_y)),.01)
	var progress: float=float(fixture.progress)
	var goal: float=clampf(value,0.0,1.0)
	# Inside the last 5 cm the shoe runs home and stays: a locked shoe ignores a
	# hand that wavers within that zone (no lock chatter). The kit steps its goal
	# from the shoe at the hand's speed, so the hand's own place decides.
	var snap: float=1.0-SNAP_M/stroke
	var want: float=float(kit.grab.get("want",goal)) if kit.held_id()==id else goal
	if fixture.locked and want>=snap:return
	if goal>=snap and not fixture.locked:goal=1.0
	if absf(goal-progress)<=.0005:
		# Let go (or held still): the shoe stops where it is, any hold cleared.
		if active==fixture.id and fixture.get("hand",false):fixture.goal=progress;moving=false;active="";fixture.hand=false;blocked_reason=""
		return
	if not kit_error(id,1 if goal>progress else -1).is_empty():return
	if goal<progress:fixture.locked=false
	fixture.goal=goal;fixture.hand=true;active=fixture.id;moving=true;blocked_reason=""

## Where a person works a brace handle: beside the leg, outward from it, on the
## first surface a person fits on (the table top or a walkway deck) with the
## handle in reach and sight from a standing or crouching eye.
func _brace_stand(fixture: Dictionary) -> Vector3:
	var grip: Vector3=kit.grip_point(fixture.kit_id)
	var frame: Basis=fixture.node.global_transform.basis
	var outward: Vector3=frame.x*signf((fixture.mount as Node3D).position.x);outward.y=0
	var along: Vector3=frame.y;along.y=0
	outward=outward.normalized() if outward.length()>.01 else Vector3.RIGHT
	along=along.normalized() if along.length()>.01 else Vector3.BACK
	var space: PhysicsDirectSpaceState3D=get_world_3d().direct_space_state
	var capsule:=PhysicsShapeQueryParameters3D.new();var shape:=CapsuleShape3D.new();shape.radius=.26;shape.height=1.7;capsule.shape=shape
	var excluded: Array[RID]=[]
	if game.get("player")!=null:excluded.append(game.player.get_rid())
	capsule.exclude=excluded
	for d in [.45,.7,.95,1.2]:
		for a in [0.0,.4,-.4]:
			var p: Vector3=grip+outward*d+along*a
			var probe:=PhysicsRayQueryParameters3D.create(Vector3(p.x,grip.y+1.2,p.z),Vector3(p.x,-.5,p.z))
			probe.exclude=excluded
			var hit: Dictionary=space.intersect_ray(probe)
			if hit.is_empty() or float(hit.normal.y)<.7 or not _walk_surface(hit.collider,hit.position):continue
			var foot: Vector3=hit.position
			capsule.transform=Transform3D(Basis.IDENTITY,foot+Vector3(0,.87,0))
			if not space.intersect_shape(capsule,1).is_empty():continue
			for eye in [1.63,.93]:
				var from: Vector3=foot+Vector3(0,eye,0)
				if from.distance_to(grip)<=float(game.REACH) and game.targeting.can_see(grip,[game.runtime.node(fixture.owner)],true,.065,from):
					return foot+Vector3(0,.05,0)
	# None found: no fallback guess (the geometry review and tests see INF).
	return Vector3.INF

## Where a person walks: the hangar floor, the transfer table and the leg rig's
## walkway decks, leaves and stairs (not a cart, beam or leg top).
func _walk_surface(collider: Object, at: Vector3) -> bool:
	if at.y<=.08:return true
	var layout=game.get("leg_layout")
	var cradle=layout.cradle if layout!=null and layout.get("cradle")!=null else null
	return cradle!=null and collider is CollisionObject3D and cradle.walk_surface(collider)

## Registry snapshots moving braces at their last stop. Lock evidence itself
## stays false throughout partial travel, including withdrawal.
func capture() -> Dictionary:
	var locked: Dictionary={}
	for fixture in fixtures:locked[fixture.id]=fixture.locked
	return {"version":1,"locked":locked}
func validate(data: Variant, candidate: AssemblyModel=null, _world: Dictionary={}) -> Array[String]:
	if not Codec.same_keys(data,["version","locked"]) or data.version!=1 or not Codec.same_keys(data.locked,manual_state().keys()):return ["Invalid transport brace snapshot."]
	var model: AssemblyModel=game.model if candidate==null else candidate
	for fixture in fixtures:
		if not data.locked[fixture.id] is bool:return ["Invalid transport brace lock."]
		if data.locked[fixture.id] and not model.milestone(fixture.owner,fixture.spec.milestone):return ["A locked brace has no retained receiving joint."]
	return []
func apply(data: Dictionary) -> void:
	moving=false;active="";blocked_reason="";motion_obstruction={}
	for fixture in fixtures:
		fixture.locked=bool(data.locked[fixture.id]);fixture.progress=1.0 if fixture.locked else 0.0;fixture.goal=fixture.progress
	sync()
