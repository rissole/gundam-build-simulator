extends "res://tests/kit/core_bench_input.gd"
## Work on a workbench turned by hand (PT7, 2026-12-29): R held or tapped, from the front, the
## end and across the bench, what lets go of it, Shift, a click that brings a hidden place round
## and the next that fits, what keeps the click from that (a place in sight, a dropped part), long
## work that only rolls, and the pose saved. Half way round and in the hand, the work is taken off the
## bench, the game paused and saved, and the winding crank and the crane's pad used. Every place a
## click fits has the arrow, and a save made half way round is loaded.
const Save = preload("res://scripts/workshop_save.gd")
const PATH = "user://work-turn-input.json"
const LEAD = "core_lead_1"
const COIL = "core_coil_1"
const OTHER = "core_coil_2"
const LONG = "booster_band_2"
const WOUND = "core_coil_3"
## Frames with the turn arrow on screen, and those of them with the manual's arrow too.
var arcs := 0
var both := 0
## Frames on end with a green place on the work and no arrow at all, and the most of them.
var bare := 0
var barest := 0

func _init() -> void:run()

func run() -> void:
	await begin()
	process_frame.connect(watch_arrows)
	await supply(LEAD,"prep3",1)
	await held_and_let_go()
	await tapped()
	await follows_the_hand()
	await snaps()
	await lets_go()
	await interrupted()
	await supply(COIL,"prep7",6)
	await brought_round()
	await rough_aim()
	await long_work_rolls()
	await saved()
	await loaded_half_way()
	expect(arcs > 0 and both == 0,"the turn arrow is never beside the manual's arrow: %d of %d frames"%[both,arcs])
	expect(barest < 24,"a place that a click fits is never long without an arrow: %d frames"%barest)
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
	expect(work.aimed() == "prep3" and rows() == [false,true,false],"aimed at, the work offers R alone: "+str(rows()))
	expect(is_instance_valid(work.outline.focused) and not is_instance_valid(game.interaction_outline.focused),"and has the quiet contour, not the pickup's")
	var before := pose()
	var view: Basis = game.camera.global_basis
	driver.key(KEY_R)
	await frames(18)
	expect(rows() == [false,false,false],"held down, R needs no word: "+str(rows()))
	driver.key(KEY_R,false)
	await frames(2)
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
		expect(game.desktop_input.turning() == "prep3" and rows() == [false,false,true] and not game.hud.target_label.visible,"a tap keeps hold of it, and only R lets go stands there: "+str(rows()))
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
	await wrong_place()
	var count := 0
	var far_off := 0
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
		expect(key_line() == "Click Bring round" and rows() == [false,true,false],sid+": the prompt offers the click and R: "+shown()+" / "+key_line()+str(rows()))
		var way: Dictionary = work.offer()
		expect(not game.manual_cue_marker.arc.visible and turning.glows_through(COIL,way.sid),sid+": its place glows through the work, and no arrow says turn")
		var shown_way: Dictionary = game.manual_placement_guidance.turn_way
		# With more of the page still to fetch, the manual's cue is at its drawer and the arc its own.
		if not shown_way.is_empty():expect((shown_way.axis as Vector3).dot(way.axis) > .99 and absf(float(shown_way.angle)-float(way.angle)) < .1,sid+": and is the way a click takes")
		if not shown_way.is_empty():expect(marked_at(game.components.slot_point(COIL,way.sid)),sid+": the manual's arrow is on the place a click brings round")
		if not shown_way.is_empty():
			# Looked away from, before they aim at the work.
			await at_work("prep7",Vector3(0,0,1.1))
			var facing: Vector3 = game.camera.global_basis*Vector3(.55,.25,-1)
			driver.look(game.camera.global_position+facing)
			await frames(20)
			var cue: Node = game.manual_cue_marker
			expect(work.aimed().is_empty() and cue.arc.visible and turning.glows_through(COIL,way.sid),sid+": not aimed at yet, the arrow round it shows the way, and the place glows")
			expect(not pointing(),sid+": and stands alone, with no arrow on the hidden place")
			var ahead: Vector3 = (game.manual_placement_guidance.turn_way.axis as Vector3).cross(cue.arc_line[-1]-game.stations.prep7.global_position)
			expect(ahead.dot(cue.arc_line[-1]-cue.arc_line[-2]) > 0,sid+": and its head goes the way the near side does")
			# From across the way no click reaches it: the arrow is on the coil, not on its far side.
			await at_work("prep7",Vector3(0,0,3.2))
			await frames(30)
			if not work.seen(work.place(COIL,way.sid)):
				far_off += 1
				expect(pointing() and not cue.arc.visible and not marked_at(game.components.slot_point(COIL,way.sid)),sid+": from 3 m off the arrow is on the coil as a whole")
			await at_work("prep7",Vector3(0,0,1.1))
			await frames(16)
			way = work.offer()
		var before := pose("prep7")
		game.hud.toast_time = 0
		var said := toast()
		click()
		await frames(5)
		expect(not work.stands.prep7.bring.is_empty() and not game.hud.refusal_tag.visible,sid+": a click brings it round, with no refusal")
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
	expect(far_off >= 1,"hidden places looked at from across the way: %d"%far_off)

