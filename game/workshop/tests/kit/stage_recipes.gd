extends RefCounted
## Named mid-stage states for staged-save fixtures: a stage boundary plus a few
## supplied machine moves, so a long test can be split into cases that each
## start partway through (crane_ride_test, then crane_ride_landing_test from
## the hip hanging in free flight). Supplied progress through the same console
## commands stage setup uses, never player evidence. A name that is a stage is
## its own base and needs no moves.
const Stages = preload("res://scripts/build_stages.gd")
const Codec = preload("res://scripts/pose_codec.gd")
## Recipe -> the stage boundary it starts from.
const BASES = {
	"booster_met_second":"booster_engine_chamber_second",
	"cockpit_wheels_p9": "cockpit_wheels",
	"cockpit_wheels_p10": "cockpit_wheels",
	"cockpit_floor_p13": "cockpit_floor",
	"head_second_p2": "head_second",
	"head_second_p3": "head_second",
	"head_second_p4": "head_second",
	"head_second_p5": "head_second",
	"head_second_p6": "head_second",
	"head_bridge_p2": "head_bridge",
	"head_bridge_p3": "head_bridge",
	"head_bridge_p4": "head_bridge",
	"head_bridge_p5": "head_bridge",
	"head_bridge_p6": "head_bridge",
	"head_bridge_p7": "head_bridge",
	"head_bridge_p8": "head_bridge",
	"head_bridge_p9": "head_bridge",
	"head_bridge_p10": "head_bridge",
	"head_bridge_p11": "head_bridge",
	"head_bridge_p12": "head_bridge",
	"head_bridge_p13": "head_bridge",
	"head_power_p2": "head_power",
	"head_power_p3": "head_power",
	"head_face_p2": "head_face",
	"head_face_p3": "head_face",
	"head_face_p4": "head_face",
	"head_face_p5": "head_face",
	"head_face_p6": "head_face",
	"head_face_p7": "head_face",
	"head_face_p8": "head_face",
	"head_crest_p2": "head_crest",
	"head_crest_p3": "head_crest",
	"head_crest_p4": "head_crest",
	"head_skull_p2": "head_skull",
	"head_skull_p3": "head_skull",
	"head_skull_p4": "head_skull",
	"head_skull_p5": "head_skull",
	"head_skull_p6": "head_skull",
	"head_skull_p7": "head_skull",
	"head_skull_p8": "head_skull",
	"head_skull_p9": "head_skull",
	"head_skull_p10": "head_skull",
	"head_arms_p20": "head_arms",
	"head_arms_p19": "head_arms",
	"head_arms_p18": "head_arms",
	"head_arms_p17": "head_arms",
	"head_arms_p16": "head_arms",
	"head_arms_p15": "head_arms",
	"head_arms_p14": "head_arms",
	"head_arms_p13": "head_arms",
	"head_arms_p12": "head_arms",
	"head_arms_p8": "head_arms",
	"head_arms_p9": "head_arms",
	"head_arms_p10": "head_arms",
	"head_arms_p11": "head_arms",
	"head_arms_p4": "head_arms",
	"head_arms_p6": "head_arms",
	"head_arms_p7": "head_arms",
	"head_frame_p5": "head_frame",
	"head_frame_p7": "head_frame",
	"head_frame_p8": "head_frame",
	"head_signals_p6": "head_signals",
	"head_signals_p8": "head_signals",
	"head_signals_p10": "head_signals",
	"head_signals_p12": "head_signals",
	"head_signals_p13": "head_signals",
	"door_latches":"core_door", "door_tails":"core_door", "door_star":"core_door", "pelvis_flight": "pelvis", "pelvis_seated": "pelvis",
	"left_knee_axle": "left_leg_build", "right_knee_axle": "right_leg_build",
	"left_leg_hung": "left_leg_dock", "left_leg_plated": "left_leg_dock", "left_leg_lugged": "left_leg_build",
	"booster_over": "booster_turnover", "booster_valved": "booster_chamber_second",
	"booster_flange": "booster_frame", "booster_piped": "booster_frame", "booster_beamed": "booster_beams", "booster_sealed": "booster_base", "booster_based": "booster_base", "booster_served": "booster_engine_chamber", "booster_hung": "booster_engine_chamber", "booster_landed": "booster_engine_chamber", "booster_met": "booster_engine_chamber", "booster_barrelled": "booster_engine_chamber", "booster_armoured": "booster_covers"}

