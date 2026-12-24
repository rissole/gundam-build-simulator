extends CraneParticipant
## The Foot cradle: the foot rig's build fixture (FA-02 frame-up foot,
## design/legs/foot-and-ankle/build-design.md). A roll head beyond the toe
## carries two clamp beams with the rear jaws and a toe carriage; a core prop
## rises through the frame centre. One hand control per mechanism, beside it
## (rig control kit, rig_controls.gd): the roll ring, whose pins ride the
## turning yoke and are hauled round one after another; a hand chain on its post
## that raises and lowers the core prop's screw jack; the toe carriage's
## handwheel on its lead screw (you are the motor); and toggle handles for the
## rear clamps (one linkage for all four jaws) and the toe clamp. The sole support is the foot carrier's own mechanism; this cradle
## only reads it. This script keeps the mechanism, its state and its solids;
## foot_cradle_look.gd draws the structure.
## The prop and the carriage hold two subassemblies as stations while the player
## builds them (the ankle ring, the forefoot frame); reaching the pin line or
## JOINED seats them in the foot. Opening the rear clamps over a raised sole
## support hands the foot to the carrier. Placement rules (underside work with
## the cradle rolled, ring work at PREP) refuse only the placement; gates on later
## slots hold the controls their slots depend on.
signal changed
const Layout = preload("res://scripts/hangar_layout.gd")
const Codec = preload("res://scripts/pose_codec.gd")
const RigTarget = preload("res://scripts/rig_target.gd")
const EquipmentButton = preload("res://scripts/equipment_button.gd")
const Look = preload("res://scripts/foot_cradle_look.gd")
const SAVE_SHAPE = 1
## Hand controls and the actions (automation's and the manual's) each one works.
const KIT = {"roll":["roll+","roll-"],"prop":["prop+","prop-"],"carriage":["carriage+","carriage-"],"clamps":["clamps"],"toe":["toe"]}
## Metres the toe carriage moves per turn of its handwheel, and its top speed under the wheel.
const WHEEL_UNITS = .1
const WHEEL_SPEED = 1.0
## How far the rear jaw bars and the toe jaws open, metres (foot design H5, H4).
const REAR_OPEN = .06
const TOE_OPEN = .05
const HOLDS = ["roll+","roll-","prop+","prop-","carriage+","carriage-"]
const TAPS = ["clamps","toe"]
const MANUAL_COMMANDS = ["carriage:load","clamps:close","toe:close","roll:90","roll:0","prop:prep","prop:load","prop:pin_line","prop:retract","carriage:joined","toe:open","carriage:stow","clamps:open"]
const EPS = .0005
const Sweep = preload("res://scripts/motion_sweep.gd")
const EquipmentMotion = preload("res://scripts/equipment_motion.gd")
const FOOT = "foot"
const RING = "ring"
const FOREFOOT = "forefoot"
var layout: Node3D
var home: Transform3D
var axis: Vector3
var rear_clamps_closed := false
var toe_clamp_closed := false
var roll_deg := 0.0
## Prop top height above the floor.
var prop_y := 0.0
## Toe carriage offset toward the toe from JOINED, metres.
var carriage := .3
## Transient input and motion; never saved.
var jog := ""
var jog_done := false
var moving := false
var blocked_reason := ""
## Which mechanism the blocked_reason holds up (its lamp shows red).
var blocked_by := ""
## The ring's and the chain's pull scale the jog's speed (1 for automation).
var jog_rate := 1.0
## The toe carriage chases its handwheel here (metres from JOINED); < 0 when idle.
var carriage_goal := -1.0
var kit: RigControls
## What each clamp handle slides, as the look built it ({node, closed, out}):
## the two rear jaw bars (two jaws each) and the two toe jaws.
var rear_jaws: Array[Dictionary] = []
var toe_jaws: Array[Dictionary] = []
var roll_pivot: Node3D
var beams: Node3D
var carriage_node: Node3D
var prop_node: Node3D
## The toe carriage's lead screw: it turns with the carriage's travel.
var lead_screw: MeshInstance3D
## The drive shaft the core prop's hand chain turns, down the side of its post.
var prop_shaft: Node3D
var prop_station: Node3D
var carriage_station: Node3D
var ghost: Node3D
var placement_rules: Dictionary = {}
var solids: Array[StaticBody3D] = []
## 0 standing, 1 folded into the rig base once the empty jig has opened.
var fold := 0.0

func save_version() -> int:return SAVE_SHAPE

func setup(workshop: Node3D, scene_layout: Node3D) -> void:
	game = workshop;layout = scene_layout;equipment_id = "foot_jig";spec = Layout.layout().foot_jig
	home = Layout.authored_pose(spec.home);axis = AssemblyRuntime.vec(spec.axis)
	prop_y = float(spec.prop.stops.retracted);carriage = float(spec.carriage.offsets.build)
	for key in game.config.get("foot_placement",{}).get("underside",[]):placement_rules[key] = "underside"
	_build()
	ghost = RigTarget.new(game.runtime);game.add_child(ghost)
	game.model.changed.connect(_model_changed)
	_pose()

# ------------------------------------------------------------------ geometry
## The mechanism's frames and solids. The cradle's collision is these boxes
## only (the roll head, both clamp beams, the toe carriage bar) plus the kit
## table's in the blockout; foot_cradle_look.gd draws everything.
func _build() -> void:
	var head: Dictionary = spec.head
	_solid(self,"FootJigRollHead",AssemblyRuntime.vec(head.center),AssemblyRuntime.vec(head.size))
	roll_pivot = Node3D.new();roll_pivot.name = "FootJigRoll";add_child(roll_pivot)
	roll_pivot.position = Vector3(axis.x,axis.y,float(head.center[2]))
	beams = Node3D.new();beams.name = "ClampBeams";roll_pivot.add_child(beams)
	var b: Dictionary = spec.beams
	var length: float = float(b.z[1])-float(b.z[0])
	var zc: float = (float(b.z[0])+float(b.z[1]))/2-float(head.center[2])
	for side in [-1,1]:_solid(beams,"ClampBeam",Vector3(side*float(b.x),float(b.y),zc),Vector3(float(b.size[0]),float(b.size[1]),length))
	carriage_node = Node3D.new();carriage_node.name = "ToeCarriage";beams.add_child(carriage_node)
	var c: Dictionary = spec.carriage
	_solid(carriage_node,"ToeCarriageBar",Vector3(0,float(c.y),0),AssemblyRuntime.vec(c.size))
	prop_node = Node3D.new();prop_node.name = "CoreProp";add_child(prop_node)
	# Stations hold the subassemblies the player builds on the rig.
	prop_station = Node3D.new();prop_station.name = "FootPropStation";add_child(prop_station)
	carriage_station = Node3D.new();carriage_station.name = "FootCarriageStation";add_child(carriage_station)
	for pair in [[prop_station,"foot_prop",RING],[carriage_station,"foot_carriage",FOREFOOT]]:
		pair[0].set_meta("accepts_builds",[pair[2]])
		pair[0].set_meta("station_error",station_error.bind(pair[1]))
		pair[0].set_meta("work_volume",Vector3.ONE*3.0);pair[0].set_meta("work_radius",1.5)
		game.stations[pair[1]] = pair[0]
	# The look draws the pit plate and the kit table; the layout keeps their
	# blockout boxes undrawn ("hidden"), as the table's collision and the pit's records.
	# The handles first: the look draws round them.
	_hand_controls()
	Look.new().build(self)

