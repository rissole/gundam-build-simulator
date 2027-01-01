extends "res://tests/kit/cue_walk.gd"
## Walks one stage's chapters in the manual's own order: looks at each objective as
## the player finds it (cue_walk.gd), then does it with the stage runner's supplied
## work, and goes on to whatever the manual tracks next. A page or objective of the
## stage it never stood at, and one its own work does not finish, is a fault.
## `from` and `to` limit the looks, not the work, so a long stage can be split. It stops before
## objective `row` of page `to`, for a picture of the page as the player finds it (tools/look_shots.gd).
const Stages=preload("res://scripts/build_stages.gd")
const Refusal=preload("res://scripts/refusal.gd")
const Rack=preload("res://scripts/waiting_rack.gd")
const Roundtrip=preload("res://tests/kit/save_roundtrip.gd")
## Stages whose chapters are not named like them.
const CHAPTERS := {"foot":["left_foot_frame"],"actuator":["left_foot_core"],"foot_drives":["left_foot_drives"],"foot_sole":["left_foot_sole"],
	"pelvis":["pelvis_delivery"]}
## Seconds a machine may take to come to its next objective by itself.
const PATIENCE:=3
var stages: RefCounted
var chapters: Array
## The workshop the saves are loaded into, and its own lookout (_saved()).
var loaded: Node
var _there: RefCounted
var _loads: Dictionary={}
var saves:=0

static func chapters_of(stage: String) -> Array:return CHAPTERS.get(stage,[stage])

func walk(stage: String, from: int = 1, to: int = 9999, row: int = 9999, first_row: int = 0) -> void:
	stages=Stages.new(game);chapters=chapters_of(stage);sync()
	if _steps().is_empty():faults.append(stage+": the manual has no pages for it");return
	# For a split cockpit walk, supply only the pages before the first one under
	# test. Picture runs (from=9999) continue from their previous page.
	if (stage.begins_with("front_") or stage.begins_with("top_")) and from>1 and from<=to and _number(current())==1:
		var error: String=stages.supply_armour(stage,from-1)
		if not error.is_empty():faults.append(error);return
		await _ticks(3)
		sync()
		if _number(current())!=from:faults.append("Wrong armour page after setup");return
	if stage.begins_with("hatch_") and from>1 and from<=to and _number(current())==1:
		var error: String=stages.supply_hatch(stage,from-1)
		if not error.is_empty():faults.append(error);return
		await _ticks(3)
		sync()
		if _number(current())!=from:faults.append("Wrong hatch page after setup");return
	if stage in ["stick_1","stick_2","screen_1","screen_2","screen_3","screen_4","screen_main","door_springs","pilot_door"] and from>1 and from<=to and _number(current())==1:
		var error: String=stages.supply_bench(stage,from-1)
		if not error.is_empty():faults.append(error);return
		await _ticks(3)
		sync()
		if _number(current())!=from:faults.append("Wrong cockpit page after setup");return
	if stage.begins_with("intake_") and from>1 and from<=to and _number(current())==1:
		var error: String=stages.supply_intake(stage,from-1)
		if not error.is_empty():faults.append(error);return
		await _ticks(3)
		sync()
		if _number(current())!=from:faults.append("Wrong intake page after setup");return
	if stage in ["chest_dock_rails","chest_dock_power","chest_frame_sides","chest_frame_bench","chest_frame_on","chest_ties","chest_front_on","chest_intakes_on","chest_hatch_on","chest_top_on","chest_air_test","chest_belly_on"] and from>1 and from<=to and _number(current())==1:
		var error: String=stages.supply_rails(from-1,stage)
		if not error.is_empty():faults.append(error);return
		if stage=="chest_ties":
			# Staging.fill winds every installed thread. Leave the turnbuckles
			# and locknuts loose until both ties are bolted to the chest.
			for step in _steps().slice(0,from-1):
				if step.owner in ["tie_right","tie_left"]:
					for sid in step.definition.slots:placed(step.owner,sid)
		if stage=="chest_dock_rails" and from==10:
			var gauge: Node=stages._equipment("dock_gauge")
			for i in first_row:gauge.supplied_command(gauge.current)
		await _ticks(3)
		sync()
	if stage=="chest_dock_cage" and from>1 and from<=to and _number(current())==1:
		var error: String=stages.supply_cage(from-1)
		if not error.is_empty():faults.append(error);return
		# First cradle released, rods seated or first six bumpers pressed.
		# Hanging is different: its prefix must leave the crane attached.
		if first_row>0 and from in [2,4,8]:
			var step: Dictionary=_steps()[from-1]
			var prefix: Array=[]
			for obj in step.definition.objectives.slice(0,first_row):
				prefix.append_array(obj.get("slots",[]))
			if from==2:prefix.push_front(step.definition.slots[0])
			if not prefix.is_empty():stages._fill(step.owner,prefix)
		await _ticks(3)
		sync()
	if stage=="chest_dock_cables" and from>1 and from<=to and _number(current())==1:
		stages.supply_cables(from-1)
		await _ticks(3)
		sync()
	if stage in ["cockpit_seat","cockpit_wheels","cockpit_cage","cockpit_panels","cockpit_controls","cockpit_hinges","cockpit_ride","cockpit_windows","cockpit_interior","cockpit_floor"] and from>1 and from<=to and _number(current())==1:
		# Installing the door directly leaves the magnets empty, which already
		# proves release. For the release page, ride the door in before pinning it.
		var supply := 3 if stage=="cockpit_hinges" and from==8 else from-1
		var error: String=stages.supply_seat(from-1) if stage=="cockpit_seat" else stages.supply_cockpit(stage,supply,first_row)
		if not error.is_empty():faults.append(error);return
		await _ticks(3)
		sync()
	elif stage.begins_with("cockpit_") and first_row>0 and _number(current())==from:
		# A saved page already includes all the earlier pages.
		var error: String=stages.supply_cockpit(stage,from-1,first_row,from-1)
		if not error.is_empty():faults.append(error);return
		await _ticks(3)
		sync()
	var stirred:=true
	for turn in 3000:
		# Hand work on a page that is not looked at moves nothing: no frame, and no second reading.
		if stirred:sync()
		var at:=current()
		if at.is_empty() or str(at.step.chapter.id) not in chapters:
			break
		var number:=_number(at)
		if number>to or (number==to and int(at.index)>=row):break
		looking=number>=from and number<=to and (number!=from or int(at.index)>=first_row)
		_met(at)
		var was:=_key()
		await _settled(at)
		if looking and _loads_here(at):await _saved(at)
		var error: String=await _do(at)
		sync();_met(at)
		if _key()==was and await _asides(at,error):
			error=await _do(current());sync()
		if _key()==was:
			fault(at,"worked","the manual does not go on: "+(error if not error.is_empty() else "the work changed nothing"))
			break
		stirred=looking or at.objective.get("op","")!="fit"
		if stirred:await game.get_tree().physics_frame
	var steps:=_steps()
	for i in range(maxi(from-1,0),mini(to,steps.size())):
		var step: Dictionary=steps[i]
		var objectives: Array=step.definition.get("objectives",[])
		for index in maxi(1,objectives.size()):
			if i==from-1 and index<first_row or i==to-1 and index>=row:continue
			if not rows.has("%s %d %d"%[step.owner,step.page,index if not objectives.is_empty() else -1]):faults.append("%s p%d.%d %s: never reached"%[step.owner,step.page,index+1,step.definition.get("step",step.title)])

