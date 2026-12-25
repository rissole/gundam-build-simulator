extends CraneParticipant
## The Foot cradle: the foot rig's build fixture (FA-02 frame-up foot,
## design/legs/foot-and-ankle/build-design.md). A roll head beyond the toe
## carries two clamp beams with the rear jaws and a toe carriage; a core prop
## rises through the frame centre. The clamp beams hang from a hinge on the
## head's yoke, held down against two spring struts by the rear clamps'
## linkage: opening the rear clamps over the raised sole support lets them go,
## and they rise on end by themselves (drawbridge), clear of the foot on the
## foot rig. Their dampers draw them back down once the last foot is on its leg. One hand
## control per mechanism, beside it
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
const Names = preload("res://scripts/player_names.gd")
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
## The clamp beams' swing, as the user saw it in the controls mock-up (round
## three, 2026-12-24): `beat` seconds after the rear clamps let them go they
## rise for `swing` seconds, easing away from the latch and onto the up stop;
## they draw back down the same way. After a hold they take `gain` seconds to
## get back up to speed.
const BEAMS = {"beat":.55,"swing":4.0,"gain":.4}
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
## The clamp beams' tip about their hinge, degrees: 0 down (latched, working),
## 90 up on end. Never saved: where they belong follows from the rear clamps
## and the feet (beams_goal), and a load stands them there.
var beams_deg := 0.0
## How far through their swing they are (0 down .. 1 up; beams_deg eases
## along it), the seconds they have waited at a stop for the beat, and the
## share of full speed they have got up to since they last stood still.
var beams_run := 0.0
var beams_wait := 0.0
var beams_gain := 1.0
## What holds them short of where they belong: one thing to do, naming the
## obstacle; "" while they are free.
var beams_held := ""
var _loaded := false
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
## The two spring struts that throw the beams up, as the look built them
## ({aim, rod, coil, horn, seat, free}): the body pivots on the beam's tail,
## the rod's eye stays on the yoke's horn pin, the coil fills what is between.
var struts: Array[Dictionary] = []

func save_version() -> int:return SAVE_SHAPE

func setup(workshop: Node3D, scene_layout: Node3D) -> void:
	game = workshop;layout = scene_layout;equipment_id = "foot_jig";spec = Layout.layout().foot_jig
	home = Layout.authored_pose(spec.home);axis = AssemblyRuntime.vec(spec.axis)
	prop_y = float(spec.prop.stops.retracted);carriage = float(spec.carriage.offsets.build)
	for rule in ["underside","armour"]:
		for key in game.config.get("foot_placement",{}).get(rule,[]):placement_rules[key] = rule
	_build()
	ghost = RigTarget.new(game.runtime);game.add_child(ghost)
	game.model.changed.connect(_model_changed)
	_stand_beams()
	_loaded = true

# ------------------------------------------------------------------ geometry
## The mechanism's frames and solids. The cradle's collision is these shapes
## only (the roll head with its slewing ring, head plate, gearbox and motor;
## the yoke's hinge tube and two horns; both clamp beams, their cross member
## and the toe carriage bar, which tip with the beams) plus the kit table's in
## the blockout; foot_cradle_look.gd draws everything.
func _build() -> void:
	var head: Dictionary = spec.head
	_solid(self,"FootJigRollHead",AssemblyRuntime.vec(head.center),AssemblyRuntime.vec(head.size))
	# The ring's casting with the head plate behind it, and its drive on top
	# (the look's measures: foot_cradle_look.gd, the slewing ring fitting).
	var face: float = float(head.center[2])+float(head.size[2])/2
	var ring: Dictionary = spec.ring
	_solid(self,"FootJigHeadPlate",Vector3(axis.x,axis.y+.01,face+.063),Vector3(1.0,1.08,.126))
	_solid(self,"FootJigRing",Vector3(axis.x,axis.y,face+float(ring.depth)/2),Vector3(float(ring.radius),float(ring.depth),0),true)
	var drive: Array = ring.drive
	_solid(self,"FootJigRingDrive",Vector3(axis.x,(float(drive[1])+float(drive[2]))/2,face+(float(drive[3])+float(drive[4]))/2),
		Vector3(2*float(drive[0]),float(drive[2])-float(drive[1]),float(drive[4])-float(drive[3])))
	roll_pivot = Node3D.new();roll_pivot.name = "FootJigRoll";add_child(roll_pivot)
	roll_pivot.position = Vector3(axis.x,axis.y,float(head.center[2]))
	# The yoke's horns stand outside the beams and roll with them.
	for side in [-1,1]:
		var horn: Array = spec.beams.horn
		var x: float = float(spec.beams.ram_x[0 if side<0 else 1])
		_solid(roll_pivot,"ClampBeamHorn",Vector3(side*(x+.0075),(float(horn[0])+float(horn[1]))/2-axis.y,(float(horn[2])+float(horn[3]))/2-float(head.center[2])),
			Vector3(.135,float(horn[1])-float(horn[0]),float(horn[3])-float(horn[2])))
	var b: Dictionary = spec.beams
	var west: float = b.ram_x[0];var east: float = b.ram_x[1]
	_solid(roll_pivot,"ClampBeamHinge",hinge()+Vector3((east-west)/2,0,0),Vector3(west+east+.15,.09,.09))
	beams = Node3D.new();beams.name = "ClampBeams";roll_pivot.add_child(beams)
	# The cross member hangs under the hinge tube, 34 mm toward the roll head.
	_solid(beams,"ClampBeamCross",Vector3(0,float(b.y),hinge().z-.034),Vector3(2*float(b.x)+float(b.size[0]),.20,.12))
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

