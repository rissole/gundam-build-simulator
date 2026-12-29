extends "res://tests/kit/core_bench_input.gd"
## Winding the first coil's inner layer by real input, from two pages supplied
## (design/torso/core/coil.md): the strip clipped on by hand, the crank held,
## then let go. Saved part wound and wound
## to twelve: coil_winding_save_input_test. Getting there: coil_winder_input_test.
const COIL = "core_coil_1"

func _initialize() -> void:call_deferred("run")

func run() -> void:
	await begin()
	await clip_strip(COIL)
	await tipped()
	await first_turns()
	await sleeve_waits()
	finish("COIL_WINDING_INPUT")

func tipped_by() -> float:return winder._tip(work.stands.prep.pose)

## How far the coil has gone round itself.
func spun() -> float:
	var along: Vector3 = Basis(Vector3.RIGHT,-tipped_by())*work.stands.prep.pose*Vector3.RIGHT
	return atan2(along.z,along.x)

## The reel and strip as they lie to the coil.
func lie() -> Array:
	var record: Dictionary = winder._reels[COIL]
	return [record.root,record.strip].map(func(node):return game.bodies[COIL].global_transform.affine_inverse()*node.global_transform)

## Tipped on its side the coil takes the reel with it: the strip never cuts
## through the coil.
func tipped() -> void:
	var level := lie()
	await pose_to("prep",Basis(Vector3.RIGHT,-PI/2)*FRONT_UP)
	await frames(2)
	var tipped := lie()
	expect(absf(absf(tipped_by())-PI/2) < .05 and range(2).all(func(index):return tipped[index].is_equal_approx(level[index])),"rolled 90 degrees, the reel and strip lie to the coil as they did level")
	expect(winder._reels[COIL].root.global_position.is_equal_approx(game.stations.prep2.global_position),"and the reel stays on stand B")

func first_turns() -> void:
	# The hold eases the coil back to front up first.
	await pose_to("prep",Basis(Vector3.RIGHT,-.84)*FRONT_UP)
	await at_crank("prep")
	var start := spun()
	driver.key(KEY_E)
	await frames(5)
	expect(winder.turns_of(COIL,"inner") == 0.0 and absf(tipped_by()) < .84 and absf(tipped_by()) > .5,"held, the coil first eases level: no turn yet")
	var ticks := 0
	while winder.speed <= 0.0 and ticks < 120:
		await frames(1)
		ticks += 1
	expect(absf(tipped_by()) < .001,"front up and level before it winds")
	await frames(17)
	var early: float = winder.speed
	await frames(30)
	expect(early > .3 and early < .7 and is_equal_approx(winder.speed,1.0),"it gathers speed over 0.6 s to a turn a second (%.2f after 0.3 s, %.2f after 0.8 s)"%[early,winder.speed])
	while winder.turns_of(COIL,"inner") < 2.4:await frames(1)
	driver.key(KEY_E,false)
	var turns: float = winder.turns_of(COIL,"inner")
	var turned := spun()
	var spin: float = winder._reels[COIL].spin
	await frames(20)
	expect(winder.speed == 0.0 and winder.turns_of(COIL,"inner") == turns and is_equal_approx(spun(),turned) and winder._reels[COIL].spin == spin,"letting go stops the coil and reel dead at %.2f turns"%turns)
	expect(not winder.sounds.hum.playing,"the hum stops")
	expect(turns_drawn(COIL,"inner") == 2 and winder.cues.tick == 2 and not layer_mesh(COIL,"inner").visible,"two turns are on, a tick each: %d drawn, %d ticks"%[turns_drawn(COIL,"inner"),winder.cues.tick])
	expect(absf(wrapf(turned-start-winder._direction("prep")*turns*TAU,-PI,PI)) < .05 and winder._direction("prep") == 1.0,"the coil turned with the strip it took, towards the reel's side")
	expect(absf(spin) > turns*TAU*.9 and winder._reel_radius(COIL) < .232,"the reel spun the matching way and is thinner")
	await lift(COIL)
	expect(at(COIL) == "station:prep" and shown().contains("Wind the inner layer") and key_line() == "","the part-wound coil stays on its stand and says why before E is pressed: "+shown().replace("\n"," | ")+" / "+key_line())

## The sleeve waits for the twelfth turn; it can be carried while winding.
func sleeve_waits() -> void:
	await fetch("pc-308")
	await refused(COIL,page_slots(COIL,3)[0],"Wind the inner layer")
	expect(game.equipment.refusal_controls(toast()).map(func(entry):return entry.action) == ["wind:prep"],"and the winding crank lights: "+str(game.equipment.refusal_controls(toast()).map(func(entry):return entry.action)))
	driver.tap(KEY_Q)
	await frames(10)
