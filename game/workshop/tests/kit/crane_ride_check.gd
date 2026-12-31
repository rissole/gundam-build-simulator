extends "res://tests/kit/rig_input_section.gd"
## Shared by the crane ride clearance cases (crane_ride_clearance_test,
## crane_ride_hip_frame_test, crane_ride_hip_waist_test, crane_ride_legs_test,
## crane_ride_right_leg_test): a
## ridden route's platform sweep where its glides end, and a ride flown end to
## end with the ride's own swept moves as held keys fly it. Each case starts
## from its own stage's fixture, so every route is judged in its own world.
## Flight step, metres: a held key's step at full speed, coarser for time.
## Each step is swept; the world stands still while the hook flies, so a
## frame passes only every STEPS_PER_FRAME steps.
const STEP := .15
const STEPS_PER_FRAME := 4
## Empty flights cross at this height.
const CRUISE := 7.5
var crane: Node
var ride: Node3D

func bind() -> void:
	crane=game.equipment.get_equipment("service_crane");ride=crane.ride

func _raised(beam: Transform3D) -> Transform3D:
	var from:=beam;from.origin+=Vector3.UP*.3
	return from

## The platform's own sweep (crane_ride._platform_sweep, as the glides run it)
## over the last 0.3 m of the dock glide (the beam on the lifting points, the
## empty spreader bar under the hook) and of the landing glide (the start of
## the final approach), and to the seat, which the crane's own final approach
## reaches without sweeping the platform. A deck wholly beyond a wall touches
## nothing there, so each end also has to be inside the hall (the right arm's
## store, 2026-12-26). Between landing and seat: ways_clear.
## End -> why it is blocked ("" clear).
func route_ends(key: String) -> Dictionary:
	var keep: String=crane.task;var held: Dictionary=crane.endpoints.duplicate(true);var station: String=crane.station;var phase: String=ride.phase
	crane._select_route(key);crane.station="source";ride._configure_route()
	ride.phase="dock"
	var pickup: Transform3D=crane._station_beam("source",false)
	var ends: Dictionary={"pickup":ride._platform_sweep(_raised(pickup),pickup)}
	ride.phase="approach"
	var landing: Transform3D=crane._load_beam(ride.landing())
	ends["landing"]=ride._platform_sweep(_raised(landing),landing)
	var seat: Transform3D=crane._station_beam("receiver",false)
	ends["seat"]=ride._platform_sweep(_raised(seat),seat)
	for end in [["pickup",pickup],["landing",landing],["seat",seat]]:
		if ends[end[0]].is_empty() and not hall().encloses(ride.bounds_at(end[1])):ends[end[0]]="the platform hangs outside the hall's walls"
	ride.phase=phase
	_back(keep,station,held)
	return ends

## Where the next pieces go up under the hook, the manual has the rider fly it off first. The platform shows where, any
## place as far off will do, and its deck stands on the floor there.
func flown_clear(trip: String, rise := 2.6) -> void:
	var row: Dictionary=game.manual_placement_guidance.current_objective(game.manual_progress.tracked())
	expect(row.get("command","")=="ride_clear" and crane.command_label("ride_clear",trip)=="Fly clear of the chest lift",trip+": the page has the hook flown off: "+str(row).left(120))
	expect(not crane.manual_control_entries(row).is_empty(),trip+": and a control for it is lit")
	await board();await frames(2)
	expect(ride.ghost.visible and ride.ghost.global_position.distance_to(ride._deck_transform(ride.clear_beam()).origin)<.01,trip+": the platform's ghost stands where it goes")
	var to: Vector3=ride.clear_beam().origin
	if not await fly_legs([[Vector3(ride.hook.x,to.y+rise,ride.hook.z),"the empty rise"],[Vector3(to.x,to.y+rise,to.z),"the empty way off"],[to,"the empty way down to the floor"]],trip+" ride: "):return
	expect(ride.clear() and not ride.ghost.visible and ride._deck_world().y<.08,trip+": clear, on the floor: "+str(ride._deck_world()))
	ride.controls_ui.shut();await frames(3)

## Held C flies a landing on the crane's own last two route legs, up to 24 m,
## and there the game sweeps only the load and its rigging, and not against the
## leg rig: the right arm's trip drove its spreader and hook block through the
## rig's foot clamp (2026-12-26). Sweeps both legs with everything that moves,
## against everything that stands, until the seat's own mating contacts.
const MOVING := ["load","spreader","hanger","rider"]
func way_down() -> String:
	var last: int=crane.route.size()-1
	var blocked: Array[String]=[]
	for part in MOVING+["platform and hook block"]:
		for leg in [last-2,last-1]:
			var from: Transform3D=crane.route[leg];var to: Transform3D=crane.route[leg+1]
			var error: String=_part_sweep(part,from,to) if part in MOVING else ride._platform_sweep(crane._load_beam(from),crane._load_beam(to))
			if error.is_empty():continue
			blocked.append("the "+part+", "+("along to the approach" if leg==last-2 else "down to the seat")+": "+error);break
	return "; ".join(blocked+guide_faults())