func pointing() -> bool:return game.manual_cue_marker.marker.visible or game.manual_cue_marker.edge_arrow.visible

func marked_at(point: Vector3) -> bool:
	var at: Variant = game.manual_cue_marker.pointed
	return pointing() and at is Vector3 and at.distance_to(point) < .002

## Every frame of the run: the turn arrow and the manual's arrow are never on screen together, and
## some arrow is while a place on the work is green.
func watch_arrows() -> void:
	if not is_instance_valid(game) or not is_instance_valid(game.manual_cue_marker):return
	var turn: bool = game.manual_cue_marker.arc.visible
	if turn:
		arcs += 1
		if pointing():both += 1
	var green: bool = not game.paused and game.ghost.visible and game.ghost_material.albedo_color == game.SNAP_READY_COLOR and game.target.get("type","") == "component"
	bare = bare+1 if green and not turn and not pointing() else 0
	barest = maxi(barest,bare)

## From the front and beyond the bench's end, the coil turned three ways: a screw hole that a click
## fits has the arrow, also where the coil's rough outline lies over it and the hole itself is open.
func marked_where_it_fits(holes: Array) -> void:
	var at: Vector3 = game.stations.prep7.global_position
	var front_z: float = float(bench_of("prep7").z1)+.55-at.z
	var fits := 0
	var covered := 0
	for x in [0.0,-1.15]:
		for turn in [Basis.IDENTITY,Basis(Vector3.RIGHT,PI),Basis(Vector3.UP,2.2)]:
			for sid in holes:
				work.set_pose("prep7",turn)
				await aim("beside the bench, at "+sid,game.components.slot_point(COIL,sid),Vector3(at.x+x,.025,at.z+front_z))
				await frames(24)
				if target().get("type","") != "component" or not game.automation.access_error().is_empty():continue
				var hole: Vector3 = game.components.slot_point(COIL,target().sid)
				fits += 1
				if work.covers(game.bodies[COIL],game.camera.global_position,hole,game.components.sight_depth(COIL,target().sid)):covered += 1
				expect(holes.any(func(each):return marked_at(game.components.slot_point(COIL,each))),"%s, %.1f along, turned %s: a click fits it and the arrow is on it"%[target().sid,x,turn.get_euler().snappedf(.1)])
	expect(fits >= 3 and covered >= 1,"screw holes a click fits: %d, under the coil's outline: %d"%[fits,covered])

