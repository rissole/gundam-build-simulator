extends "res://tests/chest_second_wall_hoist_input_test.gd"
## The neck's west side plate pushed up from another side than the one it goes in from, by real input: the arrow stands on the
## floor where the pusher comes round to, and whatever the place asks for brings it on. The rest is supplied.

func named() -> String:return "CHEST_WALL_ASIDE_HOIST_INPUT"

func pushed(sid: String, _last: bool) -> bool:
	uid=hoist._copies()[game.model.slot_definition(BASE,sid).accepts][0];await fetch()
	if hoist.load_uid!=uid:return false
	var home: Transform3D=hoist._home_in(BASE,sid,uid);var hung: float=hoist._yaw_from
	for side in [["west",90.0],["south",0.0],["west-south-west",60.0],["south-south-west",30.0]]:
		await from(home,side[1],1.9);var led: Array=[]
		await push(KEY_W,func():led.append(game.manual_cue_marker.pointed);return led.size()>40,60)
		var spot: Vector3=led.back();var way: Vector3=(spot-home.origin)*Vector3(1,0,1)
		expect(spot.y<.1 and way.normalized().distance_to(way_in(sid))<.02 and game.equipment.get_equipment("work_stands").stands_free(spot),"pushed from the %s, the arrow stands on the floor to the south-west: %s"%[side[0],spot-home.origin])
	await from(home,45.0,1.9);var ahead: Array=[]
	await push(KEY_W,func():ahead.append(game.manual_cue_marker.pointed);return ahead.size()>40,60)
	expect(ahead.back().y>.5,"from there it is on the place again: %s"%(ahead.back()-home.origin))
	for degrees in [52.0,38.0]:
		hoist._yaw_from=hung;await from(home,degrees,1.7)
		var asked_for: Array=await followed(sid)
		expect(hoist.lets_in(BASE,sid),"%d degrees round from the south it goes in as the place asks: %s"%[int(degrees),asked_for])
	return true

## The hoist on that side of the place, in degrees round from the south to the west, `far` out.
func from(home: Transform3D, degrees: float, far: float) -> void:
	var out:=Vector3.BACK.rotated(Vector3.UP,-deg_to_rad(degrees))
	await stood(home.origin+out*far,out,home.origin.y+hoist._reach(uid)+.12)

## Does what the place says until the plate is on its line, or it says the same again to no end.
func followed(sid: String) -> Array:
	var done: Array=[]
	while done.size()<9 and not hoist.lets_in(BASE,sid):
		var words: String=hoist.away_error(BASE,sid);done.append(words)
		if words.begins_with("Turn"):
			await aim("turn:",eyes,beside());await driver.tap(KEY_E);await ticks(150)
		elif words.begins_with("Lower"):await let_down(func():return hoist.away_error(BASE,sid)!=words or hoist.lets_in(BASE,sid))
		elif words.begins_with("Raise"):await pump(func():return hoist.away_error(BASE,sid)!=words or hoist.lets_in(BASE,sid),6)
		else:
			said.clear();await push(KEY_W,func():return hoist.away_error(BASE,sid)!=words or hoist.lets_in(BASE,sid),240)
			if not said.is_empty():done.append(str(said));break
	return done