## What a machine does by itself before its objective can be worked (the knee ram coming in)
## may take a moment, not leave the player with nothing lit.
func _settled(at: Dictionary) -> void:
	if at.objective.get("op","")!="operate" or at.objective.get("command")=="shelve":return
	if at.objective.get("machine")=="head_hoist" and at.objective.command.begins_with("shell_"):
		# Sample the automatic feed in tenths of a second. Keep the same
		# three-second deadline and inspect the live cue after handoff.
		var hoist = game.equipment.get_equipment("head_hoist")
		for tick in PATIENCE*10:
			if hoist.feed>=1:break
			if not hoist.controls().is_empty():fault(at,"feed","Grip before the load arrives")
			hoist.physics(.1)
		await _ticks(1);sync()
		return
	# Reading the manual takes longer than six ticks do.
	for look in PATIENCE*10:
		if not guide.asked_entries().is_empty() or place.fetching_first():return
		await _ticks(6);sync()

## A save is loaded as the first page of each kind opens (builds of one name, the same rows, parts carried the same
## way), and before the first of each machine's commands. A load takes two seconds late in the build, and the
## third shoulder drive reloads as the first did.
func _loads_here(at: Dictionary) -> bool:
	var via: Dictionary=at.objective.get("via",{})
	var work: String="%s %s"%[at.objective.get("machine",via.get("machine","")),str(at.objective.get("command",via.get("command",""))).get_slice(":",0)]
	var page: String=str(game.runtime.definition(at.step.owner).get("title",at.step.owner))+": "+", ".join(at.step.definition.get("objectives",[]).map(func(row):
		var by: Dictionary=row.get("via",row)
		var carried:={}
		for sid in row.get("slots",[]):carried[place._carry(str(game.model.slot_definition(at.step.owner,str(sid)).get("accepts","")))]=true
		return "%s %s %s %s"%[row.get("op",""),by.get("machine",""),str(by.get("command","")).get_slice(":",0),carried.keys()]))
	var fresh: bool=not _loads.has(page) or work!=" " and not _loads.has(work)
	_loads[page]=true;_loads[work]=true
	return fresh

