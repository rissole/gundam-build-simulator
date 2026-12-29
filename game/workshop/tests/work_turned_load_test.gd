extends "res://tests/kit/core_bench_input.gd"
## Work saved turned hangs there as it was after a load, and no machine's catch goes off
## with it: a wound coil askew, and beside their catches a calf engine, a pump and a chamber
## ring; the second pump and ring stand caught. Then a coil's strip pulls it straight.
const PATH = "user://work-turned-load.json"
const Save = preload("res://scripts/workshop_save.gd")
const COIL = "core_coil_2"
const NEW = "core_coil_1"
## Off a catch's own pose by less than the catch takes.
const NEAR = Basis(Vector3(.6,0,.8),.2)

func _initialize() -> void:call_deferred("run")

func run() -> void:
	started = Time.get_ticks_msec()
	adopt(await boot_workshop("foot"))
	var poses := {"prep3":Basis(Vector3(1,2,.5).normalized(),1.1)}
	await supply(COIL,"prep3",game.runtime.definition(COIL).manual.size())
	work.set_pose("prep3",poses.prep3)
	var engine: Node = game.equipment.get_equipment("engine_crank")
	var pump: Node = game.equipment.get_equipment("pump_drive")
	var latch: Node = game.equipment.get_equipment("ring_catch")
	for entry in [["leg_engine_1",engine.UPRIGHT],["booster_pump_1",Basis(Vector3.RIGHT,PI)],["booster_ring_1",Basis.IDENTITY],["booster_pump_2",Basis(Vector3.RIGHT,PI)],["booster_ring_2",Basis.IDENTITY]]:
		var id: String = entry[0]
		var at_catch: bool = id.ends_with("1")
		var station: String = game.runtime.definition(id).only_station
		var slots: Dictionary = game.runtime.definition(id).slots
		var without: Array = pump.pumps[id].spec.groups["BP-127"] if pump.pumps.has(id) else [latch.rings[id].wedge] if latch.rings.has(id) else []
		var error: String = game.automation.suspend_at_station(id,station)
		Staging.fill(game,id,slots.keys().filter(func(sid):return sid not in without))
		if at_catch:
			# As the last part went on: nothing has turned it since.
			work.stands[station].pose = NEAR*entry[1]
			work.stands[station].hand = work.stands[station].pose
			work._place(station)
			if engine.engines.has(id):engine.engines[id].made.erase("index")
			if pump.pumps.has(id):pump.pumps[id].made.erase("invert")
			if latch.rings.has(id):latch.rings[id].made = {"pull":true}
		else:
			if latch.rings.has(id):latch.rings[id].made = {"pull":true}
			work.set_pose(station,entry[1])
		await frames(4)
		poses[station] = work.stands[station].pose
		expect(error.is_empty() and work.work_on(station) == id,"setup: "+id+" on "+station+" "+error)
	var machines := {"engine_crank":engine.capture(),"pump_drive":pump.capture(),"ring_catch":latch.capture(),"work_stands":work.capture(),"coil_winder":winder.capture()}
	var caught := [engine.engines.leg_engine_1.made.has("index"),pump.pumps.booster_pump_1.made.has("invert"),latch.rings.booster_ring_1.made.has("level"),pump.pumps.booster_pump_2.made.has("invert"),latch.rings.booster_ring_2.made.has("level")]
	expect(caught == [false,false,false,true,true],"setup: three beside their catches, two in them: "+str(caught))
	game.save.path = PATH
	var saved: String = game.save.save_now()
	game.free()
	await frames(2)
	Save.notice = ""
	adopt(await boot_workshop("",8,{"save_path":PATH}))
	Save.delete(PATH)
	expect(saved.is_empty() and game.restored_save,"the save loads "+saved)
	for moment in ["as it loads","half a second on"]:
		for station in poses:
			var off: float = (work.stands[station].pose as Basis).get_rotation_quaternion().angle_to(poses[station].get_rotation_quaternion())
			expect(off < .001,"%s: %s stands as it was saved: %.4f off"%[moment,station,off])
		for id in machines:
			var now := JSON.stringify(game.equipment.get_equipment(id).capture())
			expect(now == JSON.stringify(machines[id]),moment+": "+id+" is as it was saved: "+now.left(400)+" / "+JSON.stringify(machines[id]).left(400))
		await frames(30)
	await strip_pulls_straight()
	finish("WORK_TURNED_LOAD")

## The strip clicked onto a coil that lies askew, up to a quarter turn: it comes straight in
## .4 s and not at once, and with R held not by itself.
func strip_pulls_straight() -> void:
	await supply(NEW,"prep",2)
	var strip: String = page_slots(NEW,2)[0]
	if not await fetch(game.model.slot_definition(NEW,strip).accepts):return
	var askew := 0.0
	for tip in [PI/2,-PI/2,PI/3,-PI/3]:
		for spin in 8:
			work.set_pose("prep",Basis(Vector3.BACK,tip)*FRONT_UP*Basis(Vector3.UP,spin*PI/4))
			await aim("at the front of the bench, at the strip's place",game.components.slot_point(NEW,strip),front("prep"))
			if target().get("sid","") == strip and game.automation.access_error().is_empty():
				askew = absf(tip)
				break
		if askew > 0.0:break
	expect(askew > 0.0,"setup: the strip's place is in sight on a coil lying askew: "+shown())
	if askew == 0.0:return
	click()
	var last := pose()
	var most := 0.0
	var ticks := 0
	expect(filled(NEW,strip),"the click fits it "+toast())
	while winder._straight(pose()).get_angle() > .001 and ticks < 60:
		await frames(1)
		ticks += 1
		most = maxf(most,off(last,pose()))
		last = pose()
	expect(ticks >= 20 and ticks <= 28 and most < askew*.08,"the strip pulls it %d degrees straight in %d ticks, %.1f in one at most"%[roundi(rad_to_deg(askew)),ticks,rad_to_deg(most)])
	# Mid-way the player takes it: it waits for the hand, and comes straight once let go.
	work.stands.prep.pose = Basis(Vector3.BACK,.6)*pose()
	work.stands.prep.hand = pose()
	await frames(8)
	expect(await turning.look_at_work("prep"),"setup: the coil is aimed at")
	work.stands.prep.pose = Basis(Vector3.BACK,.6)*pose()
	work.stands.prep.hand = pose()
	driver.key(KEY_R)
	await frames(2)
	last = pose()
	await frames(20)
	expect(game.desktop_input.turning() == "prep" and pose().is_equal_approx(last) and winder._straight(last).get_angle() > .3,"with R held it stands still, %.2f askew"%winder._straight(last).get_angle())
	driver.key(KEY_R,false)
	await frames(40)
	expect(winder._straight(pose()).get_angle() < .001,"and comes straight once R is let go")

func pose() -> Basis:return work.stands.prep.pose
func off(a: Basis, b: Basis) -> float:return a.get_rotation_quaternion().angle_to(b.get_rotation_quaternion())