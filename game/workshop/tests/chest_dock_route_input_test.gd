extends "res://tests/chest_dock_front_input_test.gd"
## The player starts on the parked deck. Keep the platform's swept collision,
## passenger and pit checks active for the entire drive.
func named() -> String:return "CHEST_DOCK_ROUTE_INPUT"
var platform: Node

func run() -> void:
	started=Time.get_ticks_msec()
	adopt(await boot_workshop(stage()))
	platform=game.equipment.get_equipment("mobile_platform")
	var stages:=preload("res://scripts/build_stages.gd").new(game)
	stages.supply_cables(4)
	Staging.fill(game,BASE,["CH-198-B__001","CH-198-B__002"])
	await frames(6)
	if not await fetch("ch-198-b"):finish(named());return
	await aim("hidden magnet",game.components.slot_point(BASE,"CH-198-B__003"),Vector3(-4.89,.04,10.74))
	var entries: Array=game.manual_control_guidance.asked_entries()
	expect(entries.any(func(e):return e.node==platform.operate_button and e.get("leads",false)),"the hidden place sends the player to Operate")
	await aim("parked deck",platform.operate_button.global_position,platform.global_position+Vector3.UP*.49)
	driver.tap(KEY_E)
	await frames(4)
	expect(platform.drive_controls.is_open,"operate the parked platform")
	# With a 200 mm braking distance at speed, release before the target.
	game.set_process(false)
	for leg in [[KEY_W,2,17.15],[KEY_A,3,PI/2],[KEY_W,0,-4.35],[KEY_D,3,0],[KEY_W,2,9.5],[KEY_SPACE,1,1.78],
			[KEY_C,1,.45],[KEY_S,2,16.05],[KEY_A,3,PI/2],[KEY_W,0,-10.08],[KEY_D,3,0],[KEY_W,2,9.5],[KEY_SPACE,1,1.78]]:
		if not await drive_leg(leg[0],leg[1],leg[2]):break
	game.set_process(true)
	driver.tap(KEY_Q)
	await frames(3)
	finish(named())

func drive_leg(code: Key,axis: int,destination: float) -> bool:
	var turn:=axis==3
	var direction:=1 if code in [KEY_A,KEY_S,KEY_SPACE] else -1
	# Keep steering and height at normal cadence. On the long straights
	# use the rig tests' held travel clock. The platform sweeps every move.
	Engine.time_scale=3 if axis in [0,2] else 1
	driver.key(code)
	for tick in 1100:
		await frames(1)
		if not platform.blocked_reason.is_empty() or not platform.drive_controls.is_open:break
		var value: float=platform.rotation.y if turn else platform.height if axis==1 else platform.position[axis]
		if absf(destination-value)<.65:Engine.time_scale=1
		var stop: float=platform.turn_speed**2/(2*platform.TURN_BRAKING) if turn else platform.speed**2/(2*platform.BRAKING)
		if (destination-value)*direction<=stop+.001:break
	var error: String=platform.blocked_reason
	driver.key(code,false)
	await frames(16)
	Engine.time_scale=1
	var reached: float=platform.rotation.y if turn else platform.height if axis==1 else platform.position[axis]
	var ok: bool=error.is_empty() and platform.drive_controls.is_open and absf(reached-destination)<.035
	expect(ok,"platform to "+str(destination)+" "+str(platform.capture())+" "+error)
	return ok