## A guide takes its load on from where the crane sets it down, and the hook goes with it: what is in the way of the
## hanger, the rider and the platform on each stretch between the guide's stops, its rig folding at the first. The
## guide's own drive sweeps the load and the rig. The world stands still, so the way back is the same way. Empty for
## a trip that ends where the crane sets its load down.
func guide_faults() -> Array[String]:
	var faults: Array[String]=[]
	var guide=crane._guide()
	if guide==null or not guide.has_method("ride_drives"):return faults
	var stop: float=guide.spec.capture
	var ignored: Array[RID]=[ride.body.get_rid(),game.player.get_rid()]
	ignored.append_array(crane.load_geometry().rids)
	ignored.append_array(game.leg_layout.blockout.rids_for_groups(["crane_bridge"]))
	for stretch in [[0.0,stop,0,0,"on the guide's way to its first stop"],[stop,stop,0,1,"as the guide's rig folds"],[stop,float(guide.spec.travel),1,1,"on the guide's way in to the seat"]]:
		for part in ["hanger","rider","platform"]:
			var at:=func(_frame: Transform3D,p: float) -> Array:return _hung(part,Transform3D.IDENTITY,guide.beam_pose(guide.load_pose(lerpf(stretch[0],stretch[1],p)),lerpf(stretch[2],stretch[3],p)))
			assert(not at.call(Transform3D.IDENTITY,0.0).is_empty())
			var error: String=EquipmentRegistry.Motion.sweep(crane,[{"shapes_at":at,"margin":.001}],maxi(20,ceili((stretch[1]-stretch[0])/.04)),func(_p: float) -> Transform3D:return Transform3D.IDENTITY,ignored).get("error","")
			if not error.is_empty():faults.append("the "+part+" "+stretch[4]+": "+error)
	return faults

## Within this of its seat a load mates with its receiver, as in the crane's own sweep.
const MATING := .30
func _part_sweep(part: String, from: Transform3D, to: Transform3D) -> String:
	return _part_hit(part,from,to).get("error","")

func _part_hit(part: String, from: Transform3D, to: Transform3D, past: Array[RID] = []) -> Dictionary:
	var ignored: Array[RID]=[ride.body.get_rid(),game.player.get_rid()]
	ignored.append_array(past)
	ignored.append_array(crane.load_geometry().rids)
	ignored.append_array(game.leg_layout.blockout.rids_for_groups(["crane_bridge"]))
	if crane._adapter()!=null:ignored.append_array(crane._adapter().sweep_exclusions(from,to))
	var seated: Array[RID]=ignored.duplicate();seated.append_array(crane.excluded)
	if crane.receiver_support.is_empty():seated.append(crane.receiver_mating_body().get_rid())
	else:seated.append_array(crane._receiver_station().hardware)
	var group: Dictionary={"shapes":crane.load_geometry().shapes,"margin":.001} if part=="load" else {"shapes_at":func(frame: Transform3D,_p: float) -> Array:return _hung(part,frame),"margin":.001}
	var contacts:=_mating_exclusions(part,ignored,seated)
	var hit:=EquipmentRegistry.Motion.sweep(crane,[group],MotionSweep.steps(from,to,4.0,.04),func(p: float) -> Transform3D:return from.interpolate_with(to,p),ignored,PhysicsLayers.ALL,contacts)
	if not hit.is_empty():hit["exclusions"]=contacts
	return hit

func _mating_exclusions(part: String, ignored: Array[RID], seated: Array[RID]) -> Callable:
	return func(frame: Transform3D) -> Array[RID]:
		if crane.config.spec.get("flange_shoes",false):
			# The load (only) mates throughout the final stroke in the bore.
			return seated if part=="load" and frame.origin.distance_to(crane.receiver_pose.origin)<=crane.approach_offset.length()+.001 else ignored
		return seated if frame.origin.distance_to(crane.receiver_pose.origin)<MATING else ignored

