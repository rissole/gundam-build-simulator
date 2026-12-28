extends "res://tests/kit/core_bench_input.gd"
## Getting the first coil's strip on by real input (design/torso/core/coil.md):
## the bare tube carried from the waiting rack to a stand, its first two pages
## fitted, turned over by hand, the reel clipped on (refused while the bench's other stand
## holds work), and what the reel holds meanwhile: that stand refuses work, the
## winding crank is there, the coil only rolls and another build turns freely. Winding it:
## coil_winding_input_test.
const COIL = "core_coil_1"
const OTHER = "core_coil_2"

func _initialize() -> void:call_deferred("run")

func run() -> void:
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
	await pose_to("prep",FRONT_UP)
	for sid in page_slots(COIL,1):await fit(COIL,sid)
	expect(page_done(COIL,1),"page 2 is done")
	await clip_refused_then_clipped()
	await the_reel_holds_its_stand()
	finish("COIL_WINDER_INPUT")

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
	await pose_to("prep3",Basis(Vector3(1,2,3).normalized(),1.0))
	await at_crank("prep")
	expect(target().get("action","") == "wind:prep" and shown().contains("Winding crank") and key_line() == "Hold E Wind","the winding crank is the hold: "+str(target().get("action",""))+" "+shown()+" / "+key_line())
	expect(game.hud.target_panel.visible and game.hud.visible,"the prompt is up")
	var crank: Node3D = winder.cranks.prep
	await aim("at the front of the bench, at the coil",middle(COIL),front("prep"))
	var cued: Node = game.manual_control_guidance
	expect(cued.marked == crank or cued.visible_controls.has(crank),"the manual's glow cues the crank")
	# The crank has the spinning: by hand the coil only rolls along the bench.
	var pose: Basis = work.stands.prep.pose
	await driver.drag(Vector2(0,90),4,MOUSE_BUTTON_RIGHT)
	var turned: Quaternion = ((work.stands.prep.pose as Basis)*pose.inverse()).get_rotation_quaternion()
	expect(absf(turned.get_angle()-90*work.SPEED) < .02 and absf(turned.get_axis().x) > .999,"a right-drag rolls the coil on its strip: %.2f about %s"%[turned.get_angle(),turned.get_axis()])