static func is_recipe(name: String) -> bool:return BASES.has(name)
static func base(name: String) -> String:return BASES.get(name,name)
static func known(name: String) -> bool:return is_recipe(name) or name in Stages.ALL

static func head_start(name: String) -> int:
	# The second camera has its own manual starting at zero.
	return 0 if base(name)=="head_second" else Stages.HEAD_PAGES[base(name)].x

static func head_page(name: String) -> int:
	# "head_power" itself contains "_p". Read only the recipe suffix.
	return head_start(name)+int(name.trim_prefix(base(name)+"_p"))-1

static func advance_head(game: Node, previous: String, name: String) -> String:
	if base(previous)!=base(name) or head_page(previous)>=head_page(name):return "Head saves out of order"
	if base(name)=="head_second":
		return _second(game,head_page(previous),head_page(name))
	return Stages.new(game)._supply_stand(head_page(previous),head_page(name))

static func _second(game: Node, first: int, end: int) -> String:
	var stages := Stages.new(game)
	for page in game.runtime.definition("head_second").manual.slice(first,end):
		for row in page.objectives:stages._fill("head_second",row.slots)
	return ""

## Applies a recipe's moves to a workshop at its base boundary. Returns why not. Await it.
static func make(game: Node, name: String) -> String:
	if is_recipe(name) and name.begins_with("cockpit_"):
		return Stages.new(game).supply_cockpit(base(name),int(name.get_slice("_p",1))-1)
	if base(name)=="head_second":
		var stages := Stages.new(game)
		var error := stages._on_stand("head_second")
		if not error.is_empty():return error
		return _second(game,0,head_page(name))
	if name.begins_with("head_"):
		return Stages.new(game)._supply_stand(head_start(name),head_page(name))
	match name:
		"door_latches":return Stages.new(game).finish_door(23)
		"door_tails":return Stages.new(game).finish_door(32)
		"door_star":return Stages.new(game).finish_door(47)
		"pelvis_flight":return _pelvis_flight(game)
		"pelvis_seated":return _pelvis_seated(game)
		"left_knee_axle":return _knee_axle(game,"left")
		"right_knee_axle":return _knee_axle(game,"right")
		"left_leg_hung":return _left_leg_hung(game)
		"left_leg_plated":return await _walked(game,"left_leg_dock",23)
		"left_leg_lugged":return await _walked(game,"left_leg_build",22)
		"booster_over":return _booster_over(game)
		"booster_valved":return Stages.new(game)._booster_chamber(1,"valved")
		"booster_flange":return _booster_flange(game)
		"booster_based":return _booster_based(game)
		"booster_served":return Stages.new(game)._booster_served()
		"booster_hung":return Stages.new(game)._booster_hung()
		"booster_landed","booster_met","booster_barrelled","booster_met_second":return _booster_on_pump(game,name)
		"booster_piped":return _booster_flange(game,"piped")
		"booster_beamed","booster_sealed","booster_armoured":return Stages.new(game).fill_whole("booster_engine_1",game.runtime.definition("booster_engine_1").milestones[name.trim_prefix("booster_")])
	return ""

