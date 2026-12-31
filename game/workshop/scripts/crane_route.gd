extends RefCounted
## Route and beam math for the service crane: where the load and beam are along
## a route, the empty transfer lane, and the cable envelope that the gantry
## fronts check. Every function reads the crane passed in and changes nothing;
## the crane keeps all state and its overridable hooks (_guide, _adapter,
## load_pose, _load_beam, _cable_position).
const Sweep = preload("res://scripts/motion_sweep.gd")
const Layout = preload("res://scripts/hangar_layout.gd")
## Gantry front bands and the transfer lane come from the layout
## (workshop.access, workshop.crane.lane), placed by author_workshop_blockout.py.
static var _upper_band: Variant = null
static var _lower_bands: Array[AABB] = []

static func _box(record: Dictionary) -> AABB:
	return AABB(AssemblyRuntime.vec(record.position),AssemblyRuntime.vec(record.size))

## The folding upper leaves' plan band: cables crossing it hold the crane.
static func upper_band() -> AABB:
	if _upper_band == null:_upper_band = _box(Layout.layout().workshop.access.upper_band)
	return _upper_band

## Conservative unions of sampled lower-front poses.
static func lower_bands() -> Array[AABB]:
	if _lower_bands.is_empty():
		for record in Layout.layout().workshop.access.lower_swing_bands:_lower_bands.append(_box(record))
	return _lower_bands

## Empty hooks change lane in front of the gantry at this Z.
static func lane_z() -> float:return float(Layout.layout().workshop.crane.lane.z)
## Empty hooks travel at this height.
static func empty_y() -> float:return float(Layout.layout().workshop.crane.lane.empty_y)

## Load path along the authored route for a station, elevation, motion and progress.
static func path(crane, at: String, up: bool, action: String, p: float) -> float:
	var route: Array=crane.route
	var high=float(route.size()-3)
	var seat=float(route.size()-1)
	var start = (1.0 if up else 0.0) if at == "source" else (high if up else seat)
	if at == "park":
		start = 0
	if action == "up":
		return lerpf(0,1,clampf((p-.1)/.9,0,1)) if at == "source" else lerpf(seat,high,clampf((p-.1)/.9,0,1) if crane.config.spec.get("receiver_contact",false) else p)
	if action == "down" and at=="receiver" and crane.task=="socket_ball" and p>.5:
		# Ease the final straight stroke to rest in the greased liners.
		var left := (1.0-p)*2.0
		return seat-left*left*(2.0-left)
	if action == "down":
		return lerpf(1,0,minf(1,p/.9) if crane.config.spec.has("source_equipment") else p) if at == "source" else lerpf(high,seat,minf(1,p/.9) if crane.config.spec.get("receiver_contact",false) else p)
	if action.begins_with("go:"):
		return lerpf(start,1 if action == "go:source" else high,p)
	return start

static func load_pose(crane, at: float = -1.0) -> Transform3D:
	if at<0 and crane._guide()!=null and crane._guide().active:
		return crane._guide().load_pose()
	var value = crane.path if at < 0 else at
	if at < 0 and not crane._crane_owned() and not (crane.motion == "up" and crane.attached_count()==crane.required_ends):
		if crane.assembly_payload:
			return crane.load_body.global_transform
		return crane.receiver_pose if crane._installed() else crane.source_pose
	var route: Array[Transform3D]=crane.route
	if value >= route.size()-1:
		return route.back()
	var segment = clampi(floori(value),0,route.size()-2)
	return route[segment].interpolate_with(route[segment+1],value-segment)

static func station_beam(crane, at: String, up: bool) -> Transform3D:
	if at=="receiver" and crane._guide()!=null and crane._guide().active:
		return crane._guide().beam_pose().translated(Vector3.UP*(.2 if up else 0))
	if crane.config.spec.has("rig_clearance") and at!="park":
		return crane._load_beam(crane.load_pose(path(crane,at,up,"",0)))
	var origin = crane.source_pose.origin if at == "source" else crane.receiver_pose.origin+(crane.approach_offset if up else Vector3.ZERO)
	if at == "park":
		origin = crane.park_position
	origin.y = crane.up_y if up else (crane.source_pose.origin.y+.80 if at == "source" else crane.receiver_pose.origin.y+.88)
	return Transform3D(Basis.IDENTITY,origin)

