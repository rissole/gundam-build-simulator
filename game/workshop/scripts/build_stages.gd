extends RefCounted
## Scripted build progression: the same equipment commands the mechanical tests use.
## Fastenings and rig attachments are supplied (Staging.fill / supplied rig state);
## this is never playtest evidence and never a save.
const Staging=preload("res://scripts/supplied_progress.gd")
const Names=preload("res://scripts/player_names.gd")
const PitStand=preload("res://scripts/pit_stand.gd")
## Stage ids, titles and player-facing descriptions live in assets/build-stages.json,
## shared with play.command and the stage picker. Boundaries and work stay here.
const DATA_PATH = "res://assets/build-stages.json"
## How far the chest's base is built where each of its later stages starts (author_chest_build.py STAGES).
const BASE_BUILT = {"chest_base_legs":"flange","chest_base_floor":"legs","chest_mounts":"ready","chest_ribs":"mounted","chest_beam":"ribbed","chest_frame":"beamed","chest_covers":"framed","chest_neck":"closed","chest_neck_walls":"closed","chest_neck_on":"closed","chest_dock_cables":"necked","chest_dock_cage":"cabled","chest_dock_rails":"caged","chest_dock_power":"railed"}
const MOUNTS = ["chest_mount_1","chest_mount_2","chest_mount_3","chest_mount_4"]
## {"groups": [{id, title}], "stages": [{id, title, group, modules, done, you_do}]}
static var DATA: Dictionary = _read()
## Every stage name, in build order.
static var ALL: Array = DATA.stages.map(func(s):return str(s.id))
## The orientation room comes first; it leaves through the hangar's west wall.
static var ORIENTATION_STAGES: Array = DATA.stages.filter(func(s):return s.group=="orientation").map(func(s):return str(s.id))
## The left foot is built before the robot structure's first stage.
static var FOOT_STAGES: Array = DATA.stages.filter(func(s):return s.group=="foot").map(func(s):return str(s.id))
static var SEQUENCE: Array = DATA.stages.filter(func(s):return not s.get("standalone",false)).map(func(s):return str(s.id))
static var STAGES: Array = SEQUENCE.filter(func(id):return id not in FOOT_STAGES and id not in ORIENTATION_STAGES)
static var TITLES: Dictionary = _titles()
## Zero-based slices of the stand manual, also used by mid-stage saves.
## The cameras and range finder have separate manuals.
const HEAD_PAGES = {
	"head_frame":Vector2i(0,9), "head_signals":Vector2i(9,22),
	"head_arms":Vector2i(22,42), "head_skull":Vector2i(42,52),
	"head_bridge":Vector2i(52,65), "head_power":Vector2i(65,68),
	"head_face":Vector2i(68,76), "head_crest":Vector2i(76,80),
}
## The hip's child assemblies built on the heavy module rig (hip-build-design.md).
const HIP_BUILDS = ["socket_l","socket_r","keel","yaw","lean"]
## Cartridge batches: built on the workbenches before each leg docks.
const BOOSTER_CHAMBERS = ["booster_chamber_1","booster_chamber_2"]
const BOOSTER_AXLES = [["booster_axle_1","booster_axle_2"],["booster_axle_3","booster_axle_4"]]
const BOOSTER_PLUGS = ["booster_fuel_plug_1","booster_fuel_plug_2"]
const BOOSTER_ENGINES = ["booster_engine_1","booster_engine_2"]
const ENGINE_STAGES = ["booster_axles", "booster_frame", "booster_beams", "booster_base", "booster_engine_pump", "booster_engine_chamber", "booster_covers"]
## How far the first booster chamber is built where each of its stages starts (author_chamber.py); the
## second is built, or swapped, in the last one.
const CHAMBER_BUILT = {"booster_chambers":"","booster_injectors":"lined","booster_casing":"closed","booster_pipes":"cased","booster_valve":"piped","booster_turnover":"valved","booster_chamber_second":"ready"}
const CYLINDERS = {"left":["cyl_1","cyl_2","cyl_3"],"right":["cyl_4","cyl_5","cyl_6"]}
const KNEE_CYLINDERS = ["knee_1","knee_2"]
## Where stage setup hangs each batch, first free first: one cartridge per
## workbench, between its two stands (the benches are free again once the left
## dock mounts batch A).
const CYLINDER_BENCHES = ["bench_1_span","bench_2_span","bench_3_span","bench_4_span"]
## Player words for each cartridge in refusals ("the first hip cylinder"):
## build ids never reach player text.
const CYLINDER_ORDINALS = {"cyl_1":"first","cyl_2":"second","cyl_3":"third","cyl_4":"fourth","cyl_5":"fifth","cyl_6":"sixth"}
# Build -> the root part the start check and refusals name.
const CORE_BUILDS = {"core_coil_1":"first core tube","core_coil_2":"second core tube","core_coil_3":"third core tube","core_coil_4":"fourth core tube",
	"core_lead_1":"first lead jacket","core_lead_2":"second lead jacket","core_lead_3":"third lead jacket","core_lead_4":"fourth lead jacket","core_cap":"cap body","core_nose_cover":"nose cover"}
const CORE_STANDS = ["prep","prep2","prep3","prep4","prep7","prep8","prep9","prep10"]
var game: Node
## Optional diagnostic observer, told before each staged control and given each
## fill, so an audit sees every control and connection in its working state.
## It implements before_control(controller, action) and fill(owner, permitted).
var observer: Object = null

func _init(workshop: Node) -> void:game=workshop

static func _read() -> Dictionary:
	var data: Variant = JSON.parse_string(FileAccess.get_file_as_string(DATA_PATH))
	assert(data is Dictionary and data.get("stages") is Array,"Cannot read "+DATA_PATH)
	return data

static func _titles() -> Dictionary:
	var titles: Dictionary = {}
	for s in DATA.stages:titles[str(s.id)] = str(s.title)
	return titles

## One stage's record from the shared data, or {}.
static func info(stage: String) -> Dictionary:
	for s in DATA.stages:
		if s.id == stage:return s
	return {}

## A group's title from the shared data.
static func group_title(group: String) -> String:
	for g in DATA.groups:
		if g.id == group:return str(g.title)
	return group

## The --stage=<name> launch flag, or "".
static func stage_flag(user_args: Array) -> String:
	for arg in user_args:
		if str(arg).begins_with("--stage="):return str(arg).trim_prefix("--stage=")
	return ""

func stages() -> Array:
	return SEQUENCE

