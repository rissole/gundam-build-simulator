extends "res://tests/kit/crane_ride_check.gd"
## Observe the picker driver immediately before each pickup. Chest staging
## supplies whole milestones in one call, so split those at the manual slots.
const Teleporter = preload("res://tests/crane_teleporter_test.gd")
const Paths = preload("res://tests/chest_base_hoist_input_test.gd")
const Neck = preload("res://tests/chest_neck_hoist_input_test.gd")
const Walk = preload("res://tests/kit/cue_walk.gd")
const Names = preload("res://scripts/player_names.gd")
var stage: String
var hoist: Node3D
var seen := {}
var places := {}
var blocked := {}
var label: String
var current_trip: String
const CONTACTS := "res://tests/trip_contacts.json"
const DEPTH_TOLERANCE := .020
var hoist_slots: Array
var wanted := {}

class Picker extends Flown:
	# Supply normally, stopping first at the sources that the stage driver
	# transfers directly. Both bands must be on the stands before either flies.
	func _flown_over(id: String) -> String:
		var stands:=_equipment("chest_stands")
		stands.apply({"height":float(stands.data.rise)})
		for build in (["chest_band_r","chest_band_l"] if id=="chest_band_r" else [id]):
			var data: Dictionary=stands.data.builds[build]
			if data.task.is_empty() or stands._at(build)!=data.rack:continue
			observer.check_crane(data.task)
			var error: String=game.model.transfer_supported_assembly(build,data.rack,data.bed)
			if not error.is_empty():return error
			stands._sync()
			_fill(build)
		var result:=super(id)
		if id=="chest_band_l":stands.apply({"height":0.0})
		return result

func run() -> void:
	var args := OS.get_cmdline_user_args()
	var first := args[0] if args else "foot"
	var grouped:=args.size()==4
	var groups: Array=JSON.parse_string(args[2]) if grouped else []
	var aliases: Dictionary=JSON.parse_string(args[3]) if grouped else {}
	var stop := args[1] if args.size()>1 else "complete"
	if not await start(first):finish_as("TRIP_CLEARANCE");return
	bind()
	hoist=game.equipment.get_equipment("floor_hoist")
	hoist_slots=hoist._slots()
	stages=Picker.new(game)
	stages.observer=self
	stages.crane=crane
	stages.judge=check_crane
	var by_stage: Dictionary={}
	for chapter in game.manual_progress.chapters():
		for i in chapter.steps.size():
			var step: Dictionary=chapter.steps[i]
			var ref: String="%s STEP %d %s"%[chapter.id,i+1,step.definition.get("title","")]
			for obj in step.definition.get("objectives",[]):
				# Socket trial commands use their controller's crane mapping.
				# Their inputs are flown in chest_trial_input_test.
				if obj.get("machine","") in ["socket_fork","left_socket_fork"]:
					var fork: Node=game.equipment.get_equipment(obj.machine)
					if obj.get("command","") in fork.trial.CRANE:places[fork.trial.CRANE[obj.command]]=ref
				if obj.get("command")=="ride_call":
					places[obj.task]=ref
					by_stage.get_or_add(aliases.get(chapter.id,chapter.id),[]).append(obj.task)
			for sid in step.definition.get("slots",[]):
				if [step.owner,sid] not in hoist_slots:continue
				places[step.owner+"/"+sid]=ref
				by_stage.get_or_add(aliases.get(chapter.id,chapter.id),[]).append(step.owner+"/"+sid)
	var sequence: Array=stages.stages()
	var selected:=sequence.slice(sequence.find(first),sequence.find(stop)+int(grouped))
	if grouped:
		var registered: Array=[]
		for group in groups:registered.append_array(group)
		for part in by_stage:
			if first==groups[0][0]:expect(registered.count(part)==1,"one group for "+part)
			if part in selected:
				for key in by_stage[part]:wanted[key]=true
		# Global inventory failures belong to one group, not every range.
		if first==groups[0][0]:
			for key in crane.tasks:
				if not places.has(key):expect(false,"no pickup step "+key)
			for slot in hoist_slots:
				if not places.has("/".join(slot)):expect(false,"no hoist step "+"/".join(slot))
	for current_stage in selected:
		stage=current_stage
		stages.listed=by_stage.get(stage,[])
		if stage=="chest_base":check_crane("side_beam_1")
		var error: String=stages.complete(stage)
		if not error.is_empty():
			expect(false,stage+" "+error);break
		await frames(2)
	var known: Dictionary={}
	var contacts: Array=JSON.parse_string(FileAccess.get_file_as_string(CONTACTS))
	for row in contacts:
		if row.stage not in selected:continue
		var key: String=contact_key(row.stage,row.trip,row.phase,row.obstacle)
		known[key]=row.depth_m
		if not blocked.has(key):print("CLEARED ",key)
	var faults := {}
	for obstacle in blocked:
		var detail: String="sweep contact, no sampled penetration" if blocked[obstacle]==0.0 else "depth %.4f m"%blocked[obstacle]
		var limit: float=known.get(obstacle,0.0)+DEPTH_TOLERANCE
		if not known.has(obstacle) or blocked[obstacle]>limit:
			var load: String = obstacle.get_slice(" ",1)
			faults.get_or_add(load,[]).append(obstacle+" "+detail)
	for load in faults:
		var hits: Array=faults[load]
		expect(false,"%s (%d contacts, see log)"%[hits[0],hits.size()])
		for hit in hits:print("CONTACT ",hit)
	print("TRIPS judged=",seen.size()," expected=",wanted.size()," blocked=",faults.size())
	for key in wanted:
		if not seen.has(key):expect(false,"missed "+key)
	if not grouped and first=="foot" and stop=="complete":
		for key in crane.tasks:
			if not seen.has(key):expect(false,"missing crane "+key)
		for slot in hoist._slots():
			if not seen.has("/".join(slot)):expect(false,"missing hoist "+"/".join(slot))
	expect(not seen.is_empty(),"checked trips "+str(selected))
	finish_as("TRIP_CLEARANCE")