## A box, or with `round` a disc facing the heel (`size`: radius, depth).
func _solid(parent: Node3D, id: String, at: Vector3, size: Vector3, round: bool = false) -> void:
	var body := StaticBody3D.new();parent.add_child(body);body.name = id+"Collision";body.position = at
	var shape := CollisionShape3D.new();body.add_child(shape)
	if round:
		shape.shape = CylinderShape3D.new();shape.shape.radius = size.x;shape.shape.height = size.y
		shape.rotation.x = PI/2
	else:
		shape.shape = BoxShape3D.new();shape.shape.size = size
	# Refusals name what a carried part or a machine hits (player_names.gd).
	body.set_meta("player_name",{"ClampBeam":"clamp beam","ClampBeamCross":"clamp beam","ToeCarriageBar":"toe carriage"}.get(id,"Foot cradle"))
	hardware.append(body.get_rid());solids.append(body)

## The beams' hinge line on the yoke, in the roll frame.
func hinge() -> Vector3:
	return Vector3(0,float(spec.beams.hinge[0])-axis.y,float(spec.beams.hinge[1])-float(spec.head.center[2]))
## The beam frame in the roll frame, tipped `degrees` up about the hinge.
func tip_transform(degrees: float = beams_deg) -> Transform3D:
	var turn := Basis(Vector3.RIGHT,-deg_to_rad(degrees))
	return Transform3D(turn,hinge()-turn*hinge())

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
## H5 stands 0.215 m off the west beam: its clamp body and plunger reach back
## toward the jaws and stay outside the foot (0.685 m at its ankle cradle),
## at rest and as the beams tip up past it.
func rear_toggle() -> Vector3:
	return Vector3(-1.01,-.05,(float(spec.rear_jaws.z[0])+float(spec.rear_jaws.z[1]))/2-float(spec.head.center[2]))

## The hand controls (rig design language A5, A9; foot design H1-H5), each on or
## beside what it moves. Stands are where a person works them; tests aim from there.
func _hand_controls() -> void:
	kit = RigControls.new();add_child(kit);kit.setup(game,self)
	var head: Dictionary = spec.head
	var face_z: float = float(head.center[2])-float(head.size[2])/2
	# H1 on the yoke, its pins toward the toe end. From off the head's east
	# side, clear of all that rolls, the near side of the ring comes down as
	# the foot goes over, with the foot behind it: far enough east and south
	# to see the east beam and the foot past the yoke's east horn (0.05 m).
	kit.add({"id":"roll","type":"ring","label":"Foot roll","mount":roll_pivot,"at":roll_hub(),"basis":Basis(Vector3.UP,PI),
		"radius":.1,"speed":float(spec.roll_speed),"range":[0.0,90.0],"detent":{"mount":self,"at":roll_detent()},"keep":foot_marks,
		"lamp":true,"stand":Vector3(axis.x+1.5,.05,face_z+.15)})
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
func beams_stop() -> String:return "down" if beams_deg<=EPS else ("up" if beams_deg>=90-EPS else "between")

func manual_state() -> Dictionary:
	return {"rear_clamps_closed":rear_clamps_closed,"toe_clamp_closed":toe_clamp_closed,"roll":roll_stop(),"prop":prop_stop(),"carriage":carriage_stop(),
		"ring_loaded":ring_on_prop() or ring_seated(),"forefoot_loaded":forefoot_on_carriage() or forefoot_joined(),"ring_seated":ring_seated(),"forefoot_joined":forefoot_joined()}

