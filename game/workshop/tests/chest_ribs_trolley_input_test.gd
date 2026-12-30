extends "res://tests/chest_base_down_input_test.gd"
## What the parts trolley brings to the chest's skeleton, by real input from beside the pit: the four rib channels, two
## from each side, and both sides of the spine from behind, with the rungs between them by hand. The rest is supplied.
var tried_up := false
## Where the first rib channel passes on its way in, and a stand clear of it.
const IN_THE_WAY := Vector3(-5.51,.30,10.075)
var struck := false

func run() -> void:
	started = Time.get_ticks_msec()
	adopt(await boot_workshop("chest_ribs"))
	trolley = game.equipment.get_equipment("parts_trolley");chest_lift = game.equipment.get_equipment("chest_lift")
	var manual: Array = game.runtime.definition(BASE).manual
	for page in range(manual.find_custom(func(row):return row.title == "Rib feet"),manual.find_custom(func(row):return row.title == "Beam on top")):
		var heavy: Array = manual[page].slots.filter(func(sid):return game.components.mover(BASE,sid) == trolley)
		if heavy.is_empty():Staging.fill(game,BASE,manual[page].slots);await frames(6);continue
		for side in [1.0,-1.0]:
			var here: Array = heavy.filter(func(sid):return signf(game.components.slot_point(BASE,sid).x+7.4) == side)
			if here.is_empty():continue
			at_lift = Vector3(-7.4,0,12.75) if heavy.size() == 1 else Vector3(-7.4+side*2.6,0,10.4)
			await bring(here,here.size())
			if not filled(BASE,here.back()):finish("CHEST_RIBS_TROLLEY_INPUT");return
		if manual[page].title == "First column side":
			for sid in manual[page].slots:
				if not filled(BASE,sid):stand = Vector3.ZERO;await put(BASE,sid)
		else:Staging.fill(game,BASE,manual[page].slots);await frames(6)
		expect(page_done(BASE,page),manual[page].title+" is done")
	finish("CHEST_RIBS_TROLLEY_INPUT")

## At a side of the pit its long side lies along it.
func roll_to(at: Vector3, yaw: float) -> void:
	await super(at,PI/2 if at == at_lift and absf(at.x+7.4) > 2.0 else yaw)
	if at == at_lift and not struck:struck = true;await in_the_way("CH-203__001")

## Standing where the part has to pass, the player is asked away before anything is green.
func in_the_way(sid: String) -> void:
	await aim("in the way of "+sid,game.components.slot_point(BASE,sid),IN_THE_WAY)
	expect(target().get("sid","") == sid and shown().contains("Step back") and not game.ghost.visible,"in its way the place says to step back and is not green: "+shown())
	click();await frames(20)
	expect(not filled(BASE,sid) and trolley._slides.is_empty(),"a click leaves the part on the deck: "+toast())

## `in_the_way` asks that here, from the pit's edge.
func in_its_way(_sid: String, _uid: String) -> void:pass

## The first one also with the chest up: the deck says to lower it.
func slide(sid: String, uid: String) -> void:
	if not tried_up:tried_up = true;await super(sid,uid)
	else:
		driver.tap(KEY_E);await frames(4)
		if trolley._slides.has(uid) and not waited:waited = true;await met(uid)
		await frames(96)

var waited := false

## Walked into on its way, the part waits, and goes on once the player is out of it.
func met(uid: String) -> void:
	var slide: Dictionary = trolley._slides[uid];var stood: Vector3 = game.player.global_position
	var halfway: Vector3 = trolley._way(slide.from,game.components.slot_pose(slide.owner,slide.sid),slide.rise,.5).origin
	driver.stage_pose("in the way of "+uid,Vector3(halfway.x,.30,halfway.z));await frames(100)
	var at: float = slide.t
	expect(trolley._slides.has(uid) and slide.get("waits",false) and at < .95 and toast() == "Step back","with the player in its way it waits: %.2f %s"%[at,toast()])
	var body: AABB = AABB(game.player.global_position-Vector3(.05,-.2,.05),Vector3(.1,1.2,.1))
	expect(not (slide.shown.global_transform*slide.shown.mesh.get_aabb()).intersects(body),"and keeps off them")
	driver.stage_pose("out of its way",stood);await frames(100)
	expect(not trolley._slides.has(uid) and slide.fitted.visible,"then it goes on to its place")
