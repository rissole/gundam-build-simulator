extends "res://tests/bell_fittings_test.gd"
## Supplied vehicle positions. Aim, input, sight and collision use the
## actual deck at the north working stop. Table index zero faces east.
var table: Node
var platform: Node

func work_at_rim(height := 1.0) -> void:
	build = BELL
	table = game.equipment.get_equipment("bell_table")
	frame = game.equipment.get_equipment("engine_frame")
	centre = table.global_position
	centre.y = .025
	var trolley: Node = game.equipment.get_equipment("parts_trolley")
	trolley.apply(trolley.capture().merged({"at":[6.1,-2.6,-PI/2]},true))
	platform = game.equipment.get_equipment("mobile_platform")
	platform.apply(platform.capture().merged({"position":[centre.x,0,.30],"yaw":PI/2,"height":height},true))
	await frames(5)
	await aim("on the mobile platform",centre+Vector3.UP*1.7,platform.deck.global_position+Vector3.UP*.025)
	expect(platform.rider()==game.player and game.player.is_on_floor(),"Stand on the mobile platform")

func reach(sid: String, tool := false) -> bool:
	var action: String = frame._action(BELL,sid) if tool else sid
	var point: Vector3 = frame._spot(BELL,sid) if tool else game.components.slot_point(BELL,sid)
	var feet: Vector3 = platform.deck.global_position+Vector3.UP*.025
	feet.x += clampf(point.x-centre.x,-.65,.65)
	for along in [.21,.10,.0,-.17]:
		await aim("on the mobile platform",point,feet+Vector3.BACK*along)
		if aimed("equipment" if tool else "component","action" if tool else "sid",action):
			expect(platform.rider()==game.player and game.player.is_on_floor(),"Stand on the mobile deck at "+sid)
			return true
	expect(false,"Reach "+action+" from the platform "+told()+" "+toast())
	return false

func turn_rim() -> bool:
	var before: int = table.index
	var near: Vector3 = table.global_position+Vector3(0,1.740-table.HEIGHT,-.803)
	await aim("at the near rim",near,platform.deck.global_position+Vector3.UP*.025)
	if game.target.get("controller")!=table or not str(game.target.get("action")).begins_with("rim:"):
		expect(false,"Aim at the near rim "+told())
		return false
	await driver.drag(Vector2(155,0))
	await frames(48)
	var turned: bool = table.index==(before+1)%4 and table.offset==0
	expect(turned,"Turn the rim one detent "+str(table.index)+" "+table.blocked_reason+" "+toast())
	return turned
