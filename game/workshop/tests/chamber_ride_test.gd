extends "res://tests/kit/crane_ride_check.gd"
## The stock, three magnetic feet, held lift and landing and E release are
## live. Supply the first page of each ring and the four screws afterwards.
## Flight uses the same swept steps as the other ridden crane tests.

func run() -> void:
	if await begin("booster_rings"):
		bind()
		check_marks()
		check_bed()
		for i in [1,2]:
			if not await deliver(i):break
	finish_as("CHAMBER_RIDE")

## The plates that mark a waiting lift lie on it, for every lift of the crane. A finished bell is taken
## by its lip, the last ring it gets: bell_turnover_test looks for its plates once the lip is on.
const BY_THE_LIP := ["bell_over_1","bell_over_2"]
func check_marks() -> void:
	var now: String=crane.task
	var bare := []
	for key in crane.tasks:
		if key in BY_THE_LIP:continue
		crane._select_route(key)
		var lying: Dictionary=ride.marks.poses()
		for id in crane.POINT_IDS:
			if not lying.has(id):bare.append(key+"/"+id)
	expect(crane.tasks.size()>50 and bare.is_empty(),"every lift has its pickup marks on the load: "+str(bare))
	crane._select_route(now)
	crane._refresh()

## The bed and its stools are seen as models over bodies that only the crane and the player meet.
func check_bed() -> void:
	var world: Node3D=game.leg_layout.blockout
	var boxes: Array=world.pieces.values().filter(func(piece):return piece.spec.id.begins_with("chamber_"))
	var models: Array=world.spec.models.filter(func(entry):return entry.model=="bed_stool")
	var beds: Array=world.spec.models.filter(func(entry):return entry.model=="chamber_bed")
	expect(beds.size()==1 and beds[0].node=="Bed","only the low bed remains beside the hip stands")
	var expected := ["chamber_base","chamber_bed"]
	for i in 5:expected.append("chamber_web_"+str(i))
	for i in [1,2]:
		for kind in ["stop","pad","post","seat"]:
			var count := 3 if kind in ["stop","pad"] else 6
			for j in range(1,count+1):expected.append("chamber_%s_%d_%d"%[kind,i,j])
		for j in range(1,7):expected.append("chamber_guide_%d_%d"%[i,j])
	var ids: Array=boxes.map(func(piece):return piece.spec.id)
	ids.sort()
	expected.sort()
	expect(ids==expected,"base, top, five webs and two bodies and six guide pads per stool, with no invisible tie to the hip: "+str(ids))
	expect(boxes.all(func(piece):return not piece.visual.visible and piece.body.collision_layer!=0),"the bed's boxes are bodies only: "+str(boxes.size()))
	expect(models.size()==18 and models.all(func(entry):
		var at: Vector3=AssemblyRuntime.vec(entry.position)
		return world.pieces.values().any(func(piece):return (piece.spec.id.begins_with("chamber_pad_") or piece.spec.id.begins_with("chamber_seat_")) and absf(piece.body.position.x-at.x)<.001 and absf(piece.body.position.z-at.z)<.001)),"a stool stands at each pad of the rings and the flares")

## Lit over the waiting ring, each plate has the ring itself close under it.
func plates_lie(key: String, label: String) -> void:
	var lit: Array=crane.markers.values().filter(func(mark):return mark.visible and mark.material_override==ride.glow)
	expect(lit.size()==3,label+"three pickup marks light: "+str(lit.size()))
	var body: PhysicsBody3D=crane.stock_bodies[crane.tasks[key].load_uid]
	for mark: Node3D in lit:
		var hit: Dictionary=game.get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(mark.global_position+Vector3.UP*.1,mark.global_position+Vector3.DOWN*.1,body.collision_layer))
		expect(hit.get("collider")==body and absf(hit.position.y-mark.global_position.y)<.02,label+"a mark lies on the ring: "+str(mark.global_position)+" "+str(hit.get("position")))

