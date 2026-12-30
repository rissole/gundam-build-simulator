extends "res://tests/chest_frame_crane_input_test.gd"
## The front pair of lifting posts by real input: each off rack A by one magnet, down into the smooth top of its bracket,
## let go, and screwed home from the floor with the mouse circled. Until it is down the washer waits. Supplied: the covers, blocks and pads before them, and what goes on from below.
const Refusal = preload("res://scripts/refusal.gd")
const RoundTrip = preload("res://tests/kit/save_roundtrip.gd")
var threads: Node3D
var looked:=false
var down_there: Vector3

func named() -> String:return "CHEST_POSTS_INPUT"
func mine() -> Array:
	if not test_part("second"):return [1]
	if not test_part("first"):return [2]
	return [1,2]

func run() -> void:
	if not await start("chest_covers"):finish_as(named());return
	bind();threads=game.equipment.get_equipment("thread_wind");driver=PlayerDriver.new(game)
	var manual: Array=game.runtime.definition(BASE).manual
	var first: int=manual.find_custom(func(row):return row.title=="First lifting post")
	for page in range(manual.find_custom(func(row):return row.title=="Rib covers"),first+mine()[0]-1):given(manual[page].slots)
	await frames(6)
	for n in mine():
		var page: int=first+n-1;var uid:="CH-261__%03d"%n
		await fly("post_%d"%n)
		if game.model.assemblies[BASE].slots[uid]!=uid:break
		await screwed(uid,manual[page].slots.filter(func(sid):return sid!=uid),n==mine()[0])
		given(manual[page].slots);await frames(6)
		expect(game.manual_progress.status(BASE,page)=="done",manual[page].title+" is done")
	expect(game.model.integrity_errors().is_empty(),"the model holds")
	finish_as(named())

func given(slots: Array) -> void:
	var open: Array=slots.filter(func(sid):return game.model.assemblies[BASE].slots[sid].is_empty())
	if open.is_empty():return
	Staging.fill(game,BASE,open)
	for sid in open:threads.supplied(BASE,sid)

func key(uid: String) -> String:return BASE+"."+uid

## Stood in its bracket, it is wound down.
func screwed(uid: String, after: Array, first: bool) -> void:
	var seat: Vector3=(game.assembly_node(BASE).global_transform*game.runtime.local_slot_pose(BASE,uid,false)).origin
	var piece: Node3D=threads._piece(key(uid))
	expect(absf(piece.global_position.y-seat.y-.16)<.002,"let go, it stands .16 over its seat: %.3f"%(piece.global_position.y-seat.y))
	expect(game.equipment.slot_state_error(BASE,after[0])=="Screw in the lifting post","the washer waits until it is down: "+game.equipment.slot_state_error(BASE,after[0]))
	var row: Dictionary=game.manual_placement_guidance.current_objective(game.manual_progress.tracked())
	expect(row.get("command","")=="wind","the manual asks for it to be screwed in: "+str(row).left(200))
	if first:await led(uid)
	var from: Array=[];var stands: Array=stood_round(seat)
	for feet in stands:
		await driver.stage_aim("the post from the floor",threads._spot(key(uid)),feet);await frames(3)
		if game.target.get("action","")=="wind:"+key(uid) and game.targeting.offered_key=="Hold E":from.append(feet)
	expect(from.size()>=6,"%s is offered from %d of %d stands on the floor round it: %s"%[uid,from.size(),stands.size(),game.hud.target_label.text])
	if from.is_empty():return
	await driver.stage_aim("the post from the floor",threads._spot(key(uid)),from[from.size()/2]);game.camera.rotate_object_local(Vector3.UP,.25);game.automation.refresh_target();await frames(3)
	expect(game.target.get("controller")!=threads and game.manual_control_guidance.visible_controls.has(piece),"looked past, it glows")
	await driver.stage_aim("the post from the floor",threads._spot(key(uid)),from[from.size()/2]);await frames(4)
	expect(threads.arrows.ghost.visible and threads.arrows.ghost.get_child_count()==3,"arrowheads show which way: %d"%threads.arrows.ghost.get_child_count())
	var arrow: Transform3D=threads.arrows.ghost.get_child(1).global_transform.orthonormalized()
	var before: Vector3=piece.global_basis.x
	driver.key(KEY_E);await frames(2)
	await driver.circle(.5,60,72)
	var out: Vector3=(arrow.origin-piece.global_position).slide(Vector3.UP).normalized()
	expect(arrow.basis.x.dot(Vector3.DOWN.cross(out))>.5 and before.cross(piece.global_basis.x).y<0.0,"clockwise from above, as they point, it goes down")
	await driver.circle(1.5,60,72)
	expect(threads.home[key(uid)]>.2 and threads.home[key(uid)]<1.0,"part of the way after two circles: %.2f"%threads.home[key(uid)])
	driver.key(KEY_E,false);await frames(4)
	if first:await kept(uid)
	await driver.stage_aim("the post again",threads._spot(key(uid)),game.player.global_position);await frames(3)
	driver.key(KEY_E);await frames(2)
	for i in 12:
		if threads.home[key(uid)]==1.0:break
		await driver.circle(1.0)
	driver.key(KEY_E,false);await frames(4)
	expect(threads.home[key(uid)]==1.0 and threads._piece(key(uid)).global_position.distance_to(seat)<.002,"it sits on its bracket: %.2f"%threads.home[key(uid)])
	expect(threads.controls().is_empty() and not threads.arrows.ghost.visible,"and is no more offered")
	expect(game.equipment.slot_state_error(BASE,after[0]).is_empty(),"now the washer goes on: "+game.equipment.slot_state_error(BASE,after[0]))
	expect(not game.manual_placement_guidance.pickup_sources().is_empty(),"and glows")

