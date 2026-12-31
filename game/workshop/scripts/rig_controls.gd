class_name RigControls
extends Node3D
## The shared tactile control kit (rig design language, Part A). A machine adds
## handles as data; the kit builds them on their posts or mechanisms, offers
## them as hold-E controls and turns the player's hand into machine requests.
##
## Thirteen types, chosen from the motion:
## - "jog": spring-centred valve lever for powered travel (hold-to-run);
## - "selector": gated lever between named notches; the machine drives there
##   after you let go;
## - "grab": a part you move yourself along its one path (pins, slides);
## - "wheel": handwheel or crank, turned with the view held (spin);
## - "toggle": over-centre clamp on its own pivot;
## - "ring": hand pins on a turning yoke, hauled round pin by pin (rig_ring.gd);
## - "chain": a hand chain hauled with S and run back with W (rig_chain.gd);
## - "ride": the drive bar of a machine you ride, W and S (rig_ride_bar.gd);
## - "press": a big hold-to-run palm button (rig_palm_button.gd);
## - "run": one of a pair of palm buttons, one way each: a press runs the
##   machine to its next stop, a press of either stops it (rig_run_button.gd);
## - "throw": a two-handed sprung handle on the end of what it works
##   (rig_throw_handle.gd);
## - "ram": a hung bar drawn back with S and let swing, to drive a part home
##   (rig_ram.gd);
## - "clatter": one bar pulled along a row of latches, each snapping over as it
##   passes (rig_clatter_bar.gd).
##
## The jog, selector, grab and toggle are hand-follow: your hand is a point in
## front of your eye at the distance you grabbed from; looking and stepping
## move it and the handle chases the nearest point on its path at its weight's
## speed. The kit owns no motion and no `moving` flag: machines move through
## their own guarded sweeps, and handles are posed from machine state at rest,
## so save shapes do not change.
##
## A type with its own script (OWN) needs only its line there; the kit makes
## one instance per control (`own`) and calls:
##   _init(kit, spec, record)   builds it under record.root (fixed) and
##                              record.grip (what moves, outlined when cued);
##                              sets record.hand (the node your hand is on)
##                              and record.lamp (its status lens)
##   grip_point() -> Vector3    where you aim and grip, world
##   verb() -> String           the prompt verb
##   entry() -> Dictionary      extra keys for its control entry: "stands" true
##                              and W, A, S, D and jump are the control's while
##                              it is held (desktop_input.standing());
##                              "held_key" the key its prompt shows then; "input"
##                              "spin" and "drag_target" the kit, and the mouse
##                              goes to drag() instead of the view
##   begin(), release()         E takes hold, and lets go
##   tick(delta)                each tick it is held: asks the machine to move
##   pose(delta)                every physics tick, held or not: draws it from
##                              the machine's state
##   drag(motion)               only with "input" "spin"
##   swept() -> Array           for the geometry review (tools/geometry_snapshot.gd):
##                              what it passes through over its range
##   press() -> String          only a type you press, not hold: its prompt
##                              says E, and the machine's request("kit:<id>")
##                              calls press(id) here; returns the refusal
##   halt()                     only a type that runs on by itself
## tick() is not called again once grab.spent is set (E still down).
##
## Machine interface (only what its handle types use):
##   kit_error(id, direction) -> String    interlock refusal; direction 0 = any
##   kit_at_end(id, direction) -> bool     an end stop (clack, no toast)
##   kit_verb(id) -> String                 optional: the prompt verb, "" for the kit's
##   kit_rate(id, rate)                    jog/ring/chain: -1..1, 0 stops
##   kit_status(id) -> String              jog/chain: "stop" once it reached a stop
##   kit_value(id) -> float                wheel/grab position, toggle/throw 0/1, selector notch,
##                                         ring degrees, chain travel
##   kit_goal(id, value)                   wheel/grab: chase this position
##   kit_set(id, closed) -> String         toggle/throw: over-centre snap or break
##   kit_select(id, notch) -> String       selector: drive to a notch (-1 halts);
##                                         its kit_error direction is notch+1
##   kit_lamp(id) -> int                   1 green, -1 red (held up), 0 dark
## Handle frame (spec.at, spec.basis in the mount's frame): +y is the shaft at
## centre (toggle: angle 0), +x the positive throw, +z the pivot axis; a
## wheel's face looks along +z. Angles run from +y toward +x.
## Every handle is a rig kit model (models/rig-kit, loaded by rig_kit.gd):
## its fixed body under the root, its moving part under the grip, so the cue
## outline and a held ghost show the part you move.
const EquipmentButton = preload("res://scripts/equipment_button.gd")
const RigSounds = preload("res://scripts/rig_sounds.gd")
const RigKit = preload("res://scripts/rig_kit.gd")
const RigShape = preload("res://scripts/rig_kit_shape.gd")
## Types that keep their own script: each builds, ticks and poses its handle.
## Controls whose hand points are real build pieces, supplied by core_controls.
const WORK := {"lean":preload("res://scripts/rig_lean.gd"),"haul":preload("res://scripts/rig_haul.gd"),"shove":preload("res://scripts/rig_shove.gd")}
const OWN := {"ring":preload("res://scripts/rig_ring.gd"),"chain":preload("res://scripts/rig_chain.gd"),
	"ride":preload("res://scripts/rig_ride_bar.gd"),"press":preload("res://scripts/rig_palm_button.gd"),"run":preload("res://scripts/rig_run_button.gd"),
	"throw":preload("res://scripts/rig_throw_handle.gd"),"ram":preload("res://scripts/rig_ram.gd"),
	"clatter":preload("res://scripts/rig_clatter_bar.gd")}
## The kit models' own measures (models/rig-kit/NOTES.md), metres and degrees;
## pivots and hand points are read from the models' own nodes.
## Jog lever: the valve block's back plate (corners, and its top edge above
## the mount point) in the block's frame, its origin on the plate's back.
const JOG_PLATE = [Vector3(-.075,-.115,0),Vector3(.075,-.115,0),Vector3(.075,.07,0),Vector3(-.075,.07,0)]
const JOG_PLATE_TOP = .07
const JOG_PORTS = [Vector3(-.09,-.078,.08),Vector3(.09,-.078,.08)]
const SEAT_DROP = .03
const SEAT_EAR = .028
## A floor column's square base plate.
const POST_BASE = .3
## Selector: its back plate's top edge above the mount point, and the gate
## box's underside (what a machine's block carries it by), in the box's frame.
const SELECTOR_PLATE_TOP = .08
const SELECTOR_UNDER = AABB(Vector3(-.07,-.06,.012),Vector3(.14,0,.158))
## Push toggle: the handle's throw, the pivot above the base.
const TOGGLE_THROW = 110.0
const TOGGLE_PIVOT = Vector3(0,.1,0)
## Handwheel: the rim, its plane ahead of the flange's face (the kit's depth,
## the least a spec's `standoff` may ask, and the depth from which the shaft
## shows) and of the hub's own origin, the spinner's hand out of that plane.
const WHEEL_RIM = .185
const WHEEL_STANDOFF = .155
const WHEEL_STANDOFF_MIN = .06
const WHEEL_SHAFT = .12
const WHEEL_HUB = .02
const WHEEL_SPINNER = .065
## Hands off their mounts: the D-handle's bar above its feet (and its
## length over the feet), the pin's ring from its origin, the brace handle's
## bar and its plate's back from its origin; the kit T-bar's length.
const GRAB_HAND = .095
const GRAB_SPAN = .292
const PIN_HAND = .06
const PIN_OUT = .03
const BRACE_HAND = .215
const BRACE_PLATE = .12
const TBAR = .32
## Kit post: its control mount (height, and ahead of the post's axis).
const POST_MOUNT = Vector3(0,.55,.05)
const SLATE = Color("506971")
const DEEP = Color("39464b")
const YELLOW = Color("f6ad22")
const GRIP = Color("1c2025")
const STEEL = Color("b3b9bf")
const GREEN = Color("7fd47a")
const RED = Color("e0402f")
const LAMP_OFF = Color("2f383c")
const DEAD = .15
const SLIP = .3
## Weight: speed cap at the grip, m/s (heavy grabs use 0.3 of their stroke per second).
const WEIGHT = {"snap":3.0,"light":1.5,"medium":.6,"heavy":.35}
const TOGGLE_SNAP = .85
const TOGGLE_BREAK = .8
## A wheel let go this close to one of its `settle` stops runs on exactly onto it.
const SETTLE = .008
const WHEEL_SLACK = deg_to_rad(12)
const WHEEL_PLAY = deg_to_rad(10)
const WHEEL_BREAKOUT = deg_to_rad(30)
var game: Node
var machine: Node
var specs: Dictionary = {}
var parts: Dictionary = {}
var live: Dictionary = {}
## The handles whose type keeps its own script (OWN), by control id.
var own: Dictionary = {}
## The control in hand: {id, distance, offset, spent, ...}; empty when none.
var grab: Dictionary = {}
var _materials: Dictionary = {}
## Seconds of play time (physics ticks), for rate-limiting sounds.
var clock := 0.0

