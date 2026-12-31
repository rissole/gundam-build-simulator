extends "res://tests/kit/crane_ride_section.gd"
## Where the rider's controls sit (playtest 2026-12-24: "i also dont like that
## the crane controls are behind you"). Measured from the layout, the drawn
## panel and every ridden trip's own poses: from where the console stands the
## player, facing the load, the controls are to the side, in reach and in
## sight, and hide neither the load nor the place it goes. Then the arrival by
## real input: E held through the teleport presses nothing, the next E is
## Operate. Look and feel are the user's playtest.
## Furthest a control may be from straight at the load, degrees.
const SIDE := 75.0
## Largest share of the load, or of its place on the receiver, the panel may
## cover: with the hook over its mark, and at the edge of a capture zone.
const COVERED := .03
const COVERED_AT_EDGE := .15
const EYE := 1.65

var panel: Array[Dictionary] = []

func run() -> void:
	# The foot world has an empty hatch frame. Inspect the actual strapped
	# load at its pickup, before the rear hardware is added.
	if test_part("hatch") and not test_part("foot"):
		summary_label="CRANE_CONTROLS_HATCH"
		evidence="res://verification/crane-controls-hatch.json"
		evidence_scope="measured: view of the strapped hatch from the riding platform"
		if not await start("hatch_frame"):finish();return
		bind()
		in_front()
		expect(stages.supply_hatch("hatch_frame",6).is_empty(),"supply through both recesses")
		await frames(4)
		expect(game.model.milestone("hatch_frame","strapped"),"all three plates are aboard")
		clear_view("hatch_over")
		finish()
		return
	summary_label="CRANE_CONTROLS"
	evidence="res://verification/crane-controls.json"
	evidence_scope="measured: the platform controls from the arrival spot on every ridden trip; real keys for the arrival"
	if not await start("foot"):finish();return
	bind();driver=PlayerDriver.new(game)
	in_front()
	# All three faces stay on the original inclined frame and point
	# at the same operating spots, including during deck reconfiguration.
	var face: Node3D = ride.platform.get_node("ControlPanel")
	expect(face.position.is_equal_approx(Vector3(-.14,1,-.54)) and is_equal_approx(face.rotation.x,deg_to_rad(-35)),"Original inclined bridge console")
	for pair in [[ride.operate_cap,Vector3(-.14,0,.065)],[ride.upper_cap,Vector3(.16,0,.046)],[ride.magnets_cap,Vector3(-.41,0,.046)]]:
		expect(pair[0].position.is_equal_approx(pair[1]) and pair[0].get_parent()==face and pair[0].mesh.get_surface_count()==1,
			"Single finished cap on the original centre "+str(pair[1]))
	var hook: MeshInstance3D = ride.root.get_node("HookBlock")
	expect(hook.mesh.get_surface_count()==1 and AABB(Vector3(-.301,-.501,-.301),Vector3(.602,.502,.602)).encloses(hook.mesh.get_aabb()),"Sheave stays in the hook block")
	# The front rail has no first piece in stock: it hangs as nothing until it is built, on its raised stands.
	var stands: Node3D=game.equipment.get_equipment("chest_stands")
	stands.apply({"version":1,"height":float(stands.data.rise)});Staging.fill(game,"chest_rail");await frames(4)
	for key in crane.tasks.keys():
		if key not in ["hang_ring","hatch_over"] and ride.ridden(key) and crane.tasks[key].load_uid not in TRESTLED:clear_view(key)
	# The rail and ring need the same stands. Clear the rail before building the ring.
	var bed: String=stands.data.builds.chest_rail.bed
	expect(game.model.transfer_supported_assembly("chest_rail",bed,"crane_rigging").is_empty(),"Lift the rail off the pads")
	Staging.fill(game,"chest_dock_ring")
	await frames(4)
	clear_view("hang_ring")
	expect(game.model.transfer_supported_assembly("chest_rail","crane_rigging",bed).is_empty(),"Return the test rail")
	crane.station="park";crane._select_route(ride.trip());ride._configure_route();crane._refresh();await frames(3)
	await arrival()
	finish()