## Why a restored workshop is not in the named state (empty when it is).
static func errors(game: Node, name: String) -> Array[String]:
	if not is_recipe(name):return Stages.new(game).stage_errors(name)
	var problems: Array[String] = []
	if is_recipe(name) and name.begins_with("cockpit_"):
		game.manual_progress.refresh()
		var chapter: Dictionary = game.manual_progress.chapters().filter(func(c):return c.id==base(name))[0]
		var first := int(name.get_slice("_p",1))-1
		for i in chapter.steps.size():
			var step: Dictionary = chapter.steps[i]
			if (game.manual_progress.status(step.owner,step.page)=="done")!=(i<first):
				problems.append("Unexpected cockpit page "+step.title)
		return problems
	if base(name)=="head_second":
		var next := head_page(name)
		var pages: Array = game.runtime.definition("head_second").manual
		for index in pages.size():
			for sid in pages[index].slots:
				if game.model.assemblies.head_second.slots[sid].is_empty()!=(index>=next):problems.append("Unexpected camera seat "+sid)
		return problems
	if name.begins_with("head_"):
		var next := head_page(name)
		var manual: Array = game.runtime.definition("head_frame").manual
		var slots: Dictionary = game.model.assemblies.head_frame.slots
		var made: Dictionary = game.equipment.get_equipment("head_hoist").made
		for index in manual.size():
			for sid in manual[index].slots:
				if slots[sid].is_empty()!=(index>=next):problems.append("Unexpected head seat "+sid)
			for objective in manual[index].objectives:
				if objective.op=="operate" and made.has(objective.command)!=(index<next):
					problems.append("Unexpected head operation "+objective.command)
		return problems
	match name:
		"door_latches","door_tails","door_star":
			game.manual_progress.refresh()
			var index: int = {"door_latches":24,"door_tails":33,"door_star":48}[name]
			var step: Dictionary = game.manual_progress.tracked()
			if step.get("index")!=index or step.get("chapter",{}).get("id")!="core_door":
				problems.append("Resume the pressure door at step %d, found %s"%[index,step.get("title","")])
		"pelvis_flight":
			var crane=game.equipment.get_equipment("service_crane")
			if not (crane.ride.carrying() and crane._crane_owned() and crane.attached_count()==crane.required_ends and crane.task=="pelvis"):
				problems.append("The hip should hang on the hook in free flight.")
		"pelvis_seated":
			var crane=game.equipment.get_equipment("service_crane")
			var jaws=game.equipment.get_equipment("module_supports")
			if not (crane._installed() and crane.attached_count()==0 and crane.station=="receiver" and not crane.raised and game.model.assemblies.pelvis.location=="support:pelvis_gantry" and not jaws.support_secured()):
				problems.append("The hip should sit released on the gantry, jaws open, the empty hook above it.")
		"left_knee_axle","right_knee_axle":
			var slots: Dictionary=game.model.assemblies[name.get_slice("_",0)+"_leg"].slots
			var crane=game.equipment.get_equipment("service_crane")
			if slots.fork.is_empty() or not slots.axle.is_empty() or crane.slot!="fork" or crane.attached_count()!=crane.required_ends:
				problems.append("The knee fork should sit on the shin, held by the crane, its axle still to come.")
		"left_leg_hung":
			if game.model.assemblies.left_leg.parent!="pelvis" or not game.equipment.get_equipment("leg_rail").at_home() or not game.model.milestone("pelvis","left_leg_secured"):
				problems.append("The left leg should hang from the hip with the leg rig home.")
		"left_leg_plated":
			var leg: Dictionary=game.model.assemblies.left_leg.slots
			if leg["rear_outer_plate/bolt_4"].is_empty() or leg["inner_front_bracket/bolt_4"].is_empty() or not leg.front_plate.is_empty():
				problems.append("The hanging leg should wear all its armour but the front thigh plate.")
		"left_leg_lugged":
			var slots: Dictionary=game.model.assemblies.left_leg.slots
			if slots["rear_lug/bolt_2"].is_empty() or not slots.engine_cradle.is_empty():
				problems.append("The inner rear hip lug should be bolted on, the engine cradle still to come.")
		"booster_over":
			if game.model.assemblies.booster_chamber_1.location!="support:chamber_bed_over_1" or game.equipment.get_equipment("ring_catch").lifting("booster_ring_1") or game.equipment.get_equipment("service_crane").station!="park":
				problems.append("The first chamber should stand on its guide vanes, its rings tilted on their stand.")
		"booster_valved":
			if not game.model.milestone("booster_chamber_2","valved") or game.model.assemblies.booster_chamber_2.location!="support:chamber_bed_2":
				problems.append("The second chamber should be built up to its valve on its flare.")
		"booster_piped","booster_beamed","booster_sealed","booster_based","booster_armoured":
			if not game.model.milestone("booster_engine_1",name.trim_prefix("booster_")) or game.model.milestone("booster_engine_1","ready"):
				problems.append("The thrust frame should be built up to its air way, its beams or the base plate's seal.")
		"booster_served":
			if game.model.assemblies.booster_chamber_1.location!="support:service_bed" or game.equipment.get_equipment("engine_bed").pressed<1.0 or game.model.milestone("booster_chamber_1","hung") or game.equipment.get_equipment("service_crane").station!="park":
				problems.append("The first chamber should stand on the service bed's shoes, its port screws still to come, the crane parked.")
		"booster_hung":
			if game.model.assemblies.booster_chamber_1.location!="support:service_bed" or not game.model.milestone("booster_chamber_1","hung") or game.equipment.get_equipment("service_crane").station!="park":
				problems.append("The first chamber should stand on the service bed with its port screws, the crane parked.")
		"booster_landed","booster_met","booster_met_second":
			var unit := "2" if name.ends_with("_second") else "1"
			var engine := "booster_engine_"+unit
			if game.model.assemblies["booster_chamber_"+unit].parent!=engine or game.model.milestone(engine,"met")!=(name!="booster_landed") or game.model.milestone(engine,"barrelled") or game.equipment.get_equipment("service_crane").attached_count()!=4:
				problems.append("The chamber should stand on the pump, on the crane's magnets still.")
		"booster_barrelled":
			if not game.model.milestone("booster_engine_1","barrelled") or game.model.milestone("booster_engine_1","bolted") or game.equipment.get_equipment("service_crane").attached_count()!=4:
				problems.append("The barrel should be closed round the pump, the chamber on the crane's magnets still.")
		"booster_flange":
			if game.model.assemblies.booster_engine_1.location!="support:engine_cart" or not str(game.model.assemblies.booster_engine_1.slots.plug).is_empty() or game.equipment.get_equipment("service_crane").station!="park":
				problems.append("The joint flange should lie bare on the engine cart, the crane parked.")
	return problems

