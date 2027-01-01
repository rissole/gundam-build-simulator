extends "res://tests/kit/harness.gd"
## Walks every manual step in chapter order against synthetic machine states and
## checks the checklist only moves forwards: after each objective is done, it and
## every earlier objective are ticked, and every step ends Done.
## Each machine reports the cumulative effects of the objectives walked so far;
## nothing here proves that real machines reach those states (stage runs do).
const Objectives = preload("res://scripts/manual_objectives.gd")
const Progress = preload("res://scripts/manual_progress.gd")
var game

## Reports walked state; effects, commands and crane transport proof come from
## the real machine script.
class WalkMachine extends "res://scripts/equipment.gd":
	var real
	var state: Dictionary = {}
	## The shoulder's fork asks the crane which trip it is on, and whether it is hooked up.
	var task: String:
		get:return real.task
	func attached_count() -> int:return real.attached_count()
	func manual_commands() -> Array:return real.manual_commands()
	func manual_state() -> Dictionary:return state
	func manual_effect(objective: Dictionary) -> Dictionary:return real.manual_effect(objective)
	func manual_proves(condition: Dictionary) -> bool:return real.manual_proves(condition)

class Ride extends Node3D:
	var crane: Node

func _initialize() -> void:call_deferred("run")

func machine(script, id: String) -> WalkMachine:
	var real = script.new();game.add_child(real);real.game=game;real.equipment_id=id
	var walker := WalkMachine.new();game.add_child(walker);walker.game=game;walker.equipment_id=id;walker.real=real
	game.equipment.register(walker)
	return walker

func fill(owner: String, sid: String) -> void:
	var spec: Dictionary = game.model.slot_definition(owner,sid)
	game.model.assemblies[owner].slots[sid] = str(spec.get("pose_source",spec.get("assembly","fixture")))
	if spec.has("assembly") and game.model.assemblies.has(str(spec.assembly)):game.model.assemblies[str(spec.assembly)].parent = owner

## The real crane answers transport proofs from its own fields and the model.
func sync_crane(crane: WalkMachine) -> void:
	var real = crane.real
	real.task = str(crane.state.get("task",""));real.station = str(crane.state.get("station","park"));real.raised = bool(crane.state.get("raised",true))
	if real.tasks.has(real.task):
		var trip: Dictionary = real.tasks[real.task]
		real.uid = trip.load_uid;real.load_owner = trip.owner;real.slot = trip.slot
		real.assembly_payload = trip.get("payload","") == "assembly";real.receiver_support = trip.get("receiver_support","")
	var attached := int(crane.state.get("attached",0))
	for i in real.END_IDS.size():real.endpoints[real.END_IDS[i]] = {"state":"attached" if i < attached else "stowed","point":""}

## The winder proves its pages from its own turns and locks, not from walked
## state: leave them as a full hold or the last knob drag does (`supplied`).
func work_winder(walker: WalkMachine, owner: String, objective: Dictionary) -> void:
	var winder = walker.real
	if owner=="power_core":
		for plug in winder.locked:
			if (plug=="core_cap")!=(objective.command=="lock_cap"):continue
			game.model.assemblies[plug].parent=owner
			for lock in winder.locked[plug]:winder.supplied(plug,lock.knob)
		walker.state.merge(winder.manual_state(),true)
		return
	var layer := str(objective.get("completed_by",{}).get("winding",""))
	var slots: Array = [winder.coils[owner][layer]] if not layer.is_empty() else winder.locked[owner].map(func(lock):return lock.knob)
	for sid in slots:winder.supplied(owner,sid)
	walker.state.merge(winder.manual_state(),true)

