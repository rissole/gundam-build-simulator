extends "res://tests/kit/bed_input.gd"
## What the parts trolley brings to the chest's base, by real input: the heavy part slides
## from its shelf onto the top deck, the trolley is pushed to the lift, and the part slides
## into its place. What the crane and the hands bring is supplied here.
const BASE := "chest_base"
const BED := "chest_lift_bed"
## Page title -> how many pieces one trip brings.
const PAGES := {"Keel":1,"Flange floors":2,"Front feet":2}
## Where the trolley stands at the lift: before its frame, long side to it.
var at_lift := Vector3(-7.4,0,8.85)
var trolley: Node3D

func _initialize() -> void:call_deferred("run")

func run() -> void:
	started = Time.get_ticks_msec()
	adopt(await boot_workshop("chest_base"))
	trolley = game.equipment.get_equipment("parts_trolley")
	expect(game.model.transfer_supported_assembly(BASE,at(BASE).trim_prefix("support:"),BED).is_empty(),"the first beam lies on the lift")
	var manual: Array = game.runtime.definition(BASE).manual
	for page in manual.map(func(row):return row.title).find(PAGES.keys().back())+1:
		if not PAGES.has(manual[page].title):
			if not manual[page].slots.is_empty():Staging.fill(game,BASE,manual[page].slots);await frames(6)
			continue
		var heavy: Array = manual[page].slots.filter(func(sid):return game.components.mover(BASE,sid) == trolley)
		await bring(heavy,PAGES[manual[page].title])
		if not filled(BASE,heavy.back()):break
		Staging.fill(game,BASE,manual[page].slots);await frames(6)
		expect(page_done(BASE,page),manual[page].title+" is done")
	finish("CHEST_BASE_TROLLEY_INPUT")

func bring(sids: Array, load: int) -> void:
	if await load_up(sids,load):await put_in(sids)

func load_up(sids: Array, load: int) -> bool:
	var kind: String = game.model.slot_definition(BASE,sids[0]).accepts
	var bin: Node3D = game.bins[kind]
	# Empty hands, the trolley at home: both glow.
	var lit := await cue()
	expect(lit.fetch.any(func(row):return row.get("bin","") == kind),kind+" glows on its shelf "+str(lit.fetch).left(200))
	expect(lit.fetch.any(func(row):return row.get("push",false)),"and so does the trolley")
	var out: Vector3 = bin.global_basis.z*Vector3(1,0,1)
	# Not beside it, the shelf says what to do.
	await aim("the shelf",game.targeting._bin_point(bin),bin.global_position*Vector3(1,0,1)+out*1.3+Vector3.UP*.05)
	expect(shown().contains("Bring the parts trolley"),"without the trolley the shelf asks for it: "+shown())
	# At an aisle's end wall a little along the shelf.
	var turned := atan2(-out.z,out.x)+PI/2
	var by: Array = [0.0,.4,-.4,.7,-.7,1.0,-1.0].map(func(side):return bin.global_position*Vector3(1,0,1)+out*1.0+bin.global_basis.x*side).filter(func(at):return trolley._depth(Transform3D(Basis(Vector3.UP,turned),at),others()) <= .005)
	await roll_to(by[0] if not by.is_empty() else bin.global_position*Vector3(1,0,1)+out*1.0,turned)
	for n in load:
		stand = Vector3.ZERO
		var found := await aim_from_floor("the shelf",func():return game.targeting._bin_point(bin),func():return str(target().get("action","")) == "load:"+kind and key_line().contains("Slide on"),shelf_floors(bin))
		expect(found,"beside it the shelf offers E: "+shown()+" "+key_line())
		if not found:return false
		driver.tap(KEY_E);await frames(100)
		expect(trolley.kinds().get(kind,0) == n+1,"%d of them on the deck: %s"%[n+1,toast()])
	var uid: String = trolley.heavy_piece(kind)
	expect(game.model.items[uid].location == "trolley","it lies on the trolley")
	lit = await cue()
	expect(lit.place.any(func(row):return row.get("sid","") in sids),"its place glows with the part on the trolley "+str(lit).left(300))
	if load > 1:await saves("the pile on the trolley",func(twin):return twin.equipment.get_equipment("parts_trolley").kinds() == trolley.kinds())
	# Far from the lift the place says what to do.
	stand = Vector3.ZERO
	var early := await aim_from_floor("round the lift, at the place",func():return game.components.slot_point(BASE,sids[0]),func():return shown().contains("Bring the parts trolley"))
	expect(early,"without the trolley the place asks for it: "+shown())
	return true