## One part of what hangs from the hook with the load at `frame`, as world shapes.
func _hung(part: String, frame: Transform3D, beam: Transform3D = crane._load_beam(frame)) -> Array[Dictionary]:
	var deck: Transform3D=ride._deck_transform(beam)
	var result: Array[Dictionary]=[]
	match part:
		"spreader":
			if crane._adapter()!=null:result.append_array(crane._adapter().rig_solids(frame,0))
			elif crane.config.spec.has("spreader_points"):result.append_array(crane.rig_solids(frame))
			else:result.append(_box(crane.rig_size,beam.translated(crane.rig_bar.position)))
		"hanger":
			for mesh in ride.root.get_node("Hanger").find_children("*","MeshInstance3D",true,false):
				var at: Transform3D=ride.root.global_transform.affine_inverse()*mesh.global_transform
				var bounds: AABB=mesh.mesh.get_aabb()
				result.append(_box(bounds.size*at.basis.get_scale(),deck*Transform3D(at.basis.orthonormalized(),at*bounds.get_center())))
		"rider":
			# Anywhere on the deck, inside its rails.
			var tall: float=MotionSweep.local_bounds(game.player.find_children("*","CollisionShape3D",true,false)[0].shape).size.y
			var inside: float=2*(ride.DECK_HALF-.12)
			result.append(_box(Vector3(inside,tall,inside),deck*Transform3D(Basis.IDENTITY,ride.platform.position+Vector3.UP*(tall/2+.02))))
		"platform":
			MotionSweep.collect_shapes(ride.body,ride.body.global_transform.affine_inverse(),result)
			for entry in result:entry.world=deck*entry.transform
	return result

func _box(size: Vector3, at: Transform3D) -> Dictionary:
	var shape:=BoxShape3D.new();shape.size=size
	return {"shape":shape,"world":at}

## The hall between the inner faces of its walls.
func hall() -> AABB:
	var shell: Dictionary=preload("res://scripts/hangar_layout.gd").layout().workshop.shell
	var size: Vector3=AssemblyRuntime.vec(shell.size)-Vector3(shell.wall,0,shell.wall)
	var middle: Vector3=AssemblyRuntime.vec(shell.center)
	return AABB(Vector3(middle.x-size.x/2,-1,middle.z-size.z/2),Vector3(size.x,size.y+1,size.z))

## Completes stages as the game does, and has `judge` look at each load before the crane lifts it: the world
## stands then as it does for the player, the lift at its height and the parts before it in their places.
class Flown extends "res://scripts/build_stages.gd":
	var crane: Node
	var judge: Callable
	## The trips on the pages of the stage at hand.
	var listed: Array=[]
	func command(controller: Node, action: String) -> String:
		if controller==crane and action=="up" and crane.ride.ridden(crane.task) and crane.station=="source":judge.call(crane.task)
		return super(controller,action)
	## Pieces supplied straight into their slots: those before a crane's load go in first, then its trip is judged.
	func _fill(owner: String, permitted: Array = []) -> void:
		for index in permitted.size():
			if not str(game.model.assemblies[owner].slots.get(permitted[index],"-")).is_empty():continue
			for key in crane.tasks:
				var spec: Dictionary=crane.tasks[key]
				if spec.owner!=owner or spec.get("slot","")!=permitted[index] or not crane.ride.ridden(key):continue
				if index>0:super(owner,permitted.slice(0,index))
				judge.call(key)
		super(owner,permitted)
	## A load supplied without the crane's flight: judged on the trip the player would fly it by. The trial ball
	## leaves one cradle for either shoulder: then the stage's own page says which.
	func _carry(id: String, from: String, to: String, station: bool = false) -> String:
		var flown: Array=crane.tasks.keys().filter(func(key):
			var spec: Dictionary=crane.tasks[key]
			return spec.get("load_uid","")==id and spec.get("source_support","")==from and crane.ride.ridden(key))
		var own: Array=flown.filter(func(key):return key in listed)
		for key in (flown if own.is_empty() else own):judge.call(key)
		return super(id,from,to,station)

## The crane as it was before another trip was looked at. Selecting a route stows the magnets: what it held is held again.
func _back(task: String, station: String, held: Dictionary) -> void:
	crane._select_route(task);crane.station=station;crane.endpoints=held
	ride._configure_route();crane._refresh()

## What is in the way of the hanger, the rider and the platform on a trip, in the world as it stands: at the
## ends and on the two legs down. The load is swept as it flies. Empty when clear.
func rider_faults(key: String) -> Array[String]:
	var faults: Array[String]=[]
	var stops: Dictionary=route_ends(key)
	for stop in stops:
		if not stops[stop].is_empty():faults.append("the platform at its "+stop+": "+stops[stop])
	var keep: String=crane.task;var held: Dictionary=crane.endpoints.duplicate(true);var station: String=crane.station;var phase: String=ride.phase
	crane._select_route(key);crane.station="source";ride._configure_route();ride.phase="approach"
	var last: int=crane.route.size()-1
	# Up off the pickup, as held Space does it: the load leaves its stand, and platform and rider rise beside it.
	for leg in ride._lift_through():
		var from: Transform3D=crane.route[leg];var to: Transform3D=crane.route[leg+1]
		for part in ["load","rider","platform"]:
			var error: String=crane._sweep(from,to,leg==0) if part=="load" else ride._platform_sweep(crane._load_beam(from),crane._load_beam(to)) if part=="platform" else _part_sweep(part,from,to)
			if not error.is_empty():faults.append("the "+part+" on the way up: "+error)
	for leg in [last-2,last-1]:
		var from: Transform3D=crane.route[leg];var to: Transform3D=crane.route[leg+1]
		for part in ["load","hanger","rider","platform"]:
			var error: String=crane._sweep(from,to) if part=="load" else ride._platform_sweep(crane._load_beam(from),crane._load_beam(to)) if part=="platform" else _part_sweep(part,from,to)
			if not error.is_empty():faults.append("the "+part+(" on the way to the approach: " if leg==last-2 else " on the way down: ")+error)
	faults.append_array(guide_faults())
	ride.phase=phase
	_back(keep,station,held)
	return faults

