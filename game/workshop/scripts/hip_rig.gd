extends CraneParticipant
## The heavy module rig's frame-up hip equipment (design/torso/hip-build-design.md):
## the side galleries and their stairs, the keel slide, two socket
## turnover stands, the heavy-part rack, the hip cylinders' barrel rack (by the
## workbenches they are built on) and the hip's captive couplings and captive
## armour screws. One control operates one mechanism.
## Every rig control is a hand control (rig redesign, design/game/rig-redesign/hip.md
## §2; rig_controls.gd): each socket stand's hand wheel turns its socket over
## (three turns, clockwise upright), the keel drawer's T-bar pulls the slide
## out and pushes it in (running it in seats the keel), and each coupling is a
## plug on the robot's hose tail pushed 80 mm home. The captive screws stay one
## tap each (decision A7). The stage runner still requests turn:/slide:/couple:.
## Builds on its supports stay owned by the model; this only poses them.
## Coarse boxes until the detailed equipment is modelled.
const Codec = preload("res://scripts/pose_codec.gd")
const Layout = preload("res://scripts/hangar_layout.gd")
const PlatformKit = preload("res://scripts/platform_kit.gd")
const RigTarget = preload("res://scripts/rig_target.gd")
const Marker = preload("res://scripts/manual_cue_marker.gd")
const EquipmentMotion = preload("res://scripts/equipment_motion.gd")
const Sweep = preload("res://scripts/motion_sweep.gd")
const Names = preload("res://scripts/player_names.gd")
const STANDS = ["socket_stand_l","socket_stand_r"]
const COUPLINGS = ["services","cassette_lower","cassette_upper"]
const STAND_SPEED = .25
const SLIDE_SPEED = .5
## The keel blind-mates over the slide's last 50 mm: it runs in stiffly there.
const SEAT_M = .05
## Which build each support holds.
const HOLDS = {"socket_stand_l":"socket_l","socket_stand_r":"socket_r","keel_slide":"keel","heavy_rack_yoke":"yaw","heavy_rack_cradle":"lean"}
## Hand controls (kit ids) and what each works.
const WHEELS = {"stand_l":"socket_stand_l","stand_r":"socket_stand_r"}
const PLUGS = {"plug_services":"services","plug_cassette_lower":"cassette_lower","plug_cassette_upper":"cassette_upper"}
## A plug pushes 80 mm home down its tail and snaps over the last 15 mm.
const PLUG_STROKE = .08
const PLUG_SNAP = .015
## Let go part-way, a plug springs to its nearer end (strokes a second).
const PLUG_SPRING = 4.0
const EPS = .0005
var stands := {"socket_stand_l":0.0,"socket_stand_r":0.0}
var stand_goals := {"socket_stand_l":0.0,"socket_stand_r":0.0}
## The end (0 bowl-up, 1 upright) each stand last seated at: a wheel let go
## part-way saves there.
var stand_rest := {"socket_stand_l":0.0,"socket_stand_r":0.0}
var slide: float = 0.0
var slide_goal: float = 0.0
var coupled := {"services":false,"cassette_lower":false,"cassette_upper":false}
## Where each plug is along its tail while a hand moves it: 0 home .. 1 out.
var plug_p := {"services":1.0,"cassette_lower":1.0,"cassette_upper":1.0}
var moving := false
var blocked_reason := ""
## The hand control whose mechanism blocked_reason holds up (its lamp shows red).
var blocked_by := ""
## A push at the in end has tried to seat a keel left on the carriage.
var seat_tried := false
var stand_nodes: Dictionary = {}
var slide_node: Node3D
var slide_middle: Node3D
var captive_nodes: Dictionary = {}
var galleries: Node3D
var kit: RigControls
var ghost: Node3D

func setup(workshop: Node3D, definition: Dictionary) -> void:
	game=workshop;spec=definition;equipment_id="hip_rig"
	var steel: Material=game.material(Color("526970"),.5)
	var dark: Material=game.material(Color("263a43"),.4)
	kit = RigControls.new();add_child(kit);kit.setup(game,self)
	_galleries()
	_slide()
	for id in STANDS:_stand(id,steel,dark)
	_rack(dark)
	_barrel_rack(dark)
	_plugs()
	ghost=RigTarget.new(game.runtime);game.add_child(ghost)
	game.model.changed.connect(sync)
	sync()
	_follow_guidance.call_deferred()

## The manual guidance is built after equipment; a new objective re-aims the ghost.
func _follow_guidance() -> void:
	var guide=game.get("manual_control_guidance")
	if guide is Object and guide.has_signal("objective_changed"):guide.objective_changed.connect(_refresh_ghost);_refresh_ghost()

func _v(values: Array) -> Vector3:return AssemblyRuntime.vec(values)

## A solid box whose body the crane treats as this station's mating surface.
func _hardware_box(at: Vector3, size: Vector3, mat: Material) -> MeshInstance3D:
	var mesh: MeshInstance3D=game.box(self,at,size,mat,true)
	var body: Node=get_child(get_child_count()-1)
	if body is CollisionObject3D:hardware.append(body.get_rid())
	return mesh

## The side galleries and their stairs come from the platform kit, built from
## `spec.platforms` (decks on posts, rails, stairs over hidden ramps).
func _galleries() -> void:
	galleries = Node3D.new();galleries.name = "Galleries";add_child(galleries)
	var kit_builder = PlatformKit.new();kit_builder.begin(galleries)
	for platform in spec.platforms:kit_builder.deck_on_posts(platform,galleries)
	kit_builder.finish()