## Built on the neck's trestles, which stand only once the legs are finished: crane_neck_controls_test.
const TRESTLED := ["chest_nest","chest_neck","chest_foot"]

## Where the player stands: each trip's own arrival spot.
var spot := Vector2.ZERO

func eye() -> Vector3:
	return Vector3(spot.x,EYE,spot.y)

func caps() -> Dictionary:return {"Operate":ride.operate_cap,"Upper gantry":ride.upper_cap,"Magnets":ride.magnets_cap}

func in_platform(node: Node3D) -> Transform3D:return ride.platform.global_transform.affine_inverse()*node.global_transform

## The hook and load are along the platform's -X.
func in_front() -> void:
	expect(not ride.platform.has_node("ControlPost"),"the old post is gone")
	for mesh in [ride.platform.get_node("ControlPanel"),ride.platform.get_node("ControlStruts")]+ride.platform.get_node("ControlPanel").find_children("*","MeshInstance3D",true,false):
		panel.append({"mesh":mesh.mesh.generate_triangle_mesh(),"inverse":in_platform(mesh).affine_inverse()})
		var box: AABB=in_platform(mesh)*mesh.mesh.get_aabb()
		expect(AABB(Vector3(-.7,0,-.75),Vector3(1.4,1.14,1.5)).encloses(box),mesh.name+" stays inside the rails: "+str(box))
	reachable(ride.STANDING_SPOTS[0])
	for data in ride.spec.routes.values():
		if data.has("standing"):reachable(Vector2(data.standing[0],data.standing[1]))
	var spots: Array=caps().values().map(func(cap):return in_platform(cap).origin)
	expect(spots[2].distance_to(spots[0])>=.25 and spots[2].distance_to(spots[1])>=.5,"the magnet switch stands apart from the other two")

func reachable(from: Vector2) -> void:
	spot=from
	for name in caps():
		var at: Vector3=in_platform(caps()[name]).origin
		var to: Vector3=at-eye()
		var turn: float=absf(rad_to_deg(atan2(to.z,-to.x)))
		expect(turn<=SIDE,name+" is ahead or to the side of a player facing the load: %.0f degrees"%turn)
		expect(to.length()<game.REACH*.6,name+" is within easy reach: %.2f m"%to.length())
		expect(covering(at-to.normalized()*.01).is_empty(),name+" is in sight: "+covering(at-to.normalized()*.01))
	var cap: Vector3=in_platform(ride.operate_cap).origin
	var look: Vector3=(cap+ride.ARRIVAL_AIM-eye()).normalized()
	expect((cap-eye()).cross(look).length()<ride.OPERATE_RADIUS*.75,"the arriving player's aim is well on Operate from "+str(from))

## "" when nothing of the panel lies between the eye and `point`.
func covering(point: Vector3) -> String:
	for part in panel:
		var a: Vector3=part.inverse*eye();var b: Vector3=part.inverse*point
		var hit: Dictionary=part.mesh.intersect_segment(a,b)
		if not hit.is_empty():return "covered at "+str(hit.position)
	return ""

## The share of `points` the panel covers.
func covered(points: PackedVector3Array) -> float:
	var count := 0
	for point in points:
		if not covering(point).is_empty():count+=1
	return float(count)/maxi(1,points.size())

## The later chest builds are still loose stock in the foot world. Assemble
## their profiles in the pickup frame, including the anchored child builds.
func built_shapes(owner: String, parent := Transform3D.IDENTITY) -> Array:
	var result: Array=[]
	for sid in game.runtime.definition(owner).slots:
		var slot: Dictionary=game.model.slot_definition(owner,sid)
		var local: Transform3D=parent*game.runtime.local_slot_pose(owner,sid,false)
		if slot.has("assembly"):
			if slot.has("child_anchor_slot"):local=local*game.runtime.local_slot_pose(slot.assembly,slot.child_anchor_slot,false).affine_inverse()
			result.append_array(built_shapes(slot.assembly,local))
			continue
		var profile: Array=slot.get("collision_shapes",game.model.definitions.parts[slot.accepts].get("collision_shapes",[]))
		for entry in SolidHandling.authored_shapes(profile,game.runtime.sources[slot.pose_source].mesh.get_aabb()):
			entry.transform=local*entry.transform
			result.append(entry)
	return result

