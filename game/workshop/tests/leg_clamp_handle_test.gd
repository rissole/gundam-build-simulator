extends "res://tests/kit/rig_input_section.gd"
## The leg clamps' handle through the player's input, from the left leg's
## docking (leg_clamp_handle_right_test: the right leg). At the leg rig the
## closed handle refuses; docked, a short pull springs back, a pull past its
## centre throws it and the clamps let go by themselves; pushed up again they
## grab, and once more they let go. Lowered in the bay it refuses. Back at the
## table a pull down closes the right clamps (left leg: that makes the right
## leg active). Wherever it is worked the player reaches both ends of its swing,
## and from the snap, E still down, they can turn to both clamps as they run and
## walk off; the clamps never move the handle. A rig applied with its clamps
## part-way runs them on to the nearer end. The crane's trips name open clamps.
## Supplied: the table, cart and tower between, and the hip work. Mechanical
## evidence only.
const LANE_NAME = {"left":"L","right":"R"}

func side() -> String:return "left"
func tag() -> String:return "LEG_CLAMP_HANDLE_"+side().to_upper()
## What a crane trip to `leg` is refused with.
func crane_says(leg: String) -> String:
	for task in game.equipment.get_equipment("service_crane").tasks.values():
		if task.owner==leg:return rail.receiving_error(task.load_uid)
	return "no trip"
func bar(lane: String) -> Vector3:return rail.kit.grip_point("clamps_"+lane)

## Which of `lane`'s clamps the player can see from where they stand (its head
## or its nose), and which of those are in frame without turning.
func sees_clamps(lane: String) -> Dictionary:
	var out:={"sight":[],"frame":[]}
	for station in ["shin","fork"]:
		var own: Array=["Head","Nose","Strut"].map(func(part):return rail.layout.cradle.pieces["Cradle%s_%s_%s"%[part,LANE_NAME[lane],station]])
		for piece in own.slice(0,2):
			var at: Vector3=piece.shape.global_position
			if not game.targeting.can_see(at,own.map(func(p):return p.body),true,.3,game.camera.global_position):continue
			if station not in out.sight:out.sight.append(station)
			if game.camera.is_position_in_frustum(at) and station not in out.frame:out.frame.append(station)
	return out

## With E still down after the snap: the pull's leftover leaves the view alone,
## then the mouse turns it to both clamps while they run, and the feet walk.
func watch_clamps(lane: String, way: int, label: String) -> void:
	var view: Basis=game.camera.global_basis;var grab: Dictionary=rail.kit.grab
	await heave(way*90.0,6)
	expect(game.camera.global_basis.is_equal_approx(view),label+": what is left of the pull doesn't move the view")
	await frames(8)
	var clamp_at: Array=["shin","fork"].map(func(station):return rail.layout.cradle.pieces["CradleHead_%s_%s"%[LANE_NAME[lane],station]].shape.global_position)
	await look_to((clamp_at[0]+clamp_at[1])/2,15)
	var now: Dictionary=sees_clamps(lane)
	expect(rail.moving and now.frame.size()==2,label+": E still down, both clamps are in view as they run (release %.2f), got %s"%[rail.release,now])
	var feet: Vector3=game.player.global_position
	driver.key(KEY_S);await frames(12);driver.key(KEY_S,false);await frames(6)
	expect(game.player.global_position.distance_to(feet)>.15,label+": and the feet walk (%.2f m)"%game.player.global_position.distance_to(feet))
	expect(rail.moving and rail.kit.grab==grab and game.desktop_input.held_control().get("kit_id","")=="clamps_"+lane,label+": the bar isn't taken again (release %.2f)"%rail.release)