func manual_commands() -> Array:return MANUAL_COMMANDS
func manual_effect(objective: Dictionary) -> Dictionary:
	return {"carriage:load":{"forefoot_loaded":true},"clamps:close":{"rear_clamps_closed":true},"toe:close":{"toe_clamp_closed":true},
		"roll:90":{"roll":"90"},"roll:0":{"roll":"0"},"prop:prep":{"prop":"prep"},"prop:load":{"ring_loaded":true},"prop:pin_line":{"ring_seated":true},
		"prop:retract":{"prop":"retracted"},"carriage:joined":{"forefoot_joined":true},"toe:open":{"toe_clamp_closed":false},
		"carriage:stow":{"carriage":"stow"},"clamps:open":{"rear_clamps_closed":false}}.get(str(objective.get("command","")),{})
## What each control may change of manual_state(), for slot state gates.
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
	return {"carriage:load":"set the outer forefoot rail in the toe jaws","clamps:close":"close","toe:close":"close","roll:90":"pull the pins down","roll:0":"push the pins up",
		"prop:prep":"haul it up to PREP with S","prop:load":"set the ankle ring on the core prop","prop:pin_line":"run it down with W","prop:retract":"run it all the way down with W","carriage:joined":"turn it in",
		"toe:open":"open","carriage:stow":"turn it out to STOW","clamps:open":"open"}.get(action,"")
## The hand control a command uses (empty for placements).
func _command_control(objective: Dictionary) -> String:
	var command := str(objective.get("command",objective.get("via",{}).get("command","")))
	if command in ["carriage:load","prop:load"]:return ""
	return command.get_slice(":",0) if KIT.has(command.get_slice(":",0)) else ""
func manual_subject(objective: Dictionary) -> String:
	var id := _command_control(objective)
	return str(kit.specs[id].label) if not id.is_empty() and kit!=null else "Foot cradle"
## The two commands no handle performs: the player sets a build on the cradle.
const LOADS = {"carriage:load":{"build":FOREFOOT,"station":"foot_carriage"},"prop:load":{"build":RING,"station":"foot_prop"}}
func manual_load(objective: Dictionary) -> Dictionary:return LOADS.get(str(objective.get("command","")),{})
func manual_refusal(objective: Dictionary) -> String:
	var id := _command_control(objective)
	return super.manual_refusal(objective) if id.is_empty() else kit_error(id,int(COMMAND_DIRECTION.get(str(objective.get("command","")),0)))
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
	moving = not jog.is_empty() or (carriage_goal>=0 and absf(carriage_goal-carriage)>EPS) or absf(beams_deg-beams_goal())>EPS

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
	# The rear clamps let the beams go: held up, their lamp says so.
	if id=="clamps" and not beams_held.is_empty():return -1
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
	"Bring the carriage to a stop.":"carriage","Bring the carriage to the forefoot.":"carriage","Move the toe carriage to BUILD.":"carriage","Stow the toe carriage first.":"carriage"}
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
	var away := _beams_away(action)
	if not away.is_empty():return away
	match action:
		"clamps":
			if rear_clamps_closed:
				if not foot_on_jig():return ""
				if _rear_rails() and not sole_at_handover():return _carrier()._first("Raise the foot rig first.","lift+")
				if toe_clamp_closed and forefoot_joined():return _first("Open the toe clamp first.","toe")
				if not roll_stop()=="0":return _first("Roll the foot upright first.","roll-")
				# Let go, the beams spring up at once: the toe carriage rides them, stowed against the yoke.
				if _rear_rails() and carriage_stop()!="stow":return _first("Stow the toe carriage first.","carriage+")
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

## Off their DOWN stop the beams carry nothing and nothing on them works; the
## core prop stands on its own. While the foot waits between them on the sole
## support, the clamps and the roll still point at the foot rig. Held, the
## handle that let them go says what holds them.
func _beams_away(action: String) -> String:
	if action=="clamps" and not beams_held.is_empty():return beams_held
	if beams_stop()=="down" or action.begins_with("prop"):return ""
	if not action.begins_with("carriage") and not foot_on_jig() and foot_between_beams():return "The foot is on the sole support. Use the foot rig."
	return beams_error(false)

