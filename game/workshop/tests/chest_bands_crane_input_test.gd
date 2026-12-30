extends "res://tests/chest_frame_crane_input_test.gd"
## Both top bands by crane and real input: each bare from the chest rack onto the raised floor stands, where they lie side
## by side, and finished from there over its floor onto the ribs, the right one first. Supplied: the band floors and what
## goes on by hand.
var stands: Node3D

func run() -> void:
	if not await start("chest_frame"):finish_as("CHEST_BANDS_CRANE_INPUT");return
	bind();stands=game.equipment.get_equipment("chest_stands")
	await given(BASE,["CH-244__001","CH-244__002"])
	expect(crane._ready_error("band_rack_r")=="Raise the floor stands","the crane wants the floor stands up first: "+crane._ready_error("band_rack_r"))
	stands.apply({"version":1,"height":float(stands.data.rise)});await frames(6)
	for side in ["r","l"]:
		if not await load_over("band_rack_"+side):finish_as("CHEST_BANDS_CRANE_INPUT");return
		var id: String="chest_band_"+side
		expect(game.model.assemblies[id].location=="support:"+stands.data.builds[id].bed,"%s lies on the stands"%id)
		expect(crane._ready_error("band_r")==("Finish the top band" if side=="r" else ""),"the crane doesn't take it off half built: "+crane._ready_error("band_r"))
		await given(id,game.runtime.definition(id).slots.keys())
	expect(stands.action_error("down")=="Crane the band off","both finished, the stands ask for the crane: "+stands.action_error("down"))
	for side in [["r","D-20260__CH001"],["l","D-20260__CH002"]]:
		if not await load_over("band_"+side[0]):break
		expect(game.model.assemblies[BASE].slots["chest_band_"+side[0]]=="chest_band_"+side[0],"the band lies on its ribs")
		if side[0]=="l":await flown_clear("band_l",3.4)
		await given(BASE,[side[1]])
	expect(stands.action_error("down").is_empty(),"the stands may go down again")
	finish_as("CHEST_BANDS_CRANE_INPUT")

func given(owner: String, slots: Array) -> void:
	var open: Array=slots.filter(func(sid):return game.model.assemblies[owner].slots[sid].is_empty())
	if not open.is_empty():Staging.fill(game,owner,open)
	await frames(6)

func load_over(trip: String) -> bool:
	expect(crane.next_trip()==trip and crane._ready_error(trip).is_empty(),"the crane goes for it next: "+crane.next_trip()+" "+crane._ready_error(trip))
	ends_clear([trip],BASE);ways_clear([trip],BASE)
	return await ride_route(trip,ROUND_Z)
