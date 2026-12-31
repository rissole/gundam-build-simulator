extends CraneParticipant
## Shared bulky support and the pelvis gantry's four pin-locked hold-down hooks
## (internally "jaws": controls, manual state and saves keep that id). One
## handle stroke per hook: pull its pin, lift it 0.10 m, swing it 90° rearward
## about its post, drop the pin into its other keeper
## (design/game/leg-holder-and-gantry-grip.md). One hook moves at a time, and
## each side's aft hook works only behind its closed fore hook.
## Ownership remains in AssemblyModel throughout lift/contact/retention phases.
const Codec=preload("res://scripts/pose_codec.gd")
const Sweep=preload("res://scripts/motion_sweep.gd")
const Layout=preload("res://scripts/hangar_layout.gd")
const MANUAL_COMMANDS=["insert_pins","close_jaws","lock:yaw","lock:lean"]
const PIN_NAMES={"yaw":"twist","lean":"tilt"}
const Look=preload("res://scripts/hip_rig_look.gd")
const RigTarget=preload("res://scripts/rig_target.gd")
const Marker=preload("res://scripts/manual_cue_marker.gd")
## The waist lock pins are pin-type grab handles on the hip (rig redesign,
## hip.md §2): the twist lock's PV-303 plunger drops 0.10 m into its bore, the
## tilt lock's PV-313 pin slides 0.10 m through the cradle keyhole. Each is
## pushed home by hand and snaps over its last 15 mm; let go part-way it
## springs to its nearer end. Robot-side: no lamp.
const LOCK_KIT={"lock_yaw":"yaw","lock_lean":"lean"}
const LOCK_LABELS={"yaw":"Twist lock","lean":"Tilt lock"}
const LOCK_STROKE=.10
const LOCK_SNAP=.015
const LOCK_SPRING=4.0
## Each pin's ring when home (at its bore face) and the way it pulls out, in
## its lock's frame.
const LOCK_HOME={"yaw":Vector3(0,.06,0),"lean":Vector3.ZERO}
const LOCK_OUT={"yaw":Vector3.UP,"lean":Vector3.RIGHT}
## The chest trips and the chest inserts wait for both legs (2026-12-20).
const LEGS_FIRST="Secure both legs"
## The core's inserts wait for the chest on the waist, the backpack's inserts and
## trip for the core in the chest, and a core lifts only once it is built.
const CHEST_FIRST="Bolt the chest down"
const CORE_UNBUILT="Finish the power core"
const SHELL_FIRST="Finish the core shell"
## Hook stroke: 0 closed (pin in, hook on the horn top) → 1 open. The pin
## sits 0.05 m in a keeper lug and withdraws 0.07 m, 0.02 m clear of it.
const HOOK_LIFT=.10
const HOOK_PIN=.07
const HOOK_SWING=PI/2
const LEVER_SWING=PI/3
var blockout: Node3D
## The heavy module rig's drawn structure; blockout keeps its solids.
var look:=Look.new()
var template="pelvis"
var height: float=0.0
var goal: float=0.0
var moving=false
var source_release: float=0.0
var jaw_groups: Array[String]=[]
var jaws: Array[float]=[1,1,1,1]
var jaw_goals: Array[float]=[1,1,1,1]
var locks={"yaw":false,"lean":false}
## Each pin's lock frame (on the hip), and where its pin is while a hand
## moves it: 0 home .. 1 out.
var lock_roots: Dictionary={}
var lock_p={"yaw":1.0,"lean":1.0}
var kit: RigControls
var ghost: Node3D
var buttons: Array[Dictionary]=[]
## The rig panel post: out of the hangar (hidden, no collision) until it has
## a key to offer (decision B9: INSERT once both legs dock).
var rig_panel: Node3D

func setup(workshop: Node3D, geometry: Node3D) -> void:
	game=workshop;blockout=geometry;spec=geometry.spec.bulky_fixture;equipment_id="module_supports"
	for id in blockout.groups:
		if id.begins_with("gantry_jaw_") and blockout.spec.groups[id].get("joint","")=="clamp":jaw_groups.append(id)
	hardware=blockout.rids_for_groups(["bulky_fixture"]+jaw_groups)
	look.heavy_rig(blockout)
	for id in blockout.pieces:
		if (id.begins_with("gantry_bearing_") or id.begins_with("gantry_arm_") or id.begins_with("gantry_jaw_")) and blockout.pieces[id].has("body"):hardware.append(blockout.pieces[id].body.get_rid())
	var panel=Node3D.new();add_child(panel);panel.position=AssemblyRuntime.vec(spec.panel);rig_panel=panel
	game.box(panel,Vector3(0,.65,0),Vector3(.14,1.3,.7),game.material(Color("263a43")),true)
	# Decision B9 (2026-12-23): the rig's UP/STOP/DOWN keys are cut (nothing
	# in the demo moves the rig by hand; advance/return stay for request()).
	var insert_button=preload("res://scripts/equipment_button.gd").make(game,panel,Vector3(-.10,.90,0),"INSERT",-PI/2)
	buttons.append(control_entry(insert_button,"template:chest","Cycle contact inserts",.15,{"cycle_templates":true}))
	preload("res://scripts/primitives.gd").plate(panel,"HEAVY MODULE RIG",Vector3(-.07,1.16,0),.60,-PI/2)
	kit=RigControls.new();add_child(kit);kit.setup(game,self)
	for key in locks:
		var root=Node3D.new();root.name="Waist_"+key+"_lock";game.runtime.node("pelvis").add_child(root);root.position=AssemblyRuntime.vec(spec.locks[key])
		lock_roots[key]=root
		kit.add({"id":"lock_"+key,"type":"grab","form":"pin","label":LOCK_LABELS[key],"mount":root,"at":LOCK_HOME[key],
			"path":[Vector3.ZERO,LOCK_OUT[key]*LOCK_STROKE],"weight":"light","lock":0.0,"radius":.1,"manual_command":"lock:"+key,
			"allowed":[game.runtime.node("pelvis")],"allow_body_hit":true,"stand_fn":_lock_stand.bind("lock_"+key)})
	ghost=RigTarget.new(game.runtime);game.add_child(ghost)
	game.model.changed.connect(_sync_locks)
	game.model.changed.connect(_sync_keys)
	_sync_keys()
	_pose()