## The best side for a trip's platform in the world as it stands, [turn, offset] about its load: the clear place
## with the most clear places round it, near the usual 2.6 m. Empty when no side is clear.
func clear_side(key: String) -> Array:
	var route: Dictionary=ride.spec.routes[key]
	var side: Array=route.side;var offset: float=route.offset
	var fine:={}
	for turn in range(0,360,10):
		for out in range(22,39,2):
			route.side=[sin(deg_to_rad(turn)),0,-cos(deg_to_rad(turn))];route.offset=out*.1
			if route_ends(key).values().all(func(error):return error.is_empty()) and rider_faults(key).is_empty():fine[Vector2i(turn,out)]=true
	var best:=[];var most:=-INF
	for at in fine:
		var room: float=-absf(at.y-26)*.15
		for turn in [-20,-10,0,10,20]:
			for out in [-4,-2,0,2,4]:
				if fine.has(Vector2i(posmod(at.x+turn,360),at.y+out)):room+=1
		if room>most:most=room;best=[at.x,at.y*.1]
	route.side=side;route.offset=offset
	if not best.is_empty():
		route.side=[sin(deg_to_rad(best[0])),0,-cos(deg_to_rad(best[0]))];route.offset=best[1]
	return best

## The trips judged as their stages complete, from the chest's base to its flight onto the waist.
const JUDGED := ["chest_base","chest"]
func judged(sequence: Array) -> Array:return sequence.slice(sequence.find(JUDGED[0]),sequence.find(JUDGED[1])+1)
## The crane trips of those stages' manual chapters.
func judged_trips(sequence: Array) -> Array:return stage_trips(judged(sequence))
func stage_trips(wanted: Array) -> Array:
	var trips:=[]
	for chapter in game.manual_progress.chapters():
		if chapter.id not in wanted:continue
		for step in chapter.steps:
			for row in step.definition.get("objectives",[]):
				var trip: String=row.get("task","")
				if crane.tasks.has(trip) and trip not in trips and ride.ridden(trip):trips.append(trip)
	return trips

## Every listed route is clear at its ends, except the `known` ones (route end
## -> why), which must still be blocked, so the list only shrinks. Run with
## the crane parked.
func ends_clear(keys: Array, world: String, known: Dictionary = {}) -> void:
	var blocked: Array[String]=[]
	for key in keys:
		expect(ride.ridden(key),key+" is ridden")
		if not ride.ridden(key):continue
		var ends: Dictionary=route_ends(key)
		for end in ends:
			var name: String=key+" "+end
			if known.has(name):expect(not ends[end].is_empty(),name+" is clear now: drop it from KNOWN")
			elif not ends[end].is_empty():blocked.append(name+": "+ends[end])
	expect(blocked.is_empty(),"in the "+world+" world, ridden platforms are clear at their pickup, landing approach and seat: "+"; ".join(blocked))

## Every listed trip's way down (way_down) is clear, except the `known` ones,
## which must still be blocked. Run with the crane parked.
func ways_clear(keys: Array, world: String, known: Array = []) -> void:
	var keep: String=crane.task;var held: Dictionary=crane.endpoints.duplicate(true);var station: String=crane.station;var phase: String=ride.phase
	var blocked: Array[String]=[]
	for key in keys:
		crane._select_route(key);crane.station="source";ride._configure_route();ride.phase="approach"
		var found: String=way_down()
		if key in known:expect(not found.is_empty(),key+"'s way down is clear now: drop it from the known list")
		elif not found.is_empty():blocked.append(key+": "+found)
	ride.phase=phase
	_back(keep,station,held)
	expect(blocked.is_empty(),"in the "+world+" world, held C lands ridden loads clear of everything: "+"; ".join(blocked))

## Every ridden trip's ghost hangs in the landing zone over its receiver, from the lift on, whatever its
## route's number of points: the arm rig's hung over its own pickup, 18 m away (2026-12-26). A load whose
## route never hangs over its seat goes in from the front instead (an arm into its shoulder, the front thigh
## plate under the hip), as does one with a dock_fork (a cradle under the chest's floor): its ghost hangs
## there, before the way in. Run with the crane parked.
const WAY_IN := 7.0
func from_the_front() -> bool:
	var seat: Vector3=crane.route.back().origin
	return crane.config.spec.has("dock_fork") or not crane.route.slice(1,-1).any(func(at):return ride._flat(at.origin,seat)<=ride.OVER_RECEIVER and at.origin.y>seat.y)

