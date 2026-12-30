extends "res://tests/chest_beam_hoist_input_test.gd"
## What the floor hoist brings to the neck, by real input: both long webs off the parts trolley, down into their shoes. The
## cross webs: chest_cross_webs_hoist_input_test. The spoke carrier and the bottom plate: chest_neck_carrier_input_test.
## The rest is supplied.
const TASKS: Array = [
	["chest_nest","Long webs","long web",{"ch-351":2}],
	["chest_nest","Cross webs","cross web",{"ch-352":2}],
	["chest_nest","Spoke carrier","spoke carrier",{"ch-353":1}],
	["chest_neck","Bottom plate","bottom plate",{}]]
var trestles: Node3D

func named() -> String:return "CHEST_NECK_HOIST_INPUT"
func pages() -> Array:return ["Long webs"]
func stage() -> String:return "chest_neck"
func jobs() -> Array:return TASKS

func run() -> void:
	if not await begin(stage()):finish(named());return
	hoist=game.equipment.get_equipment("floor_hoist");trolley=game.equipment.get_equipment("parts_trolley");trestles=game.equipment.get_equipment("chest_trestles")
	too_low="";off=.6
	await supplied("chest_gear",game.runtime.definition("chest_gear").slots.keys())
	for job in jobs():
		BASE=job[0];page_title=job[1];part=job[2];brought=job[3];first=true
		about=AssemblyRuntime.vec(trestles.data.builds[BASE].at)*Vector3(1,0,1)
		# Over the webs' edges first: down between them nothing turns.
		held_over=.5 if BASE=="chest_nest" else .1
		var manual: Array=game.runtime.definition(BASE).manual
		var page: int=manual.find_custom(func(row):return row.title==page_title)
		for before in page:await supplied(BASE,manual[before].slots)
		if page_title in pages():
			if BASE=="chest_neck" and stage()=="chest_neck":
				for row in game.runtime.definition("chest_nest").manual:
					await supplied("chest_nest",row.slots)
					for sid in row.slots:game.equipment.get_equipment("thread_wind").supplied("chest_nest",sid)
			var track: Dictionary=game.manual_progress.tracked()
			expect(track.owner==BASE and track.title==page_title,"the manual is at %s: %s %s"%[page_title,track.owner,track.title])
			var heavy: Array=manual[page].slots.filter(func(sid):return game.components.mover(BASE,sid)==hoist)
			for sid in heavy:
				if not await bring(sid,sid==heavy.back()):finish(named());return
		await supplied(BASE,manual[page].slots)
		if page_title in pages():expect(game.manual_progress.status(BASE,page)=="done",page_title+" is done")
	expect(game.model.integrity_errors().is_empty(),"the model holds")
	finish(named())

func way_in(sid: String) -> Vector3:
	return neck_direction(game.components.slot_point(BASE,sid)-AssemblyRuntime.vec(trestles.data.builds[BASE].at),BASE,page_title)

static func neck_direction(at: Vector3, owner: String, title: String) -> Vector3:
	# East of the west pair the other one stands.
	if title=="Long webs" and at.x>0:return Vector3.BACK
	return Vector3(signf(at.x),0,0) if absf(at.x)>.1 else Vector3(0,0,signf(at.z)) if absf(at.z)>.1 else Vector3.LEFT if owner=="chest_nest" else Vector3.RIGHT
## A long web's shoes from beside the hoist's way in, clear of the trestles' feet.
func before(sid: String) -> Vector3:
	if page_title!="Long webs":return super(sid)
	var out:=way_in(sid)
	return game.components.slot_point(BASE,sid)*Vector3(1,0,1)+out*.5+out.cross(Vector3.UP)*1.1+Vector3.UP*.05
## North of the trestles.
func parking() -> Vector3:return Vector3(-5.6,0,17.9)