func controls() -> Array[Dictionary]:
	var result: Array[Dictionary]=[]
	for entry in buttons:
		# Decision B9 (2026-12-23): the insert selector shows once both legs dock.
		if entry.get("cycle_templates",false) and not _legs_docked():continue
		var current=entry.duplicate();current.point=current.node.global_position
		if current.get("cycle_templates",false):
			current.action="template:"+next_template()
			current.label=manual_subject({"command":current.action})+": "+command_label(current.action)+" (now: "+template_label(template)+")"
		result.append(current)
	for index in range(4):
		var piece: Dictionary=blockout.pieces[jaw_groups[index]+"_handle"]
		var handle: MeshInstance3D=piece.visual
		var pending=not is_equal_approx(jaws[index],jaw_goals[index])
		result.append(control_entry(handle,"stop" if moving and pending else "jaw:"+str(index),"Gantry: "+("Stop" if moving and pending else "Resume" if pending else "Close" if jaws[index]>.5 else "Open")+" hold-down hook",.28,{"point":handle.global_position,"allowed":[piece.body],"allow_body_hit":true}))
	for key in locks:
		if not lock_roots[key].visible:continue
		var pin: Dictionary=kit.entry_for("lock_"+key)
		if not pin.is_empty():result.append(pin)
	return result

## What a module's inserts, and its trip to the rig, wait for on the robot.
func order_error(identity: String) -> String:
	match identity:
		"chest":return "" if legs_secured() else LEGS_FIRST
		"core":return "" if game.model.milestone("pelvis","chest_secured") else CHEST_FIRST
		"backpack":
			if game.model.assemblies.power_core.parent!="chest":return "Power core first"
			if not game.model.milestone("power_core","built"):return CORE_UNBUILT
			var door_error := _door_error()
			if not door_error.is_empty():return door_error
			var dock=game.equipment.get_equipment("core_guide")
			if dock==null or dock.secured():return ""
			return "Connect the power core" if dock.retained() else "Fasten the core bolts"
	return ""

## The inserts INSERT offers: a chest or core taken off again comes first, then the
## next module still to go through the rig. One that waits stays offered, and
## its prompt says what for.
func next_template() -> String:
	var names: Array=spec.templates.keys();var at: int=names.find(template)
	for name in ["chest","core"]:
		if names.find(name)<at and not _delivered(name):return name
	for step in range(1,names.size()):
		var name: String=names[(at+step)%names.size()]
		if not _delivered(name):return name
	return names[(at+1)%names.size()]

## Whether a module is done with the rig: on the robot, and bolted where a later
## module waits for that.
func _delivered(identity: String) -> bool:
	match identity:
		"pelvis":return _location()=="support:"+spec.receiver_support
		"chest":return game.model.milestone("pelvis","chest_secured")
		"core":return order_error("backpack").is_empty()
	return game.model.assemblies[identity].parent!=""

func _legs_docked() -> bool:
	return ["left_leg","right_leg"].all(func(leg):return game.model.assemblies.has(leg) and game.model.assemblies[leg].parent=="pelvis")

## The panel shows only the keys it offers, and stands only once it offers
## one: hidden, its post and sign are also out of the physics world.
func _sync_keys() -> void:
	var docked: bool=_legs_docked()
	for entry in buttons:
		if entry.get("cycle_templates",false):entry.node.visible=docked
	if rig_panel!=null and rig_panel.visible!=docked:
		rig_panel.visible=docked
		rig_panel.process_mode=Node.PROCESS_MODE_INHERIT if docked else Node.PROCESS_MODE_DISABLED

static func template_commands(names) -> Array:
	var result: Array=[]
	for name in names:result.append("template:"+str(name))
	return result
static func template_label(identity: String) -> String:
	return "hip assembly" if identity=="pelvis" else identity.replace("_"," ")

func manual_control_actions(objective: Dictionary) -> Array:
	var command := str(objective.get("command",""))
	var result: Array = []
	if command=="insert_pins":
		for key in locks:
			if not locks[key]:result.append("lock:"+str(key))
	elif command=="close_jaws":
		# A stopped stroke is resumed before any other hook moves, and an aft
		# hook follows its fore hook home (hook_order_error).
		var hooks: Array=range(jaws.size())
		var stopped: Array=hooks.filter(func(i):return not moving and not is_equal_approx(jaws[i],jaw_goals[i]))
		for i in (stopped if not stopped.is_empty() else hooks):
			if not _jaw_closed(i) and (not is_aft_hook(i) or _hook_home(i-1,0.0)):result.append("jaw:"+str(i))
	elif command.begins_with("lock:") and locks.has(command.get_slice(":",1)) and not locks[command.get_slice(":",1)]:
		# One waist lock's own row (the yaw lock, the lean cradle): its pin.
		result.append(command)
	elif command.begins_with("template:") and command.get_slice(":",1)!=template:
		# INSERT, whatever set it offers next, until the wanted set is on.
		for entry in controls():
			if entry.get("cycle_templates",false):result.append(entry.action)
	return result