## Points over the load's faces, in its own frame.
func surface(shapes: Array, spacing := .25) -> PackedVector3Array:
	var cells := {}
	for entry in shapes:
		var faces: PackedVector3Array=entry.shape.get_debug_mesh().get_faces() if entry.shape is ConvexPolygonShape3D or entry.shape is ConcavePolygonShape3D else PackedVector3Array()
		if entry.shape is BoxShape3D:
			var box:=BoxMesh.new();box.size=entry.shape.size;faces=box.get_faces()
		for i in range(0,faces.size(),3):
			for w in [Vector3(1,1,1)/3,Vector3(.8,.1,.1),Vector3(.1,.8,.1),Vector3(.1,.1,.8),Vector3(.45,.45,.1),Vector3(.1,.45,.45),Vector3(.45,.1,.45)]:
				var p: Vector3=entry.transform*(faces[i]*w.x+faces[i+1]*w.y+faces[i+2]*w.z)
				cells[Vector3i((p/spacing).round())]=p
	return PackedVector3Array(cells.values())

func clear_view(key: String) -> void:
	# At the source: a parked crane carries the next trip's rig (ride.route()).
	spot=ride.arrival_spot(key)
	crane._select_route(key);crane.station="source";ride._configure_route()
	var data: Dictionary=ride.route()
	var frame_bounds := AABB(-crane.rig_size/2,crane.rig_size).grow(.0001)
	for bar in crane.rig_bar.get_children():
		expect(frame_bounds.encloses(bar.transform*bar.mesh.get_aabb()),key+" spreader keeps "+str(bar.name)+" within its sweep")
	expect(is_same(data,ride.spec.routes[key]),key+" is judged by its own ride data")
	var shapes: Array=crane.load_geometry().shapes
	if key in ["pilot_door","chest_turn","left_chest_turn","back_right","tie_right","tie_left"] or key.begins_with("mount_"):
		shapes=built_shapes(crane.uid)
	var points:=surface(shapes)
	# A spine block is barely a cell across. Resample small loads at a finer spacing.
	if points.size()<=10:points=surface(shapes,.0625)
	expect(points.size()>10,key+" has a load to look at: "+str(points.size()))
	var deck:=Transform3D(Basis.IDENTITY,ride._deck_local(data))
	var seen_from := func(beam: Transform3D) -> Transform3D:return (ride._deck_transform(beam,data)*deck).affine_inverse()
	var pickup: Transform3D=crane._station_beam("source",false)
	var source: Transform3D=crane.route[0];var seat: Transform3D=crane.route.back();var high: Transform3D=ride.landing()
	var over: Array=[0.0,""];var edge: Array=[0.0,""]
	var check := func(worst: Array, share: float, where: String) -> void:
		if share>worst[0]:worst[0]=share;worst[1]=where
	# The empty hook over the waiting load, then on it.
	var zone: Dictionary=data.pickup_capture
	var hidden_points: Array[String]=[]
	for lift in [0.0,float(zone.height)*.5]:
		var frame: Transform3D=seen_from.call(pickup.translated(Vector3.UP*lift))*source
		check.call(over,covered(frame*points),"pickup +%.1f"%lift)
		for point in crane.points:
			if not covering(frame*point).is_empty():hidden_points.append("+%.1f"%lift)
	expect(hidden_points.is_empty(),key+": every lifting point shows from over the load: "+str(hidden_points))
	for way in [Vector3.RIGHT,Vector3.LEFT,Vector3.BACK,Vector3.FORWARD]:
		check.call(edge,covered(seen_from.call(pickup.translated(way*float(zone.radius)+Vector3.UP*float(zone.height)))*source*points),"pickup edge "+str(way))
	# The load on the hook, at every pose the trip turns it through.
	for i in crane.route.size():check.call(over,covered(seen_from.call(crane._load_beam(crane.route[i]))*crane.route[i]*points),"carried %d"%i)
	# Its place on the receiver, from over it and from the edge of the landing zone.
	zone=data.landing_capture
	for way in [Vector3.ZERO,Vector3.RIGHT,Vector3.LEFT,Vector3.BACK,Vector3.FORWARD]:
		var inverse: Transform3D=seen_from.call(crane._load_beam(high.translated(way*float(zone.radius)+Vector3.UP*float(zone.height)*(0.0 if way==Vector3.ZERO else 1.0))))
		check.call(over if way==Vector3.ZERO else edge,covered(inverse*seat*points),"receiver "+str(way))
	expect(over[0]<=COVERED,key+": the controls hide none of the load or its receiver: %.0f%% at %s"%[over[0]*100,over[1]])
	expect(edge[0]<=COVERED_AT_EDGE,key+": nor much of them from the edge of a capture zone: %.0f%% at %s"%[edge[0]*100,edge[1]])