func before_control(controller: Node, action: String) -> void:
	if stage=="hatch_frame" and controller==crane and action=="ride_call":check_crane("hatch_over")
	if action=="cup_up":
		check_crane("left_socket_crown" if controller==game.equipment.get_equipment("left_socket_fork") else "socket_crown")
	if controller==crane and action=="down" and crane.station=="source":check_crane(crane.task)

func fill(owner: String, permitted: Array) -> void:
	if not hoist_slots.any(func(pair):return pair[0]==owner) and owner not in ["chest_cup","chest_turn","chest_nest","chest_neck","chest_base","chest_beam","chest_rail","chest_band_r","chest_band_l"]:
		Staging.fill(game,owner,permitted);return
	var installed: Dictionary=game.model.assemblies[owner].slots
	for page in game.runtime.definition(owner).manual:
		var todo: Array=page.slots.filter(func(s):return (not permitted or s in permitted) and installed.get(s,"").is_empty())
		if todo.is_empty():continue
		for obj in page.get("objectives",[]):
			if obj.get("command")=="ride_call":check_crane(obj.task)
		for sid in todo:
			if [owner,sid] in hoist_slots:check_hoist(owner,sid,page.title)
			else:Staging.fill(game,owner,[sid])
	Staging.fill(game,owner,permitted)
	# A completed build leaves the raised stands before _flown_over
	# transfers ownership directly to the chest.
	if owner in ["chest_beam","chest_rail","chest_band_r","chest_band_l"] and permitted.is_empty():
		var stands: Node=game.equipment.get_equipment("chest_stands")
		stands._sync()
		if owner=="chest_band_r" and stands._at("chest_band_l")!=stands.data.builds.chest_band_l.bed:return
		if owner=="chest_band_l" and game.model.assemblies.chest_band_r.parent.is_empty():return
		check_crane(stands.data.builds[owner].over)

func trip(key: String) -> void:
	current_trip=key
	label=stage+" "+places.get(key,"")+" "+key
	print("TRIP ",label)
	seen[key]=true
	if hoist._dirty:
		if game.storage!=null:game.storage.refresh()
		hoist._reconcile()

func contact_key(at: String, task: String, phase: String, obstacle: String) -> String:
	return "%s %s %s against %s"%[at,task,phase,obstacle]

func report(where: String, body: Object, depth: float) -> void:
	var name: String=Names.obstacle(game.model,body) if body!=null else "sweep contact"
	if body is Node and not str(body.name).begins_with("@"):name+=" "+str(body.name)
	var key:=contact_key(stage,current_trip,where,name)
	blocked[key]=maxf(blocked.get(key,0.0),depth)

