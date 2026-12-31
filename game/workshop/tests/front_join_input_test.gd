extends "res://tests/kit/leg_engine_bench.gd"
## A real push at the inner web must close both gaps without shifting the tunnel.
func run() -> void:
	started = Time.get_ticks_msec()
	adopt(await boot_workshop("front_join"))
	build = "chest_front"
	game.manual_progress.pin(build,24)
	await frames(4)
	var page: Dictionary = game.runtime.definition(build).manual[24]
	var drive: Node = game.equipment.get_equipment("armour_drive")
	var entries: Array = drive.manual_control_entries(page.objectives.back())
	expect(entries.size()==1,"one push at the web")
	if entries.size()==1:
		var left := "CH-905__002"
		var right := "CH-905__001"
		var floor_id := "CH-919-A__001"
		var middle: Vector3 = game.components.slot_point(build,floor_id)
		var start: Vector3 = game.components.slot_point(build,left)
		expect(absf(start.x-middle.x+1.74)<.005,"left stand starts clear")
		var behind := Vector3(start.x,.025,entries[0].point.z+1.02)
		await aim("left web",entries[0].point,behind)
		expect(aimed("equipment","action","front_t4"),"reach the web from behind "+told())
		await driver.drag(Vector2(200,0),8)
		var half: Vector3 = game.components.slot_point(build,left)
		expect(half.x>start.x+.1 and half.x<middle.x-.75,"visible travel before contact")
		await aim("moving web",half+Vector3.BACK*.545,behind)
		await driver.drag(Vector2(300,0),10)
		await frames(4)
		expect(page_done(build,24),"stands stop at the tunnel")
		expect(absf(game.components.slot_point(build,left).x-middle.x+.72)<.005,"left spacers touch")
		expect(absf(game.components.slot_point(build,right).x-middle.x-.72)<.005,"right spacers touch")
		expect(game.components.slot_point(build,floor_id).is_equal_approx(middle),"middle stand stays put")
	finish("FRONT_JOIN")
