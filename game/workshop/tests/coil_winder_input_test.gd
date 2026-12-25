extends "res://tests/kit/core_bench_input.gd"
## The first coil's inner layer by real input (design/torso/core/coil.md): the
## bare tube carried from the waiting rack to a stand, its first two pages fitted
## with TILT, the reel clipped on (refused while the bench's other stand holds
## work), the sleeve refused until wound, the TURN dial held, let go, the layer
## undone, saved and reloaded part wound, and wound to twelve. Another build's
## TURN dial stays a drag. The rest of the coil: coil_winder_finish_input_test.
const PATH = "user://coil-winder-test.json"
const Save = preload("res://scripts/workshop_save.gd")
const COIL = "core_coil_1"
const OTHER = "core_coil_2"

func _initialize() -> void:call_deferred("run")

func run() -> void:
	Save.delete(PATH)
	await begin()
	var step: Dictionary = game.manual_progress.tracked()
	expect(str(step.get("owner","")) == COIL and int(step.get("page",-1)) == 0,"the manual opens on coil 1's first page: "+str(step.get("owner",""))+" "+str(step.get("page","")))
	# Setup: a second tube on the stand the reel will want.
	expect(game.automation.suspend_at_station(OTHER,"prep2").is_empty(),"setup: the second tube hangs on stand B")
	await frames(4)
	await take_home(COIL)
	await hang(COIL,"prep")
	for sid in page_slots(COIL,0):await fit(COIL,sid)
	expect(page_done(COIL,0),"page 1 is done with the rear end up")
	await turn_to("prep","tilt",PI)
	expect(absf(absf(float(work.stands.prep.tilt))-PI) < .03,"TILT brings the front end up")
	for sid in page_slots(COIL,1):await fit(COIL,sid)
	expect(page_done(COIL,1),"page 2 is done")
	await clip_refused_then_clipped()
	await the_reel_holds_its_stand()
	await first_turns()
	await undo_the_layer()
	await saved_part_wound()
	await to_twelve()
	Save.delete(PATH)
	finish("COIL_WINDER_INPUT")

## A connection's prompt and click with the part in hand, without fitting it.
func refused(build: String, sid: String, reason: String) -> void:
	var station: String = at(build).trim_prefix("station:")
	var error := await find_view(station,func():return game.components.slot_point(build,sid),
		func():return target().get("type","") == "component" and target().get("sid","") == sid and shown().contains(reason),
		"at the front of the bench, at the refused "+sid)
	expect(error.is_empty(),sid+": the prompt says \""+reason+"\" ("+shown()+" / "+error+")")
	click()
	await frames(2)
	expect(toast() == reason and not filled(build,sid),sid+": a click is refused with the same words ("+toast()+")")

func clip_refused_then_clipped() -> void:
	var sid: String = page_slots(COIL,2)[0]
	await fetch("pc-307")
	await refused(COIL,sid,"Move the coil off stand B first.")
	driver.tap(KEY_Q)
	await frames(20)
	var reel: String = ""
	for uid in game.loose:
		if game.model.items[uid].kind == "pc-307":reel = uid
	expect(not reel.is_empty(),"Q puts the reel down")
	var laid: Vector3 = game.loose[reel].global_position
	await lift(OTHER)
	expect(at(OTHER) == "held","E lifts the other tube off stand B")
	await caught_up(game.bodies[OTHER])
	await hang(OTHER,"prep3")
	await aim("by the reel on the floor",game.loose[reel].global_position,Vector3(laid.x+.2,.025,laid.z+1.1))
	driver.tap(KEY_E)
	await frames(3)
	expect(game.model.held_item() == reel,"E picks the reel up again: "+shown())
	await fit(COIL,sid)
	await frames(3)
	expect(winder.reel_stand(COIL) == "prep2" and winder._reels.has(COIL),"the reel hangs on stand B")
	expect(winder._reels[COIL].root.global_position.distance_to(game.stations.prep2.global_position) < .001,"at the stand's own height")
	var strip: MeshInstance3D = winder._reels[COIL].strip
	var run: Vector3 = strip.global_basis.x
	expect(absf(run.normalized().y) < .06 and run.length() > .9 and run.length() < 1.4,"a level strip runs from the reel to the coil, %.2f m, slope %.3f"%[run.length(),run.normalized().y])
	expect(turns_drawn(COIL,"inner") == 0 and not layer_mesh(COIL,"inner").visible,"clipped, no turn is on the coil yet")

func the_reel_holds_its_stand() -> void:
	await lift(OTHER)
	expect(at(OTHER) == "held","E lifts the other tube off stand C")
	await caught_up(game.bodies[OTHER])
	await aim("at the front of the bench, at stand B",game.stations.prep2.global_position,front("prep2"))
	await frames(2)
	expect(game.automation.access_error() == "Finish winding the coil on stand A first.","stand B refuses work while the reel hangs there: "+game.automation.access_error())
	click()
	await frames(3)
	expect(at(OTHER) == "held" and toast() == "Finish winding the coil on stand A first.","and a click says so: "+toast())
	await hang(OTHER,"prep3")
	var before: float = work.stands.prep3.turn
	await turn_to("prep3","turn",before+1.0)
	expect(absf(float(work.stands.prep3.turn)-before-1.0) < .03,"another build's TURN dial still drags")
	await at_dial("prep")
	expect(target().get("action","") == "wind:prep" and shown().contains("Stand A turn"),"stand A's TURN is the winding hold: "+str(target().get("action",""))+" "+shown())
	expect(game.hud.target_panel.visible and game.hud.visible,"the prompt is up")
	var dial: Node3D = work.stands.prep.dial
	await aim("at the front of the bench, at the coil",middle(COIL),front("prep"))
	var cued: Node = game.manual_control_guidance
	expect(cued.marked == dial or cued.visible_controls.has(dial),"the manual's glow cues stand A's dial")
	# A right-drag on the coil is left alone while the strip is on.
	var pose: Array = [work.stands.prep.turn,work.stands.prep.tilt]
	await driver.drag(Vector2(120,90),4,MOUSE_BUTTON_RIGHT)
	expect([work.stands.prep.turn,work.stands.prep.tilt] == pose,"a right-drag does not turn the winding stand")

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
