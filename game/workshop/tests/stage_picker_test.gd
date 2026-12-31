extends "res://tests/kit/harness.gd"
## Stage picker and its shared stage data, against a stand-in workshop: no boot.
const Stages=preload("res://scripts/build_stages.gd")
const Picker=preload("res://scripts/stage_picker.gd")
const Diagram=preload("res://scripts/stage_diagram.gd")
const HUD=preload("res://scripts/hud.gd")
class FakeSave extends RefCounted:
	var path="res://project.godot"
	var changed=false
	func enabled() -> bool:return true
	func unsaved() -> bool:return changed
class FakeGame extends Node:
	var automated_test=false
	var start_stage=""
	var restored_save=false
	var save=FakeSave.new()
	var paused=false
	var chosen: Variant=null
	func set_paused(value: bool) -> void:paused=value
	func start_from(stage: String) -> void:chosen=stage
class Reloads extends "res://scripts/workshop.gd":
	var reloads=0
	func _ready() -> void:pass
	func reset_demo() -> void:reloads+=1
func _initialize() -> void:call_deferred("run")
func run() -> void:
	_check_data()
	var host=Control.new();root.add_child(host)
	var game=FakeGame.new();host.add_child(game)
	var hud=HUD.new();hud.game=game;hud.root=host;hud.pause_panel=Control.new();host.add_child(hud.pause_panel)
	var picker=Picker.new(hud);host.add_child(picker)
	await frames(1,false)
	picker.open_picker(true)
	expect(picker.visible and game.paused and not hud.pause_panel.visible,"on load the picker pauses play over the workshop")
	expect(picker.rows.slice(1).map(func(row):return row.id)==Stages.ALL and picker.rows[0].title=="New workshop" and picker.selected==0,"on load without a save, New workshop leads all released stages and is selected")
	expect(picker.diagram_column.visible and picker.diagram.states.values().all(func(v):return v=="later"),"a new workshop previews the orientation, before any robot work")
	picker.handle_key(KEY_ENTER)
	expect(not picker.visible and not game.paused and game.chosen==null,"Enter on what is loaded plays it without a reload")
	game.restored_save=true;picker.open_picker(true)
	expect(picker.rows[0].title=="Continue your workshop" and not picker.diagram_column.visible,"a restored save is offered as Continue")
	picker.handle_key(KEY_ESCAPE)
	expect(not picker.visible and not game.paused and game.chosen==null,"Esc on load plays what is loaded")
	game.start_stage="chest";picker.open_picker(false)
	expect(picker.rows[0].kind=="saved" and picker.rows[picker.selected].id=="chest","from a stage run, the saved workshop is offered and the current stage selected")
	var chest: Dictionary=Stages.info("chest")
	expect(picker.preview_title.text==chest.title and picker.do_text.text==chest.you_do,"the preview shows the shared stage text")
	var listed: Array=JSON.parse_string(FileAccess.get_file_as_string("res://assets/build-stages.json")).stages
	expect(listed[100].id=="chest" and picker.preview_meta.text=="STAGE 101 OF %d · TORSO"%listed.size(),"the preview places Chest delivery 101st in the full build")
	var order:=["chest_base_floor","chest_mounts","chest_ribs","chest_beam","chest_frame","cockpit_wheels","chest_covers","chest_neck","chest_neck_walls","chest_neck_on","chest_dock_cables","chest_dock_cage","chest_dock_rails","cockpit_floor","chest_dock_power","chest_frame_sides","chest_frame_bench","chest_frame_on","chest_hub_motor","chest_turn","chest_cup","chest_bearing","chest_halves","chest_trial","chest_rack","chest_spine","chest_forks","chest_plugs","screen_1","cockpit_cage","cockpit_panels","left_chest_hub_motor","left_chest_turn","left_chest_cup","left_chest_bearing","left_chest_halves","left_chest_trial","left_chest_rack","left_chest_spine","left_chest_forks","left_chest_plugs","back_right","back_left","cockpit_pedals","stick_1","cockpit_seat","screen_2","door_springs","cockpit_interior","stick_2","cockpit_controls","pilot_door","screen_3","cockpit_hinges","screen_4","screen_main","cockpit_ride","cockpit_windows","front_frame","front_plates","intake_right_vanes","intake_right_fan","intake_right_filter","front_left","front_tunnel","front_join","intake_left_vanes","intake_left_fan","intake_left_filter","hatch_catch","hatch_opener","hatch_frame","hatch_works","belly_rails","top_frame","top_roof","top_collar","top_nose","belly_plates","belly_panel","belly_covers","chest","chest_corners","core_shell","core_coils","core_door","core_heart","core_close","core","booster_bands","booster_pumps","booster_rings","booster_chambers","booster_injectors","booster_casing","booster_pipes","booster_valve","booster_turnover","booster_chamber_second","booster_axles","booster_frame","booster_beams","booster_base","booster_engine_pump","booster_engine_chamber","booster_covers","backpack"]
	expect(listed.slice(19,19+order.size()).map(func(stage):return stage.id)==order,"the chest, the core and the boosters precede Backpack delivery, in that order: "+str(listed.slice(19,19+order.size()).map(func(stage):return stage.id)))
	picker.handle_key(KEY_DOWN);picker.handle_key(KEY_ENTER)
	expect(game.chosen=="chest_corners" and not picker.visible,"arrows move the selection and Enter starts the stage")
	game.chosen=null;game.save.changed=true;picker.open_picker(false)
	picker.handle_key(KEY_UP);picker.activate()
	expect(game.chosen==null and picker.confirming and picker.note_row.visible and picker.start_button.text.begins_with("Discard"),"unsaved changes need a second press")
	picker.handle_key(KEY_UP)
	expect(not picker.confirming and not picker.note_row.visible,"moving the selection cancels the confirmation")
	picker.activate();picker.activate()
	expect(game.chosen=="hip_cylinders_b","the second press starts the stage")
	game.chosen=null;game.save.changed=false;picker.open_picker(false)
	picker.handle_key(KEY_ESCAPE)
	expect(not picker.visible and game.paused and game.chosen==null,"Esc from the pause menu goes back to it")
	picker.open_picker(false);picker.select(0);picker.activate()
	expect(game.chosen=="","Load saved workshop reloads without a stage")
	var workshop=Reloads.new()
	workshop.start_from("pelvis")
	expect(Reloads.menu_start=="pelvis" and workshop.reloads==1,"a picked stage outlives the reload it causes")
	Reloads.menu_start=null
	workshop.free()
	var passed=checks.all(func(c):return c.passed)
	print("STAGE_PICKER ","PASS " if passed else "FAIL ",checks.size()," checks")
	host.free();hud.free();quit(0 if passed else 1)

func _check_data() -> void:
	var ids: Array=Stages.DATA.stages.map(func(s):return s.id)
	expect(Stages.ALL==ids and Stages.FOOT_STAGES==["foot","actuator","foot_drives","foot_sole"] and Stages.STAGES.front()=="hip_frame" and Stages.ALL.back()=="complete","stage order comes from the shared data")
	var groups: Array=Stages.DATA.groups.map(func(g):return g.id)
	var modules: Array=Diagram.SHAPES.map(func(shape):return shape[0])
	var covered: Dictionary={}
	for stage in Stages.DATA.stages:
		for key in ["title","you_do"]:expect(not str(stage.get(key,"")).is_empty(),stage.id+" has "+key)
		expect(stage.group in groups and stage.modules.all(func(m):return m in modules),stage.id+" names a known group and diagram modules")
		for m in stage.modules:covered[m]=true
	expect(modules.all(func(m):return covered.has(m)),"every diagram module is worked on by some stage")
	var states: Dictionary=Diagram.module_states("pelvis")
	expect(states.left_foot=="done" and states.hip=="active" and states.chest=="later","the diagram shows earlier, current and later work")
	expect(Diagram.module_states("complete").values().all(func(v):return v=="done"),"the last stage shows the whole robot done")