## Errors describing why the workshop is not at the start of stage.
func stage_errors(stage: String) -> Array[String]:
	var bell := stage.begins_with("booster_bell") or stage=="backpack"
	var other_bell := bell and (stage.ends_with("_second") or stage=="backpack")
	var second := stage.trim_suffix("_second") in ENGINE_STAGES and stage.ends_with("_second") or bell
	if second:stage = stage.trim_suffix("_second")
	var which := int(second)
	var engine: String = BOOSTER_ENGINES[which]
	var errors: Array[String]=[]
	if not is_instance_valid(game):return ["Stages require the robot workshop."]
	if stage not in ALL:return ["Unknown stage: "+stage]
	var model=game.model;var rail=_equipment("leg_rail");var carrier=_equipment("foot_carrier")
	var fixture=_equipment("module_supports");var crane=_equipment("service_crane")
	_need(errors,crane.station=="park" and crane.raised and crane.attached_count()==0 and not crane.moving and crane.motion.is_empty(),"Park the empty crane raised with no motion.")
	var room=_equipment("orientation")
	if stage in ORIENTATION_STAGES:
		_need(errors,room!=null and room.manual=="none" and not room.released and not room.pin and room.door=="closed" and not (room.walked or room.jumped or room.crouched or room.zoomed),"Close the fresh orientation room's door, with no manual held.")
		_location(errors,"drive_cog","loose")
		_need(errors,model.assemblies.drive_cog.slots.keys().all(func(sid):return sid=="base" or model.assemblies.drive_cog.slots[sid].is_empty()),"The drive cog must be unbuilt.")
		_need(errors,model.items.keys().all(func(uid):return not model.items[uid].owner.is_empty() or model.items[uid].location==game.part_defs[uid].get("location","bin")),"Fresh workshop stock must remain at its authored source.")
		return errors
	_need(errors,room!=null and room.released and room.door=="locked" and room.manual=="robot" and model.assemblies.drive_cog.parent=="door_lock","Leave the orientation room with the robot manual, door locked.")
	if stage in ["arm_bone","arm_ring","arm_elbow","arm_frame","arm_joint","arm_rams","arm_lines","arm_shells","arm_tray","arm_cooler","arm_wrist","arm_ball","arm_wrist_rams","arm_wrist_power","arm_palm","arm_fingers","arm_grip","arm_mast"]:
		_need(errors,_equipment("arm_mast")!=null,"Set up the arm mast.")
		return errors
	if stage in FOOT_STAGES:
		_foot_stage_errors(errors,stage)
		errors.append_array(game.equipment.state_gate_errors())
		return errors
	var shoulder := "left_" if stage.begins_with("left_chest_") else ""
	match stage:
		"hip_frame":
			_location(errors,"pelvis","support:bulky_fixture")
			for pair in [["socket_l","socket_stand_l"],["socket_r","socket_stand_r"],["keel","keel_slide"],["yaw","heavy_rack_yoke"],["lean","heavy_rack_cradle"]]:_location(errors,pair[0],"support:"+pair[1])
			var hip=_equipment("hip_rig")
			_need(errors,hip!=null and hip.stands.values().all(func(v):return v==0.0) and hip.slide==0.0 and not hip.moving and hip.coupled.values().all(func(v):return not v),"Fresh hip rig: stands bowl-up, slide in, nothing coupled.")
			for build in HIP_BUILDS:
				var root: String=game.runtime.definition(build).get("root_slot","")
				_need(errors,game.model.assemblies[build].slots.keys().all(func(sid):return sid==root or game.model.assemblies[build].slots[sid].is_empty()),"Fresh "+build+" must have no construction supplied.")
			for pair in [["right_foot","right_foot_store"],["backpack","backpack_store"],["arm_cassette","cassette_park"],["left_arm","arm_cassette"],["right_arm","right_arm_store"],["left_leg","leg_holder"],["right_leg","leg_queue_right"],["sole_pallet","foot_rig_pallet"]]:_location(errors,pair[0],"support:"+pair[1])
			for owner in ["left_leg","right_leg","pelvis"]:
				var root: String=game.runtime.definition(owner).get("root_slot","")
				_need(errors,model.assemblies[owner].slots.keys().all(func(sid):return sid==root or model.assemblies[owner].slots[sid].is_empty()),"Fresh "+owner+" must have no construction supplied.")
			_need(errors,rail.active_assembly=="left_leg" and rail.lane=="left" and rail.can_construct() and rail.release==0 and rail.tailstock_state()=="open" and rail.headstock==0,"Fresh leg rig must support the left build at home.")
			_foot_handed_over(errors)
			_need(errors,fixture.template=="pelvis" and fixture.height==0 and not fixture.moving and fixture.source_release==0 and not fixture.locks.values().any(func(v):return v) and fixture.jaws.all(func(v):return v==1),"Fresh heavy module rig must be lowered with gantry hooks open and waist pins out.")
			_need(errors,crane.endpoints.values().all(func(end):return end.state=="stowed"),"Stow every fresh magnetic connector.")
			_need(errors,_equipment("arm_cassette").support_secured("left_arm"),"Retain the left arm on its parked arm rig.")
			for owner in ["foot","right_foot"]:_need(errors,model.milestone(owner,"complete"),"Keep the "+owner+" complete on its support.")
			_need(errors,model.items.keys().all(func(uid):return not model.items[uid].owner.is_empty() or model.items[uid].location==game.part_defs[uid].get("location","bin")),"Fresh workshop stock must remain at its authored source.")
		"hip_waist":
			_location(errors,"pelvis","support:bulky_fixture")
			_need(errors,model.milestone("pelvis","frame_ready") and model.assemblies.keel.parent=="pelvis","Build the hip frame, sockets and keel.")
			var hip=_equipment("hip_rig")
			_need(errors,hip.slide==0.0 and hip.coupled.services and not hip.moving,"Couple the services and run the keel slide in.")
		"hip_armour":
			_need(errors,model.milestone("pelvis","waist_ready") and model.milestone("yaw","rig_ready") and model.assemblies.lean.parent=="yaw","Stack the waist on the hip.")
			_need(errors,_equipment("hip_rig").coupled.cassette_upper and fixture.locks.yaw and fixture.locks.lean,"Lock the waist and couple the cassette tails.")
		"pelvis":
			_location(errors,"pelvis","support:bulky_fixture")
			_need(errors,fixture.rig_built() and fixture.waist_ready() and not fixture.gantry_work_fitted(),"Finish the hip on the rig with both waist locks in.")
			for pair in [["right_foot","right_foot_store"],["backpack","backpack_store"],["arm_cassette","cassette_park"],["left_arm","arm_cassette"],["right_arm","right_arm_store"],["left_leg","leg_holder"],["right_leg","leg_queue_right"],["sole_pallet","foot_rig_pallet"]]:_location(errors,pair[0],"support:"+pair[1])
			for owner in ["left_leg","right_leg"]:
				var root: String=game.runtime.definition(owner).get("root_slot","")
				_need(errors,model.assemblies[owner].slots.keys().all(func(sid):return sid==root or model.assemblies[owner].slots[sid].is_empty()),"Fresh "+owner+" must have no construction supplied.")
			_need(errors,rail.active_assembly=="left_leg" and rail.lane=="left" and rail.can_construct() and rail.release==0 and rail.tailstock_state()=="open" and rail.headstock==0,"Fresh leg rig must support the left build at home.")
			_foot_handed_over(errors)
			_need(errors,fixture.template=="pelvis" and fixture.height==0 and not fixture.moving and fixture.source_release==0 and fixture.jaws.all(func(v):return v==1),"Lower the heavy module rig and open the gantry hooks.")
			_need(errors,crane.endpoints.values().all(func(end):return end.state=="stowed"),"Stow every magnetic connector.")
			_need(errors,_equipment("arm_cassette").support_secured("left_arm"),"Retain the left arm on its parked arm rig.")
			for owner in ["foot","right_foot"]:_need(errors,model.milestone(owner,"complete"),"Keep the "+owner+" complete on its support.")
		"left_leg_build":
			_location(errors,"pelvis","support:pelvis_gantry")
			_need(errors,fixture.support_secured(),"Secure the gantry and both waist pins.")
			_foot_handed_over(errors)
			_need(errors,rail.active_assembly=="left_leg" and rail.can_construct(),"Select the left leg at the construction station.")
		"leg_engine","left_calf":
			_need(errors,rail.active_assembly=="left_leg" and rail._rear_up_next().is_empty(),"Roll the left leg rear up.")
			_need(errors,model.milestone("left_leg","engine_cradle_secured") and model.milestone("left_leg","cable_guard_secured") and THIGH_RUNS.all(func(sid):return not model.assemblies.left_leg.slots[sid].is_empty()),"Fit the engine cradle and thigh lines.")
			_need(errors,not model.assemblies.left_leg.slots.lower_feeds.is_empty(),"Fit the lower engine feed hoses.")
			_location(errors,"leg_engine_2","support:engine_stand")
			_need(errors,model.milestone("leg_engine_2","ready"),"Finish the lower engine.")
			if stage=="leg_engine":
				for build in game.builds:
					if str(build).begins_with("leg_engine") and str(build).ends_with("_1"):_location(errors,build,"loose")
			else:
				_location(errors,"leg_engine_1","station:bench_2_span")
				_need(errors,crane._ready_error("upper_engine").is_empty(),"Turn the engine upright on Workbench 2.")
		"hip_cylinders_a","hip_cylinders_b","left_leg_dock","right_leg_dock":
			var owner="left_leg" if stage in ["hip_cylinders_a","left_leg_dock"] else "right_leg"
			var batch: Array=CYLINDERS["left" if owner=="left_leg" else "right"]
			for build in batch:
				var named: String="the "+CYLINDER_ORDINALS[build]+" hip cylinder"
				if stage.begins_with("hip_cylinders"):_need(errors,model.assemblies[build].location=="loose" and model.assemblies[build].history.is_empty(),"Put "+named+"'s bare barrel back on its shelf.")
				else:_need(errors,model.assemblies[build].location.begins_with("station:") and model.milestone(build,"ready"),"Build "+named+" on a workbench.")
			var foot="foot" if owner=="left_leg" else "right_foot"
			_need(errors,model.milestone(owner,"structural_ready"),"Complete "+owner+" structural construction.")
			_need(errors,_equipment("shin_latches").open_error(owner).is_empty(),"Shut "+owner+"'s harness clamp latches.")
			_need(errors,_equipment("line_couplings").open_error(owner).is_empty(),"Join "+owner+"'s pipe couplings.")
			_need(errors,_equipment("joint_restraints").required_error(owner).is_empty(),"Engage every transport brace on "+owner+".")
			_need(errors,model.assemblies[foot].parent==owner,"Mount the prepared foot on "+owner+".")
			_need(errors,rail.active_assembly==owner and rail.can_construct(),"Return the active "+owner+" leg rig to its construction pose.")
		"right_leg_build":
			_leg_secured(errors,"left")
			_need(errors,model.milestone("left_leg","gantry_armour"),"Finish the left thigh's armour at the gantry.")
			_holder_home(errors)
			_carrier_home(errors)
			_need(errors,rail.active_assembly=="right_leg" and rail.can_construct(),"Select the right build on the returned leg rig.")
			_location(errors,"right_foot","support:right_foot_store")
			# Foot T06 brought pallet #1 home; its crane trip to the rest opens the stage.
			_location(errors,"sole_pallet","support:foot_rig_pallet")
			_need(errors,carrier.at_handover() and carrier.holds_pallet(),"Hold pallet #1 on the foot rig at HANDOVER.")
			_need(errors,_equipment("foot_jig").beams_stop()=="up","Let the clamp beams spring up.")
		"chest":
			_location(errors,"chest_base","support:chest_lift_bed")
			_need(errors,model.milestone("chest_base","flight"),"Finish the chest")
			for cover in ["frame_corner_r","frame_corner_l"]:_need(errors,model.milestone(cover,"ready"),"Finish the corner covers")
			_need(errors,_equipment("chest_lift").manual_state().raised,"Raise the chest lift")
		"chest_base":
			for side in ["left","right"]:_leg_secured(errors,side)
			_holder_home(errors)
			_need(errors,not rail.engaged,"Release the leg rig from the retained legs.")
			_carrier_home(errors)
			_need(errors,_equipment("foot_jig").beams_stop()=="down","Let the clamp beams draw down.")
			_location(errors,"sole_pallet","support:pallet_rest")
			_need(errors,_equipment("chest_lift").start_error().is_empty(),"Raise the chest lift.")
		"chest_base_legs","chest_base_floor":
			_need(errors,_equipment("chest_lift").start_error().is_empty(),"Raise the chest lift.")
			_location(errors,"chest_base","support:chest_lift_bed")
			_need(errors,model.milestone("chest_base",BASE_BUILT[stage]),"Finish the earlier part of the chest base.")
		"chest_mounts":
			_location(errors,"chest_base","support:chest_lift_bed")
			_need(errors,model.milestone("chest_base",BASE_BUILT[stage]),"Finish the chest base floor.")
			_need(errors,_equipment("chest_lift").manual_state().get("lowered",false),"Lower the chest lift.")
			for id in MOUNTS:_need(errors,model.assemblies[id].location=="loose" and model.assemblies[id].history.is_empty(),"Put the bare mount bases back in their drawer.")
		"chest_frame_sides":
			_location(errors,"chest_base","support:chest_lift_bed")
			_need(errors,_equipment("dock_gauge").manual_state().withdraw,"Pull the gauge out")
			for id in ["frame_side_r","frame_side_l"]:_location(errors,id,"loose")
		"chest_frame_bench":
			_location(errors,"chest_base","support:chest_lift_bed")
			for id in ["frame_side_r","frame_side_l"]:_location(errors,id,"station:"+id+"_pad")
		"chest_frame_on":
			_location(errors,"chest_base","support:chest_lift_bed")
			for id in ["frame_lower_r","frame_lower_l","frame_upper_r","frame_upper_l","frame_half_r","frame_half_l"]:
				_location(errors,id,"station:"+game.runtime.definition(id).only_station)
			_location(errors,"frame_sill","loose")
			for id in ["frame_side_r","frame_side_l"]:_location(errors,id,"station:"+id+"_pad")
		"chest_ties":
			_need(errors,_equipment("cockpit_work").made.has("final_shut"),"Shut the cockpit door")
		"chest_backs":
			_need(errors,_equipment("armour_drive").made.has("plate_e3"),"Tighten the skin screws")
		"chest_shoulder","left_chest_shoulder":
			_location(errors,"chest_base","support:chest_lift_bed")
			_need(errors,_equipment(shoulder+"socket_fork")._done("collar"),"Lock the plug collar")
		"chest_lower":
			_location(errors,"chest_base","support:chest_lift_bed")
			_need(errors,model.milestone("chest_base","frame_side_l_bolted"),"Bolt the left plate")
		"cockpit_seat":
			_location(errors,"chest_base","support:chest_lift_bed")
			_location(errors,"seat_back","loose")
		"cockpit_wheels":
			for id in ["drive_1","drive_2","rim_1","rim_2","plain_1","plain_2"]:_location(errors,id,"loose")
		"cockpit_cage":
			_location(errors,"cockpit_frame","station:floor_track")
			_need(errors,model.milestone("cockpit_frame","floor"),"Finish the floor")
		"cockpit_panels":
			_need(errors,_equipment("cockpit_work").made.has("light"),"Press the lens")
			_location(errors,"cockpit_frame","station:floor_track")
			_need(errors,model.milestone("cockpit_frame","cage"),"Finish the cage")
		"cockpit_controls":
			_location(errors,"cockpit_frame","station:floor_track")
		"cockpit_hinges":
			_location(errors,"cockpit_frame","station:floor_track")
		"cockpit_ride":
			_location(errors,"cockpit_frame","station:floor_track")
		"cockpit_windows":
			_location(errors,"cockpit_frame","station:floor_track")
		"cockpit_interior":
			_location(errors,"cockpit_frame","station:floor_track")
			_need(errors,model.milestone("cockpit_frame","panels"),"Finish the panels")
		"cockpit_floor":
			_location(errors,"cockpit_frame","loose")
			for id in ["drive_1","drive_2","plain_1","plain_2"]:
				_location(errors,id,"station:"+game.runtime.definition(id).only_station)
				_need(errors,model.milestone(id,"ready"),"Finish the wheels")
		"cockpit_pedals":
			for id in ["pedal_dampers","pedal_plate","pedal_pair"]:_location(errors,id,"loose")
		"chest_ribs":
			_location(errors,"chest_base","support:chest_lift_bed")
			_need(errors,model.milestone("chest_base",BASE_BUILT[stage]),"Screw all four cockpit mounts to the chest's floor.")
			_need(errors,_equipment("chest_lift").manual_state().get("lowered",false),"Lower the chest lift.")
		"chest_beam":
			_location(errors,"chest_base","support:chest_lift_bed")
			_need(errors,model.milestone("chest_base",BASE_BUILT[stage]),"Finish the chest's ribs and spine.")
			_need(errors,_equipment("chest_lift").manual_state().get("lowered",false),"Lower the chest lift.")
			_location(errors,"chest_beam","support:chest_channel_rack")
		"chest_frame":
			_location(errors,"chest_base","support:chest_lift_bed")
			_need(errors,model.milestone("chest_base",BASE_BUILT[stage]),"Close the frame round the shoulder beam.")
			_need(errors,_equipment("chest_lift").manual_state().get("lowered",false),"Lower the chest lift.")
			for id in ["chest_band_r","chest_band_l"]:_location(errors,id,"support:"+str(_equipment("chest_stands").data.builds[id].rack))
		"chest_covers":
			_location(errors,"chest_base","support:chest_lift_bed")
			_need(errors,model.milestone("chest_base",BASE_BUILT[stage]),"Finish the chest's top frame.")
			_need(errors,_equipment("chest_lift").manual_state().get("lowered",false),"Lower the chest lift.")

		"left_chest_hub_motor":
			_need(errors,_equipment("socket_fork")._done("collar"),"Finish the first shoulder")
		"chest_rack","left_chest_rack":
			_need(errors,_equipment(shoulder+"socket_fork")._done("press_cap"),"Finish the socket")
		"chest_spine","left_chest_spine":
			_need(errors,_equipment(shoulder+"socket_fork")._done("stow"),"Finish the socket")
		"chest_forks","left_chest_forks":
			_need(errors,_equipment(shoulder+"socket_fork")._done("bridge_screws"),"Finish the socket")
		"chest_plugs","left_chest_plugs":
			_need(errors,_equipment(shoulder+"socket_fork")._done("snap_pins"),"Finish the socket")
		"chest_trial","left_chest_trial":
			for half in [shoulder+"socket_half_1",shoulder+"socket_half_2"]:_need(errors,game.model.milestone(half,"ready"),"Finish the ring")
		"chest_halves","left_chest_halves":
			_location(errors,"socket_ball","support:ball_bowl")
			_need(errors,_equipment(shoulder+"socket_fork")._done("glide"),"Push the ball handle")
			for half in [shoulder+"socket_half_1",shoulder+"socket_half_2"]:_location(errors,half,"support:"+half+"_rack")
		"chest_bearing","left_chest_bearing":
			_location(errors,shoulder+"chest_turn","support:"+shoulder+"turn_stand")
			_need(errors,model.milestone(shoulder+"chest_turn","cup_set"),"Fasten the cup")
		"chest_cup","left_chest_cup":
			_need(errors,model.assemblies.chest_neck.parent=="chest_base","Fit the neck")
			_location(errors,shoulder+"chest_turn","support:"+shoulder+"turn_stand")
			_need(errors,model.milestone(shoulder+"chest_turn","ready"),"Lock the shoulder joint")
			_location(errors,shoulder+"chest_cup","support:"+shoulder+"cup_rack")
		"chest_turn","left_chest_turn":
			_location(errors,shoulder+"chest_hub_motor","station:prep4")
			_need(errors,_equipment(shoulder+"hub_drive").manual_proves({"owner":shoulder+"chest_hub_motor","turned":"power"}),"Run the shoulder motor")
		"stick_1","stick_2","screen_1","screen_2","screen_3","screen_4","screen_main","door_springs","pilot_door":
			_location(errors,stage,"loose")
		"front_frame","front_plates","front_left","front_tunnel","front_join","top_frame","top_roof","top_collar","back_right","back_left","belly_rails","belly_plates","belly_panel","belly_covers","top_nose":
			_location(errors,"hatch_frame","support:hatch_front" if stage.begins_with("back_") or stage.begins_with("front_") else "support:hatch_back")
			_location(errors,"chest_front","support:chest_front_stand")
			if stage.begins_with("top_"):_location(errors,"chest_top","support:chest_top_stand")
		"hatch_catch","hatch_opener","hatch_frame","hatch_works":
			_location(errors,"intake_left","station:intake_left_rack")
			if stage=="hatch_works":_location(errors,"hatch_frame","support:hatch_back")
		"intake_right_vanes","intake_right_fan","intake_right_filter","intake_left_vanes","intake_left_fan","intake_left_filter":
			var owner := stage.get_slice("_",1)
			var id := "intake_"+owner
			var section := stage.get_slice("_",2)
			_location(errors,id,"loose" if section=="vanes" else "station:bench_2_span")
			if owner=="left":_location(errors,"intake_right","station:intake_right_rack")
			if section!="vanes":
				var test := "try-vanes" if section=="fan" else "try-fan"
				_need(errors,_equipment("intake_drive").manual_proves({"owner":id,"turned":owner+"_"+test}),"Test the intake")
		"chest_dock_rails","chest_dock_power":
			_location(errors,"chest_base","support:chest_lift_bed")
			_need(errors,model.milestone("chest_base",BASE_BUILT[stage]),"Hang the ring" if stage=="chest_dock_rails" else "Fit the rails")
			_need(errors,_equipment("chest_lift").manual_state().get("raised",false),"Raise the chest lift")
		"chest_neck","chest_neck_walls","chest_neck_on","chest_dock_cables","chest_dock_cage":
			if stage=="chest_neck_walls":_need(errors,model.milestone("chest_neck","boxed"),"Screw the end plates to the neck's webs.")
			if stage=="chest_neck_on":_need(errors,model.milestone("chest_neck","ready"),"Close the neck box.")
			_location(errors,"chest_base","support:chest_lift_bed")
			_need(errors,model.milestone("chest_base",BASE_BUILT[stage]),"Close the chest's skeleton.")
			_need(errors,_equipment("chest_lift").manual_state().get("lowered",false),"Lower the chest lift.")
		"chest_front_on","chest_intakes_on","chest_hatch_on","chest_top_on","chest_air_test","chest_belly_on":
			_location(errors,"chest_base","support:chest_lift_bed")
		"chest_corners":
			for cover in ["frame_corner_r","frame_corner_l"]:_location(errors,cover,"loose")
		"core_shell":
			_need(errors,model.milestone("chest_base","corners"),"Fit the corner covers")
			_need(errors,model.milestone("pelvis","chest_connected"),"Retain and connect the chest.")
			_need(errors,model.assemblies.power_core.location=="loose" and model.assemblies.power_core.history.is_empty(),"Put the narrow keel rail back on its shelf.")
		"core_coils":
			_need(errors,model.milestone("pelvis","chest_connected"),"Retain and connect the chest.")
			_need(errors,model.milestone("power_core","shell"),"Fit the front contact.")
			_location(errors,"power_core","support:core_saddles")
			for build in CORE_BUILDS:
				_need(errors,model.assemblies[build].location=="loose" and model.assemblies[build].history.is_empty(),"Put the bare "+CORE_BUILDS[build]+" back on the waiting rack.")
		"core_door":
			_need(errors,model.milestone("power_core","wound"),"Fit the nose cover.")
			_location(errors,"power_core","support:core_saddles")
		"core_heart":
			_need(errors,model.milestone("power_core","hung") and _equipment("core_controls").made.has("power_core:hang.door"),"Hang the door")
			_location(errors,"power_core","support:core_saddles")
		"core_close":
			_location(errors,"power_core","support:core_saddles")
			_need(errors,_equipment("core_controls").made.has("power_core:lock.door"),"Throw the door lever")
		"core":
			_need(errors,_equipment("core_controls").made.has("power_core:lock.door"),"Throw the door lever")
			_need(errors,model.milestone("pelvis","chest_connected"),"Retain and connect the chest.")
			_need(errors,model.support_occupant("bulky_fixture").is_empty(),"Clear the heavy module rig.")
			_location(errors,"power_core","support:core_saddles")
			_need(errors,model.milestone("power_core","ready"),"Fit the lifting pads")
		"booster_bands","booster_pumps","booster_rings","booster_chambers","booster_injectors","booster_casing","booster_pipes","booster_valve","booster_turnover","booster_chamber_second","booster_axles","booster_frame","booster_beams","booster_base","booster_engine_pump","booster_engine_chamber","booster_covers","booster_bell","booster_bell_wall","booster_bell_tubes","booster_bell_hoops","booster_bell_mouth","booster_bell_fill","booster_bell_shield","booster_bell_lip","booster_bell_turn","backpack":
			var both := bell or stage in ENGINE_STAGES
			var on_bed: bool=CHAMBER_BUILT.has(stage) or both
			for id in BOOSTER_CHAMBERS:
				var built: String="ready" if both else CHAMBER_BUILT.get(stage,"") if id==BOOSTER_CHAMBERS[0] else ""
				if not built.is_empty():_need(errors,model.milestone(id,built),"Finish the booster chambers on the low bed.")
				else:_need(errors,model.assemblies[id].history.is_empty(),"Clear the flares on the low bed.")
			for id in ["booster_ring_1","booster_ring_2"]:
				if both or stage=="booster_chamber_second" and id=="booster_ring_1":
					_need(errors,model.assemblies[id].parent in BOOSTER_CHAMBERS,"Fit the chamber rings on the low bed.")
				elif on_bed:
					_location(errors,id,"station:"+game.runtime.definition(id).only_station)
					_need(errors,model.milestone(id,"ready"),"Finish the chamber rings on Workbench 4.")
				else:_location(errors,id,"loose")
			for id in ["booster_pump_1","booster_pump_2"]:
				if on_bed or stage=="booster_rings":
					var mounted: bool = second and id=="booster_pump_1" or (bell or stage in ["booster_engine_chamber","booster_covers"]) and id=="booster_pump_%d"%(which+1)
					if mounted:_need(errors,model.assemblies[id].parent=="booster_engine_"+id.right(1),"Mount the booster pump.")
					else:_location(errors,id,"station:"+game.runtime.definition(id).only_station)
					_need(errors,model.milestone(id,"ready"),"Finish the pump on Workbench 3.")
				else:_location(errors,id,"loose")
			for id in ["booster_band_1","booster_band_2"]:
				if stage!="booster_bands":
					_location(errors,id,"station:"+game.runtime.definition(id).only_station)
					_need(errors,model.milestone(id,"ready"),"Pin the clamp band on the workbench.")
				else:_location(errors,id,"loose")
			if second:
				_need(errors,model.milestone(BOOSTER_ENGINES[0],"ready") and _equipment("engine_frame").manual_proves({"owner":BOOSTER_ENGINES[0],"turned":"studs"}),"Finish the covers on the first engine.")
				_location(errors,BOOSTER_ENGINES[0],"support:engine_cart")
			for id in BOOSTER_AXLES[which]:
				if stage!="booster_axles" and both:_need(errors,_equipment("axle_nut").finished(id),"Finish the axles on the axle block.")
				else:_location(errors,id,"loose")
			for id in [BOOSTER_PLUGS[which]]:
				if stage!="booster_axles" and both:_need(errors,model.milestone(id,"ready") and _equipment("fuel_plug").finished(id),"Finish the fuel plug on Workbench 4.")
				else:_location(errors,id,"loose")
			if (bell or stage in ["booster_engine_chamber","booster_covers"]):
				_need(errors,model.milestone(engine,"loomed"),"Finish the thrust frame on the engine cart.")
				if stage!="booster_engine_chamber":_need(errors,model.milestone(engine,"bolted"),"Screw the booster chamber onto the barrel.")
				if bell:
					var frame = _equipment("engine_frame")
					_need(errors,model.milestone(engine,"ready") and frame.manual_proves({"owner":engine,"turned":"studs"}),"Finish the covers on the booster engine.")
					_location(errors,engine,"support:engine_cart_2")
					_bell_start(errors,1,"backpack" if other_bell else stage)
					_bell_start(errors,2,stage if other_bell else "booster_bell")
			elif stage=="booster_beams":_need(errors,model.milestone(engine,"axled_2"),"Screw both axles onto the joint flange.")
			elif stage=="booster_base":_need(errors,model.milestone(engine,"rear"),"Finish the rear socket on the thrust frame.")
			elif stage=="booster_engine_pump":_need(errors,model.milestone(engine,"bracketed"),"Finish the pump brackets on the thrust frame.")
			else:_location(errors,engine,"support:plate_rack_%d"%(2*which+1))
			var guide=_equipment("core_guide")
			_need(errors,guide.active and guide.secured() and is_equal_approx(guide.travel,guide.spec.travel) and model.assemblies.power_core.parent=="chest_base" and not guide.moving,"Retain and connect the seated core before releasing its crane.")
			_need(errors,model.support_occupant("bulky_fixture").is_empty(),"Clear the heavy module rig.")
			_location(errors,"backpack","support:backpack_store")
		"left_arm":
			for unit in [1,2]:
				_bell_start(errors,unit,"backpack")
				_location(errors,"booster_engine_%d"%unit,"support:engine_cart" if unit==1 else "support:engine_cart_2")
			var pack=_equipment("backpack_hinge")
			_need(errors,model.milestone("chest_base","backpack_connected") and pack.active and pack.angle==1 and pack.retained() and pack.covers.all(func(v):return v) and not pack.moving and pack.motion.is_empty(),"Close, latch and cover the connected backpack.")
			_location(errors,"arm_cassette","support:cassette_park")
			_need(errors,_equipment("arm_cassette").support_secured("left_arm"),"Retain the left arm on its parked arm rig.")
		"right_arm":
			_need(errors,_equipment("left_shoulder").secured(),"Secure the left shoulder.")
			_location(errors,"right_arm","support:right_arm_store")
		"pauldrons":
			for side in ["left","right"]:_need(errors,_equipment(side+"_shoulder").secured(),"Secure the "+side+" shoulder.")
		"head_frame","head_signals","head_eye","head_arms","head_range","head_skull","head_second","head_bridge","head_power","head_face","head_crest","arm_finger","complete":
			for side in ["left","right"]:
				_need(errors,model.milestone("chest_base",side+"_pauldron_closed"),"Retain and close the "+side+" pauldron.")
				_need(errors,_equipment(side+"_pauldron_receiver").operations_released(),"Release the "+side+" arm's joint and digit restraints.")
			_need(errors,model.support_occupant("bulky_fixture").is_empty(),"Clear the heavy module rig.")
			for side in ["upper","lower"]:_need(errors,model.milestone("left_leg",side+"_engine_secured"),"Secure the "+side+" calf engine.")
	if stage in ["head_arms","head_range","head_skull","head_second","head_bridge"]:_need(errors,_equipment("eye_drive").stored(),"Carry the eye to aisle 6")
	if stage=="head_bridge":_need(errors,_equipment("second_drive").stored(),"Carry the second eye to aisle 6")
	var after_bridge := stage in ["head_power","head_face","head_crest","arm_finger","complete"]
	if after_bridge or stage in ["head_second","head_bridge"]:_need(errors,model.milestone("head_frame","skull"),"Fit the brow")
	if after_bridge:_check_stand(errors,stage)
	if stage=="complete":_need(errors,_equipment("finger_drive").stored(),"Carry the finger to aisle 5")
	if stage in ["head_skull","head_second","head_bridge"]:_need(errors,_equipment("range_drive").stored(),"Carry the finder to aisle 6")
	if after_bridge or stage in ["head_signals","head_eye","head_arms","head_range","head_skull","head_second","head_bridge"]:
		_need(errors,model.milestone("head_frame","frame"),"Build the head frame")
	if after_bridge or stage in ["head_eye","head_arms","head_range","head_skull","head_second","head_bridge"]:
		_need(errors,model.milestone("head_frame","signals"),"Fit the bridge keepers")
	if after_bridge or stage in ["head_range","head_skull","head_second","head_bridge"]:
		_need(errors,model.milestone("head_frame","arms"),"Fit the brow arms")
	if SEQUENCE.find(stage)>=SEQUENCE.find("right_arm"):
		_need(errors,crane.endpoints.values().all(func(end):return end.state=="stowed"),"Stow every arm magnetic connector.")
	if SEQUENCE.find(stage)>SEQUENCE.find("chest"):
		_need(errors,model.assemblies.chest_base.parent=="pelvis" and model.milestone("pelvis","chest_connected"),"Connect the chest to the waist.")
		_need(errors,model.assemblies.cockpit_frame.parent=="chest_base","Latch the cockpit.")
		_need(errors,model.support_occupant("chest_lift_bed").is_empty(),"Clear the chest lift.")
	# Supplied progress obeys slot state gates: no filled slot contradicts one.
	errors.append_array(game.equipment.state_gate_errors())
	return errors

