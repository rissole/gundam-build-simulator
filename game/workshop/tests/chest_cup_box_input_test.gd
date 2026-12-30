extends "res://tests/chest_turn_input_test.gd"
## Supply the closed bowl and earlier stand pages. Each new part comes from stock.
func run() -> void:await root_page(5)

func root_page(number: int) -> void:
	started = Time.get_ticks_msec()
	adopt(await boot_workshop("core_shell"))
	drive = game.equipment.get_equipment("socket_fork")
	var stages = Stages.new(game)
	expect(stages.close_cup().is_empty(),"closed cup on the neck trestles")
	var pages = game.runtime.definition(ID).manual
	var index = 17 + number - 5
	for i in range(17,index):Staging.fill(game,ID,pages[i].slots)
	game.manual_progress.pin(ID,index)
	await frames(6)
	for sid in pages[index].slots:
		await put(ID,sid)
		if not filled(ID,sid):break
	expect(page_done(ID,index),"complete "+pages[index].title)
	finish("CUP_ROOT")