## Half way round after the click, and then with the work in hand by a tap of R: E takes it off the
## bench, Esc pauses and it is saved, the winding crank on another bench is wound and the crane's
## pad sends the player up. Each does what it always does, and the work ends whole on its bench.
func interrupted() -> void:
	await clip_strip(WOUND)
	await supply(COIL,"prep7",5)
	Staging.fill(game,COIL,page_slots(COIL,5).slice(0,2))
	game.refresh_assembly_collision(COIL)
	game.manual_progress.pin(COIL,5)
	var sid: String = page_slots(COIL,5)[2]
	if not await fetch(game.model.slot_definition(COIL,sid).accepts):return
	var away: Variant = null
	for turn in [FRONT_UP,Basis(Vector3.UP,PI),Basis(Vector3.RIGHT,PI/2),Basis(Vector3.RIGHT,-PI/2),Basis.IDENTITY]:
		work.set_pose("prep7",turn)
		await at_work("prep7",Vector3(0,0,1.1))
		await frames(12)
		if work.offer().get("angle",0.0) > .8:
			away = turn
			break
	expect(away != null,"setup: a place of the coil is well out of sight")
	await marked_where_it_fits(page_slots(COIL,5).slice(2))
	if away == null:return
	for middle_of in ["bring","hand"]:
		for what in ["save","crank","crane","take"]:
			var label: String = what+(" half way round" if middle_of == "bring" else " with it in hand")
			work.set_pose("prep7",away)
			await at_work("prep7",Vector3(0,0,1.1))
			await frames(12)
			var way: Dictionary = work.offer()
			if middle_of == "bring":
				turning.click()
				await frames(8)
				expect(not work.stands.prep7.bring.is_empty() and off(away,pose("prep7")) > .05,label+": it is on its way")
			else:
				driver.tap(KEY_R)
				await frames(4)
				await turning.move(Vector2(70,0))
				expect(game.desktop_input.turning() == "prep7" and off(away,pose("prep7")) > .5,label+": it is held")
			var there := pose("prep7")
			match what:
				"save":await _saved_half_way(label)
				"crank":await _wound_meanwhile(label)
				"crane":await _sent_up_meanwhile(label)
				"take":
					driver.tap(KEY_E)
					await frames(4)
					expect(game.held_build() == COIL and work.work_on("prep7").is_empty() and game.desktop_input.turning().is_empty(),label+": E takes the coil off the bench "+told()+" "+toast())
					await frames(30)
					expect(work.stands.prep7.bring.is_empty() and pose("prep7") == Basis.IDENTITY and game.held_build() == COIL,label+": the empty hold goes back square, and nothing turns")
					await hang(COIL,"prep7")
					expect(work.work_on("prep7") == COIL,label+": and it hangs up again")
					continue
			await frames(40)
			if middle_of == "hand" and what != "save":
				# The mouse turned it until they were out of its reach.
				there = pose("prep7")
				await frames(20)
			if middle_of == "bring":expect(absf(off(away,pose("prep7"))-float(way.angle)) < .02,label+": the turn still ends where the click meant it to")
			else:expect(game.desktop_input.turning().is_empty() and pose("prep7").is_equal_approx(there),label+": it is let go as it stood: %s, %.3f off"%[game.desktop_input.turning(),off(pose("prep7"),there)])

## Esc, the save, and the same work loaded from it.
func _saved_half_way(label: String) -> void:
	# The first Esc lets go of work in the hand.
	if not game.desktop_input.turning().is_empty():driver.tap(KEY_ESCAPE)
	driver.tap(KEY_ESCAPE)
	await frames(2)
	var there := pose("prep7")
	await frames(30)
	expect(game.paused and pose("prep7").is_equal_approx(there),label+": paused, it stands still")
	var data: Dictionary = JSON.parse_string(JSON.stringify(game.save.snapshot()))
	var error: String = game.save._check(data)
	var turn: Array = data.equipment.work_stands.turned.get("prep7",[0,0,0,1])
	expect(error.is_empty() and Quaternion(turn[0],turn[1],turn[2],turn[3]).angle_to(there.get_rotation_quaternion()) < .001,label+": it is saved as it stands "+error)
	driver.tap(KEY_ESCAPE)
	await frames(2)
	expect(not game.paused,label+": and Esc goes on")

func _wound_meanwhile(label: String) -> void:
	await at_crank("prep")
	expect(target().get("action","") == "wind:prep",label+": the winding crank is aimed at: "+shown())
	var was: float = winder.turns_of(WOUND,"inner")
	await wind(WOUND,"inner",was+.5)
	expect(winder.turns_of(WOUND,"inner") >= was+.5,label+": E held on the crank winds "+toast())