## The first chamber turned over by crane, its rings on Workbench 4 as they were last worked on.
static func _booster_over(game: Node) -> String:
	var stages = Stages.new(game)
	game.equipment.get_equipment("work_stands").set_pose(game.runtime.definition("booster_ring_1").only_station,Basis(Vector3.RIGHT,1.1)*Basis(Vector3.UP,.8))
	var error: String = stages._transfer("chamber_over_1")
	return error if not error.is_empty() else stages._park()

## The first engine's joint flange laid on the engine cart, the crane away; built up to `milestone`.
static func _booster_flange(game: Node, milestone: String = "") -> String:
	var stages = Stages.new(game)
	var error: String = stages._transfer("flange_1")
	if error.is_empty():error = stages._park()
	if error.is_empty() and not milestone.is_empty():error = stages.fill_whole("booster_engine_1",game.runtime.definition("booster_engine_1").milestones[milestone])
	return error

## The thrust frame with its base plate screwed down, the crane parked.
static func _booster_based(game: Node) -> String:
	var stages = Stages.new(game)
	var made: Dictionary = game.runtime.definition("booster_engine_1").milestones
	var error: String = stages.fill_whole("booster_engine_1",made.sealed)
	if error.is_empty():error = stages._transfer("base_1")
	if error.is_empty():error = stages.fill_whole("booster_engine_1",made.based)
	return error if not error.is_empty() else stages._park()

## The first chamber on the pump, the crane still holding it.
static func _booster_on_pump(game: Node, name: String) -> String:
	var stages = Stages.new(game)
	var which := int(name.ends_with("_second"))
	var error: String = stages._booster_hung(which)
	if error.is_empty():error = stages.call("_booster_landed" if name=="booster_landed" else "_booster_met",which)
	return error if not error.is_empty() or name!="booster_barrelled" else stages.fill_whole("booster_engine_1",game.runtime.definition("booster_engine_1").milestones.barrelled)