func setup(workshop: Node, owner: Node) -> void:
	game = workshop;machine = owner;name = "RigControls"

# ------------------------------------------------------------------ building
func mat(color: Color, emissive: bool = false) -> Material:
	var key := color.to_html()+str(emissive)
	if not _materials.has(key):_materials[key] = game.material(color,.55 if color==STEEL else 0.0,emissive)
	return _materials[key]

## Adds one handle. Common keys: id, type, label, mount (Node3D), at, basis,
## stand (world, where a person works it), lamp (true: the kit model's own
## lamp is this handle's; on a grab handle, where its lamp stands in the
## mount frame), post (true: a post from the floor, or from the mount's deck
## with stand_on_mount), hoses (true: a floor post's hose pair runs down it
## into a duct cover 0.55 m out behind it; with duct false the machine draws
## the duct, from the base plate's edge), radius (aim). `at` is the pivot and `length` the hand's
## distance from it: a kit lever's shaft is drawn to that length, so the hand
## and its arc are the machine's own. The kit keeps its own copy of the spec.
## Per type: jog {throw, length, weight, seat ("plate": the valve block bolts
## by its back plate to an upright face behind the lever, the default for an
## upright shaft; "wedge": it lies on a slate seat, the default for a raked or
## lying shaft)}, toggle {open, closed, length}, wheel {radius,
## units_per_turn, clockwise, range, detents, screw, standoff (the rim's
## plane ahead of the face its flange bolts to)}, selector {notches:
## [{angle}], length, gate ("table": the table's uneven gate)}, grab {path:
## [Vector3], weight, lock, form ("pin", "tbar", "brace"), out (which way the
## handle stands off its face, default +y), inset (how far that face is
## behind the path), guide, quiet_end (0 or 1: no end thud there; the machine
## sounds its own seat)}; ring, chain, ride, press, run, throw, ram and
## clatter: see their scripts.
func add(spec: Dictionary) -> void:
	var id: String = spec.id
	spec = spec.duplicate()
	# Toggles snap: you yank them; the resistance near the work is their weight.
	spec.merge({"length":.45,"throw":25.0,"weight":"snap" if spec.get("type","")=="toggle" else "medium","radius":.12,"basis":Basis.IDENTITY,"at":Vector3.ZERO},false)
	specs[id] = spec
	var mount: Node3D = spec.get("mount",machine)
	var root := Node3D.new();root.name = "Kit_"+id;mount.add_child(root)
	root.transform = Transform3D(spec.basis,spec.at)
	var arm := Node3D.new();arm.name = "Arm";root.add_child(arm)
	var grip := Node3D.new();grip.name = "Grip";arm.add_child(grip)
	var record := {"root":root,"arm":arm,"grip":grip,"lamp":null,"lamp_state":99,"wheel":null}
	parts[id] = record
	live[id] = {"theta":0.0,"p":0.0,"angle":0.0,"target":0.0,"rate":0.0,"cue":{},"ticks":0.0,"seat":0.0}
	match str(spec.type):
		"jog":_build_jog(spec,record)
		"selector":_build_selector(spec,record)
		"toggle":_build_toggle(spec,record)
		"wheel":_build_wheel(spec,record)
		"grab":_build_grab(spec,record,mount)
		_:own[id] = OWN[spec.type].new(self,spec,record)
	if not (own.has(id) and own[id].has_method("press")):EquipmentButton.set_hold_handler(grip,_hold.bind(id))
	var players := {}
	for sound in ["one","hum"]:
		var player := AudioStreamPlayer3D.new();player.unit_size = 4;player.max_distance = 30;root.add_child(player)
		players[sound] = player
	players.hum.stream = RigSounds.stream("hum");players.hum.volume_db = -80
	record["players"] = players;record["played"] = {}
	_pose_rest(id,true)

## A kit model's lamp lens under `parent`, dark; it is the handle's lamp when
## its spec has one.
func _lens(spec: Dictionary, record: Dictionary, parent: Node3D, model: String, node: String, xform: Transform3D) -> void:
	var lens := RigKit.lens(parent,model,node,xform)
	lens.material_override = mat(LAMP_OFF)
	if spec.has("lamp") and not (spec.lamp is bool and not spec.lamp):record.lamp = lens

## Where the person working a handle stands, in its root's frame.
func _operator(id: String) -> Vector3:
	return (parts[id].root as Node3D).global_transform.affine_inverse()*stand(id)

## The level a handle's post stands on: the floor, or the deck it rides.
func _floor(spec: Dictionary) -> float:
	return (spec.mount as Node3D).global_position.y if spec.get("stand_on_mount",false) else 0.0

## A kit lever drawn to the machine's own length: the model's `Lever` (ball
## and shaft) stretched along the shaft to end in the knob, and its `Knob`, the
## part you hold, at the spec's `length` from the pivot. Both are under the
## grip: a cue lights the whole lever, as a 5 cm knob alone was lost on a post
## (playtest 2026-12-24).
func _lever(spec: Dictionary, record: Dictionary, model: String) -> void:
	var length: float = spec.length
	var hand: float = (RigKit.at(model,"Lever").affine_inverse()*RigKit.at(model,"Hand")).origin.y
	var top: float = RigKit.mesh(model,"Lever").get_aabb().end.y
	record.grip.position = Vector3(0,length,0)
	var shaft := Transform3D(Basis.from_scale(Vector3(1,(length-(hand-top))/top,1)),Vector3(0,-length,0))
	if spec.has("under_grip"):
		# Each side of the linked selector takes one draw, including its knob.
		var shape := RigShape.new()
		shape.mesh(RigKit.mesh(model,"Lever"),shaft)
		shape.mesh(RigKit.mesh(model,"Knob"))
		_mark_hand(record,shape.commit(record.grip,"Lever"),model,"Knob")
		return
	RigKit.add(record.grip,model,"Lever",shaft)
	_mark_hand(record,RigKit.add(record.grip,model,"Knob"),model,"Knob")

## Marks where the kit model's `Hand` falls on `part` (its node `node`, just
## added under the grip): the record's `hand`, which tests hold to the aim point.
func _mark_hand(record: Dictionary, part: Node3D, model: String, node: String) -> void:
	var hand := Node3D.new();hand.name = "Hand";record.grip.add_child(hand)
	hand.transform = part.transform*(RigKit.at(model,node).affine_inverse()*RigKit.at(model,"Hand"))
	record["hand"] = hand

## Marks the underside a control stands on (a post's foot, a seat's or a gate
## box's underside) at `at` in `parent`, `footprint` wide and deep: the
## record's `base`, which tests hold to something solid under it.
func _base(record: Dictionary, parent: Node3D, at: Vector3, footprint: Vector2) -> void:
	var base := Node3D.new();base.name = "Base";parent.add_child(base);base.position = at
	base.set_meta("footprint",footprint)
	record["base"] = base

## A spring-centred valve lever (kit jog_lever): the valve block with its
## arrows, ports and lamp, the yellow lever in its boot. Upright, the block
## bolts by its back plate to the face behind it (a kit post, or the
## machine's own face); raked or lying, it lies on a slate seat with its top
## plate, arrows and lamp toward the operator. The block and what carries it
## are one piece.
func _build_jog(spec: Dictionary, record: Dictionary) -> void:
	var root: Node3D = record.root
	var seat := str(spec.get("seat",""))
	if seat.is_empty():seat = "plate" if absf(root.global_basis.y.normalized().y)>.95 else "wedge"
	# The kit model's axes in the handle frame (model +y is the shaft).
	var back_down := Basis(Vector3(0,0,-1),Vector3.UP,Vector3(1,0,0))
	var back_up := Basis(Vector3(0,0,1),Vector3.UP,Vector3(-1,0,0))
	var model := "jog_lever_top";var node := "JogLeverTop";var body := back_down
	match seat:
		"wedge":body = back_down if root.global_basis.x.y>=0 else back_up
		_:
			var toward := _operator(str(spec.id))
			if absf(toward.z)>=absf(toward.x):
				# Thrown across the operator's view: the arrows run along the face.
				model = "jog_lever_side";node = "JogLeverSide"
				body = Basis.IDENTITY if toward.z>0 else Basis(Vector3(-1,0,0),Vector3.UP,Vector3(0,0,-1))
			else:body = back_down if toward.x>0 else back_up
	# The root is the lever's pivot: the model's own, in its boot's mouth.
	var face := Transform3D(body,-(body*RigKit.at(model,"Lever").origin))
	var fixed := RigShape.new();var holder: Node3D = root
	match seat:
		"wedge":holder = _build_seat(spec,record,fixed,JOG_PLATE.map(func(corner):return face*corner),JOG_PORTS.map(func(port):return face*port),face.basis*Vector3.DOWN)
		"plate":
			if spec.get("post",false):holder = _build_post(spec,record,fixed,face,JOG_PLATE_TOP)
	fixed.frame = holder.global_transform.affine_inverse()*root.global_transform
	fixed.mesh(RigKit.mesh(model,node),face)
	fixed.commit(holder,node)
	_lens(spec,record,root,model,"Lamp",face)
	_lever(spec,record,"jog_lever_top")

