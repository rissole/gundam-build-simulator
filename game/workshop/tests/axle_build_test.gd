extends "res://tests/chamber_bed_test.gd"
## The first engine's first axle by real input: the stub axle from aisle 8 onto the axle block, its key
## and its side plate over the cone, then the nut, spun down with E held and the mouse circled. It swings
## on by itself while the hand is on it, stops with the hand, and draws the plate home. Half way it stays
## over a load. The screws wait for it, and the finished axle stays on the block.
const AXLE := "booster_axle_1"
const Target = preload("res://scripts/rig_target.gd")
const FRONT := 21.05
var machine: Node
var spec: Dictionary

func work_on(id: String) -> void:
	build = id
	station = game.runtime.definition(id).only_station
	bench = {"title":"the axle block","z1":FRONT}

func run() -> void:
	started = Time.get_ticks_msec()
	adopt(await boot_workshop("booster_axles"))
	machine = game.equipment.get_equipment("axle_nut")
	spec = machine.axles[AXLE].spec
	work_on(AXLE)
	expect(tracked() == [AXLE,0] and game.equipment.get_equipment("engine_bed").way == 1.0,"the manual asks for the first axle, and the block is up: "+str(tracked()))
	expect(game.manual_placement_guidance.placements().any(func(place):return place.get("pickup","") == AXLE),"the stub axle is lit on its shelf")
	if await hung(AXLE) and await stood() and await plated() and await nut_on() and await spun() and await locked():
		expect(machine.finished(AXLE) and tracked() == ["booster_axle_2",0],"the axle is finished and the manual goes on: "+str(tracked()))
		await stays()
		await kept("the finished axle",1.0)
	expect(game.model.integrity_errors().is_empty(),"every piece is in one place: "+str(game.model.integrity_errors()))
	finish("AXLE_BUILD")

func turned(_title: String) -> bool:return false

## Facing the block from the north the key's place is hidden: spot by spot the arrow leads round to where a click fits it.
func round_to(sid: String) -> bool:
	var cue: Node = game.manual_placement_guidance
	var point: Vector3 = game.components.slot_point(AXLE,sid)
	for from in [Vector3(-1.2,.025,19.95),Vector3(-1.2,.025,20.1),Vector3(-.9,.025,19.95)]:
		await driver.stage_aim("north of the block",point,from)
		await frames(90)
		expect(not game.targeting.press_error().is_empty() and not cue.floor_way.way.is_empty(),"from %s it is hidden, and the arrow leads round: '%s'"%[from,shown().replace("\n"," | ")])
		var hops := 0
		while hops < 6 and not cue.floor_way.way.is_empty():
			var spot: Vector3 = cue.floor_way.way[cue.floor_way._at]
			expect(await driver.walk(spot,400,.12),"they can walk to %s"%spot)
			driver.look(point);await frames(40)
			hops += 1
		expect(target().get("sid","") == sid and game.targeting.press_error().is_empty(),"and after %d steps, at %s, a click would fit it: '%s'"%[hops,game.player.global_position,shown().replace("\n"," | ")])
	return true

## How far a piece stands off its seat, up along the axle.
func off(sid: String) -> float:
	return game.runtime.local_slot_pose(AXLE,sid,false).origin.x-(machine._mesh(AXLE,sid) as Node3D).transform.origin.x

func stood() -> bool:
	var frame: Transform3D = game.runtime.node(AXLE).global_transform
	expect(frame.basis.x.is_equal_approx(Vector3.DOWN) and frame.basis.y.is_equal_approx(Vector3.BACK) and absf(frame.origin.y-.7575) < .001,"it stands on its tongue, its slot to the south: "+str(frame))
	return true

func plated() -> bool:
	for sid in game.runtime.definition(AXLE).manual[0].slots:
		if not await taken(sid) or game.model.slot_definition(AXLE,sid).accepts == "bp-204" and not await round_to(sid) or (await fitted([sid],"Stub axle")).is_empty():return false
	await frames(4)
	expect(page_done(AXLE,0) and absf(off(spec.plate)-machine.PROUD) < .0002,"the side plate is on, a little up the cone: %.4f"%off(spec.plate))
	return page_done(AXLE,0)

func nut_on() -> bool:
	for sid in [spec.ring,spec.nut]:
		if not await taken(sid) or (await fitted([sid],"Axle nut")).is_empty():return false
	await frames(4)
	expect(absf(off(spec.nut)-machine.PROUD-machine.FREE) < .0002 and absf(off(spec.ring)-machine.PROUD) < .0002,"the nut is on the end of its thread: %.4f"%off(spec.nut))
	# A screw can't go in before the nut is down, and says what to do.
	if not await taken(spec.screws[0]):return false
	var point: Vector3 = game.components.slot_point(AXLE,spec.screws[0])
	await aim("by the axle block, at a screw's place",point,Vector3(point.x,.025,FRONT+.6))
	click();await frames(3)
	var reason: String = game.hud.target_refusal_label.text if game.hud.target_refusal.is_visible_in_tree() else toast()
	expect(not filled(AXLE,spec.screws[0]) and reason == machine.UNSPUN,"the nut first: "+reason)
	return true