## The galleries serve the hip on the heavy module rig. Once the hip has left
## for the gantry they are put away (hidden, no collision): later crane trips
## (core, backpack, head) end where they stand (user decision, 2026-12-23).
func galleries_needed() -> bool:
	return not game.model.assemblies.has("pelvis") or game.model.assemblies.pelvis.location!="support:pelvis_gantry"

func _sync_galleries() -> void:
	var shown: bool = galleries_needed()
	if galleries.visible==shown:return
	galleries.visible = shown
	for body in galleries.get_children():
		if body is StaticBody3D:body.collision_layer = PhysicsLayers.WORLD if shown else 0

## The keel drawer (hip.md §3): a slate slide bed on a base plate between the
## heavy module rig's feet, three-stage telescopic rails (the outer fixed on
## the bed, the middle at half the carriage's travel, the inner under the
## carriage), the yellow carriage, and its pull arm forward to a black T-bar at
## the hip's front plane, the drawer's lamp on the arm behind the grip. Pulled
## out, it reaches 1.3 m in front of the hip; pushed in, nothing sticks out.
func _slide() -> void:
	var s: Dictionary=spec.slide
	var center: Vector3=_v(s.carriage_center);var size: Vector3=_v(s.carriage_size)
	var length: float=size.z+.1
	var bed_top: float=center.y-size.y/2-.15
	var bed=Node3D.new();bed.name="SlideBed";add_child(bed)
	game.box(bed,Vector3(center.x,bed_top/2,center.z),Vector3(.5,bed_top,length),kit.mat(RigControls.SLATE))
	game.box(bed,Vector3(center.x,.01,center.z),Vector3(.54,.02,length+.1),kit.mat(RigControls.DEEP))
	slide_middle=Node3D.new();slide_middle.name="KeelSlideMiddle";add_child(slide_middle)
	slide_node=Node3D.new();slide_node.name="KeelSlide";add_child(slide_node)
	for stage in [[bed,.025],[slide_middle,.075],[slide_node,.125]]:
		for x in [-.2,.2]:game.box(stage[0],Vector3(center.x+x,bed_top+float(stage[1]),center.z),Vector3(.04,.05,length),kit.mat(RigControls.STEEL))
	game.box(slide_node,center,size,kit.mat(RigControls.YELLOW))
	var handle: Vector3=_v(s.handle)
	var front: float=center.z-size.z/2
	game.box(slide_node,Vector3(handle.x,handle.y,(front+handle.z)/2),Vector3(.05,.05,front-handle.z),kit.mat(RigControls.YELLOW)).name="PullArm"
	var lamp_at:=Vector3(handle.x,handle.y+.025,handle.z+.14)
	game.box(slide_node,lamp_at+Vector3(0,.025,0),Vector3(.06,.05,.06),kit.mat(RigControls.DEEP))
	kit.add({"id":"keel","type":"grab","form":"tbar","guide":false,"label":"Keel slide","mount":self,"at":handle,"bar":.32,
		"path":[Vector3.ZERO,Vector3(0,0,-float(s.travel))],"weight":"heavy","quiet_end":0.0,"radius":.15,"stand_fn":_keel_stand})
	# The drawer's one lamp rides its arm; the kit lights it (kit_lamp).
	var lens:=MeshInstance3D.new();var ball:=SphereMesh.new();ball.radius=.02;ball.height=.04;lens.mesh=ball
	lens.material_override=kit.mat(RigControls.LAMP_OFF);lens.position=lamp_at+Vector3(0,.07,0);lens.name="Lamp_keel"
	lens.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF;slide_node.add_child(lens)
	kit.parts.keel.lamp=lens

## Where a person works the T-bar: in front of it, stepping back as the drawer follows.
func _keel_stand() -> Vector3:
	var grip: Vector3=kit.grip_point("keel")
	return Vector3(grip.x,.05,grip.z-.85)

## A socket turnover stand: two pedestals on a base, the socket's pivot on the
## trunnion line, and the hand wheel on its bearing at the trunnion's end,
## outboard of the +x pedestal and facing the aisle (clockwise turns the
## socket upright, three turns from bowl-up). The stand's lamp stands on a
## post on that pedestal's cap, above the rim.
func _stand(id: String, steel: Material, dark: Material) -> void:
	var data: Dictionary=spec.stands[id]
	var center: Vector3=_v(data.center)
	for side in [-1,1]:
		_hardware_box(center+Vector3(side*data.half_span,-center.y/2,0),Vector3(.16,center.y,.30),dark)
	_hardware_box(Vector3(center.x,.04,center.z),Vector3(data.half_span*2+.3,.08,.6),steel)
	var pivot=Node3D.new();pivot.name=id;add_child(pivot);pivot.position=center
	stand_nodes[id]=pivot
	var at: Vector3=center+_v(data.wheel)
	var pedestal: float=center.x+float(data.half_span)
	var post_top: float=center.y+.32
	game.box(self,Vector3(pedestal,(center.y+post_top)/2,center.z-.11),Vector3(.04,post_top-center.y,.04),kit.mat(RigControls.SLATE)).name="LampPost_"+id
	kit.add({"id":"stand_"+id.get_slice("_",2),"type":"wheel","label":"Socket stand","mount":self,"at":at,
		"basis":Basis(Vector3.FORWARD,Vector3.UP,Vector3.RIGHT),"radius":.2,"units_per_turn":1.0/3.0,"clockwise":1.0,
		"range":[0.0,1.0],"settle":[0.0,1.0],"lamp":Vector3(pedestal,post_top,center.z-.11),"stand":Vector3(at.x+.8,.05,at.z)})

func _rack(dark: Material) -> void:
	for id in spec.rack:
		var pose: Dictionary=spec.rack[id]
		var at: Vector3=_v(pose.position)
		_hardware_box(Vector3(at.x,pose.stand_height/2,at.z),Vector3(pose.stand_size[0],pose.stand_height,pose.stand_size[1]),dark)