## Slot state gates: what each control leaves in manual_state().
func action_effect(action: String) -> Dictionary:
	if action.begins_with("kit:") and LOCK_KIT.has(action.trim_prefix("kit:")):action="lock:"+LOCK_KIT[action.trim_prefix("kit:")]
	if action.begins_with("template:"):return {"template":action.get_slice(":",1)}
	if action.begins_with("lock:") and locks.has(action.get_slice(":",1)):
		var key := action.get_slice(":",1)
		return {"pins":locks.values().count(true)+(-1 if locks[key] else 1),key:not locks[key]}
	if action.begins_with("jaw:"):
		var index := action.get_slice(":",1).to_int()
		if index >= 0 and index < jaws.size():return {"jaws_closed":_closed_jaws()+(-1 if _jaw_closed(index) else 1)}
	return {}
func neutral_action(action: String) -> bool:return action in ["stop","advance","return"]

func manual_commands() -> Array:
	var result: Array=MANUAL_COMMANDS.duplicate()
	if spec is Dictionary and spec.has("templates"):result.append_array(template_commands(spec.templates.keys()))
	return result
func command_label(action: String, _task: String="") -> String:
	if action.begins_with("template:"):return "Press INSERT to fit the "+template_label(action.get_slice(":",1))+" supports"
	if action.begins_with("lock:"):return "push it in"
	match action:
		"insert_pins":return "Insert both lock pins"
		"close_jaws":return "Close the hold-down hooks"
	return ""
func manual_subject(objective: Dictionary) -> String:
	var command := str(objective.get("command",""))
	if command.begins_with("template:"):return "Heavy module rig"
	if command.begins_with("lock:"):return str(LOCK_LABELS.get(command.get_slice(":",1),""))
	match command:
		"insert_pins":return "Waist"
		"close_jaws":return "Gantry"
	return ""
func manual_state() -> Dictionary:return {"template":template,"pins":locks.values().count(true),"yaw":locks.yaw,"lean":locks.lean,"jaws_closed":_closed_jaws()}
func manual_effect(objective: Dictionary) -> Dictionary:
	var command := str(objective.get("command",""))
	if command.begins_with("template:"):return {"template":command.get_slice(":",1)}
	if command.begins_with("lock:") and locks.has(command.get_slice(":",1)):return {command.get_slice(":",1):true}
	match command:
		"insert_pins":return {"pins":locks.size()}
		"close_jaws":return {"jaws_closed":jaws.size()}
	return {}
func manual_count(objective: Dictionary) -> Vector2i:
	match objective.get("command",""):
		"insert_pins":return Vector2i(locks.values().count(true),locks.size())
		"close_jaws":return Vector2i(_closed_jaws(),jaws.size())
	return Vector2i(-1,-1)
func _closed_jaws() -> int:
	var count=0
	for i in jaws.size():
		if _jaw_closed(i):count+=1
	return count
## For the manual a jaw is closed once it starts closing (user decision,
## 2026-12-19). A stopped or obstructed jaw is not; support_secured() still
## needs every jaw fully home.
func _jaw_closed(index: int) -> bool:
	return jaw_goals[index]==0 and (jaws[index]<=.0001 or (moving and jaws[index]<1))

## Hook order (gantry grip): open, a fore hook's finger lies over its aft
## hook's at the aft hook's lifted height, so the two would pass through each
## other. An aft hook moves only while its fore hook is home closed; a fore hook
## opens only while its aft hook is home open. Hooks are left fore, left aft,
## right fore, right aft (jaw_groups order; gantry_grip_test checks it).
## Players read fore/aft as front/back (user decision, 2026-12-22).
static func is_aft_hook(index: int) -> bool:return index%2==1
func _hook_home(index: int, stroke: float) -> bool:
	return is_equal_approx(jaws[index],stroke) and is_equal_approx(jaw_goals[index],stroke)
func hook_order_error(index: int, opening: bool) -> String:
	var side:="left" if index<2 else "right"
	if is_aft_hook(index):return "" if _hook_home(index-1,0.0) else ask("jaw:"+str(index-1),"Close the %s front hook"%side)
	if opening and not _hook_home(index+1,1.0):return ask("jaw:"+str(index+1),"Open the %s back hook"%side)
	return ""

func _location(model: AssemblyModel=null) -> String:return (game.model if model==null else model).assemblies.pelvis.location

## Pelvis work done at the gantry: filled slots outside the rig build
## (milestones.rig_built and the crossbeam root). The hip is built on the rig,
## so rig slots never count as gantry construction (hip-build-design.md).
func gantry_work_fitted(model: AssemblyModel=null) -> bool:
	var m: AssemblyModel=game.model if model==null else model
	var slots: Dictionary=m.assemblies.pelvis.slots
	for sid in _gantry_slots():
		if not str(slots[sid]).is_empty():return true
	return false

## Pelvis slots outside the rig build and its root, computed once.
var _gantry_slot_ids: Array=[]
func _gantry_slots() -> Array:
	if _gantry_slot_ids.is_empty():
		var definition: Dictionary=game.runtime.definition("pelvis")
		var rig: Dictionary={definition.get("root_slot",""):true}
		for sid in definition.milestones.get("rig_built",[]):rig[sid]=true
		_gantry_slot_ids=definition.slots.keys().filter(func(sid):return not rig.has(sid))
	return _gantry_slot_ids

## The hip finished on the rig: every rig slot and both mounted waist stacks.
func rig_built(model: AssemblyModel=null) -> bool:
	var m: AssemblyModel=game.model if model==null else model
	return m.milestone("pelvis","rig_built") and m.milestone("yaw","rig_ready") and m.milestone("lean","rig_ready")

## The physical lock parts a waist lock pin needs: the yaw lock, or the lean
## pin with the cradle seated over it.
func lock_fitted(key: String) -> bool:
	if key=="yaw":return not str(game.model.assemblies.pelvis.slots.get("yaw_lock","")).is_empty()
	return game.model.assemblies.has("yaw") and game.model.assemblies.yaw.parent=="pelvis" and not str(game.model.assemblies.yaw.slots.lean_pin).is_empty() and not str(game.model.assemblies.yaw.slots.cradle).is_empty()
