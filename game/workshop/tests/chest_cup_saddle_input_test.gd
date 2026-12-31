extends "res://tests/chest_frame_crane_input_test.gd"
## Earlier work and pocket stock supplied. Fly from C2 and fasten from the floor.
const JOINT := "chest_turn"
const RoundTrip = preload("res://tests/kit/save_roundtrip.gd")
var task := "socket_saddle"
var fasteners: Array

func run() -> void:
	if not await start("chest_cup"):finish_as("CUP_SADDLE");return
	bind()
	for mounted in ["left_leg","right_leg"]:
		expect(game.model.assemblies[mounted].parent=="pelvis",mounted+" is mounted before the cup flight")
	expect(game.model.assemblies.chest_base.location=="support:chest_lift_bed","the chest is still being built on its lift: "+str(game.model.assemblies.chest_base.location))
	driver=PlayerDriver.new(game)
	expect(stages.close_cup().is_empty(),"closed bowl")
	var pages = game.runtime.definition(JOINT).manual
	for i in range(17,22):Staging.fill(game,JOINT,pages[i].slots)
	fasteners=pages[22].slots.slice(1)
	game.manual_progress.refresh()
	await frames(8)
	expect(game.manual_progress.tracked().get("page")==22,"chapter reaches page 10")
	await flight()
	finish_as("CUP_SADDLE")

func flight() -> void:
	expect(crane.next_trip()==task and crane._ready_error(task).is_empty(),"next flight "+crane.next_trip()+" "+crane._ready_error(task))
	await seen(task)
	game.player.global_position=PlayerDriver.on_pad(crane)
	await frames(5)
	ends_clear([task],JOINT)
	ways_clear([task],JOINT)
	if await ride_route(task,17.0,Vector3.ZERO,0.0,[],[],aloft):
		expect(crane.secured() and crane.attached_count()==0,"released after four")
	expect(game.model.integrity_errors().is_empty(),"sound model")

# Neither trip turns in the straps. A stale turn fraction must not
# reject this save or move the hanging load back to the rack.
func aloft() -> bool:
	var pose: Transform3D=ride.load_pose()
	var saved: Dictionary=game.save.snapshot()
	var state: Dictionary=saved.equipment.service_crane
	expect(crane.validate(state).is_empty(),"airborne crane save")
	state.ride.lift=.37
	var errors: Array=crane.validate(state)
	expect(errors.is_empty(),"airborne save accepts stale travel "+str(errors))
	var path:="user://cup-aloft-%d.json"%OS.get_process_id()
	expect(RoundTrip.Save.new(game,path).write(saved).is_empty(),"write airborne save")
	var twin: Node=await RoundTrip.boot_isolated(self,path)
	var hook: Node=twin.equipment.get_equipment("service_crane")
	expect(twin.restored_save and hook.task==task and hook.ride.phase=="fly" and hook.ride.load_pose().is_equal_approx(pose),"resume free flight in place")
	twin.get_parent().free()
	DirAccess.remove_absolute(path)
	return true

func on_magnets() -> void:
	var refusal: String=ride.request("magnets")
	expect(refusal.begins_with("Fasten") and crane.attached_count()==crane.required_ends,"hold before screws "+refusal)
	var path:="user://cup-flight-%d.json"%OS.get_process_id()
	expect(RoundTrip.Save.new(game,path).write(game.save.snapshot()).is_empty(),"suspended save")
	var twin: Node=await RoundTrip.boot_isolated(self,path)
	var hook: Node=twin.equipment.get_equipment("service_crane")
	expect(hook.attached_count()==hook.required_ends and hook.task==task and not hook.secured(),"still held on reload")
	twin.get_parent().free()
	DirAccess.remove_absolute(path)
	ride.controls_ui.shut()
	for sid in fasteners:
		if not await fasten(sid):return
		if sid!=fasteners.back():
			var expected := "One more screw" if sid==fasteners[-2] else refusal
			expect(ride.request("magnets")==expected and not crane.secured(),"still held after "+sid+" — "+expected)
	expect(crane.secured(),"four screws hold")
	if task=="socket_saddle":
		expect(game.equipment.get_equipment("socket_fork").controls().is_empty(),"no turning under the hook")
	expect(ride.manual_control_entries("ride_release").any(func(entry):return entry.action=="ride:teleport"),"release leads back to the deck")
	expect((await teleport_to_crane()).is_empty() and ride.rider()!=null,"back aboard")
	ride.controls_ui.open()
	await frames(3)

func fasten(sid: String) -> bool:
	var kind: String=game.model.slot_definition(JOINT,sid).accepts
	expect(not game.model.transfer(kind,"bin","pocket").is_empty(),"one "+kind)
	await frames(4)
	var lit: Array=game.manual_placement_guidance.placements().map(func(row):return row.get("sid",""))
	expect(sid in lit,"place glows "+sid+" "+str(lit))
	var point: Vector3=game.components.slot_point(JOINT,sid)
	var center:=Vector3(-.975,.04,6.03)
	var feet: Array=[]
	for i in 16:
		var at:=center+Vector3.BACK.rotated(Vector3.UP,i*TAU/16)*1.08
		if absf(at.x-center.x)>.55 or at.z>center.z:feet.append(at)
	feet.sort_custom(func(a,b):return a.distance_to(point)<b.distance_to(point))
	if task=="socket_crown":
		feet=[Vector3(-2.57,.04,6.03),Vector3(-2.52,.04,5.78),Vector3(-2.52,.04,6.28)]
	for at in feet:
		await driver.stage_aim(sid,point,at)
		if task=="socket_crown":
			if not game.crouched:driver.tap(KEY_C)
			await frames(22)
			driver.look(point)
		await frames(4)
		if game.target.get("sid","")!=sid or not game.automation.access_error().is_empty():continue
		expect(game.ghost.visible,"ghost "+sid)
		driver.click()
		await frames(4)
		if not game.model.assemblies[JOINT].slots[sid].is_empty():return true
	expect(false,"could not fit "+sid+" at "+str(point)+" "+game.hud.target_label.text)
	return false