## The six bare barrels lie across a slate rack beside the workbenches, each in
## a pair of black saddles that its tube rests between (blockout: one solid
## body to the floor; the saddles collide so the barrels stay put).
func _barrel_rack(black: Material) -> void:
	var rack: Dictionary=spec.barrel_rack
	var center: Vector3=_v(rack.center);var size: Vector3=_v(rack.size)
	_named(game.box(self,center,size,game.material(Color("3d4f57"),.5),true))
	for at in rack.saddles:
		for side in [-1,1]:
			_named(game.box(self,Vector3(center.x+at[0],size.y+.03,center.z+at[1]+side*.08),Vector3(.06,.06,.04),black,true))

## The rack stands by the workbenches, not at the hip rig: refusals name it
## "barrel rack" (player_names.gd), on its mesh and the body game.box made.
func _named(mesh: MeshInstance3D) -> void:
	mesh.set_meta("player_name","barrel rack")
	var body: Node=get_child(get_child_count()-1)
	if body is CollisionObject3D:body.set_meta("player_name","barrel rack")

## One plug per coupling, on the robot's hose tail where it couples (the
## coupling's slot and offset): a steel pin with a black ring, out 80 mm above
## its seat, pushed down home. Shown once both ends are fitted.
func _plugs() -> void:
	# The plugs ride the hip (as the waist pins do), so they go where it goes,
	# the gantry crane trip included; sync() sets their place on the build.
	var hip: Node3D=game.runtime.node("pelvis")
	for kit_id in PLUGS:
		var key: String=PLUGS[kit_id]
		kit.add({"id":kit_id,"type":"grab","form":"pin","label":str(spec.couplings[key].label),"mount":hip if hip!=null else self,
			"path":[Vector3.ZERO,Vector3(0,PLUG_STROKE,0)],"weight":"light","lock":0.0,"radius":.1,
			"manual_command":"couple:"+key,"allow_body_hit":true,"stand_fn":_plug_stand.bind(kit_id)})

## Where a person works a plug.
func _plug_stand(kit_id: String) -> Vector3:
	var top: Node3D=game.runtime.node(game.model.top_level(str(spec.couplings[PLUGS[kit_id]].owner)))
	return handle_stand(kit.grip_point(kit_id),[top] if top!=null else [],kit_line(kit,kit_id))

## A grab handle's line (world), out from home.
static func kit_line(controls: RigControls, id: String) -> Vector3:
	var path: Array=controls.specs[id].path
	return controls.parts[id].root.global_transform.basis*((path[1] as Vector3)-(path[0] as Vector3))

## Where a person works a robot-side handle at `grip` (a plug, a waist lock
## pin): a walkable place by the hip (the floor or a gallery deck) where a
## person fits and a standing or crouching eye reaches and sees it. A short
## line is worked by moving the aim across it, so the view should be level and
## cross the handle's `line` (world), not run along it; then the nearest
## (`allowed`: bodies the sight line may end in). INF when there is none.
func handle_stand(grip: Vector3, allowed: Array, line: Vector3 = Vector3.ZERO) -> Vector3:
	var space: PhysicsDirectSpaceState3D=get_world_3d().direct_space_state
	var excluded: Array[RID]=[]
	if game.get("player")!=null:excluded.append(game.player.get_rid())
	var capsule:=PhysicsShapeQueryParameters3D.new();var shape:=CapsuleShape3D.new();shape.radius=.26;shape.height=1.7;capsule.shape=shape;capsule.exclude=excluded
	var best:=Vector3.INF;var best_score:=INF
	for ring in [.6,.9,1.2,1.5]:
		for k in 12:
			var p: Vector3=grip+Vector3(cos(TAU*k/12.0),0,sin(TAU*k/12.0))*ring
			var probe:=PhysicsRayQueryParameters3D.create(Vector3(p.x,grip.y+.5,p.z),Vector3(p.x,-.5,p.z),PhysicsLayers.WORLD)
			probe.exclude=excluded
			var hit: Dictionary=space.intersect_ray(probe)
			if hit.is_empty() or float(hit.normal.y)<.7:continue
			if hit.position.y>.08 and not (hit.collider is Node and galleries.is_ancestor_of(hit.collider)):continue
			var foot: Vector3=hit.position
			capsule.transform=Transform3D(Basis.IDENTITY,foot+Vector3(0,.9,0))
			if not space.intersect_shape(capsule,1).is_empty():continue
			for eye in [1.63,.93]:
				var from: Vector3=foot+Vector3(0,eye,0)
				if from.distance_to(grip)>float(game.REACH) or not game.targeting.can_see(grip,allowed,true,.065,from):continue
				# Steep views, or views along the line, make it hard to work by hand.
				var along: float=absf((grip-from).normalized().dot(line.normalized())) if line!=Vector3.ZERO else 0.0
				var score: float=absf(atan2(grip.y-from.y,ring))+.1*ring+(.3 if eye<1.0 else 0.0)+1.2*along
				if score<best_score:best_score=score;best=foot+Vector3(0,.05,0)
				break
	return best

# Poses -----------------------------------------------------------------
func _pelvis_frame() -> Transform3D:return game.runtime.node("pelvis").global_transform

## The keel on the carriage with the slide `at` (0 in .. 1 out).
func _keel_pose(at: float) -> Transform3D:
	return _pelvis_frame()*Transform3D(Basis.IDENTITY,_v(spec.slide.keel)+Vector3(0,0,-spec.slide.travel*at))

## A socket on its stand turned `turned` (0 bowl-up .. 1 upright).
func _socket_pose(support: String, turned: float) -> Transform3D:
	return Transform3D(Basis(Vector3.RIGHT,PI*(1.0-turned)),_v(spec.stands[support].center))

