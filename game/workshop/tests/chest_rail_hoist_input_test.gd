extends "res://tests/chest_frame_hoist_input_test.gd"
## Both halves of the front rail, by real input: off the trolley's side rack in two straps, each rolled in from its own end
## of the raised floor stands until the laps meet; the second lies turned over on the trolley, as it goes in. A band still
## on the stands keeps them off. Supplied: the bands and brackets, the first shelf-to-trolley drive, and the walks.
const Refusal = preload("res://scripts/refusal.gd")
const RAIL := "chest_rail"

func named() -> String:return "CHEST_RAIL_HOIST_INPUT"

func lower_half() -> bool:return false

func run() -> void:
	if not await begin("chest_frame"):finish(named());return
	hoist=game.equipment.get_equipment("floor_hoist");trolley=game.equipment.get_equipment("parts_trolley");stands=game.equipment.get_equipment("chest_stands")
	too_low="";BASE=RAIL;part="front rail half";first=true;page_title="Front rail";brought={"ch-251":2}
	var manual: Array=game.runtime.definition(RAIL).manual
	await taken()
	BASE="chest_base";await banded()
	for page in game.runtime.definition(BASE).manual:
		if page.title in ["Front brackets","Rear brackets"]:await supplied(BASE,page.slots)
	BASE=RAIL
	var track: Dictionary=game.manual_progress.tracked()
	expect(track.owner==RAIL and track.title==page_title,"the manual is at %s: %s %s"%[page_title,track.owner,track.title])
	expect((await asks("CH-251__001",before("CH-251__001"))).contains("Raise the floor stands"),"with the stands down the rail's place says so: "+shown())
	stands.apply({"version":1,"height":float(stands.data.rise)});await frames(6)
	expect(stands.action_error("down").is_empty(),"empty, they may go down again: "+stands.action_error("down"))
	# The upper one on the rack goes first.
	if not lower_half():
		if not await bring("CH-251__002",false):finish(named());return
		expect(stands.action_error("down")=="Finish the front rail","a half on them, the stands stay up: "+stands.action_error("down"))
		expect(game.model.integrity_errors().is_empty(),"the model holds")
		finish(named());return
	await supplied(RAIL,["CH-251__002"])
	first=false
	brought={"ch-251":1}
	if not await bring("CH-251__001",true):finish(named());return
	await supplied(RAIL,manual[0].slots)
	expect(game.manual_progress.status(RAIL,0)=="done",page_title+" is done")
	expect(game.model.integrity_errors().is_empty(),"the model holds")
	finish(named())

## With a band on the stands the rail waits for it, and the bands' trip waits for a rail.
func taken() -> void:
	stands.apply({"version":1,"height":float(stands.data.rise)})
	expect(game.model.transfer_supported_assembly("chest_band_r","chest_band_rack_r","chest_band_bed_r").is_empty(),"a top band lies on the stands");await frames(6)
	expect(game.equipment.slot_state_error(RAIL,"CH-251__001")=="Finish the top band","the rail waits until it is done: "+game.equipment.slot_state_error(RAIL,"CH-251__001"))
	expect(game.model.transfer_supported_assembly("chest_band_r","chest_band_bed_r","chest_band_rack_r").is_empty(),"it lies in its rack again");await frames(6)

func way_in(sid: String) -> Vector3:return hoist._out_of(BASE,sid).normalized()
func beside() -> Vector3:return hoist.to_global(Vector3(-.85,0,-.75))
func before(sid: String) -> Vector3:
	return game.components.slot_point(BASE,sid)*Vector3(1,0,1)+Vector3(0,.05,1.0)
func bring(sid: String, last: bool) -> bool:return await pushed(sid,last)

## Over the open stands it turns with room all round.
func cramped() -> bool:return false

func fetch() -> void:
	var on: Transform3D=hoist._stands(uid)
	expect(absf(on.basis.y.y)>.999,"it lies level on the trolley")
	# Low on the rack the hook stays outside the trolley's frame.
	await stood(on.origin+Vector3.BACK*(.08 if on.origin.y>.5 else .19),Vector3.BACK,on.origin.y+hoist._reach(uid))
	expect(hoist._depth(hoist.global_transform)<.03 and hoist._hook_error(uid).is_empty(),"the hook is over it on the side rack: %s %s"%[hoist._hook_error(uid),hoist._met])
	await hook_on(beside())
	if hoist.load_uid!=uid:return
	expect(hoist._straps.visible and hoist._sling.visible,"it hangs in two straps on the chain")
	if first:
		first=false;await buried()
		expect(hoist._cart_place().get("at","")=="rack","hooked, it still lies on the rack: "+str(hoist._cart_place()))
		await loaded_again()
		await aim("unhook:",eyes,beside());await driver.tap(KEY_E);await frames(5)
		expect(trolley.holders.has(uid) and hoist.load_uid.is_empty() and hoist._stands(uid).origin.distance_to(on.origin)<.002,"let go there, it is the trolley's again, where it lay: "+shown())
		await hook_on(beside())
	await pump(func():return hoist.laid[uid].origin.y>on.origin.y+.75,20)

## Home on the stands but still on the hook, it keeps them up; so does the hook's own answer to letting go over sunk ones.
func released(sid: String) -> void:
	expect(hoist.home_in() and Refusal.sends(stands.action_error("down"),"floor_hoist","unhook"),"a half home on the hook, the stands stay up: "+stands.action_error("down"))
	await super(sid)

## A light long part on the side rack, too low over the half for the arm: the place names it, and it glows; higher up it isn't in the way.
func buried() -> void:
	await aim("unhook:",eyes,beside());await driver.tap(KEY_E);await frames(5)
	var light: String=game.model.items.keys()[game.model.items.keys().find_custom(func(one):return game.model.items[one].location=="bin" and trolley.is_long(game.model.items[one].kind) and not trolley.heavy(game.model.items[one].kind) and float(trolley.attitude(game.model.items[one].kind,"rack").get("size",Vector3.ONE).y)<.1)]
	var top: Dictionary=trolley.cargo.filter(func(entry):return entry.uids.has(uid))[0]
	var over: int=ceili(trolley._box_of(top).end.y/trolley.HOLE-trolley.RACK_LOW/trolley.HOLE)+2
	trolley._add(light,"rack",[over,0]);game.model.set_item_location(light,"trolley");trolley._reconcile();hoist._reconcile();await frames(6)
	expect(not hoist.waiting.has(uid),"%s lies too low over it"%light)
	var named: String=hoist._named(light)
	expect((await asks(uid,before(uid))).contains("Take off the "+named),"the place names what lies over it: "+shown())
	expect((await cue()).fetch.any(func(found):return found.get("hook","")==light),"and that glows")
	trolley.cargo.assign(trolley.cargo.filter(func(entry):return not entry.uids.has(light)));game.model.set_item_location(light,"bin");trolley._reconcile();hoist._reconcile();await frames(6)
	expect(hoist.waiting.has(uid),"off again, the half can be hooked")
	await hook_on(beside())