func _solid(parent: Node3D, id: String, at: Vector3, size: Vector3) -> void:
	var body := StaticBody3D.new();parent.add_child(body);body.name = id+"Collision";body.position = at
	var shape := CollisionShape3D.new();shape.shape = BoxShape3D.new();shape.shape.size = size;body.add_child(shape)
	# Refusals name what a carried part hits (player_names.gd).
	body.set_meta("player_name",{"ClampBeam":"rear clamp","ToeCarriageBar":"toe carriage"}.get(id,"Foot cradle"))
	hardware.append(body.get_rid());solids.append(body)

## Where the handles sit (foot design H1-H5). The look builds what each bolts to.
## H1, the roll ring: the back of the yoke's hub plate on the roll axis (roll
## frame), where its spokes bolt on (foot_cradle_look.gd draws the hub).
func roll_hub() -> Vector3:return Vector3(0,0,float(spec.head.size[2])/2+.256)
## Its fixed detent, on the corner of the head plate's front face (world).
func roll_detent() -> Vector3:return Vector3(axis.x+.43,axis.y+.47,float(spec.head.center[2])+float(spec.head.size[2])/2+.126)
## H2, the core prop's hand chain: its wheel's centre, on a post east of the
## pit. It stands north of the prop's line, so the ring stays in view (world).
func prop_wheel() -> Vector3:return Vector3(16.4,2.1,float(spec.prop.z)-.35)
## H3's hub, off the west beam's outer face (beam frame).
func wheel_hub() -> Vector3:
	return Vector3(-float(spec.beams.x)-float(spec.beams.size[0])/2-.25,-.2,float(spec.carriage.z_joined)+.4-float(spec.head.center[2]))
## H4's pivot on the toe carriage (carriage frame) and H5's between the west rear jaws (beam frame).
func toe_toggle() -> Vector3:return Vector3(-.9,-.05,0)
func rear_toggle() -> Vector3:
	return Vector3(-.9,-.05,(float(spec.rear_jaws.z[0])+float(spec.rear_jaws.z[1]))/2-float(spec.head.center[2]))

## The hand controls (rig design language A5, A9; foot design H1-H5), each on or
## beside what it moves. Stands are where a person works them; tests aim from there.
func _hand_controls() -> void:
	kit = RigControls.new();add_child(kit);kit.setup(game,self)
	var head: Dictionary = spec.head
	var face_z: float = float(head.center[2])-float(head.size[2])/2
	# H1 on the yoke, its pins toward the toe end. From the north-east corner,
	# clear of all that rolls (0.45 m), the near side of the ring comes down as
	# the foot goes over, with the foot behind it.
	kit.add({"id":"roll","type":"ring","label":"Foot roll","mount":roll_pivot,"at":roll_hub(),"basis":Basis(Vector3.UP,PI),
		"radius":.1,"speed":float(spec.roll_speed),"range":[0.0,90.0],"detent":{"mount":self,"at":roll_detent()},"keep":foot_marks,
		"lamp":true,"stand":Vector3(axis.x+1.3,.05,face_z-.25)})
	game.sign_panel(self,"FOOT CRADLE",Vector3(axis.x+.25,1.22,face_z-.016),Vector2(.7,.16),26,.0015,PI)
	# H2: the chain hangs toward you from its post east of the pit, the hauling
	# strand on the prop's side. The post and its shaft stand 0.5 m clear of
	# the foot rolled 60° (equipment clearance). A 1.3 m/s haul is the prop's top speed.
	var wheel := prop_wheel()
	kit.add({"id":"prop","type":"chain","label":"Core prop","mount":self,"at":wheel,"basis":Basis(Vector3.FORWARD,Vector3.UP,Vector3.RIGHT),
		"side":-1.0,"drop":1.44,"hands":[.36,1.26],"per_unit":kit.OWN.chain.FASTEST/float(spec.prop.speed),"hauls":1,"post":true,
		"lamp":Vector3(wheel.x-kit.OWN.chain.CHAIN_OUT,1.45,wheel.z),"lamp_normal":Vector3.RIGHT,"stand":Vector3(wheel.x+.7,.05,float(spec.prop.z))})
	var c: Dictionary = spec.carriage
	var beam_x: float = -float(spec.beams.x)-float(spec.beams.size[0])/2
	var aisle := Basis(Vector3.BACK,Vector3.UP,Vector3.LEFT)
	var toward := Basis(Vector3.LEFT,Vector3.UP,Vector3.FORWARD)
	# H3: the handwheel on a gearbox on the west beam faces the aisle; clockwise
	# winds the carriage toward JOINED along the lead screw. The hinge stays in view.
	var hub := wheel_hub()
	var stops: Array = [0.0,float(c.offsets.build),float(c.offsets.stow)]
	kit.add({"id":"carriage","type":"wheel","label":"Toe carriage","mount":beams,"at":hub,"basis":aisle,
		"radius":.2,"units_per_turn":WHEEL_UNITS,"clockwise":-1.0,"range":[0.0,float(c.offsets.stow)],"detents":[float(c.offsets.build)],
		"settle":stops,"stiff":.01,"standoff":.08,"lamp":true,"stand":Vector3(axis.x-1.55,.05,hub.z+float(head.center[2]))})
	# H4, H5: toggles on their posts, open with the handle up, closed 110° toward you.
	var toe := toe_toggle();var rear := rear_toggle()
	kit.add({"id":"toe","type":"toggle","label":"Toe clamp","mount":carriage_node,"at":toe,"basis":toward,
		"open":0.0,"closed":110.0,"length":.3,"lamp":true,"stand_offset":Vector3(-.65,0,0)})
	kit.add({"id":"clamps","type":"toggle","label":"Rear clamps","mount":beams,"at":rear,"basis":toward,
		"open":0.0,"closed":110.0,"length":.3,"lamp":true,
		"stand":Vector3(axis.x-1.55,.05,rear.z+float(head.center[2]))})

