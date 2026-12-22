extends CraneParticipant
## The heavy module rig's frame-up hip equipment (design/torso/hip-build-design.md):
## the side galleries and their stairs, the keel slide, two socket
## turnover stands, the heavy-part rack, the cylinder jig and the hip's captive
## couplings and captive armour screws. One control operates one mechanism.
## Builds on its supports stay owned by the model; this only poses them.
## Coarse boxes until the detailed equipment is modelled.
const Codec = preload("res://scripts/pose_codec.gd")
const Layout = preload("res://scripts/hangar_layout.gd")
const STANDS = ["socket_stand_l","socket_stand_r"]
const COUPLINGS = ["services","cassette_lower","cassette_upper"]
const STAND_SPEED = .25
const SLIDE_SPEED = .5
## Which build each support holds.
const HOLDS = {"socket_stand_l":"socket_l","socket_stand_r":"socket_r","keel_slide":"keel","heavy_rack_yoke":"yaw","heavy_rack_cradle":"lean"}
var stands := {"socket_stand_l":0.0,"socket_stand_r":0.0}
var stand_goals := {"socket_stand_l":0.0,"socket_stand_r":0.0}
var slide: float = 0.0
var slide_goal: float = 0.0
var jig_neutral := false
var jig_clamped := true
var coupled := {"services":false,"cassette_lower":false,"cassette_upper":false}
var moving := false
var blocked_reason := ""
var stand_nodes: Dictionary = {}
var wheel_nodes: Dictionary = {}
var slide_node: Node3D
var slide_lever: MeshInstance3D
var jig_wheel: MeshInstance3D
var jig_clamp: MeshInstance3D
var coupling_nodes: Dictionary = {}
var captive_nodes: Dictionary = {}
## Cartridges on the jig last sync: a barrel laid in a cradle closes its clamp.
var _on_jig: Array = []

func setup(workshop: Node3D, definition: Dictionary) -> void:
	game=workshop;spec=definition;equipment_id="hip_rig"
	var steel: Material=game.material(Color("526970"),.5)
	var dark: Material=game.material(Color("263a43"),.4)
	var yellow: Material=game.material(Color("e8b46b"),.25)
	_gallery(steel,dark)
	_slide(dark,yellow)
	for id in STANDS:_stand(id,steel,dark,yellow)
	_rack(dark)
	_jig(steel,dark,yellow)
	for id in COUPLINGS:
		var node: MeshInstance3D=game.box(self,Vector3.ZERO,Vector3(.08,.08,.08),yellow)
		node.name="Coupling_"+id;coupling_nodes[id]=node
	game.model.changed.connect(sync)
	sync()

func _v(values: Array) -> Vector3:return AssemblyRuntime.vec(values)

## A solid box whose body the crane treats as this station's mating surface.
func _hardware_box(at: Vector3, size: Vector3, mat: Material) -> MeshInstance3D:
	var mesh: MeshInstance3D=game.box(self,at,size,mat,true)
	var body: Node=get_child(get_child_count()-1)
	if body is CollisionObject3D:hardware.append(body.get_rid())
	return mesh

func _gallery(steel: Material, dark: Material) -> void:
	for deck in spec.gallery.decks:
		game.box(self,_v(deck.center),_v(deck.size),steel,true)
	for flight in spec.gallery.stairs:_stair(flight,steel,dark)

## A blockout stair (platform kit S1): the player walks a hidden ramp, flush
## with the floor at the foot and the deck at the top, under visual treads on
## two stringers. Treads and stringers have no collision.
func _stair(flight: Dictionary, steel: Material, dark: Material) -> void:
	var center: Vector3=_v(flight.center);var size: Vector3=_v(flight.size);var up: float=flight.up
	var pitch: float=atan2(size.y,size.x);var length: float=Vector2(size.x,size.y).length()
	var basis:=Basis(Vector3.BACK,up*pitch);var normal: Vector3=basis*Vector3.UP
	var ramp:=StaticBody3D.new();ramp.name="StairRamp";ramp.collision_layer=PhysicsLayers.WORLD
	ramp.transform=Transform3D(basis,center-normal*.05);add_child(ramp)
	var shape:=CollisionShape3D.new();var slab:=BoxShape3D.new();slab.size=Vector3(length,.1,size.z);shape.shape=slab;ramp.add_child(shape)
	var risers: int=flight.risers;var going: float=size.x/risers;var foot: float=center.x-up*size.x/2
	for k in range(1,risers):
		var top: float=size.y*k/risers
		game.box(self,Vector3(foot+up*going*k,top-.02,center.z),Vector3(going,.04,size.z-.04),dark)
	for side in [-1,1]:
		var stringer: MeshInstance3D=game.box(self,center-normal*.1+Vector3(0,0,side*(size.z/2+.03)),Vector3(length,.2,.06),steel)
		stringer.basis=basis

