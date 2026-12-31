extends "res://tests/kit/seat_bench.gd"
func title() -> String:return "Narrow rail"
func named() -> String:return "CHEST_RAILS_NARROW_INPUT"

func turned(label: String) -> bool:
	var count: int=moved.get(label,0)
	if count>=4:return false
	moved[label]=count+1
	await turn(Vector2(PI/2,0))
	return true

func run() -> void:
	started=Time.get_ticks_msec()
	adopt(await boot_workshop("chest_dock_rails"))
	var pages: Array=game.manual_progress.chapters().filter(func(c):return c.id=="chest_dock_rails")[0].steps
	var i:=pages.find_custom(func(s):return s.definition.title==title())
	var error:=Stages.new(game).supply_rails(i)
	expect(i>=0 and error.is_empty(),"supply the earlier pages "+error)
	if i<0 or not error.is_empty():finish(named());return
	await frames(5)
	var step: Dictionary=pages[i]
	work_on(step.owner)
	game.manual_progress.pin(build,step.page)
	if at(build)=="loose" and not await hung(build):
		expect(false,"hang "+build+" "+told());finish(named());return
	if title() in ["Narrow rail","Wide rail"]:
		var lips: Dictionary=step.duplicate(true)
		lips.definition.objectives.pop_back()
		if not await hand_page(lips):finish(named());return
		await turn(Vector2(PI,0))
		step=step.duplicate(true)
		step.definition.objectives=step.definition.objectives.slice(-1)
	if await hand_page(step):expect(page_done(build,step.page),title()+" complete")
	else:expect(false,"finish "+title())
	finish(named())