# ------------------------------------------------------------------ frames
func roll_transform(degrees: float = roll_deg) -> Transform3D:
	var pivot := Vector3(axis.x,axis.y,0)
	return Transform3D(Basis.IDENTITY,pivot)*Transform3D(Basis(Vector3.BACK,-deg_to_rad(degrees)),Vector3.ZERO)*Transform3D(Basis.IDENTITY,-pivot)

## What the roll ring's hand keeps in view: the foot's crown, toe, heel, sole
## and both flanks (world).
func foot_marks() -> Array:
	var foot := foot_pose()
	return [Vector3(0,.95,0),Vector3(0,.4,-1.6),Vector3(0,.2,1.2),Vector3(0,-.55,-.3),Vector3(-.75,.2,0),Vector3(.75,.2,0)].map(func(mark):return foot*mark)

func foot_pose(degrees: float = roll_deg) -> Transform3D:return roll_transform(degrees)*home

## The ring body on the prop: its pin-line pose raised to the prop height.
func ring_pose(height: float = prop_y) -> Transform3D:
	var seat: Transform3D = home*game.runtime.local_slot_pose(FOOT,RING)
	return seat.translated(Vector3.UP*(height-float(spec.prop.stops.pin_line)))

## The forefoot body on the carriage, `offset` metres toward the toe from JOINED.
func forefoot_pose(offset: float = carriage, degrees: float = roll_deg) -> Transform3D:
	return foot_pose(degrees)*Transform3D(Basis.IDENTITY,Vector3(0,0,-offset))*game.runtime.local_slot_pose(FOOT,FOREFOOT)

## The prop takes the ring only at PREP; the carriage takes the forefoot only upright at BUILD.
func station_error(build: String, station: String) -> String:
	if station=="foot_prop":return "" if prop_stop()=="prep" and not moving else _raise_prop()
	if roll_stop()!="0":return _first("Roll the foot upright first.","roll-")
	return "" if carriage_stop()=="build" and not moving else "Move the toe carriage to BUILD."

func _location(id: String) -> String:return str(game.model.assemblies[id].location) if game.model.assemblies.has(id) else ""
func foot_on_jig() -> bool:return _location(FOOT)=="support:foot_jig"
func ring_on_prop() -> bool:return _location(RING)=="support:foot_prop"
func forefoot_on_carriage() -> bool:return _location(FOREFOOT)=="support:foot_carriage"
func ring_seated() -> bool:return game.model.assemblies[RING].parent==FOOT
func forefoot_joined() -> bool:return game.model.assemblies[FOREFOOT].parent==FOOT
func _filled(owner: String, sid: String) -> bool:return not str(game.model.assemblies[owner].slots.get(sid,"")).is_empty()
func _all_filled(owner: String, sids: Array) -> bool:return sids.all(func(sid):return _filled(owner,sid))
func _carrier() -> Node:return game.equipment.get_equipment("foot_carrier")
func sole_parked() -> bool:
	var carrier = _carrier()
	return carrier==null or carrier.park>=1-EPS
func sole_at_handover() -> bool:
	var carrier = _carrier()
	return carrier!=null and carrier.at_handover()
func _rear_rails() -> bool:return _filled(FOOT,"FA-100__001") or _filled(FOOT,"FA-100__002")
func _drives_pinned(prefix: String) -> bool:
	var definition: Dictionary = game.runtime.definition(FOOT)
	return definition.slots.keys().filter(func(sid):return sid==prefix or sid.begins_with(prefix+"/")).all(func(sid):return _filled(FOOT,sid))
func _forefoot_held() -> bool:return forefoot_joined() and _drives_pinned("toe_drive")

# ------------------------------------------------------------------ state
func _stop_name(value: float, stops: Dictionary, tolerance: float) -> String:
	for key in stops:
		if absf(value-float(stops[key]))<=tolerance:return key
	return "between"
func prop_stop() -> String:return _stop_name(prop_y,spec.prop.stops,EPS)
func carriage_stop() -> String:return _stop_name(carriage,spec.carriage.offsets,EPS)
func roll_stop() -> String:return "0" if roll_deg<=EPS else ("90" if roll_deg>=90-EPS else "between")

func manual_state() -> Dictionary:
	return {"rear_clamps_closed":rear_clamps_closed,"toe_clamp_closed":toe_clamp_closed,"roll":roll_stop(),"prop":prop_stop(),"carriage":carriage_stop(),
		"ring_loaded":ring_on_prop() or ring_seated(),"forefoot_loaded":forefoot_on_carriage() or forefoot_joined(),"ring_seated":ring_seated(),"forefoot_joined":forefoot_joined()}

func manual_commands() -> Array:return MANUAL_COMMANDS
func manual_effect(objective: Dictionary) -> Dictionary:
	return {"carriage:load":{"forefoot_loaded":true},"clamps:close":{"rear_clamps_closed":true},"toe:close":{"toe_clamp_closed":true},
		"roll:90":{"roll":"90"},"roll:0":{"roll":"0"},"prop:prep":{"prop":"prep"},"prop:load":{"ring_loaded":true},"prop:pin_line":{"ring_seated":true},
		"prop:retract":{"prop":"retracted"},"carriage:joined":{"forefoot_joined":true},"toe:open":{"toe_clamp_closed":false},
		"carriage:stow":{"carriage":"stow"},"clamps:open":{"rear_clamps_closed":false}}.get(str(objective.get("command","")),{})
