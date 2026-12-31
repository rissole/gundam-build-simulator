extends "res://tests/kit/leg_engine_bench.gd"
## The rolling fork under a belly piece: it goes in with the piece under one push, and is gone once the piece
## hangs. The rails drop over the floor edge, a cover comes in from the side.
func run() -> void:
	started = Time.get_ticks_msec()
	adopt(await boot_workshop("chest_belly_on"))
	build = "chest_base"
	var stages := Stages.new(game)
	await push(stages,"Hang the rails","belly_rails",Vector3(0,0,-1.55))
	await push(stages,"Right studs","cover_right",Vector3(1.55,0,0))
	finish("BELLY_PUSH")

func push(stages: Object, title: String, piece: String, stand: Vector3) -> void:
	var pages: Array = game.runtime.definition(build).manual
	var page := pages.find_custom(func(p):return p.title==title)
	var chapter: Dictionary = game.manual_progress.chapters().filter(func(c):return c.id=="chest_belly_on")[0]
	var before: int = chapter.steps.find_custom(func(s):return s.definition.title==title)
	var error: String = stages.supply_rails(before,"chest_belly_on")
	expect(error=="",title+": supplied "+error)
	if error!="":return
	var drive: Node = game.equipment.get_equipment("armour_drive")
	var key := "seat_"+piece
	var body: Node3D = game.runtime.node(piece)
	var fork: Node3D = drive.stands[piece+"_fork"]
	var start := body.global_position
	var gap := fork.global_position-start
	expect(fork.visible,title+": the piece stands on the fork")
	game.manual_progress.pin(build,page)
	await frames(4)
	for i in 2:
		var entries: Array = drive.manual_control_entries(pages[page].objectives[0])
		expect(not entries.is_empty(),title+": a grip on the piece")
		if entries.is_empty():return
		await aim("grip",entries[0].point,Vector3(entries[0].point.x,.025,entries[0].point.z)+stand)
		expect(aimed("equipment","action",key),title+": pushed from the floor "+told())
		await driver.drag(Vector2(400,0),12)
		await frames(3)
		if i==0:expect(body.global_position.distance_to(start)>.5 and (fork.global_position-body.global_position).distance_to(gap)<.002,title+": the fork rolls in with the piece: %s to %s, fork %s"%[start,body.global_position,fork.global_position])
	expect(page_done(build,page) and not fork.visible,title+": it hangs, and the fork is gone")
	var anchor: String = game.model.slot_definition(build,piece).child_anchor_slot
	var home: Transform3D = game.runtime.node(build).global_transform*game.runtime.local_slot_pose(build,piece,false)*game.runtime.local_slot_pose(piece,anchor).affine_inverse()
	expect(body.global_position.distance_to(home.origin)<.002,title+": it is home")