## The workshop saved as the objective opens and loaded into another one, as a player's next
## launch does: the manual is on the same objective and lights the same things. A crane under
## way reloads stopped, so there the manual may ask for its trip again, but lights something.
func _saved(at: Dictionary) -> void:
	var t:=Time.get_ticks_usec()
	sync()
	var here:=lit();var riding: bool=stages._equipment("service_crane")!=null and stages._equipment("service_crane").ride.flying()
	if loaded==null:
		var path:="user://cue_walk_%d.json"%OS.get_process_id()
		DirAccess.remove_absolute(path)
		loaded=await Roundtrip.boot_isolated(game.get_tree(),path)
		_there=load("res://tests/kit/cue_walk.gd").new(loaded)
	loaded.process_mode=Node.PROCESS_MODE_INHERIT;saves+=1
	var file:=FileAccess.open(loaded.save.path,FileAccess.WRITE)
	file.store_string(JSON.stringify(game.save.snapshot()));file.close()
	if not loaded.save.load_saved():fault(at,"saved and loaded","the save is refused: "+str(loaded.save.notice))
	else:
		loaded.save.place_player()
		await _ticks(3)
		_there.sync()
		var then: Dictionary=_there.current()
		var there: Array=_there.lit()
		var same: bool=not then.is_empty() and label(then)==label(at)
		if there.is_empty() and not here.is_empty():fault(at,"saved and loaded","nothing is lit")
		elif not same and not riding:fault(at,"saved and loaded","the manual goes to "+(label(then) if not then.is_empty() else "no page"))
		elif same and there!=here and not riding:fault(at,"saved and loaded","lit before: %s; after: %s"%[", ".join(here),", ".join(there)])
	loaded.process_mode=Node.PROCESS_MODE_DISABLED
	_t("saved",t)

func close() -> void:
	if loaded==null:return
	DirAccess.remove_absolute(loaded.save.path)
	loaded.get_parent().free();loaded=null

## A refusal the work ran into that lights its own way out is followed, as a player would,
## and the objective tried once more. The live guide is shown the refusal itself, as the toast does it.
func _asides(at: Dictionary, error: String) -> bool:
	var reason:=error.get_slice(": ",error.get_slice_count(": ")-1).trim_prefix("The jog did not reach its stop. ")
	# What holds a machine still is the end of the runner's text.
	for stopped in game.equipment.all():
		if not stopped.blocked_reason.is_empty() and error.ends_with(stopped.blocked_reason):reason=stopped.hold_reason()
	_let_go(at.objective)
	guide.lit_left=0.0
	Refusal.show(reason)
	guide.heed(reason)
	if guide.lit_left<=0.0:return false
	var crane: Node=stages._equipment("service_crane")
	for entry in guide._lit_entries({}):
		if entry.controller!=crane:continue
		row(at).aside=reason
		var gone: String=await _ride(crane,"ride_call")
		await _ticks(3)
		if gone.is_empty():return true
		fault(at,"worked","%s leads to the crane teleporter, which refuses: %s"%[error,gone])
	return false

## A hand off the handle that met something: what it was driving stops where it is.
func _let_go(objective: Dictionary) -> void:
	var machine: Node=stages._equipment(str(objective.get("machine",objective.get("via",{}).get("machine",""))))
	if machine==null or not machine.has_method("_command_kit") or not machine.moving:return
	var handle: String=machine._command_kit(str(objective.get("command",objective.get("via",{}).get("command",""))))
	if not handle.is_empty():machine.kit_goal(handle,machine.kit_value(handle))

## The stage's pages now. Twin builds are bound to pages as they are built.
func _steps() -> Array:return progress._order.filter(func(r):return str(r.chapter.id) in chapters)

func _number(at: Dictionary) -> int:
	var steps:=_steps()
	for i in steps.size():
		if str(steps[i].owner)==str(at.step.owner) and int(steps[i].page)==int(at.step.page):return i+1
	return 0

## Objectives of the page that other work already did (a leg still rear up, the right leg's
## table never moved from the build station): nothing for the player to find.
func _met(at: Dictionary) -> void:
	var ticked: Variant=progress.evaluation(str(at.step.owner),int(at.step.page)).get("ticked")
	for i in ticked.size() if ticked is Array else 0:
		if bool(ticked[i]) and not rows.has("%s %d %d"%[at.step.owner,at.step.page,i]):row(at.merged({"index":i},true)).control="met"

func _key() -> String:
	var step: Dictionary=progress.tracked()
	if step.is_empty():return "done"
	var filled: int=game.model.assemblies[step.owner].slots.values().filter(func(uid):return not str(uid).is_empty()).size()
	var state: Dictionary=progress.evaluation(str(step.owner),int(step.page))
	return str([step.owner,step.page,state.get("current",-1),state.get("ticked",[]),game.held_build(),game.selected_kind,filled,game.model.assemblies[step.owner].location])

