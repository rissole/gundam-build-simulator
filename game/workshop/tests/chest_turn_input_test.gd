extends "res://tests/chest_base_trolley_input_test.gd"
## A single shoulder page range from the real stand. The cases supply
## preceding pages and machine moves covered in their own cases.
const ID := "chest_turn"
const MOTOR := "chest_hub_motor"
const Stages = preload("res://scripts/build_stages.gd")
const CENTER := Vector3(-.975,0,6.03)
var drive: Node

func run() -> void:await build_range(0,1)

func build_range(first: int, last: int) -> void:
	started = Time.get_ticks_msec()
	adopt(await boot_workshop("chest_turn"))
	trolley = game.equipment.get_equipment("parts_trolley")
	drive = game.equipment.get_equipment("socket_fork")
	await frames(6)
	var pages: Array = game.runtime.definition(ID).manual
	var okay := true
	for n in range(last+1):
		game.manual_progress.pin(ID,n)
		var page: Dictionary = pages[n]
		for row in page.objectives:
			if n<first:
				if row.op=="operate":drive.work(ID,row.command)
				elif row.op=="seat":expect(Stages.new(game)._mount_cylinder(MOTOR,ID,"motor").is_empty(),"setup motor")
				else:Staging.fill(game,ID,row.slots)
			elif row.op=="operate":await control(row.command)
			elif row.op=="seat":await motor()
			else:
				for sid in row.slots:
					var mover: Node = game.components.mover(ID,sid)
					if mover==trolley:await web(sid)
					elif mover!=null:Staging.fill(game,ID,[sid])
					else:await put(ID,sid)
					if not filled(ID,sid):
						okay=false
						break
			if not okay:break
		await frames(3)
		expect(page_done(ID,n),"complete "+page.title)
		if not okay or not page_done(ID,n):break
	finish("CHEST_TURN_INPUT")

func floors(point: Vector3) -> Array:
	var result := []
	for side in [-1,1]:
		for z in [-1.38,-1.15,-.98,-.84,-.69,-.5,-.39,-.32,-.24,-.16]:
			result.append(CENTER+Vector3(.96*side,.04,z))
			result.append(CENTER+Vector3(1.19*side,.04,z))
	for i in 12:
		var feet := CENTER+Vector3.BACK.rotated(Vector3.UP,i*TAU/12)*1.07+Vector3.UP*.04
		if absf(feet.x-CENTER.x)>.5 or feet.z>CENTER.z:result.append(feet)
	result.sort_custom(func(a,b):return point.distance_squared_to(a)<point.distance_squared_to(b))
	return result

func web(sid: String) -> void:
	var bin: Node3D = game.bins["ch-803"]
	var out: Vector3 = bin.global_basis.z
	await roll_to(bin.global_position*Vector3(1,0,1)+out*1.03,atan2(-out.z,out.x)+PI/2)
	var seen := await aim_from_floor("Web",func():return game.targeting._bin_point(bin),func():return target().get("action","")=="load:ch-803" and key_line().contains("Slide on"),shelf_floors(bin))
	expect(seen,"trolley at web "+shown())
	if not seen:return
	driver.tap(KEY_E)
	await frames(100)
	expect(trolley.kinds().get("ch-803",0)==1,"web on trolley "+toast())
	await roll_to(CENTER+Vector3.BACK*1.13,0)
	stand = Vector3.ZERO
	var lit := await cue()
	expect(lit.place.any(func(row):return row.sid==sid),"stand lit")
	seen = await aim_from_floor("Fork",func():return game.components.slot_point(ID,sid),func():return target().get("sid","")==sid and game.automation.access_error().is_empty())
	expect(seen,"fork reachable "+shown())
	if not seen:return
	click()
	await frames(100)
	expect(filled(ID,sid),"web on stand "+toast())
	await roll_to(CENTER+Vector3.BACK*2.4,0)

func motor() -> void:
	var point: Vector3 = game.runtime.node(MOTOR).global_position
	await aim("Motor",point,Vector3(point.x,.04,point.z+1.1))
	driver.tap(KEY_E)
	await frames(6)
	expect(game.held_build()==MOTOR,"take the motor "+shown())
	stand=Vector3.ZERO
	var seen := await aim_from_floor("Hub",func():return game.components.slot_point(ID,"motor"),func():return target().get("type")=="mount" and game.automation.access_error().is_empty())
	expect(seen,"motor fits "+shown())
	if seen:
		await caught_up(game.bodies[MOTOR])
		click()
		await frames(5)
		expect(filled(ID,"motor"),"motor seated "+toast())

func control(command: String) -> void:
	stand=Vector3.ZERO
	var active: Array = drive.controls()
	expect(not active.is_empty() and active[0].action==command,"offered "+command)
	if active.is_empty():return
	var feet := floors(active[0].point)
	if command=="secure" or command in drive.WHEEL:
		var was: Dictionary = drive.capture()
		driver.stage_pose("in the sweep",CENTER+Vector3(.79 if command=="secure" else .54,.05,-.79))
		await frames(3)
		expect(drive.action_error(command)=="Path blocked","stand brakes at the player")
		drive.drag(command,Vector2(200,0))
		expect(drive.capture()==was,"no travel into the player")
		feet.push_front(CENTER+Vector3(0,.05,-2.35))
	var seen := await aim_from_floor(command,func():return active[0].point,func():return target().get("action")==command and game.automation.access_error().is_empty(),feet)
	expect(seen,command+" reachable "+shown())
	if not seen:return
	expect(game.manual_control_guidance.objective.get("command")==command,"lit "+command)
	driver.click()
	await frames(1)
	if command in drive.WHEEL or command=="swing":
		for i in 24:
			var wiggle := InputEventMouseMotion.new()
			wiggle.relative = Vector2.RIGHT*(24 if i%2==0 else -24)
			game.automation.send(wiggle)
			await frames(1)
		expect(is_zero_approx(drive.stroke) and not drive._done(command),"wiggle cannot finish "+command)
		driver.click(MOUSE_BUTTON_LEFT,false,false)
		await frames(2)
		expect(not drive.pressing,"button returns on release")
		driver.click()
		await frames(1)
	for n in 28:
		var event := InputEventMouseMotion.new()
		event.relative = Vector2.RIGHT.rotated(n*TAU/8)*24
		if command in ["stops","swing"]:event.relative = Vector2.RIGHT*(24 if n<5 else -24)
		game.automation.send(event)
		await frames(1)
		if n==3 and command in ["teeth_up","feed","swing","secure","hub_up","mouth_up"]:await saves(command+" in motion")
		if drive._done(command):break
	driver.click(MOUSE_BUTTON_LEFT,false,false)
	await frames(4)
	expect(drive._done(command),"drag "+command+" "+str(drive.capture())+" "+toast())