func reached() -> bool:
	await aim("by the axle block, at the nut",machine._spot(AXLE),Vector3(game.stations[station].global_position.x,.025,FRONT+.6))
	driver.look(machine._spot(AXLE))
	await frames(2)
	return aimed("equipment","action","spin:"+AXLE)

## A spot on the nut nearest the player, before and after it has turned a little on.
func arrows_true() -> void:
	var heads: Array = machine.arrows.ghost.get_children().filter(func(head):return head.visible)
	expect(heads.size() == 3,"three arrowheads round it: %d"%heads.size())
	var nut: Node3D = machine._mesh(AXLE,spec.nut)
	for head: Node3D in heads:
		var local: Vector3 = nut.global_transform.affine_inverse()*head.global_position
		var to: Vector3 = (game.runtime.node(AXLE).global_transform*machine._pose(AXLE,spec.nut,machine.axles[AXLE].wound+.004))*local
		expect(head.global_basis.x.normalized().dot((to-head.global_position).normalized()) > .95,"an arrowhead points the way the nut turns: %.2f"%head.global_basis.x.normalized().dot((to-head.global_position).normalized()))

func spun() -> bool:
	expect(machine.ghost.is_visible_in_tree() and machine.ghost.material.get_shader_parameter("glow_color").is_equal_approx(Target.GHOST_COLOR),"where the nut goes shows")
	arrows_true()
	# The refused screw left the camera aimed at its hole. Check the nut’s own prompt.
	expect(await reached(),"the nut is in reach before filling the hands: "+told())
	await hands_full("the axle nut")
	var there := await reached()
	expect(there and key_line() == "Hold E Spin","the nut is offered: "+told()+" '"+key_line()+"' "+shown().replace("\n"," | "))
	if not there:return false
	driver.key(KEY_E);await frames(2)
	await driver.circle(1.0,60.0,36)
	expect(not machine.arrows.ghost.visible,"the arrowheads are gone once it turns")
	var pushed: float = machine.axles[AXLE].wound
	await frames(30)
	var swung: float = machine.axles[AXLE].wound
	expect(swung > pushed+.02 and swung < 1.0,"the hand still, the nut swings on: %.3f to %.3f"%[pushed,swung])
	await driver.circle(.5,60.0,18)
	driver.key(KEY_E,false);await frames(3)
	var half: float = machine.axles[AXLE].wound
	await frames(20)
	expect(is_equal_approx(machine.axles[AXLE].wound,half) and half < .8 and absf(off(spec.plate)-machine.PROUD) < .0002,"let go it stays, the plate still up: %.3f"%half)
	await kept("the nut half way down",half)
	if not await reached():return false
	driver.key(KEY_E);await frames(2)
	for turn in 14:
		if machine.axles[AXLE].wound == 1.0:break
		await driver.circle(1.0,60.0,48)
	driver.key(KEY_E,false);await frames(3)
	expect(machine.axles[AXLE].made.has("spin") and absf(off(spec.nut)) < .0001 and absf(off(spec.plate)) < .0001 and absf(off(spec.ring)) < .0001,"down, it has drawn the plate onto the cone: %.4f %.4f"%[off(spec.nut),off(spec.plate)])
	expect(machine.controls().is_empty(),"and is left alone")
	return machine.axles[AXLE].made.has("spin")

func locked() -> bool:
	var slots: Array = game.runtime.definition(AXLE).manual[1].slots
	for wanted in [spec.screws.duplicate(),[slots[-2]],[slots[-1]]]:
		while not wanted.is_empty():
			if not await taken(wanted[0]):return false
			var sid := await fitted(wanted,"Axle nut")
			if sid.is_empty():return false
			wanted.erase(sid)
	expect(page_done(AXLE,1),"the nut is locked")
	return page_done(AXLE,1)

## It weighs more than anyone carries.
func stays() -> void:
	var point: Vector3 = game.runtime.node(AXLE).global_position
	await aim("by the axle block, at the finished axle",point,Vector3(point.x,.025,FRONT+.6))
	driver.tap(KEY_E);await frames(4)
	expect(at(AXLE) == "station:"+station and not game.model.hands_occupied(),"it stays on the block: %s '%s' '%s'"%[at(AXLE),shown().replace("\n"," | "),toast()])

func kept(what: String, wound: float) -> void:
	path = "user://axle-build-%d.json"%OS.get_process_id()
	game.save.path = path
	var error: String = game.save.save_now()
	var before: Dictionary = Roundtrip.state(game)
	var loaded: Node = await Roundtrip.boot_isolated(self,path)
	var differences: Array = Roundtrip.differences(before,Roundtrip.state(loaded))
	expect(error.is_empty() and loaded.restored_save and differences.is_empty() and is_equal_approx(loaded.equipment.get_equipment("axle_nut").axles[AXLE].wound,wound),what+" is the same after a load: "+error+" "+"; ".join(differences))
	expect(loaded.equipment.get_equipment("engine_bed").way == 1.0,"and the block is up")
	loaded.get_parent().free()
	preload("res://scripts/workshop_save.gd").delete(path)
	await frames(2)
