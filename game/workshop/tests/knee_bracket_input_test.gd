extends "res://tests/rear_up_ride_test.gd"
## The knee cylinders' upper brackets on the live game, in the manual's order: the leg front
## up in its clamps, each bracket carried in under the upper-leg beam and bolted on from the
## floor, washer before bolt, every bolt in plain sight. The lower ones go on in the engine
## cradle's walkway rides (rear_up_ride_test).

func run() -> void:
	await brackets()
	finish_as("KNEE_BRACKET_INPUT")

func brackets() -> void:
	if not await start("left_leg_build"):return
	bind();driver=PlayerDriver.new(game)
	if not dock(carrier) or not await supplied(["shin","fork","spar"]):return
	expect(asks("outer_upper_bracket")=="fit" and crane.next_route()==CRADLE,"the brackets come first, and nothing on the leg rig: "+asks("outer_upper_bracket"))
	for side in [["outer","lg-345-a"],["inner","lg-345-b"]]:
		var bracket: String=side[0]+"_upper_bracket"
		var under: Vector3=game.components.slot_point(LEG,bracket)
		driver.stage_pose("under the beam",Vector3(under.x+(-1.0 if side[0]=="outer" else 1.0),.1,under.z));await frames(4)
		scene=await looked(NEAR)
		driver.stage_pose("under the beam",Vector3(under.x+(-1.0 if side[0]=="outer" else 1.0),.1,under.z));await frames(4)
		game.components.collect(side[1]);await frames(4)
		if not await walked_fit(bracket,10,30) or not await bracket_bolts(bracket):return
	expect(asks("outer_upper_bracket")=="done","sixteen bolts and washers and both brackets, from the floor")
	if not await undo("inner_upper_bracket/bolt_4") or not await walked_fit("inner_upper_bracket/bolt_4"):return

## Left for the player: the upper brackets too.
func on_calf(sid: String) -> bool:return super.on_calf(sid) or sid.contains("_upper_bracket")