## Check each independent load, including both locked saddles after the table work.
func _bell_start(errors: Array[String], unit: int, stage: String) -> void:
	var id := "booster_bell_%d"%unit
	var suffix := "" if unit==1 else "_2"
	var table := _equipment("bell_table"+suffix)
	var frame := _equipment("engine_frame")
	var model: AssemblyModel = game.model
	if stage in ["booster_bell","booster_bell_wall","booster_bell_tubes","booster_bell_hoops","booster_bell_mouth"]:
		_need(errors,model.items[table.lower_id].location=="support:bell_lower_rack_%d"%unit,"Return the lower ring to the rack.")
	if stage=="booster_bell":
		_location(errors,id,"support:bell_neck_rack_%d"%unit)
		_need(errors,model.items[table.upper_id].location=="support:bell_upper_rack_%d"%unit,"Return the upper ring to the rack.")
		return
	_location(errors,id,"support:bell_bed_%d"%unit if stage=="backpack" else "support:bell_table_1")
	_need(errors,model.milestone(id,"plated") and frame.manual_proves({"owner":id,"turned":"eyes"}) and frame.manual_proves({"owner":id,"turned":"plate_pin"}),"Finish the tube plate on the turntable.")
	if stage=="booster_bell_wall":return
	_need(errors,model.milestone(id,"walled"),"Clip the bell seams together.")
	if stage=="booster_bell_tubes":return
	_need(errors,model.milestone(id,"tubed"),"Screw down the tube banks.")
	if stage=="booster_bell_hoops":return
	_need(errors,model.milestone(id,"hooped"),"Bolt the hoops shut.")
	if stage=="booster_bell_mouth":return
	_need(errors,model.milestone(id,"wedged") and frame.manual_proves({"owner":id,"turned":"wedges"}),"Tap the wedges through.")
	if stage=="booster_bell_fill":return
	_need(errors,model.milestone(id,"closed") and table.flask.filled,"Fill the bell and close both ports.")
	if stage=="booster_bell_shield":return
	_need(errors,model.milestone(id,"shielded") and table.stud.active.is_empty(),"Lock the petal studs.")
	if stage=="booster_bell_lip":return
	_need(errors,model.milestone(id,"lipped"),"Screw down the bell lip.")
	if stage=="booster_bell_turn":return
	var bed := _equipment("bell_bed"+suffix)
	_need(errors,model.milestone(id,"ready") and bed.pinned and bed.locked and bed.proved,"Roll the bell a full turn.")

## Runs only this stage's forward work, up to the next stage's boundary.
func complete(stage: String) -> String:
	var errors=stage_errors(stage)
	if not errors.is_empty():return stage+": "+"; ".join(errors)
	var shoulder := "left_" if stage.begins_with("left_chest_") else ""
	var bell_unit := 2 if stage.ends_with("_second") else 1
	var bell_id := "booster_bell_%d"%bell_unit
	match stage:
		"orientation":return _orientation()
		"arm_lines":return _arm_ready(stage,"lines.10")
		"arm_shells":return _arm_ready(stage,"shells.1")
		"arm_tray":return _arm_ready(stage,"tray.1")
		"arm_cooler":return _arm_ready(stage,"cooler.1")
		"arm_wrist":return _arm_ready(stage,"wrist.1")
		"arm_ball":return _arm_ready(stage,"wrist.19")
		"arm_wrist_power":return _arm_ready(stage,"lines.29")
		"arm_wrist_rams":return _arm_ready(stage,"wramRear.1")
		"arm_palm":return _arm_ready(stage,"palm.1")
		"arm_fingers":return _arm_ready(stage,"finger+140.12")
		"arm_grip":return _arm_ready(stage,"thumb.1")
		"arm_rams":return _arm_ready(stage,"ramIn.1")
		"arm_joint":return _arm_ready(stage,"elbow.6")
		"arm_frame":return _arm_ready("arm_frame","inserts")
		"arm_elbow":return _arm_ready("arm_elbow","jack")
		"arm_ring":return _ring_ready()
		"arm_bone":return _bone_ready()
		"arm_mast":return _mast_ready()
		"foot":return _foot_frame()
		"actuator":return _foot_core()
		"foot_drives":return _foot_drives()
		"foot_sole":return _foot_sole()
		"hip_frame":return _hip_frame()
		"hip_waist":return _hip_waist()
		"hip_armour":return _hip_armour()
		"hip_cylinders_a":return _hip_cylinders("left")
		"hip_cylinders_b":return _hip_cylinders("right")
		"pelvis":return _pelvis()
		"left_leg_build":return _leg_build("left")
		"right_leg_build":return _leg_build("right")
		"left_leg_dock":return _leg_dock("left")
		"right_leg_dock":return _leg_dock("right")
		"chest":return _chest()
		"chest_base":return _base_up_to("flange")
		"chest_base_legs":return _base_up_to("legs")
		"chest_base_floor":return _base_floor()
		"chest_mounts":return _chest_mounts()
		"chest_ribs":return _chest_grown("ribbed")
		"chest_beam":return _shoulder_beam()
		"chest_frame":return _top_frame()
		"chest_covers":return _covers_and_posts()
		"chest_neck":return _neck_up_to("boxed")
		"chest_neck_walls":return _neck_up_to("ready")
		"chest_neck_on":return _neck_on()
		"chest_dock_cables":return _dock_cables()
		"chest_dock_cage":return _dock_cage()
		"chest_dock_rails":return _dock_rails()
		"chest_dock_power":return _dock_power()
		"chest_frame_sides":
			var error:=supply_rails(9999,"chest_frame_sides")
			return error
		"chest_frame_bench":
			return supply_rails(9999,"chest_frame_bench")
		"chest_frame_on":
			return supply_rails(9999,"chest_frame_on")
		"chest_shoulder","left_chest_shoulder":return supply_rails(9999,stage)
		"chest_backs":
			_equipment("armour_drive").work("back_right","pair_backs")
			return supply_rails(9999,stage)
		"chest_lower":
			supply_chest_height(_equipment("chest_lift"),"down")
			return ""
		"cockpit_seat":return supply_seat()
		"cockpit_pedals":return _equipment("pedal_bench").supply(self)

		"chest_hub_motor","left_chest_hub_motor":return _shoulder_motor(shoulder)
		"chest_turn","left_chest_turn":return _shoulder_joint(shoulder)
		"chest_cup","left_chest_cup":return _finish_cup(shoulder)
		"chest_bearing","left_chest_bearing":return _bearing(shoulder)
		"chest_trial","left_chest_trial":return _socket_pages(31,34,shoulder)
		"chest_rack","left_chest_rack":return _socket_pages(34,36,shoulder)
		"chest_spine","left_chest_spine":return _socket_pages(36,41,shoulder)
		"chest_forks","left_chest_forks":return _socket_pages(41,44,shoulder)
		"chest_plugs","left_chest_plugs":return _socket_pages(44,47,shoulder)
		"chest_halves","left_chest_halves":return _ring_halves(shoulder)
		"cockpit_wheels":return supply_cockpit(stage)
		"cockpit_cage":return supply_cockpit(stage)
		"cockpit_panels":return supply_cockpit(stage)
		"cockpit_controls":return supply_cockpit(stage)
		"cockpit_hinges":return supply_cockpit(stage)
		"cockpit_ride":return supply_cockpit(stage)
		"cockpit_windows":return supply_cockpit(stage)
		"chest_ties":return _cockpit_in()
		"cockpit_interior":return supply_cockpit(stage)
		"cockpit_floor":return supply_cockpit(stage)
		"front_frame","front_plates","front_left","front_tunnel","front_join","top_frame","top_roof","top_collar","back_right","back_left","belly_rails","belly_plates","belly_panel","belly_covers","top_nose":return supply_armour(stage)
		"hatch_catch","hatch_opener","hatch_frame","hatch_works":return supply_hatch(stage)
		"intake_right_vanes","intake_right_fan","intake_right_filter","intake_left_vanes","intake_left_fan","intake_left_filter":return supply_intake(stage)
		"stick_1","stick_2","screen_1","screen_2","screen_3","screen_4","screen_main","door_springs","pilot_door":return supply_bench(stage)
		"chest_front_on","chest_intakes_on","chest_hatch_on","chest_top_on","chest_air_test","chest_belly_on":return supply_rails(9999,stage)
		"chest_corners":return supply_rails(9999,stage)
		"core_shell":return _core_shell()
		"core_coils":return _core_coils()
		"core_door":return finish_door()
		"core_heart":return finish_heart()
		"core_close":return finish_lid()
		"core":return _core()
		"booster_bands":return _booster_bands()
		"booster_pumps":return _booster_pumps()
		"booster_rings":return _booster_rings()
		"booster_chambers":return _booster_chamber(0,"lined")
		"booster_injectors":return _booster_chamber(0,"closed")
		"booster_casing":return _booster_chamber(0,"cased")
		"booster_pipes":return _booster_chamber(0,"piped")
		"booster_valve":return _booster_chamber(0,"valved")
		"booster_turnover":return _booster_turnover(0)
		"booster_chamber_second":return _booster_whole(1)
		"booster_axles_second":return _booster_axles(1)
		"booster_frame_second":return _booster_frame(1)
		"booster_beams_second":return _booster_beams(1)
		"booster_base_second":return _booster_base(1)
		"booster_engine_pump_second":return _booster_engine_pump(1)
		"booster_engine_chamber_second":return _booster_engine_chamber(1)
		"booster_covers_second":return _booster_covers(1)
		"booster_axles":return _booster_axles()
		"booster_frame":return _booster_frame()
		"booster_beams":return _booster_beams()
		"booster_base":return _booster_base()
		"booster_engine_pump":return _booster_engine_pump()
		"booster_engine_chamber":return _booster_engine_chamber()
		"booster_covers":return _booster_covers()
		"booster_bell","booster_bell_second":return _booster_bell(bell_unit)
		"booster_bell_wall","booster_bell_wall_second":return fill_whole(bell_id,game.runtime.definition(bell_id).milestones.walled)
		"booster_bell_tubes","booster_bell_tubes_second":return fill_whole(bell_id,game.runtime.definition(bell_id).milestones.tubed)
		"booster_bell_hoops","booster_bell_hoops_second":return fill_whole(bell_id,game.runtime.definition(bell_id).milestones.hooped)
		"booster_bell_mouth","booster_bell_mouth_second":return _booster_mouth(bell_unit)
		"booster_bell_fill","booster_bell_fill_second":
			_fill(bell_id,["BP-270__%03d"%bell_unit])
			_equipment("bell_table_2" if bell_unit==2 else "bell_table").flask.supply()
			return fill_whole(bell_id,game.runtime.definition(bell_id).milestones.closed)
		"booster_bell_shield","booster_bell_shield_second":return fill_whole(bell_id,game.runtime.definition(bell_id).milestones.shielded)
		"booster_bell_lip","booster_bell_lip_second":return fill_whole(bell_id,game.runtime.definition(bell_id).milestones.lipped)
		"booster_bell_turn","booster_bell_turn_second":return _booster_turn(bell_unit)
		"backpack":return _backpack()
		"left_arm":return _arm("left")
		"right_arm":return _arm("right")
		"pauldrons":return _pauldrons()
		"head_frame","head_signals","head_arms","head_skull","head_bridge","head_power","head_face","head_crest":
			var span: Vector2i = HEAD_PAGES[stage]
			return _supply_stand(span.x,span.y)
		"head_eye":return _supply_eye()
		"head_second":return _supply_head_build("head_second")
		"arm_finger":return _supply_head_build("arm_finger")
		"head_range":return _supply_head_build("head_range")
		"leg_engine":return _bench_engine()
		"left_calf":return _leg_build("left",true)
	return stage+": No completion is defined for the last stage."

## The standalone mast stages supply no robot delivery work.
func _arm_ready(stage: String, cue: String) -> String:
	var mast = _equipment("arm_mast")
	if mast==null or mast.job==null or mast.job.book()!=stage or mast.guide.cue!=cue:
		return "Set up the frame cart" if stage=="arm_frame" else "Set up the elbow"
	if mast.height!=4.5 or mast.ring.step!=mast.Ring.END:return "Raise the mast"
	if stage=="arm_shells" or (mast.BENCHES.has(stage) and stage not in mast.HAND):return "" if mast.cart.docked() else "Dock the cart"
	if not mast.cart.parked():return "Park the cart"
	return mast.blocked_reason

func _ring_ready() -> String:
	var mast = _equipment("arm_mast")
	if mast.ring==null or not mast.motor.done() or mast.guide.cue!="pad":return "Set up the roll ring"
	return mast.blocked_reason

func _bone_ready() -> String:
	var mast = _equipment("arm_mast")
	if mast.build==null or mast.build.capture()!=mast.Bone.HOME:return "Start with empty trestles"
	if mast.guide.cue!="bone.1" or not mast.cart.parked():return "Park the cart"
	return mast.blocked_reason

func _mast_ready() -> String:
	var mast = _equipment("arm_mast")
	if mast.capture()!=mast.HOME:return "Lower the mast and open the jaws"
	return mast.blocked_reason