## Slot gates read the rear clamps (armour) and the carriage (toe cap).
func action_effect(action: String) -> Dictionary:
	if action.begins_with("kit:"):return action_effect(KIT.get(action.trim_prefix("kit:"),[""])[0])
	match action:
		"clamps":return {"rear_clamps_closed":null}
		"toe":return {"toe_clamp_closed":null}
		"roll+","roll-":return {"roll":null}
		"prop+","prop-":return {"prop":null,"ring_seated":null}
		"carriage+","carriage-":return {"carriage":null,"forefoot_joined":null}
	return {}
func command_label(action: String, _task: String = "") -> String:
	return {"carriage:load":"set FA-104-A in the toe jaws","clamps:close":"close","toe:close":"close","roll:90":"pull the pins down","roll:0":"push the pins up",
		"prop:prep":"haul it up to PREP with S","prop:load":"set FA-200 on the prop pads","prop:pin_line":"run it down with W","prop:retract":"run it all the way down with W","carriage:joined":"turn it in",
		"toe:open":"open","carriage:stow":"turn it out to STOW","clamps:open":"open"}.get(action,"")
## The hand control a command uses (empty for placements).
func _command_control(objective: Dictionary) -> String:
	var command := str(objective.get("command",objective.get("via",{}).get("command","")))
	if command in ["carriage:load","prop:load"]:return ""
	return command.get_slice(":",0) if KIT.has(command.get_slice(":",0)) else ""
func manual_subject(objective: Dictionary) -> String:
	var id := _command_control(objective)
	return str(kit.specs[id].label) if not id.is_empty() and kit!=null else "Foot cradle"
## Every handle is an on-rig control: the manual cues the one its command uses.
func manual_control_actions(objective: Dictionary) -> Array:
	var id := _command_control(objective)
	return [] if id.is_empty() else ["kit:"+id]
## The cue waits until the handle can go the way the objective needs.
const COMMAND_DIRECTION = {"roll:90":1,"roll:0":-1,"prop:prep":1,"prop:pin_line":-1,"prop:retract":-1,"carriage:joined":-1,"carriage:stow":1,
	"clamps:close":1,"clamps:open":-1,"toe:close":1,"toe:open":-1}
func manual_control_entries(objective: Dictionary) -> Array[Dictionary]:
	var id := _command_control(objective)
	var result: Array[Dictionary] = []
	if id.is_empty() or not kit_error(id,int(COMMAND_DIRECTION.get(str(objective.get("command","")),0))).is_empty():return result
	var entry: Dictionary = kit.entry_for(id)
	if not entry.is_empty():result.append(entry)
	return result

# ------------------------------------------------------------------ controls
func controls() -> Array[Dictionary]:return kit.controls()

## Automation (stage setup, supplied progress) jogs exactly as a hand control does, at full speed.
func set_jog(action: String) -> void:
	if action==jog:return
	jog = action;jog_done = false;blocked_reason = "";blocked_by = "";motion_obstruction = {};jog_rate = 1.0
	if not jog.is_empty():carriage_goal = -1.0
	_sync_moving()
	refresh_ghost()

func _sync_moving() -> void:
	moving = not jog.is_empty() or fold!=_fold_goal() or (carriage_goal>=0 and absf(carriage_goal-carriage)>EPS)

# ------------------------------------------------------------------ hand controls (rig_controls.gd)
## The interlock for one handle's direction (+1 roll over / prop up / carriage
## toward STOW / clamp closing); 0: refused only if every way is.
func kit_error(id: String, direction: int) -> String:
	if direction==0:
		var reasons: Array = []
		for d in ([1,-1] if KIT[id].size()==2 else [1 if not _kit_closed(id) else -1]):
			var reason := kit_error(id,d)
			if reason.is_empty():return ""
			if not kit_at_end(id,d):reasons.push_front(reason)
			else:reasons.append(reason)
		return reasons[0]
	# The toe carriage wheel and both clamps roll with the frame: on its side
	# they ride on top, out of reach.
	if id in ["carriage","toe","clamps"] and roll_stop()!="0":return _first("Roll the foot upright first.","roll-")
	if KIT[id].size()==1:
		# A toggle only goes the other way from where it rests.
		if (direction>0)==_kit_closed(id):return ""
		return game.equipment.control_error(self,KIT[id][0])
	var action: String = KIT[id][0] if direction>0 else KIT[id][1]
	# Its own motion never refuses it (the kit owns no moving flag).
	return game.equipment.control_error(self,action)

func kit_at_end(id: String, direction: int) -> bool:
	match id:
		"roll":return roll_stop()==("90" if direction>0 else "0")
		"prop":return prop_stop()==("prep" if direction>0 else "retracted")
		"carriage":return carriage>=float(spec.carriage.offsets.stow)-EPS if direction>0 else carriage<=EPS
	return false

func _kit_closed(id: String) -> bool:return rear_clamps_closed if id=="clamps" else toe_clamp_closed

func kit_rate(id: String, rate: float) -> void:
	var actions: Array = KIT[id]
	if is_zero_approx(rate):
		if jog in actions:set_jog("")
		return
	var action: String = actions[0] if rate>0 else actions[1]
	if jog!=action:set_jog(action)
	jog_rate = absf(rate)

func kit_status(id: String) -> String:return "stop" if jog in KIT[id] and jog_done and blocked_reason.is_empty() else ""

func kit_value(id: String) -> float:
	match id:
		"roll":return roll_deg
		"prop":return prop_y
		"carriage":return carriage
		"clamps":return 1.0 if rear_clamps_closed else 0.0
		"toe":return 1.0 if toe_clamp_closed else 0.0
	return 0.0

## The handwheel's position: the carriage chases it through its guarded sweep.
func kit_goal(id: String, value: float) -> void:
	if id!="carriage" or not jog.is_empty():return
	carriage_goal = clampf(value,0.0,float(spec.carriage.offsets.stow))
	if is_equal_approx(carriage_goal,carriage) and blocked_by=="carriage":blocked_reason = "";blocked_by = ""
	_sync_moving()

func kit_set(id: String, closed: bool) -> String:
	if closed==_kit_closed(id):return ""
	var error: String = game.equipment.hold_error(self,KIT[id][0])
	return error if not error.is_empty() else request(KIT[id][0])