func waist_ready(state: Dictionary={}) -> bool:
	var values: Dictionary=locks if state.is_empty() else state.locks
	return values.yaw and values.lean
func support_secured(assembly: String="pelvis", model: AssemblyModel=null, state: Dictionary={}) -> bool:
	var m: AssemblyModel=game.model if model==null else model
	if m.assemblies[assembly].location=="support:bulky_fixture":return (source_release if state.is_empty() else state.source_release)==0
	if assembly=="chest_base":
		return m.assemblies.chest_base.parent=="pelvis" and m.milestone("pelvis","chest_secured") and support_secured("pelvis",m,state)
	if assembly!="pelvis":return false
	var values: Array=jaws if state.is_empty() else state.jaws
	return _location(model)=="support:"+spec.receiver_support and values.all(func(value):return is_zero_approx(value)) and waist_ready(state)

## The hip seated on its gantry bearings, hooks closed and waist pins in. Unlike
## support_secured(), the hip clamped on the heavy module rig does not count.
func gantry_secured() -> bool:
	return _location()=="support:"+spec.receiver_support and support_secured()

## Both legs mounted at the hip with their retention and hip lock pins, as the
## leg rig needs before it lets go of a leg.
func legs_secured() -> bool:
	var controls=game.equipment.get_equipment("captive_controls")
	for leg in ["left_leg","right_leg"]:
		if not game.model.milestone("pelvis",leg+"_secured") or controls==null or not controls.group_ready(leg+"_neutral"):return false
	return true

func _door_error() -> String:
	var controls: Node = game.equipment.get_equipment("core_controls")
	if not controls.made.has(controls.CLOSED):return "Shut the door"
	return "" if controls.made.has(controls.LOCKED) else "Throw the door lever"

## Only the pickup waits for the shell. The core's inserts are needed to
## build it, and a load already lifted must still be able to come back.
func start_error(assembly: String) -> String:
	if assembly=="power_core":
		if not game.model.milestone("power_core","ready"):return SHELL_FIRST
		return _door_error()
	return order_error("chest" if assembly=="chest_base" else assembly) if assembly in ["chest_base","backpack"] else ""

func receiving_error(assembly: String="pelvis", destination: String="pelvis_gantry") -> String:
	if destination=="core_saddles":
		if template!="core":return ask("template:core","Press INSERT")
		return clamps_error(assembly)
	if destination=="bulky_fixture":
		var occupant=game.model.support_occupant("bulky_fixture")
		if not occupant.is_empty() and occupant!=assembly:return game.model.occupied_error("bulky_fixture")
		var ready:=_lowered_error("core" if assembly=="power_core" else assembly)
		if not ready.is_empty():return ready
		var shell: Node=game.equipment.get_equipment("core_saddles") if assembly=="power_core" else null
		if shell!=null and shell.lies_loose():return shell.RAIL_FIRST
		return clamps_error(assembly)
	if assembly=="chest_base":
		return "" if support_secured() else "Secure the hip"
	if assembly!="pelvis":return Refusal.WRONG_LOAD
	if _location()=="support:"+spec.receiver_support:return ""
	if not game.model.support_occupant(spec.receiver_support).is_empty():return game.model.occupied_error(spec.receiver_support)
	if moving or not jaws.all(func(value):return is_equal_approx(value,1)):return "Open all four hooks"
	return ""

## The rig at its pickup stop with `assembly`'s inserts; INSERT itself works only down there.
func _lowered_error(assembly: String) -> String:
	if moving:return Refusal.MOVING
	if height!=0:return ask("return","Lower the heavy module rig")
	return "" if template==assembly else ask("template:"+next_template(),"Wrong inserts: press INSERT")

func source_error(assembly: String="pelvis") -> String:
	var ready:=_lowered_error("core" if assembly=="power_core" else assembly)
	if not ready.is_empty():return ready
	if assembly=="pelvis" and not rig_built():return "Finish the hip"
	if assembly=="pelvis" and not waist_ready():return "Waist lock pins first"
	if assembly=="power_core":
		var error := clamps_error(assembly)
		if not error.is_empty():return error
		return start_error(assembly)
	return clamps_error(assembly)

## The core's lid clamps stand raised and aside before the crane comes down here.
func clamps_error(assembly: String) -> String:
	var clamps=game.equipment.get_equipment("core_clamps") if assembly=="power_core" else null
	return clamps.crane_error() if clamps!=null else ""

## Asked as the crane is about to lift off the rig, before anything moves: the
## hip's jaws draw back first, toward where a person parks the mobile platform to
## work behind the rig. Not in source_error, which also picks the crane's next load.
func lift_error(assembly: String="pelvis") -> String:
	if assembly!="pelvis" or source_release!=0 or _location()!="support:"+spec.source_support:return ""
	return Refusal.move("mobile platform") if _is_platform(motion_contact(height,height,0,1,jaws,jaws).get("collider")) else ""

func _is_platform(collider: Variant) -> bool:
	var platform: Node=game.equipment.get_equipment("mobile_platform")
	return collider is Node and platform!=null and platform.is_ancestor_of(collider)

func release_error(assembly: String="pelvis") -> String:
	if assembly!="pelvis":
		if game.model.assemblies[assembly].location=="support:bulky_fixture" and source_release!=0:return "Wait for the rig clamps"
		return ""
	if not waist_ready():return "Waist lock pins first"
	if _location()=="support:"+spec.source_support and source_release!=0:return "Wait for the rig clamps"
	return ""

## The hip seated on its gantry bearings carries itself: the crane lets go and
## the rider leaves before closing the hooks (user decision, 2026-12-19).
func seat_holds(assembly: String="pelvis") -> bool:
	return assembly=="pelvis" and _location()=="support:"+spec.receiver_support and waist_ready()