## Where each support holds its build now.
func support_pose(support: String) -> Transform3D:
	match support:
		"socket_stand_l","socket_stand_r":return _socket_pose(support,stands[support])
		"keel_slide":return _keel_pose(slide)
	return Layout.authored_pose(spec.rack[support]) if spec.rack.has(support) else Transform3D.IDENTITY

func sync() -> void:
	for support in HOLDS:
		var owner: String=HOLDS[support]
		if not game.model.assemblies.has(owner) or game.model.assemblies[owner].location!="support:"+support:continue
		var body: Node3D=game.runtime.node(owner)
		if body==null:continue
		body.global_transform=support_pose(support)
		if body is CollisionObject3D:
			body.force_update_transform();PhysicsServer3D.body_set_state(body.get_rid(),PhysicsServer3D.BODY_STATE_TRANSFORM,body.global_transform)
	_sync_galleries()
	slide_node.position=Vector3(0,0,-spec.slide.travel*slide)
	slide_middle.position=slide_node.position/2
	_sync_plugs()
	_sync_captive()
	_refresh_ghost()

## Each plug rides its coupling's slot, upright in the hip's frame.
func _sync_plugs() -> void:
	for kit_id in PLUGS:
		var key: String=PLUGS[kit_id];var data: Dictionary=spec.couplings[key]
		var root: Node3D=kit.parts[kit_id].root
		var shown: bool=_coupling_available(key)
		root.visible=shown
		# A plug's place matches its coupling unless a hand holds it part-way.
		var snap: float=PLUG_SNAP/PLUG_STROKE
		if not shown or (coupled[key] and float(plug_p[key])>snap) or (not coupled[key] and float(plug_p[key])<=snap):plug_p[key]=0.0 if coupled[key] else 1.0
		if not shown:continue
		var top: Node3D=game.runtime.node(game.model.top_level(str(data.owner)))
		var at: Vector3=game.runtime.slot_pose(data.owner,data.slot).translated_local(_v(data.offset)).origin
		root.global_transform=Transform3D(top.global_transform.basis.orthonormalized() if top!=null else Basis.IDENTITY,at)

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
	for kit_id in WHEELS:
		# The wheel is a control only while its socket sits on the stand.
		if game.model.assemblies[HOLDS[WHEELS[kit_id]]].location!="support:"+WHEELS[kit_id]:continue
		var wheel: Dictionary=kit.entry_for(kit_id)
		if not wheel.is_empty():result.append(wheel)
	var keel: Dictionary=kit.entry_for("keel")
	if not keel.is_empty():result.append(keel)
	for kit_id in PLUGS:
		var plug: Dictionary=kit.entry_for(kit_id)
		if plug.is_empty():continue
		plug.allowed=[game.runtime.node(game.model.top_level(str(spec.couplings[PLUGS[kit_id]].owner)))]
		result.append(plug)
	for key in captive_nodes:
		if not captive_nodes[key].visible:continue
		result.append(control_entry(captive_nodes[key],"fasten:"+key,"Captive screw: Fasten",.07,{"point":captive_nodes[key].global_position,"manual_command":"fasten_screw","allowed":[game.runtime.node(game.model.top_level(key.get_slice(":",0)))],"allow_body_hit":true}))
	return result

func _coupling_available(id: String) -> bool:
	var data: Dictionary=spec.couplings[id]
	return data.requires.all(func(pair):return game.model.assemblies.has(pair[0]) and not game.model.assemblies[pair[0]].slots[pair[1]].is_empty())

func action_error(action: String) -> String:
	if game.paused:return "Resume before operating the rig."
	if action.begins_with("kit:"):return kit_error(action.trim_prefix("kit:"),0)
	var verb: String=action.get_slice(":",0);var arg: String=action.get_slice(":",1)
	match verb:
		"turn":
			if not stands.has(arg):return "Unknown stand."
			if moving and not is_equal_approx(stands[arg],stand_goals[arg]):return "Wait for the socket stand to stop."
			var error: String=_stand_error(arg,0)
			if not error.is_empty():return error
			# Turning back bowl-up is always allowed, so a removed part can be refitted.
			if stand_goals[arg]<.5 and not game.model.milestone(HOLDS[arg],"prepared"):return "Fit the liner and catches first."
		"slide":
			if moving:return "Wait for the keel slide to stop."
			if arg=="out" and slide_goal>.5:return "Push the keel slide in instead."
			if arg=="in" and slide_goal<.5:return "Pull the keel slide out instead."
			var error: String=_slide_error(-1 if arg=="in" else 1)
			if not error.is_empty():return error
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

## A socket stand's own interlock, `direction` +1 toward upright, -1 toward
## bowl-up, 0 either.
func _stand_error(stand: String, direction: int) -> String:
	var owner: String=HOLDS[stand]
	if game.model.assemblies[owner].location!="support:"+stand:return "Put the %s on the socket stand first." % Names.inline(Names.assembly(game.model,owner))
	var crane=game.equipment.get_equipment("service_crane")
	if crane!=null and crane.task==owner and crane.attached_count()>0:return "Release the crane magnets first."
	if direction>0 and not game.model.milestone(owner,"prepared"):return "Fit the liner and catches first."
	return ""