## The current objective, looked at and then worked.
func _do(at: Dictionary) -> String:
	var owner: String=str(at.step.owner);var objective: Dictionary=at.objective
	var load: Dictionary=place.machine_load(at.step) if place.has_method("machine_load") else {}
	if not load.is_empty():
		probe("opens")
		return game.automation.suspend_at_station(load.build,load.station)
	var via: Dictionary=objective.get("via",{})
	var machine: String=str(objective.get("machine",via.get("machine","")))
	var command: String=str(objective.get("command",via.get("command",objective.get("op",""))))
	if machine.is_empty() or objective.get("op","")=="fit":return _by_hand(at)
	probe("opens")
	if place.fetching_first():
		var error:=_fetch_trip()
		if not error.is_empty():return error
		probe("in hand")
		error=await operate(owner,objective,machine,command)
		put_back();sync()
		return error
	_leads_away(at,machine,command)
	return await operate(owner,objective,machine,command)

## Everything the lit shelves ask for, taken as the player's E takes it.
func _fetch_trip() -> String:
	for take in 60:
		var sources: Array=place.pickup_sources()
		if sources.is_empty():return ""
		if not sources[0].has("bin"):return "no way to take "+str(sources[0])
		var kind: String=sources[0].bin
		var before: int=game.model.count_at(kind,"bin")
		game.components.collect(kind)
		if game.model.count_at(kind,"bin")==before:return "the lit shelf gives no "+kind
		sync()
	return "the trip's shelves stay lit"

## A walkway lever lit before the part that goes on from it is in hand: the player
## rides up and must come down again for it (coordinator, 2026-12-25).
func _leads_away(at: Dictionary, machine: String, command: String) -> void:
	if not looking or machine!="leg_rail" or not command.begins_with("gallery_") or command.ends_with(":stow"):return
	if not game.model.held_item().is_empty():return
	for later in at.step.definition.get("objectives",[]).slice(at.index+1):
		if later.get("op","")!="fit":continue
		for sid in later.get("slots",[]):
			var kind:=str(game.model.slot_definition(str(at.step.owner),sid).get("accepts",""))
			if kind.is_empty() or not _open(str(at.step.owner),sid) or place._carry(kind)=="equipment" or game.model.count_at(kind,"bin")<1:continue
			fault(at,"leads away","%s is lit before %s is fetched"%[command,kind]);return

## Hand work: a bench build is hung where the cue shows, a build is set in its seat,
## and pieces go in one at a time.
func _by_hand(at: Dictionary) -> String:
	var owner: String=str(at.step.owner)
	var error:=_make_room(at)
	if not error.is_empty():return error
	if str(game.model.assemblies[owner].location)=="loose":
		probe("opens")
		var station:=_lit_station(owner)
		return "no stand is lit for the %s: %s"%[owner,", ".join(game.stations.keys().filter(func(id):return str(id).begins_with("prep")).slice(0,3).map(func(id):return "%s '%s'"%[id,game.station_error(id,owner)]))] if station in ["","home"] else game.automation.suspend_at_station(owner,station)
	var open: Array=place.objective_slots(at.step).filter(func(sid):return _open(owner,sid))
	for sid in open:
		var spec: Dictionary=game.model.slot_definition(owner,sid)
		if not spec.has("assembly") or not _ready(owner,sid):continue
		probe("opens")
		var builds: Array=place._build_sources({spec.assembly:str(spec.get("milestone",""))})
		if builds.is_empty():return "no finished build for "+sid
		return stages._mount_cylinder(str(builds[0].build),owner,sid)
	work_page(owner,int(at.step.page),open)
	return "" if open.any(func(sid):return not _open(owner,sid)) else "nothing fits"+_why(owner,open)

## A lit build that is not the step's own stands in its way: it is taken where its cue
## then goes, the waiting rack's ghost or another stand.
func _make_room(at: Dictionary) -> String:
	var owner: String=str(at.step.owner)
	for turn in 4:
		var lit: Array=place.pickup_sources()
		if lit.is_empty():lit=place.placements()
		var wanted: Array=place.objective_slots(at.step).map(func(sid):return game.model.slot_definition(owner,sid).get("assembly",""))
		# A needed child may itself be occupying the long hold's stand.
		var waiting: bool = game.model.assemblies[owner].location=="loose"
		lit=lit.filter(func(found):return found.has("pickup") and found.pickup!=owner and (waiting or game.model.assemblies[found.pickup].definition not in wanted))
		if lit.is_empty():return ""
		var other: String=lit[0].pickup
		var blocked: String=game.equipment.busy_reason("build:"+other)
		if not blocked.is_empty():return blocked
		probe("opens")
		var station:=_lit_station(other)
		if station.is_empty() and not Rack.has(other):return "the %s is lit to be moved, and no place for it"%other
		var error: String=Rack.put(game,other) if station.is_empty() else _sent_home(other) if station=="home" else game.automation.suspend_at_station(other,station)
		if not error.is_empty():return error
		sync()
	return "builds keep being lit to be moved"