func perform(owner: String, objective: Dictionary, crane: WalkMachine) -> void:
	var op := str(objective.get("op",""))
	for sid in Objectives._objective_slots(objective):fill(owner,str(sid))
	var machine_id := str(objective.get("machine",""))
	var effect_objective := objective
	if op == "seat":
		if not objective.get("via") is Dictionary:return
		machine_id = str(objective.via.get("machine",""))
		effect_objective = {"op":"operate","command":str(objective.via.get("command",""))}
	if not Objectives.MACHINE_OPS.has(op) and op != "seat":return
	var walker: WalkMachine = game.equipment.get_equipment(machine_id)
	# Bench controls prove each stop against its own build. Their unmatched
	# effect ("unproven") must never enter the state reported by the walker:
	# that would let the first pull tick both stands' untaken level stops.
	if machine_id=="seat_work":
		walker.real.done[effect_objective.command] = true
		walker.state = walker.real.manual_state()
		return
	if machine_id == "pedal_bench":
		walker.real.work(owner,effect_objective.command)
		walker.state = walker.real.manual_state()
		return
	var benches := {"chamber_build":"chambers","chamber_valve":"valves","mount_latch":"mounts","ring_catch":"rings","pump_drive":"pumps","band_handle":"bands","engine_crank":"engines","chamber_frames":"loads","engine_head":"loads","fuel_plug":"plugs","axle_nut":"axles","engine_frame":"engines"}
	if machine_id=="core_controls":
		walker.real.made[owner+":"+objective.completed_by.turned]=true
		walker.state=walker.real.manual_state()
	# A chamber's rings turned level for the crane are the frames' to prove (chamber_frames.gd).
	if machine_id == "ring_catch" and effect_objective.command == "lift":
		walker = game.equipment.get_equipment("chamber_frames");machine_id = "chamber_frames";effect_objective = {"command":"level"}
	if machine_id in ["cockpit_bench","intake_drive","head_hoist","eye_drive","second_drive","range_drive","finger_drive"]:
		walker.real.made[str(effect_objective.command)] = true
		walker.state = walker.real.manual_state()
		return
	if machine_id == "engine_bed":
		if walker.real.ride == null:walker.real.ride = Ride.new();walker.real.add_child(walker.real.ride)
		walker.real.ride.crane = game.equipment.get_equipment("service_crane").real
		walker.real.supply(effect_objective.command != walker.real.OUT)
		walker.state = walker.real.manual_state()
		return
	if benches.has(machine_id):
		# The chamber's own screws are wound on the engine's page.
		if machine_id == "engine_frame":owner = walker.real._build_of(owner,effect_objective.command)
		if machine_id == "pump_drive":owner = walker.real._pump(owner)
		walker.real.get(benches[machine_id])[owner].made[str(effect_objective.command)] = true
		walker.state = walker.real.manual_state()
		return
	var effect: Dictionary = walker.manual_effect(effect_objective)
	# The chest's hand machines keep a record of the stops made, as a set or as a count.
	if effect.has("unproven") and machine_id != "coil_winder":
		var command := str(effect_objective.command)
		if "made" in walker.real:
			if walker.real.made is Dictionary:walker.real.made[command] = true
			else:walker.real.made = maxi(walker.real.made,walker.real.LABELS.keys().find(command)+1)
		walker.state = walker.real.manual_state()
		return
	walker.state.merge(effect,true)
	if machine_id == "coil_winder":work_winder(walker,owner,effect_objective)
	if walker != crane:return
	sync_crane(crane)
	# Lowering or landing a rigged load at its receiver sets it on that support.
	var seats: bool = str(effect_objective.get("command","")) == "ride_land" or str(effect_objective.get("command","")) == "down" and int(crane.state.get("attached",0)) > 0
	if seats and crane.state.get("station") == "receiver":
		var spec: Dictionary = crane.real.tasks.get(str(crane.state.task),{})
		var receiver := str(spec.get("receiver_support",""))
		if not receiver.is_empty() and game.model.assemblies.has(str(spec.get("load_uid",""))):game.model.assemblies[str(spec.load_uid)].location = "support:"+receiver

