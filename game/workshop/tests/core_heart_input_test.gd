extends "res://tests/core_door_input_test.gd"
## Supply the first seventeen bench pages, then operate every control through
## desktop input, including a reload during the starter stroke and each push.
const HEART := "core_heart"
const STARTER := "PC-435__001"
const PUSH := [Vector3(3.95,.04,15.6),Vector3(3.65,.04,15.6)]
const REAR := [Vector3(3.65,.04,15.25),Vector3(3.45,.04,15.45)]

func run() -> void:
	started = Time.get_ticks_msec()
	adopt(await boot_workshop("core_heart"))
	saddles = game.equipment.get_equipment("core_saddles")
	controls = game.equipment.get_equipment("core_controls")
	var error := Stages.new(game).finish_heart(17)
	expect(error.is_empty(),"the heart awaits its cartridge "+error)
	if error.is_empty():await first_light()
	finish("CORE_HEART_INPUT")

func floors(point: Vector3) -> Array:
	if at(HEART).begins_with("station:"):
		return [-1.5,-1.2,-.9,-.6,-.3,0,.3,.6,.9,1.2,1.5].map(func(x):return front(at(HEART).trim_prefix("station:"),x))
	return super.floors(point)

func first_light() -> void:
	await frames(8)
	expect(controls.glow==0 and controls.lamps[0].light_energy==0,"the lamp is dark before the cartridge")
	await put(HEART,STARTER)
	if not filled(HEART,STARTER):return
	var bench := floors(middle(HEART))
	if not await take_control("start",bench):return
	expect(target().get("verb")=="Push the cartridge","push before the turn")
	await move_hand(Vector2(0,-80))
	await release_hand()
	await saved("starter pushed in")
	expect(controls.glow==0 and controls.partial.get(controls.START)==.5,"the quarter turn is still to come")
	if not await take_control("start",bench):return
	expect(target().get("verb")=="Turn the cartridge","turn after the saved push")
	await move_hand(Vector2(70,0))
	await release_hand()
	await frames(40)
	expect(controls.glow==1 and controls.lamps.all(func(lamp):return lamp.light_energy>0 and lamp.get_parent()==game.bodies[HEART]),"only the turn lights the drum")
	stand=Vector3.ZERO
	await carry_to_rig("heart")
	if not filled(SHELL,"heart"):return
	await push_home()

func push_home() -> void:
	expect(controls.action_error(controls.CLOSED)=="Push the heart home","the door waits")
	for i in 3:
		if not await take_control("lean",PUSH):return
		var feet: Vector3=game.player.global_position
		driver.key(KEY_W)
		await frames(7)
		expect(controls.lean.gap<controls.lean.REST[i] and feet.distance_to(game.player.global_position)<.04,"Lean advances the heart alone")
		driver.key(KEY_W,false)
		await release_hand()
		await saved("partway to coil "+str(i+1))
		expect(controls.lean.gap==controls.lean.REST[i],"the last magnet holds after reload")
		if not await take_control("lean",PUSH):return
		driver.key(KEY_W)
		await frames(18)
		driver.key(KEY_W,false)
		await release_hand()
		await frames(21)
		expect(controls.lean.index==i+1 and controls.lean.gap==controls.lean.REST[i+1],"the magnet finishes pull "+str(i+1))
	await close_door()

func close_door() -> void:
	expect(controls.action_error(controls.LOCKED)=="Shut the door","the lever waits for the door")
	if not await take_control("shove",REAR):return
	await move_hand(Vector2(85,0))
	await frames(15)
	await release_hand()
	await frames(6)
	await saved("coasting door")
	expect(controls.door.angle>0 and controls.door.angle<100 and controls.door.speed==0,"the loaded door stops partway")
	if not await take_control("shove",REAR):return
	await move_hand(Vector2(230,0))
	await frames(156)
	await release_hand()
	expect(controls.door.angle==0,"the door shuts")
	if not await take_control("lock",REAR):return
	await move_hand(Vector2(230,0))
	await frames(128)
	await release_hand()
	await saved("locked door")
	expect(controls.lever.home and controls.made.has(controls.LOCKED) and controls.lean.index==3 and controls.glow==1,"heart home and glowing behind eight locked bolts")
	expect(Stages.new(game).stage_errors("core_close").is_empty(),"the panel can now follow")