func reacquire_error(assembly: String="pelvis") -> String:
	if assembly!="pelvis" and game.model.assemblies[assembly].location=="support:bulky_fixture":return source_error(assembly)
	if assembly=="chest_base":
		if game.model.milestone("pelvis","chest_secured"):return Refusal.FITTED
		return "" if support_secured() else "Hooks stay closed"
	if gantry_work_fitted():return Refusal.FITTED
	if not jaws.all(func(value):return is_equal_approx(value,1)):return "Attach all four magnets"
	return "" if waist_ready() else "Waist lock pins first"

## A connection that waits for a waist pin asks for the pin's own part while that is missing.
func gate_refusal(reason: String, _machines: Array = []) -> String:
	for key in locks:
		if not locks[key] and not lock_fitted(key) and Refusal.sends(reason,equipment_id,"state:"+key):return action_error("lock:"+key)
	return reason

func action_error(action: String) -> String:
	if game.paused:return Refusal.PAUSED
	if action.begins_with("kit:"):return kit_error(action.trim_prefix("kit:"),0)
	if action.begins_with("template:"):
		var selected=action.get_slice(":",1)
		if not spec.templates.has(selected):return "Unknown rig insert set."
		var order: String=order_error(selected)
		if not order.is_empty():return order
		var shell: Node=game.equipment.get_equipment("core_saddles")
		if shell!=null and selected!="core" and shell.on_rig():return shell.clearance_error()
		if moving or height!=0 or not game.model.support_occupant("bulky_fixture").is_empty():return "Clear the heavy module rig"
		var crane=game.equipment.get_equipment("service_crane")
		if crane.attached_count()>0 or not crane.motion.is_empty():return Refusal.crane("Park the crane")
		var clamps=game.equipment.get_equipment("core_clamps") if selected=="core" and template!=selected else null
		var place: String=clamps.place_error() if clamps!=null else ""
		if not place.is_empty():return place
		# A push of a button, done with a part in the arms too: the rail its supports are for.
		return "" if game.model.hands_occupied() else game.hands.error(equipment_id)
	if action=="stop":return ""  # a stop with nothing moving does nothing
	if action.begins_with("lock:"):
		var key=action.get_slice(":",1)
		if not locks.has(key):return "Unknown waist lock."
		if not locks[key] and not lock_fitted(key):return "Twist lock first" if key=="yaw" else "Lean cradle first"
		if moving or _location() not in ["support:"+spec.source_support,"support:"+spec.receiver_support]:return "Hip goes on first"
		if locks[key] and gantry_work_fitted():return "Lock pins stay in"
		if locks[key] and _location()=="support:"+spec.receiver_support:return "Lock pins stay in"
		var crane=game.equipment.get_equipment("service_crane")
		if crane!=null and crane.uid=="pelvis" and not crane.motion.is_empty():return "Wait for the crane"
		return game.hands.error(equipment_id)
	if action.begins_with("jaw:"):
		var index=action.get_slice(":",1).to_int()
		if index<0 or index>=4:return "Unknown hold-down hook."
		if moving:return Refusal.MOVING
		if _location()!="support:"+spec.receiver_support:return "Hip goes on first"
		# One hook moves at a time: another stopped stroke is resumed first.
		for other in jaws.size():
			if other!=index and not is_equal_approx(jaws[other],jaw_goals[other]):return "Finish the other hook"
		var pending=not is_equal_approx(jaws[index],jaw_goals[index])
		var opening: bool=jaw_goals[index]==1 if pending else jaws[index]<.5
		var order=hook_order_error(index,opening)
		if not order.is_empty():return order
		# Opening, or resuming a stopped opening stroke, needs the crane back on.
		if opening:
			var crane=game.equipment.get_equipment("service_crane")
			if crane.uid!="pelvis" or crane.attached_count()!=4 or crane.station!="receiver" or crane.raised or not crane.motion.is_empty():return "Attach all four magnets"
			if gantry_work_fitted():return "Hooks stay closed"
		return game.hands.error(equipment_id)
	if action not in ["advance","return"]:return "Unknown heavy module rig command."
	var shell: Node=game.equipment.get_equipment("core_saddles")
	if shell!=null and shell.on_rig():return shell.clearance_error()
	if moving:return "Stop the rig"
	if jaws!=jaw_goals:return "Finish the other hook"
	if source_release!=0 and not game.model.support_occupant("bulky_fixture").is_empty():return "Close the rig clamps"
	var crane=game.equipment.get_equipment("service_crane")
	if crane!=null and crane.uid==template and (crane.attached_count()>0 or not crane.motion.is_empty()):return Refusal.crane(Refusal.MAGNETS_OFF)
	if (action=="advance" and height==1) or (action=="return" and height==0):return Refusal.OTHER_WAY
	return ""

func request(action: String) -> String:
	var error=action_error(action)
	if not error.is_empty():return error
	if action.begins_with("template:"):template=action.get_slice(":",1);source_release=1
	elif action=="stop":moving=false
	elif action.begins_with("lock:"):
		var key=action.get_slice(":",1);locks[key]=not locks[key]
	elif action.begins_with("jaw:"):
		var index=action.get_slice(":",1).to_int()
		if is_equal_approx(jaws[index],jaw_goals[index]):jaw_goals[index]=0 if jaws[index]>.5 else 1
		moving=true
	else:goal=1 if action=="advance" else 0;moving=true
	blocked_reason="";_pose();return ""

## Where the rig's jaws open to: the hip's draw straight back, clear of all that
## lifts past them (hip_rig_clear_test); the later modules' rise.
func jaw_travel(hip: bool=true) -> Vector3:return AssemblyRuntime.vec(spec.hip_jaw_travel if hip else spec.jaw_travel)

