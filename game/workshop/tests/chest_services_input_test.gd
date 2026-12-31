extends "res://tests/backpack_struts_input_test.gd"
## "Two service plugs" finished by a player on the outer front ropes, which no floor
## reaches (playtest 2026-12-25: the rebuilt hip had closed over both plugs, and no
## place in the workshop could see them): from the "Chest delivery" stage, both plugs
## taken from their drawer, each side's rope clipped into, lowered, the plug aimed at
## and fitted by keys and clicks, then the manual opens the next page. Supplied: the
## crane trips and the waist bolts.
const HIP="pelvis"
const PAGE="Two service plugs"
const KIND="ch-service"

func run() -> void:
	if await start("chest") and await bolted():await services()
	finish_as("CHEST_SERVICES_INPUT")

## The chest bolted to the waist and the crane home, as the page before leaves it.
func bolted() -> bool:
	bind();driver=PlayerDriver.new(game);rope=game.equipment.get_equipment("rope_access")
	stages.supply_chest_height(game.equipment.get_equipment("chest_lift"),"up")
	var error: String=stages._transfer("chest")
	if error.is_empty():error=stages.gantry_front("upper",false)
	if error.is_empty():
		stages._fill(HIP,game.runtime.definition(HIP).milestones.chest_secured.filter(func(sid):return sid!="chest"))
		error=stages._park()
	await frames(4)
	expect(error.is_empty() and open_page()==PAGE,"supplied: the chest bolted to the waist; the manual asks for its services: "+error+open_page())
	return error.is_empty()

func open_page() -> String:return str(game.manual_progress.tracked().get("title",""))

func services() -> void:
	var bin: Node3D=game.bins[KIND]
	var point: Vector3=game.storage.aim_point(bin)
	await driver.stage_aim("at the drawer of the plugs",point,Vector3(point.x,.02,point.z)+bin.global_basis.z)
	expect(game.manual_placement_guidance.sources.any(func(found):return found.get("bin","")==KIND),"their drawer glows")
	for n in 2:driver.tap(KEY_E);await frames(2)
	expect(game.model.count_at(KIND,"pocket")==2,"two presses of E take both plugs: "+str(game.hud.target_label.text))
	# The rear sightline is blocked high up. Keep its refusal check, then
	# make both connections from the new design's outer front positions.
	if not await clip_in(ROPES[0]):return
	driver.select_kind(KIND);await frames(2)
	await told_the_way("chest/service_1")
	if not await climb_out():return
	for n in 2:
		if not await clip_in(["front_l_10.8","front_r_15.2"][n]):return
		if not await plug("chest/service_%d"%(n+1)):return
		if not await climb_out():return
	expect(game.model.milestone(HIP,"chest_connected"),"both services are in")
	expect(open_page()!=PAGE and not open_page().is_empty(),"and the manual goes on: "+open_page())

func plug(sid: String) -> bool:
	driver.select_kind(KIND);await frames(2)
	expect(game.manual_placement_guidance.placements().any(func(goal):return goal.get("sid","")==sid),sid+" glows for the plug in hand")
	var missed: String=await aim(game.components.slot_point(HIP,sid),func():return game.target.get("sid","")==sid)
	expect(missed.is_empty(),"%s is in reach and sight on the rope: %s"%[sid,missed])
	if not missed.is_empty():return false
	driver.click();await frames(4);driver.key(KEY_W,false)
	var on: bool=not str(game.model.assemblies[HIP].slots[sid]).is_empty()
	expect(on,"a click fits "+sid+": "+str(game.hud.target_label.text))
	return on

## Too high to see the plug's seat, the prompt says which way to go, and that way does show it.
func told_the_way(sid: String) -> void:
	var point: Vector3=game.components.slot_point(HIP,sid)
	await hang_at(point,1.0);driver.look(point);await frames(4)
	var said: String=game.hud.target_label.text.replace("\n"," | ")
	expect(game.target.get("sid","")==sid and "Go lower" in said,"from above the prompt sends the player down: "+said)
	driver.key(KEY_C)
	await until(func():return game.targeting.can_see(point,game.targeting.target_receivers(),true,game.targeting.target_sight_depth()),400)
	driver.key(KEY_C,false);await rest(10);driver.look(point);await frames(4)
	expect(not "Go lower" in game.hud.target_label.text and game.camera.global_position.y>point.y-1.0,"and lower down it shows: %s, %.2f m above"%[game.hud.target_label.text.replace("\n"," | "),game.camera.global_position.y-point.y])