## E at the console, kept down, then let go and pressed again.
func arrival() -> void:
	await driver.aim_at_teleporter()
	driver.key(KEY_E);await driver.sent()
	expect(ride.rider()!=null,"E at the console stands the player on the platform")
	for tick in 20:
		var echo:=InputEventKey.new();echo.physical_keycode=KEY_E;echo.pressed=true;echo.echo=true
		game.automation.send(echo);await frames(1)
	game.automation.refresh_target()
	expect(not ride.controls_ui.is_open and game.target.get("action")=="ride:operate" and game.targeting.offered_key=="E","E still held from the console leaves Operate alone, though it is aimed at: "+str(game.target.get("action")))
	expect(game.camera.is_position_in_frustum(crane._beam_pose().origin),"the hook's spreader is in view on arrival")
	var toward: Vector3=ride.platform.global_basis*Vector3.LEFT
	expect((-game.camera.global_basis.z).dot(toward)>.45,"the player arrives turned to the load side, not away from it")
	driver.key(KEY_E,false);await frames(2)
	expect(not ride.controls_ui.is_open,"nor does letting it go")
	driver.tap(KEY_E);await frames(2)
	expect(ride.controls_ui.is_open,"the next E takes the hook controls without moving the aim")
	aims()
	driver.tap(KEY_Q);await frames(2)

## Every spot on a control's face picks that control; the way from one to the
## next always picks one of them, so a near miss never leaves the drive; and
## looking past the panel at the spreader picks none.
func aims() -> void:
	var actions:={"Operate":"ride:operate","Upper gantry":"ride:upper","Magnets":"ride:magnets"}
	var wrong: Array[String]=[]
	for name in actions:
		var cap: MeshInstance3D=caps()[name];var box: AABB=cap.mesh.get_aabb()
		for x in [-.45,0.0,.45]:
			for y in [-.45,0.0,.45]:
				if name=="Operate" and x!=0.0 and y!=0.0:continue
				driver.look(cap.global_transform*Vector3(box.size.x*x,box.size.y*y,0))
				if game.target.get("action")!=actions[name]:wrong.append(name+str(Vector2(x,y))+" "+str(game.target.get("action")))
	expect(wrong.is_empty(),"each control's whole face picks it: "+str(wrong))
	var missed: Array[float]=[]
	var from: Vector3=ride.magnets_cap.global_position;var mid: Vector3=ride.operate_cap.global_position;var to: Vector3=ride.upper_cap.global_position
	for i in 41:
		var at: float=i/20.0
		driver.look(from.lerp(mid,at) if at<=1 else mid.lerp(to,at-1))
		if not str(game.target.get("action")).begins_with("ride:"):missed.append(at)
	expect(missed.is_empty(),"no gap between the controls: "+str(missed))
	driver.look(crane._beam_pose().origin)
	expect(not str(game.target.get("action","")).begins_with("ride:"),"looking at the spreader aims at no control: "+str(game.target.get("action","")))