static func beam_at(crane, at: String, up: bool, action: String, p: float) -> Transform3D:
	if action.begins_with("go:") and crane.attached_count()==0:
		return empty_beam_at(crane,at,up,action,p)
	if at=="receiver" and crane._guide()!=null and crane._guide().active and not action.begins_with("go:"):
		var lift=.2*p if action=="up" else .2*(1-p) if action=="down" else .2 if up else 0.0
		return crane._guide().beam_pose().translated(Vector3.UP*lift)
	if crane.config.spec.has("rig_clearance") and at!="park" and action!="go:park":
		return crane._load_beam(crane.load_pose(path(crane,at,up,action,p)))
	var from = crane._station_beam(at,up)
	if action.begins_with("go:"):
		return from.interpolate_with(crane._station_beam(action.get_slice(":",1),true),p)
	if action == "up" or action == "down":
		if at == "receiver":
			return Transform3D(Basis.IDENTITY,crane.load_pose(path(crane,at,up,action,p)).origin+Vector3(0,.88,0))
		if action == "up":
			if p < .1:
				return crane._station_beam(at,false).translated(Vector3(0,.08*p/.1,0))
			from.origin.y += .08
			return from.interpolate_with(crane._station_beam(at,true),(p-.1)/.9)
		return from.interpolate_with(crane._station_beam(at,false),p)
	return from

## All empty journeys share the front transfer lane, including a newly selected
## task and reacquiring a receiver. Lift clear of the robot before moving fore;
## change lateral lane/height at the lane Z, then descend only at the destination.
## The path is symmetric so an interrupted same-task return retraces it.
static func empty_route(from: Transform3D, to: Transform3D) -> Array[Transform3D]:
	var a=from.origin
	var b=to.origin
	var high_a=maxf(empty_y(),a.y)
	var high_b=maxf(empty_y(),b.y)
	var lane=lane_z()
	var result: Array[Transform3D]=[from]
	for at in [Vector3(a.x,high_a,a.z),Vector3(a.x,high_a,lane),
		Vector3(b.x,high_b,lane),Vector3(b.x,high_b,b.z),b]:
		var frame=Transform3D(Basis.IDENTITY,at)
		if not frame.is_equal_approx(result.back()):
			result.append(frame)
	return result

static func route_pose(frames: Array[Transform3D], weight: float) -> Transform3D:
	if frames.size()==1:
		return frames[0]
	var at=clampf(weight,0,1)*(frames.size()-1)
	var index=mini(floori(at),frames.size()-2)
	return frames[index].interpolate_with(frames[index+1],at-index)

## The empty beam's route from where it hangs to the destination's raised pose.
static func crane_empty_route(crane, at: String, up: bool, action: String) -> Array[Transform3D]:
	var from: Transform3D=crane.travel_from if crane.travel_from!=null else crane._station_beam(at,up)
	return empty_route(from,crane._station_beam(action.get_slice(":",1),true))

static func empty_beam_at(crane, at: String, up: bool, action: String, weight: float) -> Transform3D:
	return route_pose(crane_empty_route(crane,at,up,action),weight)

## Project the actual cable anchors and contacts into the leaf's plan band.
## Include the spreader thickness; its mast is always in this envelope. The
## .15 m allowance starts the hold before cable/leaf contact, in either direction.
static func upper_envelope(crane, frame: Transform3D, head: Transform3D, loaded: bool) -> AABB:
	var points: Array[Vector3]=crane.points
	var low=head.origin
	var high=low
	var center=Vector3.ZERO
	for point in points:
		center+=point
	center/=maxi(1,points.size())
	for index in points.size():
		var offset=Vector3(points[index].x,0,points[index].y)
		if crane.config.spec.has("rig_clearance"):
			offset=frame.basis*(points[index]-center)
			if crane.config.spec.has("spreader_points"):
				offset=AssemblyRuntime.vec(crane.config.spec.spreader_points[index])
			if crane._guide()!=null and crane._guide().active and crane._guide().spec.get("rig",{}).has("aft_anchors"):
				offset=offset.lerp(AssemblyRuntime.vec(crane._guide().spec.rig.aft_anchors[index]),crane._guide().rig)
		var anchor=head.origin+Vector3(offset.x,0,offset.z)
		low=low.min(anchor-Vector3(.14,0,.17))
		high=high.max(anchor+Vector3(.14,0,.17))
		if loaded:
			var contact=crane._cable_position(frame,index)
			low=low.min(contact)
			high=high.max(contact)
	# The rider platform hangs beside the hook and crosses the band with it.
	if crane.get("ride")!=null and crane.ride.visible:
		var deck: AABB=crane.ride.bounds_at(head)
		low=low.min(deck.position)
		high=high.max(deck.end)
	low.y=0
	high.y=25
	return AABB(low,high-low).grow(.15)