## The keel slide's interlock: -1 in (seating the keel), +1 out.
func _slide_error(direction: int) -> String:
	if direction<0:
		if game.model.assemblies.keel.location=="support:keel_slide":
			var error: String=game.model.placement_error("pelvis","keel","keel","keel_slide")
			if not error.is_empty():return error
			if not game.model.milestone("keel","prepared"):return "Fit the manifold first."
	elif not game.model.assemblies.keel.parent.is_empty():
		if _keel_bolted():return "Remove the keel bolts first."
		# Pulling out takes the keel back onto the carriage: it must be the
		# hip's last step (Z removes the steps after it).
		var history: Array=game.model.assemblies.pelvis.history
		if not history.is_empty() and history.back().slot!="keel":return "Remove the %s first." % game.equipment._gate_label("pelvis",str(history.back().slot))
	return ""

func _keel_bolted() -> bool:
	return game.runtime.definition("pelvis").slots.keys().any(func(sid):return sid.begins_with("keel/") and not game.model.assemblies.pelvis.slots[sid].is_empty())

func request(action: String) -> String:
	var error: String=action_error(action)
	if not error.is_empty():return error
	var verb: String=action.get_slice(":",0);var arg: String=action.get_slice(":",1)
	match verb:
		"turn":stand_goals[arg]=0.0 if stand_goals[arg]>.5 else 1.0;moving=true
		"slide":
			if arg=="in":
				slide_goal=0.0
				# Already in with the keel on the carriage (a stopped pull, a
				# refused seat): running in again seats it.
				if slide<=0.0 and _keel_on_carriage() and not _seat_keel():return blocked_reason
			else:
				# The keel comes back onto the carriage before the slide pulls out.
				if not game.model.assemblies.keel.parent.is_empty():
					var unseat: String=_unseat_keel()
					if not unseat.is_empty():return unseat
				slide_goal=1.0
			moving=true
		"couple":coupled[arg]=not coupled[arg];plug_p[arg]=0.0 if coupled[arg] else 1.0
		"fasten":
			var owner: String=arg;var sid: String=action.get_slice(":",2)
			for slot in [_washer_of(sid),sid]:
				var definition: Dictionary=game.model.slot_definition(owner,slot)
				var result: Dictionary=game.model.install_supported(owner,slot,definition.pose_source,definition.source_supports[0])
				if not result.ok:return result.error
			game.components.sync(owner)
	blocked_reason="";blocked_by="";sync();return ""

func physics(delta: float) -> void:
	if game.paused:return
	_spring_plugs(delta)
	if not moving:return
	motion_obstruction={}
	for id in STANDS:
		if is_equal_approx(stands[id],stand_goals[id]):continue
		var next: float=move_toward(stands[id],stand_goals[id],delta*STAND_SPEED)
		# Every turn sweeps the socket a short way ahead: people, loose parts
		# and builds pause it; it goes on once they are clear.
		var hit: Dictionary=_stand_hit(id,stands[id],EquipmentMotion.ahead(stands[id],stand_goals[id],next-stands[id],PI*.6))
		if not hit.is_empty():blocked_reason=str(hit.error);blocked_by=_kit_of(id);continue
		if blocked_by==_kit_of(id):blocked_reason="";blocked_by=""
		stands[id]=next
		if stands[id]<=0.0 or stands[id]>=1.0:stand_rest[id]=stands[id]
	if not is_equal_approx(slide,slide_goal):
		# Stiff over the blind-mate seat: the last 50 mm into the pedestal.
		var seating: bool=slide_goal<slide and slide<=SEAT_M/float(spec.slide.travel)+EPS and game.model.assemblies.keel.location=="support:keel_slide"
		var next: float=move_toward(slide,slide_goal,delta*SLIDE_SPEED*(.25 if seating else 1.0))
		var hit: Dictionary=_slide_hit(slide,EquipmentMotion.ahead(slide,slide_goal,next-slide,float(spec.slide.travel)))
		if not hit.is_empty():blocked_reason=str(hit.error);blocked_by="keel"
		else:
			if blocked_by=="keel":blocked_reason="";blocked_by=""
			var was_in: bool=slide<=0.0
			slide=next
			# Running in is the supported install of the keel into the pelvis.
			if slide<=0.0 and slide_goal==0.0 and not was_in and _keel_on_carriage():_seat_keel()
	_sync_moving()
	sync()

func _sync_moving() -> void:
	moving=not (is_equal_approx(slide,slide_goal) and STANDS.all(func(id):return is_equal_approx(stands[id],stand_goals[id])))

func _kit_of(stand: String) -> String:return "stand_"+stand.get_slice("_",2)

## A let-go plug part-way along its tail springs to its nearer end; home, it couples.
func _spring_plugs(delta: float) -> void:
	for kit_id in PLUGS:
		var key: String=PLUGS[kit_id]
		var rest: float=0.0 if coupled[key] else 1.0
		if kit.held_id()==kit_id or is_equal_approx(float(plug_p[key]),rest):continue
		var end: float=0.0 if float(plug_p[key])<.5 and _plug_error(key,-1).is_empty() else 1.0
		plug_p[key]=move_toward(float(plug_p[key]),end,delta*PLUG_SPRING)
		if float(plug_p[key])<=PLUG_SNAP/PLUG_STROKE and not coupled[key]:
			if request("couple:"+key).is_empty():kit._play(kit_id,"clunk")
			else:plug_p[key]=1.0

## Guarded turnover: the socket (and nothing of the stand) swept from `from` to `to`.
func _stand_hit(stand: String, from: float, to: float) -> Dictionary:
	var owner: String=HOLDS[stand]
	if is_equal_approx(from,to) or game.model.assemblies[owner].location!="support:"+stand:return {}
	var body: Node3D=game.runtime.node(owner)
	if body==null:return {}
	var shapes: Array[Dictionary]=[]
	Sweep.collect_shapes(body,_socket_pose(stand,from).affine_inverse(),shapes)
	if shapes.is_empty():return {}
	var excluded: Array[RID]=hardware.duplicate()
	Sweep.collect_rids(body,excluded)
	var samples: int=Sweep.steps(_socket_pose(stand,from),_socket_pose(stand,to),.9,.025)
	return EquipmentMotion.sweep(self,[{"shapes":shapes,"margin":.001}],samples,func(w: float) -> Transform3D:return _socket_pose(stand,lerpf(from,to,w)),excluded)

