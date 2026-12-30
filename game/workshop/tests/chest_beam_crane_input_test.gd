extends "res://tests/kit/crane_ride_check.gd"
## The shoulder beam's crane trips by real input: the bare channel from row A onto the raised floor stands, the finished
## beam off them in the two straps of the lifting bar, upright on its way up and down onto the forks and the spine, and
## both front ribs. The stands hold the beam up while it is worked on. What hands and hoist do between the trips is supplied.
const BASE := "chest_base"
const BEAM := "chest_beam"
const Cue = preload("res://tests/kit/cue_walk.gd")
const RoundTrip = preload("res://tests/kit/save_roundtrip.gd")
## West of the left lift, the platform south of the hook clear of the closed gantry.
const ROUND_Z := 17.0
var stands: Node3D

func run() -> void:
	if not await start("chest_beam"):finish_as("CHEST_BEAM_CRANE_INPUT");return
	bind();stands=game.equipment.get_equipment("chest_stands")
	stands.apply({"version":1,"height":float(stands.data.rise)});await frames(6)
	await channel()
	if game.model.assemblies[BEAM].location=="support:chest_stands_bed":await moved_aside()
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

## Flown out of the hoist's way with nothing on it, the crane is at its next trip, whose load is only begun: the manual
## stays with the shoulder blocks, their places lit with one on the hoist's hook, with one in, and after loading.
func moved_aside() -> void:
	var hoist: Node3D=game.equipment.get_equipment("floor_hoist")
	var home: Dictionary=hoist.capture();var hung: Dictionary=crane.capture()
	var error: String=await teleport_to_crane()
	expect(error.is_empty(),"the teleporter brings the rider to the empty hook: "+error)
	await board()
	var from: float=ride._deck_world().y
	await hold_key(KEY_SPACE,func():return ride._deck_world().y>from+1.0,400)
	ride.controls_ui.shut();game.player.global_position=PlayerDriver.on_pad(crane);game.player.velocity=Vector3.ZERO;await frames(6)
	expect(crane.task=="shoulder_beam" and crane.called() and crane.attached_count()==0,"moved, the empty crane is at the finished beam's trip: "+crane.task)
	still_blocks(game,"with the crane moved aside")
	for n in 2:
		var sid:="CH-222__00%d"%(n+1)
		game.model.set_item_location(sid,"support:floor_hoist")
		expect(Cue.hang_beside(game,BEAM,sid,sid),"%s hangs beside its place: %s"%[sid,hoist._met]);await frames(4)
		var lit: Array=game.manual_placement_guidance.placements().map(func(row):return row.get("sid",""))
		expect(sid in lit,"%s on the hook, its place glows: %s"%[sid,lit])
		still_blocks(game,"with %s on the hook"%sid)
		if n==1:break
		game.model.set_item_location(sid,"bin");hoist.apply(home);Staging.fill(game,BEAM,[sid]);await frames(6)
		still_blocks(game,"with one block in")
	var path:="user://chest-beam-crane-%d.json"%OS.get_process_id()
	expect(RoundTrip.Save.new(game,path).write(game.save.snapshot()).is_empty(),"it saves")
	var twin: Node=await RoundTrip.boot_isolated(self,path)
	still_blocks(twin,"loaded")
	twin.get_parent().free();DirAccess.remove_absolute(path)
	game.model.set_item_location("CH-222__002","bin");hoist.apply(home);crane.apply(hung);await frames(6)

func still_blocks(workshop: Node,when: String) -> void:
	var page: Dictionary=workshop.manual_progress.tracked();var flight: int=workshop.runtime.definition(BASE).manual.find_custom(func(row):return row.title=="Beam on top")
	expect(page.owner==BEAM and page.title=="Shoulder blocks" and workshop.manual_progress.status(BASE,flight)!="in_progress",when+" the manual is on the shoulder blocks: "+str(page.title))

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