## The jaws close with their handles (0 open .. 1 closed): the kit poses them
## every tick, following the throw in hand and the state at rest.
func kit_pose(id: String, shut: float) -> void:
	for jaw in (rear_jaws if id=="clamps" else toe_jaws if id=="toe" else []):jaw.node.position = jaw.closed+jaw.out*(1.0-shut)

func kit_lamp(id: String) -> int:
	if not blocked_reason.is_empty() and blocked_by==id:return -1
	match id:
		"clamps","toe":return 1 if _kit_closed(id) else 0
		"roll":return 1 if roll_stop()!="between" and not jog in KIT.roll else 0
		"prop":return 1 if prop_stop()!="between" and not jog in KIT.prop else 0
		"carriage":return 1 if carriage_stop()!="between" and not moving else 0
	return 0

func jog_settled() -> bool:return not jog.is_empty() and jog_done and blocked_reason.is_empty()

## The refusal for a control that waits on another of the cradle's: `reason`,
## which names that one, or, while that one can't move either, what it waits for
## itself, so the player hears the one thing to do now (playtest 2026-12-24: the
## roll ring sent them to the core prop, which sent them to the ankle pins).
func _first(reason: String, action: String) -> String:
	if action in _asking:return reason
	_asking.append(action)
	var error := action_error(action)
	_asking.erase(action)
	return reason if error.is_empty() else error
var _asking: Array[String] = []

func _raise_prop() -> String:
	return "Raise the core prop to PREP." if prop_stop()=="prep" else _first("Raise the core prop to PREP.","prop+")

## An armour slot's gate asks for the rear clamps: the same rule holds for it.
func gate_refusal(reason: String) -> String:
	if not rear_clamps_closed or not foot_on_jig():return reason
	return _first("Open the rear clamps first.","clamps")

## The control each of these refusals sends the player to.
const REFUSAL_CONTROLS = {"Retract the core prop first.":"prop","Raise the core prop to PREP.":"prop",
	"Roll the foot upright first.":"roll","Roll the foot upright.":"roll","Roll the foot onto its side.":"roll",
	"Close the rear clamps first.":"clamps","Open the rear clamps first.":"clamps","Close the toe clamp first.":"toe","Open the toe clamp first.":"toe",
	"Bring the carriage to a stop.":"carriage","Bring the carriage to the forefoot.":"carriage"}
func refusal_controls(reason: String) -> Array[Dictionary]:
	var result: Array[Dictionary] = []
	if REFUSAL_CONTROLS.has(reason) and kit != null:
		var entry: Dictionary = kit.entry_for(REFUSAL_CONTROLS[reason])
		if not entry.is_empty():result.append(entry)
	return result

func action_error(action: String) -> String:
	if game.paused:return "Resume first."
	if action.begins_with("kit:") and KIT.has(action.trim_prefix("kit:")):return kit_error(action.trim_prefix("kit:"),0)
	if not (action in HOLDS or action in TAPS):return "Unknown foot cradle control."
	match action:
		"clamps":
			if rear_clamps_closed:
				if not foot_on_jig():return ""
				if _rear_rails() and not sole_at_handover():return _carrier()._first("Raise the foot rig first.","lift+")
				if toe_clamp_closed and forefoot_joined():return _first("Open the toe clamp first.","toe")
				if not roll_stop()=="0":return _first("Roll the foot upright first.","roll-")
				return ""
			if not foot_on_jig():return "The foot is on the sole support. Use the foot rig."
			if not sole_parked():return _carrier()._first("Lower the foot rig first.","lift-")
			if roll_stop()!="0":return _first("Roll the foot upright first.","roll-")
			if not _all_filled(FOOT,["FA-100__001","FA-100__002"]):return "Lay both rear rails first."
			return ""
		"toe":
			if toe_clamp_closed:
				if forefoot_on_carriage():return "Join the forefoot first."
				if forefoot_joined() and not _drives_pinned("toe_drive"):return "Pin the forefoot actuator first."
				return ""
			if not foot_on_jig():return "The foot is on the sole support. Use the foot rig."
			if carriage_stop() not in ["build","joined"]:return "Bring the carriage to the forefoot."
			return ""
	if not foot_on_jig() and not action.begins_with("carriage"):return "The foot is on the sole support. Use the foot rig."
	if action.begins_with("roll"):
		if prop_stop()!="retracted":return _first("Retract the core prop first.","prop-")
		if carriage_stop()=="between":return "Bring the carriage to a stop."
		if not sole_parked():return _carrier()._first("Lower the foot rig first.","lift-")
		if _rear_rails() and not rear_clamps_closed:return _first("Close the rear clamps first.","clamps")
		if (forefoot_on_carriage() or (forefoot_joined() and not _forefoot_held())) and not toe_clamp_closed:return _first("Close the toe clamp first.","toe")
		if action=="roll+" and roll_stop()=="90":return "The foot is on its side; roll it back upright."
		if action=="roll-" and roll_stop()=="0":return "The foot is upright; roll it onto its side."
		return ""
	if action.begins_with("prop"):
		if roll_stop()!="0":return _first("Roll the foot upright first.","roll-")
		var stop := prop_stop()
		if action=="prop+":
			if stop=="prep":return "The prop is at PREP; lower it instead."
			if not sole_parked():return _carrier()._first("Lower the foot rig first.","lift-")
			if _filled(FOOT,"FA-300__001"):return "Remove the sole carrier to raise the prop."
			if ring_seated() and stop=="pin_line":return "The ring is pinned; retract the prop."
			return ""
		if stop=="retracted":return "The prop is retracted; raise it instead."
		if ring_on_prop() and prop_y>float(spec.prop.stops.pin_line)+EPS:
			if not game.model.milestone(RING,"prepared"):return "Fit both ring bushings first."
			var error: String = game.model.placement_error(FOOT,RING,RING,"foot_prop")
			if not error.is_empty():return error
		if prop_y<=float(spec.prop.stops.pin_line)+EPS:
			if ring_on_prop():return "Seat the ring first."
			if ring_seated() and not (_drives_pinned("pitch") and _drives_pinned("roll_drive")):return "Pin both ankle drives first."
		return ""
	# Toe carriage
	if roll_stop()!="0":return _first("Roll the foot upright first.","roll-")
	if action=="carriage-":
		if carriage<=EPS:return "The carriage is at JOINED; turn it out toward STOW."
		if forefoot_on_carriage() and carriage<=float(spec.carriage.offsets.build)+EPS:
			if not toe_clamp_closed:return _first("Close the toe clamp first.","toe")
			if not game.model.milestone(FOREFOOT,"joinable"):return "Fit the forefoot bushings first."
			var join_error: String = game.model.placement_error(FOOT,FOREFOOT,FOREFOOT,"foot_carriage")
			if not join_error.is_empty():return join_error
		return ""
	if carriage>=float(spec.carriage.offsets.stow)-EPS:return "The carriage is stowed; turn it in toward JOINED."
	if forefoot_joined() and toe_clamp_closed:return _first("Open the toe clamp first.","toe")
	return ""