## Runs earlier stages from a fresh workshop, yielding between their commands.
func run_to(stage: String, progress: Callable = Callable()) -> String:
	if stage not in ALL:return "Unknown stage: "+stage
	var fresh=stage_errors(stages()[0])
	if not fresh.is_empty():return "Fresh workshop required: "+"; ".join(fresh)
	if stage in ["arm_bone","arm_ring","arm_elbow","arm_frame","arm_joint","arm_rams","arm_lines","arm_shells","arm_tray","arm_cooler","arm_wrist","arm_ball","arm_wrist_rams","arm_wrist_power","arm_palm","arm_fingers","arm_grip","arm_mast"]:
		if progress.is_valid():progress.call(TITLES.orientation)
		var error := complete("orientation")
		if not error.is_empty():return error
		var mast = preload("res://scripts/arm_mast.gd")
		if progress.is_valid():progress.call(TITLES[stage])
		mast.install(game)
		if stage in ["arm_ring","arm_elbow","arm_frame","arm_joint","arm_rams","arm_tray","arm_cooler","arm_wrist","arm_ball","arm_wrist_rams","arm_wrist_power","arm_palm","arm_fingers","arm_grip","arm_lines","arm_shells"]:
			var unit = _equipment("arm_mast")
			if stage in ["arm_fingers","arm_grip"]:
				var hoist = _equipment("floor_hoist")
				var ready: Dictionary = hoist.capture()
				ready.at = [23.32,2.04,PI/2]
				ready.height = 1.65 if stage=="arm_grip" else 1.85
				hoist.apply(ready)
			if stage in ["arm_lines","arm_shells"]:unit.start_lines(stage=="arm_shells")
			elif unit.BENCHES.has(stage):unit.start_joint(true,stage)
			elif stage in ["arm_joint","arm_rams"]:unit.start_joint(stage=="arm_rams")
			elif stage!="arm_ring":unit.start_elbow(stage=="arm_frame")
			else:unit.start_ring()
			if stage in ["arm_joint","arm_rams","arm_tray","arm_cooler","arm_wrist","arm_ball","arm_wrist_rams","arm_wrist_power","arm_palm","arm_fingers","arm_grip","arm_lines","arm_shells"]:game.player_controller.arrive(Vector3(18.48,.04,-1.66),unit.job.entry().point)
			elif stage=="arm_frame":game.player_controller.arrive(Vector3(18.31,.04,-3.37),unit.job.entry().point)
			else:game.player_controller.arrive(Vector3(17.74,.04,.43),unit.cart.entry_for("bar").point)
			return complete(stage)
		if stage=="arm_bone":
			var machine = _equipment("arm_mast")
			machine.start_bone()
			game.player_controller.arrive(mast.Bone.STAND,machine.build.entry().point)
			return complete(stage)
		game.player_controller.arrive(mast.JAWS,_equipment(stage).kit.grip_point("jaws"))
		return complete(stage)
	for s in stages():
		if progress.is_valid():progress.call(TITLES[s])
		var errors=stage_errors(s)
		if not errors.is_empty():return s+": "+"; ".join(errors)
		if s==stage:return prepare_start(stage)
		var error=complete(s)
		if not error.is_empty():return error
		await game.get_tree().process_frame
	return "Unknown stage: "+stage

## Shared mechanical settling; supplied progress does not bypass interlocks.
func settle(controller: Node, limit: int = 1600) -> String:
	for tick in range(limit):
		if not controller.moving:return controller.blocked_reason
		_access_physics()
		controller.physics(.1)
	# A held lift waits for its obstruction instead of refusing the request.
	var held: String = str(controller.get("blocked_reason")) if controller.get("blocked_reason") != null else ""
	return "Motion did not settle within "+str(limit)+" ticks."+("" if held.is_empty() else " "+held)

## The gantry fronts, plus the rope gates that ride on the upper leaves; in play
## both follow every frame, so a front opened mid-stage must move its gates too.
func _access_physics() -> void:
	_equipment("workshop_access").physics(.1)
	var rope=_equipment("rope_access")
	if rope!=null:rope.physics(.1)

func command(controller: Node, action: String) -> String:
	var step: String=controller.equipment_id+" "+action
	_observe(controller,action)
	var error: String=game.equipment.hold_error(controller,action)
	if error.is_empty():error=controller.request(action)
	if error.is_empty():error=settle(controller)
	return "" if error.is_empty() else step+": "+error

## Holds one operated-rig arrow, exactly as Hold E does, until it reaches its
## next stop; then releases it. Waiting for gates or decks keeps it held.
func jog(controller: Node, action: String, limit: int = 1600) -> String:
	var step: String=controller.equipment_id+" "+action
	var error: String=game.equipment.control_error(controller,action)
	if not error.is_empty():return step+": "+error
	_observe(controller,action)
	controller.set_jog(action)
	var stuck: int=0
	for tick in range(limit):
		_access_physics()
		controller.physics(.1)
		if controller.jog_settled():break
		# Only the gantry moves beside it here: anything else in its way stays there.
		stuck=0 if str(controller.blocked_reason).is_empty() or _equipment("workshop_access").moving else stuck+1
		if stuck>=20:break
	var settled: bool=controller.jog_settled();var held: String=controller.blocked_reason
	controller.set_jog("")
	return "" if settled else step+": The jog did not reach its stop."+("" if held.is_empty() else " "+held)

## The dock button's two holds: up to just short of the hip, then the seat.
func seat_leg(rail: Node) -> String:
	var error: String=jog(rail,"rise+")
	return jog(rail,"rise+") if error.is_empty() else error

## Throws the transfer table lever to the notch at x and waits for the table.
func index_to(rail: Node, x: float) -> String:
	_observe(rail,"lever")
	var error: String=rail.throw_lever(x)
	if error.is_empty():error=settle(rail)
	if error.is_empty() and not is_equal_approx(rail.index_x,x):error="The table did not reach X"+str(x)+"."
	return "" if error.is_empty() else "leg_rail lever: "+error

## One tailstock stroke (in, away, open), run as the player's E tap on the
## grip runs it: the tap must choose that stroke now.
func tail_stroke(rail: Node, kind: String) -> String:
	if rail.tap_stroke()!=kind:return "leg_rail tailstock "+kind+": the tap runs "+rail.tap_stroke()+" here."
	var error: String=command(rail,"tailstock")
	return "" if error.is_empty() else error+" ("+kind+")"

## The other strongback's clamps lever thrown up: that leg becomes the active
## one, then its clamps grab (NEXT LEG is cut, rig redesign B5).
func grab_next_leg(rail: Node) -> String:
	_observe(rail,"next_leg")
	var error: String=rail.request("next_leg")
	if error.is_empty():error=command(rail,"clamps")
	return "" if error.is_empty() else "leg_rail next leg's clamps: "+error

## The headstock to grip or park, by the player's E tap on its grip.
func head_stroke(rail: Node, kind: String) -> String:
	if rail.head_tap()!=kind:return "leg_rail headstock "+kind+": the tap runs "+rail.head_tap()+" here."
	var error: String=command(rail,"headstock")
	return "" if error.is_empty() else error+" ("+kind+")"

## The leg from its leg clamps to the hip and foot clamps, and back: a load that
## goes on where a leg clamp's nose stands (`leg_clamps` "open") needs the first.
func hold_by_ends(rail: Node) -> String:
	if rail.release==5:return ""
	var error: String=head_stroke(rail,"grip") if rail.head_tap()=="grip" else ""
	return command(rail,"clamps") if error.is_empty() else error
func back_to_clamps(rail: Node) -> String:
	var error: String=command(rail,"clamps") if rail.release==5 else ""
	return head_stroke(rail,"park") if error.is_empty() and rail.headstock>rail.EPS else error

## The leg raised and rolled rear up, for a load that lands on its rear (`leg_pose`
## "rear_up"), and lowered front up again, walkways stowed. The hip and foot clamps keep
## it either way.
func turn_rear_up(rail: Node) -> String:
	var error: String=hold_by_ends(rail)
	if error.is_empty() and rail.roll_height_m<rail._lift_max()-rail.EPS:error=jog(rail,"lift+")
	if error.is_empty() and rail.roll_deg<180-rail.EPS:error=jog(rail,"roll+")
	return error
func turn_front_up(rail: Node) -> String:
	if rail.roll_height_m<=rail.EPS:return ""
	var error: String=""
	for side in ["gallery_l","gallery_r"]:
		if error.is_empty():error=gallery_to(rail,side,0)
	if error.is_empty() and rail.roll_deg>rail.EPS:error=jog(rail,"roll-")
	if error.is_empty() and rail.roll_height_m>rail.EPS:error=jog(rail,"lift-")
	return error

## One gallery lever to STOW (0), LOW (1) or HIGH (2).
func gallery_to(rail: Node, side: String, stop: int) -> String:
	if absf(float(rail.get(side))-stop)<=rail.EPS:return ""
	_observe(rail,side)
	var error: String=rail.throw_gallery(side,stop)
	if error.is_empty():error=settle(rail)
	return "" if error.is_empty() else "leg_rail "+side+": "+error

## Operates one gantry front ("upper" leaves or "lower" front) from its panel.
## Nothing opens or closes either automatically.
func gantry_front(front: String, open: bool) -> String:
	var access=_equipment("workshop_access")
	if (access.front_open(front) if open else access.front_closed(front)):return ""
	return command(access,front+("_open" if open else "_close"))

func supply_rig(crane: Node, attached: bool) -> void:
	var state: Dictionary=crane.capture()
	for index in range(crane.END_IDS.size()):state.endpoints[crane.END_IDS[index]]={"state":"attached" if attached else "stowed","point":crane.POINT_IDS[index] if attached else ""}
	crane.apply(state)
	if crane._adapter()!=null:crane._adapter().settle()

func _observe(controller: Node, action: String) -> void:
	if observer!=null:observer.before_control(controller,action)
func _fill(owner: String, permitted: Array = []) -> void:
	if observer!=null:observer.fill(owner,permitted)
	else:Staging.fill(game,owner,permitted)
func _equipment(id: String) -> Node:return game.equipment.get_equipment(id)
func _need(errors: Array[String], okay: bool, message: String) -> void:
	if not okay:errors.append(message)
func _location(errors: Array[String], owner: String, location: String) -> void:
	_need(errors,game.model.assemblies[owner].location==location,owner+" must be at "+location+".")
func _holder_home(errors: Array[String]) -> void:
	var rail=_equipment("leg_rail")
	_need(errors,rail.at_home(),"Return the leg rig home and finish its release motion.")
## The foot rig docks the foot on its leg: lift to TRAVEL, drive to the leg
## rig, tip to seat (each control to its stop).
func dock_foot(carrier: Node) -> String:return _carrier_jogs(carrier,["lift+","drive+","turn+"])

## The foot rig's controls worked one after another, each to its stop.
func _carrier_jogs(carrier: Node, actions: Array) -> String:
	for action in actions:
		var error: String=jog(carrier,action)
		if not error.is_empty():return error
	return ""

func _carrier_home(errors: Array[String]) -> void:
	var carrier=_equipment("foot_carrier")
	_need(errors,carrier.path<=carrier.EPS and not carrier.carrying() and not carrier.moving and carrier.handoff.is_empty(),"Return the empty foot carrier home.")
func _leg_secured(errors: Array[String], side: String) -> void:
	_need(errors,game.model.assemblies[side+"_leg"].parent=="pelvis","Mount the "+side+" leg at its hip.")
	_need(errors,_equipment("joint_restraints").required_error(side+"_leg").is_empty(),"Keep the "+side+" leg transport braces engaged.")
	var locks=_equipment("captive_controls")
	_need(errors,locks.locked.keys().filter(func(id):return id.begins_with(side+"_")).all(func(id):return locks.locked[id]),"Engage every "+side+" hip captive lock.")
func _commands(controller: Node, actions: Array) -> String:
	for action in actions:
		var error=command(controller,action)
		if not error.is_empty():return error
	return ""
func _transfer(task: String) -> String:
	# The player's console path: the crane's next pickup must be this stage's load.
	var crane=_equipment("service_crane")
	if crane.next_route()!=task:return "service_crane: next pickup is "+crane.next_route()+", not "+task+"."
	var error=gantry_front("upper",true)
	if error.is_empty() and crane.tasks[task].get("leg_clamps","")=="open":error=hold_by_ends(_equipment("leg_rail"))
	if error.is_empty() and crane.tasks[task].get("leg_pose","")=="rear_up":error=turn_rear_up(_equipment("leg_rail"))
	if not error.is_empty():return error
	# A stand in the floor is up before the crane comes, without the wait it has in play.
	for end in ["source_equipment","receiver_equipment"]:
		var stand: Node=_equipment(crane.tasks[task].get(end,""))
		if stand is PitStand:stand.settle()
	# Every supplied cradle trip starts just after H08, including the input fixtures.
	if task=="engine_cradle":_fill("left_leg",_slots("left_leg",["rear_lug"]))
	for front in crane.tasks[task].get("needs_front",[]):
		error=gantry_front(front,true)
		if not error.is_empty():return error
	error=_commands(crane,(["pickup"] if crane.task!=task or crane.station!="source" else [])+["down"])
	if not error.is_empty():return error
	supply_rig(crane,true)
	if task.begins_with("joined_"):_equipment("engine_bed").supply(false)
	error=_commands(crane,["up","go:receiver","down"])
	# A crane that let go still runs its way empty.
	var load: Dictionary=game.model.assemblies.get(crane.tasks[task].load_uid,{})
	if error.is_empty() and load.get("location","")=="support:"+crane.tasks[task].source_support:return "service_crane: "+task+" stayed behind."
	return error
func _park() -> String:
	var crane=_equipment("service_crane");supply_rig(crane,false)
	var error=gantry_front("upper",true)
	if error.is_empty():error=_commands(crane,["up","go:park"])
	if error.is_empty():error=gantry_front("upper",false)
	if error.is_empty():error=gantry_front("lower",false)
	return error

## Builds the drive cog, seats and pins it, and leaves the room with the robot
## manual, the door locked behind; the player stands at the hangar spawn.
func _orientation() -> String:
	var error: String=game.automation.suspend_at_station("drive_cog","prep5")
	if not error.is_empty():return "drive_cog: "+error
	_fill("drive_cog")
	if not game.model.milestone("drive_cog","prepared"):return "drive_cog: the supplied cog is not prepared."
	error=game.model.move_assembly("drive_cog","held")
	if not error.is_empty():return "drive_cog: "+error
	var result: Dictionary=game.model.install("door_lock","cog","drive_cog")
	if not result.ok:return "door_lock: "+str(result.get("error",""))
	game.mount_build("drive_cog")
	_equipment("orientation").supply_complete()
	game.player_controller.spawn(game.SPAWN)
	return ""

## Slots of the owner, in authored order, whose ids start with one of prefixes.
func _slots(owner: String, prefixes: Array) -> Array:
	return game.runtime.definition(owner).slots.keys().filter(func(sid):return prefixes.any(func(p):return sid==p or sid.begins_with(p+"/")))

func _rig(action: String) -> String:return command(_equipment("hip_rig"),action)

## Runners resume part-done work: a toggle runs only when its state is not reached.
func _rig_once(action: String) -> String:
	var hip=_equipment("hip_rig");var arg: String=action.get_slice(":",1)
	match action.get_slice(":",0):
		"turn":if hip.stands[arg]==1.0:return ""
		"couple":if hip.coupled[arg]:return ""
	return _rig(action)
func _lock_once(key: String) -> String:
	var fixture=_equipment("module_supports")
	return "" if fixture.locks[key] else command(fixture,"lock:"+key)

## A rig crane trip, its retention, then the empty crane parked. A trip already
## delivered is not repeated.
## Rig trips stay inside the heavy module bay: no gantry fronts, and the empty
## crane rises and goes straight on to the next pickup (_hip_park ends a stage).
func _hip_trip(task: String, owner: String, retention: Array) -> String:
	var crane=_equipment("service_crane")
	var spec: Dictionary=crane.tasks[task]
	if not str(game.model.assemblies[spec.owner].slots[spec.slot]).is_empty():
		_fill(owner,retention);return ""
	if crane.next_route()!=task:return "service_crane: next pickup is "+crane.next_route()+", not "+task+"."
	var error=_commands(crane,(["pickup"] if crane.task!=task or crane.station!="source" else [])+["down"])
	if not error.is_empty():return error
	supply_rig(crane,true)
	error=_commands(crane,["up","go:receiver","down"])
	if not error.is_empty():return error
	_fill(owner,retention)
	supply_rig(crane,false)
	return _commands(crane,["up"])
## Every supplied load goes to its next support through here, so a check can look at the world before it does.
func _carry(id: String, from: String, to: String, station: bool = false) -> String:
	return game.model.station_to_support(id,from,to) if station else game.model.transfer_supported_assembly(id,from,to)

func _hip_park() -> String:
	var crane=_equipment("service_crane")
	if crane.station=="park" and crane.raised:return ""
	return _commands(crane,(["up"] if not crane.raised else [])+["go:park"])

