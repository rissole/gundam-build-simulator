extends "res://tests/kit/core_bench_input.gd"
## Work on a workbench turned by hand (PT7, 2026-12-29): R held or tapped, from the front, the
## end and across the bench, what lets go of it, Shift, a click that brings a hidden place round
## and the next that fits, long work that only rolls, and the pose saved.
const LEAD = "core_lead_1"
const COIL = "core_coil_1"
const LONG = "booster_band_2"

func _init() -> void:run()

func run() -> void:
	await begin()
	await supply(LEAD,"prep3",1)
	await held_and_let_go()
	await tapped()
	await follows_the_hand()
	await snaps()
	await lets_go()
	await brought_round()
	await long_work_rolls()
	await saved()
	finish("WORK_TURN_INPUT")

func pose(station := "prep3") -> Basis:return work.stands[station].pose
func off(a: Basis, b: Basis) -> float:return a.get_rotation_quaternion().angle_to(b.get_rotation_quaternion())
func rows() -> Array:return game.hud.work_rows.map(func(row):return row.is_visible_in_tree())

## Looks at the middle of the work on `station` from `from`, metres from it over the floor.
func at_work(station: String, from: Vector3) -> void:
	var build: String = work.work_on(station)
	var at: Vector3 = game.stations[station].global_position
	await aim("beside the bench, at "+build,middle(build),Vector3(at.x+from.x,.025,at.z+from.z))
	await turning.look_at_work(station)
	game.hud.refresh()

func held_and_let_go() -> void:
	await at_work("prep3",Vector3(0,0,1.1))
	await frames(4)
	expect(work.aimed() == "prep3" and rows() == [false,true],"aimed at, the work offers R alone: "+str(rows()))
	expect(is_instance_valid(work.outline.focused) or is_instance_valid(game.interaction_outline.focused),"and is outlined")
	var before := pose()
	var view: Basis = game.camera.global_basis
	await turning.held(Vector2(PI/2/work.SPEED,0))
	expect(absf(off(before,pose())-PI/2) < .02 and game.camera.global_basis.is_equal_approx(view),"R held, a swipe of %d pixels turns it a quarter and the view holds still"%roundi(PI/2/work.SPEED))
	expect(game.desktop_input.turning().is_empty(),"R let go lets go")
	var there := pose()
	await turning.move(Vector2(60,0))
	expect(pose().is_equal_approx(there) and not game.camera.global_basis.is_equal_approx(view),"then the mouse looks round again")

func tapped() -> void:
	for letting_go in ["click","R","Esc"]:
		await at_work("prep3",Vector3(0,0,1.1))
		driver.key(KEY_R);await frames(3);driver.key(KEY_R,false)
		await frames(40)
		expect(game.desktop_input.turning() == "prep3","a tap keeps hold of it")
		var before := pose()
		await turning.move(Vector2(0,-50))
		expect(absf(off(before,pose())-50*work.SPEED) < .01,"and the mouse turns it")
		var held: String = game.model.held_item()
		var turned := pose()
		match letting_go:
			"click":click()
			"R":driver.tap(KEY_R)
			"Esc":driver.tap(KEY_ESCAPE)
		await frames(20)
		expect(game.desktop_input.turning().is_empty() and not game.paused and game.model.held_item() == held and pose().is_equal_approx(turned) and toast().is_empty(),letting_go+" lets go and does nothing else")