func _slide(dark: Material, yellow: Material) -> void:
	slide_node=Node3D.new();slide_node.name="KeelSlide";add_child(slide_node)
	game.box(slide_node,_v(spec.slide.carriage_center),_v(spec.slide.carriage_size),dark)
	slide_lever=game.box(self,_v(spec.slide.lever),Vector3(.10,.24,.10),yellow)

func _stand(id: String, steel: Material, dark: Material, yellow: Material) -> void:
	var data: Dictionary=spec.stands[id]
	var center: Vector3=_v(data.center)
	for side in [-1,1]:
		_hardware_box(center+Vector3(side*data.half_span,-center.y/2,0),Vector3(.16,center.y,.30),dark)
	_hardware_box(Vector3(center.x,.04,center.z),Vector3(data.half_span*2+.3,.08,.6),steel)
	var pivot=Node3D.new();pivot.name=id;add_child(pivot);pivot.position=center
	stand_nodes[id]=pivot
	wheel_nodes[id]=game.box(self,center+_v(data.wheel),Vector3(.06,.30,.30),yellow)

func _rack(dark: Material) -> void:
	for id in spec.rack:
		var pose: Dictionary=spec.rack[id]
		var at: Vector3=_v(pose.position)
		_hardware_box(Vector3(at.x,pose.stand_height/2,at.z),Vector3(pose.stand_size[0],pose.stand_height,pose.stand_size[1]),dark)

func _jig(steel: Material, dark: Material, yellow: Material) -> void:
	var bed: Dictionary=spec.jig.bed
	game.box(self,_v(bed.center),_v(bed.size),steel,true)
	for station in spec.jig.stations:
		var node=Node3D.new();node.name=station.id;add_child(node)
		node.transform=Transform3D(Basis(Vector3(0,0,-1),Vector3(-1,0,0),Vector3(0,1,0)),_v(station.origin))
		# Room for a whole cartridge about its rod-eye origin: the bare barrel
		# reaches 0.85 m and the finished cartridge 1.40 m (at .8 the jig
		# refused the barrel, so the batch could not start).
		node.set_meta("work_volume",Vector3.ONE*3.0);node.set_meta("work_radius",1.5)
		game.stations[station.id]=node
		for x in [.15,1.0]:game.box(self,_v(station.origin)+Vector3(x,-.11,0),Vector3(.12,.08,.20),dark)
	jig_wheel=game.box(self,_v(spec.jig.wheel),Vector3(.06,.40,.40),yellow)
	jig_clamp=game.box(self,_v(spec.jig.clamp),Vector3(.10,.06,1.3),yellow)

# Poses -----------------------------------------------------------------
func _pelvis_frame() -> Transform3D:return game.runtime.node("pelvis").global_transform

## Where each support holds its build now.
func support_pose(support: String) -> Transform3D:
	match support:
		"socket_stand_l","socket_stand_r":
			var turn: float=PI*(1.0-stands[support])
			return Transform3D(Basis(Vector3.RIGHT,turn),_v(spec.stands[support].center))
		"keel_slide":
			return _pelvis_frame()*Transform3D(Basis.IDENTITY,_v(spec.slide.keel)+Vector3(0,0,-spec.slide.travel*slide))
	return Layout.authored_pose(spec.rack[support]) if spec.rack.has(support) else Transform3D.IDENTITY