## Sockets on their stands, the crossbeam frame and the keel (hip_frame).
func _hip_frame() -> String:
	for side in ["l","r"]:
		_fill("socket_"+side)
		if not game.model.milestone("socket_"+side,"prepared"):return "socket_"+side+": the supplied socket is not prepared."
		var error=_rig_once("turn:socket_stand_"+side)
		if not error.is_empty():return error
	_fill("pelvis",_slots("pelvis",["pedestal","brace_l","brace_r"]))
	for side in ["l","r"]:
		var error=_hip_trip("socket_"+side,"pelvis",_slots("pelvis",["housing_"+side]))
		if not error.is_empty():return error
	_fill("pelvis",_slots("pelvis",["outrigger_l1","outrigger_l2","outrigger_r1","outrigger_r2"]))
	var error=""
	if game.model.assemblies.keel.parent!="pelvis":
		error=_rig("slide:out")
		if error.is_empty():
			_fill("keel")
			error=_rig("slide:in")
	if not error.is_empty():return error
	if game.model.assemblies.keel.parent!="pelvis":return "keel: running the slide in did not install the keel."
	_fill("pelvis",_slots("pelvis",["keel","service_l","service_r"]))
	error=_rig_once("couple:services")
	if error.is_empty():error=_hip_park()
	return error

## Bearing, yaw lock, cassette, yoke and cradle stacked on the hip (hip_waist).
func _hip_waist() -> String:
	_fill("pelvis",_slots("pelvis",["baseplate"]))
	var error=_hip_trip("hip_bearing","pelvis",_slots("pelvis",["base_ring"]))
	if not error.is_empty():return error
	_fill("pelvis",_slots("pelvis",["pinion","yaw_stop_1","yaw_stop_2","yaw_lock","cassette"]))
	error=_lock_once("yaw")
	if error.is_empty():error=_rig_once("couple:cassette_lower")
	if error.is_empty():error=_hip_trip("hip_yaw","yaw",_slots("yaw",["ring","trunnion_1","trunnion_2","lean_stop_1","lean_stop_2","lean_pin"]))
	if error.is_empty():error=_hip_trip("hip_lean","yaw",[])
	if error.is_empty():error=_lock_once("lean")
	if not error.is_empty():return error
	_fill("yaw")
	_fill("lean",game.runtime.definition("lean").slots.keys().filter(func(sid):return not sid.begins_with("band")))
	error=_rig_once("couple:cassette_upper")
	if error.is_empty():error=_hip_park()
	return error

## The caps, plates and both waist bands; their captive screws are supplied.
func _hip_armour() -> String:
	_fill("pelvis",game.runtime.definition("pelvis").milestones.armour_ready)
	_fill("lean")
	var fixture=_equipment("module_supports")
	return "" if fixture.rig_built() else "hip_armour: the supplied hip is not built."

## One batch of three cartridges, each built on its own workbench. A cartridge
## the player already hung on a bench stays there.
func _hip_cylinders(side: String) -> String:
	for index in range(3):
		var build: String=CYLINDERS[side][index]
		var error: String=_bench_build(build,"the "+CYLINDER_ORDINALS[build]+" hip cylinder")
		if not error.is_empty():return error
	return ""

## The base on its lift, built as far as the next of its stages starts.
func _base_up_to(milestone: String) -> String:
	var model=game.model
	var at: String=model.assemblies.chest_base.location
	if at!="support:chest_lift_bed":
		var error: String=_carry("chest_base",at.trim_prefix("support:"),"chest_lift_bed")
		if not error.is_empty():return "chest_base: "+error
	_fill("chest_base",game.runtime.definition("chest_base").milestones[milestone])
	return "" if model.milestone("chest_base",milestone) else "chest_base: the supplied pieces are not complete."

## The pendant is a held control. Supply its end position for stage setup and
## the cue walk. chest_base_down_input_test drives the full stroke by hand.
func supply_chest_height(lift: Node, command: String) -> void:
	_observe(lift,command)
	var state: Dictionary = lift.capture()
	state.height = lift.data.head[1 if command=="up" else 0]
	lift.apply(state)

## The floor under the raised base, then what goes on it from above with the base down.
func _base_floor() -> String:
	var model=game.model
	var error:=_base_up_to("floored")
	if not error.is_empty():return error
	supply_chest_height(_equipment("chest_lift"),"down")
	_fill("chest_base",game.runtime.definition("chest_base").milestones.ready)
	return "" if model.milestone("chest_base","ready") else "chest_base: the supplied top fittings are incomplete."

## The four cockpit mounts, each built and tried on its stand, then screwed to the base's floor.
func _chest_mounts() -> String:
	var latch:=_equipment("mount_latch")
	for id in MOUNTS:
		var definition: Dictionary=game.runtime.definition(id)
		if game.model.assemblies[id].parent.is_empty():
			var error:=""
			if game.model.assemblies[id].location!="station:"+definition.only_station:error=game.automation.suspend_at_station(id,definition.only_station)
			if not error.is_empty():return "Clear stand C for the cockpit mount."
			for page in definition.manual:
				_fill(id,page.slots)
				for objective in page.objectives:
					if objective.op!="operate":continue
					_observe(latch,objective.command)
					latch.work(id,objective.command)
			error=_mount_cylinder(id,"chest_base",id.trim_prefix("chest_"))
			if not error.is_empty():return error
		_fill("chest_base",game.runtime.definition("chest_base").milestones.mounted.filter(func(sid):return sid not in MOUNTS))
	return "" if game.model.milestone("chest_base","mounted") else "chest_base: the supplied cockpit mounts are incomplete."

## The skeleton as far as `milestone`, on the lowered base. The last of these stages passes the chest over.
func _chest_grown(milestone: String) -> String:
	_fill("chest_base",game.runtime.definition("chest_base").milestones[milestone])
	if not game.model.milestone("chest_base",milestone):return "chest_base: the supplied skeleton is incomplete."
	return ""

## A build of the floor stands, finished there and flown onto the chest.
func _flown_over(id: String) -> String:
	var stands:=_equipment("chest_stands");var model=game.model
	if not model.assemblies[id].parent.is_empty():return ""
	stands.apply({"height":float(stands.data.rise)})
	var bed: String=stands.data.builds[id].bed
	var from: String=str(model.assemblies[id].location).trim_prefix("support:")
	var error: String="" if from==bed else _carry(id,from,bed)
	if error.is_empty():
		_fill(id)
		error=_carry(id,bed,"crane_rigging")
	if error.is_empty():error=str(model.install_supported("chest_base",id,id,"crane_rigging").get("error",""))
	if not error.is_empty():return id+": "+error
	game.runtime.mount("chest_base",id,id)
	game.refresh_assembly_collision("chest_base")
	return ""

## The shoulder beam onto the ribs and the spine; the stands sink again.
func _shoulder_beam() -> String:
	var error:=_flown_over("chest_beam")
	if not error.is_empty():return error
	_equipment("chest_stands").apply({"height":0.0})
	return _chest_grown("beamed")

## The band floors, then what is built on the stands, in the order it goes on.
func _top_frame() -> String:
	var stands:=_equipment("chest_stands")
	var framed: Array=game.runtime.definition("chest_base").milestones.framed
	for sid in game.runtime.definition("chest_base").manual.reduce(func(sum,page):return sum+page.slots,[]).filter(func(one):return framed.has(one)):
		if not stands.data.builds.has(sid):_fill("chest_base",[sid]);continue
		var error:=_flown_over(sid)
		if not error.is_empty():return error
	stands.apply({"height":0.0})
	return _chest_grown("framed")

## What closes it, the lifting posts wound down.
func _covers_and_posts() -> String:
	var threads:=_equipment("thread_wind")
	var error:=_chest_grown("closed")
	for key in threads.places:
		if threads.places[key].owner=="chest_base" and threads._in(key):threads.supplied("chest_base",threads.places[key].sid)
	return error

## The neck on its trestles, beside the chest, until a milestone of its own.
func _neck_up_to(milestone: String) -> String:
	var model=game.model
	for id in ["chest_gear","chest_nest"]:
		for page in game.runtime.definition(id).manual:
			_fill(id,page.slots)
			for sid in page.slots:_equipment("thread_wind").supplied(id,sid)
		if not model.milestone(id,"ready"):return id+": the supplied pieces are not complete."
	for page in game.runtime.definition("chest_neck").manual:
		if model.milestone("chest_neck",milestone):break
		if "chest_nest" in page.slots:
			var error: String=nest_over()
			if not error.is_empty():return error
			continue
		_fill("chest_neck",page.slots)
		for sid in page.slots:_equipment("thread_wind").supplied("chest_neck",sid)
	return "" if model.milestone("chest_neck",milestone) else "chest_neck: the supplied pieces are not complete."

## The foot with its key onto the shoulder beam, the neck over it.
func _neck_on() -> String:
	_fill("chest_foot")
	for page in game.runtime.definition("chest_base").manual:
		if game.model.milestone("chest_base","necked"):break
		for sid in page.slots:
			if sid in ["chest_foot","chest_neck"]:
				var error:=_seated(sid)
				if not error.is_empty():return error
			elif game.model.assemblies.chest_base.slots[sid].is_empty():_fill("chest_base",[sid])
	return _chest_grown("necked")

func supply_cables(count: int) -> void:
	var chapter: Dictionary = game.manual_progress.chapters().filter(func(c):return c.id=="chest_dock_cables")[0]
	for step in chapter.steps.slice(0,count):
		_fill("chest_base",step.definition.slots)
		for sid in step.definition.slots:_equipment("thread_wind").supplied("chest_base",sid)

func supply_cage(count: int) -> String:
	if count==0:return ""
	var chapter: Dictionary=game.manual_progress.chapters().filter(func(c):return c.id=="chest_dock_cage")[0]
	supply_chest_height(_equipment("chest_lift"),"up")
	var stands:=_equipment("chest_stands")
	for step in chapter.steps.slice(0,count):
		var owner: String=step.owner
		if owner=="chest_dock_ring":stands.apply({"height":float(stands.data.rise)})
		var pieces: Array=step.definition.slots
		if "chest_dock_ring" in pieces:
			var error:=_flown_over("chest_dock_ring")
			if not error.is_empty():return error
		# Staging supplies every installed stroke before trying dependent slots.
		_fill(owner,pieces)
		for sid in pieces:
			if game.model.assemblies[owner].slots[sid].is_empty():return "Fit "+sid
	return ""

func _dock_cage() -> String:
	var error:=supply_cage(9)
	if not error.is_empty():return error
	_equipment("chest_stands").apply({"height":0.0})
	return _chest_grown("caged")

func _dock_rails() -> String:
	var error:=supply_rails(9999)
	return _chest_grown("railed") if error.is_empty() else error

func _dock_power() -> String:
	var error:=supply_rails(9999,"chest_dock_power")
	return _chest_grown("powered") if error.is_empty() else error

func _cockpit_in() -> String:
	var error := supply_rails(9999,"chest_ties")
	if not error.is_empty():return error
	_equipment("chest_stands").apply({"height":0.0})
	return ""

func supply_rails(count: int,stage: String="chest_dock_rails") -> String:
	if stage in ["chest_frame_sides","chest_ties"] and count>0:
		var pads:=_equipment("chest_stands")
		pads.apply({"height":pads.data.rise})
	var chapter: Dictionary=game.manual_progress.chapters().filter(func(c):return c.id==stage)[0]
	for step in chapter.steps.slice(0,count):
		var error:=_supply_step(step)
		if not error.is_empty():return error
	return ""

## One page's parts and movements, as its objectives name them.
func _supply_step(step: Dictionary) -> String:
	var owner: String=step.owner
	if game.model.assemblies[owner].location=="loose":
		var error: String=game.automation.suspend_at_station(owner,game.runtime.definition(owner).only_station)
		if not error.is_empty():return error
	for action in step.definition.objectives:
		match action.op:
			"fit":_fill(owner,action.slots)
			"seat":
				var error: String
				if action.get("via",{}).get("command")=="pair_backs" or game.model.assemblies[action.slot].parent==owner:continue
				if action.has("task"):
					var at: String = game.model.assemblies[action.slot].location
					if at.begins_with("station:"):
						error=_carry(action.slot,at.trim_prefix("station:"),"crane_rigging",true)
					else:
						error=_carry(action.slot,at.trim_prefix("support:"),"crane_rigging")
					if error.is_empty():error=str(game.model.install_supported(owner,action.slot,action.slot,"crane_rigging").get("error",""))
					if error.is_empty():game.runtime.mount(owner,action.slot,action.slot)
				else:error=_mount_cylinder(action.slot,owner,action.slot)
				if not error.is_empty():return error
			"operate":
				var machine:=_equipment(action.machine)
				if action.command=="ride_land" and action.task.begins_with("lift_intake_"):
					var id: String = action.task.trim_prefix("lift_")
					var error: String = _carry(id,id+"_rack",id+"_forks",true)
					if error!="":return error
					game.runtime.node(id).reparent(game)
				elif action.machine=="chest_lift":supply_chest_height(machine,action.command)
				elif action.machine=="armour_drive":machine.work(owner,action.command)
				elif action.machine=="thread_wind":
					for key in machine.manual_effect(action):
						machine.supplied(key.trim_prefix("wound:").get_slice(".",0),key.get_slice(".",1))
				elif action.machine=="seat_work":machine.work(owner,action.command)
				elif action.machine in ["chest_stands","service_crane"]:continue
				else:machine.supplied_command(action.command)
	for sid in step.definition.slots:
		if game.model.assemblies[owner].slots[sid].is_empty():return "Fit "+sid
	game.refresh_assembly_collision(owner)
	return ""

func _dock_cables() -> String:
	supply_cables(8)
	return _chest_grown("cabled")

func _seated(id: String) -> String:
	var model=game.model
	if not model.assemblies[id].parent.is_empty():return ""
	if not model.milestone(id,"ready"):return id+": the supplied pieces are not complete."
	var error: String=_carry(id,str(model.assemblies[id].location).trim_prefix("support:"),"crane_rigging")
	if error.is_empty():error=str(model.install_supported("chest_base",id,id,"crane_rigging").get("error",""))
	if not error.is_empty():return id+": "+error
	game.runtime.mount("chest_base",id,id)
	game.refresh_assembly_collision("chest_base")
	return ""

## The finished nest off its shoes and onto the bottom plate.
func nest_over() -> String:
	if not game.model.assemblies.chest_nest.parent.is_empty():return ""
	var error: String=_carry("chest_nest",str(game.model.assemblies.chest_nest.location).trim_prefix("support:"),"crane_rigging")
	if error.is_empty():error=str(game.model.install_supported("chest_neck","chest_nest","chest_nest","crane_rigging").get("error",""))
	if not error.is_empty():return "chest_nest: "+error
	game.runtime.mount("chest_neck","chest_nest","chest_nest")
	game.refresh_assembly_collision("chest_neck")
	return ""

func supply_cockpit(stage: String, count := 14, prefix := 0, start_at := 0) -> String:
	var machine := _equipment("cockpit_work")
	var chapter: Dictionary = game.manual_progress.chapters().filter(func(c):return c.id==stage)[0]
	for index in range(start_at,mini(chapter.steps.size(),count+int(prefix>0))):
		var step: Dictionary = chapter.steps[index]
		var id: String = step.owner
		var start := _on_stand(id)
		if not start.is_empty():return start
		var rows: Array = step.definition.objectives
		if index==count:rows = rows.slice(0,prefix)
		# One stock scan for consecutive placements. Keep each action
		# separate when the stage observer needs to see individual cues.
		var fits := []
		for obj in rows:
			if obj.op=="fit" and observer==null:
				fits.append_array(obj.slots)
				continue
			if not fits.is_empty():
				_fill(id,fits)
				fits.clear()
			match obj.op:
				"seat":
					if obj.slot=="pilot_door":
						var moved: String = _carry(obj.slot,"pilot_door_rack","crane_rigging",true)
						if moved!="":return moved
						var result: Dictionary = game.model.install_supported(id,obj.slot,obj.slot,"crane_rigging")
						if not result.ok:return result.error
						game.mount_build(obj.slot)
						continue
					var error := _mount_cylinder(obj.slot,id,obj.slot)
					if not error.is_empty():return error
				"fit":_fill(id,obj.slots)
				"operate":
					if obj.machine=="service_crane":continue
					_observe(machine,obj.command)
					machine.work(id,obj.command)
		if not fits.is_empty():_fill(id,fits)
		if index==count:
			game.refresh_assembly_collision(id)
			return ""
		for sid in step.definition.slots:
			if game.model.assemblies[id].slots[sid].is_empty():return "Fit "+game.model.slot_definition(id,sid).label
		game.refresh_assembly_collision(id)
	return ""

## Supply a prefix of the seat chapter on the same stands used by hand.
## The last page moves the seat to the floor.
func supply_seat(count: int = 34) -> String:
	var machine := _equipment("seat_work")
	var chapter: Dictionary = game.manual_progress.chapters().filter(func(c):return c.id=="cockpit_seat")[0]
	for step in chapter.steps.slice(0,count):
		var id: String = step.owner
		var station: String = game.runtime.definition(id).only_station
		if game.model.assemblies[id].location=="loose":
			var error: String = game.automation.suspend_at_station(id,station)
			if not error.is_empty():return error
		for obj in step.definition.objectives:
			match obj.op:
				"seat":
					var error := _mount_cylinder(obj.slot,id,obj.slot)
					if not error.is_empty():return error
				"fit":_fill(id,obj.slots)
				"operate":
					if obj.command=="floor":
						var error: String = game.automation.suspend_at_station(id,"seat_floor")
						if not error.is_empty():return error
						continue
					_observe(machine,obj.command)
					machine.work(id,obj.command)
		for sid in step.definition.slots:
			if game.model.assemblies[id].slots[sid].is_empty():return "Fit "+game.model.slot_definition(id,sid).label
		game.refresh_assembly_collision(id)
	return ""