func _sent_home(build: String) -> String:
	var error: String=game.model.move_assembly(build,"held")
	return game.components.put_home(build) if error.is_empty() else error

## Where the held build's cue sends it ("home" for its first place), seen from where it is picked up.
func _lit_station(build: String) -> String:
	var station:="";var eyes: Transform3D=game.camera.global_transform
	_eye(game.bodies[build].global_position+Vector3(0,.3,1.3),game.bodies[build].global_position)
	var was: String=game.model.assemblies[build].location
	if not game.model.move_assembly(build,"held").is_empty():return ""
	var body: Node3D=game.bodies[build];var parent:=body.get_parent();var pose:=body.global_transform
	body.reparent(game);body.held=true;sync()
	for goal in place.placements():
		if goal.has("station") and station.is_empty():station=str(goal.station)
		if goal.has("home"):station="home"
	body.held=false;body.reparent(parent);body.global_transform=pose
	game.camera.global_transform=eyes
	game.model.move_assembly(build,was);sync()
	return station

## A supplied piece leaves its machine work undone, as a hand does: a strip is on but
## not wound, a knob in but not turned, an axle in but not driven.
func placed(owner: String, sid: String) -> void:
	super(owner,sid)
	var winder=stages._equipment("coil_winder")
	if winder!=null:
		if winder.coils.has(owner):
			for layer in winder.LAYERS:
				if sid==winder.coils[owner][layer]:winder._set_turns(owner,layer,0.0)
		for lock in winder.locked.get(owner,[]):
			if sid==lock.knob:winder._set_lock(owner,lock.name,0.0)
	var threads=stages._equipment("thread_wind")
	if threads!=null and threads.home.get(owner+"."+sid,0.0)>0.0:threads.home[owner+"."+sid]=0.0;threads._draw(owner+"."+sid)
	var crank=stages._equipment("engine_crank")
	if crank!=null and crank.engines.has(owner):
		var spec: Dictionary=crank.engines[owner].spec
		if sid==spec.knob.back():crank.engines[owner].made={}
		elif sid in spec.throat:for move in ["throttle","let_go"]:crank.engines[owner].made.erase(move)
	var ram=stages._equipment("knee_ram")
	if ram!=null and sid==ram.SLOT and ram.rams.has(owner):ram.rams[owner].driven=0.0