func _sent_up_meanwhile(label: String) -> void:
	await driver.aim_at_teleporter(2)
	await driver.press_teleporter()
	expect(target().get("action","") == "ride:operate",label+": the pad sends them to the crane, at its controls: %s %s"%[target().get("action",""),toast()])
	driver.stage_pose("back at the bench",front("prep7"))
	await frames(10)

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

## Where the rough aim (forgiving_aim_input_test) and the click that brings a place round meet: a
## dropped part before a hidden place keeps the click, and so does a place in sight within the
## rough aim. Straight at the hidden one with none so near, the click brings it round.
func rough_aim() -> void:
	await supply(OTHER,"prep8",5)
	Staging.fill(game,OTHER,page_slots(OTHER,5).slice(0,2))
	game.refresh_assembly_collision(OTHER)
	var screws: Array = page_slots(OTHER,5).slice(2)
	game.manual_progress.pin(OTHER,5)
	if not await fetch(game.model.slot_definition(OTHER,screws[0]).accepts):return
	expect(await posed(func():return screws.all(func(sid):return not in_sight(sid)) and not work.way_round("prep8",[work.place(OTHER,screws[0])]).is_empty()),"setup: both screw holes face away")
	var hidden: Vector3 = game.components.slot_point(OTHER,screws[0])
	driver.look(hidden)
	await frames(12)
	expect(not work.offer().is_empty(),"a click there brings a hole round")
	var uid: String = game.model.find_item("pc-312","bin")
	game.model.set_item_location(uid,"loose")
	game._spawn_loose(uid)
	var lying: WorkshopPart = game.loose[uid]
	lying.freeze = true
	lying.global_position += game.camera.global_position.lerp(hidden,.45)-(lying.global_transform*SolidHandling.bounds(lying)).get_center()
	lying.force_update_transform()
	await frames(12)
	var before := pose("prep8")
	expect(target().get("uid","") == uid and work.offer().is_empty(),"a dropped part before it takes the crosshair: "+shown().replace("\n"," | "))
	click()
	await frames(6)
	expect(pose("prep8").is_equal_approx(before) and screws.all(func(sid):return not filled(OTHER,sid)),"a click at the dropped part turns nothing")
	driver.tap(KEY_E)
	await frames(4)
	expect(game.model.held_item() == uid,"and E picks it up")
	game.components.held_body.queue_free();game.components.held_body = null
	game.model.set_item_location(uid,"bin")
	Staging.fill(game,OTHER,page_slots(OTHER,5)+page_slots(OTHER,6))
	game.refresh_assembly_collision(OTHER)
	await frames(4)
	var straps := page_slots(OTHER,7)
	game.manual_progress.pin(OTHER,7)
	if not await fetch(game.model.slot_definition(OTHER,straps[0]).accepts):return
	# A hidden strap place, and the nearest of the others in sight: under 11 degrees off it, over 14.
	for near in [false,true]:
		var pair := []
		expect(await posed(func():
			for sid in straps.filter(func(at):return not filled(OTHER,at) and not in_sight(at)):
				var others: Array = straps.filter(func(at):return not filled(OTHER,at) and in_sight(at))
				if others.is_empty() or work.way_round("prep8",[work.place(OTHER,sid)]).is_empty():continue
				driver.look(game.components.slot_point(OTHER,sid))
				others.sort_custom(func(a,b):return off_aim(a) < off_aim(b))
				if (off_aim(others[0]) < 11.0) if near else (off_aim(others[0]) > 14.0):
					pair.assign([sid,others[0]])
					return true
			return false),"setup: a strap place in sight %s a hidden one"%("beside" if near else "well away from"))
		if pair.is_empty():return
		await frames(12)
		before = pose("prep8")
		if near:
			expect(target().get("sid","") == pair[1] and work.offer().is_empty() and key_line() != "Click Bring round","%s, %d degrees off, beats the hidden %s under the crosshair: %s"%[pair[1],roundi(off_aim(pair[1])),pair[0],told()])
			click()
			await frames(6)
			expect(filled(OTHER,pair[1]) and pose("prep8").is_equal_approx(before),"and the click fits it and turns nothing")
		else:
			expect(work.offer().get("sid","") == pair[0] and key_line() == "Click Bring round","%s is hidden and %s %d degrees off: the click is for the hidden one: %s"%[pair[0],pair[1],roundi(off_aim(pair[1])),told()])
			expect(await turning.brought("prep8") and in_sight(pair[0]),"and brings it round")