## A gated selector (kit selector_3way, or selector_table with `gate`
## "table"): the gate box stands upright, its raked gate toward the operator
## and its notches cut away from them; the steel lever in its slot. The root
## is the lever's pivot. At rest the lever hangs upright in its notch, the
## hand on the spec's own arc; held or on its way it leans out into the slot
## by the gate's slope.
func _build_selector(spec: Dictionary, record: Dictionary) -> void:
	var root: Node3D = record.root;var id := str(spec.id)
	var table: bool = str(spec.get("gate",""))=="table"
	var model := "selector_table" if table else "selector_3way"
	var pivot: Transform3D = RigKit.at(model,"Pivot")
	# The gate faces the model's +z: for an operator on the other side the box turns round.
	var away: bool = _operator(id).z<0
	if away and table:push_warning("RigControls: %s's table gate faces away from its stand"%id)
	var turn := Basis(Vector3.UP,PI) if away else Basis.IDENTITY
	var face := Transform3D(turn,-(turn*pivot.origin))
	var fixed := RigShape.new();var holder: Node3D = root
	if spec.get("post",false):holder = _build_post(spec,record,fixed,face,SELECTOR_PLATE_TOP)
	else:
		var under: AABB = face*SELECTOR_UNDER
		record["under"] = root.transform*under
		_base(record,root,under.get_center(),Vector2(under.size.x,under.size.z))
	fixed.frame = holder.global_transform.affine_inverse()*root.global_transform
	fixed.mesh(RigKit.mesh(model,"SelectorTable" if table else "Selector3Way"),face)
	if spec.has("under_grip"):
		# A second pivot on the underside of the deck beam. Both ends always
		# turn together. From the stair only the lower end comes to hand.
		var at: Vector3 = spec.under_grip
		# The bracket overhangs the inner beam to miss the strongback beneath.
		fixed.box(Transform3D(Basis.IDENTITY,at+Vector3(0,.07,-signf(at.z)*.105)),Vector3(.10,.02,.29),"foundation")
		fixed.box(Transform3D(Basis.IDENTITY,at+Vector3.UP*.03),Vector3(.10,.06,.06),"foundation")
		fixed.rod(at-Vector3.BACK*.044,at+Vector3.BACK*.044,.04,"metal")
		var base := Node3D.new();base.name = "LowerPivot";root.add_child(base)
		base.transform = Transform3D(Basis(Vector3.BACK,PI),at)
		var arm := Node3D.new();arm.name = "Arm";base.add_child(arm)
		var grip := Node3D.new();grip.name = "Grip";arm.add_child(grip)
		record["lower"] = {"root":base,"arm":arm,"grip":grip}
		_lever(spec,record.lower,model)
		EquipmentButton.set_hold_handler(grip,_hold.bind(id))
	fixed.commit(holder,"Selector")
	_lens(spec,record,root,model,"Lamp",face)
	var seat := Node3D.new();seat.name = "Seat";record.arm.add_child(seat)
	record.arm.remove_child(record.grip);seat.add_child(record.grip)
	record["seat"] = seat
	record["lift"] = rad_to_deg(atan2(pivot.basis.y.z,pivot.basis.y.y))*(-1.0 if away else 1.0)
	_lever(spec,record,model)

## An over-centre push clamp (kit toggle_clamp): base and cheeks, the yellow
## handle, and the link and plunger it drives. The root is the handle's
## pivot; the base plate's underside is 0.10 m below it and the plunger
## pushes away from the operator. The handle is drawn to the spec's `length`.
func _build_toggle(spec: Dictionary, record: Dictionary) -> void:
	var root: Node3D = record.root
	var closed: float = spec.get("closed",90.0)
	# The model closes TOGGLE_THROW from upright toward its +z.
	var forward := Basis(Vector3(0,0,-1),Vector3.UP,Vector3(1,0,0))
	var body := Basis(Vector3.BACK,-deg_to_rad(closed-TOGGLE_THROW))*forward
	var base := RigKit.add(root,"toggle_clamp","ToggleClamp",Transform3D(body,-(body*TOGGLE_PIVOT)))
	_lens(spec,record,base,"toggle_clamp","Lamp",Transform3D.IDENTITY)
	record["link"] = RigKit.add(base,"toggle_clamp","Link",RigKit.at("toggle_clamp","Link"))
	record["plunger"] = RigKit.add(base,"toggle_clamp","Plunger",RigKit.at("toggle_clamp","Plunger"))
	var length: float = spec.length
	var reach: float = (RigKit.at("toggle_clamp","Handle").affine_inverse()*RigKit.at("toggle_clamp","Hand")).origin.length()
	record.grip.position = Vector3(0,length,0)
	var handle := RigKit.add(record.grip,"toggle_clamp","Handle",Transform3D((Basis(Vector3.BACK,deg_to_rad(TOGGLE_THROW))*forward).scaled(Vector3.ONE*length/reach),Vector3(0,-length,0)))
	_mark_hand(record,handle,"toggle_clamp","Handle")

## The push clamp's link and plunger for the handle's travel `p` (0 open, 1
## closed): crank pin C about the handle pivot, plunger pin B on its axis
## (models/rig-kit/NOTES.md, toggle clamps; coordinates are (z, y)).
func _pose_linkage(record: Dictionary, p: float) -> void:
	if not record.has("link"):return
	var pins := func(psi: float) -> Array:
		var phi: float = PI+atan2(.05,sqrt(.16*.16-.05*.05))+psi
		var c := Vector2(.04*cos(phi),.10+.04*sin(phi))
		return [c,Vector2(c.x-sqrt(.12*.12-pow(c.y-.05,2)),.05)]
	var rest: Array = pins.call(0.0);var now: Array = pins.call(deg_to_rad(TOGGLE_THROW*(1.0-p)))
	var swing: float = ((now[1] as Vector2)-(now[0] as Vector2)).angle()-((rest[1] as Vector2)-(rest[0] as Vector2)).angle()
	(record.link as Node3D).transform = Transform3D(Basis(Vector3.RIGHT,-swing),Vector3(0,now[0].y,now[0].x))
	(record.plunger as Node3D).position = Vector3(0,.05,now[1].x)

## A handwheel (kit hand_wheel): flange bearing with its lamp bracket, the
## spoked wheel and its spinner. The root is the middle of the rim's plane;
## the flange's mounting face is WHEEL_STANDOFF behind it, or `standoff`
## where the machine's face is closer. Given `screw`, a steel lead screw runs on from
## the flange along -z to the moving member.
func _build_wheel(spec: Dictionary, record: Dictionary) -> void:
	var root: Node3D = record.root
	# The flange bolts to the face `standoff` behind the rim's plane: the
	# kit's depth, or closer where the machine's face is (the hub then runs
	# against the bearing and the shaft is left out).
	var depth: float = clampf(float(spec.get("standoff",WHEEL_STANDOFF)),WHEEL_STANDOFF_MIN,WHEEL_STANDOFF)
	var face := Transform3D(Basis.IDENTITY,Vector3(0,0,-depth))
	RigKit.add(root,"hand_wheel","HandWheel",face)
	_lens(spec,record,root,"hand_wheel","Lamp",face)
	if float(spec.get("screw",0.0))>depth:
		var screw := RigShape.new()
		screw.rod(Vector3(0,0,-depth+.004),Vector3(0,0,-float(spec.screw)),.018,"steel")
		screw.commit(root,"LeadScrew")
	# The grip is the whole wheel: the rim is what you hold; the spinner starts at the top.
	record.grip.position = Vector3.ZERO
	RigKit.add(record.grip,"hand_wheel",["Wheel","Shaft"] if depth>=WHEEL_SHAFT else "Wheel",Transform3D(Basis(Vector3.BACK,PI/2),Vector3(0,0,-WHEEL_HUB)))
	record.wheel = record.grip

