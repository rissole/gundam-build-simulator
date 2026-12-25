extends "res://tests/kit/core_bench_input.gd"
## Winding the first coil's inner layer by real input, from two pages supplied
## (design/torso/core/coil.md): the strip clipped on by hand, the TURN dial held,
## let go, and the layer undone and clipped on again. Saved part wound and wound
## to twelve: coil_winding_save_input_test. Getting there: coil_winder_input_test.
const COIL = "core_coil_1"

func _initialize() -> void:call_deferred("run")

func run() -> void:
	await begin()
	await clip_strip(COIL)
	await tipped()
	await first_turns()
	await sleeve_waits()
	await undo_the_layer()
	finish("COIL_WINDING_INPUT")

## The reel and strip as they lie to the coil.
func lie() -> Array:
	var record: Dictionary = winder._reels[COIL]
	return [record.root,record.strip].map(func(node):return game.bodies[COIL].global_transform.affine_inverse()*node.global_transform)

## Tipped on its side the coil takes the reel with it: the strip never cuts
## through the coil.
func tipped() -> void:
	var level := lie()
	await turn_to("prep","tilt",PI/2)
	await frames(2)
	var tipped := lie()
	expect(absf(float(work.stands.prep.tilt)-PI/2) < .05 and range(2).all(func(index):return tipped[index].is_equal_approx(level[index])),"tilted 90 degrees, the reel and strip lie to the coil as they did level")
	expect(winder._reels[COIL].root.global_position.is_equal_approx(game.stations.prep2.global_position),"and the reel stays on stand B")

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

## The sleeve waits for the twelfth turn; it can be carried while winding.
func sleeve_waits() -> void:
	await fetch("pc-308")
	await refused(COIL,page_slots(COIL,3)[0],"Hold TURN to wind the inner layer first.")
	driver.tap(KEY_Q)
	await frames(10)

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