func ghosts_over_receivers() -> void:
	var keep: String=crane.task;var held: Dictionary=crane.endpoints.duplicate(true);var station: String=crane.station
	var off: Array[String]=[];var front: Array[String]=[]
	for key in crane.tasks.keys().filter(func(key):return ride.ridden(key)):
		crane._select_route(key);crane.station="source";ride._configure_route()
		var at: Vector3=ride.landing().origin;var seat: Vector3=crane.route.back().origin
		var flat: float=ride._flat(at,seat)
		if from_the_front():
			front.append(key)
			if flat>WAY_IN:off.append(key+" %.1f m in front"%flat)
		elif flat>ride.OVER_RECEIVER or at.y<seat.y:off.append(key+" %.1f m beside, %.1f m over"%[flat,at.y-seat.y])
	_back(keep,station,held)
	print("GHOSTS from the front ",front)
	expect(off.is_empty(),"every ridden load's ghost hangs over its receiver: "+", ".join(off))

## Held keys take the hook or the load to `goal`, as the platform controls send them.
func drive_to(goal: Vector3, near: float = .15) -> bool:
	for i in 2400:
		var at: Vector3=ride.load_frame.origin if crane._crane_owned() else ride.hook
		var left: Vector3=goal-at
		if left.length()<near:break
		# Let go in time to stop there.
		var way: Vector3=(left-ride.velocity*.4).limit_length(1.0)
		ride.drive(way,1.0/60)
		if not ride.blocked_reason.is_empty():break
		if i%4==3:keep_aboard();await frames(1)
	for i in 60:
		if not ride.velocity.is_zero_approx():ride.drive(Vector3.ZERO,1.0/60)
	keep_aboard();await frames(2)
	return ((ride.load_frame.origin if crane._crane_owned() else ride.hook) as Vector3).distance_to(goal)<near*3

## The load's ghost is over the receiver at once, and the lamps, its green and
## held C act there, flown there by the controls.
func lands_at_ghost(label: String) -> bool:
	var goal: Vector3=ride.landing().origin
	expect(ride.ghost.visible and ride.load_ghost.global_position.distance_to(goal)<.01 and not ride.ghost_ready and ride.lamp_state=="off",label+"the ghost waits over the receiver: "+str(ride.load_ghost.global_position))
	expect(await drive_to(Vector3(ride.load_frame.origin.x,maxf(goal.y,ride.load_frame.origin.y),ride.load_frame.origin.z)) and await drive_to(goal),label+"the controls fly it to the ghost: "+ride.blocked_reason+" at "+str(ride.load_frame.origin))
	expect(ride.in_landing_zone() and ride.ghost_ready and ride.lamp_state=="amber",label+"there the ghost goes green and the lamps amber: "+ride.lamp_state)
	await board()
	await hold_key(KEY_C,func():return crane._installed() and crane.motion.is_empty(),1500)
	expect(crane._installed(),label+"held C lands it: "+panel_said+" "+crane.blocked_reason)
	return crane._installed()

## The last thing the panel said while a key was held: letting go wipes it.
var panel_said := ""
func hold_key(code: int, until: Callable, limit: int = 900) -> bool:
	game.scripted_controls[code]=true;panel_said=""
	await travel(limit,until,func(_waited):if not ride.blocked_reason.is_empty():panel_said=ride.blocked_reason)
	game.scripted_controls[code]=false;await frames(2)
	return until.call()

## What the panel says with `keys` held, each change once, in order.
func heard(keys: Array, ticks: int) -> Array:
	var said:=[]
	for key in keys:game.scripted_controls[key]=true
	for i in ticks:
		await frames(1)
		if said.is_empty() or said.back()!=ride.blocked_reason:said.append(ride.blocked_reason)
	for key in keys:game.scripted_controls[key]=false
	await frames(2);return said

## On the floor, held C with a push at `obstacle` tells the floor's reason, then
## the obstacle's, and stays with that: they took turns (2026-12-26).
func steady_on_floor(key: int, obstacle: String, floor_told: String, label: String) -> void:
	var plain: String="Blocked by the %s"%obstacle
	var said: Array=await heard([KEY_C,key],240)
	var told: Array=said.filter(func(text):return text!="")
	if told.front()==floor_told:told.pop_front()
	expect(told in [[plain],[plain,"Go over the %s"%obstacle]] and said.back()!="",label+"on the floor and pushed at the "+obstacle+", it is told once: "+str(said))

func keep_aboard() -> void:
	game.player.global_position=ride._deck_world()+Vector3(0,.05,0);game.player.velocity=Vector3.ZERO

func board() -> void:
	keep_aboard();await frames(3)
	if not ride.controls_ui.is_open:ride.controls_ui.open()