## A grab handle: the part you move yourself along its one path. The kit
## D-handle (grab_handle) stands off its face on a steel guide (`guide`
## false: none, the machine shows its own); you hold its bar, which runs
## along the path or, with `across`, square to it, `span` long. `form` "pin":
## a robot-side plug or lock pin (kit lock_pin's pin), steel reaching into
## its bore (from path[0] toward path[1] is out) with a black pull ring, its
## flat face along `ring`; nothing yellow touches the robot. `form` "brace": a brace shoe's pull
## handle (kit brace_slide's), its yellow plate on the brace's lock link.
## `form` "tbar": a T-bar (kit t_bar, `bar` long) clamped across the end of
## a pull arm the machine draws.
func _build_grab(spec: Dictionary, record: Dictionary, mount: Node3D) -> void:
	var path: Array = spec.path
	var form := str(spec.get("form",""))
	var along: Vector3 = ((path[1] as Vector3)-(path[0] as Vector3)).normalized()
	var out: Vector3 = (spec.get("out",Vector3.UP if absf(along.y)<.9 else Vector3.RIGHT) as Vector3).normalized()
	var inset: float = spec.get("inset",.04)
	if spec.get("guide",true) and not form in ["pin","brace"]:
		var guide := RigShape.new()
		for k in path.size()-1:guide.rod(path[k],path[k+1],.012,"steel")
		guide.commit(record.root,"Guide")
	match form:
		"pin":
			# The pull ring clears the bore's mouth (its middle PIN_OUT along the pin);
			# the grip stays on the path, so the hand reads the pin's own travel.
			# The ring's flat face looks along `ring` (toward where the pin is worked).
			var ring: Vector3 = spec.get("ring",Vector3.RIGHT if absf(along.y)>.9 else along.cross(Vector3.UP))
			ring = (ring-along*ring.dot(along)).normalized()
			_mark_hand(record,RigKit.add(record.grip,"lock_pin","Pin",Transform3D(Basis(ring,along.cross(ring),along),along*(PIN_OUT-PIN_HAND))),"lock_pin","Pin")
		"tbar":
			# The clamp block takes the end of the pull arm the machine draws.
			var across := (Vector3.UP.cross(along) if absf(along.y)<.9 else Vector3.RIGHT).normalized()
			var stretch := Basis.from_scale(Vector3(float(spec.get("bar",TBAR))/TBAR,1,1))
			_mark_hand(record,RigKit.add(record.grip,"t_bar","TBar",Transform3D(Basis(across,along.cross(across),along)*stretch,Vector3.ZERO)),"t_bar","TBar")
		"brace":
			# The plate's back is on the link's face; the bar stands square to the stroke.
			var bar_axis := out.cross(along).normalized()
			record.grip.position = out*(BRACE_HAND-BRACE_PLATE-inset)
			_mark_hand(record,RigKit.add(record.grip,"brace_slide","Handle",Transform3D(Basis(out,bar_axis.cross(out),bar_axis),-out*BRACE_HAND)),"brace_slide","Handle")
		_:
			# The feet stand on the face. The bar runs along the path, or square
			# to it (`across`) where the member's end leaves no room for its
			# length; `span` fits that length to the face.
			var bar_axis := out.cross(along).normalized() if spec.get("across",false) else along
			var stretch := Basis.from_scale(Vector3(float(spec.get("span",GRAB_SPAN))/GRAB_SPAN,1,1))
			record.grip.position = out*(GRAB_HAND-inset)
			_mark_hand(record,RigKit.add(record.grip,"grab_handle","GrabHandle",Transform3D(Basis(bar_axis,out.cross(bar_axis).normalized(),out)*stretch,-out*GRAB_HAND)),"grab_handle","GrabHandle")
	if spec.get("lamp") is Vector3:_build_lamp(spec,record,spec.get("lamp_mount",mount))

## The slate seat under a raked or lying valve block, gathered into `shape`:
## the block's back plate's outline carried straight down to a level
## underside, SEAT_DROP below the plate's low edge. With `post`, a column from
## the floor to that underside. `plate` is the plate's four corners in the
## root frame. Returns the upright node that carries the piece. The seat's box
## (in the mount's frame) is the record's `wedge`: the machine bolts its own
## bracket under it.
func _build_seat(spec: Dictionary, record: Dictionary, shape: RigShape, plate: Array, ports: Array, port_out: Vector3) -> Node3D:
	var root: Node3D = record.root
	var corners: Array = plate.map(func(corner):return root.global_transform*corner)
	var low := INF;var middle := Vector3.ZERO
	for corner in corners:low = minf(low,corner.y);middle += corner/corners.size()
	var floor_y := _floor(spec)
	var under: float = low-SEAT_DROP-floor_y
	var post: bool = spec.get("post",false)
	var carrier := Node3D.new();carrier.name = "Post" if post else "Seat";root.add_child(carrier)
	carrier.global_transform = Transform3D(Basis.IDENTITY,Vector3(middle.x,floor_y,middle.z))
	var top: Array = corners.map(func(corner):return corner-carrier.global_position)
	shape.loft(top.map(func(corner):return Vector3(corner.x,under,corner.z)),top,"slate")
	var box := AABB(top[0],Vector3.ZERO)
	for corner in top:box = box.expand(corner).expand(Vector3(corner.x,under,corner.z))
	record["wedge"] = (root.get_parent() as Node3D).global_transform.affine_inverse()*(carrier.global_transform*box)
	# A bolted seat, not a bare block: a base flange with four bolts under the
	# wedge and a gusset plate up each side.
	var across: Vector3 = (top[1] as Vector3)-(top[0] as Vector3);across.y = 0;across = across.normalized()
	var foot: Array = top.map(func(corner):return Vector3(corner.x,under,corner.z))
	shape.prism([foot[0]-across*SEAT_EAR,foot[1]+across*SEAT_EAR,foot[2]+across*SEAT_EAR,foot[3]-across*SEAT_EAR],Vector3(0,.012,0),"deep_slate")
	for side in [[0,3,-1.0],[1,2,1.0]]:
		var a: Vector3 = foot[side[0]];var b: Vector3 = foot[side[1]];var out: Vector3 = across*float(side[2])
		for share in [.2,.8]:
			var bolt: Vector3 = a.lerp(b,share)+out*SEAT_EAR*.5+Vector3(0,.012,0)
			shape.rod(bolt,bolt+Vector3(0,.008,0),.008,"steel",6)
		var lift := Vector3(0,.013,0)
		shape.prism([a+lift,b+lift,(top[side[1]] as Vector3).lerp(b,.12),(top[side[0]] as Vector3).lerp(a,.12)],out*.006,"deep_slate")
	if post:
		_column(shape,carrier,record,under)
		if spec.get("hoses",false):
			var to_carrier: Transform3D = carrier.global_transform.affine_inverse()*root.global_transform
			var away: Vector3 = carrier.global_position-stand(str(spec.id));away.y = 0
			_hoses(shape,ports.map(func(port):return to_carrier*port),to_carrier.basis*port_out,away.normalized(),under,spec.get("duct",true))
	else:_base(record,carrier,Vector3(box.get_center().x,under,box.get_center().z),Vector2(box.size.x,box.size.z))
	return carrier

## A floor post's hose pair, gathered into `shape` (design language B3: you
## can follow a handle to its actuator): from the valve block's two `ports`
## (leaving along `out`) down the column's back, the side `away` from the
## operator, under a band clamp, into a floor duct cover that runs 0.55 m out
## from the column's axis; without `duct` they dive into the machine's own
## duct at the base plate's edge. All in the column's own upright frame, `top` its height.
func _hoses(shape: RigShape, ports: Array, out: Vector3, away: Vector3, top: float, duct: bool) -> void:
	var across := Vector3.UP.cross(away)
	for k in ports.size():
		var port: Vector3 = ports[k]
		var side: float = signf(port.dot(across)) if absf(port.dot(across))>.01 else float(k*2-1)
		var back: Vector3 = away*.068+across*side*.03
		var run: Array = [away*.17+across*side*.06+Vector3(0,.07,0),away*.26+across*side*.06+Vector3(0,.03,0)]
		if not duct:run = [away*(POST_BASE/2-.02)+across*side*.03+Vector3(0,.06,0),away*(POST_BASE/2+.05)+across*side*.03+Vector3(0,.01,0)]
		shape.tube([port,port+out*.05,back+Vector3(0,minf(port.y,top)-.14,0),back+Vector3(0,.2,0)]+run,.012,"rubber")
	shape.box(Transform3D(Basis(across,Vector3.UP,away),away*.066+Vector3(0,.3,0)),Vector3(.11,.022,.036),"steel")
	if not duct:return
	shape.box(Transform3D(Basis(across,Vector3.UP,away),away*.355+Vector3(0,.0225,0)),Vector3(.22,.045,.39),"deep_slate")
	shape.box(Transform3D(Basis(across,Vector3.UP,away),away*.355+Vector3(0,.003,0)),Vector3(.26,.006,.39),"deep_slate")