## (machine, command) -> the stage runner's own work for it.
func operate(owner: String, objective: Dictionary, id: String, command: String) -> String:
	var m: Node=stages._equipment(id)
	if drive_hands and looking:
		if id=="seat_work" and not command.begins_with("sit_") and command!="floor":
			return await _stroke(m,command,Motion.ROWS[m.moves[command].action])
		if id=="pedal_bench" and command!="rack":
			return await _stroke(m,command,Motion.ROWS[Motion.PEDALS[command]])
		if id=="thread_wind":
			for action in m.manual_control_actions(objective):
				var key: String = action.trim_prefix("wind:")
				var error := await _stroke(m,action,Motion.ROWS.fitted_thread,m.places[key].spec.turns)
				if not error.is_empty():return error
			return ""
	var verb:=command.get_slice(":",0);var arg:=command.trim_prefix(verb+":")
	match id:
		"service_crane":
			# Perform the manual roll before boarding. The crane still checks
			# the actual plate attitude and runs its normal pickup and drop.
			if command=="ride_call" and objective.get("task","") in ["frame_side_r","frame_side_l"]:
				var stands: Node=stages._equipment("work_stands")
				stands.set_pose(objective.task+"_pad",stands.plate_pickup(objective.task))
			return await _ride(m,command)
		"floor_hoist":
			var error: String=m.request("unhook:"+m.load_uid)
			# Rolled off for the next part.
			if error.is_empty():m._stand(m._home(m.data.home))
			return error
		"chest_lift":
			if command not in ["up","down"]:return "unknown chest lift command "+command
			var error: String=game.equipment.control_error(m,command)
			if error.is_empty():stages.supply_chest_height(m,command)
			return error
		"foot_jig":
			if verb in ["clamps","toe"]:return stages.command(m,verb)
			return stages.jog(m,verb+("+" if int(m.COMMAND_DIRECTION[command])>0 else "-"))
		"foot_carrier":return stages.jog(m,verb+("+" if int(m.COMMAND_DIRECTION[command])>0 else "-"))
		"hip_rig":
			if verb!="fasten":return stages.command(m,command)
			Staging.fill(game,owner,objective.slots);return ""
		"module_supports":return stages._commands(m,["jaw:0","jaw:1","jaw:2","jaw:3"]) if command=="close_jaws" else stages.command(m,command)
		"workshop_access":return stages.gantry_front(command.get_slice("_",0),command.ends_with("_open"))
		"leg_rail":return _leg_rail(m,verb,arg)
		"shin_latches":return stages._shut_latches(owner)
		"captive_controls":return m.request(arg)
		"knee_ram":m.rams[arg].driven=m.PROUD;return ""
		"ring_catch":
			if command=="pull":
				# Turned round to see the pull knob, it is turned back for the landing.
				stages._equipment("work_stands").set_pose(m.rings[owner].stand,Basis(Vector3.UP,-3*PI/4))
				m.pull(owner,1.0)
				m.physics(.2)
			else:
				# A chamber's page has its finished rings turned level.
				stages._equipment("work_stands").set_pose(m.rings[m._frames().pairs.get(owner,owner)].stand,Basis.IDENTITY)
			return ""
		"pump_drive":
			if command=="invert":m._invert(owner)
			else:m.turn(m._pump(owner),command,1.0)
			return ""
		"core_clamps":
			m.swing = 0 if command=="press" else 1
			m.lift = m.swing
			if command=="press":m.press_lid()
			m._pose()
			return ""
		"core_controls":
			m.finish(owner+":"+objective.completed_by.turned)
			return ""
		"armour_drive","hatch_drive","cockpit_bench","intake_drive","hub_drive","cup_tools","socket_fork","left_hub_drive","left_cup_tools","left_socket_fork","mount_latch","seat_work","pedal_bench","cockpit_work","head_hoist","eye_drive","second_drive","range_drive","finger_drive":
			if command=="shelve":
				var error := _sent_home(owner)
				if not error.is_empty():return error
				if not m.stored():return "The build missed its shelf"
			if id=="armour_drive" and m.recipes.get(owner,{}).has("sling"):
				var sling: Dictionary=m.recipes[owner].sling
				var hoist: Node3D=m.hoist
				var apex: Vector3=m._apex(owner)
				if command==sling.hook:
					# Line up over the straps before attachment. Leaving the hoist
					# at its parking spot stretches the straps across the hall.
					hoist.height=apex.y
					hoist._stand(Transform3D(Basis.IDENTITY,Vector3(apex.x,0,apex.z+hoist.data.reach)))
					hoist._pose()
					if hoist._depth(hoist.global_transform)>0:return "hoist blocked by "+str(hoist._met)
				if command in [sling.raised,sling.release]:
					# Raising the frame, not just completing the pump objective,
					# opens the space where the three skins go.
					var lift:=.50 if command==sling.raised else 0.0
					var blocked: String=hoist._in_the_way(hoist.global_transform,apex.y+lift-hoist.height)
					if not blocked.is_empty():return blocked
					hoist.height=apex.y+lift
					hoist._pose()
					if command==sling.raised:return ""
				if command in [sling.hook,sling.release]:
					var error: String=m._hook_error(owner,command)
					if not error.is_empty():return error
					sync()
					probe("at the hook")
			# A page may work a piece of another build: the strap on the waist's page is the chest's.
			var whose: String=objective.get("completed_by",{}).get("owner","@self")
			m.work(owner if whose=="@self" else whose,command)
			return ""
		"chamber_frames","engine_head":
			if command in ["away","clear"] or command.ends_with("_off"):return await _held(stages._equipment("service_crane"),KEY_SPACE,func():return m.manual_proves({"owner":owner,"turned":command}))
			return await _turned_over(m)
		"chamber_valve":
			m.turn(owner,1.0)
			m.physics(0.0)
			return ""
		"fuel_plug","axle_nut","engine_frame":
			m.work(owner,command)
			return ""
		"bell_bed","bell_bed_2":
			m.set_stage(command)
			return ""
		"bell_turnover","bell_turnover_2":return await _bell_axis(m,command)
		"bell_table","bell_table_2":
			if command=="fill":m.flask.supply()
			return ""
		"engine_bed":
			m.supply(command != m.OUT)
			return ""
		"chamber_build":
			m.turn(owner,1.0)
			m.physics(0.0)
			return ""
		"band_handle":
			m.turn(owner,1.0 if command=="open" else 0.0)
			return ""
		"engine_crank":
			if command=="index":return stages.index_engine()
			m._turn_to(owner,TAU if m.MOVES[command].to>0 else 0.0)
			return ""
		"coil_winder":
			if owner=="power_core":
				for plug in m.locked:
					if (plug=="core_cap")== (command=="lock_cap"):m.seat_locks(plug,1.0)
				return ""
			if command=="wind_outer":Staging.fill(game,owner,objective.slots)
			if command.begins_with("wind_"):m._set_turns(owner,command.trim_prefix("wind_"),m.TURNS)
			else:
				for lock in m.locked.get(owner,[]):m._set_lock(owner,lock.name,1.0)
			return ""
		"dock_gauge":
			m.supplied_command(command)
			return ""
		"thread_wind":
			for key in m.manual_effect(objective).keys().map(func(state):return str(state).trim_prefix("wound:")):
				var error: String=game.equipment.control_error(m,"wind:"+key)
				if not error.is_empty():return error
				m.supplied(m.places[key].owner,key.get_slice(".",1))
			game.model.changed.emit()
			return ""
		"line_couplings":
			# An end at a time: the ones still to join stay lit.
			var ends: Array=m.manual_control_actions(objective)
			for end in ends:
				var error: String=m.request(end)
				if not error.is_empty():return end+": "+error
				sync()
				if end!=ends.back():probe("one in")
			return ""
		"core_guide":return stages._commands(m,["bolt:0","bolt:1","bolt:2","bolt:3"]) if command=="secure_bolts" else stages.command(m,command)
		"backpack_hinge":
			# What the page lights, in its order: a ridden pack asks nothing of the crane.
			return stages._commands(m,m.manual_control_actions(objective))
	if command=="fasten":
		for sid in objective.slots:
			var error: String=m.request("fasten:"+sid)
			if not error.is_empty():return error
		return ""
	return m.request(command) if verb=="release" else stages.command(m,command)