## Park the frame between the side plate and cockpit stages only. The completed
## screen bench returns it to the bed for the cockpit ride and final flight.
## Leave the tested motor on D until the stand takes it.
func _shoulder_motor(side := "") -> String:
	var id := side+"chest_hub_motor"
	var drive := _equipment(side+"hub_drive")
	var error: String = game.automation.suspend_at_station(id,"prep4")
	if not error.is_empty():return error
	for page in game.runtime.definition(id).manual:
		# A sweep installs the remaining coils or magnets before the next fit.
		for row in page.objectives:
			if row.op=="fit":_fill(id,row.slots)
			elif row.op=="operate":
				_observe(drive,row.command)
				drive.work(id,row.command)
	if not drive.manual_proves({"owner":id,"turned":"power"}):return "Run the shoulder motor"
	return ""

func close_cup(side := "") -> String:
	var error: String = _carry(side+"chest_cup",side+"cup_rack",side+"cup_trestles")
	if not error.is_empty():return error
	_fill(side+"chest_cup")
	_equipment(side+"cup_tools").work(side+"chest_cup","tighten")
	return ""

func cup_saddle(side := "") -> String:
	var error := close_cup(side)
	if not error.is_empty():return error
	var issue := _socket_pages(17,23,side)
	if not issue.is_empty():return issue
	return "" if game.model.milestone(side+"chest_turn","saddle_set") else "Fasten the saddle"

func _finish_cup(side := "") -> String:
	var error := cup_saddle(side)
	if not error.is_empty():return error
	var stand := _equipment(side+"socket_fork")
	_observe(stand,"cup_up")
	stand.work(side+"chest_turn","cup_up")
	error = _carry(side+"chest_cup",side+"cup_trestles","crane_rigging")
	if not error.is_empty():return error
	var result: Dictionary = game.model.install_supported(side+"chest_turn",side+"chest_cup",side+"chest_cup","crane_rigging")
	if not result.ok:return result.error
	game.runtime.mount(side+"chest_turn",side+"chest_cup",side+"chest_cup")
	game.refresh_assembly_collision(side+"chest_turn")
	error = _socket_pages(24,25,side)
	if not error.is_empty():return error
	return "" if game.model.milestone(side+"chest_turn","cup_set") else "Fasten the cup"

func _socket_pages(first: int, end: int, side := "") -> String:
	var stand := _equipment(side+"socket_fork")
	for page in game.runtime.definition(side+"chest_turn").manual.slice(first,end):
		for row in page.objectives:
			if row.op=="operate" and row.machine==stand.equipment_id:
				_observe(stand,row.command)
				stand.work(side+"chest_turn",row.command)
				if not stand._done(row.command):return stand.command_label(row.command)
			elif row.op=="fit":_fill(side+"chest_turn",row.slots)
			elif row.op=="seat":_fill(side+"chest_turn",[row.slot])
	game.refresh_assembly_collision(side+"chest_turn")
	return ""

func _ring_halves(side := "") -> String:
	for index in 3:
		for id in [side+"socket_half_1",side+"socket_half_2"]:
			if index==0:
				var error: String = _carry(id,id+"_rack",id+"_bed")
				if not error.is_empty():return error
			_fill(id,game.runtime.definition(id).manual[index].slots)
			game.refresh_assembly_collision(id)
			if index==2 and not game.model.milestone(id,"ready"):return "Press in the dust lip"
	return ""

func _bearing(side := "") -> String:
	var stand := _equipment(side+"socket_fork")
	for page in game.runtime.definition(side+"chest_turn").manual.slice(25,30):
		for row in page.objectives:
			if row.op=="operate" and row.machine==stand.equipment_id:
				_observe(stand,row.command)
				stand.work(side+"chest_turn",row.command)
			elif row.op=="fit":_fill(side+"chest_turn",row.slots)
			elif row.op=="seat":_fill(side+"chest_turn",[row.slot])
	if not stand._done("bleed"):return "Turn the bleed screw"
	var error: String = _carry("socket_ball","ball_cradle","ball_bowl")
	if not error.is_empty():return error
	_observe(stand,"glide")
	stand.work(side+"chest_turn","glide")
	return "" if stand._done("glide") else "Push the ball handle"

func supply_armour(stage: String, count := 100) -> String:
	var drive := _equipment("armour_drive")
	var chapter: Dictionary = game.manual_progress.chapters().filter(func(c):return c.id==stage)[0]
	for step in chapter.steps.slice(0,count):
		var id: String = step.owner
		if not step.definition.slots.is_empty():_fill(id,step.definition.slots)
		for row in step.definition.objectives:
			if row.get("machine","")!="armour_drive":continue
			_observe(drive,row.command)
			drive.work(id,row.command)
			if not drive.made.has(row.command):return "Finish "+step.definition.title
	return ""

func supply_hatch(stage: String, count: int = 25) -> String:
	var drive := _equipment("hatch_drive")
	var id := "hatch_frame" if stage=="hatch_works" else stage
	if id!="hatch_frame" and game.model.assemblies[id].location=="loose":
		var error: String = game.automation.suspend_at_station(id,game.runtime.definition(id).only_station)
		if not error.is_empty():return error
	var chapter: Dictionary = game.manual_progress.chapters().filter(func(c):return c.id==stage)[0]
	for step in chapter.steps.slice(0,count):
		for row in step.definition.objectives:
			match row.op:
				"fit":_fill(id,row.slots)
				"seat":
					var error := _mount_cylinder(row.slot,id,row.slot)
					if not error.is_empty():return error
				"operate":
					if row.machine=="service_crane":
						if row.command=="ride_call":_observe(_equipment("service_crane"),row.command)
						if row.command=="ride_land":
							var error: String = _carry(id,"hatch_front","hatch_back")
							if not error.is_empty():return error
						continue
					_observe(drive,row.command)
					drive.work(id,row.command)
					if not drive.made.has(row.command):return "Finish "+row.command
	return ""

func supply_bench(id: String, count := 9999) -> String:
	var drive := _equipment("cockpit_bench")
	var error := _on_stand(id)
	if not error.is_empty():return error
	for page in game.runtime.definition(id).manual.slice(0,count):
		if not page.slots.is_empty():_fill(id,page.slots)
		for row in page.objectives:
			if row.op!="operate":continue
			_observe(drive,row.command)
			drive.work(id,row.command)
			if not drive.made.has(row.command):return "Finish "+row.command
	if id=="screen_main" and count>=game.runtime.definition(id).manual.size():
		supply_chest_height(_equipment("chest_lift"),"down")
	return ""

func supply_intake(stage: String, count: int = 28) -> String:
	var id := "intake_"+stage.get_slice("_",1)
	var drive := _equipment("intake_drive")
	if stage.ends_with("_vanes"):
		var error: String = game.automation.suspend_at_station(id,"bench_2_span")
		if not error.is_empty():return error
	var chapter: Dictionary = game.manual_progress.chapters().filter(func(c):return c.id==stage)[0]
	# Hand movements follow the fittings on each page. Supply the preceding
	# fittings together, preserving both the slot dependencies and the test.
	for step in chapter.steps.slice(0,count):
		if not step.definition.slots.is_empty():_fill(id,step.definition.slots)
		for row in step.definition.objectives:
			if row.op!="operate":continue
			_observe(drive,row.command)
			drive.work(id,row.command)
			if not drive.made.has(row.command):return "Finish "+row.command
	return ""

func _shoulder_joint(side := "") -> String:
	var id := side+"chest_turn"
	var stand := _equipment(side+"socket_fork")
	for page in game.runtime.definition(id).manual.slice(0,17):
		for row in page.objectives:
			if row.op=="seat":
				var error := _mount_cylinder(side+"chest_hub_motor",id,"motor")
				if not error.is_empty():return error
			elif row.op=="operate" and row.machine==stand.equipment_id:
				_observe(stand,row.command)
				if row.has("slots"):_fill(id,row.slots)
				stand.work(id,row.command)
			else:_fill(id,row.slots)
	if not game.model.milestone(id,"ready"):return "Lock the shoulder joint"
	return ""

## The core's shell, as far as it is built by hand, on the heavy module rig.
func _core_shell() -> String:
	var error=command(_equipment("module_supports"),"template:core")
	if error.is_empty():error=game.automation.suspend_at_station("power_core","core_saddles")
	if not error.is_empty():return error
	return finish_core_shell()

## Fill through each joint in order. The parent recipe alone skips assembly seats.
func finish_core_shell(before: int = -1) -> String:
	var shell: Dictionary = game.model.assemblies.power_core
	var pages: Array = game.runtime.definition("power_core").manual
	for i in pages.size():
		if i == before:return ""
		var page: Dictionary = pages[i]
		if page.slots[0] not in game.runtime.definition("power_core").milestones.shell:break
		for sid in page.slots:
			if not shell.slots[sid].is_empty():continue
			var slot: Dictionary = game.model.slot_definition("power_core",sid)
			if not slot.has("assembly"):continue
			var build: String = "core_"+sid
			var error: String
			if game.runtime.definition(build).get("bench_span",false):
				error = _bench_build(build,game.build_label(build))
			else:
				error = _on_stand(build)
				if error.is_empty():_fill(build)
			if error.is_empty():error = _mount_cylinder(build,"power_core",sid)
			if not error.is_empty():return error
		_fill("power_core",page.slots)
	return "" if game.model.milestone("power_core","shell") else "power_core: the supplied pieces are not complete."

## A stage jump supplies the real bench builds, then mounts them in manual order.
func _core_coils() -> String:
	for build in CORE_BUILDS:
		var sid: String = build.trim_prefix("core_")
		if not game.model.assemblies.power_core.slots[sid].is_empty():continue
		var error: String = _on_stand(build)
		if not error.is_empty():return error
		_fill(build)
		if not game.model.milestone(build,"ready"):return build+": the supplied pieces are not complete."
		error = _mount_cylinder(build,"power_core",sid)
		if not error.is_empty():return error
		_equipment("coil_winder").seat_locks(build,1.0)
	return "" if game.model.milestone("power_core","wound") else "Fit the nose cover."

## Build children first on the free stands, with a long hold for the plate.
func finish_door(before: int = -1) -> String:
	var machine := _equipment("core_controls")
	var order: Array = JSON.parse_string(FileAccess.get_file_as_string("res://assets/manual-chapters.json")).chapters.filter(func(c):return c.id=="core_door")[0].steps
	for i in order.size():
		if i==before:break
		var id: String = order[i][0]
		var page: Dictionary = game.runtime.definition(id).manual[order[i][1]]
		if game.model.assemblies[id].location=="loose":
			var error: String = game.automation.suspend_at_station(id,"bench_1_span") if id=="core_door" else _on_stand(id)
			if not error.is_empty():return error
		for objective in page.objectives:
			match objective.op:
				"fit":_fill(id,objective.slots)
				"seat":
					var sid: String = objective.slot
					var child: String = "core_"+sid if sid!="tail" else id.replace("latch","tail")
					var error := _mount_cylinder(child,id,sid)
					if not error.is_empty():return error
				"operate":machine.finish(id+":"+objective.completed_by.turned)
		if id!= "power_core" and id!="core_door" and game.model.assemblies[id].parent.is_empty():
			var error: String = preload("res://scripts/waiting_rack.gd").put(game,id)
			if not error.is_empty():return error
	return ""

func finish_heart(before: int = -1) -> String:
	var machine := _equipment("core_controls")
	var heart := "core_heart"
	if game.model.assemblies[heart].location=="loose":
		var error: String = game.automation.suspend_at_station(heart,"bench_1_span")
		if not error.is_empty():return error
	var pages: Array = game.runtime.definition(heart).manual
	var permitted := []
	for i in pages.size():
		if i==before:break
		permitted.append_array(pages[i].slots)
	if not permitted.is_empty():_fill(heart,permitted)
	for i in pages.size():
		if i==before:return ""
		for row in pages[i].objectives:
			if row.op=="operate":machine.finish(heart+":"+row.completed_by.turned)
	if before==18:return ""
	var error := _mount_cylinder(heart,"power_core","heart")
	if not error.is_empty():return error
	for step in [machine.HOME,machine.CLOSED,machine.LOCKED]:machine.finish(step)
	return ""

func finish_lid(before: int = -1) -> String:
	var clamps := _equipment("core_clamps")
	for index in range(19,22):
		if before==index:return ""
		var page: Dictionary = game.runtime.definition("power_core").manual[index]
		for sid in page.slots:
			if not game.model.slot_definition("power_core",sid).has("assembly"):continue
			var build: String = "core_"+sid
			var error := ""
			if index==21:
				error = _on_stand(build)
				if error.is_empty():_fill(build)
			else:error = _bench_build(build,game.build_label(build))
			if sid=="lid":_equipment("core_controls").finish("core_lid:flick.PC-234__001")
			if error.is_empty():error = _mount_cylinder(build,"power_core",sid)
			if not error.is_empty():return error
			if sid=="lid":clamps.press_lid()
		_fill("power_core",page.slots)
	return ""

## A cylinder hung on a free workbench, unless it hangs there already, and built.
func _bench_build(build: String, named: String) -> String:
	if not str(game.model.assemblies[build].location).begins_with("station:"):
		# A long hold is free when nothing hangs there and neither of its
		# bench's stands holds work (the hold's own refusal).
		var free: Array=CYLINDER_BENCHES.filter(func(span):return game.station_accepts(span,build) and game.model.assemblies.values().all(func(a):return str(a.location)!="station:"+span) and game.station_error(span,build).is_empty())
		if free.is_empty():return "Clear a workbench for "+named+"."
		var error: String=game.automation.suspend_at_station(build,free[0])
		if not error.is_empty():return build+": "+error
	var error: String=fill_whole(build)
	if not error.is_empty():return error
	return "" if game.model.milestone(build,"ready") else build+": the supplied build is not ready."

func _booster_rings() -> String:
	for id in ["booster_ring_1","booster_ring_2"]:
		var definition: Dictionary = game.runtime.definition(id)
		var error: String = game.automation.suspend_at_station(id,definition.only_station)
		if not error.is_empty():return "Clear Workbench 4"
		for sid in definition.manual[0].slots:_fill(id,[sid])
		var latch: Node = _equipment("ring_catch")
		if observer!=null:observer.before_control(latch,"pull:"+id)
		latch.pull(id,1.0)
		latch.physics(.2)
		error = _transfer(definition.ring_catch.task)
		if error.is_empty():error = _park()
		if not error.is_empty():return error
		_fill(id,definition.ring_catch.groups["H-12035@track"])
		if not game.model.milestone(id,"ready"):return "Finish the chamber rings"
	return ""

func _booster_chamber(which: int, milestone: String) -> String:
	var id: String = BOOSTER_CHAMBERS[which]
	var error: String = fill_whole(id,game.runtime.definition(id).milestones[milestone])
	if not error.is_empty():return error
	return "" if game.model.milestone(id,milestone) else "Finish the booster chambers on the low bed."

## A chamber turned over by crane onto its guide vanes, its rings fetched the same way and screwed on.
func _booster_whole(which: int) -> String:
	var error: String = _booster_chamber(which,"valved")
	return error if not error.is_empty() else _booster_turnover(which)

func _booster_turnover(which: int) -> String:
	var error: String = _transfer("chamber_over_%d"%(which+1))
	if error.is_empty():error = _park()
	if error.is_empty():error = _booster_rings_over(which)
	return error if not error.is_empty() else _booster_chamber(which,"ready")

func _booster_rings_over(which: int) -> String:
	var ring: String = _equipment("chamber_frames").pairs[BOOSTER_CHAMBERS[which]]
	_equipment("work_stands").set_pose(game.runtime.definition(ring).only_station,Basis.IDENTITY)
	if observer!=null:observer.before_control(_equipment("ring_catch"),"lift:"+ring)
	_equipment("ring_catch").physics(0.0)
	var error: String = _transfer("rings_over_%d"%(which+1))
	return error if not error.is_empty() else _park()

func _booster_axles(which := 0) -> String:
	for id in BOOSTER_AXLES[which]:
		var error := _on_stand(id)
		if not error.is_empty():return "Clear the axle block"
		_fill(id)
		if not game.model.milestone(id,"ready"):return "Finish the axles on the axle block."
	for id in [BOOSTER_PLUGS[which]]:
		var error := _on_stand(id)
		if not error.is_empty():return "Clear Workbench 4"
		_fill(id)
		if not game.model.milestone(id,"ready"):return "Finish the fuel plug on Workbench 4."
	return ""

## The first engine's thrust frame on its cart, as far as its pages go.
func _booster_frame(which := 0) -> String:
	var built: Dictionary = game.runtime.definition(BOOSTER_ENGINES[which]).milestones
	var error := _transfer("flange_%d"%(which+1))
	if error.is_empty():error = _park()
	if error.is_empty():error = fill_whole(BOOSTER_ENGINES[which],built.piped)
	for unit in [1,2]:
		if error.is_empty():error = _transfer("axle_%d"%(which*2+unit))
		if error.is_empty():error = _park()
		if error.is_empty():error = fill_whole(BOOSTER_ENGINES[which],built["axled_%d"%unit])
	if not error.is_empty():return error
	return "" if game.model.milestone(BOOSTER_ENGINES[which],"axled_2") else "Screw both axles onto the joint flange."

func _booster_beams(which := 0) -> String:
	var error := fill_whole(BOOSTER_ENGINES[which],game.runtime.definition(BOOSTER_ENGINES[which]).milestones.rear)
	if not error.is_empty():return error
	return "" if game.model.milestone(BOOSTER_ENGINES[which],"rear") else "Finish the rear socket on the thrust frame."

