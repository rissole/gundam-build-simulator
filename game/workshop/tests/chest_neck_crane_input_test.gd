extends "res://tests/chest_frame_crane_input_test.gd"
## The neck's crane trips by real input: top plate, flange and spoke from the chest racks onto the nest on its trestles, and
## the finished nest from there onto the bottom plate beside it. The rest is supplied.
var stops: Array = ["top_plate","neck_flange","neck_spoke","neck_nest"]

var going:=""

func named() -> String:return "CHEST_NECK_CRANE_INPUT"

func run() -> void:
	if not await start("chest_neck"):finish_as(named());return
	bind()
	expect(crane.why_not("top_plate")=="Shoes first","sent for it at once, the crane says what can be done now: "+crane.why_not("top_plate"))
	for id in ["chest_gear","chest_nest","chest_neck"]:
		for page in game.runtime.definition(id).manual:
			var trip: String=page.get("machine_scope",{}).get("service_crane",{}).get("task","")
			if trip in stops:
				await over(trip,id)
				if game.model.assemblies[id].slots[crane.tasks[trip].load_uid].is_empty():finish_as(named());return
			elif not trip.is_empty():break
			var open: Array=page.slots.filter(func(sid):return game.model.assemblies[id].slots[sid].is_empty())
			if not open.is_empty():Staging.fill(game,id,open)
			for sid in open:game.equipment.get_equipment("thread_wind").supplied(id,sid)
			await frames(6)
	expect(game.model.milestone("chest_neck","ready"),"the neck box is finished")
	expect(game.model.integrity_errors().is_empty(),"the model holds")
	finish_as(named())

func over(trip: String, onto: String) -> void:
	going=trip
	expect(crane.next_trip()==trip and crane._ready_error(trip).is_empty(),"the crane goes for it next: "+crane.next_trip()+" "+crane._ready_error(trip))
	await seen(trip)
	ends_clear([trip],"neck");ways_clear([trip],"neck")
	if await ride_route(trip,ROUND_Z):expect(game.model.assemblies[onto].slots[crane.tasks[trip].load_uid]==crane.tasks[trip].load_uid,trip+" is in its place")

## Beside the hole in its middle.
func shown_at(body: Node3D) -> Vector3:return body.global_transform*Vector3(.3,0,0) if going=="neck_flange" else body.global_position