## Guarded drawer: the carriage, its arm and T-bar and the keel on it swept
## from `from` to `to`. The keel blind-mates into the hip and the slide runs
## through the heavy module rig by design; the player holding the T-bar leads it.
func _slide_hit(from: float, to: float, with_keel: bool = false) -> Dictionary:
	if is_equal_approx(from,to):return {}
	var s: Dictionary=spec.slide
	var center: Vector3=_v(s.carriage_center);var size: Vector3=_v(s.carriage_size);var handle: Vector3=_v(s.handle)
	var frame:=func(at: float) -> Transform3D:return Transform3D(Basis.IDENTITY,Vector3(0,0,-float(s.travel)*at))
	var shapes: Array[Dictionary]=[]
	var carriage:=BoxShape3D.new();carriage.size=size
	shapes.append({"shape":carriage,"transform":Transform3D(Basis.IDENTITY,center)})
	var front: float=center.z-size.z/2
	var arm:=BoxShape3D.new();arm.size=Vector3(.34,.06,front-handle.z+.04)
	shapes.append({"shape":arm,"transform":Transform3D(Basis.IDENTITY,Vector3(handle.x,handle.y,(front+handle.z)/2-.02))})
	var excluded: Array[RID]=hardware.duplicate()
	var keel: Node3D=game.runtime.node("keel")
	if keel!=null and (with_keel or _keel_on_carriage()):
		Sweep.collect_shapes(keel,frame.call(from).affine_inverse(),shapes)
	if keel!=null:Sweep.collect_rids(keel,excluded)
	if game.runtime.node("pelvis")!=null:Sweep.collect_rids(game.runtime.node("pelvis"),excluded)
	var supports=game.equipment.get_equipment("module_supports")
	if supports!=null:excluded.append_array(supports.hardware)
	if kit.held_id()=="keel" and game.get("player")!=null:
		excluded.append(game.player.get_rid())
		if carried_body()!=null:excluded.append(carried_body().get_rid())
	var samples: int=Sweep.steps(frame.call(from),frame.call(to),0.0,.025)
	return EquipmentMotion.sweep(self,[{"shapes":shapes,"margin":.001}],samples,func(w: float) -> Transform3D:return frame.call(lerpf(from,to,w)),excluded)

# Hand controls (rig_controls.gd) ------------------------------------------
func kit_value(id: String) -> float:
	if WHEELS.has(id):return float(stands[WHEELS[id]])
	if id=="keel":return slide
	if PLUGS.has(id):return float(plug_p[PLUGS[id]])
	return 0.0

## In at its end with the keel still on the carriage, the T-bar pushes: the
## push seats the keel.
func kit_verb(id: String) -> String:
	return "Push" if id=="keel" and _keel_waits_in() else ""

## In at the in end with a finished keel still on the carriage (a pull that
## was stopped, a seat that was refused): a push seats it.
func _keel_waits_in() -> bool:
	return slide<=0.0 and _keel_on_carriage() and _slide_error(-1).is_empty()

func kit_at_end(id: String, direction: int) -> bool:
	var value: float=kit_value(id)
	return value>=1.0-EPS if direction>0 else value<=EPS

## The interlock for one handle's direction: +1 turns a socket upright, pulls
## the drawer out or draws a plug out; -1 the other way. 0: refused only if
## every way it can still go is. The handle's own motion never refuses it.
func kit_error(id: String, direction: int) -> String:
	if game.paused:return "Resume before operating the rig."
	if direction==0:
		var reason:=""
		for way in [1,-1]:
			if kit_at_end(id,way):continue
			var error:=kit_error(id,way)
			if error.is_empty():return ""
			if reason.is_empty():reason=error
		return reason
	if kit_at_end(id,direction):return ""
	var error:=""
	if WHEELS.has(id):error=_stand_error(WHEELS[id],direction)
	elif id=="keel":error=_slide_error(direction)
	elif PLUGS.has(id):return _plug_error(PLUGS[id],direction)
	else:return "Unknown rig control."
	return error if not error.is_empty() else game.hands.error(equipment_id)

## A plug drawn out of a coupled seat or pushed home into a free one changes
## the coupling: the coupling's own refusal and any slot gate it holds.
func _plug_error(key: String, direction: int) -> String:
	if (direction<0)==bool(coupled[key]):return ""
	return game.equipment.control_error(self,"couple:"+key)

## A wheel's place: its socket chases it. A grab's place: the drawer or plug chases it.
func kit_goal(id: String, value: float) -> void:
	if WHEELS.has(id):
		var stand: String=WHEELS[id]
		stand_goals[stand]=clampf(value,0.0,1.0)
		if is_equal_approx(stand_goals[stand],stands[stand]) and blocked_by==id:blocked_reason="";blocked_by=""
		_sync_moving()
	elif id=="keel":_keel_goal(value)
	elif PLUGS.has(id):_plug_goal(PLUGS[id],id,value)

