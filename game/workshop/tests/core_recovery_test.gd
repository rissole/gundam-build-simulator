extends "res://tests/kit/core_bench_input.gd"
## The prepared core must wait for the shell, including with the crane already
## over its store. Recover older saves with the core connected before the shell.
const Save = preload("res://scripts/workshop_save.gd")
const Stages = preload("res://scripts/build_stages.gd")
const SHELL := "power_core"
const WIDE := "PC-202__001"
var supports: Node
var saddles: Node
var crane: Node
var unstarted_controls: Dictionary

func _initialize() -> void:call_deferred("run")

func core_first() -> bool:return false

func run() -> void:
	started = Time.get_ticks_msec()
	adopt(await boot_workshop("core_shell"))
	game.save = Save.new(game,"user://core-recovery-%d.json"%OS.get_process_id())
	var stages := Stages.new(game)
	supports = game.equipment.get_equipment("module_supports")
	saddles = game.equipment.get_equipment("core_saddles")
	crane = game.equipment.get_equipment("service_crane")
	expect(stages.command(supports,"template:core").is_empty() and stages.gantry_front("upper",true).is_empty(),"fit the inserts and open the gantry before starting the shell")
	expect(stages.command(crane,"task:core_store").is_empty(),"the empty hook is set for the core")
	held_at_store()
	unstarted_controls = game.equipment.get_equipment("core_controls").capture()
	var unstarted: Dictionary = game.save.normalised_model()
	rails()
	held_at_store()
	var partial: Dictionary = game.save.normalised_model()
	complete_core()
	expect(game.model.milestone(SHELL,"ready") and crane.ride._pickup_error().is_empty(),"the locked door opens the trip")
	var finished: Dictionary = game.save.normalised_model()
	var error: String = stages._core()
	expect(error.is_empty() and game.equipment.get_equipment("core_guide").secured(),"the crane delivers the core and it connects: "+error)
	if error.is_empty():
		var delivered: Dictionary = game.save.snapshot()
		if core_first():
			await reload(delivered,finished,"finished shell trapped")
			await reload(delivered,unstarted,"core first")
		else:
			await backpack("shell first",finished)
			await reload(delivered,partial,"both rails trapped")
			expect(not game.model.milestone(SHELL,"ready"),"the recovered pair stays unfinished")
			complete_core()
			expect(game.model.milestone(SHELL,"ready"),"the rest can be fitted on the stand after exchanging inserts")
	Save.delete(game.save.path)
	finish("CORE_RECOVERY")

func complete_core() -> void:
	var stages := Stages.new(game)
	expect(stages.finish_core_shell().is_empty(),"fit the shell through the front contact")
	expect(not game.model.milestone(SHELL,"ready"),"the shell still waits for its coils")
	expect(stages._core_coils().is_empty(),"seat the coils, plugs and nose cover")
	expect(stages.finish_door().is_empty(),"hang the pressure door")
	expect(stages.finish_heart().is_empty(),"seat the heart and lock the door")
	expect(stages.finish_lid().is_empty(),"press the lid and fit both pads")

func held_at_store() -> void:
	expect(crane.next_trip()=="core_store" and crane.request("pickup")==supports.SHELL_FIRST,"the assigned hook refuses early pickup")
	expect(crane.ride._pickup_error()==supports.SHELL_FIRST and at("core")=="support:core_store","the rider sees why the core must wait")

func rails() -> void:
	expect(saddles.station_error().is_empty() and game.automation.suspend_at_station(SHELL,saddles.RIG).is_empty(),"lay the narrow keel rail")
	expect(Staging.fill(game,SHELL,[WIDE])==1 and filled(SHELL,WIDE),"fit the wide keel rail")

## Combine the real delivery with an earlier shell and its stock, as the old
## order left them. Reload through the save reader, including its integrity checks.
func reload(delivered: Dictionary, earlier: Dictionary, label: String) -> void:
	var save: Dictionary = delivered.duplicate(true)
	for key in ["items","pockets","selected_pocket"]:save.model[key]=earlier[key]
	for id in earlier.assemblies:
		if id == SHELL or id.begins_with("core_"):save.model.assemblies[id]=earlier.assemblies[id]
	if earlier.assemblies.power_core.slots.nose_cover.is_empty():
		save.equipment.core_controls = unstarted_controls.duplicate(true)
		save.equipment.coil_winder = {"turns":{},"locks":{}}
	expect(game.save.write(save).is_empty() and game.save.load_saved(),label+" reloads: "+Save.notice)
	if earlier.assemblies.power_core.location=="loose":
		# Even with its old stand fully retracted, a late shell can go there.
		await frames(40)
		expect(at(SHELL)=="loose" and supports.template=="core","the unstarted shell stays on its shelf")
		rails()
		complete_core()
		expect(game.model.milestone(SHELL,"ready"),"all 770 pieces can still go on after delivery")
		await backpack(label,delivered.model)
	else:
		await backpack(label,earlier)

func backpack(label: String, expected: Dictionary) -> void:
	await frames(40)
	var stand: Dictionary = game.leg_layout.stands.stands.core_store
	expect(stand.solid and stand.depth==0 and at(SHELL)=="support:"+saddles.STAND and game.bodies[SHELL].global_transform.is_equal_approx(saddles.places[saddles.STAND]),label+": the stand holds the shell clear of the rig")
	var button: Dictionary = supports.controls().filter(func(entry):return entry.get("cycle_templates",false))[0]
	await aim("at INSERT",button.point,Vector3(-1.05,.05,12.0))
	driver.tap(KEY_E);await frames(4)
	expect(supports.template=="backpack" and crane._ready_error("backpack_store").is_empty(),label+": E fits the backpack inserts and opens its delivery")
	var actual: Dictionary = game.save.normalised_model()
	expect(actual.items==expected.items and actual.pockets==expected.pockets and actual.assemblies.power_core.slots==expected.assemblies.power_core.slots and actual.assemblies.power_core.history==expected.assemblies.power_core.history,label+": every part and fitted identity retained")
	expect(game.model.integrity_errors().is_empty(),label+": ownership intact")
