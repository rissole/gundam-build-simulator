extends "res://tests/chest_base_down_input_test.gd"
## The shoulder beam by hand, by real input: on the raised stands the blocks' pins, the webs and the neck pad's screws, on
## the chest the wedges, the rib caps, the front ribs' pins and heads and every screw of plates and rails. What the crane
## and the hoist bring is supplied; their own tests bring it.
const BEAM := "chest_beam"
const STANDS := Vector3(-7.1,0,15.4)
var stands: Node3D
var on := BEAM

func run() -> void:
	started = Time.get_ticks_msec()
	adopt(await boot_workshop(BEAM))
	trolley = game.equipment.get_equipment("parts_trolley");chest_lift = game.equipment.get_equipment("chest_lift");stands = game.equipment.get_equipment("chest_stands")
	stands.apply({"version":1,"height":float(stands.data.rise)})
	expect(game.model.transfer_supported_assembly(BEAM,at(BEAM).trim_prefix("support:"),"chest_stands_bed").is_empty(),"the channel lies on the stands")
	await frames(6)
	# `-- --chest` starts with the beam on the chest, for one short run.
	if not "--chest" in OS.get_cmdline_user_args():
		await quiet_ahead()
		for page in range(1,game.runtime.definition(BEAM).manual.size()):
			if not await by_hand(page):finish(named());return
		await saves("the finished beam on its stands")
	on = BASE;stand = Vector3.ZERO;await flown()
	var manual: Array = game.runtime.definition(BASE).manual
	for page in range(manual.find_custom(func(row):return row.title == "Beam wedges"),manual.find_custom(func(row):return row.title == "Second backpack rail")+1):
		if not await by_hand(page):finish(named());return
	await saves("the chest with its shoulder beam")
	finish(named())

func named() -> String:return "CHEST_BEAM_HAND_INPUT"

## STEP 2 with empty hands: the empty channel, looked at along its length, says nothing about the pieces of later steps.
## One of those tried there is still told what comes first.
func quiet_ahead() -> void:
	expect(game.manual_progress.tracked().title=="Shoulder blocks","the shoulder blocks are next")
	var ahead := ["CH-223__001","CH-223__004","CH-224__001","H-12100__CH001","H-12100__CH003"]
	var said := func() -> Array:
		var told: Array = []
		for sid in ahead:
			for feet in floors(game.components.slot_point(BEAM,sid)).slice(0,12):
				await aim(sid,game.components.slot_point(BEAM,sid),feet)
				if game.target.get("type","") == "component" and game.target.sid in ahead:told.append(shown().replace("\n"," / "))
		return told
	var empty: Array = await said.call()
	expect(empty.is_empty(),"empty hands get no word from later steps: "+str(empty))
	expect(game.model.transfer("h-12100","bin","pocket") != "","a neck pad screw goes into the pocket")
	await frames(4)
	var tried: Array = await said.call()
	expect(tried.any(func(line):return line.contains("Neck pad first")),"tried there it is told what comes first: "+str(tried).left(200))
	game.model.transfer("h-12100","pocket","bin");await frames(4)

func by_hand(page: int) -> bool:
	var row: Dictionary = game.runtime.definition(on).manual[page]
	var heavy: Array = row.slots.filter(func(sid):return not game.model.slot_definition(on,sid).get("source_supports",[]).is_empty())
	expect(heavy.size() < row.slots.size(),row.title+": %d come by machine, %d by hand"%[heavy.size(),row.slots.size()-heavy.size()])
	for sid in row.slots:
		if not filled(on,sid):
			# A machine's piece in its turn: the second bracket waits for the first one's screws.
			if sid in heavy:Staging.fill(game,on,[sid]);await frames(6)
			else:await put(on,sid)
		if not filled(on,sid):return false
	expect(page_done(on,page),row.title+" is done")
	return page_done(on,page)

## The beam as the crane leaves it on the chest, and the stands down again.
func flown() -> void:
	var open: Array = game.runtime.definition(BEAM).slots.keys().filter(func(sid):return not filled(BEAM,sid))
	if not open.is_empty():Staging.fill(game,BEAM,open)
	expect(game.model.transfer_supported_assembly(BEAM,"chest_stands_bed","crane_rigging").is_empty() and game.model.install_supported(BASE,BEAM,BEAM,"crane_rigging").get("ok",false),"the beam lies on the chest")
	game.runtime.mount(BASE,BEAM,BEAM);game.refresh_assembly_collision(BASE)
	stands.apply({"version":1,"height":0.0});await frames(6)

## Round the stands, or on the chest's floor and round its pit.
func floors(point: Vector3) -> Array:
	if on == BASE:return super(point)
	var found: Array = []
	for x in [-2.3,-1.6,-1.0,-.5,0.0,.5,1.0,1.6,2.3]:
		for z in [-1.6,-1.2,-.9,-.7,.7,.9,1.2,1.6]:found.append(STANDS+Vector3(x,.05,z))
	found.sort_custom(func(a,b):return a.distance_squared_to(point) < b.distance_squared_to(point))
	return found