func _keel_goal(value: float) -> void:
	var goal: float=clampf(value,0.0,1.0)
	if goal<=EPS and _keel_waits_in():
		# The hand pushing in at the in end seats a keel left on the carriage,
		# once per push, not every frame.
		if not seat_tried:seat_tried=true;_seat_keel()
		slide_goal=slide;_sync_moving();return
	seat_tried=false
	if absf(goal-slide)<=EPS:
		# Held still or let go: the drawer stays where it is, any hold cleared.
		slide_goal=slide
		if blocked_by=="keel":blocked_reason="";blocked_by=""
		_sync_moving();return
	if goal>slide and slide<=0.0 and not game.model.assemblies.keel.parent.is_empty():
		# A seated keel ignores a hand wavering inside the seat's 50 mm (the
		# kit's `want`: no chatter); a real pull takes it back onto the carriage.
		if kit.held_id()=="keel" and float(kit.grab.get("want",goal))<SEAT_M/float(spec.slide.travel):return
		var error: String=_unseat_keel()
		if not error.is_empty():blocked_reason=error;blocked_by="keel";return
	slide_goal=goal;moving=true

func _keel_on_carriage() -> bool:return game.model.assemblies.keel.location=="support:keel_slide"

## Running in is the supported install of the keel into the pelvis: one clunk.
func _seat_keel() -> bool:
	var result: Dictionary=game.model.install_supported("pelvis","keel","keel","keel_slide")
	if not result.ok:blocked_reason=str(result.error);blocked_by="keel";return false
	game.runtime.mount("pelvis","keel","keel");game.refresh_assembly_collision("pelvis")
	if blocked_by=="keel":blocked_reason="";blocked_by=""
	kit._play("keel","clunk")
	return true

## A seated keel comes back onto the carriage only when the drawer can move:
## the first step out is swept with the keel aboard first, so a pull that is
## stopped never leaves the keel unseated at the in end.
func _unseat_keel() -> String:
	var hit: Dictionary=_slide_hit(0.0,EquipmentMotion.ahead(0.0,1.0,SLIDE_SPEED/60.0,float(spec.slide.travel)),true)
	if not hit.is_empty():return str(hit.error)
	var result: Dictionary=game.model.undo_supported("pelvis","keel_slide")
	return "" if result.ok else str(result.error)

## Home, a plug couples; drawn past its last 15 mm it uncouples. A seated
## plug ignores a hand wavering inside that zone (no chatter): the kit's
## `want` is where the hand is, before its speed cap.
func _plug_goal(key: String, kit_id: String, value: float) -> void:
	var p: float=clampf(value,0.0,1.0)
	var snap: float=PLUG_SNAP/PLUG_STROKE
	var want: float=float(kit.grab.get("want",p)) if kit.held_id()==kit_id else p
	if coupled[key]:
		if want<=snap:plug_p[key]=0.0;return
		if not request("couple:"+key).is_empty():plug_p[key]=0.0;return
		plug_p[key]=maxf(p,snap+.01);return
	if p<=snap:
		if request("couple:"+key).is_empty():kit._play(kit_id,"clunk")
		return
	plug_p[key]=p

## One lamp per rig mechanism: green at a stop, red while held up, dark while
## it moves. The plugs are robot-side and carry none.
func kit_lamp(id: String) -> int:
	if blocked_by==id and not blocked_reason.is_empty():return -1
	if WHEELS.has(id):
		var stand: String=WHEELS[id]
		return 1 if (stands[stand]<=0.0 or stands[stand]>=1.0) and is_equal_approx(stands[stand],stand_goals[stand]) else 0
	if id=="keel":return 1 if (slide<=0.0 or slide>=1.0) and is_equal_approx(slide,slide_goal) else 0
	return 0

## A plug seats into the build it rides (geometry review: its sweep ignores that build).
func kit_sweep_exclusions(id: String) -> Array[RID]:
	var result: Array[RID]=[]
	if PLUGS.has(id):
		var top: Node3D=game.runtime.node(game.model.top_level(str(spec.couplings[PLUGS[id]].owner)))
		if top!=null:Sweep.collect_rids(top,result)
	return result

## The stage runner holds a mechanism's action; the player's control is a kit
## handle (geometry review: the reach check judges that handle).
func control_action(action: String) -> String:
	var id:=_command_kit(action)
	return action if id.is_empty() else "kit:"+id

func _command_kit(command: String) -> String:
	var arg: String=command.get_slice(":",1)
	match command.get_slice(":",0):
		"turn":return "stand_"+arg.get_slice("_",2) if stands.has(arg) else ""
		"slide":return "keel"
		"couple":return "plug_"+arg if coupled.has(arg) else ""
	return ""

## The way a row's handle must go: upright, out, or a plug home.
func _command_direction(command: String) -> int:
	match command.get_slice(":",0):
		"turn":return 1
		"slide":return -1 if command.ends_with(":in") else 1
		"couple":return -1
	return 0

# Manual ------------------------------------------------------------------
func manual_commands() -> Array:return command_ids(spec)

## Manual commands for a rig spec (also the authoring check's vocabulary).
static func command_ids(rig_spec: Dictionary) -> Array:
	var result: Array=["slide:out","slide:in"]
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
	var id:=_command_kit(command)
	return [] if id.is_empty() else ["kit:"+id]

## Every handle is an on-rig control: the row's handle glows only once it can
## go the way the row needs (decision A6).
func manual_control_entries(objective: Dictionary) -> Array[Dictionary]:
	var command := str(objective.get("command",""))
	var actions := manual_control_actions(objective)
	var result: Array[Dictionary]=[]
	if actions.is_empty():return result
	var id:=_command_kit(command)
	if not id.is_empty() and not kit_error(id,_command_direction(command)).is_empty():return result
	for entry in controls():
		if not actions.has(str(entry.action)):continue
		if id.is_empty() and not action_error(str(entry.action)).is_empty():continue
		result.append(entry)
	return result

## The row's name is the handle's: "Socket stand: turn it upright".
func command_label(action: String, _task: String = "") -> String:
	match action.get_slice(":",0):
		"turn":return "turn it upright"
		"slide":return "push it in" if action.ends_with(":in") else "pull it out"
		"couple":return "push it in"
		"fasten":return "Fasten the captive screws"
	return ""