func _booster_base(which := 0) -> String:
	var error := fill_whole(BOOSTER_ENGINES[which],game.runtime.definition(BOOSTER_ENGINES[which]).milestones.sealed)
	if error.is_empty():error = _transfer("base_%d"%(which+1))
	if error.is_empty():error = fill_whole(BOOSTER_ENGINES[which],game.runtime.definition(BOOSTER_ENGINES[which]).milestones.bracketed)
	if error.is_empty():error = _park()
	if not error.is_empty():return error
	return "" if game.model.milestone(BOOSTER_ENGINES[which],"bracketed") else "Finish the pump brackets on the thrust frame."

func _booster_engine_pump(which := 0) -> String:
	var error := fill_whole(BOOSTER_ENGINES[which],game.runtime.definition(BOOSTER_ENGINES[which]).milestones.loomed)
	if not error.is_empty():return error
	return "" if game.model.milestone(BOOSTER_ENGINES[which],"loomed") else "Finish the thrust frame on the engine cart."

## The first chamber by way of the service bed onto the pump, and the barrel round it that holds it.
func _booster_engine_chamber(which := 0) -> String:
	var error := _booster_hung(which)
	if error.is_empty():error = _booster_met(which)
	if error.is_empty():error = fill_whole(BOOSTER_ENGINES[which],game.runtime.definition(BOOSTER_ENGINES[which]).milestones.bolted)
	if error.is_empty():error = _park()
	if not error.is_empty():return error
	return "" if game.model.milestone(BOOSTER_ENGINES[which],"bolted") else "Screw the booster chamber onto the barrel."

## The outside leads, the armour ring, and both windows closed after the turbine's last spin.
func _booster_covers(which := 0) -> String:
	var error := fill_whole(BOOSTER_ENGINES[which])
	if error.is_empty():_equipment("engine_cart" if which==0 else "bell_table").settle()
	if not error.is_empty():return error
	return "" if game.model.milestone(BOOSTER_ENGINES[which],"ready") else "Finish the covers on the booster engine."

## Both crane trips and the hand work between. The bell remains on its table.
func _booster_bell(unit := 1) -> String:
	var id := "booster_bell_%d"%unit
	_equipment("bell_table_2" if unit==2 else "bell_table").settle()
	var error := _transfer("bell_neck_%d"%unit)
	if error.is_empty():error = _park()
	if error.is_empty():error = fill_whole(id,game.runtime.definition(id).milestones.sealed)
	if error.is_empty():error = _transfer("bell_upper_%d"%unit)
	if error.is_empty():error = _park()
	if error.is_empty():error = fill_whole(id,game.runtime.definition(id).milestones.plated)
	return error

func _booster_mouth(unit := 1) -> String:
	var id := "booster_bell_%d"%unit
	var error := fill_whole(id,game.runtime.definition(id).milestones.gasket)
	if error.is_empty():error = _transfer("bell_lower_%d"%unit)
	if error.is_empty():error = _park()
	if error.is_empty():error = fill_whole(id,game.runtime.definition(id).milestones.wedged)
	return error

func _booster_turn(unit := 1) -> String:
	var id := "booster_bell_%d"%unit
	var bed := _equipment("bell_bed_2" if unit==2 else "bell_bed")
	bed.supply()
	var error := _transfer("bell_over_%d"%unit)
	if not error.is_empty():return error
	bed.supply()
	error = _park()
	if not error.is_empty():return error
	error = fill_whole(id,game.runtime.definition(id).milestones.ready)
	if error.is_empty():bed.supply()
	return error

func _booster_hung(which := 0) -> String:
	var error := _booster_served(which)
	return error if not error.is_empty() else _booster_chamber(which,"hung")

## On the pump, still on the magnets; then its flange screws wound in too.
func _booster_landed(which := 0) -> String:
	var error := fill_whole(BOOSTER_ENGINES[which],game.runtime.definition(BOOSTER_ENGINES[which]).milestones.sealed_ports)
	return error if not error.is_empty() else _transfer("joined_%d"%(which+1))

func _booster_met(which := 0) -> String:
	var error := _booster_landed(which)
	if not error.is_empty():return error
	_equipment("engine_frame").work(BOOSTER_CHAMBERS[which],"screws")
	return fill_whole(BOOSTER_ENGINES[which],game.runtime.definition(BOOSTER_ENGINES[which]).milestones.met)

func _booster_served(which := 0) -> String:
	var error := _transfer("service_%d"%(which+1))
	if not error.is_empty():return error
	_equipment("engine_bed").supply()
	return _park()

func _booster_pumps() -> String:
	for id in ["booster_pump_1","booster_pump_2"]:
		var station: String = game.runtime.definition(id).only_station
		if game.model.assemblies[id].location!="station:"+station:
			var error: String = game.automation.suspend_at_station(id,station)
			if not error.is_empty():return "Clear Workbench 3 for the pump."
		var error: String = fill_whole(id)
		if not error.is_empty():return error
		if not game.model.milestone(id,"ready"):return "Finish the pump on Workbench 3."
	return ""

func _booster_bands() -> String:
	for id in ["booster_band_1","booster_band_2"]:
		var error := _bench_build(id,"the clamp band")
		if not error.is_empty():return error
	return ""

## A build's pieces, `permitted` ones or all, and its sub-assemblies, each filled and set in as soon
## as what it needs is on.
func fill_whole(build: String, permitted: Array = []) -> String:
	var model: AssemblyModel=game.model
	while true:
		_fill(build,permitted)
		var open: Array=model.assemblies[build].slots.keys().filter(func(sid):
			var spec: Dictionary=model.slot_definition(build,sid)
			return spec.has("assembly") and str(model.assemblies[build].slots[sid]).is_empty() and (permitted.is_empty() or sid in permitted) \
				and spec.requires.all(func(id):return not str(model.assemblies[build].slots[id]).is_empty()))
		if open.is_empty():return ""
		var wanted: String=model.slot_definition(build,open[0]).assembly
		var free: Array=game.builds.keys().filter(func(id):return model.assemblies[id].definition==wanted and model.assemblies[id].parent.is_empty())
		if free.is_empty():return build+": nothing left to set in as "+open[0]
		var error: String=_on_stand(free[0])
		if error.is_empty():error=fill_whole(free[0])
		if error.is_empty():error=_mount_cylinder(free[0],build,open[0])
		if not error.is_empty():return error
	return ""

## A build hung on a free workbench stand, or where it alone is made, unless it hangs on one.
func _on_stand(build: String) -> String:
	if str(game.model.assemblies[build].location).begins_with("station:"):return ""
	var own: String=game.runtime.definition(build).get("only_station","")
	if not own.is_empty():return game.automation.suspend_at_station(build,own)
	var free: Array=CORE_STANDS.filter(func(stand):return game.model.assemblies.values().all(func(a):return str(a.location)!="station:"+stand) and game.station_error(stand,build).is_empty())
	if free.is_empty():return "Clear a workbench stand for the "+Names.inline(Names.assembly(game.model,build))+"."
	var error: String=game.automation.suspend_at_station(build,free[0])
	return "" if error.is_empty() else build+": "+error

## A ready cylinder carried from its bench into its slot (supplied progress never mounts assemblies).
func _mount_cylinder(build: String, owner: String, slot: String) -> String:
	var error: String=game.model.move_assembly(build,"held")
	if not error.is_empty():return build+": "+error
	var result: Dictionary=game.model.install(owner,slot,build)
	if not result.ok:return build+": "+str(result.get("error",""))
	game.mount_build(build)
	return ""

## The left knee's cylinders: one built on a bench, set in its brackets and pinned with the
## leg rear up, then the other.
func _knee_cylinders() -> String:
	for side in ["outer","inner"]:
		var slot: String=side+"_cylinder"
		if game.model.assemblies.left_leg.slots[slot].is_empty():
			var build: String=KNEE_CYLINDERS.filter(func(id):return game.model.assemblies[id].parent.is_empty())[0]
			var error: String=_bench_build(build,"the knee cylinder")
			if error.is_empty():error=_mount_cylinder(build,"left_leg",slot)
			if not error.is_empty():return error
		_fill("left_leg",_slots("left_leg",[slot]).slice(1))
	return ""

## Each ready cartridge into its hip slot.
func _mount_cylinders(side: String) -> String:
	var prefix: String="" if side=="left" else "right/"
	for index in range(3):
		var build: String=CYLINDERS[side][index]
		var error: String=_mount_cylinder(build,"pelvis",prefix+"cylinder_"+str(index+1))
		if not error.is_empty():return error
	return ""

func _pelvis() -> String:
	var fixture=_equipment("module_supports")
	var error=""
	for key in ["yaw","lean"]:
		if error.is_empty() and not fixture.locks[key]:error=command(fixture,"lock:"+key)
	if not error.is_empty():return error
	error=_transfer("pelvis")
	if not error.is_empty():return error
	for index in range(4):
		error=command(fixture,"jaw:"+str(index))
		if not error.is_empty():return error
	return _park()

## A leg's crane trips after its foot, in order; the right leg's armour is not
## built yet.
static func leg_trips(side: String) -> Array:
	return ["shin","fork","spar","engine_cradle","inner_cheek","inner_shell","outer_shell","shroud"] if side=="left" else ["shin","fork","spar"]

## Connections the player fills by hand: no crane or machine brings the part.
## `docked`: those fitted on the hanging leg (author_leg_armour.py `docked`).
func hand_slots(owner: String, docked: bool = false) -> Array:
	var slots: Dictionary=game.runtime.definition(owner).slots
	return slots.keys().filter(func(sid):return not slots[sid].get("support_required",false) and (slots[sid].get("access_policy","")=="mounted")==docked)

func _shut_latches(owner: String) -> String:
	var latches=_equipment("shin_latches")
	for id in latches.specs:
		if latches.specs[id].owner!=owner or latches.shut[id] or not latches.bolted(id):continue
		_observe(latches,id)
		var error: String=latches.request(id)
		if not error.is_empty():return id+": "+error
	return _join_couplings(owner)

const THIGH_RUNS := ["outer_hoses","propellant_pipes","hydraulic_pipes","thigh_harness","inner_hoses","crossover_feed"]
const PIPE_CLAMPS := ["upper_pipe_clamp","lower_pipe_clamp","rear_pipe_clamp"]
## The left thigh's pipes, hoses and harness, the leg rear up and both knee cylinders in, and
## what is joined at their ends up there, each from the walkway it shows from.
func _thigh_runs(from_walkways: bool = true, include_feeds: bool = true) -> String:
	_fill("left_leg",THIGH_RUNS+_slots("left_leg",PIPE_CLAMPS))
	var error:=_join_couplings("left_leg",from_walkways)
	if not error.is_empty():return error
	_fill("left_leg",["crossover_harness"])
	error=_join_couplings("left_leg",from_walkways)
	if not error.is_empty():return error
	_fill("left_leg",_slots("left_leg",["cable_guard"]))
	if not game.model.milestone("left_leg","cable_guard_secured"):return "Bolt the cable guard over the pipes and harness."
	if include_feeds:_fill("left_leg",["lower_feeds"])
	return ""

## Every end of `owner`'s fitted pipes, hoses and leads that can be joined as the leg lies.
func _join_couplings(owner: String, from_walkways: bool = false) -> String:
	var couplings=_equipment("line_couplings");var rail=_equipment("leg_rail")
	for id in couplings.specs:
		if couplings.specs[id].owner!=owner or couplings.made[id] or not couplings.fitted(id):continue
		if couplings.specs[id].get("front_up",false) and rail.roll_deg!=0:continue
		var error: String=""
		if from_walkways:error=gallery_to(rail,couplings.specs[id].walkway[0],int(couplings.specs[id].walkway[1]))
		if not error.is_empty():return error
		_observe(couplings,id)
		error=couplings.request(id)
		if not error.is_empty():return id+": "+error
	return ""

func _bench_engine() -> String:
	var error := _bench_build("leg_engine_1","the calf engine")
	return index_engine() if error.is_empty() else error

func index_engine() -> String:
	var work = _equipment("work_stands")
	work.set_pose("bench_2_span",_equipment("engine_crank").UPRIGHT)
	return _equipment("service_crane")._ready_error("upper_engine")

func _fit_engines() -> String:
	var crane = _equipment("service_crane")
	for task in ["upper_engine","lower_engine"]:
		var error := _transfer(task)
		if not error.is_empty():return error
		supply_rig(crane,false)
		_fill("left_leg",hand_slots("left_leg").filter(func(sid):return sid.begins_with(task+"/")))
		if not crane.secured():return "Secure the "+task+" on the left leg."
		if task=="upper_engine":_fill("left_leg",["upper_feeds"])
		error=_join_couplings("left_leg")
		if not error.is_empty():return error
		if task=="lower_engine":_fill("left_leg",_slots("left_leg",["hanger_rail_1","hanger_rail_2"]))
		error=_park()
		if not error.is_empty():return error
	return ""

func _leg_build(side: String, calf := false) -> String:
	var owner=side+"_leg";var crane=_equipment("service_crane")
	# The left foot was built on the foot rig; only the right foot rides the
	# crane, on pallet #2, once empty pallet #1 has gone to its rest (3.3).
	var error=""
	if side=="right":
		error=_transfer("empty_pallet")
		if error.is_empty():error=_park()
		if error.is_empty():error=_transfer("right_foot")
		if not error.is_empty():return error
		error=_park()
		if not error.is_empty():return error
	var carrier=_equipment("foot_carrier");var rail=_equipment("leg_rail")
	var trips := leg_trips(side)
	# Some armour (such as both knee covers) already fits when the spar is in.
	# Leave the whole Left calf chapter for the player at either engine start.
	var later := {}
	if side=="left" and not calf:
		for chapter in game.manual_progress.chapters():
			if chapter.id!="left_calf":continue
			for page in chapter.steps:
				for sid in page.definition.get("slots",[]):later[sid]=true
	if calf:
		error=_fit_engines()
		if not error.is_empty():return error
		_fill(owner,_slots(owner,["outer_front_stay","inner_front_stay"]))
		error=turn_front_up(rail)
		if error.is_empty():
			_fill(owner,hand_slots(owner))
			error=_shut_latches(owner)
		if error.is_empty():error=back_to_clamps(rail)
		trips=trips.slice(trips.find("engine_cradle")+1)
	else:error=dock_foot(carrier)
	if not error.is_empty():return error
	for task in trips:
		var trip: String=task if side=="left" else "right_"+task
		error=_transfer(trip)
		if not error.is_empty():return error
		var rear_up: bool=crane.tasks[trip].get("leg_pose","")=="rear_up"
		# On a gravity seat the rider releases and lifts the empty hook. Move it
		# clear before the first walkway rises past the shroud to its screws.
		if rear_up:
			error=_park()
			if not error.is_empty():return error
		_fill(owner,hand_slots(owner).filter(func(sid):return game.model.slot_definition(owner,sid).get("fitting_only",false)==rear_up and not sid in THIGH_RUNS and sid!="lower_feeds" and not later.has(sid)))
		error=_shut_latches(owner)
		if error.is_empty() and task=="engine_cradle":error=_knee_cylinders()
		if not error.is_empty():return error
		if not crane.secured():return owner+" "+task+": Supplied structural fastening did not secure the load."
		var braces=_equipment("joint_restraints")
		for fixture in braces.fixtures:
			if fixture.owner!=owner or fixture.spec.milestone!=task+"_secured":continue
			error=command(braces,"engage:"+fixture.id)
			if not error.is_empty():return error
		if not rear_up:error=_park()
		if error.is_empty() and task=="engine_cradle":
			error=_thigh_runs()
			for gallery in ["gallery_l","gallery_r"]:
				if error.is_empty():error=gallery_to(rail,gallery,1)
			return error
		if error.is_empty():error=turn_front_up(rail)
		if error.is_empty() and rear_up:
			_fill(owner,hand_slots(owner))
			error=_shut_latches(owner)
		if error.is_empty():error=back_to_clamps(rail)
		if not error.is_empty():return error
		if task=="shin":
			# Leg S03 and foot T05: the tailstock takes the pallet; the foot rig
			# backs off it, lowers under the portal carriage, turns back, drives
			# home and lowers at dispatch.
			# The player's way: the foot clamp lift down, then the fork in.
			error=jog(rail,"carriage-")
			if error.is_empty():error=tail_stroke(rail,"in")
			if error.is_empty():error=_carrier_jogs(carrier,["drive-","lift-","turn-","drive-","lift-"])
			# Both feet are on their legs: the Foot cradle's clamp beams draw down for good.
			if error.is_empty() and side=="right":error=settle(_equipment("foot_jig"))
			if not error.is_empty():return error
	return ""

## The plates that go on the hanging leg once the rig is out from under it.
func hang_armour(side: String) -> String:
	var owner: String=side+"_leg"
	_fill(owner,hand_slots(owner,true))
	var tasks: Dictionary=_equipment("service_crane").tasks
	for task in tasks:
		if tasks[task].owner!=owner or tasks[task].slot.is_empty() or game.model.slot_definition(owner,tasks[task].slot).get("access_policy","")!="mounted" or not str(game.model.assemblies[owner].slots[tasks[task].slot]).is_empty():continue
		var error: String=_transfer(task)
		# Its screws go in from the lower front, shut again.
		if error.is_empty() and tasks[task].has("needs_front"):error=_park()
		if not error.is_empty():return owner+" "+task+": "+error
		_fill(owner,hand_slots(owner,true))
		if not tasks[task].has("needs_front"):error=_park()
		if not error.is_empty():return owner+" "+task+": "+error
	return "" if game.model.milestone(owner,"gantry_armour") else owner+": its gantry armour is not complete."