## From three sides: the near face goes the way the hand does.
func follows_the_hand() -> void:
	for side in {"the front":Vector3(0,0,1.1),"the end":Vector3(-1.2,0,.35),"across the bench":Vector3(0,0,-1.15)}:
		var from: Vector3 = {"the front":Vector3(0,0,1.1),"the end":Vector3(-1.2,0,.35),"across the bench":Vector3(0,0,-1.15)}[side]
		for motion in [Vector2(40,0),Vector2(0,-40),Vector2(-30,30)]:
			await at_work("prep3",from)
			if work.aimed(true) != "prep3":
				expect(false,"from "+side+" the work is aimed at")
				return
			var pivot: Vector3 = game.stations.prep3.global_position
			var near: Vector3 = pivot+(game.camera.global_position-pivot).normalized()*.2
			var before := pose()
			var seen: Vector2 = game.camera.unproject_position(near)
			await turning.held(motion)
			var moved: Vector2 = game.camera.unproject_position(pivot+pose()*before.inverse()*(near-pivot))-seen
			expect(moved.length() > 20 and moved.normalized().dot(motion.normalized()) > .97,"from %s, %s takes the near side the same way: %s"%[side,motion,moved.round()])

func snaps() -> void:
	await at_work("prep3",Vector3(0,0,1.1))
	driver.key(KEY_R)
	await frames(18)
	await turning.move(Vector2(33,-21))
	driver.key(KEY_SHIFT)
	await frames(2)
	var feet: Vector3 = game.player.global_position
	for motion in [Vector2(25,10),Vector2(70,-40)]:
		await turning.move(motion)
		var angles: Vector3 = pose().get_euler(EULER_ORDER_YXZ)/(PI/4)
		expect(angles.distance_to(angles.round()) < .001,"Shift turns it in eighths: "+str(angles.snappedf(.01)))
	driver.key(KEY_SHIFT,false)
	await frames(2)
	driver.key(KEY_R,false)
	await frames(2)
	expect(feet.distance_to(game.player.global_position) < .01 and game.desktop_input.turning().is_empty(),"and it stays so when Shift and R are let go")

func lets_go() -> void:
	for why in ["pause","focus","away"]:
		await at_work("prep3",Vector3(0,0,1.1))
		driver.key(KEY_R);await frames(3);driver.key(KEY_R,false);await frames(3)
		expect(game.desktop_input.turning() == "prep3","held again")
		match why:
			"pause":game.set_paused(true)
			"focus":game.propagate_notification(NOTIFICATION_APPLICATION_FOCUS_OUT)
			"away":driver.stage_pose("three metres off",Vector3(game.player.global_position.x,.025,game.stations.prep3.global_position.z+3.6))
		await frames(4)
		expect(game.desktop_input.turning().is_empty(),why+" lets go of it")
		if game.paused:game.set_paused(false)
		await frames(2)

## The places of a coil's last pages, each put out of sight, brought round by one click and fitted
## by the next.
func brought_round() -> void:
	await supply(COIL,"prep7",6)
	await wrong_place()
	var count := 0
	for sid in page_slots(COIL,6)+page_slots(COIL,7):
		if filled(COIL,sid):continue
		game.manual_progress.pin(COIL,6 if sid in page_slots(COIL,6) else 7)
		if not await fetch(game.model.slot_definition(COIL,sid).accepts):return
		var hidden := false
		for turn in [Basis.IDENTITY,FRONT_UP,Basis(Vector3.UP,PI),Basis(Vector3.RIGHT,PI/2),Basis(Vector3.RIGHT,-PI/2)]:
			await pose_to("prep7",turn)
			await at_work("prep7",Vector3(0,0,1.1))
			await frames(16)
			hidden = not work.offer().is_empty()
			if hidden:break
		if not hidden:
			print("never out of sight: ",sid)
			continue
		count += 1
		expect(game.manual_cue_marker.arc.visible,sid+": out of sight, the arc shows the way round")
		expect(key_line() == "Click Bring round" and rows() == [false,true],sid+": the prompt offers the click and R: "+shown()+" / "+key_line()+str(rows()))
		var way: Dictionary = work.offer()
		var shown_way: Dictionary = game.manual_placement_guidance.turn_way
		# With more of the page still to fetch, the manual's cue is at its drawer and the arc is this click's.
		if not shown_way.is_empty():expect((shown_way.axis as Vector3).dot(way.axis) > .99 and absf(float(shown_way.angle)-float(way.angle)) < .1,sid+": and is the way a click takes")
		var before := pose("prep7")
		var said := toast()
		click()
		await frames(5)
		expect(not work.stands.prep7.bring.is_empty(),sid+": a click brings it round")
		click()
		for tick in 30:
			await frames(1)
			if work.stands.prep7.bring.is_empty():break
		await frames(2)
		expect(not filled(COIL,way.sid) and toast() in ["",said],sid+": another on the way there does nothing "+toast())
		expect(absf(off(before,pose("prep7"))-float(way.angle)) < .02,sid+": by %d degrees"%roundi(rad_to_deg(way.angle)))
		await frames(20)
		expect(work.seen(work.place(COIL,way.sid)) and not game.manual_cue_marker.arc.visible,sid+": it is in sight and the arc is gone")
		driver.look(game.components.slot_point(COIL,way.sid))
		await frames(3)
		click()
		await frames(3)
		expect(filled(COIL,way.sid),sid+": the next click fits it "+toast())
	expect(count >= 3,"places brought round: %d"%count)