## Flies the hook (empty) or the load frame (loaded) to `goal` in straight
## steps, each swept by the ride as a held key's step is.
func fly_to(goal: Vector3, leg: String) -> bool:
	for i in 2000:
		var at: Vector3=ride.load_frame.origin if crane._crane_owned() else ride.hook
		if at.distance_to(goal)<.01:return true
		var error: String=ride._move((goal-at).limit_length(STEP))
		if not error.is_empty():
			expect(false,leg+" is clear: "+error+" at "+str(at));return false
		keep_aboard()
		# Going down, the rider would stand in the deck's last physics place.
		if goal.y<at.y-.01 or i%STEPS_PER_FRAME==STEPS_PER_FRAME-1:await frames(1)
	expect(false,leg+" arrives");return false

func fly_legs(legs: Array, label: String) -> bool:
	for leg in legs:
		if not await fly_to(leg[0],label+leg[1]):return false
	return true

## The load seated, its magnets still on.
func on_magnets() -> void:pass
## Whether the magnets let go there and then: a load that others hold only later keeps them on.
func lets_go() -> bool:return true

## Rides `key` end to end as the player does: teleport aboard, across and down
## into the pickup zone, seat the spreader, engage the magnets with E at the
## platform's switch, lift, across, land, seat, release and lift away; with `away`, the empty deck then moves that far and sets down on the
## floor. The rider steps off at the console. With `via_z` the empty hook
## crosses along that z (the transfer lane), as a rider steers a long
## member's spreader round the gantry's lift guides. The load crosses at least
## at `cross_y`, and along the lane too, for a landing among the gantry's decks.
## `by`: floor points (x, z) the load goes round by on its way from its stand,
## then along the last one's z to its landing; the empty hook comes the same way back.
## `once_aloft` flies the lifted load elsewhere first.
## `told`: what stops the load, in turn, on its way there low and straight (straight_and_low).
func ride_route(key: String, via_z: float = NAN, away: Vector3 = Vector3.ZERO, cross_y: float = 0.0, by: Array[Vector2] = [], told: Array[String] = [], once_aloft: Callable = Callable()) -> bool:
	var label: String=key+" ride: "
	expect(crane.next_route()==key,label+"it is the next pickup: "+crane.next_route())
	var error: String=await teleport_to_crane()
	expect(error.is_empty() and ride.rider()!=null,label+"the console teleports the rider aboard: "+error)
	expect(ride.phase=="fly" and crane.task==key and ride._deck_world().distance_to(ride._boarding(ride.route()))<.02,label+"the platform waits beside the console")
	if ride.phase!="fly" or crane.task!=key:return false
	await board()
	ride.request("operate")
	var pickup: Vector3=ride._pickup_beam().origin
	var legs: Array=[[Vector3(ride.hook.x,CRUISE,ride.hook.z),"the rise"]]
	if not is_nan(via_z):
		legs+=[[Vector3(ride.hook.x,CRUISE,via_z),"the turn into the lane"],[Vector3(pickup.x,CRUISE,via_z),"the crossing along the lane"]]
	for n in range(by.size()-1,-1,-1):legs.append([Vector3(by[n].x,CRUISE,by[n].y),"the way round to the stand"])
	legs+=[[Vector3(pickup.x,CRUISE,pickup.z),"the crossing to the pickup"],[Vector3(pickup.x,pickup.y+.5,pickup.z),"the descent to the pickup zone"]]
	if not await fly_legs(legs,label):return false
	await board()
	expect(ride.in_pickup_zone(),label+"the hook hangs in the pickup zone")
	await hold_key(KEY_C,func():return ride.docked())
	expect(ride.docked(),label+"lowering in the zone seats the spreader on the lifting points: "+ride.blocked_reason)
	if not ride.docked() or not await engage(label):return false
	await hold_key(KEY_SPACE,func():return ride.phase=="fly",1500)
	expect(ride.carrying(),label+"held Space lifts the load off its source: "+ride.blocked_reason+" "+crane.blocked_reason)
	if not ride.carrying():return false
	if not told.is_empty() and not await straight_and_low(label,told):return false
	if once_aloft.is_valid() and not await once_aloft.call():return false
	var land: Vector3=ride.landing().origin
	var at: Vector3=ride.load_frame.origin
	var high: float=maxf(maxf(land.y,at.y),cross_y)
	legs=[[Vector3(at.x,high,at.z),"the loaded rise"]]
	if cross_y>0.0 and not is_nan(via_z):legs+=[[Vector3(at.x,high,via_z),"the loaded turn into the lane"],[Vector3(land.x,high,via_z),"the loaded crossing along the lane"]]
	for point in by:legs.append([Vector3(point.x,high,point.y),"the loaded way round"])
	if not by.is_empty():legs.append([Vector3(land.x,high,by.back().y),"the loaded crossing along the lane"])
	legs+=[[Vector3(land.x,high,land.z),"the loaded crossing"],[land,"the loaded descent to the landing"]]
	if not await fly_legs(legs,label):return false
	await board()
	expect(ride.in_landing_zone(),label+"the load hangs in its landing zone")
	await hold_key(KEY_C,func():return crane._installed() and crane.motion.is_empty(),1500)
	expect(crane._installed(),label+"held C seats the load: "+panel_said+" "+crane.blocked_reason)
	if not crane._installed():return false
	await on_magnets()
	if not lets_go():return true
	expect(ride.lamps.all(func(lamp):return lamp.visible),label+"its landing lamps, if any, stand on something: "+str(ride.lamps.map(func(lamp):return lamp.global_position)))
	if crane.config.spec.get("flange_shoes",false):
		var pilot = PlayerDriver.new(game)
		pilot.look(ride.magnets_cap.global_position)
		expect(game.target.get("action")=="ride:magnets" and game.target.get("label")=="Magnets · Release",label+"offers release")
		pilot.tap(KEY_E);await frames(2)
		expect(crane.END_IDS.all(func(id):return not crane.tongues[id].visible),label+"retracts both tongues before withdrawing")
	else:error=ride.request("magnets")
	expect(error.is_empty() and crane.attached_count()==0,label+"the platform's magnet switch lets the load go: "+error)
	expect(ride.engage_error()=="Raise the crane",label+"the switch says to raise the crane next: "+ride.engage_error())
	await frames(3)
	if crane.still_down() or game.manual_control_guidance.machine==crane:
		var up: Variant=ride.manual_target()
		expect(ride.ghost.visible and up is AABB and up.position.y>game.camera.global_position.y,label+"the hook's place over it is lit, and the arrow points up there: "+str(up))
	var seat_y: float=ride._deck_world().y
	await hold_key(KEY_SPACE,func():return ride.phase=="fly" and ride._deck_world().y>seat_y+1.0,400)
	expect(ride.phase=="fly",label+"the empty hook lifts away: "+ride.blocked_reason)
	if ride.phase!="fly":return false
	if away!=Vector3.ZERO:
		var off: Vector3=ride.hook+away
		if not await fly_legs([[off,"the empty move away"],[Vector3(off.x,ride.DECK_REST-ride._deck_offset().y,off.z),"the empty descent to the floor"]],label):return false
		expect(absf(ride._deck_world().y-ride.DECK_REST)<.01,label+"the empty deck rests on the floor: "+str(ride._deck_world()))
	# Step off at the console.
	ride.controls_ui.shut()
	game.player.global_position=PlayerDriver.on_pad(crane);game.player.velocity=Vector3.ZERO
	await frames(3)
	return true