func request(action: String) -> String:
	var error := action_error(action)
	if not error.is_empty():return error
	if action in HOLDS:
		# Programmatic requests jog to the next stop, as one full press.
		set_jog(action);return ""
	match action:
		"clamps":
			rear_clamps_closed = not rear_clamps_closed
			if not rear_clamps_closed and foot_on_jig() and _rear_rails():
				var transfer: String = _carrier().take_from("foot_jig")
				if not transfer.is_empty():rear_clamps_closed = true;return transfer
				_sync_moving()
		"toe":toe_clamp_closed = not toe_clamp_closed
	_pose();changed.emit()
	return ""

func _jog_plan(action: String) -> Array:
	match action:
		"roll+":return ["roll_deg",90.0,float(spec.roll_speed)]
		"roll-":return ["roll_deg",0.0,float(spec.roll_speed)]
		"prop+","prop-":
			var stops: Array = spec.prop.stops.values().map(func(v):return float(v));stops.sort()
			# The pin line is a stop only with a ring to seat or a seated ring above:
			# no pointless stop on the way to PREP or back down empty.
			var pin: float = float(spec.prop.stops.pin_line)
			if not (ring_on_prop() if action=="prop-" else ring_seated()) and not is_equal_approx(prop_y,pin):stops.erase(pin)
			return ["prop_y",_next_stop(prop_y,stops,action.ends_with("+")),float(spec.prop.speed)]
		"carriage+","carriage-":
			var stops: Array = spec.carriage.offsets.values().map(func(v):return float(v));stops.sort()
			# Out toward STOW the carriage runs straight there, as its wheel does.
			if action=="carriage+":return ["carriage",float(spec.carriage.offsets.stow),float(spec.carriage.speed)]
			return ["carriage",_next_stop(carriage,stops,action.ends_with("+")),float(spec.carriage.speed)]
	return []

func _next_stop(value: float, stops: Array, up: bool) -> float:
	if up:
		for stop in stops:
			if stop>value+EPS:return stop
		return stops.back()
	for k in range(stops.size()-1,-1,-1):
		if stops[k]<value-EPS:return stops[k]
	return stops.front()

func physics(delta: float) -> void:
	if game.paused:return
	# Opened over the raised sole support, the empty beams fold down into the rig base.
	var folded: float = _fold_goal()
	if fold != folded:
		fold = move_toward(fold,folded,delta*.5)
		_sync_moving()
		_pose();changed.emit()
	if jog.is_empty():
		if carriage_goal>=0:_wheel_tick(delta)
		return
	if jog_done:return
	motion_obstruction = {}
	# Within EPS of its stop (a slow hand's last step) it arrives there: the
	# stop's own interlock ("The prop is retracted.") never strands it short.
	var landing := _jog_plan(jog)
	if not landing.is_empty() and absf(float(get(landing[0]))-float(landing[1]))<=EPS and float(get(landing[0]))!=float(landing[1]):
		set(landing[0],landing[1]);jog_done = true;blocked_reason = ""
		_arrived(landing[0]);_pose();changed.emit();return
	blocked_reason = action_error(jog);blocked_by = _mechanism(jog)
	if not blocked_reason.is_empty():refresh_ghost();return
	var plan := _jog_plan(jog)
	if plan.is_empty():jog_done = true;return
	var current: float = get(plan[0])
	var next: float = move_toward(current,plan[1],plan[2]*jog_rate*delta)
	# Every jog sweeps its real moving shapes a short way ahead: people, loose
	# parts, builds and structure pause it; it resumes once they are cleared.
	var ahead: float = move_toward(current,plan[1],maxf(absf(next-current),_lookahead(plan[0])))
	var hit: Dictionary = motion_error(plan[0],current,ahead)
	if not hit.is_empty():blocked_reason = str(hit.error);refresh_ghost();return
	set(plan[0],next)
	if is_equal_approx(next,plan[1]):
		set(plan[0],plan[1]);jog_done = true
		_arrived(plan[0])
	_pose();changed.emit()

func _mechanism(action: String) -> String:
	for id in KIT:
		if action in KIT[id]:return id
	return ""

## The toe carriage follows its handwheel: at most WHEEL_SPEED, through the
## same guarded sweep and interlocks as the jog; reaching JOINED seats the forefoot.
func _wheel_tick(delta: float) -> void:
	var direction := signf(carriage_goal-carriage)
	if is_zero_approx(direction) or absf(carriage_goal-carriage)<=EPS:
		carriage = carriage_goal if absf(carriage_goal-carriage)<=EPS and carriage_goal in [0.0,float(spec.carriage.offsets.stow)] else carriage
		_sync_moving();return
	motion_obstruction = {}
	blocked_reason = action_error("carriage+" if direction>0 else "carriage-");blocked_by = "carriage"
	if not blocked_reason.is_empty():_sync_moving();refresh_ghost();return
	var next: float = move_toward(carriage,carriage_goal,WHEEL_SPEED*delta)
	var ahead: float = move_toward(carriage,carriage_goal,maxf(absf(next-carriage),_lookahead("carriage")))
	var hit: Dictionary = motion_error("carriage",carriage,ahead)
	if not hit.is_empty():blocked_reason = str(hit.error);refresh_ghost();return
	blocked_by = ""
	var was := carriage_stop()
	carriage = next
	if carriage_stop()=="joined" and was!="joined":_arrived("carriage")
	_sync_moving()
	_pose();changed.emit()

## Look-ahead per unit: roll in degrees (about 1.9 m to the foot's far edge), stops in metres.
func _lookahead(field: String) -> float:
	return EquipmentMotion.LOOKAHEAD*(180.0/PI/1.9 if field=="roll_deg" else 1.0)

