extends "res://tests/kit/core_bench_input.gd"
## Winding the first coil's inner layer by real input, from two pages supplied
## (design/torso/core/coil.md): the strip clipped on by hand, the sleeve refused
## until wound, the TURN dial held, let go, the layer undone, saved and reloaded
## part wound, and wound to twelve. Getting there: coil_winder_input_test.
const PATH = "user://coil-winding-test.json"
const Save = preload("res://scripts/workshop_save.gd")
const COIL = "core_coil_1"

func _initialize() -> void:call_deferred("run")

func run() -> void:
	Save.delete(PATH)
	await begin()
	await supply(COIL,"prep",2)
	await turn_to("prep","tilt",PI)
	await fit(COIL,page_slots(COIL,2)[0])
	await frames(3)
	expect(winder.reel_stand(COIL) == "prep2" and turns_drawn(COIL,"inner") == 0,"setup: the strip is clipped on, the reel on stand B, no turn yet")
	await first_turns()
	await undo_the_layer()
	await saved_part_wound()
	await to_twelve()
	Save.delete(PATH)
	finish("COIL_WINDING_INPUT")

func first_turns() -> void:
	# TILT is untouched: the hold eases the stand back to front up first.
	await turn_to("prep","tilt",2.3)
	await at_dial("prep")
	var start: float = work.stands.prep.turn
	driver.key(KEY_E)
	await frames(5)
	expect(winder.turns_of(COIL,"inner") == 0.0 and absf(float(work.stands.prep.tilt)) > 2.3,"held, the stand first eases level: no turn yet")
	var ticks := 0
	while winder.speed <= 0.0 and ticks < 120:
		await frames(1)
		ticks += 1
	expect(absf(absf(float(work.stands.prep.tilt))-PI) < .001,"front up and level before it winds")
	await frames(17)
	var early: float = winder.speed
	await frames(30)
	expect(early > .3 and early < .7 and is_equal_approx(winder.speed,1.0),"it gathers speed over 0.6 s to a turn a second (%.2f after 0.3 s, %.2f after 0.8 s)"%[early,winder.speed])
	while winder.turns_of(COIL,"inner") < 2.4:await frames(1)
	driver.key(KEY_E,false)
	var turns: float = winder.turns_of(COIL,"inner")
	var turned: float = work.stands.prep.turn
	var spin: float = winder._reels[COIL].spin
	await frames(20)
	expect(winder.speed == 0.0 and winder.turns_of(COIL,"inner") == turns and work.stands.prep.turn == turned and winder._reels[COIL].spin == spin,"letting go stops the coil and reel dead at %.2f turns"%turns)
	expect(not winder.sounds.hum.playing,"the hum stops")
	expect(turns_drawn(COIL,"inner") == 2 and winder.cues.tick == 2 and not layer_mesh(COIL,"inner").visible,"two turns are on, a tick each: %d drawn, %d ticks"%[turns_drawn(COIL,"inner"),winder.cues.tick])
	expect(absf(wrapf(turned-start-winder._direction("prep")*turns*TAU,-PI,PI)) < .05 and winder._direction("prep") == 1.0,"the coil turned with the strip it took, towards the reel's side")
	expect(absf(spin) > turns*TAU*.9 and winder._reel_radius(COIL) < .232,"the reel spun the matching way and is thinner")
	await lift(COIL)
	expect(at(COIL) == "station:prep" and toast() == "Hold TURN to wind the inner layer first.","the part-wound coil stays on its stand: "+toast())

func undo_the_layer() -> void:
	var sid: String = page_slots(COIL,2)[0]
	var item: String = game.model.assemblies[COIL].slots[sid]
	await aim("at the front of the bench, at the coil",middle(COIL),front("prep"))
	driver.tap(KEY_Z)
	await frames(4)
	expect(not filled(COIL,sid) and game.model.items[item].location == "bin" and not game.loose.has(item),"Z takes the whole layer off, back to the reel's shelf")
	expect(winder.turns_of(COIL,"inner") == 0.0 and turns_drawn(COIL,"inner") == 0 and not winder._reels.has(COIL),"the turns, reel and strip are gone")
	await at_dial("prep")
	expect(target().get("action","") == "turn:prep","the dial is a drag again: "+str(target().get("action","")))
	await fit(COIL,sid)

func saved_part_wound() -> void:
	# The sleeve waits for the twelfth turn; it can be carried while winding.
	await fetch("pc-308")
	await refused(COIL,page_slots(COIL,3)[0],"Hold TURN to wind the inner layer first.")
	await at_dial("prep")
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
	expect(turns_drawn(COIL,"inner") == 4 and not layer_mesh(COIL,"inner").visible and winder._reels.has(COIL) and winder.holds("prep"),"and draws the four turns, the reel and the hold")
	expect(winder.validate(winder.capture(),game.model).is_empty(),"the winder's snapshot validates")

func to_twelve() -> void:
	await at_dial("prep")
	var cues: int = winder.cues.tick
	var ticks := await wind(COIL,"inner",12.0,true)
	await frames(30)
	expect(winder.turns_of(COIL,"inner") == 12.0 and winder.speed == 0.0,"it stops itself at twelve, E still held (%.1f s)"%(ticks/60.0))
	driver.key(KEY_E,false)
	await frames(3)
	expect(winder.cues.tick-cues == 8 and winder.cues.clunk == 1,"a tick a turn and a clunk at twelve: %d, %d"%[winder.cues.tick-cues,winder.cues.clunk])
	expect(layer_mesh(COIL,"inner").visible and turns_drawn(COIL,"inner") == 0 and winder._reels.has(COIL),"the layer is whole again and the strip stays on for the outer one")
	expect(page_done(COIL,2) and int(game.manual_progress.tracked().get("page",-1)) == 3,"the manual ticks the page and moves to the layer sleeve")
	await at_dial("prep")
	expect(target().get("action","") == "turn:prep","between the layers the dial drags: "+str(target().get("action","")))
