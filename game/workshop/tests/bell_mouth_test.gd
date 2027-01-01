extends "res://tests/kit/bell_platform.gd"
## Board with the upright seal. Drive the final wedge from the bore,
## check its measured travel and verify retention on reload.
const SEAL := "BP-266__001"
const LOWER := "BP-267__001"
const WEDGE := "BP-268__001"

func run() -> void:
	started = Time.get_ticks_msec()
	adopt(await boot_workshop("booster_bell_mouth"))
	await cart_on_path()
	await work_at_rim(.45)
	if await seal() and await land(Stages.new(game),"bell_lower_1"):
		await drive_wedge()
	finish("BELL_MOUTH")

func seal() -> bool:
	if not await taken(SEAL):return false
	await aim("at Operate with the seal",platform.operate_button.global_position,platform.deck.global_position+Vector3.UP*.025)
	expect(game.target.get("controller")==platform,"Reach Operate with the seal "+told())
	driver.tap(KEY_E)
	await frames(3)
	driver.key(KEY_SPACE)
	for tick in 80:
		if platform.height>=.80:break
		await frames(1)
	driver.key(KEY_SPACE,false)
	await frames(2)
	var rose: bool = platform.height>=.80 and platform.rider()==game.player and game.model.held_item()==SEAL
	expect(rose,"The mobile deck raises the player and BP-266 "+platform.blocked_reason+" "+toast())
	driver.tap(KEY_Q)
	await frames(3)
	driver.look_angles(PI,deg_to_rad(48))
	await frames(12)
	if not rose or not await reach(SEAL):return false
	click()
	await frames(3)
	expect(filled(BELL,SEAL) and table.fit.active==SEAL and not table.receiving_error(LOWER).is_empty(),"The seal must settle before landing "+toast())
	await frames(36)
	expect(table.receiving_error(LOWER).is_empty(),"The ring can land on the seal")
	platform.apply(platform.capture().merged({"height":.45},true))
	game.player.global_position = Vector3(5.35,.025,3.4)
	await frames(5)
	return filled(BELL,SEAL)

func drive_wedge() -> void:
	var others: Array = frame.engines[BELL].moves.wedges.pieces.duplicate()
	others.erase(WEDGE)
	var stages := Stages.new(game)
	stages._fill(BELL,others)
	await work_at_rim()
	if not await turn_rim() or not await fit_one(WEDGE):return
	var uid: String = game.model.assemblies[BELL].slots[WEDGE]
	expect(not table.reacquire_error(LOWER).is_empty(),"The first wedge holds the ring")
	await brake_rim()
	if not await reach(WEDGE,true):return
	tool_cue(WEDGE,game.manual_progress.tracked().page,"wedges")
	for strike in frame.TAPS:
		if strike>0 and not await reach(WEDGE,true):return
		driver.tap(KEY_E)
		await frames(16)
		expect(not table.action_error("turn:0").is_empty(),"Leave the table still under the mallet")
		await frames(23)
		expect(is_equal_approx(frame.engines[BELL].drawn[WEDGE],float(strike+1)/frame.TAPS),"One strike drives a third of the wedge")
	expect(frame.manual_proves({"owner":BELL,"turned":"wedges"}),"The last wedge reaches its tongue")
	await frames(60)
	game.save.path = path
	var error: String = game.save.save_now()
	var loaded: Node = await Roundtrip.boot_isolated(self,path)
	expect(error.is_empty() and loaded.restored_save and loaded.model.assemblies[BELL].slots[WEDGE]==uid and
		loaded.model.assemblies[BELL].slots[LOWER]==LOWER and loaded.equipment.get_equipment("bell_table").index==1 and
		loaded.equipment.get_equipment("engine_frame").manual_proves({"owner":BELL,"turned":"wedges"}),
		"Ring, wedge, detent and driven state reload together "+error)
	loaded.get_parent().free()
	preload("res://scripts/workshop_save.gd").delete(path)

## The shared held-control refusal names the cart blocking the western
## approach to the actual north working stop.
func cart_on_path() -> void:
	var trolley: Node = game.equipment.get_equipment("parts_trolley")
	var lift: Node = game.equipment.get_equipment("mobile_platform")
	lift.apply(lift.capture().merged({"position":[11.2,0,.30],"yaw":PI/2,"height":.45},true))
	await frames(3)
	await aim("at Operate on the approach to the bell",lift.operate_button.global_position,lift.deck.global_position+Vector3.UP*.025)
	driver.tap(KEY_E)
	await frames(3)
	expect(lift.drive_controls.is_open and lift.blocked_reason.is_empty(),"No refusal before driving")
	driver.key(KEY_W)
	for tick in 90:
		if not lift.blocked_reason.is_empty():break
		await frames(1)
	var reason := "Move the parts trolley"
	expect(lift.blocked_reason==reason and lift.drive_controls.hint.text.begins_with(reason) and trolley.position==trolley.HOME,
		"The platform stops for the trolley and names it "+lift.blocked_reason)
	var stood: Vector3 = lift.global_position
	trolley.apply(trolley.capture().merged({"at":[6.1,-2.6,-PI/2]},true))
	await frames(30)
	expect(lift.global_position.x<stood.x-.15 and lift.blocked_reason.is_empty(),"Drive on once the parts trolley is clear")
	driver.key(KEY_W,false)
	driver.tap(KEY_Q)
	await frames(3)

## Let go short of the detent and interrupt the return with a physical
## stop at the roller. Neither state may accept a queued blow.
func brake_rim() -> void:
	var near: Vector3 = table.global_position+Vector3(0,1.740-table.HEIGHT,-.803)
	await aim("at the near rim",near,platform.deck.global_position+Vector3.UP*.025)
	await driver.drag(Vector2(-41,0))
	var tap: String = frame._action(BELL,WEDGE)
	expect(not table.pulling and table.moving and frame.request(tap)==table.Refusal.MOVING and not frame.striking(BELL),
		"Wait for the released rim to settle before swinging")
	var stop := StaticBody3D.new()
	var solid := CollisionShape3D.new()
	var pin := SphereShape3D.new()
	pin.radius = .007
	solid.shape = pin
	stop.add_child(solid)
	game.add_child(stop)
	stop.global_position = game.slot_pose(BELL,"BP-254__001").origin
	await frames(3)
	expect(table.blocked_reason==table.Refusal.IN_THE_WAY and frame.request(tap)==table.Refusal.MOVING and not frame.striking(BELL),
		"The blocked rim cannot take a strike "+table.blocked_reason)
	stop.free()
	await frames(20)
	expect(not table.moving and table.index==1 and frame.action_error(tap).is_empty(),"Release the wedge grip at the detent")