func manual_subject(objective: Dictionary) -> String:
	var command := str(objective.get("command",""))
	var id:=_command_kit(command)
	return "" if id.is_empty() else str(kit.specs[id].label)

func manual_state() -> Dictionary:
	var state := {"slide":"out" if slide_goal>.5 and is_equal_approx(slide,1.0) else "in" if slide<=0.0 else "moving"}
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
		"couple":return {command.get_slice(":",1):true}
		"fasten":return {command:spec.fasten_groups.get(command.trim_prefix("fasten:"),[]).size()}
	return {}

func manual_proves(condition: Dictionary) -> bool:return false

## The cone points at the row's handle until the player finds it, then at the ghost.
func manual_target(objective: Dictionary) -> Variant:
	return manual_target_after_control(objective,Marker.bounds_of(ghost))

## The current row's ghost (hip.md §2): the socket upright on its stand, the
## keel at the drawer's goal end, a plug home. Green once it is there.
func objective_target() -> Dictionary:
	var guide=game.get("manual_control_guidance")
	if guide==null or guide.get("machine")!=self:return {}
	var command: String=str(guide.objective.get("command",""))
	var arg: String=command.get_slice(":",1)
	match command.get_slice(":",0):
		"turn":
			if not stands.has(arg) or game.model.assemblies[HOLDS[arg]].location!="support:"+arg:return {}
			return {"id":HOLDS[arg],"pose":_socket_pose(arg,1.0),"ready":stands[arg]>=1.0}
		"slide":
			if arg=="in":
				# Green once the keel is seated in the pedestal, not merely run in.
				if game.model.assemblies.keel.parent=="pelvis":return {"id":"keel","pose":_keel_pose(0.0),"ready":true}
				if not _keel_on_carriage():return {}
				return {"id":"keel","pose":_keel_pose(0.0),"ready":false}
			if not _keel_on_carriage():return {}
			return {"id":"keel","pose":_keel_pose(1.0),"ready":is_equal_approx(slide,1.0)}
		"couple":
			var kit_id: String="plug_"+arg
			if not coupled.has(arg) or not kit.parts[kit_id].root.is_visible_in_tree():return {}
			return {"node":kit.parts[kit_id].grip,"key":"plug:"+arg,"pose":kit.parts[kit_id].root.global_transform,"ready":coupled[arg]}
	return {}

func _refresh_ghost() -> void:
	if not is_instance_valid(ghost):return
	var target: Dictionary=objective_target()
	if target.is_empty():ghost.clear();return
	if target.has("id"):ghost.show_target(target.id,target.pose)
	else:ghost.show_node(target.node,target.key,target.pose)
	RigTarget.show_ready(ghost.material,target.ready)

## Slot gates read the couplings: they toggle.
func action_effect(action: String) -> Dictionary:
	if action.begins_with("kit:") and PLUGS.has(action.trim_prefix("kit:")):action="couple:"+PLUGS[action.trim_prefix("kit:")]
	var verb: String=action.get_slice(":",0);var arg: String=action.get_slice(":",1)
	if verb=="couple" and coupled.has(arg):return {arg:not coupled[arg]}
	return {}
func neutral_action(action: String) -> bool:
	if action.begins_with("kit:"):return not PLUGS.has(action.trim_prefix("kit:"))
	return action.get_slice(":",0) in ["turn","slide","fasten"]

# Placement rules on its supports ----------------------------------------
func placement_error(owner: String, sid: String) -> String:
	if owner in ["socket_l","socket_r"] and sid!="root":
		var stand: String="socket_stand_"+owner.get_slice("_",1)
		if game.model.assemblies[owner].location=="support:"+stand and not stands[stand]<=0.0:return "Turn the socket stand bowl-up first."
	if owner=="keel" and game.model.assemblies.keel.location=="support:keel_slide" and not (slide_goal>.5 and is_equal_approx(slide,1.0)):return "Pull the keel slide out first."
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

func status_text() -> String:return blocked_reason

func capture() -> Dictionary:
	# A stand is saved at its goal end, or where it last seated if a hand left
	# it part-way. The slide is saved out until it is fully in: the keel
	# installs only at the end of the run in.
	# Version 2: the cylinder jig's wheel and clamp are gone (2026-12-23).
	var rest: Dictionary={}
	for id in STANDS:rest[id]=stand_goals[id] if stand_goals[id]<=0.0 or stand_goals[id]>=1.0 else stand_rest[id]
	return {"version":2,"stands":rest,"slide":1.0 if slide>0.0 or slide_goal>.5 else 0.0,"coupled":coupled.duplicate()}

## Saved at rest: a moving stand or slide is saved at its goal.
func validate(data: Variant, _candidate: AssemblyModel = null, _world: Dictionary = {}) -> Array[String]:
	if not Codec.same_keys(data,capture().keys()) or data.version!=2:return ["Invalid hip rig state."]
	if not Codec.same_keys(data.stands,STANDS) or not Codec.same_keys(data.coupled,COUPLINGS):return ["Invalid hip rig state."]
	if not data.slide in [0,0.0,1,1.0]:return ["Hip rig motion must rest at an end stop."]
	return []

func apply(data: Dictionary) -> void:
	for id in STANDS:stands[id]=1.0 if float(data.stands[id])>.5 else 0.0;stand_goals[id]=stands[id];stand_rest[id]=stands[id]
	slide=float(data.slide);slide_goal=slide
	coupled=data.coupled.duplicate();moving=false;blocked_reason="";blocked_by="";motion_obstruction={}
	for id in COUPLINGS:plug_p[id]=0.0 if coupled[id] else 1.0
	sync()