func told() -> String:return "%s %s %s"%[target().get("type",""),target().get("sid",""),shown().replace("\n"," | ")]
func in_sight(sid: String) -> bool:return work.seen(work.place(OTHER,sid))
func off_aim(sid: String) -> float:return rad_to_deg(game.targeting.off_aim(game.components.slot_point(OTHER,sid)))

## Turns the work on stand F until `wanted`, seen from the bench's front: the setup of a case.
func posed(wanted: Callable) -> bool:
	var at: Vector3 = game.stations.prep8.global_position
	await aim("beside the bench, at "+OTHER,middle(OTHER),Vector3(at.x,.025,at.z+1.1))
	for roll in 12:
		for spin in 12:
			work.set_pose("prep8",Basis(Vector3.RIGHT,roll*TAU/12)*Basis(Vector3.UP,spin*TAU/12))
			if wanted.call():return true
	return false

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

## Saved while a click brings a strap's place round, and loaded: the coil stands as far round as it
## was, still, and a click brings the place the rest of the way for the next to fit.
func loaded_half_way() -> void:
	var straps: Array = page_slots(OTHER,7).filter(func(sid):return not filled(OTHER,sid))
	game.manual_progress.pin(OTHER,7)
	if straps.is_empty() or not await fetch(game.model.slot_definition(OTHER,straps[0]).accepts):
		expect(false,"setup: a strap is left to fit")
		return
	expect(await posed(func():return not straps.any(in_sight) and float(work.way_round("prep8",straps.map(func(sid):return work.place(OTHER,sid))).get("angle",0.0)) > .9),"setup: the straps' places are well out of sight")
	await turning.look_at_work("prep8")
	await frames(12)
	var from := pose("prep8")
	turning.click()
	await frames(6)
	var there := pose("prep8")
	expect(not work.stands.prep8.bring.is_empty() and off(from,there) > .05,"setup: a click has the coil on its way round")
	game.save.path = PATH
	var error: String = game.save.save_now()
	there = pose("prep8")
	expect(not work.stands.prep8.bring.is_empty(),"setup: saved before it is there")
	game.free()
	await frames(2)
	Save.notice = ""
	adopt(await boot_workshop("",8,{"save_path":PATH}))
	Save.delete(PATH)
	await frames(8)
	expect(error.is_empty() and game.restored_save and work.work_on("prep8") == OTHER and off(there,pose("prep8")) < .01,"the save loads with the coil part way round, %.4f off "%off(there,pose("prep8"))+error+" "+work.work_on("prep8"))
	await frames(40)
	expect(off(there,pose("prep8")) < .01 and work.stands.prep8.bring.is_empty(),"and it stands still there")
	game.manual_progress.pin(OTHER,7)
	if not await fetch(game.model.slot_definition(OTHER,straps[0]).accepts):return
	await at_work("prep8",Vector3(0,0,1.1))
	await frames(12)
	var sid: String = work.offer().get("sid","")
	if sid.is_empty():
		var open: Array = straps.filter(in_sight)
		expect(not open.is_empty(),"part way round, a strap's place shows or a click is offered: "+told())
		if open.is_empty():return
		sid = open[0]
	else:expect(await turning.brought("prep8") and in_sight(sid),"a click brings "+sid+" the rest of the way")
	driver.look(game.components.slot_point(OTHER,sid))
	await frames(6)
	click()
	await frames(4)
	expect(filled(OTHER,sid),"and the next click fits it "+told()+" "+toast())
