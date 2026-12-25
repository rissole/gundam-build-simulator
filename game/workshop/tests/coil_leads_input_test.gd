extends "res://tests/kit/core_bench_input.gd"
## The leads, earth cap, finished copies and second coil by real input
## (design/torso/core/coil.md, "The build"): a lead taken from the table, built
## on a stand, each knob dragged a quarter turn home; the cap likewise; E on a
## coil and lead standing finished takes it complete from stock; and a second
## coil from its bare tube winds three times as fast. The first coil is setup.
const PATH = "user://coil-leads-test.json"
const Save = preload("res://scripts/workshop_save.gd")
const COIL = "core_coil_1"
const LEAD = "core_lead_1"
const CAP = "core_cap"

func _initialize() -> void:call_deferred("run")

func run() -> void:
	Save.delete(PATH)
	await begin()
	await frames(4)
	expect(not copy_shown("core_coil") and not copy_shown("core_lead"),"nothing stands finished before anything is built")
	await supply(COIL,"prep",8)
	await frames(4)
	expect(winder.finished(COIL) and copy_shown("core_coil") and not copy_shown("core_lead"),"setup: the first coil is finished, and only a coil stands finished")
	await build_lead()
	await build_cap()
	await take_finished("core_coil","core_coil_2")
	await take_finished("core_lead","core_lead_2")
	await second_coil()
	await saved_locks()
	Save.delete(PATH)
	finish("COIL_LEADS_INPUT")

func copy_shown(definition: String) -> bool:return not winder.offered(definition).is_empty()

func knobs(build: String) -> Array:return winder.locked[build]

## Whether the rod and knob of `lock` are drawn exactly as modelled (shut).
func as_modelled(build: String, lock: Dictionary) -> bool:
	return [lock.rod,lock.knob].all(func(sid):return winder._slot_mesh(build,sid).transform.is_equal_approx(game.runtime.local_slot_pose(build,sid)))

## Poses the stand until the knob's drag is under the crosshair.
func aim_knob(build: String, lock: Dictionary) -> void:
	var station: String = at(build).trim_prefix("station:")
	var action: String = "lock:%s/%s"%[build,lock.name]
	var error := await find_view(station,func():
		var knob: MeshInstance3D = winder._slot_mesh(build,lock.knob)
		return knob.global_transform*knob.mesh.get_aabb().get_center(),
		func():return target().get("action","") == action and game.automation.access_error().is_empty(),
		"at the front of the bench, at "+action)
	expect(error.is_empty(),action+": the knob is in sight and in reach from the bench's front ("+error+")")
	await frames(2)

func open_pose(build: String, lock: Dictionary) -> void:
	var rod: MeshInstance3D = winder._slot_mesh(build,lock.rod)
	var knob: MeshInstance3D = winder._slot_mesh(build,lock.knob)
	var seat: Transform3D = game.runtime.local_slot_pose(build,lock.knob)
	var drawn: float = knob.transform.origin.distance_to(seat.origin)
	var turned: float = (knob.transform.basis*seat.basis.inverse()).get_rotation_quaternion().get_angle()
	expect(absf(turned-PI/2) < .01 and drawn > .001 and drawn < .006,"%s %s open: a quarter turn back and drawn in (%.0f deg, %.1f mm)"%[build,lock.name,rad_to_deg(turned),drawn*1000])
	expect(not rod.transform.is_equal_approx(game.runtime.local_slot_pose(build,lock.rod)),"and its rod with it")

func build_lead() -> void:
	await take_home(LEAD)
	await hang(LEAD,"prep2")
	for sid in page_slots(LEAD,0):await fit(LEAD,sid)
	expect(page_done(LEAD,0),"the lead's first page is done")
	for sid in page_slots(LEAD,1):await fit(LEAD,sid)
	await frames(4)
	expect(game.model.milestone(LEAD,"ready") and not winder.finished(LEAD) and not page_done(LEAD,1),"every part on, the lead still waits for its locks")
	var first: Dictionary = knobs(LEAD)[0]
	var second: Dictionary = knobs(LEAD)[1]
	open_pose(LEAD,first)
	await aim_knob(LEAD,first)
	expect(shown() == "Lock knob" and target().get("input","") == "drag","the knob's prompt is its name and a drag: "+shown())
	expect(str(game.manual_progress.tracked().get("owner","")) == LEAD and winder.manual_control_actions({"command":"lock_lead"}).size() == 2,"the manual's page cues both of this lead's knobs: "+str(game.manual_progress.tracked().get("owner","")))
	await driver.drag(Vector2(100,0),4)
	expect(absf(winder.lock_of(LEAD,first.name)-.382) < .02,"a drag turns it part way (%.2f)"%winder.lock_of(LEAD,first.name))
	await aim_knob(LEAD,first)
	await driver.drag(Vector2(90,0),4)
	await frames(2)
	expect(winder.lock_of(LEAD,first.name) == 1.0 and winder.cues.snap == 1,"past 70% it snaps home with a snap")
	expect(as_modelled(LEAD,first),"shut is as modelled")
	expect(not page_done(LEAD,1),"one knob isn't the page")
	await aim_knob(LEAD,second)
	await driver.drag(Vector2(300,0),6)
	await frames(8)
	expect(winder.lock_of(LEAD,second.name) == 1.0 and as_modelled(LEAD,second),"the second knob locks")
	expect(winder.finished(LEAD) and page_done(LEAD,1) and copy_shown("core_lead"),"both locked: the page ticks and the next lead stands finished")
	# A knob can be turned back.
	await aim_knob(LEAD,second)
	await driver.drag(Vector2(-300,0),6)
	await frames(4)
	expect(winder.lock_of(LEAD,second.name) == 0.0 and not winder.finished(LEAD),"a drag the other way unlocks it")
	await aim_knob(LEAD,second)
	await driver.drag(Vector2(300,0),6)
	await frames(4)