## The jig's own solids, the foot and its rig subassemblies and the sole-support
## pit touch by design; everything else is an obstacle.
func _sweep_exclusions() -> Array[RID]:
	var ignored: Array[RID] = hardware.duplicate()
	for id in [FOOT,RING,FOREFOOT]:
		if is_instance_valid(game.runtime.node(id)):Sweep.collect_rids(game.runtime.node(id),ignored)
	var carrier = _carrier()
	if carrier!=null:ignored.append_array(carrier.pit_rids())
	return ignored

## Moving shapes for one jog field, in the frame `_frame(field,current)`.
func _moving_shapes(field: String, current: float) -> Array[Dictionary]:
	var shapes: Array[Dictionary] = []
	var inverse: Transform3D = _frame(field,current,current).affine_inverse()
	var nodes: Array = []
	match field:
		"roll_deg":
			nodes.append(beams)
			if foot_on_jig():nodes.append(game.runtime.node(FOOT))
			if forefoot_on_carriage():nodes.append(game.runtime.node(FOREFOOT))
		"prop_y":
			for pad in spec.prop.pads:
				var box := BoxShape3D.new();box.size = AssemblyRuntime.vec(pad.size)
				shapes.append({"shape":box,"transform":inverse*prop_node.global_transform*Transform3D(Basis.IDENTITY,AssemblyRuntime.vec(pad.center))})
			if ring_on_prop():nodes.append(game.runtime.node(RING))
		"carriage":
			nodes.append(carriage_node)
			if forefoot_on_carriage():nodes.append(game.runtime.node(FOREFOOT))
	for node in nodes:
		if is_instance_valid(node):Sweep.collect_shapes(node,inverse,shapes)
	return shapes

## Where the moving group sits when `field` is `value` (relative to `current`).
func _frame(field: String, current: float, value: float) -> Transform3D:
	match field:
		"roll_deg":return roll_transform(value)
		"prop_y":return Transform3D(Basis.IDENTITY,Vector3(0,value-current,0))
		"carriage":return Transform3D(Basis.IDENTITY,roll_transform().basis*Vector3(0,0,-(value-current)))
	return Transform3D.IDENTITY

func motion_error(field: String, current: float, to: float) -> Dictionary:
	motion_obstruction = {}
	if is_equal_approx(current,to):return {}
	var shapes := _moving_shapes(field,current)
	if shapes.is_empty():return {}
	var radius: float = 1.9 if field=="roll_deg" else 0.0
	var samples: int = Sweep.steps(_frame(field,current,current),_frame(field,current,to),radius,.025)
	var pose_at := func(weight: float) -> Transform3D:return _frame(field,current,lerpf(current,to,weight))
	return EquipmentMotion.sweep(self,[{"shapes":shapes,"margin":.001}],samples,pose_at,_sweep_exclusions())

## Arrival at the pin line or JOINED seats the held subassembly exactly once.
func _arrived(field: String) -> void:
	if field=="prop_y" and ring_on_prop() and prop_stop()=="pin_line":_seat(RING,"foot_prop")
	elif field=="carriage" and forefoot_on_carriage() and carriage_stop()=="joined":_seat(FOREFOOT,"foot_carriage")

func _seat(child: String, support: String) -> void:
	var result: Dictionary = game.model.install_supported(FOOT,child,child,support)
	if not result.ok:blocked_reason = str(result.error);return
	game.runtime.mount(FOOT,child,child)
	game.refresh_assembly_collision(FOOT)

# ------------------------------------------------------------------ model and pose
## A build set on a rig station is held by the rig at once.
func _model_changed() -> void:
	for pair in [[RING,"foot_prop"],[FOREFOOT,"foot_carriage"]]:
		if _location(pair[0])=="station:"+pair[1]:game.model.station_to_support(pair[0],pair[1],pair[1])
	if is_instance_valid(ghost):ghost.invalidate()
	refresh_ghost()

func _fold_goal() -> float:return 0.0 if rear_clamps_closed or foot_on_jig() else 1.0

func _pose() -> void:
	roll_pivot.transform = Transform3D(Basis(Vector3.BACK,-deg_to_rad(roll_deg)),roll_pivot.position)
	var c: Dictionary = spec.carriage
	carriage_node.position = Vector3(0,0,float(c.z_joined)-carriage-float(spec.head.center[2]))
	# Opened over the raised sole support, the beams fold down into the rig base.
	beams.position = Vector3(0,-2.5*fold,0)
	prop_node.position = Vector3(axis.x,prop_y,float(spec.prop.z))
	prop_station.global_transform = ring_pose()
	carriage_station.global_transform = forefoot_pose()
	if foot_on_jig():_place(FOOT,foot_pose(),null)
	if ring_on_prop():_place(RING,ring_pose(),prop_station)
	if forefoot_on_carriage():_place(FOREFOOT,forefoot_pose(),carriage_station)
	# Moving rig solids update the physics server now, not at the next idle flush.
	for body in solids:
		body.force_update_transform()
		PhysicsServer3D.body_set_state(body.get_rid(),PhysicsServer3D.BODY_STATE_TRANSFORM,body.global_transform)
	for id in ["clamps","toe"]:kit_pose(id,kit.param(id) if kit!=null else kit_value(id))
	# One turn of the screw per turn of the wheel: its thread stays in the nut.
	if lead_screw!=null:lead_screw.rotation.z = TAU*carriage/WHEEL_UNITS
	# The shaft turns with the chain's wheel.
	if prop_shaft!=null:prop_shaft.rotation.y = kit.OWN.chain.turned(prop_y*float(kit.specs.prop.per_unit))
	refresh_ghost()

func _place(id: String, pose: Transform3D, station: Node3D) -> void:
	var body: Node3D = game.runtime.node(id)
	if not is_instance_valid(body):return
	if station!=null and body.get_parent()!=station:body.reparent(station)
	body.global_transform = pose
	for member in game.runtime.descendants(id):
		var node: CollisionObject3D = game.runtime.node(member)
		if node is RigidBody3D:node.freeze_mode = RigidBody3D.FREEZE_MODE_STATIC;node.freeze = true
		if node is AnimatableBody3D:PhysicsServer3D.body_set_mode(node.get_rid(),PhysicsServer3D.BODY_MODE_STATIC)
		node.force_update_transform();PhysicsServer3D.body_set_state(node.get_rid(),PhysicsServer3D.BODY_STATE_TRANSFORM,node.global_transform)

