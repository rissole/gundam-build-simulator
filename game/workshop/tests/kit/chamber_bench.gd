extends "res://tests/kit/leg_engine_bench.gd"
## Use the real bins, pockets, workbench and controls. Supply only the
## pages before the one under test. The crane has its own ridden case.
const FIRST = "booster_ring_1"
const SECOND = "booster_ring_2"
const Target = preload("res://scripts/rig_target.gd")
var latch: Node

func begin() -> void:
	started = Time.get_ticks_msec()
	adopt_ring(await boot_workshop("foot"))
	work_on(FIRST)
	await hang_ring()

func adopt_ring(workshop: Node) -> void:
	adopt(workshop)
	latch = game.equipment.get_equipment("ring_catch")
	for chapter in game.manual_progress._data.chapters:
		if chapter.id=="booster_rings":chapter.after=[]

func work_on(id: String) -> void:
	build = id
	station = game.runtime.definition(id).only_station
	bench = bench_of(station)

func hang_ring() -> void:
	var error: String = game.automation.suspend_at_station(build,station)
	expect(error.is_empty(),build+" on "+station+": "+error)
	game.manual_progress.pin(build,0)
	await frames(4)
	expect(latch.rings[build].support.is_visible_in_tree(),build+" held on three supports")

func round_trip(page: int) -> void:
	var filename := "user://chamber-%d.json"%OS.get_process_id()
	game.save.path = filename
	var error: String = game.save.save_now()
	var before: Dictionary = latch.capture()
	var loaded: Node = await Roundtrip.boot_isolated(self,filename)
	var after: Dictionary = loaded.equipment.get_equipment("ring_catch").capture()
	expect(error.is_empty() and loaded.restored_save,"reload the rings: "+error)
	for id in [FIRST,SECOND]:
		var a: Dictionary = game.model.assemblies[id]
		var b: Dictionary = loaded.model.assemblies[id]
		expect(a.location==b.location and a.slots==b.slots,id+" keeps all pieces fitted")
		expect(before[id].made==after[id].made,id+" same test stops")
		expect(is_equal_approx(before[id].stroke,after[id].stroke),id+" restores the knob")
	var turned: Basis = loaded.equipment.get_equipment("work_stands").stands[station].pose
	expect(turned.is_equal_approx(work.stands[station].pose),"hangs there as it was turned: "+str(turned.get_euler()))
	game.free()
	adopt_ring(loaded)
	game.manual_progress.pin(build,page)
	preload("res://scripts/workshop_save.gd").delete(filename)
	await frames(3)

func fit_group(group: String) -> bool:
	var open: Array = latch.rings[build].groups[group].duplicate()
	while not open.is_empty():
		if not await taken(open[0]):return false
		var sid := await fitted(open,group)
		if sid.is_empty():return false
		open.erase(sid)
	return true

func guide_at(command: String, ready: bool) -> bool:
	var color: Color = latch.ghost.material.get_shader_parameter("glow_color")
	return latch.ghost.is_visible_in_tree() and game.manual_control_guidance.objective.get("command","")==command and game.manual_progress.tracked().owner==build and color.is_equal_approx(Target.GHOST_READY_COLOR if ready else Target.GHOST_COLOR)