## A slate SHS 100 column from the carrier's foot up to `top`, on a deep-slate
## base plate with four anchors, a cap plate under what it carries. Solid.
func _column(shape: RigShape, carrier: Node3D, record: Dictionary, top: float) -> void:
	shape.box(Transform3D(Basis.IDENTITY,Vector3(0,top/2,0)),Vector3(.1,top,.1),"slate")
	shape.box(Transform3D(Basis.IDENTITY,Vector3(0,.01,0)),Vector3(POST_BASE,.02,POST_BASE),"deep_slate")
	shape.box(Transform3D(Basis.IDENTITY,Vector3(0,top-.011,0)),Vector3(.16,.02,.16),"deep_slate")
	for x in [-1,1]:
		for z in [-1,1]:shape.rod(Vector3(x*.11,.018,z*.11),Vector3(x*.11,.036,z*.11),.012,"steel",6)
	_post_body(carrier,record,Transform3D(Basis.IDENTITY,Vector3(0,top/2,0)),top)

func _post_body(parent: Node3D, record: Dictionary, at: Transform3D, height: float) -> void:
	var body := StaticBody3D.new();body.name = "PostCollision";parent.add_child(body);body.transform = at
	var shape := CollisionShape3D.new();shape.shape = BoxShape3D.new();shape.shape.size = Vector3(.1,height,.1);body.add_child(shape)
	record["post"] = body
	_base(record,parent,Vector3.ZERO,Vector2(.1,.1))

## The post behind an upright control (kit control_post), gathered into
## `shape`: the control's back plate bolts to its face. `face` is the
## control's kit frame in the root frame, its origin the mount point on the
## post's face. The kit post is stretched a little to the mount's height; far
## off its own height, a plain column stands behind the plate instead, up to
## `plate_top` above the mount. Returns the post's node.
func _build_post(spec: Dictionary, record: Dictionary, shape: RigShape, face: Transform3D, plate_top: float) -> Node3D:
	var root: Node3D = record.root
	var height: float = (root.global_transform*face).origin.y-_floor(spec)
	var stretch: float = height/POST_MOUNT.y
	var post := Node3D.new();post.name = "Post";root.add_child(post)
	post.transform = face*Transform3D(Basis.IDENTITY,Vector3(0,-height,-POST_MOUNT.z))
	if stretch>.8 and stretch<1.2:
		shape.mesh(RigKit.mesh("control_post",["ControlPost","Hoses","Duct"] if spec.get("hoses",false) else "ControlPost"),Transform3D(Basis.from_scale(Vector3(1,stretch,1)),Vector3.ZERO))
		_post_body(post,record,Transform3D(Basis.IDENTITY,Vector3(0,height*.5+.04,0)),height+.08)
	else:_column(shape,post,record,height+plate_top)
	return post

## A grab handle's lamp (kit status_lamp): its housing stands on the surface
## at `lamp` (the face's outward `lamp_normal`, default up), its hooded lens
## toward where the handle is worked (or along `lamp_toward`). It rides
## `lamp_mount` when the lamp belongs on a member that moves with the handle.
func _build_lamp(spec: Dictionary, record: Dictionary, mount: Node3D) -> void:
	var foot := Node3D.new();foot.name = "Lamp_"+str(spec.id);mount.add_child(foot)
	var normal: Vector3 = (spec.get("lamp_normal",Vector3.UP) as Vector3).normalized()
	var toward := Vector3.ZERO
	if spec.has("lamp_toward"):toward = spec.lamp_toward
	elif spec.has("stand") or spec.has("stand_offset"):toward = mount.global_transform.affine_inverse()*(stand(str(spec.id))+Vector3(0,1.5,0))-(spec.lamp as Vector3)
	toward -= normal*toward.dot(normal)
	if toward.length()<.01:toward = normal.cross(Vector3.RIGHT if absf(normal.x)<.9 else Vector3.UP)
	toward = toward.normalized()
	foot.transform = Transform3D(Basis(normal.cross(toward),normal,toward),spec.lamp)
	RigKit.add(foot,"status_lamp","StatusLamp")
	record.lamp = RigKit.lens(foot,"status_lamp","Lens")
	record.lamp.material_override = mat(LAMP_OFF)

## Where a person stands to work a handle (feet, world): its declared stand, or
## an offset from its pivot for a handle that rides a moving member.
func stand(id: String) -> Vector3:
	var spec: Dictionary = specs[id]
	if spec.has("stand"):return spec.stand
	# A handle on a part that moves with the build (a brace on its leg): the
	# machine finds the stand where it is now.
	if spec.has("stand_fn"):return (spec.stand_fn as Callable).call()
	var at: Vector3 = parts[id].root.global_position+spec.get("stand_offset",Vector3.ZERO)
	# A handle on a deck you ride (a walkway lever): you stand on that deck.
	if spec.get("stand_on_mount",false):return Vector3(at.x,(spec.mount as Node3D).global_position.y+.05,at.z)
	return Vector3(at.x,.05,at.z)

# ------------------------------------------------------------------ entries
## Control entries for the machine's controls(): one per visible handle.
func controls() -> Array[Dictionary]:
	var result: Array[Dictionary] = []
	for id in specs:
		var entry := entry_for(id)
		if not entry.is_empty():result.append(entry)
	return result

## One entry and one highlight even when the lever has a grip on both sides
## of a deck. Keep the same end in hand until released.
func _handle(id: String) -> Dictionary:
	var record: Dictionary = parts[id]
	if not record.has("lower"):return record
	var deck := _floor(specs[id])
	var below: bool = deck>float(specs[id].under_above)+.001 and game.camera.global_position.y<deck
	if held_id()==id:below = grab.get("lower",below)
	return record.lower if below else record

func entry_for(id: String) -> Dictionary:
	var spec: Dictionary = specs[id];var record := _handle(id)
	if not record.grip.is_visible_in_tree():return {}
	var extra := {"point":grip_point(id),"verb":verb(id),"kit":self,"kit_id":id,"allowed":spec.get("allowed",[]),"allow_body_hit":spec.get("allow_body_hit",false)}
	if spec.type=="wheel":extra.merge({"input":"spin","drag_target":self},true)
	if own.has(id):extra.merge(own[id].entry(),true)
	if spec.has("manual_command"):extra["manual_command"] = spec.manual_command
	return machine.control_entry(record.grip,"kit:"+id,str(spec.label),float(spec.radius),extra)

## Where you aim and grip: the knob, sleeve or handle; a wheel's rim at its spinner.
func grip_point(id: String) -> Vector3:
	var record: Dictionary = parts[id]
	if own.has(id):return own[id].grip_point()
	if specs[id].type=="wheel":return record.root.global_transform*Vector3(0,float(specs[id].get("radius",.2))*.7,0)
	return _handle(id).grip.global_position

func verb(id: String) -> String:
	var spec: Dictionary = specs[id]
	# A machine may name the way its handle goes now (the keel slide pushes at
	# its in end while the keel still waits to seat).
	if machine.has_method("kit_verb") and not str(machine.kit_verb(id)).is_empty():return str(machine.kit_verb(id))
	match str(spec.type):
		"wheel":return "Turn"
		"toggle":return "Open" if _closed(id) else "Close"
		"grab":return "Push" if float(machine.kit_value(id))>=.5 else "Pull"
	return own[id].verb() if own.has(id) else "Move"

## E on a control you press, not hold: the machine's request() passes it on.
## Returns the refusal, "" when it went.
func press(id: String) -> String:return own[id].press()

## The machine goes its own way (a load, automation): no pressed run goes on.
func halt() -> void:
	for id in own:
		if own[id].has_method("halt"):own[id].halt()

## The control id held now, or "".
func held_id() -> String:return str(grab.get("id",""))

# ------------------------------------------------------------------ the grab
func _eye() -> Transform3D:return game.camera.global_transform

## Hand point: in front of the eye at the grab distance, plus the grab's offset.
func hand() -> Vector3:
	var eye := _eye()
	return eye.origin-eye.basis.z*float(grab.distance)+grab.offset

## Handler from desktop input: (held, delta) every tick, (false, 0) on release.
func _hold(held: bool, delta: float, id: String) -> void:
	if not held:
		if held_id()==id:_release()
		return
	if grab.is_empty():_begin(id)
	if held_id()!=id or grab.get("spent",false):return
	# Walking out of reach lets go; so do pausing and menus (desktop input).
	if game.camera.global_position.distance_to(grip_point(id))>float(game.REACH)+SLIP:
		_release();grab = {"id":id,"spent":true};return
	match str(specs[id].type):
		"jog":_jog_tick(id,delta)
		"selector":_selector_tick(id,delta)
		"toggle":_toggle_tick(id,delta)
		"wheel":_wheel_tick(id,delta)
		"grab":_grab_tick(id,delta)
		_:own[id].tick(delta)

