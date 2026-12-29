extends "res://tests/kit/crane_ride_check.gd"
## The skeleton's crane loads by real input, from row A down onto the lowered chest: both halves of the header, both
## rear forks and the spine foot. With the chest up the crane asks for it down, and while the magnets hang in a load
## the chest stays down. What the hands, the hoist and the trolley do between the trips is supplied.
const BASE := "chest_base"
## West of the left lift, the platform south of the hook clear of the closed gantry.
const ROUND_Z := 17.0
var chest_lift: Node3D
var held_down: Array[String] = []

func run() -> void:
	if not await start("chest_ribs"):finish_as("CHEST_RIBS_CRANE_INPUT");return
	bind();chest_lift=game.equipment.get_equipment("chest_lift")
	var manual: Array=game.runtime.definition(BASE).manual
	var next_page: int=manual.find_custom(func(row):return row.title=="Rib feet")
	for page in range(next_page,manual.size()):
		var trip: String=manual[page].get("machine_scope",{}).get("service_crane",{}).get("task","")
		if trip.is_empty():continue
		var uid: String=crane.tasks[trip].load_uid
		# The trips after the spine are the shoulder beam's (chest_beam_crane_input_test).
		if uid not in game.runtime.definition(BASE).milestones.ribbed:break
		var supplied: Array=[]
		for before in range(next_page,page):supplied.append_array(manual[before].slots)
		next_page=page+1
		if not supplied.is_empty():Staging.fill(game,BASE,supplied)
		await frames(6)
		if trip=="header_1":await asked_down(trip)
		expect(crane.next_trip()==trip and crane._ready_error(trip).is_empty(),"the crane goes for it next: "+crane.next_trip()+" "+crane._ready_error(trip))
		ends_clear([trip],BASE);ways_clear([trip],BASE)
		held_down.clear()
		if not await ride_route(trip,ROUND_Z):break
		expect(game.model.items[uid].location=="installed" and game.model.assemblies[BASE].slots[uid]==uid,uid+" is in its place")
		expect(held_down==["Raise the crane"],trip+": with its magnets on the load the chest stays down: "+str(held_down))
		if not ride.route().get("clear",[]).is_empty() and crane.task==trip:await flown_clear(trip)
		expect(chest_lift.action_error("up").is_empty(),trip+": the hook gone, it may rise: "+chest_lift.action_error("up"))
		var row: Dictionary=game.manual_placement_guidance.current_objective(game.manual_progress.tracked())
		expect(game.manual_progress.tracked().page==page and row.get("op","")=="fit" and row.slots==manual[page].objectives.filter(func(entry):return entry.op=="fit")[0].slots,trip+": the page goes on with the hands' first pieces: "+str(row).left(160))
		expect(not game.manual_placement_guidance.pickup_sources().is_empty(),"and lights them")
		Staging.fill(game,BASE,manual[page].slots)
	finish_as("CHEST_RIBS_CRANE_INPUT")

## Where the next pieces go up under the hook, the manual has the rider fly it off first. The platform shows where, any
## place as far off will do, and its deck stands on the floor there.
func flown_clear(trip: String) -> void:
	var row: Dictionary=game.manual_placement_guidance.current_objective(game.manual_progress.tracked())
	expect(row.get("command","")=="ride_clear" and crane.command_label("ride_clear",trip)=="Fly clear of the chest lift",trip+": the page has the hook flown off: "+str(row).left(120))
	expect(not crane.manual_control_entries(row).is_empty(),trip+": and a control for it is lit")
	expect(chest_lift.action_error("up")=="Raise the crane",trip+": until then the chest stays down")
	await board();await frames(2)
	expect(ride.ghost.visible and ride.ghost.global_position.distance_to(ride._deck_transform(ride.clear_beam()).origin)<.01,trip+": the platform's ghost stands where it goes")
	var to: Vector3=ride.clear_beam().origin
	if not await fly_legs([[Vector3(ride.hook.x,to.y+2.6,ride.hook.z),"the empty rise"],[Vector3(to.x,to.y+2.6,to.z),"the empty way off"],[to,"the empty way down to the floor"]],trip+" ride: "):return
	expect(ride.clear() and not ride.ghost.visible and ride._deck_world().y<.08,trip+": clear, on the floor: "+str(ride._deck_world()))
	ride.controls_ui.shut();await frames(3)

## The base raised, the crane asks for it down only when it has this load to bring.
func asked_down(trip: String) -> void:
	var lowered: Dictionary=chest_lift.capture()
	chest_lift.apply(lowered.merged({"height":chest_lift.data.head[1]},true));await frames(6)
	expect(crane._ready_error(trip)=="Lower the chest lift","with the chest up the crane asks for it down: "+crane._ready_error(trip))
	chest_lift.apply(lowered);await frames(6)

## The hoist left where the platform comes down: C is refused, and arrow and light stay on the hoist until it has gone.
var barred:=false
func in_the_way() -> void:
	barred=true
	var hoist: Node3D=game.equipment.get_equipment("floor_hoist");var was: Transform3D=hoist.global_transform
	hoist._stand(Transform3D(Basis.IDENTITY,Vector3(-5.85,0,13.63)));await frames(4)
	var landing: Variant=game.manual_cue_marker.pointed
	var why: Array[String]=[]
	await super.hold_key(KEY_C,func():
		if not ride.blocked_reason.is_empty():why.append(ride.blocked_reason)
		return not why.is_empty(),90)
	expect(why==["Move the floor hoist"] and ride.phase=="fly","the hoist in its way down, C is refused: "+str(why))
	for wait in [10,400]:
		await frames(wait)
		var asked: Array=game.manual_control_guidance.asked_entries().map(func(entry):return entry.controller.equipment_id+" "+entry.action)
		var arrow: Variant=game.manual_cue_marker.pointed
		expect(asked==["floor_hoist push"] and arrow is Vector3 and arrow.distance_to(hoist.parts.Bar.global_position)<1.0,"%d frames on, arrow and light are on its bar: %s %s"%[wait,asked,arrow])
	hoist._stand(was);await frames(60)
	expect(game.manual_control_guidance.asked_entries().is_empty() and game.manual_cue_marker.pointed is Vector3 and game.manual_cue_marker.pointed.distance_to(landing)<.5,"the hoist gone, the arrow is on the landing again: %s, %s"%[game.manual_cue_marker.pointed,landing])

## Just let go, the magnets still stand on the load: Up is held.
func hold_key(code: int, until: Callable, limit: int = 900) -> bool:
	if code==KEY_C and not barred and crane.task=="spine_foot" and ride.in_landing_zone():await in_the_way()
	if code==KEY_SPACE and crane.attached_count()==0 and crane._installed():held_down.append(chest_lift.action_error("up"))
	return await super(code,until,limit)