## Underside work needs the jig rolled; everything else on the jig is done upright;
## ring bushings are pressed at PREP.
func placement_error(owner: String, sid: String) -> String:
	if not foot_on_jig() or owner not in [FOOT,RING,FOREFOOT]:return ""
	if owner==RING:return "" if prop_stop()=="prep" or not ring_on_prop() else _raise_prop()
	var underside: bool = placement_rules.has(owner+"/"+sid)
	if underside and roll_stop()!="90":return _first("Roll the foot onto its side.","roll+")
	if not underside and roll_stop()!="0":return _first("Roll the foot upright.","roll-")
	return ""

func busy_reason(subject: String) -> String:
	if subject in ["foot_transfer","crane",FOOT] and moving:return "Wait for the foot cradle to stop."
	return ""

## The ring and forefoot, once joined, stay joined: no player action undoes
## them, so Z there does nothing and says nothing (user rule, 2026-12-23: a
## line with nothing for the player to do is dropped).
func undo(owner: String) -> Dictionary:
	if owner==FOOT and not game.model.assemblies[FOOT].history.is_empty():
		var sid: String = game.model.assemblies[FOOT].history.back().slot
		if sid in [RING,FOREFOOT]:return {"handled":true,"error":""}
	return {"handled":false,"error":""}

# ------------------------------------------------------------------ crane station role
## The cradle lands on the upright jig with nothing moving.
func receiving_error(_uid: String = "", _destination: String = "") -> String:
	if not foot_on_jig():return "The foot is on the sole support. Use the foot rig."
	if moving:return "Wait for the foot cradle to stop."
	if roll_stop()!="0":return _first("Roll the foot upright first.","roll-")
	if prop_stop()!="retracted":return _first("Retract the core prop first.","prop-")
	return ""
func seat_holds(_uid: String = "") -> bool:return true
func validate_crane(_crane_state: Dictionary, _model: AssemblyModel, state: Dictionary = {}) -> Array[String]:
	var data: Dictionary = capture() if state.is_empty() else state
	if not is_zero_approx(float(data.roll_deg)):return ["Attached crane requires the foot cradle upright."]
	return []

# ------------------------------------------------------------------ manual target
func manual_target(_objective: Dictionary) -> Variant:
	return preload("res://scripts/manual_cue_marker.gd").bounds_of(ghost) if is_instance_valid(ghost) and ghost.visible else null

func objective_target() -> Array:
	var guide = game.get("manual_control_guidance")
	if guide==null or guide.get("machine")!=self:return []
	match str(guide.objective.get("command",guide.objective.get("via",{}).get("command",""))):
		"roll:90":return [FOOT,foot_pose(90.0),roll_stop()=="90"] if foot_on_jig() else []
		"roll:0":return [FOOT,foot_pose(0.0),roll_stop()=="0"] if foot_on_jig() else []
		"prop:pin_line":return [RING,ring_pose(float(spec.prop.stops.pin_line)),prop_stop()=="pin_line"] if ring_on_prop() else []
		"carriage:joined":return [FOREFOOT,forefoot_pose(0.0),carriage_stop()=="joined"] if forefoot_on_carriage() else []
		# Rig-only moves ghost the machine part at its stop.
		"prop:prep":return [prop_node,_prop_pose(float(spec.prop.stops.prep)),prop_stop()=="prep"]
		"prop:retract":return [prop_node,_prop_pose(float(spec.prop.stops.retracted)),prop_stop()=="retracted"]
		"carriage:stow":return [carriage_node,_carriage_pose(float(spec.carriage.offsets.stow)),carriage_stop()=="stow"]
	return []

func _prop_pose(height: float) -> Transform3D:return global_transform*Transform3D(Basis.IDENTITY,Vector3(axis.x,height,float(spec.prop.z)))
func _carriage_pose(offset: float) -> Transform3D:
	return carriage_node.global_transform*Transform3D(Basis.IDENTITY,Vector3(0,0,carriage-offset))

func refresh_ghost() -> void:
	if not is_instance_valid(ghost):return
	var target: Array = objective_target()
	if target.is_empty():ghost.clear();return
	if target[0] is Node3D:ghost.show_node(target[0],"rig:"+str(target[0].name),target[1])
	elif not is_instance_valid(game.runtime.node(target[0])):ghost.clear();return
	else:ghost.show_target(target[0],target[1])
	RigTarget.show_ready(ghost.material,target[2])

func status_text() -> String:
	return "FOOT CRADLE / "+blocked_reason if not blocked_reason.is_empty() else ""

# ------------------------------------------------------------------ save
func capture() -> Dictionary:
	return {"version":SAVE_SHAPE,"rear_clamps_closed":rear_clamps_closed,"toe_clamp_closed":toe_clamp_closed,"roll_deg":roll_deg,"prop_y":prop_y,"carriage":carriage}

func validate(data: Variant, candidate: AssemblyModel = null, _world: Dictionary = {}) -> Array[String]:
	if not Codec.same_keys(data,capture().keys()) or not Codec.number(data.version) or data.version!=SAVE_SHAPE:return ["Invalid foot cradle state."]
	if not data.rear_clamps_closed is bool or not data.toe_clamp_closed is bool:return ["Invalid foot cradle switches."]
	if not Codec.number(data.roll_deg,90) or data.roll_deg<0:return ["Invalid foot cradle roll."]
	if not Codec.number(data.prop_y,3) or not Codec.number(data.carriage,2):return ["Invalid foot cradle stops."]
	# Saves are at rest: every jog stops at a stop.
	var model: AssemblyModel = game.model if candidate==null else candidate
	if model.assemblies[RING].location=="support:foot_prop" and _stop_name(data.prop_y,spec.prop.stops,EPS)=="retracted":return ["The prop holds the ring."]
	return []

func apply(data: Dictionary) -> void:
	rear_clamps_closed = data.rear_clamps_closed;toe_clamp_closed = data.toe_clamp_closed
	roll_deg = data.roll_deg;prop_y = data.prop_y;carriage = data.carriage
	jog = "";jog_done = false;moving = false;blocked_reason = "";blocked_by = "";jog_rate = 1.0;carriage_goal = -1.0
	fold = _fold_goal()
	_pose()