func _begin(id: String) -> void:
	var eye := _eye();var point := grip_point(id);var forward := -eye.basis.z
	# The offset keeps the grab point where you aimed, not at the grip's centre.
	var depth := clampf((point-eye.origin).dot(forward),.35,1.4)
	grab = {"id":id,"distance":depth,"offset":point-(eye.origin+forward*depth),"spent":false,"side":0,"latched":0,"told":false,"input":0.0,"push":0.0}
	if parts[id].has("lower"):grab["lower"] = _handle(id).grip==parts[id].lower.grip
	var lv: Dictionary = live[id]
	grab["goal"] = lv.theta
	match str(specs[id].type):
		"toggle":
			# Taken from where it is (still easing to rest after a change elsewhere).
			grab["closing"] = not _closed(id)
			grab.goal = lerpf(float(specs[id].get("open",0.0)),float(specs[id].get("closed",90.0)),lv.p)
		"wheel":
			lv.target = float(machine.kit_value(id))
			grab["cursor"] = game.camera.unproject_position(point)
			if game.get("hud")!=null and game.hud.has_method("show_grip"):game.hud.show_grip(grab.cursor)
		"selector":machine.kit_select(id,-1)
		_:
			if own.has(id):own[id].begin()

func _release() -> void:
	var id := held_id()
	if id.is_empty():grab = {};return
	var spec: Dictionary = specs[id];var lv: Dictionary = live[id]
	match str(spec.type):
		"selector":
			if not grab.get("spent",false):_selector_release(id)
		"wheel":
			lv.target = float(machine.kit_value(id))
			for stop in spec.get("settle",[]):
				if absf(lv.target-float(stop))<=SETTLE:lv.target = float(stop)
			machine.kit_goal(id,lv.target)
			if game.get("hud")!=null and game.hud.has_method("show_grip"):game.hud.show_grip(Vector2(-1,-1))
		"grab":machine.kit_goal(id,float(machine.kit_value(id)))
		_:
			if own.has(id):own[id].release()
	grab = {}

## A refused direction: the handle clacks against its lock and the reason
## shows once per grab (end stops only clack).
func _refuse(id: String, direction: int, reason: String) -> void:
	_play(id,"clack")
	if grab.get("told",false):return
	grab.told = true
	if machine.has_method("kit_at_end") and machine.kit_at_end(id,direction):return
	if game.get("hud")!=null:game.hud.toast(reason)

func _cap(id: String, radius: float) -> float:return float(WEIGHT.get(str(specs[id].weight),.6))/maxf(.05,radius)

## Hand-follow on an arc: the handle goes to the angle whose knob sits under
## the crosshair (where your hand is), so a lever you look down on swings as
## far as your aim moves, from either side. Where the knob's path runs along
## your view its distance decides instead, so such a throw is worked by
## stepping into it or back. Searched near the handle's angle, so it never
## jumps to a far branch of its arc; and the knob never moves more than twice
## as far as your hand, so a knob whose path runs at your eye (a toggle you
## pull toward you) does not leap at a small nudge.
func _follow(id: String, theta: float, lo: float, hi: float) -> float:
	var record := _handle(id)
	if not grab.has("arm_grip"):grab.arm_grip = record.arm.global_transform.affine_inverse()*record.grip.global_position
	var eye := _eye().origin
	var to_hand: Vector3 = hand()-eye
	var reach: float = maxf(to_hand.length(),.01)
	var aim: Vector3 = to_hand/reach
	var from := maxf(lo,theta-60.0);var to := minf(hi,theta+60.0)
	var best := clampf(theta,lo,hi);var best_cost := INF
	var count: int = maxi(1,ceili(to-from))
	for k in count+1:
		var angle: float = lerpf(from,to,float(k)/count)
		var cost := _knob_cost(record,angle,theta,eye,aim,reach)
		if cost<best_cost:best_cost = cost;best = angle
	for k in 21:
		var angle: float = clampf(best+(k-10)*.1,from,to)
		var cost := _knob_cost(record,angle,theta,eye,aim,reach)
		if cost<best_cost:best_cost = cost;best = angle
	var now := hand()
	var moved: float = now.distance_to(grab.get("hand_prev",now))
	grab.hand_prev = now
	var record_r: float = maxf(.05,Vector2(grab.arm_grip.x,grab.arm_grip.y).length())
	# A toggle you yank may run three times your hand; a lever twice.
	var gain: float = 3.0 if specs[id].type=="toggle" else 2.0
	var limit: float = rad_to_deg(gain*moved/record_r)+.05
	var last: float = float(grab.get("goal",theta))
	grab.goal = clampf(best,last-limit,last+limit)
	return grab.goal

func _knob_cost(record: Dictionary, angle: float, theta: float, eye: Vector3, aim: Vector3, reach: float) -> float:
	var knob: Vector3 = record.root.global_transform*(Transform3D(Basis(Vector3.BACK,-deg_to_rad(angle)),record.arm.position)*grab.arm_grip)
	var to_knob: Vector3 = knob-eye
	var distance: float = maxf(to_knob.length(),.01)
	return (to_knob/distance-aim).length_squared()+.05*pow(distance-reach,2)+.0001*pow((angle-theta)/60.0,2)

# --- jog lever: deflection creeps, full throw latches, stops kick it back.
func _jog_tick(id: String, delta: float) -> void:
	var spec: Dictionary = specs[id];var lv: Dictionary = live[id]
	# At a stop the machine halts and the lever kicks back, before anything asks
	# about the stop beyond (whose interlock is not this hold's business).
	if machine.kit_status(id)=="stop":
		lv.rate = 0.0;machine.kit_rate(id,0.0);grab.spent = true;_play(id,"clunk");return
	var throw: float = spec.throw
	var goal := _follow(id,lv.theta,-throw,throw)
	if grab.latched!=0:goal = grab.latched*throw
	# One direction per grab: once thrown, the lever won't cross centre.
	if grab.side!=0:goal = maxf(goal,0.0) if grab.side>0 else minf(goal,0.0)
	var direction := int(signf(goal))
	if direction!=0 and absf(goal)>throw*DEAD*.5:
		var refusal: String = machine.kit_error(id,direction)
		if not refusal.is_empty():
			goal = clampf(goal,-3.0,3.0)
			if absf(lv.theta)>=2.9:_refuse(id,direction,refusal)
	lv.theta = move_toward(lv.theta,goal,rad_to_deg(_cap(id,spec.length))*delta)
	var d: float = lv.theta/throw
	if absf(d)>DEAD and grab.side==0:grab.side = int(signf(d))
	if absf(d)>=.97 and grab.latched==0:grab.latched = int(signf(d));_play(id,"clunk",-8)
	var want: float = signf(d)*pow((absf(d)-DEAD)/(1-DEAD),1.5) if absf(d)>DEAD else 0.0
	lv.rate = move_toward(lv.rate,want,delta/(.25 if absf(want)>absf(lv.rate) else .3))
	machine.kit_rate(id,lv.rate)
	if machine.kit_status(id)=="stop":
		# At a stop the machine halts and the lever kicks back: grab again to go on.
		lv.rate = 0.0;machine.kit_rate(id,0.0);grab.spent = true;_play(id,"clunk")

# --- selector: notch to notch through its gate; the machine drives on release.
func _selector_tick(id: String, delta: float) -> void:
	var spec: Dictionary = specs[id];var lv: Dictionary = live[id]
	var angles: Array = spec.notches.map(func(n):return float(n.angle))
	var goal := _follow(id,lv.theta,angles.min(),angles.max())
	# A locked notch blocks the lever at the gate edge.
	var current: int = _nearest_notch(id,lv.theta)
	for k in angles.size():
		if k==current or machine.kit_error(id,k+1).is_empty():continue
		var edge: float = lerpf(angles[current],angles[k],.45)
		if (angles[k]>angles[current] and goal>edge) or (angles[k]<angles[current] and goal<edge):
			goal = edge
			if absf(lv.theta-edge)<1.0:_refuse(id,k+1,machine.kit_error(id,k+1))
	var before := _nearest_notch(id,lv.theta)
	lv.theta = move_toward(lv.theta,goal,rad_to_deg(_cap(id,spec.length))*delta)
	if _nearest_notch(id,lv.theta)!=before:_play(id,"clunk",-6)

func _nearest_notch(id: String, theta: float) -> int:
	var best := 0
	var notches: Array = specs[id].notches
	for k in notches.size():
		if absf(float(notches[k].angle)-theta)<absf(float(notches[best].angle)-theta):best = k
	return best

