extends "res://tests/kit/core_bench_input.gd"
## A lead by real input (design/torso/core/coil.md, "The build"): taken from the
## rack, built on a stand, each knob dragged a quarter turn home, and back. The
## earth cap and the saved locks: coil_cap_input_test. The rack's offers are
## rack_coil_input_test and rack_lead_input_test.
const LEAD = "core_lead_1"

func _initialize() -> void:call_deferred("run")

func run() -> void:
	await begin()
	await frames(4)
	await build_lead()
	finish("COIL_LEADS_INPUT")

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
	# A knob can be turned back.
	await aim_knob(LEAD,first)
	await driver.drag(Vector2(-300,0),6)
	await frames(4)
	expect(winder.lock_of(LEAD,first.name) == 0.0,"a drag the other way unlocks it")
	await aim_knob(LEAD,first)
	await driver.drag(Vector2(300,0),6)
	await frames(4)
	expect(winder.lock_of(LEAD,first.name) == 1.0 and not winder.finished(LEAD),"turned home again; the lead still waits for its other knob")
	await aim_knob(LEAD,second)
	await driver.drag(Vector2(300,0),6)
	await frames(8)
	expect(winder.lock_of(LEAD,second.name) == 1.0 and as_modelled(LEAD,second),"the second knob locks")
	expect(winder.finished(LEAD) and page_done(LEAD,1),"both locked: the page ticks")
	# Finished, its knobs rest: aimed at one, the lead lifts.
	var knob: MeshInstance3D = winder._slot_mesh(LEAD,second.knob)
	await aim("at the front of the bench, at the shut knob",knob.global_transform*knob.mesh.get_aabb().get_center(),front("prep2"))
	expect(target().get("type","") == "assembly" and target().get("build","") == LEAD,"aimed at a shut knob, the finished lead is the target: "+shown())