## The left leg pinned in the hip with the empty leg rig home, and none of the
## armour that goes on at the gantry.
static func _left_leg_hung(game: Node) -> String:return Stages.new(game)._leg_dock("left",false)

## The manual followed up to its stage's page `page`, as a cue walk does, but with no looks: the
## walks of a long stage's later pages start there (CUE_WALKS in tools/test_inventory.py).
static func _walked(game: Node, stage: String, page: int) -> String:
	var walk = load("res://tests/kit/manual_walk.gd").new(game)
	await walk.walk(stage,page+1,page,0)
	var at: Dictionary = walk.current()
	walk.close()
	if not walk.faults.is_empty():return "; ".join(walk.faults)
	return "" if not at.is_empty() and walk._number(at)==page else stage+": the manual is not at page "+str(page)

## The hip lifted off the heavy module rig on its four magnets, hanging in free
## flight as a ride's held Space leaves it; the upper gantry is still closed and
## nobody is aboard the platform.
static func _pelvis_flight(game: Node) -> String:
	var stages = Stages.new(game)
	var crane = game.equipment.get_equipment("service_crane")
	if crane.next_route()!="pelvis":return "pelvis_flight: the next pickup is "+crane.next_route()+"."
	var error: String = stages._commands(crane,(["pickup"] if crane.station!="source" else [])+["down"])
	if not error.is_empty():return "pelvis_flight: "+error
	stages.supply_rig(crane,true)
	error = stages._commands(crane,["up"])
	if not error.is_empty():return "pelvis_flight: "+error
	crane.ride.apply({"load":Codec.pose(crane.load_pose())})
	return ""

## The hip seated on the gantry bearings with the magnets released and the jaws
## still open, the crane lowered on it, the upper gantry open: where a rider's
## release on the magnet switch leaves it.
static func _pelvis_seated(game: Node) -> String:
	var stages = Stages.new(game)
	var crane = game.equipment.get_equipment("service_crane")
	if crane.next_route()!="pelvis":return "pelvis_seated: the next pickup is "+crane.next_route()+"."
	var error: String = stages.gantry_front("upper",true)
	if error.is_empty():error = stages._commands(crane,(["pickup"] if crane.station!="source" else [])+["down"])
	if not error.is_empty():return "pelvis_seated: "+error
	stages.supply_rig(crane,true)
	error = stages._commands(crane,["up","go:receiver","down"])
	if not error.is_empty():return "pelvis_seated: "+error
	# Released and still lowered: held Space from the platform lifts the empty hook.
	stages.supply_rig(crane,false)
	return ""

## The knee fork craned onto the shin and still on its magnets, everything below
## it finished: the knee axle is the next part in.
static func _knee_axle(game: Node, side: String) -> String:
	var stages = Stages.new(game)
	var leg: String = side+"_leg";var task: String = "" if side == "left" else "right_"
	var rail = game.equipment.get_equipment("leg_rail");var carrier = game.equipment.get_equipment("foot_carrier")
	var braces = game.equipment.get_equipment("joint_restraints")
	var error := ""
	if side == "right":
		for load in ["empty_pallet","right_foot"]:
			error = stages._transfer(load)
			if error.is_empty():error = stages._park()
			if not error.is_empty():return error
	error = stages.dock_foot(carrier)
	if error.is_empty():error = stages._transfer(task+"shin")
	if not error.is_empty():return error
	# The shin's harness and clamps go on after the upper-leg beam.
	stages._fill(leg,game.runtime.definition(leg).slots.keys().filter(func(sid):return sid not in ["shin","fork","spar","harness"] and not sid.begins_with("clamp_")))
	for fixture in braces.fixtures:
		if fixture.owner == leg and fixture.spec.milestone == "shin_secured" and error.is_empty():error = stages.command(braces,"engage:"+fixture.id)
	if error.is_empty():error = stages._park()
	if error.is_empty():error = stages.jog(rail,"carriage-")
	if error.is_empty():error = stages.tail_stroke(rail,"in")
	if error.is_empty():error = stages._carrier_jogs(carrier,["drive-","lift-","turn-","drive-","lift-"])
	if error.is_empty():error = stages._transfer(task+"fork")
	return error