## `hang`: whether the hanging leg's armour and the pallet's way home follow.
func _leg_dock(side: String, hang: bool = true) -> String:
	var rail=_equipment("leg_rail");var carrier=_equipment("foot_carrier")
	# D01: heads park (the headstock, and the tailstock AWAY with the pallet).
	var error="" if rail.headstock<=rail.EPS else head_stroke(rail,"park")
	if error.is_empty():error=tail_stroke(rail,"away")
	if error.is_empty():error=index_to(rail,rail.spec.lanes[side])
	if error.is_empty():error=gallery_to(rail,"gallery_l" if side=="left" else "gallery_r",0)
	if error.is_empty():error=jog(rail,"travel+")
	if error.is_empty():error=gantry_front("lower",true)
	if error.is_empty():error=seat_leg(rail)
	if error.is_empty():error=gantry_front("lower",false)
	if not error.is_empty():return error
	if not rail.supports_seated(side+"_leg") or game.model.assemblies[side+"_leg"].parent!="pelvis":return side+" leg docking: Holder did not seat the leg at its hip."
	_fill("pelvis")
	error=_mount_cylinders(side)
	if not error.is_empty():return error
	_fill("pelvis")
	var locks=_equipment("captive_controls")
	for id in locks.specs:
		if not id.begins_with(side+"_"):continue
		_observe(locks,id)
		var lock_error: String=locks.request(id)
		if not lock_error.is_empty():return id+": "+lock_error
	error=settle(_equipment("workshop_access"))
	if not error.is_empty():return "hip work decks: "+error
	error=command(rail,"clamps")
	for action in ["rise-","travel-"]:
		if error.is_empty():error=jog(rail,action)
	if error.is_empty():error=index_to(rail,rail.spec.station_x)
	if not error.is_empty():return error
	if not rail.at_home():return side+" leg release: The empty leg rig did not return home."
	if side=="right" or not hang:return ""
	error=hang_armour(side)
	if error.is_empty():error=grab_next_leg(rail)
	# Foot T06: the tailstock returns the pallet to the seat; the foot rig runs
	# in low (lift, drive, turn), lifts up to the pallet and drives onto it (the
	# bolts shoot); the fork opens and it carries the pallet home (turn back,
	# drive home, lift down to HANDOVER); the right-leg stage then cranes it to
	# its rest (3.3).
	if error.is_empty():error=tail_stroke(rail,"in")
	if error.is_empty():error=_carrier_jogs(carrier,["lift+","drive+","turn+","lift+","drive+"])
	if error.is_empty() and not carrier.bolted_at_seat():error="foot_carrier drive+: the foot rig did not bolt to the pallet."
	# The fork opens and stops low (`lowered`); the foot clamp lift raises it.
	if error.is_empty():error=tail_stroke(rail,"open")
	if error.is_empty():error=jog(rail,"carriage+")
	if error.is_empty():error=_carrier_jogs(carrier,["turn-","drive-","lift-"])
	return error

func _chest() -> String:
	supply_chest_height(_equipment("chest_lift"),"up")
	var error:=_transfer("chest")
	if not error.is_empty():return error
	error=gantry_front("upper",false)
	if not error.is_empty():return error
	_fill("pelvis",game.runtime.definition("pelvis").milestones.chest_secured.filter(func(sid):return sid!="chest"))
	error=_park()
	if not error.is_empty():return error
	_fill("pelvis",["chest/service_1","chest/service_2"])
	for step in game.manual_progress.chapters().filter(func(c):return c.id=="chest")[0].steps:
		if step.owner=="chest_base":error=_supply_step(step)
		if not error.is_empty():return error
	_equipment("armour_drive").work("chest_base","belly_down")
	return ""

func _core() -> String:
	var guide=_equipment("core_guide");var crane=_equipment("service_crane")
	var error=_transfer("core")
	if not error.is_empty():return error
	error=command(guide,"advance")
	if not error.is_empty():return error
	var state: Dictionary=crane.capture()
	state.endpoints[crane.END_IDS[crane.POINT_IDS.find("core_front")]]={"state":"stowed","point":""};crane.apply(state)
	error=command(guide,"advance")
	if not error.is_empty():return error
	error=_commands(guide,["bolt:0","bolt:1","bolt:2","bolt:3","connection"])
	if not error.is_empty():return error
	return _park()

func _backpack() -> String:
	var pack=_equipment("backpack_hinge");var crane=_equipment("service_crane")
	var error=command(_equipment("module_supports"),"template:backpack")
	if not error.is_empty():return error
	error=_transfer("backpack_store")
	if not error.is_empty():return error
	error=_park()
	if not error.is_empty():return error
	error=_transfer("backpack")
	if not error.is_empty():return error
	_fill("chest_base",pack.spec.hinge_slots)
	error=_commands(pack,["strut:0","strut:1"])
	if not error.is_empty():return error
	_fill("chest_base",pack.spec.strut_slots)
	error=_commands(pack,["lock:0","lock:1"])
	if not error.is_empty():return error
	error=_park()
	if not error.is_empty():return error
	_fill("chest_base",pack.spec.service_slots)
	error=gantry_front("upper",true)
	if error.is_empty():error=_commands(crane,["go:receiver","down"])
	if not error.is_empty():return error
	supply_rig(crane,true)
	error=_commands(pack,["take_weight","lock:0","lock:1","close","latch:0","latch:1"])
	if not error.is_empty():return error
	error=_park()
	if not error.is_empty():return error
	return _commands(pack,["cover:0","cover:1"])

func _arm(side: String) -> String:
	var crane=_equipment("service_crane");var rail=_equipment("leg_rail")
	var error=""
	if side=="left":
		error=index_to(rail,rail.spec.lanes.parking)
		if not error.is_empty():return error
		error=_transfer("cassette")
	else:error=_transfer("right_arm_store")
	if not error.is_empty():return error
	error=_park()
	if not error.is_empty():return error
	error=_transfer(side+"_arm")
	if not error.is_empty():return error
	var shoulder=_equipment(side+"_shoulder")
	_fill("chest_base",shoulder.spec.structural_slots.filter(func(sid):return sid!=side+"_arm"))
	error=_commands(shoulder,["check_brakes","transfer_weight"])
	if not error.is_empty():return error
	_fill("chest_base",shoulder.spec.service_slots)
	return _park()

func _pauldrons() -> String:
	for side in ["left","right"]:
		var receiver=_equipment(side+"_pauldron_receiver")
		var error=_transfer(side+"_pauldron")
		if not error.is_empty():return error
		_fill(receiver.spec.owner,receiver.spec.retention_slots)
		error=_park()
		if not error.is_empty():return error
		_fill(receiver.spec.owner,receiver.spec.closure_slots)
		for operation in receiver.spec.operations:
			error=receiver.request("release:"+operation.id)
			if not error.is_empty():return side+" "+operation.id+": "+error
	return ""

# ---------------------------------------------------------------- frame-up left foot
## Foot stage boundaries (FA-02 build design): S1–S2 frame, S3–S4 ankle and pitch
## drive, S5–S8 hinge, drives and wiring, S9–S10 sole and armour.
const FOOT_STAGE_STEPS = {
	"actuator":["F","C"],
	"foot_drives":["F","C","K","D01","D02"],
	"foot_sole":["F","C","K","D","H","E"],
}

func _foot_stage_errors(errors: Array[String], stage: String) -> void:
	var model=game.model;var jig=_equipment("foot_jig");var carrier=_equipment("foot_carrier")
	_location(errors,"foot","support:foot_jig")
	_need(errors,jig!=null and not jig.moving and jig.roll_stop()=="0","Roll the foot upright first.")
	_need(errors,carrier.path<=carrier.EPS and carrier.park>=1-carrier.EPS and not carrier.moving,"Park the sole support at dispatch.")
	if stage=="foot":
		_need(errors,model.assemblies.foot.slots.values().all(func(uid):return str(uid).is_empty()),"The foot must be unbuilt.")
		_need(errors,not jig.rear_clamps_closed and not jig.toe_clamp_closed and jig.prop_stop()=="retracted" and jig.carriage_stop()=="build","Open both clamps, retract the prop, carriage at BUILD.")
		_need(errors,model.items.keys().all(func(uid):return not model.items[uid].owner.is_empty() or model.items[uid].location==game.part_defs[uid].get("location","bin")),"Fresh workshop stock must remain at its authored source.")
		return
	for owner in ["foot","forefoot","ring"]:
		for sid in _step_slots(owner,FOOT_STAGE_STEPS[stage]):
			_need(errors,not str(model.assemblies[owner].slots[sid]).is_empty(),owner+"/"+sid+" must be fitted.")
	match stage:
		"actuator":_need(errors,jig.rear_clamps_closed and jig.toe_clamp_closed and jig.prop_stop()=="retracted","Clamp the frame, prop retracted.")
		"foot_drives":_need(errors,model.assemblies.ring.parent=="foot" and model.assemblies.pitch.parent=="foot" and jig.prop_stop()=="pin_line","Seat the ring and pin the pitch drive.")
		"foot_sole":_need(errors,jig.prop_stop()=="retracted" and jig.carriage_stop()=="stow" and not jig.toe_clamp_closed,"Retract the prop, open and stow the toe carriage.")

## The finished left foot waits on the raised sole support at dispatch.
func _foot_handed_over(errors: Array[String]) -> void:
	var carrier=_equipment("foot_carrier");var jig=_equipment("foot_jig")
	_location(errors,"foot","support:foot_carrier")
	_need(errors,game.model.milestone("foot","complete"),"Finish the left foot.")
	_need(errors,carrier.at_handover(),"Hold the foot on the sole support at dispatch.")
	_need(errors,jig!=null and not jig.rear_clamps_closed and not jig.moving,"Open the rear clamps.")
	_need(errors,jig!=null and jig.beams_stop()=="up","Let the clamp beams spring up.")

## Slots of the pages whose step id starts with one of `prefixes`.
func _step_slots(owner: String, prefixes: Array) -> Array:
	var result: Array=[]
	for page in game.runtime.definition(owner).get("manual",[]):
		var step: String=str(page.get("step",""))
		if step.is_empty() or not prefixes.any(func(prefix):return step.begins_with(prefix)):continue
		for sid in page.get("slots",[]):
			if game.model.slot_definition(owner,sid).has("accepts"):result.append(sid)
	return result

func _foot_fill(owner: String, steps: Array) -> String:
	var wanted: Array=_step_slots(owner,steps)
	_fill(owner,wanted)
	var missing: Array=wanted.filter(func(sid):return str(game.model.assemblies[owner].slots[sid]).is_empty())
	return "" if missing.is_empty() else owner+": could not supply "+", ".join(missing.slice(0,4))

## A bench interlude: build on a stand, carry it over and seat it.
func _foot_bench(build: String, station: String, slot: String) -> String:
	var error: String=game.automation.suspend_at_station(build,station)
	if not error.is_empty():return build+": "+error
	_fill(build)
	if not game.model.milestone(build,"prepared"):return build+": the supplied build is not prepared."
	error=game.model.move_assembly(build,"held")
	if not error.is_empty():return build+": "+error
	var result: Dictionary=game.model.install("foot",slot,build)
	if not result.ok:return "foot/"+slot+": "+str(result.error)
	game.mount_build(build)
	return ""

func _foot_steps(work: Array) -> String:
	for item in work:
		var error: String=item.call()
		if not error.is_empty():return error
	return ""

func _foot_frame() -> String:
	var jig=_equipment("foot_jig")
	return _foot_steps([
		func():return _foot_fill("foot",["F01","F02"]),
		func():return game.automation.suspend_at_station("forefoot","foot_carriage"),
		func():return _foot_fill("forefoot",["F04"]),
		func():return command(jig,"clamps"),
		func():return command(jig,"toe"),
		func():return jog(jig,"roll+"),
		func():return _foot_fill("foot",["F08","F09"]),
		func():return _foot_fill("forefoot",["F10"]),
		func():return jog(jig,"roll-"),
		func():return _foot_fill("foot",["F12","F13"]),
		func():return _foot_fill("forefoot",["F14","F15"]),
		func():return _transfer("foot_cradle"),
		func():return _foot_fill("foot",["C02"]),
		func():return _park(),
		func():return _foot_fill("foot",["C03"]),
	])

func _foot_core() -> String:
	var error: String=foot_core_to_pitch()
	if not error.is_empty():return error
	return _foot_steps([
		func():return _foot_bench("pitch","prep3","pitch"),
		func():return _foot_fill("foot",["D02"]),
	])

## S3 up to the pitch actuator: the ring seated, the adapter in and pinned and
## the cradle clevis bolted (D01). Desktop journeys mount the pitch from here.
func foot_core_to_pitch() -> String:
	var jig=_equipment("foot_jig")
	return _foot_steps([
		# One lever throw lifts the empty prop past the pin line to PREP.
		func():return jog(jig,"prop+"),
		func():return game.automation.suspend_at_station("ring","foot_prop"),
		func():return _foot_fill("ring",["K03"]),
		func():return jog(jig,"prop-"),
		func():return "" if game.model.assemblies.ring.parent=="foot" else "ring: the prop did not seat it.",
		func():return _foot_fill("foot",["K05","K06","K07","K08"]),
		func():return _foot_bench("adapter","prep10","adapter"),
		func():return _foot_fill("foot",["K10","K11","D01"]),
	])

func _foot_drives() -> String:
	var jig=_equipment("foot_jig")
	return _foot_steps([
		func():return _foot_fill("forefoot",["H01","H02"]),
		func():return jog(jig,"carriage-"),
		func():return "" if game.model.assemblies.forefoot.parent=="foot" else "forefoot: the carriage did not join it.",
		func():return _foot_fill("foot",["H04","H05","H06"]),
		func():return _foot_bench("roll_drive","prep7","roll_drive"),
		func():return _foot_fill("foot",["D03"]),
		func():return jog(jig,"prop-"),
		func():return _foot_bench("junction_box","prep8","junction_box"),
		func():return _foot_fill("foot",["E01","E02","E03","E04","D05"]),
		func():return _foot_bench("toe_drive","prep9","toe_drive"),
		func():return _foot_fill("foot",["D06"]),
		func():return command(jig,"toe"),
		func():return jog(jig,"carriage+"),
		func():return _foot_fill("foot",["E05"]),
	])

func _foot_sole() -> String:
	var jig=_equipment("foot_jig");var carrier=_equipment("foot_carrier")
	return _foot_steps([
		func():return jog(jig,"roll+"),
		func():return _foot_fill("foot",["P"]),
		func():return jog(jig,"roll-"),
		func():return jog(carrier,"lift+"),
		func():return command(jig,"clamps"),
		func():return "" if game.model.assemblies.foot.location=="support:foot_carrier" else "foot: the foot cradle did not hand the foot to the sole support.",
		func():return _foot_fill("foot",["A"]),
	])

func _supply_eye() -> String:
	return _supply_head_build("head_eye")

## Only supplied progress parks a ring. Playing through keeps both stands occupied.
func prepare_start(stage: String) -> String:
	return _clear_stand(stage) if stage in ["head_eye","head_second"] else ""

func _clear_stand(owner: String) -> String:
	var guide: Node = game.manual_placement_guidance
	if guide._free_station(owner).is_empty():
		var other: String = guide._clears_stand(owner)
		if other.is_empty():return "Clear a workbench stand"
		var move: String = game.model.move_assembly(other,"held")
		if move.is_empty():move = game.components.put_home(other)
		if not move.is_empty():return move
	return ""

func _supply_head_build(owner: String) -> String:
	var error := _clear_stand(owner)
	if error.is_empty():error = _on_stand(owner)
	if error.is_empty():error = fill_whole(owner)
	if not error.is_empty():return error
	var drive := _equipment(game.runtime.definition(owner).drive)
	for cmd in drive.triggers:
		if cmd!="shelve" and not drive.made.has(cmd):drive.work(owner,cmd)
	error = game.model.move_assembly(owner,"held")
	if error.is_empty():error = game.components.put_home(owner)
	if not error.is_empty():return error
	return "" if drive.stored() else drive.command_label("shelve")

## The mast lift, power test and closing the face each have no new seats.
## Check every stroke as well as the cumulative milestone at a stage boundary.
func _check_stand(errors: Array[String], stage: String) -> void:
	var milestone: String = {"head_power":"bridge","head_face":"power","head_crest":"face"}.get(stage,"ready")
	var through: int = HEAD_PAGES[stage].x if HEAD_PAGES.has(stage) else HEAD_PAGES.head_crest.y
	var pages: Array = game.runtime.definition("head_frame").manual.slice(0,through)
	var drive := _equipment("head_hoist")
	var fitted: bool = game.model.milestone("head_frame",milestone)
	var seats: Dictionary = game.model.assemblies.head_frame.slots
	for page in pages:
		if not fitted and page.slots.any(func(sid):return seats[sid].is_empty()):
			errors.append(page.goal)
			return
		for row in page.objectives:
			if row.op=="operate" and not drive.made.has(row.command):
				errors.append(drive.command_label(row.command))
				return
	_need(errors,fitted,pages.back().goal)

func _supply_stand(first: int, end: int) -> String:
	var drive := _equipment("head_hoist")
	for page in game.runtime.definition("head_frame").manual.slice(first,end):
		for objective in page.objectives:
			if objective.op=="fit":
				var sid: String = objective.slots[0]
				var child: String = game.model.slot_definition("head_frame",sid).get("assembly","")
				if child.is_empty():_fill("head_frame",objective.slots)
				else:
					var error := _mount_cylinder(child,"head_frame",sid)
					if not error.is_empty():return error
			elif not drive.made.has(objective.command):
				if drive.pending()!=objective.command:return "Finish "+page.title
				drive.work("head_frame",objective.command)
				if not drive.made.has(objective.command):return drive.command_label(objective.command)
	return ""