func sync() -> void:
	var present: Array=[]
	for owner in game.model.assemblies:
		if str(game.model.assemblies[owner].location).begins_with("station:jig_"):present.append(owner)
	if present.any(func(owner):return owner not in _on_jig):jig_clamped=true
	_on_jig=present
	for support in HOLDS:
		var owner: String=HOLDS[support]
		if not game.model.assemblies.has(owner) or game.model.assemblies[owner].location!="support:"+support:continue
		var body: Node3D=game.runtime.node(owner)
		if body==null:continue
		body.global_transform=support_pose(support)
		if body is CollisionObject3D:
			body.force_update_transform();PhysicsServer3D.body_set_state(body.get_rid(),PhysicsServer3D.BODY_STATE_TRANSFORM,body.global_transform)
	for id in STANDS:wheel_nodes[id].rotation.x=stands[id]*PI
	slide_node.position=Vector3(0,0,-spec.slide.travel*slide)
	slide_lever.rotation.x=-.6+1.2*slide
	jig_wheel.rotation.x=PI/2 if jig_neutral else 0.0
	jig_clamp.position=_v(spec.jig.clamp)+Vector3(0,0 if jig_clamped else .12,0)
	for id in COUPLINGS:
		var data: Dictionary=spec.couplings[id]
		var node: MeshInstance3D=coupling_nodes[id]
		node.visible=_coupling_available(id)
		if node.visible:node.global_transform=game.runtime.slot_pose(data.owner,data.slot).translated_local(_v(data.offset))
		node.scale=Vector3.ONE*(1.0 if coupled[id] else 1.4)
	_sync_captive()

# Captive armour screws ---------------------------------------------------
## Each screw slot authored `captive` shows its screw on the fitted panel; one
## fasten fills its washer and screw (design: captive fastening).
func _captive_screws() -> Array:
	var result: Array=[]
	for group in spec.fasten_groups:
		for sid in spec.fasten_groups[group]:result.append([group.get_slice(":",0),sid])
	return result

func _washer_of(sid: String) -> String:return sid.replace("/bolt_","/washer_")
func _panel_of(owner: String, sid: String) -> String:
	return game.model.slot_definition(owner,_washer_of(sid)).requires[0]

func _sync_captive() -> void:
	for pair in _captive_screws():
		var key: String=pair[0]+":"+pair[1]
		var ready: bool=not game.model.assemblies[pair[0]].slots[_panel_of(pair[0],pair[1])].is_empty() and game.model.assemblies[pair[0]].slots[pair[1]].is_empty()
		if not captive_nodes.has(key):
			if not ready:continue
			var visual: MeshInstance3D=game._mesh(game.model.slot_definition(pair[0],pair[1]).pose_source)
			visual.remove_meta("source_uid");game.runtime.node(pair[0]).add_child(visual);captive_nodes[key]=visual
		captive_nodes[key].visible=ready
		if ready:captive_nodes[key].global_transform=game.slot_pose(pair[0],pair[1])

# Controls ----------------------------------------------------------------
func controls() -> Array[Dictionary]:
	var result: Array[Dictionary]=[]
	for id in STANDS:
		# The wheel is a control only while its socket sits on the stand.
		if game.model.assemblies[HOLDS[id]].location!="support:"+id:continue
		result.append(control_entry(wheel_nodes[id],"turn:"+id,"Socket stand: "+("Turn bowl-up" if stand_goals[id]>.5 else "Turn upright"),.22,{"point":wheel_nodes[id].global_position}))
	result.append(control_entry(slide_lever,"slide:"+("in" if slide_goal>.5 else "out"),"Keel slide: "+("Run in" if slide_goal>.5 else "Pull out"),.16,{"point":slide_lever.global_position}))
	result.append(control_entry(jig_wheel,"jig:neutral","Cylinder jig: "+("Release neutral" if jig_neutral else "Set neutral"),.22,{"point":jig_wheel.global_position}))
	result.append(control_entry(jig_clamp,"jig:"+("release" if jig_clamped else "clamp"),"Cylinder jig: "+("Open clamps" if jig_clamped else "Close clamps"),.30,{"point":jig_clamp.global_position}))
	for id in COUPLINGS:
		if not coupling_nodes[id].visible:continue
		result.append(control_entry(coupling_nodes[id],"couple:"+id,str(spec.couplings[id].label)+": "+("Uncouple" if coupled[id] else "Couple"),.10,{"point":coupling_nodes[id].global_position,"allowed":[game.runtime.node(game.model.top_level(spec.couplings[id].owner))],"allow_body_hit":true}))
	for key in captive_nodes:
		if not captive_nodes[key].visible:continue
		result.append(control_entry(captive_nodes[key],"fasten:"+key,"Captive screw: Fasten",.07,{"point":captive_nodes[key].global_position,"manual_command":"fasten_screw","allowed":[game.runtime.node(game.model.top_level(key.get_slice(":",0)))],"allow_body_hit":true}))
	return result

