extends "res://tests/kit/harness.gd"
## A green ghost is a promise (playtest, 2026-12-23: F01 refused the outer rear
## rail at its glowing seat with "Blocked. Pull it clear first."). From the foot
## stage's staged save, the rail is taken from its shelf with E and walked to
## three stands round the Foot cradle, aimed at its seat: the hand's carry point
## lies inside the cradle, so the held rail rests against or under a rear clamp
## and the straight path is blocked from at least one stand. Placement draws the
## part back, lifts it over and lowers it in (SolidHandling.approach_contact):
## every stand is accepted, and the click installs the rail. Refusals name the
## carried part and what it hits (player_names.gd), never "it".
const Driver=preload("res://tests/kit/player_driver.gd")
const Names=preload("res://scripts/player_names.gd")
const SEAT="FA-100__001"
## Stands round the seat (bearing degrees, metres): the near side of the cradle.
const STANDS=[[90,1.4],[120,1.4],[150,1.4]]
var game: Node
var driver

func _initialize() -> void:call_deferred("run")

func run() -> void:
	var started:=Time.get_ticks_msec()
	game=await boot_workshop("foot")
	driver=Driver.new(game)
	var bin: Node3D=game.bins["fa-100-a"]
	var front: Vector3=bin.global_transform*Vector3(0,.13,.27)
	var feet: Vector3=front+bin.global_basis.z*1.25;feet.y=.025
	await driver.stage_aim("at the outer rear rail's shelf",front,feet)
	driver.tap(KEY_E)
	await frames(3)
	var held: String=game.model.held_item()
	expect(held==SEAT,"E at the shelf takes the outer rear rail (%s)"%held)
	if held!=SEAT:return finish(started)
	var seat: Transform3D=game.components.slot_pose("foot",SEAT)
	var point: Vector3=game.components.slot_point("foot",SEAT)
	driver.stage_pose("beside the Foot cradle, the rail in hand",Vector3(point.x-1.6,.025,point.z+2.4))
	await frames(60)
	var straight_blocked:=0
	for stand in STANDS:
		var bearing: float=deg_to_rad(stand[0])
		var arrived: bool=await driver.walk(Vector3(point.x+cos(bearing)*stand[1],.025,point.z+sin(bearing)*stand[1]),600)
		driver.look(point);await frames(30);driver.look(point);await frames(2)
		game.automation.refresh_target()
		var label: String="from %d° %.1f m"%[stand[0],stand[1]]
		expect(arrived,label+": the player walks there with the rail")
		var aimed: bool=game.target.get("type","")=="component" and game.target.get("sid","")==SEAT
		expect(aimed,label+": aiming at the glow targets the rail's seat")
		if not aimed:continue
		var body: WorkshopPart=game.components.held_body
		if not SolidHandling.sweep_contact(body,body.global_transform,seat,_excluded(body),game.WORLD_MASK).is_empty():straight_blocked+=1
		var error: String=game.components.access()
		expect(error.is_empty(),label+": the green seat accepts the rail (got '%s')"%error)
	expect(straight_blocked>0,"the straight path from the hand is blocked from %d of %d stands, so the lowered approach is what admits them"%[straight_blocked,STANDS.size()])
	_refusal_names()
	await _sealed_seat(seat)
	driver.look(point);await frames(3);game.automation.refresh_target()
	driver.click()
	await frames(3)
	expect(str(game.model.assemblies.foot.slots.get(SEAT,""))==SEAT,"the click lays the outer rear rail in its jaws")
	expect(str(game.manual_progress.tracked().get("title",""))=="Inner rear rail","the manual moves on to the inner rear rail")
	finish(started)

func _excluded(body: WorkshopPart) -> Array[RID]:
	var excluded: Array[RID]=[body.get_rid(),game.assembly_node("foot").get_rid()]
	for exception in body.get_collision_exceptions():excluded.append(exception.get_rid())
	return excluded