func frames_at(h: float, release: float, clamps: Array) -> Dictionary:
	var frames={"bulky_frame":Transform3D(Basis.IDENTITY,Vector3(0,h*spec.height_travel,0))}
	for id in blockout.groups:
		if not id.begins_with("bulky_jaw_"):continue
		var hip: bool=blockout.spec.groups[id].parent=="bulky_insert_pelvis"
		frames[id]=blockout.authored_pose(blockout.spec.groups[id]).translated(jaw_travel(hip)*release)
	for index in range(4):frames.merge(hook_frames(jaw_groups[index],clamps[index]))
	return frames

## The hook stroke's phases: the pin comes out first and drops again last;
## between them the hook lifts, then swings rearward about its post.
static func hook_phases(stroke: float) -> Dictionary:
	return {"pin":clampf(stroke*4,0,1)-clampf(stroke*10-9,0,1),"lift":clampf(stroke*5-1.25,0,1),"swing":clampf((stroke-.45)/.45,0,1)}

## One hook's group, its captive pin and its handle lever at a stroke value.
func hook_frames(id: String, stroke: float) -> Dictionary:
	var groups: Dictionary=blockout.spec.groups
	var phase=hook_phases(stroke)
	var at=blockout.authored_pose(groups[id])
	# The finger points inboard when closed; it swings to point rearward (+Z).
	at.basis=Basis(Vector3.UP,float(groups[id].get("side",1))*HOOK_SWING*phase.swing)*at.basis
	at.origin.y+=HOOK_LIFT*phase.lift
	var frames={id:at}
	if groups.has(id+"_pin"):frames[id+"_pin"]=blockout.authored_pose(groups[id+"_pin"]).translated(Vector3.UP*HOOK_PIN*phase.pin)
	# The handle lever swings outboard, never toward the hip.
	if groups.has(id+"_lever"):
		var lever=blockout.authored_pose(groups[id+"_lever"])
		lever.basis=Basis(Vector3.BACK,float(groups[id].get("side",1))*LEVER_SWING*stroke)*lever.basis
		frames[id+"_lever"]=lever
	return frames

func source_contact(value: float, _assembly: String="pelvis") -> String:
	if is_zero_approx(value):value=0
	elif is_equal_approx(value,1):value=1
	var error=motion_error(height,height,source_release,value,jaws,jaws)
	if not error.is_empty():return error
	source_release=value;_pose();return ""

func motion_error(from_h: float,to_h: float,from_release: float,to_release: float,from_jaws: Array,to_jaws: Array) -> String:
	var contact: Dictionary=motion_contact(from_h,to_h,from_release,to_release,from_jaws,to_jaws)
	if from_release!=to_release and template=="pelvis" and _is_platform(contact.get("collider")):return Refusal.move("mobile platform")
	return contact.get("error","")

## The rig's own sweep of that move: {} when clear, else MotionSweep's contact.
func motion_contact(from_h: float,to_h: float,from_release: float,to_release: float,from_jaws: Array,to_jaws: Array) -> Dictionary:
	var ignored: Array[RID]=hardware.duplicate();Sweep.collect_rids(game.runtime.node("power_core" if template=="core" else template),ignored)
	var roots: Array=[]
	if from_h!=to_h:roots.append("bulky_frame")
	elif from_release!=to_release:
		for id in blockout.groups:
			if id.begins_with("bulky_jaw_"):roots.append(id)
	for i in range(4):
		if from_jaws[i]!=to_jaws[i]:
			roots.append(jaw_groups[i])
			if blockout.groups.has(jaw_groups[i]+"_lever"):roots.append(jaw_groups[i]+"_lever")
	var amount=maxf(absf(to_h-from_h),absf(to_release-from_release))
	for i in range(4):amount=maxf(amount,absf(to_jaws[i]-from_jaws[i]))
	if amount<.000001:return {}
	var rig=func(_pose: Transform3D,p: float) -> Array:
		var clamps: Array=[]
		for i in range(4):clamps.append(lerpf(from_jaws[i],to_jaws[i],p))
		return blockout.shapes_at(roots,frames_at(lerpf(from_h,to_h,p),lerpf(from_release,to_release,p),clamps))
	var groups=[{"shapes_at":rig,"margin":.001,"error":Refusal.IN_THE_WAY}]
	if game.model.support_occupant("bulky_fixture")==template and from_h!=to_h:
		var solids: Array[Dictionary]=[];var body=game.runtime.node(template)
		Sweep.collect_shapes(body,body.global_transform.affine_inverse(),solids)
		groups.append({"shapes":solids,"margin":.001,"error":Refusal.IN_THE_WAY})
	return Sweep.sweep(get_world_3d().direct_space_state,groups,maxi(1,ceili(amount*30)),func(p: float)->Transform3D:return Layout.authored_pose(spec.templates[template]).translated(Vector3.UP*lerpf(from_h,to_h,p)*spec.height_travel),PhysicsLayers.ALL,ignored,equipment_id)

func _pose() -> void:
	for key in spec.templates:blockout.enable_group("bulky_insert_"+key,key==template)
	var clamps=game.equipment.get_equipment("core_clamps")
	if clamps!=null:clamps.sync()
	blockout.apply_frames(frames_at(height,source_release,jaws))
	look.pose_jaws(jaw_travel()*source_release)
	if game.model.support_occupant("bulky_fixture")==template:game.runtime.node(template).global_transform=Layout.authored_pose(spec.templates[template]).translated(Vector3.UP*height*spec.height_travel)
	_sync_locks()
	if template=="core":return
	var body: CollisionObject3D=game.runtime.node(template);body.force_update_transform();PhysicsServer3D.body_set_state(body.get_rid(),PhysicsServer3D.BODY_STATE_TRANSFORM,body.global_transform)

