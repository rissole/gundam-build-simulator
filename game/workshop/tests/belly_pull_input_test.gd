extends "res://tests/kit/leg_engine_bench.gd"
## Isolate the new two-speed movement on its stand.
func run() -> void:
	adopt(await boot_workshop("foot"))
	build = "belly_rails"
	var drive: Node = game.equipment.get_equipment("armour_drive")
	drive.made["plate_e3"] = true
	for chapter in game.manual_progress._data.chapters:
		if chapter.id==build:chapter.after = []
	var error: String = Stages.new(game).supply_armour(build,12)
	expect(error.is_empty(),"rails assembled "+error)
	game.manual_progress.pin(build,12)
	await frames(4)
	var page: Dictionary = game.runtime.definition(build).manual[12]
	var inner := "CH-996-L__001"
	var middle := "CH-960-L__001"
	var at: Vector3 = game.components.slot_point(build,inner)
	var mid: Vector3 = game.components.slot_point(build,middle)
	var feet := Vector3(-4.98,.025,16.28)
	await aim("bottom strap",at+Vector3.LEFT*.051,feet)
	expect(aimed("equipment","action","plate_pull0"),"pull from the bench "+told())
	await driver.drag(Vector2(0,175),8)
	var next: Vector3 = game.components.slot_point(build,inner)
	expect(next.y<at.y-.15 and next.y>at.y-.4 and game.components.slot_point(build,middle).is_equal_approx(mid),"first slide runs alone")
	await aim("moving strap",next+Vector3.LEFT*.051,feet)
	await driver.drag(Vector2(0,330),12)
	expect(absf(at.y-game.components.slot_point(build,inner).y-.8)<.002 and absf(mid.y-game.components.slot_point(build,middle).y-.4)<.002,"both runners lock at their stops")
	var entries: Array = drive.manual_control_entries(page.objectives.back())
	expect(entries.size()==1,"thumb tab is cued")
	if entries.size()==1:
		await aim("release tab",entries[0].point,Vector3(-2.86,.025,17.58))
		expect(aimed("equipment","action","rail_return"),"reach the release "+told()+str([entries[0].point,game.camera.global_position,game.target.get("action")]))
		driver.key(KEY_E)
		await frames(80)
		driver.key(KEY_E,false)
		await frames(3)
		expect(page_done(build,12) and game.components.slot_point(build,inner).is_equal_approx(at),"spring returns and latches")
	finish("BELLY_PULL")