## Refusals say what is carried and what it hits, with the next action.
func _refusal_names() -> void:
	var body: WorkshopPart=game.components.held_body
	var clamp: Node=game.equipment.get_equipment("foot_jig").solids.filter(func(solid):return str(solid.name).begins_with("ClampBeamCollision")).front()
	var named: String=Names.blocked(game.model,body,{"collider":clamp})
	expect(named=="Outer rear rail hits the clamp beam. Try from another side.","a clamp beam is named in the refusal (got '%s')"%named)
	var twin: String=Names.blocked(game.model,body,{"collider":body})
	expect(twin=="Outer rear rail hits the other outer rear rail. Try from another side.","two of the same part read 'the other' (got '%s')"%twin)
	var place: String=Names.work_place(game.model,"forefoot")
	expect(place=="toe carriage","the forefoot frame's work place is the toe carriage, not a workbench stand (got '%s')"%place)
	expect(Names.handler(game.model,"","",["crane_rigging"])=="crane","crane-seated connections name the crane")
	var shelf: String=Names.blocked(game.model,body,{"collider":clamp},"Hold the outer rear rail clear and store again.")
	expect(shelf.ends_with("Hold the outer rear rail clear and store again."),"a fixed seat gives its own next action (got '%s')"%shelf)
	var floor_body: Node=game.find_child("floorSolid",true,false)
	expect(floor_body!=null and Names.obstacle(game.model,floor_body)=="floor","the hangar floor is named 'floor'")
	# What a crane is told to rise over, by the place the player knows (2026-12-26).
	for known in [["crane_base_-12_5_19","crane column"],["CraneRack_fork","storage rack"],["finger_left_8_4_floor","gantry deck"],["bulky_jaw_core_0_75_contact","heavy module rig"],
			["core_store_post_-0_35","storage rack"],["CradleBeam_L","leg cart"],["GalleryL_Deck","walkway"],["DeckSolid","balcony"],["arm_cassette_floor_pad_-0_7","arm rig"]]:
		expect(Names.scenery(known[0])==known[1],"%s is named '%s' (got '%s')"%[known[0],known[1],Names.scenery(known[0])])
	var crane: Node=game.equipment.get_equipment("service_crane");var stand: Vector3=crane.console_node.global_position*Vector3(1,0,1)
	var console: Node=crane.find_children("*","StaticBody3D",false,false).filter(func(body):return (body.global_position*Vector3(1,0,1)).distance_to(stand)<.2).front()
	expect(console!=null and Names.obstacle(game.model,console)=="crane console","the crane console is named (got '%s')"%Names.obstacle(game.model,console))
	# A seat no approach reaches (sunk below the floor) refuses through the live path.
	var sunk: Transform3D=game.components.slot_pose("foot",SEAT).translated(Vector3.DOWN*2.0)
	var cold:=Time.get_ticks_usec()
	var refusal: String=game._carry_placement_error(sunk,body,game.assembly_node("foot"))
	print("PLACEMENT_APPROACH refusal with every approach tried: %.2f ms"%((Time.get_ticks_usec()-cold)/1000.0))
	expect(refusal.begins_with("Outer rear rail hits the ") and refusal.ends_with(". Try from another side."),"an unreachable seat is refused by naming the rail and what it hits (got '%s')"%refusal)
	var vague:=RegEx.create_from_string("(?i)\\b(it|this|that)\\b")
	for text in [named,refusal]:expect(vague.search(text)==null,"no vague pronoun in '%s'"%text)

## Review finding (2026-12-23): with the eye within 0.9 m of the seat, the
## held-up pose clamped onto the seat and skipped its sweep, so a seat sealed in
## a closed box was accepted. Every eye distance must refuse it now.
func _sealed_seat(seat: Transform3D) -> void:
	var body: WorkshopPart=game.components.held_body
	var local: AABB=SolidHandling.bounds(body)
	var box: AABB=(seat*local).grow(.03)
	var cage:=StaticBody3D.new();cage.collision_layer=PhysicsLayers.WORLD;cage.collision_mask=0;game.add_child(cage)
	var t:=.03;var c:=box.get_center()
	for wall in [[Vector3(c.x,box.position.y-t/2,c.z),Vector3(box.size.x+2*t,t,box.size.z+2*t)],[Vector3(c.x,box.end.y+t/2,c.z),Vector3(box.size.x+2*t,t,box.size.z+2*t)],
			[Vector3(box.position.x-t/2,c.y,c.z),Vector3(t,box.size.y,box.size.z+2*t)],[Vector3(box.end.x+t/2,c.y,c.z),Vector3(t,box.size.y,box.size.z+2*t)],
			[Vector3(c.x,c.y,box.position.z-t/2),Vector3(box.size.x+2*t,box.size.y,t)],[Vector3(c.x,c.y,box.end.z+t/2),Vector3(box.size.x+2*t,box.size.y,t)]]:
		var shape:=CollisionShape3D.new();var cube:=BoxShape3D.new();cube.size=wall[1];shape.shape=cube;shape.position=wall[0];cage.add_child(shape)
	await frames(2)
	var cam: Camera3D=game.camera
	var saved_cam: Transform3D=cam.global_transform
	var saved_basis: Basis=body.carry_basis
	var aim: Vector3=seat*local.get_center()
	for aligned in [false,true]:
		for distance in [.5,.85,.95,1.3]:
			SolidHandling.clear_approach_cache()
			cam.global_position=aim+Vector3(-distance,0,0);cam.look_at(aim,Vector3.UP)
			body.carry_basis=seat.basis if aligned else cam.global_basis
			var refusal: String=game._carry_placement_error(seat,body,game.assembly_node("foot"))
			expect(not refusal.is_empty(),"a seat sealed in a closed box is refused with the eye %.2f m away%s (got '%s')"%[distance," and the rail square to the seat" if aligned else "",refusal])
	cam.global_transform=saved_cam;body.carry_basis=saved_basis
	cage.queue_free()
	SolidHandling.clear_approach_cache()
	await frames(3)

func finish(started: int) -> void:
	var failed=checks.filter(func(check):return not check.passed).size()
	print("PLACEMENT_APPROACH ","PASS " if failed==0 else "FAIL ",checks.size()," checks, %.1f s"%((Time.get_ticks_msec()-started)/1000.0))
	game.free()
	quit(1 if failed else 0)