func _coupling_available(id: String) -> bool:
	var data: Dictionary=spec.couplings[id]
	return data.requires.all(func(pair):return game.model.assemblies.has(pair[0]) and not game.model.assemblies[pair[0]].slots[pair[1]].is_empty())

func action_error(action: String) -> String:
	if game.paused:return "Resume before operating the rig."
	var verb: String=action.get_slice(":",0);var arg: String=action.get_slice(":",1)
	match verb:
		"turn":
			if not stands.has(arg):return "Unknown stand."
			if moving and not is_equal_approx(stands[arg],stand_goals[arg]):return "Wait for the stand to stop."
			var owner: String=HOLDS[arg]
			if game.model.assemblies[owner].location!="support:"+arg:return "The stand is empty."
			var crane=game.equipment.get_equipment("service_crane")
			if crane!=null and crane.task==owner and crane.attached_count()>0:return "Release the crane magnets first."
			# Turning back bowl-up is always allowed, so a removed part can be refitted.
			if stand_goals[arg]<.5 and not game.model.milestone(owner,"prepared"):return "Fit the liner and catches first."
		"slide":
			if moving:return "Wait for the rig to stop."
			if arg=="out" and slide_goal>.5:return "The slide is already out."
			if arg=="in":
				if slide_goal<.5:return "The slide is already in."
				if game.model.assemblies.keel.location=="support:keel_slide":
					var error: String=game.model.placement_error("pelvis","keel","keel","keel_slide")
					if not error.is_empty():return error
					if not game.model.milestone("keel","prepared"):return "Fit the manifold first."
			if arg=="out" and not game.model.assemblies.keel.parent.is_empty() and _keel_bolted():return "Remove the keel bolts first."
		"jig":
			if arg=="neutral":
				if moving:return "Wait for the rig to stop."
				if not jig_neutral and not _jig_ready():return "Fit every index rail first."
			elif arg=="release":
				if not jig_clamped:return "The clamps are open."
			elif arg=="clamp":
				if jig_clamped:return "The clamps are closed."
			else:return "Unknown jig control."
		"couple":
			if not coupled.has(arg):return "Unknown coupling."
			if not _coupling_available(arg):return "Fit both ends first."
		"fasten":
			var owner: String=arg;var sid: String=action.get_slice(":",2)
			if not captive_nodes.has(owner+":"+sid) or not captive_nodes[owner+":"+sid].visible:return "Fit the panel first."
			var error: String=game.model.placement_error(owner,_washer_of(sid),game.model.slot_definition(owner,_washer_of(sid)).pose_source,game.model.slot_definition(owner,_washer_of(sid)).source_supports[0])
			if not error.is_empty():return error
		_:return "Unknown rig control."
	return game.hands.error(equipment_id)

func _keel_bolted() -> bool:
	return game.runtime.definition("pelvis").slots.keys().any(func(sid):return sid.begins_with("keel/") and not game.model.assemblies.pelvis.slots[sid].is_empty())

## Every cartridge on the jig has its index rail.
func _jig_ready() -> bool:
	var found := false
	for station in spec.jig.stations:
		for owner in game.model.assemblies:
			if game.model.assemblies[owner].location!="station:"+station.id:continue
			found=true
			if game.model.assemblies[owner].slots.get("rail","").is_empty():return false
	return found

func request(action: String) -> String:
	var error: String=action_error(action)
	if not error.is_empty():return error
	var verb: String=action.get_slice(":",0);var arg: String=action.get_slice(":",1)
	match verb:
		"turn":stand_goals[arg]=0.0 if stand_goals[arg]>.5 else 1.0;moving=true
		"slide":
			if arg=="in":slide_goal=0.0
			else:
				# The keel comes back onto the carriage before the slide pulls out.
				if not game.model.assemblies.keel.parent.is_empty():
					var result: Dictionary=game.model.undo_supported("pelvis","keel_slide")
					if not result.ok:return result.error
				slide_goal=1.0
			moving=true
		"jig":
			if arg=="neutral":jig_neutral=not jig_neutral
			else:jig_clamped=arg=="clamp"
		"couple":coupled[arg]=not coupled[arg]
		"fasten":
			var owner: String=arg;var sid: String=action.get_slice(":",2)
			for slot in [_washer_of(sid),sid]:
				var definition: Dictionary=game.model.slot_definition(owner,slot)
				var result: Dictionary=game.model.install_supported(owner,slot,definition.pose_source,definition.source_supports[0])
				if not result.ok:return result.error
			game.components.sync(owner)
	blocked_reason="";sync();return ""

