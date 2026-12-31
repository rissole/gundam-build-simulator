extends "res://tests/kit/leg_engine_bench.gd"
## Reach the rear face from the sill end, with the completed hatch still
## across the two neck trestles. The knob and catch belong to different builds.
const FEET := Vector3(-5.5,.025,21.12)

func run() -> void:
	started = Time.get_ticks_msec()
	adopt(await boot_workshop("hatch_works"))
	build = "hatch_frame"
	var error: String = Stages.new(game).supply_hatch("hatch_works",9)
	expect(error.is_empty(),"ready for seal "+error)
	if error.is_empty():await seal()
	finish("HATCH_SEAL")

func seal() -> void:
	var page: Dictionary = game.runtime.definition(build).manual.back()
	game.manual_progress.pin(build,16)
	await frames(4)
	for sid in page.slots:
		if not await taken(sid):return
		var point: Vector3 = game.components.slot_point(build,sid)
		for feet in [FEET,Vector3(-4.26,.025,19.6),Vector3(-6.74,.025,19.6)]:
			await aim(sid,point,feet)
			if aimed("component","sid",sid):break
		expect(aimed("component","sid",sid),"see "+sid+" "+told())
		click()
		await frames(4)
		expect(filled(build,sid),"fit "+sid+" "+toast())
		if not filled(build,sid):return
	var drive: Node = game.equipment.get_equipment("hatch_drive")
	var entries: Array = drive.manual_control_entries(page.objectives.back())
	expect(entries.size()==1,"one red knob")
	if entries.size()!=1:return
	await aim("red knob",entries[0].point,FEET)
	expect(aimed("equipment","action","hatch_seal"),"pull from the end "+told())
	var hook: Node3D
	for mesh in game.runtime.node("hatch_catch").get_children():
		if mesh.get_meta("slot_id","")=="CH-881-B__001":hook=mesh
	expect(hook!=null,"hook in the fitted catch")
	if hook==null:return
	var rest := hook.global_position
	await driver.drag(Vector2(60,0),4)
	expect(hook.global_position.distance_to(rest)>.003,"red knob lifts a fitted hook")
	await driver.drag(Vector2(95,0),4)
	await frames(24)
	expect(hook.global_position.is_equal_approx(rest),"catch returns")
	expect(page_done(build,16) and at(build)=="support:hatch_back","finished on the trestles")