func _selector_release(id: String) -> void:
	var lv: Dictionary = live[id]
	var notches: Array = specs[id].notches
	var notch := -1
	for k in notches.size():
		if not machine.kit_error(id,k+1).is_empty():continue
		if notch<0 or absf(float(notches[k].angle)-lv.theta)<absf(float(notches[notch].angle)-lv.theta):notch = k
	if notch<0:return
	var error: String = machine.kit_select(id,notch)
	if not error.is_empty():_refuse(id,notch+1,error)

# --- toggle: heavier as the pad meets the work, then over centre it snaps.
func _toggle_tick(id: String, delta: float) -> void:
	var spec: Dictionary = specs[id];var lv: Dictionary = live[id]
	var open: float = spec.get("open",0.0);var closed: float = spec.get("closed",90.0)
	var goal := inverse_lerp(open,closed,_follow(id,lerpf(open,closed,lv.p),minf(open,closed),maxf(open,closed)))
	var closing: bool = grab.closing
	var direction := 1 if closing else -1
	var refusal: String = machine.kit_error(id,direction)
	var rest := 0.0 if closing else 1.0
	if not refusal.is_empty():
		goal = clampf(goal,rest-.035,rest+.035)
		if absf(lv.p-rest)>=.03:_refuse(id,direction,refusal)
	# Light to 60%, up to 2.5x by 80% (the pad meets the work); opening is 2.5x until it breaks.
	var stiff := 1.0
	if closing and lv.p>.6:stiff = lerpf(1.0,2.5,clampf((lv.p-.6)/.2,0,1))
	elif not closing and lv.p>TOGGLE_BREAK:stiff = 2.5
	var arc := deg_to_rad(absf(closed-open))*float(spec.get("length",.38))
	lv.p = move_toward(lv.p,goal,_cap(id,1.0)/stiff/maxf(.05,arc)*delta*1.0)
	if closing and lv.p>=TOGGLE_SNAP and refusal.is_empty():
		var error: String = machine.kit_set(id,true)
		if error.is_empty():lv.p = 1.0;_play(id,"snap");grab.spent = true
		else:lv.p = 0.0;_refuse(id,direction,error);grab.spent = true
	elif not closing and lv.p<=TOGGLE_BREAK and refusal.is_empty():
		# Broken over centre, it springs open (posed from the machine's state).
		var error: String = machine.kit_set(id,false)
		if error.is_empty():_play(id,"snap",-4);grab.spent = true
		else:lv.p = 1.0;_refuse(id,direction,error);grab.spent = true

# --- wheel: you are the motor; the view holds while mouse circles turn it.
## Spin input from desktop input: mouse motion while E holds a wheel.
func drag(action: String, motion: Vector2, _reset: bool = false) -> void:
	var id := action.trim_prefix("kit:")
	if held_id()==id and own.has(id) and not grab.get("spent",false):own[id].drag(motion);return
	if held_id()!=id or grab.get("spent",false) or not grab.has("cursor"):return
	var travel := circle_travel(grab,motion)
	grab.input = float(grab.input)+travel

static func linear(progress: float, motion: Vector2, direction: Vector2, pixels: float) -> float:
	return clampf(progress+motion.dot(direction)/pixels,0.0,1.0)

static func circle_travel(gesture: Dictionary, motion: Vector2) -> float:
	# The turn is the rotation of the mouse's own heading, so one circle of any
	# size anywhere on screen is one turn (screen y points down: a heading
	# turning positive is clockwise as you see it). Motion gathers until it is
	# 2 px long, so a jittery hand reads as a heading, not noise.
	gesture.idle = 0.0
	var pending: Vector2 = gesture.get("pending",Vector2.ZERO)+motion
	if pending.length()<2.0:gesture.pending = pending;return 0.0
	gesture.pending = Vector2.ZERO
	var heading: float = pending.angle()
	# A heading flipping more than 120° is a reversal (a wiggle), not a turn.
	var travel := 0.0
	if gesture.has("heading"):
		var turned: float = wrapf(heading-float(gesture.heading),-PI,PI)
		if absf(turned)<deg_to_rad(120.0):travel = turned
	gesture.heading = heading
	return travel

func _wheel_tick(id: String, delta: float) -> void:
	var spec: Dictionary = specs[id];var lv: Dictionary = live[id]
	var turn: float = grab.input;grab.input = 0.0
	# A pause (a sixth of a second without circling) starts a fresh gesture: the
	# next stroke's heading is not counted against the last one's.
	grab.idle = float(grab.get("idle",0.0))+delta
	if grab.idle>.16:grab.erase("heading");grab.pending = Vector2.ZERO
	var per_rad: float = float(spec.units_per_turn)/TAU
	var sense: float = spec.get("clockwise",1.0)
	var value: float = machine.kit_value(id)
	var limits: Array = spec.get("range",[-INF,INF])
	# Spinning faster than a turn a second scales up, to 4x at 2.5 turns a second.
	lv.rate = lerpf(lv.rate,absf(turn)/maxf(delta,.001)/TAU,clampf(delta*8,0,1))
	var gain := 1.0+3.0*clampf((lv.rate-1.0)/1.5,0,1)
	var step := turn*gain*per_rad*sense
	var direction := int(signf(step))
	if direction!=0:
		# Half again as stiff over the last stretch before an end (`stiff`, default 5%).
		var span: float = absf(float(limits[1])-float(limits[0])) if limits.size()==2 and is_finite(float(limits[0])) and is_finite(float(limits[1])) else 1.0
		var ahead: float = float(limits[1]) if direction>0 else float(limits[0])
		if absf(ahead-value)<float(spec.get("stiff",span*.05)):step /= 1.5
		var refusal: String = machine.kit_error(id,direction)
		if not refusal.is_empty():
			# Ten degrees of free play, then it clacks.
			lv.target = clampf(lv.target+step,value-WHEEL_PLAY*per_rad,value+WHEEL_PLAY*per_rad)
			if absf(lv.target-value)>=WHEEL_PLAY*per_rad*.95:_refuse(id,direction,refusal)
			_wheel_pose(id);return
	var target: float = lv.target+step
	# The wheel never gets far ahead of the screw (a quarter turn at most): it
	# turns as the member moves, and spinning faster than it can go feels heavy.
	var lead: float = maxf(WHEEL_SLACK,TAU/4)*per_rad
	target = clampf(target,value-lead,value+lead)
	if limits.size()==2:
		var clamped := clampf(target,float(limits[0]),float(limits[1]))
		if clamped!=target and not is_equal_approx(lv.target,clamped):_play(id,"clunk")
		elif clamped!=target and absf(step)>0 and absf(value-clamped)<.0005 and grab.get("bumped",0.0)<=0:_play(id,"thud",-6);grab.bumped = .4
		target = clamped
	grab.bumped = maxf(0.0,float(grab.get("bumped",0.0))-delta)
	# A detent holds the member until the wheel is pushed on through it.
	var resting := false
	for detent in spec.get("detents",[]):
		var at := float(detent)
		if absf(value-at)<=.0005:
			resting = true
			if direction==0:continue
			grab.push = float(grab.push)+absf(step)/per_rad
			if grab.push<WHEEL_BREAKOUT:target = at
			elif grab.push-absf(step)/per_rad<WHEEL_BREAKOUT:_play(id,"tick",2)
		elif (value<at and target>at) or (value>at and target<at):
			target = at;grab.push = 0.0;resting = true
			if not is_equal_approx(lv.target,at):_play(id,"clunk",-4)
	if not resting:grab.push = 0.0
	lv.target = target
	machine.kit_goal(id,target)
	_wheel_pose(id)

## Ratchet ticks every eighth of a turn of the wheel.
func _wheel_pose(id: String) -> void:
	var spec: Dictionary = specs[id];var lv: Dictionary = live[id]
	var angle: float = lv.target/(float(spec.units_per_turn)/TAU)*float(spec.get("clockwise",1.0))
	if floori(angle/(TAU/8))!=floori(lv.angle/(TAU/8)):_play(id,"tick",-2)
	lv.angle = angle

