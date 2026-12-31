extends "res://tests/backpack_struts_input_test.gd"
## "Two service plugs" finished by a player on the outer rear ropes, which no floor
## reaches (playtest 2026-12-25: the rebuilt hip had closed over both plugs, and no
## place in the workshop could see them): from the "Chest delivery" stage, both plugs
## taken from their drawer, each side's rope clipped into, lowered, the plug aimed at
## and fitted by keys and clicks, then the manual opens the next page. Supplied: the
## crane trips, the waist bolts and the corner covers. The belly's plates, pulled down over the waist from the
## waist rope in front of them, end the chest (user, 2027-01-01): the strap waits for the covers.
const HIP="pelvis"
const PAGE="Two service plugs"
const DOWN="Pull the belly down"
const KIND="ch-service"

func run() -> void:
	if await start("chest") and await bolted() and await services() and await covered():await belly()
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
	expect(error.is_empty() and open_page()==PAGE,"supplied: the chest bolted to the waist; the manual asks for the plugs: "+error+open_page())
	return error.is_empty()

func strap() -> Array:
	return game.equipment.get_equipment("armour_drive").controls().filter(func(entry):return entry.action=="belly_down")

func covered() -> bool:
	expect(strap().is_empty(),"the strap waits while the covers are off")
	var error:=""
	for step in game.manual_progress.chapters().filter(func(c):return c.id=="chest")[0].steps:
		if step.owner=="chest_base" and error.is_empty():error=stages._supply_step(step)
	await frames(4)
	expect(error.is_empty() and open_page()==DOWN,"supplied: both corner covers; the manual asks for the belly: "+error+open_page())
	return error.is_empty()

func belly() -> bool:
	var drive: Node=game.equipment.get_equipment("armour_drive")
	if not await clip_in("waist_l_11.9"):return false
	var found: Array=strap()
	expect(found.size()==1,"one grip, the strap")
	if found.is_empty():return false
	var plate: Node3D=game.runtime.node("belly_bottom");var before: float=plate.global_position.y
	var missed: String=await aim(found[0].point,func():return game.target.get("action","")=="belly_down")
	expect(missed.is_empty(),"the strap is in reach and sight on the rope: "+missed)
	if not missed.is_empty():return false
	await driver.drag(Vector2(0,400),12);await frames(3)
	expect(plate.global_position.y<before-.1 and not drive.made.has("belly_down"),"the plates come down with the hand: %.2f m"%(before-plate.global_position.y))
	# Let go halfway, the strap hangs lower: follow it down the rope.
	missed=await aim(strap()[0].point,func():return game.target.get("action","")=="belly_down")
	expect(missed.is_empty(),"and the strap is in reach again lower down: "+missed)
	await driver.drag(Vector2(0,400),12);await frames(3);driver.key(KEY_W,false)
	expect(drive.made.has("belly_down") and open_page()!=DOWN and not open_page().is_empty(),"down over the waist, and the manual goes on: "+open_page())
	return drive.made.has("belly_down") and await climb_out()

func open_page() -> String:return str(game.manual_progress.tracked().get("title",""))

func services() -> bool:
	var bin: Node3D=game.bins[KIND]
	var point: Vector3=game.storage.aim_point(bin)
	await driver.stage_aim("at the drawer of the plugs",point,Vector3(point.x,.02,point.z)+bin.global_basis.z)
	expect(game.manual_placement_guidance.sources.any(func(found):return found.get("bin","")==KIND),"their drawer glows")
	for n in 2:driver.tap(KEY_E);await frames(2)
	expect(game.model.count_at(KIND,"pocket")==2,"two presses of E take both plugs: "+str(game.hud.target_label.text))
	# The finished shoulders close the front ropes over the plugs. The outer rear ones hang past the waist.
	for n in 2:
		if not await clip_in(ROPES[n]):return false
		if n==0:
			driver.select_kind(KIND);await frames(2)
			await told_the_way("chest/service_1")
		if not await plug("chest/service_%d"%(n+1)):return false
		if not await climb_out():return false
	expect(game.model.milestone(HIP,"chest_connected"),"both services are in")
	expect(open_page()=="Right corner cover","and the manual goes on: "+open_page())
	return game.model.milestone(HIP,"chest_connected")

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
	await hang_at(point,.3);driver.look(point);await frames(4)
	expect(not "Go lower" in game.hud.target_label.text and game.camera.global_position.y>point.y-1.0,"and lower down it shows: %s, %.2f m above"%[game.hud.target_label.text.replace("\n"," | "),game.camera.global_position.y-point.y])
