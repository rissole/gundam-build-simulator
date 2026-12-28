extends "res://tests/kit/leg_engine_bench.gd"
## Real shelf pickup and placement from the floor. Only pages before the
## section under test are supplied. Both bench stands use the same recipe.
const PUMP = "booster_pump_1"
const SECOND = "booster_pump_2"
const Target = preload("res://scripts/rig_target.gd")
var drive: Node

func begin() -> void:
	started = Time.get_ticks_msec()
	adopt_pump(await boot_workshop("foot"))
	work_on(PUMP)
	await frames(12)

func adopt_pump(workshop: Node) -> void:
	adopt(workshop)
	drive = game.equipment.get_equipment("pump_drive")
	for chapter in game.manual_progress._data.chapters:
		if chapter.id=="booster_pumps":chapter.after=[]

func work_on(id: String) -> void:
	build = id
	station = game.runtime.definition(id).only_station
	bench = bench_of(station)

func hung(id := PUMP) -> bool:
	work_on(id)
	var point: Vector3 = game.storage.aim_point(game.bins["bp-101"])
	await aim("disc on the low deck",point,Vector3(18.275,.025,point.z))
	expect(aimed("assembly","build",id),id+" bare disc in reach: "+told()+" "+shown())
	if not aimed("assembly","build",id):return false
	driver.tap(KEY_E)
	await frames(6)
	expect(at(id)=="held","E lifts the disc: "+at(id))
	return at(id)=="held" and await set_on_bench()

func turned(_title: String) -> bool:
	var tries: int = moved.get("try",0)
	if tries>=7:return false
	moved["try"] = tries+1
	await turn(Vector2(0,PI/2) if tries%2==1 else Vector2(PI/2,0))
	return true

func supply_before(first: int) -> void:
	var result: String = game.automation.suspend_at_station(build,station)
	expect(result.is_empty(),"stage "+build+" "+result)
	for i in first:
		var slots: Array = game.runtime.definition(build).manual[i].slots
		if not slots.is_empty():Stages.new(game)._fill(build,slots)
		else:drive.turn(build,"spin",1.0)
	await frames(5)

func round_trip(resume_page := -1) -> void:
	var filename := "user://pump-%d.json"%OS.get_process_id()
	game.save.path = filename
	var error: String = game.save.save_now()
	var before: Dictionary = drive.capture()
	var loaded: Node = await Roundtrip.boot_isolated(self,filename)
	var after: Dictionary = loaded.equipment.get_equipment("pump_drive").capture()
	expect(error.is_empty() and loaded.restored_save,"reload the pump: "+error)
	for id in [PUMP,SECOND]:
		var a: Dictionary = game.model.assemblies[id]
		var b: Dictionary = loaded.model.assemblies[id]
		expect(a.location==b.location and a.slots==b.slots,id+" same supported pieces after reload")
		expect(before[id].made==after[id].made,id+" same completed moves")
		for key in ["spin","lock"]:
			expect(is_equal_approx(before[id].get(key,0.0),after[id].get(key,0.0)),id+" restores "+key)
	if resume_page>=0:
		game.free()
		adopt_pump(loaded)
		game.manual_progress.pin(build,resume_page)
	else:loaded.get_parent().free()
	preload("res://scripts/workshop_save.gd").delete(filename)
	await frames(3)

func fit_pages(first: int, last: int) -> bool:
	for i in range(first,last+1):
		game.manual_progress.pin(build,i)
		await frames(3)
		var page: Dictionary = game.runtime.definition(build).manual[i]
		print("PUMP ",i," ",page.title)
		for objective in page.objectives:
			if objective.op=="operate":
				if not await prove(objective.command,i):return false
				continue
			var open: Array = objective.slots.duplicate()
			# Present the bearing pocket directly to the player. Rest the
			# assembly level again before the inverted hot end work.
			if i in [4,10] and objective==page.objectives[0]:await turn(Vector2(PI/2,0))
			while not open.is_empty():
				if not await taken(open[0]):return false
				moved["try"] = 0
				var sid := await fitted(open,page.title)
				if sid.is_empty():return false
				open.erase(sid)
				if moved["try"]>0:print("TILT ",sid," ",moved["try"])
				if build==SECOND and sid in drive.pumps[build].spec.groups["BP-102"]:
					await frames(120)
					expect(open.size()==19 and open.all(func(s):return filled(build,s)),"all other nineteen blades enter on one sweep")
					open.clear()
				var groups: Dictionary = drive.pumps[build].spec.groups
				if sid in groups["BP-113"]:
					expect(drive.pumps[build].sensor>0.0,"sensor is turning into its catch")
					await frames(20)
					expect(drive._piece(build,"BP-113").transform.is_equal_approx(game.runtime.local_slot_pose(build,sid,false)),"sensor reaches the seated quarter turn")
				if sid in groups["BP-132"]:
					expect(drive._piece(build,"BP-132").basis.y.length()>1.3,"seal spring stands above the carbon ring")
				if sid in groups["BP-116"]:
					await frames(20)
					expect(is_equal_approx(drive._piece(build,"BP-132").basis.y.length(),1.0),"cover seats the seal spring")
				if sid in groups["BP-122"]:
					var before: float = drive._piece(build,"BP-101").position.y
					await frames(20)
					expect(before<-.003 and is_zero_approx(drive._piece(build,"BP-101").position.y),"tightening the locknut lifts the rotor")
				if sid in groups["R-62"]:
					var ring: MeshInstance3D = drive._mesh(build,sid)
					expect(ring.mesh==game.source[sid+"__insertion"].mesh,"narrow spring ring enters the bore")
					await frames(24)
					expect(ring.mesh==game.source[sid].mesh,"spring ring releases inside the groove")
		expect(page_done(build,i),"page complete "+page.title)
	return true

