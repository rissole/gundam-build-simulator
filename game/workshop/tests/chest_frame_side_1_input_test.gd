extends "res://tests/kit/seat_bench.gd"
func number() -> int:return 1

func bench_of(id: String) -> Dictionary:
	if id.begins_with("frame_side_"):
		var point: Vector3=game.stations[id].global_position
		return {"title":"Floor stands","z1":point.z+.35,"stations":[{"id":id,"x":point.x,"z":point.z}]}
	return super(id)

func turned(title: String) -> bool:
	if moved.get(title,0)>=4:return false
	moved[title]=moved.get(title,0)+1
	await turn(Vector2(PI/2,0))
	return true

func run() -> void:
	started=Time.get_ticks_msec()
	adopt(await boot_workshop("chest_frame_sides"))
	var done:="CHEST_FRAME_SIDE_"+str(number())+"_INPUT"
	var steps_: Array=game.manual_progress.chapters().filter(func(c):return c.id=="chest_frame_sides")[0].steps
	var stages:=Stages.new(game)
	var error:=stages.supply_rails(number()-1,"chest_frame_sides")
	expect(error.is_empty(),"supply previous work "+error)
	var step: Dictionary=steps_[number()-1].duplicate(true)
	await frames(5)
	work_on(step.owner)
	game.manual_progress.pin(build,step.page)
	if number()==1:
		var pads: Node=game.equipment.get_equipment("chest_stands")
		if not pads._up():
			var at_pedal: Vector3=pads.pedal.global_position
			await aim("pedal",at_pedal,at_pedal*Vector3(1,0,1)+Vector3(.65,.05,-.6))
			driver.tap(KEY_E)
			await frames(4)
			expect(pads.way==1 and stages.settle(pads).is_empty(),"raise both pads")
			await frames(3)
		step.definition.objectives.pop_front()
	if at(build)=="loose" and not await hung(build):
		expect(false,"hang "+build+" "+told());finish(done);return
	expect(await hand_page(step) and page_done(build,step.page),step.definition.title+" complete")
	finish(done)
