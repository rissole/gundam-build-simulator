extends "res://tests/kit/core_bench_input.gd"
## The earth cap by real input, and the locks saved and restored
## (design/torso/core/coil.md, "The build"): the cap taken from the rack, built
## on a stand and its knob dragged home beside a supplied finished lead, then the
## save reloaded. A lead built by hand: coil_leads_input_test.
const PATH = "user://coil-cap-test.json"
const Save = preload("res://scripts/workshop_save.gd")
const LEAD = "core_lead_1"
const CAP = "core_cap"

func _initialize() -> void:call_deferred("run")

func run() -> void:
	Save.delete(PATH)
	await begin()
	await supply(LEAD,"prep2",2)
	expect(winder.finished(LEAD),"setup: a finished lead, both knobs shut, hangs on stand B")
	await build_cap()
	await saved_locks()
	Save.delete(PATH)
	finish("COIL_CAP_INPUT")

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