func deliver(i: int) -> bool:
	var key := "wedge_"+str(i)
	var owner := "booster_ring_"+str(i)
	var spec: Dictionary = crane.tasks[key]
	var definition: Dictionary = game.runtime.definition(owner)
	var error: String = game.automation.suspend_at_station(owner,definition.only_station)
	expect(error.is_empty(),owner+" hangs on the assigned stand: "+error)
	if not error.is_empty():return false
	var why: String = crane._ready_error(key)
	var lit: Array = game.equipment.answer_controls(why)
	expect(not why.is_empty() and lit.size()==1 and lit[0].node==game.assembly_node(owner),key+" cannot be collected before the catch and dowel, and the screw ring is lit: "+why)
	expect(crane._start_error(crane.tasks["rings_over_"+str(i)]) == "Finish the chamber rings","unfinished, the rings don't go: "+crane._start_error(crane.tasks["rings_over_"+str(i)]))
	for sid in definition.manual[0].slots:stages._fill(owner,[sid])
	var latch: Node = game.equipment.get_equipment("ring_catch")
	latch.pull(owner,1.0)
	latch.physics(.2)
	await frames(3)
	var label := key+" ride: "
	expect(crane.next_route()==key and crane._ready_error(key).is_empty(),label+"the level pilot opens the trip: "+crane._ready_error(key))
	error=await teleport_to_crane()
	expect(error.is_empty() and ride.rider()!=null and crane.task==key,label+"teleport aboard: "+error)
	if not error.is_empty() or crane.task!=key:return false
	plates_lie(key,label)
	expect(crane.hardware_count()==0 and crane.fastener_slots.size()==4,label+"the catch screws do not retain the wedge")
	driver.look(ride.operate_cap.global_position)
	expect(game.target.get("action")=="ride:operate",label+"aim at Operate")
	driver.tap(KEY_E)
	await frames(2)
	if not ride.controls_ui.is_open:
		expect(false,label+"Operate takes the controls")
		return false
	var pickup: Vector3=ride._pickup_beam().origin
	if not await fly_legs([[Vector3(ride.hook.x,CRUISE,ride.hook.z),"rise"],
			[Vector3(pickup.x,CRUISE,pickup.z),"crossing"],[pickup+Vector3.UP*.5,"descent"]],label):return false
	await board()
	expect(ride.in_pickup_zone() and ride.ghost_ready,label+"pickup lights green")
	await hold_key(KEY_C,func():return ride.docked())
	expect(ride.docked(),label+"down to the wedge: "+ride.blocked_reason)
	if not ride.docked():return false
	check_feet(label,false)
	await hold_key(KEY_SPACE,func():return not ride.blocked_reason.is_empty(),15)
	expect(ride.docked() and crane.attached_count()==0,label+"no lift before engagement")
	if not await engage(label):return false
	check_feet(label,true)
	await hold_key(KEY_SPACE,func():return ride.phase=="fly")
	expect(ride.carrying(),label+"lift clear of the three pads: "+ride.blocked_reason+" "+crane.blocked_reason)
	if not ride.carrying():return false
	expect(not ride.release_error().is_empty(),label+"no midair release")
	var hung: Transform3D = ride.load_frame
	var saved: Dictionary = crane.capture()
	var issues: Array = crane.validate(saved)
	expect(issues.is_empty(),label+"carried save: "+str(issues))
	if not issues.is_empty():return false
	crane.apply(saved)
	await frames(2)
	expect(ride.carrying() and ride.load_frame.is_equal_approx(hung),label+"resume at the same height")
	check_feet(label,true)
	var dest: Vector3=ride.landing().origin
	if not await fly_legs([[Vector3(hung.origin.x,dest.y,hung.origin.z),"loaded rise"],
			[Vector3(dest.x,dest.y,hung.origin.z),"transverse carry"],[dest,"line up"]],label):return false
	await board()
	if not ride.in_landing_zone() or not ride.ghost_ready:
		expect(false,label+"landing lights green: "+str([crane._sweep(crane.route[-2],crane.route[-1]),crane.motion_obstruction,game.runtime.node(owner).global_transform,crane.receiver_pose,ride._capture_error(),ride._landing_error(),ride._way_down_error(),ride.rider(),ride.controls_ui.is_open,ride.phase,ride.load_frame.origin,dest]))
		return false
	pace=3
	await hold_key(KEY_C,func():return crane._installed() and crane.motion.is_empty() or not crane.blocked_reason.is_empty(),900)
	pace=1
	expect(crane._installed() and game.model.assemblies[owner].slots[spec.slot]==spec.load_uid,label+"down onto the dowel: "+ride.blocked_reason+" "+crane.blocked_reason)
	if not crane._installed():return false
	check_feet(label,true)
	await stand_clear(label)
	expect(ride.lamps.size()==2 and ride.lamps.all(func(lamp):return lamp.visible),label+"two landing lamps stand on the bench: "+str(ride.lamps.map(func(lamp):return [lamp.visible,lamp.global_position])))
	expect(crane.hardware_count()==0 and not crane.secured() and ride.release_error().is_empty(),label+"pilot supports the wedge before the four screws")
	driver.look(ride.magnets_cap.global_position)
	expect(game.target.get("action")=="ride:magnets" and game.target.get("label")=="Magnets · Release",label+"aim at Release")
	driver.tap(KEY_E)
	await frames(2)
	expect(crane.attached_count()==0 and crane._installed(),label+"release keeps the wedge seated")
	check_feet(label,false)
	expect(crane.validate(crane.capture()).is_empty(),label+"save after release")
	var height: float=ride._deck_world().y
	await hold_key(KEY_SPACE,func():return ride._deck_world().y>height+1,300)
	expect(ride.phase=="fly" and crane._installed(),label+"withdraw through the bore")
	ride.controls_ui.shut()
	game.player.global_position=PlayerDriver.on_pad(crane)
	game.player.velocity=Vector3.ZERO
	await frames(3)
	stages._fill(owner,definition.ring_catch.groups["H-12035@track"])
	expect(game.model.milestone(owner,"ready") and game.model.integrity_errors().is_empty(),label+"all four screws secured")
	return game.model.milestone(owner,"ready")