func run() -> void:
	var started := Time.get_ticks_msec()
	game = preload("res://tests/kit/model_workshop.gd").new();root.add_child(game)
	expect(game.setup().is_empty(),"authored model loads")
	var layout = preload("res://scripts/hangar_layout.gd").layout()
	var crane := machine(preload("res://scripts/service_crane.gd"),"service_crane")
	crane.real.tasks = layout.crane.tasks;crane.real.END_IDS = ["a","b"]
	crane.state = {"task":"","station":"park","raised":true,"attached":0,"held":false};sync_crane(crane)
	machine(preload("res://tests/kit/manual_fronts.gd"),"workshop_access")
	machine(preload("res://scripts/indexed_leg_rail.gd"),"leg_rail")
	machine(preload("res://scripts/foot_carrier.gd"),"foot_carrier")
	machine(preload("res://scripts/foot_jig.gd"),"foot_jig")
	machine(preload("res://scripts/captive_controls.gd"),"captive_controls").real.specs = game.leg_content.equipment.captive_controls
	var supports := machine(preload("res://scripts/module_supports.gd"),"module_supports")
	supports.real.locks = {"yaw":false,"lean":false};supports.real.jaws.resize(4)
	machine(preload("res://scripts/passive_joint_restraints.gd"),"joint_restraints")
	machine(preload("res://scripts/core_guide.gd"),"core_guide")
	machine(preload("res://scripts/core_clamps.gd"),"core_clamps")
	machine(preload("res://scripts/core_saddles.gd"),"core_saddles")
	machine(preload("res://scripts/knee_ram.gd"),"knee_ram")
	machine(preload("res://scripts/shin_latches.gd"),"shin_latches").real.specs = game.leg_content.equipment.shin_latches
	machine(preload("res://scripts/line_couplings.gd"),"line_couplings").real.specs = game.leg_content.equipment.line_couplings
	machine(preload("res://scripts/backpack_hinge.gd"),"backpack_hinge")
	machine(preload("res://scripts/hip_rig.gd"),"hip_rig").real.spec = game.leg_content.equipment.hip_rig
	for side in ["left","right"]:machine(preload("res://scripts/shoulder_support.gd"),side+"_shoulder")
	machine(preload("res://scripts/core_controls.gd"),"core_controls")
	var winder := machine(preload("res://scripts/coil_winder.gd"),"coil_winder")
	for build in game.model.assemblies:winder.real._read_definition(build,game.runtime.definition(build).get("slots",{}))
	var rings := machine(preload("res://scripts/ring_catch.gd"),"ring_catch")
	for owner in game.model.assemblies:
		if game.runtime.definition(owner).has("ring_catch"):rings.real.rings[owner]={"made":{}}
	var chambers := machine(preload("res://scripts/chamber_build.gd"),"chamber_build")
	for owner in game.model.assemblies:
		if game.runtime.definition(owner).has("chamber"):chambers.real.chambers[owner]={"made":{},"drawn":{},"spec":game.runtime.definition(owner).chamber}
	machine(preload("res://tests/kit/manual_frames.gd"),"chamber_frames").real.setup(game)
	machine(preload("res://tests/kit/manual_frames.gd"),"engine_head").real.setup_head(game)
	var valve := machine(preload("res://scripts/chamber_valve.gd"),"chamber_valve")
	for owner in game.model.assemblies:
		if game.runtime.definition(owner).has("valve"):valve.real.valves[owner]={"made":{}}
	var plug := machine(preload("res://scripts/fuel_plug.gd"),"fuel_plug")
	for owner in game.model.assemblies:
		if game.runtime.definition(owner).has("plug"):plug.real.plugs[owner]={"made":{}}
	var nut := machine(preload("res://scripts/axle_nut.gd"),"axle_nut")
	for owner in game.model.assemblies:
		if game.runtime.definition(owner).has("axle"):nut.real.axles[owner]={"made":{}}
	var frame := machine(preload("res://scripts/engine_frame.gd"),"engine_frame")
	machine(preload("res://scripts/bell_table.gd"),"bell_table").state.home = true
	machine(preload("res://scripts/bell_bed.gd"),"bell_bed")
	machine(preload("res://scripts/bell_turnover.gd"),"bell_turnover")
	machine(preload("res://scripts/bell_table.gd"),"bell_table_2").state.home = true
	machine(preload("res://scripts/bell_bed.gd"),"bell_bed_2")
	machine(preload("res://scripts/bell_turnover.gd"),"bell_turnover_2")
	for owner in game.model.assemblies:
		if game.runtime.definition(owner).has("engine"):
			var engine: Dictionary = game.runtime.definition(owner).engine
			frame.real.engines[owner]={"made":{},"moves":engine.moves,"on":str(engine.get("on",""))}
	var pump := machine(preload("res://scripts/pump_drive.gd"),"pump_drive")
	for owner in game.model.assemblies:
		if game.runtime.definition(owner).has("pump"):pump.real.pumps[owner]={"made":{}}
	var seat := machine(preload("res://scripts/seat_work.gd"),"seat_work")
	for owner in game.model.assemblies:seat.real.moves.merge(game.runtime.definition(owner).get("hand_moves",{}))
	machine(preload("res://scripts/pedal_bench.gd"),"pedal_bench")
	var bench := machine(preload("res://scripts/cockpit_bench.gd"),"cockpit_bench")
	for id in game.model.assemblies:
		if game.runtime.definition(id).has("cockpit"):bench.real.recipes[id] = game.runtime.definition(id).cockpit
	var intake := machine(preload("res://scripts/intake_drive.gd"),"intake_drive")
	for id in intake.real.IDS:intake.real.recipes[id] = game.runtime.definition(id).intake
	var head := machine(preload("res://scripts/head_hoist.gd"),"head_hoist")
	head.real.build_id = "head_frame"
	for cmd in game.runtime.definition("head_frame").strokes:head.real.labels[cmd] = game.runtime.definition("head_frame").strokes[cmd].label
	machine(preload("res://scripts/second_drive.gd"),"second_drive")
	machine(preload("res://scripts/eye_drive.gd"),"eye_drive")
	machine(preload("res://scripts/range_drive.gd"),"range_drive")
	machine(preload("res://scripts/finger_drive.gd"),"finger_drive")
	var latch := machine(preload("res://scripts/mount_latch.gd"),"mount_latch")
	for owner in game.model.assemblies:
		if game.runtime.definition(owner).has("latch"):latch.real.mounts[owner]={"made":{}}
	var handle := machine(preload("res://scripts/band_handle.gd"),"band_handle")
	for owner in game.model.assemblies:
		if game.runtime.definition(owner).has("band"):handle.real.bands[owner]={"made":{}}
	var crank := machine(preload("res://scripts/engine_crank.gd"),"engine_crank")
	for build in game.model.assemblies:
		if game.runtime.definition(build).has("crank"):crank.real.engines[build] = {"made":{}}
	for id in game.leg_content.equipment.receivers:
		machine(preload("res://scripts/staged_receiver.gd"),str(id)).real.spec = game.leg_content.equipment.receivers[id]
	# Any other machine the pages work needs nothing from here (equipment_factory.gd has them all). Without the
	# orientation room the robot manual is always held.
	var worked: Array = []
	for definition in game.model.definitions.assemblies.values():
		for page in definition.get("manual",[]):
			for objective in page.get("objectives",[]):worked.append(str(objective.get("machine","")))
	for row in preload("res://scripts/equipment_factory.gd").new(null)._rows:
		if row.id in worked and row.id != "orientation" and game.equipment.get_equipment(row.id) == null:machine(row.script,row.id)
	for side in ["left_hub_drive","left_socket_fork","left_cup_tools"]:
		var hand: WalkMachine = game.equipment.get_equipment(side)
		hand.real.ID = "left_"+hand.real.ID
		if "LABELS" in hand.real:hand.real.LABELS = hand.real.Copy.commands(game.runtime.definition(hand.real.ID),side,hand.real.BASE_LABELS)
	for row in [["armour_drive","armour"],["armour_drive","facing"],["hatch_drive","hatch"]]:
		for id in game.model.assemblies:
			if game.runtime.definition(id).has(row[1]):game.equipment.get_equipment(row[0]).real.recipes[id] = game.runtime.definition(id)[row[1]]
	var progress = Progress.new(game)
	var walked: Array = []
	var pages := 0
	for chapter in progress.chapters():
		for step in chapter.steps:
			var owner := str(step.owner)
			var page: Dictionary = step.definition
			walked.append({"owner":owner,"page":page})
			if not page.get("objectives") is Array or page.objectives.is_empty():continue
			pages += 1
			var title := "%s · %s"%[chapter.title,step.title]
			# A machine working for this build reports that scope; the crane
			# takes its task from the pickup objective.
			var scope: Dictionary = page.get("machine_scope",{})
			for id in scope:
				if id != "service_crane":game.equipment.get_equipment(str(id)).state.merge(scope[id],true)
			var objectives: Array = page.objectives
			var failure := ""
			for k in objectives.size():
				perform(owner,objectives[k],crane)
				var evaluation := Objectives.evaluate(game,owner,page)
				for i in k+1:
					if not evaluation.ticked[i]:
						failure = "after objective %d (%s), objective %d is unticked; current is %d"%[k+1,_describe(objectives[k]),i+1,int(evaluation.current)+1]
						break
				if not failure.is_empty():break
			expect(failure.is_empty(),title+" progresses forwards"+("" if failure.is_empty() else ": "+failure))
	var done: Array = Objectives.done_states(game,walked)
	var unfinished: Array[String] = []
	for i in walked.size():
		if walked[i].page.has("objectives") and not done[i]:unfinished.append(str(walked[i].owner)+" · "+str(walked[i].page.get("title","")))
	expect(pages > 50,"the walk covers the manual (%d action steps)"%pages)
	expect(unfinished.is_empty(),"every walked step stays Done at the end: "+", ".join(unfinished))
	var passed=checks.all(func(check):return check.passed)
	print("MANUAL_WALK ","PASS " if passed else "FAIL ",checks.size()," checks in %d ms"%(Time.get_ticks_msec()-started))
	game.free();quit(0 if passed else 1)

func _describe(objective: Dictionary) -> String:
	var text := str(objective.get("op",""))
	for key in ["machine","command","task","slot"]:
		if objective.has(key):text += " "+str(objective[key])
	return text