## Where the clamp beams belong, degrees: up on end from the moment the rear
## clamps let the foot go to the sole support, and down again once every foot
## is on its leg. Until the first hand-over they lie latched under the foot.
func beams_goal() -> float:
	return 90.0 if not rear_clamps_closed and not foot_on_jig() and not _feet_fitted() else 0.0

## Every foot that comes to the foot rig is on its leg: nothing more passes
## between the beams.
func _feet_fitted() -> bool:
	var carrier = _carrier()
	if carrier==null:return false
	for id: String in carrier.spec.assignments:
		if game.model.assemblies.has(id) and game.model.assemblies[id].parent!=str(carrier.spec.assignments[id]):return false
	return true

## Why the clamp beams are not up (`up`) or down where something needs them:
## what holds them, a wait while they swing, or the step they wait for. ""
## when they are there.
func beams_error(up: bool) -> String:
	if beams_stop()==("up" if up else "down"):return ""
	if not beams_held.is_empty():return beams_held
	if (beams_goal()>0.0)==up:return "Wait for the clamp beams to stop."
	if up:return _first("Open the rear clamps first.","clamps") if foot_on_jig() else "Wait for the clamp beams to stop."
	return "Take the foot to the leg rig first." if foot_between_beams() else "Fit both feet to their legs first."

## The crane is down over the cradle or the foot rig, or on its way down or
## back up there: its spreader hangs where the beams tip, so they wait for it
## to lift (a crane left down after it set the ankle cradle on the foot).
func _crane_error() -> String:
	var crane = game.equipment.get_equipment("service_crane")
	if crane==null or crane.station=="park" or str(crane.config.spec.get(crane.station+"_equipment","")) not in [equipment_id,"foot_carrier"]:return ""
	return "Raise the crane first." if not crane.raised or crane.motion in ["up","down"] else ""

## What the beams' sweep met, as one thing to do: they have no control to send
## back, so the obstacle is what moves.
func _beams_obstacle(hit: Dictionary) -> String:
	if str(hit.get("kind",""))=="player":return "Step away from the clamp beams."
	var named: String = Names.inline(Names.obstacle(game.model,hit.get("collider")))
	if named.is_empty() and str(hit.get("kind",""))=="structure":return "Clear the way for the clamp beams."
	return "Move the %s away from the clamp beams." % (named if not named.is_empty() else "part")

## The beams go where they belong by themselves, through the same guarded
## sweep as every jog: a person, a part or a machine in their way holds them
## where they are, with the one thing to do (the registry toasts it once, and
## whatever waits for the beams gives it as its refusal); they carry on once
## it is clear.
func _beams_tick(delta: float) -> void:
	_loaded = false
	var goal := beams_goal()
	if absf(beams_deg-goal)<=EPS:
		if beams_deg!=goal or not beams_held.is_empty() or beams_wait!=0.0:
			beams_deg = goal;beams_run = goal/90.0;beams_wait = 0.0;beams_gain = 1.0;beams_held = ""
			_sync_moving();_pose();changed.emit()
		return
	var held := _crane_error()
	if held.is_empty():
		# The beat before they leave a stop.
		if beams_run in [0.0,1.0] and beams_wait<float(BEAMS.beat):
			beams_wait += delta
			if beams_wait<float(BEAMS.beat):
				if not beams_held.is_empty():beams_held = "";changed.emit()
				return
		beams_gain = minf(1.0,beams_gain+delta/float(BEAMS.gain))
		var run: float = move_toward(beams_run,goal/90.0,beams_gain*delta/float(BEAMS.swing))
		var next: float = 90.0*smoothstep(0.0,1.0,run)
		var ahead: float = move_toward(beams_deg,goal,maxf(absf(next-beams_deg),_lookahead("beams_deg")))
		var hit: Dictionary = motion_error("beams_deg",beams_deg,ahead)
		if hit.is_empty() and _handle_meets_player(ahead):hit = {"kind":"player"}
		if hit.is_empty():
			beams_run = run;beams_deg = goal if run==goal/90.0 else next;beams_held = ""
			if beams_deg==goal:beams_wait = 0.0
			_sync_moving();_pose();changed.emit();return
		held = _beams_obstacle(hit)
	beams_gain = 0.0
	if held!=beams_held:beams_held = held;_sync_moving();refresh_ghost();changed.emit()

## The foot stands where the beams come down: in the clamps, or on the foot
## rig short of the leg rig (it leaves the beams' arc on the drive there).
func foot_between_beams() -> bool:
	if foot_on_jig():return true
	var carrier = _carrier()
	return carrier!=null and carrier.carrying() and carrier.path<2-EPS

