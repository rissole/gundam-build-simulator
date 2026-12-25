extends "res://tests/rear_up_ride_test.gd"
## The left leg's service block and service loop on the live game, by real input, in the
## manual's order: the leg front up in its clamps, both walkways brought in to LOW, the block
## carried from the parts hall up the stair and bolted to the beam's front arm from both sides,
## the two clips and the service loop from the inner side. Every bolt in plain sight, the
## leg's own body counted as in the way.
const SERVICES=["service_block","upper_clip","lower_clip","service_loop"]
## The leg's upper half and what stands round it.
const UPPER_LEG:=AABB(Vector3(-2.6,4.4,-2.6),Vector3(5.2,5.2,5.2))

func run() -> void:
	await services()
	finish_as("SERVICE_BLOCK_INPUT")

## Left for the player: the services too.
func on_calf(sid: String) -> bool:return super.on_calf(sid) or sid.get_slice("/",0) in SERVICES+["knee_manifold","feed_manifold"]

func services() -> void:
	if not await start("left_leg_build"):return
	bind();driver=PlayerDriver.new(game);pace=4
	if not dock(carrier) or not await supplied(["shin","fork","spar"]):return
	expect(asks("service_block")=="gallery_l:low" and asks("service_loop")=="gallery_r:low","the block's page asks for both walkways, the loop's for the inner one: %s %s"%[asks("service_block"),asks("service_loop")])
	for side in ["l","r"]:
		var lever: Vector3=rail.kit.stand("walkway_"+side)
		if not await up_stair(side,Vector3(lever.x,0,lever.z)) or not await throw_walkway(side,1,"in to the leg"):return
	expect(asks("service_block")=="fit" and asks("service_loop")=="fit","then for the parts")
	if not await carried("service_block","lg-250-l"):return
	# Each side's two bolts show from its own walkway only.
	if not await bolted("service_block",[3,4],"washer","h-24070"):return
	if not await onto("l","service_block") or not await bolted("service_block",[1,2],"washer","h-24070"):return
	expect(asks("service_block")=="done","four washers and four bolts hold the block")
	if not await onto("r","upper_clip"):return
	for clip in ["upper_clip","lower_clip"]:
		game.model.stock_pocket("lg-256");driver.select_kind("lg-256");await frames(2)
		if not await seated(clip) or not await bolted(clip,[1,2],"w-12","h-12030"):return
	if not await carried("service_loop","lg-255"):return
	expect(asks("service_loop")=="done","the loop hangs in both clips, its page done: "+asks("service_loop"))
	if not await undo("service_loop"):return
	expect(not game.model.held_item().is_empty() and asks("service_loop")=="fit","undone, the loop comes off into the hands")
	if not await onto("r","service_loop") or not await seated("service_loop"):return
	expect(game.model.integrity_errors().is_empty(),"and goes in again: "+str(game.model.integrity_errors()))

## A part taken from its shelf in both hands, walked off, up the inner side's stair and fitted.
func carried(sid: String, kind: String) -> bool:
	if not await take_from_bin(kind):return false
	var from: Vector3=game.player.global_position
	driver.look(game.camera.global_position+Vector3.BACK*5);await frames(30)
	driver.key(KEY_W);await frames(75);driver.key(KEY_W,false);await frames(4)
	expect(game.player.global_position.z-from.z>2.0 and not game.model.held_item().is_empty(),"%s walks off in the hands: %.1f m"%[sid,game.player.global_position.z-from.z])
	return await onto("r",sid) and await seated(sid)

## Fitted from where the player walks to; then what is in sight again, with the part itself in the way.
func seated(sid: String) -> bool:
	if not await walked_fit(sid,10,30):return false
	await look_again()
	return true

func look_again() -> void:
	var up: Vector3=game.player.global_position
	scene=await looked(UPPER_LEG)
	driver.stage_pose("back on the walkway",up);await frames(4)

## Only this walkway counts: the other is a walk round the leg away.
func floor_places(sid: String) -> Array[Vector3]:
	return super(sid).filter(func(feet):return (feet.x<rail.index_x)==(game.player.global_position.x<rail.index_x))

## Up a walkway's stair and along the deck to beside `sid`, whatever is in hand; then what is in sight from there.
func onto(side: String, sid: String) -> bool:
	var deck: float=rail.kit.stand("walkway_"+side).x
	if not await up_stair(side,Vector3(deck,0,clampf(game.components.slot_point(LEG,sid).z,12.4,17.6))):return false
	await look_again()
	return true

func bolted(sid: String, holes: Array, washer: String, bolt: String) -> bool:
	for n in holes:
		for part in [["washer",washer],["bolt",bolt]]:
			game.model.stock_pocket(part[1]);driver.select_kind(part[1]);await frames(2)
			if not await walked_fit("%s/%s_%d"%[sid,part[0],n]):return false
	return true

## What the running guidance is showing: its lit shelves and its lit controls.
func lights() -> Dictionary:
	return {"shelves":game.manual_placement_guidance.sources.map(func(found):return str(found.get("bin",found.keys()[0]))),"levers":game.manual_control_guidance.asked_entries().map(func(entry):return entry.controller.equipment_id+" "+entry.action)}