## Re-query only reported contacts. Other bodies must not contribute to
## the depth, even when they share the same sweep sample.
func measure(where: String, shapes: Array, frame: Transform3D, body: Object) -> void:
	if not body is CollisionObject3D:report(where,body,0);return
	var space: PhysicsDirectSpaceState3D=game.get_world_3d().direct_space_state
	for entry in shapes:
		var query:=PhysicsShapeQueryParameters3D.new()
		query.shape=entry.shape
		query.transform=entry.world if entry.has("world") else frame*entry.transform
		query.collision_mask=body.collision_layer
		var skip: Array[RID]=[]
		var found:=false
		for hit in space.intersect_shape(query,128):
			if hit.collider==body:found=true
			else:skip.append(hit.rid)
		if not found:continue
		query.exclude=skip
		var pairs:=space.collide_shape(query,32)
		for i in range(0,pairs.size(),2):report(where,body,pairs[i].distance_to(pairs[i+1]))

## The rig also serves the gantry. Only take its hardware at this support.
## The leg cart marks its contact members in the current clamp pose.
func station_contacts(source: bool) -> Array[RID]:
	var result: Array[RID]=[]
	var station: Node=crane._source_station() if source else crane._receiver_station()
	var support: String=crane.source_support if source else crane.receiver_support
	if source:
		result.append_array(crane.config.rests)
		for rest in crane.config.spec.get("level_contact",{}).get("rests",[]):
			result.append(game.leg_layout.blockout.pieces[rest].body.get_rid())
	elif support.is_empty():
		var receiver: Node=crane.receiver_mating_body()
		result.append(receiver.get_rid())
		# Fitted braces are separate bodies attached to this receiver.
		# A mounted prerequisite (the foot under a shin) can have its own
		# body too. Do not collect every build under the same root.
		for fixture in game.equipment.get_equipment("joint_restraints").fixtures:
			if fixture.owner==crane.load_owner and fixture.node.get_parent()==receiver:
				MotionSweep.collect_rids(fixture.node,result)
		var slots: Dictionary=game.model.assemblies[crane.load_owner].slots
		if slots.has(crane.slot):
			for sid in game.model.slot_definition(crane.load_owner,crane.slot).get("requires",[]):
				var fitted: String=slots.get(sid,"")
				if game.model.assemblies.has(fitted):result.append(game.runtime.node(fitted).get_rid())
	# Some stations are themselves assemblies with a single compound body.
	if game.model.assemblies.has(support) and station!=null and station.equipment_id==support:
		result.append(game.runtime.node(support).get_rid())
	if station==rail and rail.active_assembly==crane.load_owner:
		var cradle: Node=rail.layout.cradle
		for record in cradle.geometry(rail.snapshot_pose(rail._state())):
			if record.contact and record.solid:result.append(cradle.pieces[record.id].body.get_rid())
	elif station==game.equipment.get_equipment("module_supports"):
		var fixture_rids: Array=station.blockout.rids_for_groups([station.spec.source_support])
		for rid in station.hardware:
			if (rid in fixture_rids)==(support!=station.spec.receiver_support):result.append(rid)
	elif station!=null:result.append_array(station.source_rests() if source else station.hardware)
	return result

## Keep the ride test's sampling for rotations and articulated rigs. Fixed
## translations use MotionSweep's continuous cast and both endpoint overlaps.
func trip_hit(where: String, part: String, a: Transform3D, b: Transform3D, ignored: Array[RID]) -> Dictionary:
	var group:={"margin":.001,"linear":a.basis==b.basis and crane._adapter()==null}
	var exemptions:=Callable()
	if part=="load":
		group.shapes=crane.load_geometry().shapes
		group.linear=a.basis==b.basis
	else:
		group.shapes_at=func(frame: Transform3D,_p: float) -> Array:return _hung(part,frame)
	# A short final stroke can start inside the ride's existing mating
	# zone. Its rig can also touch the receiving part while seating.
	if (where=="approach" and part=="load" or where=="seat" and part=="spreader") and crane.receiver_support.is_empty():
		var seated: Array[RID]=ignored.duplicate()
		seated.append(crane.receiver_mating_body().get_rid())
		exemptions=_mating_exclusions(part,ignored,seated)
	var hit:=EquipmentRegistry.Motion.sweep(crane,[group],MotionSweep.steps(a,b,4.0,.04),
		func(p: float) -> Transform3D:return a.interpolate_with(b,p),ignored,PhysicsLayers.ALL,exemptions)
	if not hit.is_empty() and exemptions.is_valid():hit.exclusions=exemptions
	return hit