static func upper_crossing(crane, next: float) -> bool:
	var station: String=crane.station
	var raised: bool=crane.raised
	var motion: String=crane.motion
	var progress: float=crane.progress
	var loaded=crane.attached_count()==crane.required_ends
	# Split at authored corners so even a large physics step cannot shortcut a
	# dogleg or miss the band between its endpoints, and each stretch in eight:
	# one box round a whole slanting flight meets a band the load never does.
	var weights: Array[float]=[progress]
	if not loaded and motion.begins_with("go:"):
		var count=crane_empty_route(crane,station,raised,motion).size()-1
		for index in range(1,count):
			var weight=float(index)/count
			if weight>progress and weight<next:
				weights.append(weight)
	else:
		var begin=path(crane,station,raised,motion,progress)
		var end=path(crane,station,raised,motion,next)
		if not is_equal_approx(begin,end):
			for index in range(ceili(minf(begin,end)*8.0),floori(maxf(begin,end)*8.0)+1):
				var weight=lerpf(progress,next,(index/8.0-begin)/(end-begin))
				if weight>progress and weight<next:
					weights.append(weight)
	weights.append(next)
	weights.sort()
	var previous: AABB
	for index in weights.size():
		var weight=weights[index]
		var frame=crane.load_pose(path(crane,station,raised,motion,weight))
		var bounds=crane._upper_envelope(frame,beam_at(crane,station,raised,motion,weight),loaded)
		if index>0 and previous.merge(bounds).intersects(upper_band()):
			return true
		previous=bounds
	return false

## Access physics runs before crane physics. A direct Close request must hold
## while cables already occupy the band, even if the crane is manually stopped.
static func upper_crossing_occupied(crane) -> bool:
	if crane.config.is_empty():
		return false
	var frame=crane.current_load_pose()
	if crane._guide()!=null and crane._guide().active:
		frame=crane._guide().load_pose()
	return crane._upper_envelope(frame,crane._beam_pose(),crane.attached_count()>0).intersects(upper_band())

## Upper uses the existing cable crossing band, including an empty/stopped rig.
## Lower tests current payload and rig bounds against the measured swing bands.
static func gantry_occupant(crane, front: String) -> String:
	if crane.config.is_empty():
		return ""
	if front=="upper":
		return "crane" if crane.upper_crossing_occupied() else ""
	if front!="lower":
		return ""
	# The rider platform hangs beside the hook and can sit in the lower swing.
	if crane.get("ride")!=null and crane.ride.visible:
		var deck: AABB=crane.ride.bounds_at(crane._beam_pose())
		for band in lower_bands():
			if deck.intersects(band):
				return "crane"
	if crane.attached_count()==0 or not is_instance_valid(crane.load_body):
		return ""
	var envelopes: Array[AABB]=[]
	var solids: Array[Dictionary]=[]
	Sweep.collect_shapes(crane.load_body,Transform3D.IDENTITY,solids)
	for entry in solids:
		var bounds: Variant=Sweep.local_bounds(entry.shape)
		if bounds!=null:
			envelopes.append(entry.transform*bounds)
	var frame=crane.current_load_pose()
	var adapter=crane._adapter()
	if adapter!=null:
		for entry in adapter.rig_solids(frame):
			envelopes.append(entry.world*Sweep.local_bounds(entry.shape))
	else:
		var head=crane._beam_pose()
		var rig=crane._upper_envelope(frame,head,true)
		var bottom=head.origin.y-.1
		for index in crane.points.size():
			bottom=minf(bottom,crane._cable_position(frame,index).y-.05)
		rig.position.y=bottom
		rig.size.y=maxf(0,float(crane.config.spec.get("overhead_y",23))-bottom)
		envelopes.append(rig)
	for bounds in envelopes:
		for band in lower_bands():
			if bounds.intersects(band):
				return crane._load_title(crane.task)
	return ""

## Beam over the load's lifting points at its rig clearance; rig adapters may replace it.
static func default_beam_for_load(crane, frame: Transform3D) -> Transform3D:
	var spec: Dictionary=crane.config.spec
	# Routes without a rig clearance (the leg members) hang the beam a fixed
	# height over the load datum, as their receiver lift does (beam_at).
	if not spec.has("rig_clearance"):return Transform3D(Basis.IDENTITY,frame.origin+Vector3.UP*.88)
	var points: Array[Vector3]=crane.points
	var center=Vector3.ZERO
	var top=-INF
	for point in points:
		var world: Vector3=frame*point
		center+=world
		top=maxf(top,world.y)
	center/=points.size()
	center.y=top+float(spec.rig_clearance)
	center+=frame.basis*AssemblyRuntime.vec(spec.get("rig_center_offset",[0,0,0]))
	if spec.has("rig_min_height"):
		center.y=maxf(center.y,frame.origin.y+float(spec.rig_min_height))
	return Transform3D(Basis.IDENTITY,center)