## A whole throw by hand: held short it springs back, then past the centre.
func whole_throw(lane: String, verb: String, way: int, label: String) -> void:
	var id: String="clamps_"+lane;var done: float=5.0 if verb=="Release" else 0.0;var was: float=5.0-done
	# Back at rest after a refused pull just before.
	await frames(20)
	if not await take(rail,id,label,verb):return
	var from: Vector3=bar(lane);var pull: Basis=game.camera.global_basis;var feet: Vector3=game.player.global_position
	await heave(way*130.0,12,24)
	var short: Vector3=bar(lane)
	expect((from.y-short.y)*way>.02 and rail.release==was and not rail.moving and not rail.kit.grab.get("spent",false),label+": a short pull moves the bar %.2f m and no clamp"%(from.y-short.y))
	await let_go();await frames(20)
	expect(bar(lane).distance_to(from)<.002 and rail.release==was,label+": let go short, it springs back")
	if not await take(rail,id,label,verb):return
	await heave(way*420.0,24)
	var ticks: int=24
	while ticks<54 and not rail.kit.grab.get("spent",false):await frames(1);ticks+=1
	expect(rail.kit.grab.get("spent",false),label+": it goes over centre in %.2f s"%(ticks/60.0))
	expect(game.camera.global_basis.is_equal_approx(pull) and game.player.global_position.distance_to(feet)<.01,label+": the view and the player hold still")
	var thrown: int=Engine.get_physics_frames()
	await watch_clamps(lane,way,label)
	var to: Vector3=bar(lane)
	expect((from.y-to.y)*way>.25,label+": the bar went %s %.2f m"%["down" if way>0 else "up",absf(from.y-to.y)])
	expect(rail.moving and rail.service_goal==done,label+": the clamps run by themselves (release %.2f) %s"%[rail.release,rail.blocked_reason])
	var strayed: float=0.0;var count: int=0
	while rail.moving and count<240:
		await frames(1);count+=1;strayed=maxf(strayed,bar(lane).distance_to(to))
	var took: float=(Engine.get_physics_frames()-thrown)/60.0
	await let_go()
	expect(rail.release==done and not rail.moving,label+": they finish (release %.2f) %s"%[rail.release,rail.blocked_reason])
	expect(absf(took-2.0)<.3,label+": in about two seconds (%.2f s after the snap)"%took)
	expect(strayed<.002,label+": the clamps don't move the handle (%.3f m)"%strayed)
	expect(rail.kit.live[id].get("p",-1.0)==(0.0 if done==5 else 1.0),label+": the handle rests on its stop")

## The other way while they run: the clamps turn round and grip again.
func turn_back() -> void:
	var id: String="clamps_"+side()
	if not await take(rail,id,"docked, thrown and thrown back","Release"):return
	await heave(420.0,24,20);await let_go();await frames(20)
	if not await take(rail,id,"docked, thrown back while they run","Close"):return
	await heave(-420.0,24,20);await let_go()
	expect(rail.moving and rail.service_goal==0 and rail.release>0,"thrown back on the way, the clamps turn round (release %.2f)"%rail.release)
	for tick in 240:
		if not rail.moving:break
		await frames(1)
	expect(rail.release==0 and rail.engaged,"and grip again")

## A rig applied as it was partway through a release: before halfway its clamps
## grip again, past it they let go, and the handle and the tower agree. Ends
## gripping, supplied.
func applied_part_way() -> void:
	var gripping: Dictionary=rail.capture()
	for goal in [0.0,5.0]:
		var label: String="applied part-way to %.0f"%goal
		expect(rail.request("clamps").is_empty(),label+": supplied, the clamps start")
		for tick in 120:
			if rail.release>=(2.0 if goal==0 else 3.0):break
			await frames(1)
		var part: Dictionary=rail.capture()
		expect(rail.moving and rail.validate(part).is_empty(),label+": release %.1f is a valid state"%rail.release)
		rail.apply(part);await frames(3)
		var verb: String="Close" if goal==5 else "Release"
		expect(rail.moving and rail.service_goal==goal and rail.kit.verb("clamps_"+side())==verb,label+": it runs on and offers %s, got %.0f %s"%[verb,rail.service_goal,rail.kit.verb("clamps_"+side())])
		for tick in 120:
			if not rail.moving:break
			await frames(1)
		var tower: String=rail.kit_error("tower_"+side(),0)
		expect(rail.release==goal and rail.engaged==(goal==0) and (tower=="Release the leg clamps first.")==(goal==0),label+": it ends there (%.1f), and the tower agrees: %s"%[rail.release,tower])
	rail.apply(gripping);await frames(3)