func sweep(where: String, part: String, a: Transform3D, b: Transform3D, contacts: Array[RID]=[]) -> void:
	var past: Array[RID]=[]
	if part!="platform":
		past.assign([ride.body.get_rid(),game.player.get_rid()])
		past.append_array(crane.load_geometry().rids)
		past.append_array(game.leg_layout.blockout.rids_for_groups(["crane_bridge"]))
		if part=="load":past.append_array(contacts)
		if crane._adapter()!=null and (where=="lift" and part in ["load","spreader"] or where=="seat" and part=="load"):
			past.append_array(crane._adapter().sweep_exclusions(a,b))
	while true:
		var hit: Dictionary=ride._platform_hit(a,b,past) if part=="platform" else trip_hit(where,part,a,b,past)
		if hit.is_empty():break
		var body: Object=hit.get("collider")
		report(where+" "+part,body,0.0)
		if not body is CollisionObject3D or body.get_rid() in past:break
		var count:=MotionSweep.steps(a,b,4.0,.04)
		for index in count+1:
			var pose:=a.interpolate_with(b,float(index)/count)
			if hit.has("exclusions") and body.get_rid() in hit.exclusions.call(pose):continue
			if part=="platform":
				var shapes: Array=ride._footprint(crane.task) if ride.phase=="dock" else MotionSweep.body_shapes(ride.body)
				measure(where+" "+part,shapes,ride._deck_transform(pose),body)
			elif part=="load":measure(where+" "+part,crane.load_geometry().shapes,pose,body)
			else:measure(where+" "+part,_hung(part,pose),pose,body)
		past.append(body.get_rid())

func check_crane(key: String) -> void:
	if seen.has(key):return
	trip(key)
	if crane.tasks[key].get("rig_adapter") == "engine_head":
		var faults := rider_faults(key)
		expect(faults.is_empty(),label+" load, rider and platform: "+"; ".join(faults))
	var keep: String=crane.task;var station: String=crane.station;var phase: String=ride.phase
	crane._select_route(key);crane.station="source";ride._configure_route()
	var data: Dictionary=ride.spec.routes[key]
	var frame: Transform3D=ride._deck_transform(ride._boarding_beam(data),data)
	var ignored: Array[RID]=ride._teleport_ignored()
	var pad:=Teleporter.pad_clearance(game,crane)
	pad.name="TeleporterPadHeadroom"
	pad.set_meta("player_name","teleporter pad")
	for entry in ride._footprint(key):
		while true:
			var hit:=MotionSweep.overlap(game.get_world_3d().direct_space_state,entry.shape,frame*entry.transform,PhysicsLayers.ALL | pad.collision_layer,ignored,.001)
			if hit.is_empty():break
			ignored.append(hit.rid)
			report("waiting",hit.collider,0)
			measure("waiting",ride._footprint(key),frame,hit.collider)
	pad.collision_layer=PhysicsLayers.WORLD
	ride.phase="dock"
	var pickup: Transform3D=crane._station_beam("source",false)
	if key in ["top_plate","neck_flange","neck_foot","hang_ring","mount_hatch_frame","mount_belly_panel"]:
		# The visible posts extend below the deck collision box.
		var frame_at_pickup: Transform3D=ride._deck_transform(pickup)*ride.root.global_transform.affine_inverse()
		for post in ride.root.get_node("Hanger/Header").get_children():
			var pose: Transform3D=frame_at_pickup*post.global_transform
			var bottom:=INF
			for vertex in post.mesh.get_faces():bottom=minf(bottom,(pose*vertex).y)
			expect(bottom>=.020-1e-6,"%s %s pickup clearance %.4f m"%[key,post.name,bottom])
	sweep("pickup","platform",_raised(pickup),pickup)
	ride.phase="approach"
	var landing: Transform3D=crane._load_beam(ride.landing())
	var seat: Transform3D=crane._station_beam("receiver",false)
	for end in [["landing",landing],["seat",seat]]:
		sweep(end[0],"platform",_raised(end[1]),end[1])
	for end in [pickup,landing,seat]:
		if not hall().encloses(ride.bounds_at(end)):expect(false,label+" outside hall at "+str(end.origin))
	for leg in [0,crane.route.size()-3,crane.route.size()-2]:
		var last: bool=leg==crane.route.size()-2
		var where:="lift" if leg==0 else "seat" if last else "approach"
		var contacts: Array[RID]=[]
		if last or leg==0:contacts=station_contacts(leg==0)
		var a: Transform3D=crane.route[leg];var b: Transform3D=crane.route[leg+1]
		# A normal pickup becomes free flight as soon as the hook lifts
		# off. Only a guided lift follows the route up to waypoint one.
		if leg==0 and ride._lift_through()==1:b=a.interpolate_with(b,ride.LIFT_OFF_PATH)
		for part in MOVING:sweep(where,part,a,b,contacts)
		sweep(where,"platform",crane._load_beam(a),crane._load_beam(b))
	if crane._guide()!=null and crane._guide().has_method("ride_drives"):
		var driven:=guide_faults()
		expect(driven.is_empty(),label+" goes in along its guide, the rider with it: "+"; ".join(driven))
	pad.free()
	ride.phase=phase;crane._select_route(keep);crane.station=station;ride._configure_route();crane._refresh()