func physics(delta: float) -> void:
	if game.paused or not moving:return
	for id in STANDS:stands[id]=move_toward(stands[id],stand_goals[id],delta*STAND_SPEED)
	var was_in: bool=slide<=0.0
	slide=move_toward(slide,slide_goal,delta*SLIDE_SPEED)
	moving=not (is_equal_approx(slide,slide_goal) and STANDS.all(func(id):return is_equal_approx(stands[id],stand_goals[id])))
	# Running in is the supported install of the keel into the pelvis.
	if slide<=0.0 and slide_goal==0.0 and not was_in and game.model.assemblies.keel.location=="support:keel_slide":
		var result: Dictionary=game.model.install_supported("pelvis","keel","keel","keel_slide")
		if result.ok:
			game.runtime.mount("pelvis","keel","keel");game.refresh_assembly_collision("pelvis")
		else:blocked_reason=result.error
	sync()

# Manual ------------------------------------------------------------------
func manual_commands() -> Array:return command_ids(spec)

## Manual commands for a rig spec (also the authoring check's vocabulary).
static func command_ids(rig_spec: Dictionary) -> Array:
	var result: Array=["slide:out","slide:in","jig:neutral","jig:release"]
	for group in rig_spec.fasten_groups:result.append("fasten:"+group)
	for id in STANDS:result.append("turn:"+id)
	for id in COUPLINGS:result.append("couple:"+id)
	return result

func manual_control_actions(objective: Dictionary) -> Array:
	var command := str(objective.get("command",""))
	if command.begins_with("fasten:"):
		var owner: String=command.get_slice(":",1);var panels: Array=command.get_slice(":",2).split(",")
		var result: Array=[]
		for key in captive_nodes:
			if key.get_slice(":",0)==owner and captive_nodes[key].visible and _panel_of(owner,key.get_slice(":",1)) in panels:result.append("fasten:"+key)
		return result
	if command.begins_with("couple:") and coupled.get(command.get_slice(":",1),true):return []
	return [command]

func manual_control_entries(objective: Dictionary) -> Array[Dictionary]:
	var actions := manual_control_actions(objective)
	var result: Array[Dictionary]=[]
	for entry in controls():
		if actions.has(str(entry.action)) and action_error(str(entry.action)).is_empty():result.append(entry)
	return result

func command_label(action: String, _task: String = "") -> String:
	match action.get_slice(":",0):
		"turn":return "Turn the socket stand upright"
		"slide":return "Run the keel slide in" if action.ends_with(":in") else "Pull the keel slide out"
		"jig":return "Set the jig to neutral" if action.ends_with("neutral") else "Open the jig clamps"
		"couple":return "Couple the "+str(spec.couplings.get(action.get_slice(":",1),{}).get("label","coupling")).to_lower()
		"fasten":return "Fasten the captive screws"
	return ""

func manual_subject(_objective: Dictionary) -> String:return "Hip rig"

func manual_state() -> Dictionary:
	var state := {"slide":"out" if slide_goal>.5 and is_equal_approx(slide,1.0) else "in" if slide<=0.0 else "moving",
		"jig_neutral":jig_neutral,"jig_clamped":jig_clamped}
	for id in STANDS:state[id]="upright" if is_equal_approx(stands[id],1.0) else "inverted" if stands[id]<=0.0 else "moving"
	for id in COUPLINGS:state[id]=coupled[id]
	for group in spec.fasten_groups:
		var owner: String=group.get_slice(":",0)
		state["fasten:"+group]=spec.fasten_groups[group].filter(func(sid):return game.model.assemblies.has(owner) and not game.model.assemblies[owner].slots[sid].is_empty()).size()
	return state

func manual_effect(objective: Dictionary) -> Dictionary:
	var command := str(objective.get("command",""))
	match command.get_slice(":",0):
		"turn":return {command.get_slice(":",1):"upright"}
		"slide":return {"slide":command.get_slice(":",1)}
		"jig":return {"jig_neutral":true} if command.ends_with("neutral") else {"jig_clamped":false}
		"couple":return {command.get_slice(":",1):true}
		"fasten":return {command:spec.fasten_groups.get(command.trim_prefix("fasten:"),[]).size()}
	return {}

