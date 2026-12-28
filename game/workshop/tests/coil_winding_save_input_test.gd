extends "res://tests/kit/core_bench_input.gd"
## The first coil's inner layer by the real hold, from three turns supplied: saved
## and reloaded part wound, then wound to twelve. The strip clipped on by hand,
## letting go, the sleeve's refusal: coil_winding_input_test.
const PATH = "user://coil-winding-save-test.json"
const Save = preload("res://scripts/workshop_save.gd")
const COIL = "core_coil_1"

func _initialize() -> void:call_deferred("run")

func run() -> void:
	Save.delete(PATH)
	await begin()
	await supply(COIL,"prep",3)
	winder._set_turns(COIL,"inner",3.0)
	await frames(4)
	expect(winder.reel_stand(COIL) == "prep2" and turns_drawn(COIL,"inner") == 3,"setup: the strip is on with three turns wound")
	await saved_part_wound()
	await to_twelve()
	Save.delete(PATH)
	finish("COIL_WINDING_SAVE_INPUT")

func saved_part_wound() -> void:
	await at_crank("prep")
	winder.cues.tick = 0
	await wind(COIL,"inner",4.3)
	var turns: float = winder.turns_of(COIL,"inner")
	await frames(8)
	game.save.path = PATH
	var error: String = game.save.save_now()
	expect(error.is_empty() and FileAccess.file_exists(PATH),"a part-wound coil saves: "+error)
	game.free()
	await frames(2)
	Save.notice = ""
	adopt(await boot_workshop("",8,{"save_path":PATH}))
	await frames(8)
	expect(game.restored_save and winder.turns_of(COIL,"inner") == turns and at(COIL) == "station:prep","the save restores %.2f turns (%.2f)"%[turns,winder.turns_of(COIL,"inner")])
	expect(turns_drawn(COIL,"inner") == 4 and not layer_mesh(COIL,"inner").visible and winder._reels.has(COIL) and work.freedom("prep") == Vector3.RIGHT and winder.cranks.prep.is_visible_in_tree(),"and draws the four turns, the reel and the hold")
	expect(winder.validate(winder.capture(),game.model).is_empty(),"the winder's snapshot validates")

func to_twelve() -> void:
	await at_crank("prep")
	var cues: int = winder.cues.tick
	var ticks := await wind(COIL,"inner",12.0,true)
	await frames(30)
	expect(winder.turns_of(COIL,"inner") == 12.0 and winder.speed == 0.0,"it stops itself at twelve, E still held (%.1f s)"%(ticks/60.0))
	driver.key(KEY_E,false)
	await frames(3)
	expect(winder.cues.tick-cues == 8 and winder.cues.clunk == 1,"a tick a turn and a clunk at twelve: %d, %d"%[winder.cues.tick-cues,winder.cues.clunk])
	expect(layer_mesh(COIL,"inner").visible and turns_drawn(COIL,"inner") == 0 and winder._reels.has(COIL),"the layer is whole again and the strip stays on for the outer one")
	expect(page_done(COIL,2) and int(game.manual_progress.tracked().get("page",-1)) == 3,"the manual ticks the page and moves to the layer sleeve")
	await at_crank("prep")
	expect(target().get("action","") != "wind:prep" and winder.cranks.prep.is_visible_in_tree(),"between the layers the crank rests: "+str(target().get("action","")))
