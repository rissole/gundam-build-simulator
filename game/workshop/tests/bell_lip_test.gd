extends "res://tests/kit/bell_platform.gd"
## Hook the last rib, then drive all three recessed screws of the last
## lip segment through the roller face, starting in the middle.
const RIB := "BP-274__001"
const LIP := "BP-275__001"

func run() -> void:
	started = Time.get_ticks_msec()
	adopt(await boot_workshop("booster_bell_lip"))
	await work_at_rim()
	if await turn_rim() and await hook_rib():await segment()
	finish("BELL_LIP")

func hook_rib() -> bool:
	var assembly: Dictionary = game.runtime.definition(BELL)
	var ribs: Array = assembly.slots[LIP].requires.duplicate()
	ribs.erase(RIB)
	Stages.new(game)._fill(BELL,ribs)
	await frames(3)
	expect(game.manual_placement_guidance.pickup_sources().any(func(source):return source.get("bin")=="bp-274"),"Fetch the last rib")
	expect(not game.model.placement_error(BELL,LIP,LIP).is_empty(),"No lip until every rib is on")
	if not await fit_one(RIB):return false
	while table.fit.active==RIB and table.fit.elapsed<.36:await frames(1)
	var seat: Transform3D = game.runtime.local_slot_pose(BELL,RIB,false)
	var shift: Vector3 = game.runtime.local_slot_pose(BELL,RIB).origin-seat.origin
	expect(absf(shift.x-.001)<.00001 and shift.y<-.004 and shift.y>-.025 and
		not table.placement_error(BELL,LIP).is_empty(),"Rib drops with one millimetre relief")
	await frames(20)
	expect(table.fit.active.is_empty() and game.runtime.local_slot_pose(BELL,RIB).is_equal_approx(seat),"Hook and foot both seated")
	return table.fit.active.is_empty()

func segment() -> void:
	var assembly: Dictionary = game.runtime.definition(BELL)
	var bolts: Array = assembly.slots.keys().filter(func(sid):return assembly.slots[sid].requires==[LIP])
	var other := "BP-275__006"
	var holes: Array = assembly.slots.keys().filter(func(sid):return assembly.slots[sid].requires==[other])
	var guide: Node = game.manual_placement_guidance
	var stages := Stages.new(game)
	stages._fill(BELL,[other])
	await frames(3)
	var current: Dictionary = game.manual_progress.tracked()
	var shown: Array = guide.objective_slots(current)
	expect(shown==holes and guide.batch_slots(current).map(func(item):return item.sid)==holes,
		"The later drawing's segment lights all three holes "+str(shown))
	stages._fill(BELL,[holes[1]])
	await frames(3)
	expect(guide.objective_slots(game.manual_progress.tracked())==[holes[0],holes[2]],"Keep both remaining heads lit")
	stages._fill(BELL,assembly.milestones.lipped.filter(func(sid):return sid!=LIP and sid not in bolts))
	await frames(4)
	if not await fit_one(LIP):return
	await frames(34)
	var ids := []
	for i in [1,2,0]:
		var sid: String = bolts[i]
		var point: Vector3 = game.components.slot_point(BELL,sid)
		expect(absf(point.y-1.825)<.001 and not game.model.milestone(BELL,"lipped"),"Aim into the open hole in the roller face")
		if not await fit_one(sid):return
		ids.append(game.model.assemblies[BELL].slots[sid])
		var seat: Transform3D = game.runtime.local_slot_pose(BELL,sid,false)
		expect(table.fit.active==sid and game.runtime.local_slot_pose(BELL,sid).origin.y<seat.origin.y-.07,"Screw enters from above")
		await frames(50)
		expect(table.fit.active.is_empty() and game.runtime.local_slot_pose(BELL,sid).is_equal_approx(seat),"Head seated under the opening")
	expect(game.model.milestone(BELL,"lipped") and ids[0]!=ids[1] and ids[1]!=ids[2] and ids[0]!=ids[2] and game.model.integrity_errors().is_empty(),
		"Three separate shared screws finish the lip")
	await turn_rim()