## The bar's height from the floor, closed and open.
func placed(lane: String, closed: float, open: float, label: String) -> void:
	var root: Transform3D=handle_frame(rail,"clamps_"+lane);var length: float=rail.kit.parts["clamps_"+lane].grip.position.y
	var at: Array=[(root*Vector3(length,0,0)).y,(root*Vector3(0,length,0)).y]
	expect(absf(at[0]-closed)<.02 and absf(at[1]-open)<.02,label+": the bar is %.2f m up closed and %.2f m open"%at)

func run() -> void:
	if not await begin(side()+"_leg_dock"):finish(tag());return
	var id: String="clamps_"+side()
	placed(side(),.47,.80,"at the leg rig")
	await refused(rail,"kit:"+id,"Pull back the foot clamp first.","at the leg rig, holding the leg",true)
	await step_off()
	var error: String=stages.tail_stroke(rail,"away")
	if error.is_empty():error=stages.index_to(rail,rail.spec.lanes[side()])
	for gallery in ["gallery_l","gallery_r"]:
		if error.is_empty():error=stages.gallery_to(rail,gallery,0)
	if error.is_empty():error=stages.jog(rail,"travel+")
	if error.is_empty():error=stages.gantry_front("lower",true)
	if error.is_empty():error=stages.seat_leg(rail)
	expect(error.is_empty() and rail.supports_seated(side()+"_leg"),"supplied: the leg docked: "+error)
	await refused(rail,"kit:"+id,"Fit the hip retention and lock pins first.","docked, the hip not yet retained",true)
	await step_off()
	stages._fill("pelvis")
	expect(stages._mount_cylinders(side()).is_empty(),"supplied: the cylinders")
	stages._fill("pelvis")
	expect(stages.gantry_front("lower",false).is_empty(),"supplied: the lower gantry closes")
	var locks=game.equipment.get_equipment("captive_controls")
	for pin in locks.specs:
		if pin.begins_with(side()+"_"):locks.request(pin)
	stages.settle(game.equipment.get_equipment("workshop_access"))
	placed(side(),2.25,1.92,"docked")
	await whole_throw(side(),"Release",1,"docked, release")
	expect(not rail.engaged and rail.release==5,"the hip carries the leg")
	await whole_throw(side(),"Close",-1,"docked, grab again")
	expect(rail.engaged and rail.release==0,"the strongback holds the leg again")
	if side()=="left":
		await turn_back()
		await applied_part_way()
	if not await clamps(id,"docked, release again","Release",1):finish(tag());return
	await step_off()
	error=stages.jog(rail,"rise-")
	expect(error.is_empty(),"supplied: the empty tower down: "+error)
	placed(side(),.47,.80,"lowered in the bay")
	await refused(rail,"kit:"+id,"Open the lower gantry first.","lowered in the bay",true)
	await step_off()
	error=stages.jog(rail,"travel-")
	if error.is_empty():error=stages.index_to(rail,rail.spec.station_x)
	expect(error.is_empty(),"supplied: the rig home: "+error)
	if side()=="left":
		await refused(rail,"kit:clamps_left","Use the right leg clamps.","home, the left leg on its hip")
		expect(crane_says("right_leg")=="Close the right leg clamps first.","home, the right leg's crane trip names its clamps: "+crane_says("right_leg"))
		await whole_throw("right","Close",1,"home, close the right clamps")
		expect(crane_says("right_leg").is_empty(),"and its crane trip is free to land: "+crane_says("right_leg"))
		expect(rail.active_assembly=="right_leg" and rail.lane=="right" and rail.hand()==1 and rail.release==0,"closing the right clamps makes the right leg active")
	finish(tag())