# --- grab handle: the part follows the hand along its path; locks click.
func _grab_tick(id: String, delta: float) -> void:
	var spec: Dictionary = specs[id]
	var path: Array = spec.path
	var local: Vector3 = parts[id].root.global_transform.affine_inverse()*hand()
	var total := 0.0;var lengths: Array = []
	for k in path.size()-1:lengths.append((path[k] as Vector3).distance_to(path[k+1]));total += lengths[k]
	var best := INF;var goal := 0.0;var walked := 0.0
	for k in path.size()-1:
		var a: Vector3 = path[k];var b: Vector3 = path[k+1]
		var u := clampf((local-a).dot(b-a)/maxf(.0001,(b-a).length_squared()),0,1)
		var d := local.distance_to(a.lerp(b,u))
		if d<best:best = d;goal = (walked+u*lengths[k])/maxf(.0001,total)
		walked += lengths[k]
	var value: float = machine.kit_value(id)
	# Where the hand is on the path, before the weight's speed cap: a machine
	# with a latch (a brace's snap zone) tells a wavering hand from a pull.
	grab["want"] = goal
	var direction := int(signf(goal-value)) if absf(goal-value)>.002 else 0
	if direction!=0:
		var refusal: String = machine.kit_error(id,direction)
		if not refusal.is_empty():
			# 2-3 mm of play from where it stopped, then the clack.
			if not grab.has("anchor"):grab.anchor = value
			goal = clampf(goal,float(grab.anchor)-.003/total,float(grab.anchor)+.003/total);_refuse(id,direction,refusal)
		else:grab.erase("anchor")
	var cap: float = (float(WEIGHT.get(str(spec.weight),.6))/maxf(.05,total)) if spec.weight!="heavy" else .3
	var next := move_toward(value,goal,cap*delta)
	machine.kit_goal(id,next)
	var lock = spec.get("lock",null)
	if lock!=null and absf(next-float(lock))<.01 and absf(value-float(lock))>=.01:_play(id,"clunk")
	elif (next<=0.0 or next>=1.0) and absf(value-next)>.0005 and next!=float(spec.get("quiet_end",-1.0)):_play(id,"thud",-6)
	elif absf(next-value)>.001:_play(id,"scrape",-14)

# ------------------------------------------------------------------ posing
func _physics_process(delta: float) -> void:
	if game==null or (game.get("paused")==true):return
	clock += delta
	for id in specs:
		if held_id()==id and not grab.get("spent",false):_pose_held(id)
		else:
			_ease_rest(id,delta)
		_lamp(id)
		_hum(id,delta)

## While held, the handle shows the hand's pose (the wheel: the turned angle).
func _pose_held(id: String) -> void:
	var spec: Dictionary = specs[id];var lv: Dictionary = live[id];var record: Dictionary = parts[id]
	match str(spec.type):
		"jog":record.arm.basis = Basis(Vector3.BACK,-deg_to_rad(lv.theta))
		"selector":
			record.arm.basis = Basis(Vector3.BACK,-deg_to_rad(lv.theta))
			_seat(id,float(record.lift),get_physics_process_delta_time())
		"toggle":_pose_toggle(id)
		"wheel":
			record.arm.basis = Basis(Vector3.BACK,-lv.angle)
			# The grip ring rides the spinner knob as the wheel turns.
			if game.get("hud")!=null and game.hud.has_method("show_grip"):
				var spinner: Vector3 = record.grip.global_transform*Vector3(0,WHEEL_RIM,WHEEL_SPINNER)
				game.hud.show_grip(game.camera.unproject_position(spinner))
		"grab":record.arm.position = _path_point(id,float(machine.kit_value(id)))
		_:own[id].pose(get_physics_process_delta_time())

## A toggle's handle and the clamp arms it drives (the machine's kit_pose),
## posed only when its throw changed.
func _pose_toggle(id: String) -> void:
	var spec: Dictionary = specs[id];var lv: Dictionary = live[id]
	if is_equal_approx(float(lv.get("posed",-1.0)),float(lv.p)):return
	lv.posed = lv.p
	parts[id].arm.basis = Basis(Vector3.BACK,-deg_to_rad(lerpf(float(spec.get("open",0.0)),float(spec.get("closed",90.0)),lv.p)))
	_pose_linkage(parts[id],lv.p)
	if machine.has_method("kit_pose"):machine.kit_pose(id,lv.p)

## Let go: a jog lever springs to centre and its machine ramps down; a
## selector shows its notch; a toggle springs to its state; a wheel, a grab
## handle, a ring and a chain stay with their machine.
func _ease_rest(id: String, delta: float) -> void:
	var spec: Dictionary = specs[id];var lv: Dictionary = live[id];var record: Dictionary = parts[id]
	match str(spec.type):
		"jog":
			if absf(lv.rate)>0:
				lv.rate = move_toward(lv.rate,0.0,delta/.3)
				machine.kit_rate(id,lv.rate)
			lv.theta = move_toward(lv.theta,0.0,float(spec.throw)/.15*delta)
			record.arm.basis = Basis(Vector3.BACK,-deg_to_rad(lv.theta))
		"selector":
			var notch: int = clampi(int(machine.kit_value(id)),0,spec.notches.size()-1)
			lv.theta = move_toward(lv.theta,float(spec.notches[notch].angle),120.0*delta)
			record.arm.basis = Basis(Vector3.BACK,-deg_to_rad(lv.theta))
			_seat(id,0.0 if is_equal_approx(lv.theta,float(spec.notches[notch].angle)) else float(record.lift),delta)
		"toggle":
			lv.p = move_toward(lv.p,1.0 if _closed(id) else 0.0,delta/.2)
			_pose_toggle(id)
		"wheel":
			lv.target = float(machine.kit_value(id))
			_wheel_pose(id)
			record.arm.basis = Basis(Vector3.BACK,-lv.angle)
		"grab":record.arm.position = _path_point(id,float(machine.kit_value(id)))
		_:own[id].pose(delta)

## A selector's lever leans out of its notch into the slot (the record's
## `lift`, toward the operator) while held or on its way, and seats back
## upright in the notch it rests at.
func _seat(id: String, goal: float, delta: float) -> void:
	if parts[id].has("lower"):parts[id].lower.arm.basis = parts[id].arm.basis
	var lv: Dictionary = live[id]
	if is_equal_approx(float(lv.seat),goal):return
	lv.seat = move_toward(float(lv.seat),goal,90.0*delta)
	(parts[id].seat as Node3D).basis = Basis(Vector3.RIGHT,deg_to_rad(float(lv.seat)))

func _pose_rest(id: String, _instant: bool) -> void:
	var lv: Dictionary = live[id]
	match str(specs[id].type):
		"toggle":lv.p = 1.0 if _closed(id) else 0.0
		"wheel":lv.target = float(machine.kit_value(id));lv.angle = lv.target/(float(specs[id].units_per_turn)/TAU)*float(specs[id].get("clockwise",1.0))
	_ease_rest(id,0.0)

func _path_point(id: String, param: float) -> Vector3:
	var path: Array = specs[id].path
	var total := 0.0
	for k in path.size()-1:total += (path[k] as Vector3).distance_to(path[k+1])
	var left := clampf(param,0,1)*total
	for k in path.size()-1:
		var length := (path[k] as Vector3).distance_to(path[k+1])
		if left<=length or k==path.size()-2:return (path[k] as Vector3).lerp(path[k+1],clampf(left/maxf(.0001,length),0,1))
		left -= length
	return path.back()

func _closed(id: String) -> bool:return float(machine.kit_value(id))>=.5

## The toggle handle's travel 0 (open) .. 1 (closed), for machines that pose
## their clamp arms with it; at rest it is the machine's own state.
func param(id: String) -> float:return float(live[id].p) if specs[id].type=="toggle" else float(live[id].theta)

func _lamp(id: String) -> void:
	var record: Dictionary = parts[id]
	if record.lamp==null:return
	var state: int = machine.kit_lamp(id)
	if state==record.lamp_state:return
	record.lamp_state = state
	record.lamp.material_override = mat(GREEN if state>0 else (RED if state<0 else LAMP_OFF),state!=0)

## The hydraulic hum follows the machine speed of a handle that drives by rate.
func _hum(id: String, _delta: float) -> void:
	if not specs[id].type in ["jog","ride","press"]:return
	var player: AudioStreamPlayer3D = parts[id].players.hum
	var rate: float = absf(live[id].rate)
	var running: bool = rate>.01 and machine.kit_lamp(id)>=0
	if running and not player.playing:player.play()
	elif not running and player.playing:player.stop()
	if running:player.volume_db = lerpf(-24.0,-8.0,rate);player.pitch_scale = lerpf(.7,1.25,rate)

## One-shots are rate-limited per control so a held stop does not machine-gun.
func _play(id: String, sound: String, volume: float = 0.0, pitch: float = 1.0) -> void:
	var record: Dictionary = parts[id]
	if clock-float(record.played.get(sound,-1.0))<(.03 if sound=="tick" else .09):return
	record.played[sound] = clock
	live[id].cue[sound] = int(live[id].cue.get(sound,0))+1
	var player: AudioStreamPlayer3D = record.players.one
	player.stream = RigSounds.stream(sound);player.volume_db = volume;player.pitch_scale = pitch;player.play()

## How many times each sound has played on a control (tests read this).
func cues(id: String) -> Dictionary:return live[id].cue