func request(action: String) -> String:
	var error := action_error(action)
	if not error.is_empty():return error
	if action in HOLDS:
		# Programmatic requests jog to the next stop, as one full press.
		set_jog(action);return ""
	match action:
		"clamps":
			rear_clamps_closed = not rear_clamps_closed
			# Nothing has moved yet: a save while the beams swing keeps the
			# handle where it now is (the registry saves a moving machine's last rest).
			game.equipment.record_rest(self)
			if not rear_clamps_closed and foot_on_jig() and _rear_rails():
				var transfer: String = _carrier().take_from("foot_jig")
				if not transfer.is_empty():
					rear_clamps_closed = true;game.equipment.record_rest(self);return transfer
		"toe":
			toe_clamp_closed = not toe_clamp_closed
			game.equipment.record_rest(self)
	_sync_moving();_pose();changed.emit()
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
	_beams_tick(delta)
	_jog_tick(delta)
	# The beams have no control of their own: what holds them is the cradle's
	# hold whenever no jog has one.
	if blocked_reason.is_empty() or blocked_by=="beams":
		blocked_reason = beams_held;blocked_by = "" if beams_held.is_empty() else "beams"

func _jog_tick(delta: float) -> void:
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

## The furthest a moving shape stands from its axis: the foot's far edge from
## the roll axis, the beams' tips from their hinge (0 for the straight slides).
func _reach(field: String) -> float:
	match field:
		"roll_deg":return 1.9
		"beams_deg":return float(spec.beams.z[1])-float(spec.beams.hinge[1])+.1
	return 0.0

## Look-ahead per unit: the turning motions in degrees at their reach, stops in metres.
func _lookahead(field: String) -> float:
	var reach := _reach(field)
	return EquipmentMotion.LOOKAHEAD*(180.0/PI/reach if reach>0 else 1.0)

## The wheel and both toggles ride the clamp beams and are worked with them
## down. Off that stop they refuse, so the geometry review sweeps them down.
func kit_sweepable(id: String) -> bool:
	return beams_stop()=="down" or not id in ["carriage","toe","clamps"]

## The jig's own solids, the foot and its rig subassemblies and the sole-support
## pit touch by design; everything else is an obstacle. The tipping beams
## carry nothing: for them the foot is an obstacle too.
func _sweep_exclusions(field: String) -> Array[RID]:
	var ignored: Array[RID] = hardware.duplicate()
	for id in ([] if field=="beams_deg" else [FOOT,RING,FOREFOOT]):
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
			nodes.append(roll_pivot)
			if foot_on_jig():nodes.append(game.runtime.node(FOOT))
			if forefoot_on_carriage():nodes.append(game.runtime.node(FOREFOOT))
		"beams_deg":nodes.append(beams)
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

## The handles on the beams have no solids of their own, and their drawn
## places lie close to the foot: tipped to `to` degrees, would the box round
## one stand in the player?
func _handle_meets_player(to: float) -> bool:
	if kit==null or not game.player.is_inside_tree():return false
	var carry: Transform3D = _frame("beams_deg",beams_deg,to)*_frame("beams_deg",beams_deg,beams_deg).affine_inverse()
	var space: PhysicsDirectSpaceState3D = game.player.get_world_3d().direct_space_state
	for id in ["carriage","toe","clamps"]:
		var box: Dictionary = _handle_box(id)
		if box.is_empty():continue
		var query := PhysicsShapeQueryParameters3D.new()
		query.shape = box.shape;query.transform = carry*box.transform
		query.collision_mask = game.player.collision_layer
		for hit in space.intersect_shape(query,4):
			if hit.collider==game.player:return true
	return false

## The box round handle `id`'s drawn meshes, in the world.
func _handle_box(id: String) -> Dictionary:
	if not kit.parts.has(id):return {}
	var root: Node3D = kit.parts[id].root
	var bounds := AABB();var any := false
	for mesh: MeshInstance3D in root.find_children("*","MeshInstance3D",true,false):
		if mesh.mesh==null or not mesh.is_visible_in_tree():continue
		var local: AABB = (root.global_transform.affine_inverse()*mesh.global_transform)*mesh.mesh.get_aabb()
		bounds = bounds.merge(local) if any else local
		any = true
	if not any:return {}
	var shape := BoxShape3D.new();shape.size = bounds.size.max(Vector3.ONE*.004)
	return {"shape":shape,"transform":root.global_transform*Transform3D(Basis.IDENTITY,bounds.get_center())}