## The meshes under a node that show, each piece's own: a drawing batch has the same ones again.
func pieces_of(root: Node) -> Array:
	return ([root] if root is MeshInstance3D else [])+root.find_children("*","MeshInstance3D",true,false).filter(func(piece):return piece.is_visible_in_tree() and piece.mesh != null and not piece.has_meta("assembly_render_proxy"))

var _solid := {}
var _corners := {}
## Which of `ones`' edges go through which of `others`' faces.
func crossings(ones: Array, others: Array) -> Array:
	var result := []
	for one: MeshInstance3D in ones:
		var box: AABB = one.global_transform*one.get_aabb()
		for other: MeshInstance3D in others:
			if not box.intersects(other.global_transform*other.get_aabb()):continue
			if not _corners.has(one.mesh):_corners[one.mesh] = one.mesh.get_faces()
			if not _solid.has(other.mesh):_solid[other.mesh] = other.mesh.generate_triangle_mesh()
			var into: Transform3D = other.global_transform.affine_inverse()*one.global_transform
			var bounds: AABB = other.get_aabb()
			var faces: PackedVector3Array = into*(_corners[one.mesh] as PackedVector3Array)
			for i in range(0,faces.size(),3):
				var hit := false
				for j in 3:
					var from: Vector3 = faces[i+j];var to: Vector3 = faces[i+(j+1)%3]
					if from.is_equal_approx(to) or not bounds.intersects_segment(from,to):continue
					if not _solid[other.mesh].intersect_segment(from,to).is_empty():hit = true;break
				if hit:result.append("%s through %s"%[_called(one),_called(other)]);break
	return result

func _called(piece: Node) -> String:return str(piece.get_meta("slot_id",piece.get_path().get_concatenated_names().right(60)))
## The last of the way down onto its seat, drawn piece against drawn piece: nothing of `load` goes through `others`.
func lands_clear(load: Node3D, others: Array, label: String) -> void:
	var own: Array = pieces_of(load)
	others = others.filter(func(piece):return piece not in own)
	expect(own.size() > 0 and others.size() > 0,label+"there are pieces to compare: %d %d"%[own.size(),others.size()])
	var seat: Vector3 = load.global_position
	var met := {}
	for up in [.2,.1,.05,.03,.02,.01,.005,.002,.0005]:
		load.global_position = seat+Vector3.UP*up
		for hit in crossings(own,others)+crossings(others,own):met[hit] = up
	load.global_position = seat
	expect(met.is_empty(),label+"it comes down clear of everything: "+str(met))