## Up on the crane's platform, too far off to turn it, it doesn't glow: the arrow stands on the floor it is turned from.
func from_the_platform() -> void:
	var uid:="CH-261__%03d"%mine()[0];var piece: Node3D=threads._piece(key(uid))
	var guide: Node=game.manual_control_guidance;var post: Vector3=threads._on(key(uid),0.0)
	ride.controls_ui.shut();driver.look(post);await frames(60)
	var down: Variant=game.manual_cue_marker.pointed
	expect(guide._comes=="down" and not guide.visible_controls.has(piece),"on the platform it doesn't glow: %s, %.2f m off, aboard %s"%[guide._comes,game.camera.global_position.distance_to(threads._spot(key(uid))),ride.rider()!=null])
	expect(down is Vector3 and absf(down.y)<.1 and (down-post).slide(Vector3.UP).length()<1.6,"the arrow stands on the floor by it: "+str(down))
	down_there=down if down is Vector3 else Vector3.ZERO
	ride.controls_ui.open();await frames(3)

func hold_key(code: int, until: Callable, limit: int = 900) -> bool:
	if code==KEY_SPACE and not looked and crane.attached_count()==0 and not threads.controls().is_empty():
		looked=true;await from_the_platform()
	return await super(code,until,limit)

## From there it is offered. Right under its bracket, which hides it, the arrow leads out to where it shows.
func led(uid: String) -> void:
	var guide: Node=game.manual_control_guidance;var post: Vector3=threads._on(key(uid),0.0);var down:=down_there
	var turned := func() -> bool:return game.target.get("action","")=="wind:"+key(uid) and game.targeting.offered_key=="Hold E"
	# Standing or, asked to by the prompt, crouched. Which side of it they look at is only known once they stand there.
	var offered := func(at: Vector3) -> void:
		for once in 2:await driver.stage_aim("where the arrow stood",threads._spot(key(uid)),at)
		await frames(30)
		if not turned.call():
			expect(game.hud.target_label.text.ends_with("Crouch"),"there the prompt asks to crouch: "+game.hud.target_label.text)
			driver.tap(KEY_C);await frames(20)
			for once in 2:await driver.stage_aim("where the arrow stood",threads._spot(key(uid)),at)
			await frames(4)
		expect(turned.call(),"and from there it is offered: "+game.hud.target_label.text)
		if game.crouched:driver.tap(KEY_C);await frames(20)
	await offered.call(down+Vector3.UP*.05)
	var hidden:=0;var middle: Vector3=threads._piece(key(uid)).global_position*Vector3(1,0,1)
	for n in 64:
		var feet: Vector3=middle+Vector3.BACK.rotated(Vector3.UP,n*TAU/16)*(.1+.1*(n/16))+Vector3.UP*.05
		if [1.58,.88].any(func(up):return threads._shows(feet+Vector3.UP*up,key(uid))) or not game.equipment.get_equipment("work_stands").stands_free(feet):continue
		for once in 2:await driver.stage_aim("under its bracket",threads._spot(key(uid)),feet)
		await frames(60)
		if guide._comes!="round":continue
		hidden+=1
		var way: Array=guide.floor_way.way
		expect(not way.is_empty() and game.manual_cue_marker.pointed is Vector3 and game.manual_cue_marker.pointed.distance_to(way[guide.floor_way._at])<.01,"under its bracket the arrow leads out over the floor: "+str(way))
		if way.is_empty():return
		await offered.call(way.back())
		if hidden==2:break
	expect(hidden>0,"right under its bracket it is hidden")

## Floor under and round it, the nearest first.
func stood_round(point: Vector3) -> Array:
	var found: Array=[];var space: PhysicsDirectSpaceState3D=game.get_world_3d().direct_space_state
	var body:=PhysicsShapeQueryParameters3D.new();body.shape=CapsuleShape3D.new();body.shape.radius=.3;body.shape.height=1.7;body.collision_mask=PhysicsLayers.WORLD
	for out in [.7,.9,1.1,1.4]:
		for turn in 16:
			var over: Vector3=point*Vector3(1,0,1)+Vector3.BACK.rotated(Vector3.UP,turn*TAU/16)*out
			var floor:=space.intersect_ray(PhysicsRayQueryParameters3D.create(over+Vector3.UP*.3,over+Vector3.DOWN*.5,PhysicsLayers.WORLD))
			if floor.is_empty() or floor.normal.y<.9:continue
			body.transform=Transform3D(Basis.IDENTITY,floor.position+Vector3.UP*.95)
			if space.intersect_shape(body,1).is_empty():found.append(floor.position+Vector3.UP*.05)
	return found

## Half screwed in, saved and loaded, it stands as far down, and still waits.
func kept(uid: String) -> void:
	var path:="user://chest-posts-%d.json"%OS.get_process_id();var home: float=threads.home[key(uid)]
	var error: String=RoundTrip.Save.new(game,path).write(game.save.snapshot())
	expect(error.is_empty(),"half screwed in it saves: "+error)
	if not error.is_empty():return
	var twin: Node=await RoundTrip.boot_isolated(self,path);var other: Node3D=twin.equipment.get_equipment("thread_wind")
	expect(absf(other.home[key(uid)]-home)<.0001 and absf(other._piece(key(uid)).global_position.y-threads._piece(key(uid)).global_position.y)<.001,"loaded, it stands as far down: %.3f"%other.home[key(uid)])
	twin.get_parent().free();DirAccess.remove_absolute(path)