func manual_proves(condition: Dictionary) -> bool:return false

## Slot gates read the couplings and the jig wheel: they toggle.
func action_effect(action: String) -> Dictionary:
	var verb: String=action.get_slice(":",0);var arg: String=action.get_slice(":",1)
	if verb=="couple" and coupled.has(arg):return {arg:not coupled[arg]}
	if action=="jig:neutral":return {"jig_neutral":not jig_neutral}
	return {}
func neutral_action(action: String) -> bool:
	return action.get_slice(":",0) in ["turn","slide","fasten"] or action in ["jig:release","jig:clamp"]

# Placement rules on its supports ----------------------------------------
func placement_error(owner: String, sid: String) -> String:
	if owner in ["socket_l","socket_r"] and sid!="root":
		var stand: String="socket_stand_"+owner.get_slice("_",1)
		if game.model.assemblies[owner].location=="support:"+stand and not stands[stand]<=0.0:return "Turn the stand bowl-up first."
	if owner=="keel" and game.model.assemblies.keel.location=="support:keel_slide" and not (slide_goal>.5 and is_equal_approx(slide,1.0)):return "Pull the keel slide out first."
	return ""

func busy_reason(subject: String) -> String:
	# A clamped jig holds its cartridges.
	if subject.begins_with("build:") and jig_clamped:
		var owner: String=subject.trim_prefix("build:")
		if game.model.assemblies.has(owner) and spec.jig.stations.any(func(s):return game.model.assemblies[owner].location=="station:"+s.id):return "Open the jig clamps first."
	return ""

func undo(owner: String) -> Dictionary:
	if owner!="pelvis":return {"handled":false,"error":""}
	var history: Array=game.model.assemblies.pelvis.history
	if history.is_empty() or history.back().slot!="keel":return {"handled":false,"error":""}
	return {"handled":true,"error":"Pull the keel slide out to remove the keel."}

# Crane source and receiver ------------------------------------------------
func source_error(uid: String = "") -> String:
	for id in STANDS:
		if HOLDS[id]==uid:
			if not game.model.milestone(uid,"prepared"):return "Fit the liner and catches first."
			if moving or stands[id]<1.0:return "Turn the socket stand upright first."
	return ""

func receiving_error(uid: String = "", _destination: String = "") -> String:
	var fixture=game.equipment.get_equipment("module_supports")
	if fixture==null or game.model.assemblies.pelvis.location!="support:bulky_fixture" or fixture.template!="pelvis" or fixture.moving or fixture.height!=0:return "Lower the hip assembly on the heavy module rig first."
	# The cradle goes into the yoke only once the yoke is on the hip.
	if uid=="lean" and game.model.assemblies.yaw.parent!="pelvis":return "Crane the lean yoke on first."
	return ""

func seat_holds(_uid: String = "") -> bool:return true

func capture() -> Dictionary:
	# A stand is saved at its goal. The slide is saved out until it is fully in:
	# the keel installs only at the end of the run in.
	return {"version":1,"stands":stand_goals.duplicate(),"slide":1.0 if slide>0.0 or slide_goal>.5 else 0.0,"jig_neutral":jig_neutral,"jig_clamped":jig_clamped,"coupled":coupled.duplicate()}

## Saved at rest: a moving stand or slide is saved at its goal.
func validate(data: Variant, _candidate: AssemblyModel = null, _world: Dictionary = {}) -> Array[String]:
	if not Codec.same_keys(data,capture().keys()) or data.version!=1:return ["Invalid hip rig state."]
	if not Codec.same_keys(data.stands,STANDS) or not Codec.same_keys(data.coupled,COUPLINGS):return ["Invalid hip rig state."]
	if not data.slide in [0,0.0,1,1.0]:return ["Hip rig motion must rest at an end stop."]
	return []

func apply(data: Dictionary) -> void:
	for id in STANDS:stands[id]=1.0 if float(data.stands[id])>.5 else 0.0;stand_goals[id]=stands[id]
	slide=float(data.slide);slide_goal=slide
	jig_neutral=data.jig_neutral;jig_clamped=data.jig_clamped;coupled=data.coupled.duplicate();moving=false;blocked_reason=""
	sync()