## A place in plain sight that the part in hand isn't for is refused, and the work stays put.
func wrong_place() -> void:
	game.manual_progress.pin(COIL,6)
	var here: Array = page_slots(COIL,6)
	# The screw of the page before: every place for it is filled.
	var kind: String = game.model.slot_definition(COIL,"PC-F8X16__055").accepts
	if not await fetch(kind):return
	var tried: Array = []
	for turn in [Basis.IDENTITY,FRONT_UP,Basis(Vector3.UP,PI)]:
		await pose_to("prep7",turn)
		await at_work("prep7",Vector3(0,0,1.1))
		for sid in here:
			driver.look(game.components.slot_point(COIL,sid))
			await frames(3)
			tried.append(str(target().get("sid","")))
			if target().get("sid","") != sid or target().get("discovery_only",false):continue
			var before := pose("prep7")
			click()
			await frames(30)
			expect(not filled(COIL,sid) and pose("prep7").is_equal_approx(before),"%s in hand, %s in sight is refused and the work stays: %s"%[kind,sid,toast()])
			return
	expect(false,"a wrong place in sight was tried: "+str(tried))

func long_work_rolls() -> void:
	var error: String = game.automation.suspend_at_station(LONG,"bench_1_span")
	expect(error.is_empty() and work.rolling("bench_1_span") == LONG,"setup: the clamp band lies across Workbench 1 "+error)
	await frames(3)
	for from in [Vector3(0,0,1.1),Vector3(0,0,-1.15)]:
		for motion in [Vector2(0,-60),Vector2(0,60),Vector2(60,0)]:
			await at_work("bench_1_span",from)
			var pivot: Vector3 = game.stations.bench_1_span.global_position
			var near: Vector3 = pivot+(game.camera.global_position-pivot).normalized()*.1
			var before := pose("bench_1_span")
			var seen: Vector2 = game.camera.unproject_position(near)
			await turning.held(motion)
			var after := pose("bench_1_span")
			expect((after*Vector3.RIGHT).distance_to(Vector3.RIGHT) < .001,"it only rolls")
			if motion.x != 0:continue
			var moved: Vector2 = game.camera.unproject_position(pivot+after*before.inverse()*(near-pivot))-seen
			expect(moved.y*motion.y > 0 and absf(off(before,after)-60*work.SPEED) < .02,"its near face goes with the hand: %s for %s"%[moved.round(),motion])

func saved() -> void:
	var before := {"prep3":pose(),"bench_1_span":pose("bench_1_span")}
	var data: Dictionary = game.save.snapshot()
	var error: String = game.save._check(JSON.parse_string(JSON.stringify(data)))
	expect(error.is_empty() and before.keys().all(func(id):return data.equipment.work_stands.turned.has(id)),"the poses are saved "+error)
	for id in before:work.set_pose(id,Basis.IDENTITY)
	work.apply(JSON.parse_string(JSON.stringify(data.equipment.work_stands)))
	for id in before:expect(off(before[id],pose(id)) < .001,id+" stands as it was saved")