func _leg_rail(rail: Node, verb: String, arg: String) -> String:
	var side:="right" if str(current().step.chapter.id).begins_with("right") else "left"
	match verb:
		"carriage":return stages.jog(rail,"carriage-" if arg=="lower" else "carriage+")
		"support":return stages.tail_stroke(rail,{"under":"in","away":"away","open":"open"}[arg])
		"gallery_l","gallery_r":return stages.gallery_to(rail,verb,{"stow":0,"low":1,"high":2}[arg])
		"headstock":return stages.head_stroke(rail,arg)
		"clamps":return stages.grab_next_leg(rail) if arg=="grab_right" else stages.command(rail,"clamps")
		"lift":return stages.jog(rail,"lift+" if arg=="up" else "lift-")
		"roll":return stages.jog(rail,"roll+" if arg=="180" else "roll-")
		"table":return stages.index_to(rail,{"hip":rail.spec.lanes[side],"build":rail.spec.station_x,"park":rail.spec.lanes.parking}[arg])
		"travel":return stages.jog(rail,"travel+" if arg=="bay" else "travel-")
		"rise":return stages.seat_leg(rail)
		"lower":return stages.jog(rail,"rise-")
	return "no way to work leg_rail "+verb

## A ridden trip with the ride's own console and magnets, and its glides on the player's held
## keys. Only the open flight between them is skipped: the crane ride cases fly it.
func _ride(crane: Node, command: String) -> String:
	var ride: Node3D=crane.ride
	var error:=""
	match command:
		"ride_call":
			# The console brings the player aboard, with their own eyes back.
			var eyes: Transform3D=game.camera.transform
			_eye(crane.teleporter.to_global(Vector3(0,1.75,0)),crane.console_hand.global_position)
			error=ride.request("teleport")
			game.camera.transform=eyes
			await _ticks(3)
			return error
		"ride_pickup":
			ride.hook=ride._pickup_beam().origin+Vector3.UP*.3
			await _aboard(ride)
			error=await _held(crane,KEY_C,func():return ride.docked())
			# A frame that comes with the hook is still on its way down round the load.
			for tick in 600:
				if ride.engage_error()!="Wait for the frame":break
				await _ticks(1)
			return error
		"ride_engage":
			error=ride.engage_error()
			if error.is_empty():ride._attach()
			return error
		"ride_carry":
			error=await _held(crane,KEY_SPACE,func():return ride.phase=="fly")
			if not error.is_empty():return error
			ride.load_frame.origin=ride.landing().origin
			crane._refresh();await _aboard(ride)
			return ""
		"ride_land","ride_seat":
			# A guided receiver (the core's) takes the same held C on to its seat.
			var guide: Node=crane._guide()
			return await _held(crane,KEY_C,func():return crane.station=="receiver" and not crane.raised and crane.motion.is_empty() and not (guide!=null and guide.has_method("ride_drives") and guide.ride_drives()))
		"ride_release":
			error=ride.release_error()
			if not error.is_empty():return error
			ride._release()
			return await _held(crane,KEY_SPACE,func():return ride.phase=="fly")
		"ride_clear":
			ride.hook=ride.clear_beam().origin
			await _aboard(ride)
			return "" if ride.clear() else "the hook is still over the work"
	return "no way to ride "+command