func put_in(sids: Array) -> void:
	var uid: String;var lit: Dictionary
	await roll_to(at_lift,0)
	for sid in sids:
		stand = Vector3.ZERO
		var here := func():
			var found := target()
			return found.get("type","") == "component" and found.get("sid","") == sid and game.automation.access_error().is_empty()
		lit = await cue()
		expect(lit.place.any(func(row):return row.get("sid","") == sid),sid+": its place glows "+str(lit).left(300))
		var seen := await aim_from_floor("round the lift, at "+sid,func():return game.components.slot_point(BASE,sid),here)
		expect(seen,sid+": in sight and in reach beside the trolley "+shown())
		if not seen:return
		expect(game.ghost.visible and game.ghost_material.albedo_color.is_equal_approx(game.SNAP_READY_COLOR),sid+": its ghost is green")
		if sid == sids.back():
			uid = trolley.piece_for(BASE,sid)
			stand = Vector3.ZERO
			var offered := await aim_from_floor("the part on the deck",func():return trolley.holders[uid].global_position,func():return str(target().get("action","")).begins_with("fit:") and key_line().contains("Slide in"),deck_floors())
			expect(offered,"aimed at on the deck it offers E: "+shown()+" "+key_line())
			if offered:await slide(sid,uid)
		else:
			click();await frames(100)
		expect(filled(BASE,sid),sid+": the part slides in "+toast())

func slide(_sid: String, _uid: String) -> void:
	driver.tap(KEY_E);await frames(100)

## The trolley set where a player would push it; pushing is parts_trolley_input_test's.
func roll_to(at: Vector3, yaw: float) -> void:
	var pose := Transform3D(Basis(Vector3.UP,yaw),at)
	expect(trolley._depth(pose,others()) <= .005,"the trolley has room at %s: %s"%[at,trolley._depth(pose,others())])
	trolley._stand(pose);await frames(4)

func others() -> Array[RID]:return trolley._ignored()+([game.player.get_rid()] as Array[RID])

func shelf_floors(bin: Node3D) -> Array:
	var found: Array = []
	for out in [1.3,1.6,1.9,.9]:
		for side in [0.0,.6,-.6,1.0,-1.0,1.4,-1.4]:found.append((bin.global_transform*Vector3(side,0,out))*Vector3(1,0,1)+Vector3.UP*.05)
	return found

func deck_floors() -> Array:
	var found: Array = []
	for z in [-1.0,-1.3,1.0]:
		for x in [0.0,.5,-.5,1.2,-1.2]:found.append(trolley.to_global(Vector3(x,.05,z)))
	return found

## A ring of standing places round the lift's frame, nearest the point first.
func floors(point: Vector3) -> Array:
	var found: Array = []
	var middle: Vector3 = game.equipment.get_equipment("chest_lift").global_position
	for out in [.45,.7,1.0]:
		for x in [-1.03-out,-.8,-.4,0.0,.4,.8,1.03+out]:
			for z in [-.75-out,-.5,-.25,0.0,.25,.5,.75+out]:
				if absf(x) > 1.03 or absf(z) > .75:found.append(Vector3(middle.x+x,.05,middle.z+z))
	found.sort_custom(func(a,b):return a.distance_squared_to(point) < b.distance_squared_to(point))
	return found