func check_hoist(owner: String, sid: String, title: String) -> void:
	trip(owner+"/"+sid)
	var was: Dictionary=hoist.capture()
	var uid: String=game.model.slot_definition(owner,sid).pose_source
	game.model.set_item_location(uid,"support:floor_hoist")
	var at: Vector3=game.components.slot_point(owner,sid)
	var direction:=Vector3.ZERO
	if sid.begins_with("CH-120"):direction=Paths.track_direction(at)
	elif sid.begins_with("CH-111"):direction=Paths.post_direction(at)
	elif stage=="chest_ribs":direction=Paths.rib_direction(at)
	elif stage in ["chest_cup","left_chest_cup"]:direction=Vector3.RIGHT
	elif owner=="chest_top":
		# Work from the nearest aisle. The collar halves leave opposite
		# ends of the roof. Back away from the left rear corner diagonally.
		if sid.begins_with("CH-929"):direction=Vector3.RIGHT if sid.ends_with("001") else Vector3.LEFT
		elif sid.begins_with("CH-930-R"):direction=Vector3.FORWARD.rotated(Vector3.UP,PI/12) # Beside the finished front.
		elif sid.begins_with("CH-931"):direction=Vector3.BACK.rotated(Vector3.UP,PI/6 if "-L" in sid else 0.0)
		else:direction=Vector3.FORWARD
	elif stage=="chest_neck":
		var trestles: Node=game.equipment.get_equipment("chest_trestles")
		var offset:=at-AssemblyRuntime.vec(trestles.data.builds[owner].at)
		direction=Neck.neck_direction(offset,owner,title)
	elif hoist._out_of(owner,sid).normalized().y>.5:direction=Vector3.BACK
	var fits:=Walk.hang_beside(game,owner,sid,uid,direction)
	if not fits and hoist._depth(hoist.global_transform)<=0.0:expect(false,label+" cannot enter from the stand")
	var home: Transform3D=hoist._home_in(owner,sid,uid)
	var way: Vector3=hoist._out_of(owner,sid)
	var foot: Transform3D=hoist.global_transform
	var short: Vector3=home.origin-hoist._hang().origin
	var level:=Vector3(1,0,1)
	var seat:=foot.translated(short*level)
	var back:=seat.basis.z
	var side:=way*level
	var swung:=absf(side.dot(back))<.001 and side.length()>.1
	# Start outside the slot. Vertical placements roll in high, then lower.
	# A bracket reaches its line before the turn around the wheel axle.
	var approach:=seat.translated(side)
	var reach: float=hoist._reach(uid)
	var high: float=minf(way.y,hoist.data.hook[1]-reach-home.origin.y)
	# As in the petal input cases, pump above the previous 370 mm petal
	# before rolling in from the east. Probe the full descent from there.
	if owner in ["chest_cup","left_chest_cup"]:
		high=minf(.43,hoist.data.hook[1]-reach-home.origin.y)
		expect(high>.42,label+" can rise above the fitted petals")
	var entry:=home.translated(side+Vector3.UP*high)
	hoist.height=entry.origin.y+reach
	roll_paths("way in",approach,entry)
	var count:=maxi(1,ceili(maxf(way.length(),high)/.04))
	var reverse: Array[Transform3D]=[]
	var angle:=0.0
	if swung:
		hoist._stand(approach)
		angle=asin(side.dot(back.cross(Vector3.UP))/(float(hoist.data.reach)+hoist.AXLE))
	for i in range(count,-1,-1):
		var delta: Vector3=(side+Vector3.UP*high)*float(i)/count
		var pose: Transform3D=hoist._moved(0,angle*(1.0-float(i)/count)) if swung else seat.translated(delta*level)
		if swung:reverse.push_front(pose)
		probe_load("way in",pose,home.translated(delta),reach)
	game.model.set_item_location(uid,"bin")
	hoist.apply(was)
	Staging.fill(game,owner,[sid])
	game.refresh_assembly_collision(owner)
	hoist._reconcile()
	var height: float=hoist.height
	hoist.height=maxf(hoist.data.hook[0],home.origin.y+reach-.05)
	# The carrier sits between the webs. As in chest_neck_carrier_input_test,
	# pump the empty hook clear before rolling away. Probe the rise as well.
	if owner=="chest_nest" and title=="Spoke carrier":
		var raised:=minf(float(hoist.data.hook[1]),1.8+float(hoist.data.stroke))
		expect(raised>1.8,"empty hook can clear the webs")
		while hoist.height<raised:
			hoist.height=move_toward(hoist.height,raised,.01)
			hoist_contacts("raise empty",hoist._hulls(seat,0))
	for pose in reverse:hoist_contacts("out empty",hoist._hulls(pose,0))
	roll_paths("out empty",approach)
	hoist.height=height

