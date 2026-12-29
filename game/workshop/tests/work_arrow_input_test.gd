extends "res://tests/kit/leg_engine_bench.gd"
## A hidden place found by the bent arrow alone, by real input on every machine whose work turns on a
## bench: the part from its shelf in hand, the work turned so that its place is well out of sight, then
## R held and the mouse taken the way the arrow points until it goes, and a click. The arrow stays all
## that time, never beside another and never turning right round. The chamber rings' screws last, on
## stands G and H, one after another. And with empty hands the work keeps its own prompt.
const LEAD = "core_lead_1"
## Build, stand, place.
const PLACES = [["roll_drive","prep","FA-527__003"],["toe_drive","prep2","H-12040__2013"],["pitch","prep4","FA-527__001"],
	["booster_pump_1","prep7","BP-113__001"],["leg_engine_1",SPAN,"LG-619__EA001"]]
## Ways the work may have been left turned.
const LEFT = [Vector3(0,PI,0),Vector3(PI/2,0,0),Vector3(-PI/2,0,0),Vector3(PI,0,0),Vector3(0,PI/2,0),Vector3(0,-PI/2,0),Vector3(0,0,0)]

func run() -> void:
	await begin()
	for chapter in game.manual_progress._data.chapters:chapter.after = []
	await empty_handed()
	for entry in PLACES:await by_the_arrow(entry[0],entry[1],entry[2])
	for id in ["booster_ring_1","booster_ring_2"]:await ring_screws(id)
	finish("WORK_ARROW_INPUT")

## The lead's open lock knob faces away: E still lifts it, and says so, with Hold R under it.
func empty_handed() -> void:
	await supply(LEAD,"prep3",2)
	winder._set_lock(LEAD,knobs(LEAD)[0].name,0.0)
	game.model.changed.emit()
	game.manual_progress.pin(LEAD,1)
	work_on_stand(LEAD,"prep3")
	await to_front()
	work.set_pose("prep3",Basis(Vector3.UP,PI/3))
	await frames(2)
	expect(not work.controls_on("prep3").is_empty() and not work.controls_on("prep3").any(work.seen),"setup: the lock knob is out of sight")
	# At the lead itself, between its knobs.
	var body: Node3D = game.bodies[LEAD]
	driver.look(body.global_transform*preload("res://scripts/solid_handling.gd").bounds(body).get_center())
	await frames(12)
	expect(not work.offer().is_empty() and shown().contains(game.build_label(LEAD)) and key_line() == "E Carry" and game.hud.work_row.is_visible_in_tree(),"empty-handed: its name, E Carry, and Hold R Turn under them: "+shown().replace("\n"," | ")+" / "+key_line())
	var got: Dictionary = await turning.along_arrow("prep3")
	expect(got.pulls > 0 and got.beside == 0 and work.controls_on("prep3").any(work.seen),"the arrow leads the hand to the knob: "+told_way(got))
	driver.tap(KEY_E)
	await frames(3)
	expect(at(LEAD) == "held","and E lifts it: "+at(LEAD)+" "+toast())
	game.components.put_home(LEAD)
	await frames(2)

func by_the_arrow(id: String, on_stand: String, sid: String) -> void:
	var d: Dictionary = game.runtime.definition(id)
	var page: int = range(d.manual.size()).filter(func(i):return sid in d.manual[i].slots)[0]
	var before: Array = []
	for i in page:before.append_array(d.manual[i].slots)
	before.append_array(d.manual[page].slots.slice(0,d.manual[page].slots.find(sid)))
	var error: String = game.automation.suspend_at_station(id,on_stand)
	if error.is_empty() and not before.is_empty():error = Stages.new(game).fill_whole(id,before)
	game.refresh_assembly_collision(id)
	work_on_stand(id,on_stand)
	game.manual_progress.pin(id,page)
	await frames(4)
	expect(error.is_empty() and not filled(id,sid),"setup: "+id+" on "+on_stand+" up to "+sid+" "+error)
	# Alike ones go into whichever comes into sight.
	var kind: String = d.slots[sid].accepts
	if await taken(sid):await followed([sid]+d.manual[page].slots.filter(func(other):return other != sid and d.slots[other].get("accepts","") == kind and not filled(id,other) \
			and d.slots[other].requires.all(func(need):return filled(id,need))),1)

