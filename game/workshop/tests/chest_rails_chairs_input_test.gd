extends "res://tests/chest_dock_plug_input_test.gd"
func stage() -> String:return "chest_dock_rails"
func first_page() -> String:return pages()[0]
func pages() -> Array:return ["Rail chairs"]
func named() -> String:return "CHEST_RAILS_CHAIRS_INPUT"

# Try accessible views first. The real target, prompt and click still decide.
func floors(point: Vector3) -> Array:
	var spots:=super(point)
	var visible: Array=[]
	var rest: Array=[]
	for at in spots:
		var eye: Vector3=at+Vector3.UP*1.61
		if eye.distance_to(point)<=game.REACH and game.targeting.can_see(point,[game.runtime.node(BASE)],false,.065,eye):
			visible.append(at)
		else:rest.append(at)
	return visible+rest

func prepare() -> void:
	var steps: Array=game.manual_progress.chapters().filter(func(c):return c.id==stage())[0].steps
	var n:=steps.find_custom(func(s):return s.definition.title==first_page())
	var stages:=preload("res://scripts/build_stages.gd").new(game)
	expect(n>=0 and stages.supply_rails(n).is_empty(),"supply the earlier pages")
	for sid in steps[n].definition.slots.slice(0,span().x):
		if not game.model.slot_definition(BASE,sid).has("assembly"):continue
		expect(stages._mount_cylinder(sid,BASE,sid).is_empty(),"mount "+sid)
		game.equipment.get_equipment("thread_wind").supplied(BASE,sid)

func seat_child(sid: String) -> void:
	await lift(sid)
	expect(game.held_build()==sid,"take "+sid+" from its stand")
	if game.held_build()!=sid:return
	var point:=func():return game.runtime.mount_pose(BASE,sid,sid).origin
	var seen:=await aim_from_floor(sid,point,func():return target().get("type")=="mount" and target().get("mount")==sid and game.automation.access_error().is_empty())
	expect(seen,"reach "+sid+" "+shown())
	if not seen:return
	await caught_up(game.bodies[sid])
	click()
	await frames(4)
	expect(filled(BASE,sid),"seat "+sid+" "+toast())
