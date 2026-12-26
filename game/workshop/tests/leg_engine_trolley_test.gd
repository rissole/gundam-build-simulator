extends "res://tests/kit/parts_trolley_section.gd"
## The calf engine's carbon bricks. Start with the trolley parked at the back of aisle 1.
## Load all twelve by E and click, push the whole load back by the keys, then walk the first
## two bricks over to Workbench 1 and fit them. Only the short pickups are staged.
const ENGINE:="leg_engine_1"
const BRICK:="lg-625"
const PAGE:="Carbon lining"

func run() -> void:
	summary_label="LEG_ENGINE_TROLLEY"
	evidence="res://verification/leg-engine-trolley.json"
	if not await start("foot"):finish();return
	trolley=game.equipment.get_equipment("parts_trolley");driver=PlayerDriver.new(game)
	for chapter in game.manual_progress._data.chapters:
		if chapter.id == "leg_engine":chapter.after=[]
	var pages: Array=game.runtime.definition(ENGINE).manual
	var page: int=pages.map(func(p):return p.title).find(PAGE)
	expect(game.automation.suspend_at_station(ENGINE,"bench_1_span").is_empty(),"setup: the engine hangs on Workbench 1")
	for before in page:
		if not pages[before].slots.is_empty():expect(Stages.new(game).fill_whole(ENGINE,pages[before].slots).is_empty(),"setup: "+pages[before].title)
	game.refresh_assembly_collision(ENGINE)
	game.manual_progress.pin(ENGINE,page)
	# Leave room to work alongside the deck and take the far bar clear of the end wall.
	var shelf: Vector3=game.bins[BRICK].global_position
	trolley._stand(Transform3D(Basis(Vector3.UP,PI/2),Vector3(10.25,0,shelf.z+3.1)))
	await frames(3)
	expect(trolley._depth(trolley.global_transform,trolley._ignored())==0.0 and standing([beside(-.4,-.95),beside(.4,-.95),beside(1.45,trolley.DECK_Z)]).size()==3,"clear at the shelf, with room beside the deck and behind the bar")
	for brick in 12:
		if not await put(BRICK,"top",-.4+.2*(brick%5),-.95):finish();return
	expect(trolley.pieces()==12,"all twelve bricks lie on it: %d"%trolley.pieces())
	if not await grab(1):finish();return
	# Park in front of Workbench 2, leaving the approach to Workbench 1 clear.
	var there:=await push_to(Vector3(19.25,0,5.75))
	await let_go()
	expect(there and trolley.pieces()==12,"all twelve wheeled from aisle 1 to the benches: "+str(trolley.global_position))
	if not there:finish();return
	for brick in 2:
		expect(game.manual_placement_guidance.source.has("trolley"),"the manual sends the player to the loaded trolley for brick %d"%(brick+1))
		var uid:=await take_off(BRICK,game.manual_placement_guidance.source.get("trolley",""))
		if uid.is_empty() or not await fit(ENGINE,pages[page].slots[brick],uid,Vector3(21.9,0,5.4)):break
	finish()
