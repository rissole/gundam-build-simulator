extends "res://tests/kit/crane_ride_check.gd"
## The shoulder beam's crane trips by real input: the bare channel from row A onto the raised floor stands, the finished
## beam off them in the two straps of the lifting bar, upright on its way up and down onto the forks and the spine, and
## both front ribs. The stands hold the beam up while it is worked on. What hands and hoist do between the trips is supplied.
const BASE := "chest_base"
const BEAM := "chest_beam"
## West of the left lift, the platform south of the hook clear of the closed gantry.
const ROUND_Z := 17.0
var stands: Node3D

func run() -> void:
	if not await start("chest_beam"):finish_as("CHEST_BEAM_CRANE_INPUT");return
	bind();stands=game.equipment.get_equipment("chest_stands")
	stands.apply({"version":1,"height":float(stands.data.rise)});await frames(6)
	await channel()
	await beam()
	for trip in ["front_rib_1","front_rib_2"]:await rib(trip)
	finish_as("CHEST_BEAM_CRANE_INPUT")

func fill_to(owner: String, until: String) -> void:
	for page in game.runtime.definition(owner).manual:
		if until in page.slots:break
		# Given nothing, the kit would fill the whole build.
		var open: Array=page.slots.filter(func(sid):return game.model.assemblies[owner].slots[sid].is_empty())
		if not open.is_empty():Staging.fill(game,owner,open)
	await frames(6)

func channel() -> void:
	expect(crane.next_trip()=="beam_channel" and crane._ready_error("beam_channel").is_empty(),"the crane goes for the channel next: "+crane.next_trip()+" "+crane._ready_error("beam_channel"))
	ends_clear(["beam_channel"],BEAM);ways_clear(["beam_channel"],BEAM)
	if not await ride_route("beam_channel",ROUND_Z):return
	expect(game.model.assemblies[BEAM].location=="support:chest_stands_bed","the channel lies on the stands")
	expect(stands.action_error("down")=="Finish the shoulder beam","which stay up under it: "+stands.action_error("down"))
	var page: Dictionary=game.manual_progress.tracked()
	expect(page.owner==BEAM and page.title=="Shoulder blocks","the manual turns to the shoulder blocks: "+str(page.owner)+" "+str(page.title))
	expect(crane._ready_error("shoulder_beam")=="Finish the shoulder beam","the crane doesn't take it off half built: "+crane._ready_error("shoulder_beam"))

func beam() -> void:
	await fill_to(BEAM,"")
	expect(game.model.milestone(BEAM,"ready"),"the beam is finished")
	var page: Dictionary=game.manual_progress.tracked()
	expect(page.owner==BASE and page.title=="Beam on top","the manual turns to its flight: "+str(page.owner)+" "+str(page.title))
	expect(stands.action_error("down")=="Crane the beam off","the stands ask for the crane: "+stands.action_error("down"))
	expect(crane.next_trip()=="shoulder_beam" and crane._ready_error("shoulder_beam").is_empty(),"the crane goes for it next: "+crane.next_trip()+" "+crane._ready_error("shoulder_beam"))
	ends_clear(["shoulder_beam"],BASE);ways_clear(["shoulder_beam"],BASE)
	if not await ride_route("shoulder_beam",ROUND_Z):return
	expect(game.model.assemblies[BASE].slots.chest_beam==BEAM,"the beam lies on the forks and the spine")
	expect(not stands.sling.visible or stands.sling.wrapped<.01,"the straps have let it go")
	expect(stands.action_error("down").is_empty(),"the stands may go down again")

func rib(trip: String) -> void:
	await fill_to(BASE,crane.tasks[trip].load_uid)
	expect(crane.next_trip()==trip and crane._ready_error(trip).is_empty(),"the crane goes for it next: "+crane.next_trip()+" "+crane._ready_error(trip))
	ends_clear([trip],BASE);ways_clear([trip],BASE)
	if not await ride_route(trip,ROUND_Z):return
	expect(game.model.assemblies[BASE].slots[crane.tasks[trip].load_uid]==crane.tasks[trip].load_uid,trip+" is in its place")
	await fill_to(BASE,game.runtime.definition(BASE).manual[game.manual_progress.tracked().page+1].slots[0])
