extends "res://tests/kit/leg_engine_bench.gd"
## The stand stops at the rim. Only the cartridge travels the last 750 mm.
func run() -> void:
	started = Time.get_ticks_msec()
	adopt(await boot_workshop("chest_intakes_on"))
	build = "chest_base"
	var error: String = Stages.new(game).supply_rails(2,"chest_intakes_on")
	expect(error=="","intake on forks "+error)
	if error=="":await push()
	finish("INTAKE_PUSH")

func push() -> void:
	var drive: Node = game.equipment.get_equipment("armour_drive")
	var body: Node3D = game.runtime.node("intake_right")
	var stand: Node3D = drive.stands[1]
	var rest := stand.global_position
	var start := body.global_position
	var pages: Array = game.runtime.definition(build).manual
	var page := pages.find_custom(func(p):return p.title=="Push the right intake")
	game.manual_progress.pin(build,page)
	await frames(4)
	for i in 2:
		var entries: Array = drive.manual_control_entries(pages[page].objectives[0])
		expect(entries.size()==1,"one grip at the rim")
		if entries.size()!=1:return
		await aim("right rail",entries[0].point,Vector3(-5.22,.025,6.54))
		expect(aimed("equipment","action","push_intake_right"),"push from the floor "+told())
		await driver.drag(Vector2(360,0),12)
		await frames(3)
		if i==0:
			expect(body.global_position.z>start.z+.15 and body.global_position.z<start.z+.70,"load moves under pressure")
			expect(stand.global_position.is_equal_approx(rest),"forks stay put")
	expect(page_done(build,page) and filled(build,"intake_right"),"all four catches hold")
	expect(absf(body.global_position.z-start.z-.75)<.002,"full approach to the socket")