## Roll away from the working pose, or reverse that path to arrive with
## the load. Turn about the front axle, checking the whole turn as well
## as the run. Only the final guided stroke is shared by every approach.
func roll_paths(where: String, start: Transform3D, load_at: Variant=null) -> void:
	var free: Array[int]=[]
	var hits: Dictionary={}
	var axle: Vector3=start*Vector3(0,0,hoist.AXLE)
	var steps:=ceili(1.5/.04)
	# The wall behind the west collar leaves room for a quarter turn
	# about the axle but no straight exit. Sweep the turn one degree at a time.
	var angles:=range(-10,11)
	if current_trip=="chest_top/CH-929__002":angles.append_array([-90,-75,-60,-45,45,60,75,90])
	for degrees in angles:
		var clear:=true
		for i in range(-absi(degrees),steps+1):
			var yaw:=deg_to_rad(degrees+mini(i,0)*signi(degrees))
			var turn:=Basis(Vector3.UP,yaw)
			var origin:=axle+turn*(start.origin-axle+start.basis.z*(1.5*maxi(i,0)/steps))
			var pose:=Transform3D(turn*start.basis,origin)
			var hulls: Array=hoist._hulls(pose,0)
			if load_at!=null:
				var load_pose: Transform3D=pose*start.affine_inverse()*load_at
				hulls[-1]=hoist._load_hull(load_pose)
			if hoist._deep(hulls)>0:
				hits.get_or_add(hoist._met,hulls)
				clear=false
				break
		if clear:free.append(degrees)
	print("FREE ",label," ",where," degrees ",free)
	if free.is_empty():
		for hulls in hits.values():hoist_contacts(where,hulls)

## A rolling base participates even while the hook height changes.
func probe_load(where: String, pose: Transform3D, load_at: Transform3D, reach: float) -> void:
	hoist.height=load_at.origin.y+reach
	var hulls: Array=hoist._hulls(pose,0)
	if hulls.back().size()!=3:
		expect(false,label+" missing load hull");return
	hulls[-1]=hoist._load_hull(load_at)
	hoist_contacts(where,hulls)

## The hoist's own query handles mating, skin and sharp edges. Take each
## reported body out of this synchronous probe only, then restore its layer.
func hoist_contacts(where: String, hulls: Array) -> void:
	var layers: Dictionary={}
	while hoist._deep(hulls)>0:
		var body: CollisionObject3D=hoist._met
		if layers.has(body):break
		report(where,body,0)
		for hull in hulls:
			if hull.size()>2 and hoist._guided(hull[2]) and body.get_rid() in hoist._into():continue
			measure(where,[_box(hull[0],hull[1])],Transform3D.IDENTITY,body)
		layers[body]=body.collision_layer
		body.collision_layer=0
	for body in layers:body.collision_layer=layers[body]