func guide_at(command: String, ready: bool) -> bool:
	var color: Color = drive.ghost.material.get_shader_parameter("glow_color")
	return drive.ghost.is_visible_in_tree() and game.manual_control_guidance.objective.get("command","")==command and game.manual_progress.tracked().owner==build and color.is_equal_approx(Target.GHOST_READY_COLOR if ready else Target.GHOST_COLOR)

func prove(command: String, page: int) -> bool:
	var key: String = {"spin":"OR-218","lock":"H-06016@elbow","invert":"BP-127"}[command]
	var tag: String = drive.pumps[build].spec.groups[key][0]
	var reason: String = drive.placement_error(build,tag)
	expect(not reason.is_empty() and not game.equipment.answer_controls(reason).is_empty(),"guard the unfinished "+command)
	if command=="invert":return await turned_over()
	if not await taken(tag):return false
	var point: Vector3 = game.components.slot_point(build,tag)
	await aim("blocked fitting",point,Vector3(point.x,.025,float(bench.z1)+.6))
	expect(target().get("sid","")==tag and shown().contains(reason),"refuse "+tag+" early: "+told()+" "+shown())
	click()
	await frames(2)
	expect(not filled(build,tag),"refused "+tag+" stays in hand")
	if not await stroke(command,true):return false
	if command=="spin":
		var bad: Dictionary = drive.capture()
		bad[build].made.spin = true
		expect(not drive.validate(bad).is_empty(),"reject an unfinished spin marked complete")
		await round_trip(page)
	return await stroke(command,false)

## The hot end up: from how it was hung, turned by hand until it catches.
func turned_over() -> bool:
	var state: Dictionary = drive.pumps[build]
	await pose_to(station,Basis.IDENTITY)
	await aim("workbench, at the pump",middle(build),front(station,0.0))
	await turning.look_at_work(station)
	await frames(4)
	var cue: Node = game.manual_cue_marker
	expect(guide_at("invert",false) and cue.arc.visible and not cue.marker.visible and not cue.edge_arrow.visible,"the pump's next place shows, and the arc alone the way there")
	await turning.held(Vector2(0,60))
	expect(not state.made.has("invert"),"part way it is not turned over")
	await turning.held(Vector2(0,(PI-.2)/work.SPEED-60))
	expect(state.made.has("invert") and (work.stands[station].pose*Vector3.DOWN).angle_to(Vector3.UP)<.001,"near enough it catches with the turbine straight up")
	await frames(4)
	expect(not game.manual_cue_marker.arc.visible,"and the arc is gone")
	await turning.held(Vector2(50,80))
	expect((work.stands[station].pose*Vector3.DOWN).angle_to(Vector3.UP)<.001,"caught, it only spins")
	return state.made.has("invert")

func stroke(command: String, partial: bool) -> bool:
	var state: Dictionary = drive.pumps[build]
	var action: String = command+":"+build
	expect(guide_at(command,false),command+" shows the next stop")
	var selected := false
	for x in [0.0,-.35,.35,-.7,.7]:
		var entries: Array = drive._entries(build,command)
		if entries.is_empty():break
		await aim("workbench",entries[0].point,front(station,x))
		driver.look(drive._entries(build,command)[0].point)
		await frames(2)
		if aimed("equipment","action",action):selected=true;break
	expect(selected and game.player.is_on_floor(),command+" from the floor: "+told()+" "+shown())
	if not selected:return false
	driver.click()
	await frames(1)
	for tick in (4 if partial else 72):
		var event := InputEventMouseMotion.new()
		if state[command]==1.0:break
		var frame: Transform3D = game.runtime.node(build).global_transform
		var near: Vector3 = (game.camera.global_position-frame.origin).slide(frame.basis.y)
		if command=="lock":near = frame.basis*Basis(Vector3.UP,(state.lock-1.0)*PI/2)*Vector3.FORWARD
		var tangent := frame.basis.y.cross(near.normalized())
		var view: Basis = game.camera.global_basis
		event.relative = (Vector2.RIGHT if absf(tangent.dot(view.z))>.9 else Vector2(tangent.dot(view.x),-tangent.dot(view.y)).normalized())*20
		game.automation.send(event)
		await frames(1)
	expect(guide_at(command,not partial),command+" green only at the stop")
	expect(not state.made.has(command),command+" waits for release")
	if command=="spin":
		expect(state.flash>0.0,"sensor flashes as the rotor turns")
		if partial:
			var turbine: MeshInstance3D = drive._piece(build,"BP-101")
			var impeller: MeshInstance3D = drive._piece(build,"BP-117")
			var check := Basis(Vector3.UP,TAU*state.spin)
			for mesh in [turbine,impeller]:
				var rest: Transform3D = game.runtime.local_slot_pose(build,mesh.get_meta("slot_id"),false)
				expect(mesh.basis.is_equal_approx(check*rest.basis),"turn the turbine and impeller as one")
	driver.click(MOUSE_BUTTON_LEFT,false,false)
	await frames(3)
	expect(state.made.has(command)!=partial,command+" proof on release at the stop")
	return state.made.has(command)!=partial