## Where the moving group sits when `field` is `value` (relative to `current`).
func _frame(field: String, current: float, value: float) -> Transform3D:
	match field:
		"roll_deg":return roll_transform(value)
		"beams_deg":return roll_pivot.global_transform*tip_transform(value)
		"prop_y":return Transform3D(Basis.IDENTITY,Vector3(0,value-current,0))
		"carriage":return Transform3D(Basis.IDENTITY,roll_transform().basis*Vector3(0,0,-(value-current)))
	return Transform3D.IDENTITY

func motion_error(field: String, current: float, to: float) -> Dictionary:
	motion_obstruction = {}
	if is_equal_approx(current,to):return {}
	var shapes := _moving_shapes(field,current)
	if shapes.is_empty():return {}
	var radius: float = _reach(field)
	var samples: int = Sweep.steps(_frame(field,current,current),_frame(field,current,to),radius,.025)
	var pose_at := func(weight: float) -> Transform3D:return _frame(field,current,lerpf(current,to,weight))
	return EquipmentMotion.sweep(self,[{"shapes":shapes,"margin":.001}],samples,pose_at,_sweep_exclusions(field))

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
	# A load is all in place once the restored model reports: the beams stand
	# where they belong then, with the crane as it was saved.
	if _loaded:
		_loaded = false;_stand_beams()
	_sync_moving()
	refresh_ghost()

## The beams at rest where they belong, as a load or a stage start leaves
## them: nothing saves them, so a save made in mid swing loads with the swing
## done. (A player saved where they then stand is put back at the spawn, as
## with any machine: workshop_save.)
func _stand_beams() -> void:
	beams_deg = beams_goal()
	beams_run = beams_deg/90.0;beams_wait = 0.0;beams_gain = 1.0;beams_held = ""
	_sync_moving();_pose()

func _pose() -> void:
	roll_pivot.transform = Transform3D(Basis(Vector3.BACK,-deg_to_rad(roll_deg)),roll_pivot.position)
	var c: Dictionary = spec.carriage
	carriage_node.position = Vector3(0,0,float(c.z_joined)-carriage-float(spec.head.center[2]))
	beams.transform = tip_transform()
	# Each strut's body aims its rod at the horn pin and takes up the length;
	# its coil fills what is left between the two spring seats.
	for strut: Dictionary in struts:
		var aim: Node3D = strut.aim
		var reach: Vector3 = (aim.get_parent() as Node3D).transform.affine_inverse()*(beams.transform.affine_inverse()*(strut.horn as Vector3))
		aim.rotation.x = atan2(reach.y,-reach.z)
		(strut.rod as Node3D).position.z = -reach.length()
		(strut.coil as Node3D).scale.z = (reach.length()-float(strut.seat))/float(strut.free)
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
	# The armour goes on with the foot on its sole support and the beams up
	# out of the way; once the foot has left for the leg rig the beams are no
	# longer beside it.
	if owner==FOOT and placement_rules.get(owner+"/"+sid,"")=="armour":
		return beams_error(true) if not foot_on_jig() and foot_between_beams() else ""
	if not foot_on_jig() or owner not in [FOOT,RING,FOREFOOT]:return ""
	if owner==RING:return "" if prop_stop()=="prep" or not ring_on_prop() else _raise_prop()
	var underside: bool = placement_rules.get(owner+"/"+sid,"")=="underside"
	if underside and roll_stop()!="90":return _first("Roll the foot onto its side.","roll+")
	if not underside and roll_stop()!="0":return _first("Roll the foot upright.","roll-")
	return ""

func busy_reason(subject: String) -> String:
	if subject in ["foot_transfer","crane",FOOT] and moving:return beams_held if not beams_held.is_empty() else "Wait for the foot cradle to stop."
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
## The right arm's trip to the arm rig passes over the cradle, lower than the
## raised beams stand.
func crossing_error(_uid: String = "") -> String:return beams_error(false)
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
		# Off its stop the place takes nothing: the part goes there first.
		"carriage:load":return [carriage_node,_carriage_pose(float(spec.carriage.offsets.build)),false] if carriage_stop()!="build" else []
		"prop:load":return [prop_node,_prop_pose(float(spec.prop.stops.prep)),false] if prop_stop()!="prep" else []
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
	_stand_beams()
	_loaded = true