## All four, each from where the last one left the ring: it only spins, the wedge ring resting on it.
func ring_screws(id: String) -> void:
	var latch: Node = game.equipment.get_equipment("ring_catch")
	var screws: Array = latch.rings[id].groups["H-12035@track"]
	var on_stand: String = game.runtime.definition(id).only_station
	var error: String = game.automation.suspend_at_station(id,on_stand)
	Staging.fill(game,id,game.runtime.definition(id).slots.keys().filter(func(sid):return sid not in screws))
	game.refresh_assembly_collision(id)
	work_on_stand(id,on_stand)
	game.manual_progress.pin(id,1)
	await frames(4)
	expect(error.is_empty() and work.freedom(on_stand) == Vector3.UP,"setup: "+id+" on "+on_stand+", its wedge ring resting on the dowel "+error)
	var open: Array = screws.duplicate()
	var turned_for := 0
	while not open.is_empty():
		if not await taken(open[0]):return
		var there := await followed(open,0 if open.size() == 4 or turned_for > 0 else 1)
		if there.is_empty():return
		if followed_by > 0:turned_for += 1
		open.erase(there)
	expect(turned_for > 0,id+": screws that needed the arrow: %d"%turned_for)

var followed_by := 0

## With the part for `open` in hand, from the bench's front: which place it went into, or "". At
## least `least` of them has to be out of sight to begin with.
func followed(open: Array, least: int) -> String:
	if least > 0:
		var angle := await left_turned(func():return open.map(func(sid):return work.place(build,sid)))
		expect(angle > .5,"%s %s: well out of sight, %.1f rad"%[build,open[0],angle])
	await to_front()
	await bring_carried()
	await turning.look_at_work(station)
	await frames(14)
	followed_by = 0
	if not open.any(func(sid):return work.seen(work.place(build,sid))):
		expect(game.manual_cue_marker.arc.visible and key_line() == "Hold R Turn","%s %s: the bent arrow shows the way before R is down: %s"%[build,open[0],key_line()])
		var got: Dictionary = await turning.along_arrow(station)
		followed_by = got.pulls
		expect(got.pulls > 0 and got.beside == 0 and got.flips == 0 and got.gaps == 0,"%s %s: it stays while R is held, alone, and never turns right round: %s"%[build,open[0],told_way(got)])
	var seen: Array = open.filter(func(sid):return work.seen(work.place(build,sid)))
	expect(not seen.is_empty(),"%s %s: one hold of R along the arrow brings it into sight"%[build,open[0]])
	for sid in seen:
		driver.look(game.components.slot_point(build,sid))
		await frames(4)
		if not aimed("component","sid",sid):continue
		click()
		await frames(4)
		expect(filled(build,sid),"%s %s: and a click fits it %s"%[build,sid,toast()])
		return sid if filled(build,sid) else ""
	expect(false,"%s: aimed at from where the player stands: %s %s"%[build,told(),shown()])
	return ""

func told_way(got: Dictionary) -> String:return "%d pulls, turned %d degrees, %d flips, %d gaps, %d beside another"%[got.pulls,got.degrees,got.flips,got.gaps,got.beside]

func work_on_stand(id: String, on_stand: String) -> void:
	build = id
	station = on_stand
	bench = bench_of(on_stand)

func to_front() -> void:
	var hold: Vector3 = game.stations[station].global_position
	driver.stage_pose("at the front of "+str(bench.title),Vector3(hold.x,.025,float(bench.z1)+.6))
	await frames(3)

## The work as somebody left it: of LEFT, the way that takes the longest turn to show one of `places`.
func left_turned(places: Callable) -> float:
	await to_front()
	await turning.look_at_work(station)
	var most := 0.0
	var worst: Basis = work.stands[station].pose
	for angles in LEFT:
		work.set_pose(station,Basis.from_euler(angles))
		await frames(1)
		var angle: float = work.way_round(station,places.call()).get("angle",0.0)
		if angle <= most:continue
		most = angle
		worst = work.stands[station].pose
	work.set_pose(station,worst)
	await frames(2)
	return most