func _sync_locks() -> void:
	var snap: float=LOCK_SNAP/LOCK_STROKE
	for key in locks:
		lock_roots[key].visible=locks[key] or lock_fitted(key)
		# A pin's place matches its lock unless a hand holds it part-way.
		if not lock_roots[key].visible or (locks[key] and float(lock_p[key])>snap) or (not locks[key] and float(lock_p[key])<=snap):lock_p[key]=0.0 if locks[key] else 1.0
	refresh_ghost()

func physics(delta: float) -> void:
	if game.paused:return
	_spring_pins(delta)
	if not moving:return
	var next_h=move_toward(height,goal,delta*.3);var next_jaws: Array[float]=[]
	for i in range(4):next_jaws.append(move_toward(jaws[i],jaw_goals[i],delta*.7))
	blocked_reason=motion_error(height,next_h,source_release,source_release,jaws,next_jaws)
	if not blocked_reason.is_empty():moving=false;_pose();return
	height=next_h;jaws.assign(next_jaws);moving=height!=goal or jaws!=jaw_goals;_pose()

func busy_reason(subject: String) -> String:
	if moving and subject in ["crane","pelvis","bulky_fixture"]:return "Wait for the rig"
	return ""

func access_error(owner: String) -> String:
	if owner=="pelvis" and not support_secured():return "Secure the hip"
	return ""

func capture() -> Dictionary:return {"version":1,"template":template,"height":height,"goal":goal,"moving":moving,"source_release":source_release,"jaws":jaws.duplicate(),"jaw_goals":jaw_goals.duplicate(),"locks":locks.duplicate()}

func validate(data: Variant,candidate: AssemblyModel=null,world: Dictionary={}) -> Array[String]:
	if not Codec.same_keys(data,capture().keys()) or data.version!=1 or not data.moving is bool:return ["Invalid module support state."]
	if not data.template is String or not spec.templates.has(data.template):return ["Unknown heavy module rig inserts."]
	for key in ["height","goal","source_release"]:
		if not Codec.number(data[key],1) or data[key]<0:return ["Invalid heavy module rig progress."]
	for key in ["jaws","jaw_goals"]:
		if not data[key] is Array or data[key].size()!=4 or not data[key].all(func(value):return Codec.number(value,1) and value>=0):return ["Invalid gantry hook progress."]
	if not Codec.same_keys(data.locks,locks.keys()) or not data.locks.values().all(func(value):return value is bool):return ["Invalid waist lock pins."]
	if (data.goal!=0 and data.goal!=1) or not data.jaw_goals.all(func(value):return value==0 or value==1):return ["Fixture motion targets must be physical end stops."]
	var model: AssemblyModel=game.model if candidate==null else candidate
	var occupant=model.support_occupant("bulky_fixture")
	if not occupant.is_empty() and occupant!=data.template:return ["Occupied heavy module rig has the wrong contact inserts."]
	var location=_location(model)
	if location not in ["support:"+spec.source_support,"support:"+spec.receiver_support,"support:crane_rigging"]:return ["Hip assembly has no declared workshop support."]
	if location!="support:"+spec.receiver_support and not data.jaws.all(func(value):return is_equal_approx(value,1)):return ["Empty gantry cannot have closed or moving hold-downs."]
	if gantry_work_fitted(model) and not support_secured("pelvis",model,data):return ["Robot construction requires clamped gantry support and waist locks."]
	if world.has("fixtures") and location!="support:crane_rigging":
		var expected=Layout.authored_pose(spec.source_pose).translated(Vector3.UP*data.height*spec.height_travel) if location=="support:"+spec.source_support else Layout.authored_pose(spec.receiver_pose)
		if not Codec.to_pose(world.fixtures.pelvis).is_equal_approx(expected):return ["Hip assembly pose disagrees with its current rig."]
	if world.has("equipment"):
		var crane: Dictionary=world.equipment.service_crane
		var expected_release=0.0 if not occupant.is_empty() else 1.0
		if Layout.layout().crane.tasks[crane.task].get("source_equipment","")==equipment_id and crane.station=="source" and crane.endpoints.values().all(func(end):return end.state=="attached"):
			if data.height!=0:return ["Return the heavy module rig to its pickup stop."]
			if crane.motion=="up":expected_release=clampf(crane.progress/.1,0,1)
			elif crane.motion=="down":expected_release=1-clampf((crane.progress-.9)/.1,0,1)
		if Layout.layout().crane.tasks[crane.task].get("receiver_equipment","")==equipment_id and Layout.layout().crane.tasks[crane.task].get("receiver_contact",false) and crane.station=="receiver" and crane.endpoints.values().all(func(end):return end.state=="attached"):
			if crane.motion=="down":expected_release=1-clampf((crane.progress-.9)/.1,0,1)
			elif crane.motion=="up":expected_release=clampf(crane.progress/.1,0,1)
		if not is_equal_approx(data.source_release,expected_release):return ["Source clamp contact disagrees with crane weight transfer."]
		var suspended=location=="support:crane_rigging"
		var releasing=location=="support:"+spec.source_support and data.source_release>0
		var unsecured=location=="support:"+spec.receiver_support and not support_secured("pelvis",model,data)
		if suspended or releasing or unsecured:
			if crane.task!="pelvis" or not waist_ready(data) or not crane.endpoints.values().all(func(end):return end.state=="attached"):return ["Unsecured hip assembly requires all four magnetic connectors and waist locks."]
	if world.has("fixtures"):
		for identity in spec.templates:
			if identity in ["pelvis","core"]:continue
			var record: Dictionary=model.assemblies[identity]
			if record.location=="support:bulky_fixture":
				var expected=Layout.authored_pose(spec.templates[identity]).translated(Vector3.UP*data.height*spec.height_travel)
				if not Codec.to_pose(world.fixtures[identity]).is_equal_approx(expected):return ["Module pose disagrees with its rig."]
			elif record.location=="support:"+identity+"_store":
				if not Codec.to_pose(world.fixtures[identity]).is_equal_approx(Layout.authored_pose(blockout.spec[identity+"_storage"])):return ["Module is displaced from its storage support."]
	return []