func build_cap() -> void:
	await take_home(CAP)
	await hang(CAP,"prep3")
	for sid in page_slots(CAP,0):await fit(CAP,sid)
	await frames(4)
	var lock: Dictionary = knobs(CAP)[0]
	open_pose(CAP,lock)
	await aim_knob(CAP,lock)
	await driver.drag(Vector2(300,0),6)
	await frames(8)
	expect(winder.lock_of(CAP,lock.name) == 1.0 and as_modelled(CAP,lock) and winder.finished(CAP) and page_done(CAP,0),"the earth cap's knob locks and its page ticks")

func take_finished(definition: String, build: String) -> void:
	expect(winder.offered(definition) == build,"the next "+definition+" stands finished: "+winder.offered(definition))
	var home: Vector3 = game.bodies[build].global_position
	expect(game.bodies[build].get_node_or_null("Finished") != null and game.model.assemblies[build].history.is_empty(),build+" looks complete, its parts still in stock")
	expect(await aim_build(build) and target().get("type","") == "assembly","it is aimed at: "+str(target().get("type",""))+" "+shown())
	driver.tap(KEY_E)
	await frames(4)
	expect(at(build) == "held" and winder.finished(build) and game.hands.occupant() == build,build+" comes into the hands complete: "+at(build)+" "+toast())
	await caught_up(game.bodies[build])
	expect(game.bodies[build].get_node_or_null("Finished") == null and winder._slot_mesh(build,game.runtime.definition(build).root_slot).visible,"its own pieces are drawn")
	expect(game.loose.keys().all(func(uid):return game.model.items[uid].location == "loose"),"no piece is left lying as well as fitted")
	if definition == "core_lead":
		expect(knobs(build).all(func(lock):return winder.lock_of(build,lock.name) == 1.0 and as_modelled(build,lock)),"its knobs are already locked")
	var next: String = winder.offered(definition)
	expect(next != build and not next.is_empty(),"the one after it stands finished now: "+next)
	expect(await aim_build(next),"the next one is aimed at with hands full")
	driver.tap(KEY_E)
	await frames(3)
	expect(at(next) == "loose" and game.model.assemblies[next].history.is_empty(),"full hands take nothing and fill nothing")
	driver.tap(KEY_Q)
	await frames(10)

func second_coil() -> void:
	const SECOND = "core_coil_3"
	await supply(SECOND,"prep7",2)
	await turn_to("prep7","tilt",PI)
	await fit(SECOND,page_slots(SECOND,2)[0])
	await frames(3)
	expect(winder.reel_stand(SECOND) == "prep8" and winder._reels.has(SECOND),"the reel hangs on the other stand")
	await at_dial("prep7")
	driver.key(KEY_E)
	var ticks := 0
	while winder.turns_of(SECOND,"inner") < 6.0 and ticks < 600:
		await frames(1)
		ticks += 1
	expect(is_equal_approx(winder.speed,3.0),"with a coil finished it winds at three turns a second: %.2f"%winder.speed)
	while winder.turns_of(SECOND,"inner") < 12.0 and ticks < 900:
		await frames(1)
		ticks += 1
	driver.key(KEY_E,false)
	await frames(3)
	expect(winder.turns_of(SECOND,"inner") == 12.0 and ticks < 330,"twelve turns in %.1f s"%(ticks/60.0))

func saved_locks() -> void:
	game.save.path = PATH
	var error: String = game.save.save_now()
	expect(error.is_empty() and winder.validate(winder.capture(),game.model).is_empty(),"locks and turns save: "+error)
	var snapshot: Dictionary = winder.capture()
	game.free()
	await frames(2)
	Save.notice = ""
	adopt(await boot_workshop("",8,{"save_path":PATH}))
	await frames(8)
	expect(game.restored_save and winder.capture() == snapshot and as_modelled(LEAD,knobs(LEAD)[0]) and as_modelled(CAP,knobs(CAP)[0]),"the reload restores the locks and draws them shut")