## Supply each control stop separately. The real pin strokes, interlocks
## and return stay in bell_turnover_test.
func _bell_axis(frame: Node, command: String) -> String:
	var crane: Node = stages._equipment("service_crane")
	if command=="clear":return await _held(crane,KEY_SPACE,frame.clear_of_bed)
	if command=="grip":
		frame.grip = 1.0
		frame.refresh_rig()
		return ""
	if command=="roll":
		var error := await _held(crane,KEY_SPACE,frame.turn_ready)
		if not error.is_empty():return error
	var at: Vector3 = frame.ride.load_frame*frame.pivot
	frame.set(command,1.0)
	if command=="slew":frame.notch = 1
	frame.ride.load_frame = frame._turned(Vector3(frame.roll,frame.slew,frame.rake),at)
	crane._refresh()
	return ""

## The load up on held Space to where it may turn, and over with the button held.
func _turned_over(frames: Node) -> String:
	var crane: Node=stages._equipment("service_crane")
	var error: String=await _held(crane,KEY_SPACE,func():return frames.turn_ready())
	if not error.is_empty():return error
	probe("up")
	frames.kit_rate(frames.BUTTON,1.0)
	Engine.time_scale=4
	for tick in 900:
		if frames.over==1.0 or not frames.blocked_reason.is_empty():break
		await game.get_tree().physics_frame
	Engine.time_scale=1
	frames.kit_rate(frames.BUTTON,0.0)
	return "" if frames.over==1.0 else "the load does not turn over: "+frames.blocked_reason

## The rider stands on the deck where the skipped flight ends.
func _aboard(ride: Node3D) -> void:
	ride.velocity=Vector3.ZERO;ride._pose()
	await _ticks(2)
	game.player.global_position=ride._deck_world()+Vector3(0,.05,0);game.player.velocity=Vector3.ZERO
	await _ticks(2)

## A key held at the platform's open controls until `done`, on the game's own ticks, four
## times as fast and with the aim and cues resting.
func _held(crane: Node, key: int, done: Callable) -> String:
	var ride: Node3D=crane.ride
	# A picture taken on the way leaves the player where it was taken from.
	if ride.rider()==null:await _aboard(ride)
	var cap: Vector3=ride.operate_cap.global_position
	_eye(game.player.global_position+Vector3.UP*EYE,cap)
	var error: String=ride.controls_ui.open()
	if not error.is_empty():return "the platform's controls do not open: "+error
	game.scripted_controls[key]=true
	Engine.time_scale=4;game.set_process(false)
	var finished:=false
	for tick in 1500:
		finished=done.call()
		if finished or not ride.controls_ui.is_open:break
		await game.get_tree().physics_frame
	Engine.time_scale=1;game.set_process(true)
	game.scripted_controls[key]=false
	ride.controls_ui.shut()
	return "" if finished else "held %s does not finish: %s %s"%["Space" if key==KEY_SPACE else "C",ride.blocked_reason,crane.blocked_reason]

func _ticks(count: int) -> void:
	for tick in count:await game.get_tree().physics_frame

## The cue runner enables this only on the four trial chapters. As with the
## bench cases, reaching a viewpoint is staging. Never credit a failed grip
## by supplying it. The seated modal and carry trips have separate drivers.
var drive_hands := false
const HandInput = preload("res://tests/kit/hand_input.gd")
const Motion = preload("res://scripts/hand_motion.gd")

func _stroke(machine: Node, action: String, row: Dictionary, turns := 0.0) -> String:
	var driver := HandInput.Driver.new(game)
	var entries: Array = machine.controls().filter(func(e):return e.action==action)
	if entries.is_empty():return "no grip for "+action
	var point: Vector3 = entries[0].point
	var was: Transform3D = game.camera.global_transform
	var feet := Vector3.INF
	for eye in _stands(point):
		_eye(eye,point)
		# A thread's grip faces the eye. Re-read it after changing sides.
		var offered: Array = machine.controls().filter(func(e):return e.action==action)
		if offered.is_empty():continue
		_eye(eye,offered[0].point)
		game.automation.refresh_target()
		if game.target.get("controller")==machine and game.target.get("action")==action and game.targeting.press_error().is_empty():
			feet = eye-Vector3.UP*EYE
			point = offered[0].point
			break
	_camera(was)
	if not feet.is_finite():return "no floor aim for "+action
	await driver.stage_aim(action,point,feet+Vector3.UP*.025,2)
	driver.look(point)
	if game.target.get("controller")!=machine or game.target.get("action")!=action:return "lost aim at "+action
	var axis: Vector2 = machine._direction(action) if machine.equipment_id=="pedal_bench" else Vector2.ZERO
	await HandInput.perform(driver,row,axis,turns)
	print("HAND ",machine.equipment_id," ",action)
	return ""