func check_feet(label: String, extended: bool) -> void:
	var lip: Vector3=crane.load_pose().origin-Vector3(.0223976,.0129657,-.0008647)
	var shoes: RefCounted=game.equipment.get_equipment("ring_catch").shoes
	expect(crane.END_IDS.size()==3,label+"three feet")
	for id in crane.END_IDS:
		var foot: MeshInstance3D=shoes.feet[id]
		var edge: Vector3=foot.global_transform*(shoes.FOOT*Vector3(.5,.5,0))-lip
		var radius := Vector2(edge.x,edge.z).length()
		expect(foot.is_visible_in_tree() and absf(radius-(.452 if extended else .350))<.0001 and absf(edge.y-(0 if extended else -.004))<.0001,
			label+id+(" under the lip" if extended else " clear of the lip")+": "+str(edge))

## The lifting gear stands in the ring's bore, feet out, and touches nothing of the stand under it.
func stand_clear(label: String) -> void:
	const ALONE := 1<<30
	var latch: Node = game.equipment.get_equipment("ring_catch")
	var body := StaticBody3D.new()
	body.collision_layer = ALONE
	game.add_child(body)
	for piece: MeshInstance3D in latch.rings[latch.wedge_owner[crane.config.spec.load_uid]].support.get_children():
		var shape := CollisionShape3D.new()
		shape.shape = piece.mesh.create_trimesh_shape()
		body.add_child(shape)
		shape.global_transform = piece.global_transform
	await frames(2)
	var space: PhysicsDirectSpaceState3D = game.get_world_3d().direct_space_state
	var met := []
	var query := PhysicsShapeQueryParameters3D.new()
	query.collision_mask = ALONE
	for solid in latch.shoes.solids(crane.load_pose()):
		query.shape = solid.shape
		query.transform = solid.world
		for hit in space.intersect_shape(query,4):met.append([hit.shape,solid.world.origin])
	var probe := SphereShape3D.new();probe.radius = .03
	query.shape = probe
	query.transform = Transform3D(Basis.IDENTITY,body.get_child(1).global_transform*Vector3(-.60,0,0))
	expect(not space.intersect_shape(query,1).is_empty(),label+"the check finds the stand's own arm")
	expect(met.is_empty(),label+"the lifting gear is clear of the stand: "+str(met))
	body.free()