func apply(data: Dictionary) -> void:
	template=data.template;height=data.height;goal=data.goal;moving=data.moving;source_release=data.source_release;jaws.assign(data.jaws);jaw_goals.assign(data.jaw_goals);locks=data.locks.duplicate();blocked_reason=""
	for key in locks:lock_p[key]=0.0 if locks[key] else 1.0
	_pose()
	# A reload starts with the pelvis on the heavy module rig; the gantry seat is fixed.
	# Builds mounted on the pelvis follow it.
	if _location()=="support:"+spec.receiver_support:
		var pelvis: CollisionObject3D=game.runtime.node("pelvis");pelvis.global_transform=Layout.authored_pose(spec.receiver_pose)
		pelvis.force_update_transform();PhysicsServer3D.body_set_state(pelvis.get_rid(),PhysicsServer3D.BODY_STATE_TRANSFORM,pelvis.global_transform)

# ------------------------------------------------------------------ waist lock pins (rig_controls.gd)
## Where a person works a pin: by the hip, found as the hip rig finds a plug's stand.
func _lock_stand(id: String) -> Vector3:
	var rig=game.equipment.get_equipment("hip_rig")
	return rig.handle_stand(kit.grip_point(id),[game.runtime.node("pelvis")],rig.kit_line(kit,id)) if rig!=null and rig.has_method("handle_stand") else Vector3.INF

func kit_value(id: String) -> float:return float(lock_p[LOCK_KIT[id]]) if LOCK_KIT.has(id) else 0.0
func kit_at_end(id: String, direction: int) -> bool:
	var value: float=kit_value(id)
	return value>=.9995 if direction>0 else value<=.0005
## Robot-side handles carry no lamp.
func kit_lamp(_id: String) -> int:return 0

## A pin pushed home into a free bore locks the waist, drawn out of a locked
## one unlocks it: the lock's own refusal and any slot gate it holds
## (direction -1 home, +1 out, 0 either way it can still go).
func kit_error(id: String, direction: int) -> String:
	if not LOCK_KIT.has(id):return "Unknown waist lock."
	if direction==0:
		var reason:=""
		for way in [1,-1]:
			if kit_at_end(id,way):continue
			var error:=kit_error(id,way)
			if error.is_empty():return ""
			if reason.is_empty():reason=error
		return reason
	var key: String=LOCK_KIT[id]
	if kit_at_end(id,direction) or (direction<0)==bool(locks[key]):return ""
	return game.equipment.control_error(self,"lock:"+key)

## Home, a pin locks; drawn past its last 15 mm it unlocks. A locked pin
## ignores a hand wavering inside that zone (the kit's `want`: no chatter).
func kit_goal(id: String, value: float) -> void:
	if not LOCK_KIT.has(id):return
	var key: String=LOCK_KIT[id]
	var p: float=clampf(value,0.0,1.0)
	var snap: float=LOCK_SNAP/LOCK_STROKE
	var want: float=float(kit.grab.get("want",p)) if kit.held_id()==id else p
	if locks[key]:
		if want<=snap:lock_p[key]=0.0;return
		if not request("lock:"+key).is_empty():lock_p[key]=0.0;return
		lock_p[key]=maxf(p,snap+.01);return
	if p<=snap:
		if request("lock:"+key).is_empty():lock_p[key]=0.0;kit._play(id,"clunk")
		return
	lock_p[key]=p

## A let-go pin part-way out springs to its nearer end; home, it locks.
func _spring_pins(delta: float) -> void:
	for id in LOCK_KIT:
		var key: String=LOCK_KIT[id]
		var rest: float=0.0 if locks[key] else 1.0
		if kit.held_id()==id or is_equal_approx(float(lock_p[key]),rest):continue
		var end: float=0.0 if float(lock_p[key])<.5 and kit_error(id,-1).is_empty() else 1.0
		lock_p[key]=move_toward(float(lock_p[key]),end,delta*LOCK_SPRING)
		if float(lock_p[key])<=LOCK_SNAP/LOCK_STROKE and not locks[key]:
			if request("lock:"+key).is_empty():lock_p[key]=0.0;kit._play(id,"clunk")
			else:lock_p[key]=1.0

## A waist pin seats into the hip it rides (geometry review: its sweep ignores the hip).
func kit_sweep_exclusions(_id: String) -> Array[RID]:
	var result: Array[RID]=[]
	Sweep.collect_rids(game.runtime.node("pelvis"),result)
	return result

## The stage runner names a lock ("lock:yaw"); the player's control is its pin.
func control_action(action: String) -> String:
	return "kit:lock_"+action.get_slice(":",1) if action.begins_with("lock:") and locks.has(action.get_slice(":",1)) else action

## A lock row's pin, home, as its ghost; the cone points at the pin until the
## player finds it.
func manual_target(objective: Dictionary) -> Variant:
	if not str(objective.get("command","")).begins_with("lock:"):return null
	return manual_target_after_control(objective,Marker.bounds_of(ghost))

func refresh_ghost() -> void:
	if not is_instance_valid(ghost):return
	var guide=game.get("manual_control_guidance")
	var command: String=str(guide.objective.get("command","")) if guide!=null and guide.get("machine")==self else ""
	var key: String=command.get_slice(":",1)
	if not command.begins_with("lock:") or not locks.has(key) or not lock_roots[key].is_visible_in_tree():ghost.clear();return
	var record: Dictionary=kit.parts["lock_"+key]
	ghost.show_node(record.grip,"pin:"+key,record.root.global_transform)
	RigTarget.show_ready(ghost.material,locks[key])