## A rider who has not read the way round takes the load off its stand low and
## straight to its landing. The ride stops it before anything solid and before a
## lift's shaft, with each of `told` in turn, and nothing that hangs from the hook
## has crossed either. Told to raise the crane, the rider does, and goes on. Then
## the load goes back to over its stand.
func straight_and_low(label: String, told: Array[String]) -> bool:
	var from: Vector3=ride.load_frame.origin
	var land: Vector3=ride.landing().origin
	var step: Vector3=(Vector3(land.x,from.y,land.z)-from).limit_length(STEP)
	var heard: Array[String]=[]
	for rise in 60:
		var error: String=await _push(step,ceili(Vector2(land.x-from.x,land.z-from.z).length()/STEP),label)
		# Whether the crane can go over takes the ride some ticks to know.
		for i in 240:
			if error.is_empty() or error in told:break
			error=ride._move(step)
			if i%STEPS_PER_FRAME==STEPS_PER_FRAME-1:await frames(1)
		if heard.is_empty() or heard.back()!=error:heard.append(error)
		if not error.begins_with("Go over") or not ride._move(Vector3.UP*STEP).is_empty():break
		keep_aboard();await frames(1)
	expect(heard==told,label+"low and straight, the ride stops it with "+str(told)+", got "+str(heard)+" at "+str(ride.load_frame.origin))
	return await fly_to(Vector3(from.x,ride.load_frame.origin.y,from.z),label+"the way back") and await fly_to(from,label+"the way down over its stand")

## Up to `count` steps, until the ride refuses one: its reason, "" when none.
func _push(step: Vector3, count: int, label: String) -> String:
	var crossed: Array[String]=[]
	var error: String=""
	for i in count:
		var before: Transform3D=ride.load_frame
		error=ride._move(step)
		if not error.is_empty():break
		for hit in _crossed(before,ride.load_frame):
			if hit not in crossed:crossed.append(hit)
		keep_aboard()
		if i%STEPS_PER_FRAME==STEPS_PER_FRAME-1:await frames(1)
	expect(crossed.is_empty(),label+"low and straight, nothing it carries crosses anything: "+"; ".join(crossed))
	return error

## What stands in the way of anything that hangs from the hook between two load
## poses, and the lift shafts there: a car may come through at any height.
func _crossed(from: Transform3D, to: Transform3D) -> Array[String]:
	var result: Array[String]=[]
	for part in MOVING:
		var error: String=_part_sweep(part,from,to)
		if not error.is_empty():result.append("the "+part+": "+error)
	var moving: Array[Dictionary]=[]
	for entry in crane.load_geometry().shapes:moving.append({"shape":entry.shape,"world":to*entry.transform})
	for part in ["spreader","hanger","rider"]:moving.append_array(_hung(part,to))
	for side in ["left","right"]:
		var data: Dictionary=game.leg_layout.layout().workshop.elevators[side]
		var size:=Vector3(data.shaft_size[0],float(data.guide_top),data.shaft_size[1])
		var shaft:=AABB(AssemblyRuntime.vec(data.origin)-Vector3(size.x,0,size.z)/2,size)
		if moving.any(func(entry):return (entry.world*MotionSweep.local_bounds(entry.shape)).intersects(shaft)):result.append("the "+side+" lift's shaft")
	return result

## E at the platform's magnet switch, aimed from the deck as the rider does:
## the magnets clamp on and the drive stays open.
func engage(label: String) -> bool:
	var rider=PlayerDriver.new(game)
	rider.look(ride.magnets_cap.global_position)
	expect(game.target.get("action")=="ride:magnets" and game.target.get("label")=="Magnets · Engage",label+"the rider aims at the magnet switch's Engage: "+str(game.target.get("label")))
	rider.tap(KEY_E);await frames(2)
	expect(crane.attached_count()==crane.required_ends and ride.controls_ui.is_open,label+"E at the magnet switch clamps every magnet on: "+str(crane.attached_count()))
	return crane.attached_count()==crane.required_ends

## A leg member's bolts, then its braces, as the leg build does after its seat.
func secure_member(owner: String, task: String) -> bool:
	stages._fill(owner,stages.hand_slots(owner))
	stages._shut_latches(owner)
	expect(crane.secured(),owner+" "+task+": the supplied bolts secure it")
	var braces=game.equipment.get_equipment("joint_restraints")
	for fixture in braces.fixtures:
		if fixture.owner==owner and fixture.spec.milestone==task+"_secured" and not command(braces,"engage:"+fixture.id):return false
	return crane.secured()

func finish_as(summary: String) -> void:
	var passed=checks.all(func(check):return check.passed)
	print(summary," ","PASS " if passed else "FAIL ",checks.size()," checks")
	if game!=null:game.free()
	quit(0 if passed else 1)
