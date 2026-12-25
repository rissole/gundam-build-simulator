extends "res://tests/kit/rig_input_section.gd"
## The leg cart's drive bar and the tower's dock button through the player's
## input, from the left leg's docking (leg_ride_dock_right_test: the right).
## leg_ride_out_test: the player walks (and runs) up onto the step, is refused,
## rides the whole lane to the bay with a stop, a step off and saves on the way,
## and walks to the tower. Here, from the bay: docks the leg with held presses,
## lowers the empty tower and rides home. The left leg also starts back down
## after Z. Supplied, besides what the stage lacks: the middles of the long
## strokes (tilt, rise, the empty lowering, most of the ride home), so each
## control is held at its start, its slow-down and its stop; the gantry and the
## hip work between; the left leg's lowering and second seat after Z.
## Mechanical evidence only.
const Save = preload("res://scripts/workshop_save.gd")
const Ride = preload("res://scripts/leg_rig_panel.gd").RIDE
const STEP = "CradleBogie_step"
var PATH := "user://leg-ride-dock-test-%d.json" % OS.get_process_id()

func side() -> String:return "left"
func tag() -> String:return "LEG_RIDE_DOCK_"+side().to_upper()

func floor_piece() -> String:
	var floor=game.equipment.rider_floor(game)
	return str(floor.get_meta("layout_piece","")) if floor!=null else ""

## The rider's place on the step: x and z from the cart.
func seat_at() -> Vector2:
	var at: Vector3=game.player.global_position
	return Vector2(at.x-rail.index_x,at.z-rail.travel_z)

func step_point(z: float = Ride.stand) -> Vector3:return Vector3(rail.index_x+Ride.post.x,Ride.y[1],rail.travel_z+z)

## Solids that the player's body overlaps now.
func inside() -> Array:
	var shape: CollisionShape3D=game.player_collision
	var query:=PhysicsShapeQueryParameters3D.new()
	query.shape=shape.shape;query.transform=(game.player.global_transform*shape.transform).translated(Vector3.UP*.02)
	query.collision_mask=game.player.collision_mask;query.exclude=[game.player.get_rid()];query.margin=-.005
	return game.player.get_world_3d().direct_space_state.intersect_shape(query,4).map(func(hit):return str(hit.collider.get_meta("layout_piece",hit.collider.name)))

## The solids round the player.
func against() -> String:
	var query:=PhysicsShapeQueryParameters3D.new();query.shape=game.player_collision.shape
	query.transform=(game.player.global_transform*game.player_collision.transform).translated(Vector3.UP*.05);query.margin=.15;query.exclude=[game.player.get_rid()]
	return str(game.player.get_world_3d().direct_space_state.intersect_shape(query,8).map(func(hit):return str(hit.collider.get_meta("layout_piece",hit.collider.get_path()))+str(hit.collider.global_position)))

## Drives with `code` held until `until` is true: {ticks, fastest, slipped, blocked}.
func drive(code: Key, until: Callable, limit: int = 900) -> Dictionary:
	var out:={"ticks":0,"fastest":0.0,"slipped":0.0,"off":0,"inside":[],"blocked":""}
	var start: Vector2=seat_at();var last: float=rail.travel_z
	driver.key(code)
	for tick in limit:
		await frames(1)
		out.ticks+=1
		out.fastest=maxf(out.fastest,absf(rail.travel_z-last)*60);last=rail.travel_z
		out.slipped=maxf(out.slipped,seat_at().distance_to(start))
		if not rail.blocked_reason.is_empty():out.blocked=rail.blocked_reason
		if floor_piece()!=STEP:out.off+=1
		if tick%10==0:
			for piece in inside():
				if piece not in out.inside:out.inside.append(piece)
		if until.call():break
	driver.key(code,false)
	return out

func rode(label: String, ride: Dictionary) -> void:
	expect(ride.off==0 and ride.slipped<.05 and ride.inside.is_empty() and ride.blocked.is_empty(),label+": the player stays put on the step, clear of every solid: "+str(ride))

## On the floor east of the step, the open side in both lanes.
func beside(out: float = .95) -> Vector3:
	var at: Vector3=step_point();return Vector3(at.x+out,.05,at.z)

## From the floor beside the cart, walks up onto the step.
func board(label: String) -> bool:
	driver.stage_pose(label+": beside the step",beside(1.4))
	await frames(2)
	var there: bool=await driver.walk(step_point(),300,.06)
	expect(there and floor_piece()==STEP and absf(game.player.global_position.y-Ride.y[1])<.02,label+": the player walks up onto the step (%s, %s)"%[game.player.global_position,floor_piece()])
	return there

## Puts the machine further along its stroke, with nobody aboard.
func skip_to(fields: Dictionary) -> void:
	await let_go();await step_off();await supply(rail,fields)

## Runs aboard from the open side and takes the bar in the same stride: the
## rider stops on the step, and crouching waits.
func run_aboard() -> void:
	driver.stage_pose("a run-up beside the step",beside(1.4));await frames(2)
	driver.look(step_point(Ride.stand)+Vector3(-3,1.6,0));await frames(1)
	driver.key(KEY_SHIFT);driver.key(KEY_W)
	for tick in 90:
		await frames(1)
		if floor_piece()==STEP and seat_at().x<Ride.post.x+.3:break
	var speed: float=Vector2(game.player.velocity.x,game.player.velocity.z).length();var from: Vector2=seat_at()
	driver.key(KEY_W,false);driver.key(KEY_SHIFT,false)
	driver.look(control(rail,"kit:cart").point);game.automation.refresh_target();driver.key(KEY_E);driver.key(KEY_C);driver.key(KEY_C,false)
	await frames(20)
	expect(speed>4 and game.desktop_input.held_control().get("kit_id","")=="cart" and floor_piece()==STEP and seat_at().distance_to(from)<.12 and not game.crouched,"run aboard at %.1f m/s, taking the bar stops the rider within %.2f m, standing (%s)"%[speed,seat_at().distance_to(from),floor_piece()])
	await let_go();await step_off()

## Aims at the bar from the step and takes it.
func grip_bar(label: String) -> bool:
	driver.look(control(rail,"kit:cart").point);await frames(1)
	var p: Dictionary=prompt()
	expect(p.name=="Leg cart" and p.key=="Hold E" and p.verb=="Drive" and p.detail.is_empty(),label+": the bar offers Hold E Drive, got "+_said(p))
	driver.key(KEY_E);await frames(2);game.automation.refresh_target()
	var held: bool=game.desktop_input.held_control().get("kit_id","")=="cart"
	p=prompt()
	expect(held and p.key=="W / S" and p.verb=="Drive",label+": in hand the bar shows W / S, got "+_said(p))
	return held

func ride_out() -> bool:
	var home: float=rail.spec.home_z;var bay: float=rail.spec.bay_z
	# Not aboard, and with a walkway over the ride.
	driver.stage_pose("beside the step",beside());await frames(2)
	driver.look(control(rail,"kit:cart").point);await frames(1)
	var p: Dictionary=prompt()
	expect(p.detail=="Step onto the leg cart first." and p.key.is_empty(),"from the floor the bar refuses, got "+_said(p))
	await step_off()
	expect(stages.gallery_to(rail,"gallery_r",1).is_empty(),"supplied: the right walkway at LOW")
	driver.stage_pose("beside the step",beside());await frames(2)
	driver.look(control(rail,"kit:cart").point);await frames(1)
	p=prompt()
	expect(p.detail=="Stow the right walkway first." and p.key.is_empty(),"under the walkway the bar refuses, got "+_said(p))
	await step_off()
	expect(stages.gallery_to(rail,"gallery_r",0).is_empty(),"supplied: the right walkway stowed")
	await run_aboard()
	if not await board("ride out"):return false
	if not await grip_bar("ride out"):return false
	# E alone lifts the brake: nothing moves, and Space and D do nothing.
	driver.key(KEY_D);driver.key(KEY_SPACE);await frames(20);driver.key(KEY_D,false);driver.key(KEY_SPACE,false)
	expect(rail.travel_z==home and not rail.moving and floor_piece()==STEP and absf(game.player.velocity.x)<.01,"with the brake off and no key the cart and the rider stay put")
	expect(rail.kit.parts.cart.arm.basis.get_euler().x>.3,"the bar is tipped toward the rider")
	# S at the table is a stop: a clack, no words.
	game.hud.toast_label.text="";driver.key(KEY_S);await frames(10);driver.key(KEY_S,false)
	expect(rail.travel_z==home and game.hud.toast_label.text.is_empty() and int(rail.kit.cues("cart").get("clack",0))>0,"S at the table only clacks (\""+game.hud.toast_label.text+"\")")
	# Let go on the way: it stops within half a metre, the rider aboard.
	var boarded: Vector2=seat_at()
	var ride: Dictionary=await drive(KEY_W,func():return rail.travel_z>home+9.3)
	rode("ride out, first stretch",ride)
	expect(ride.fastest>1.9 and ride.fastest<2.05,"it runs at 2 m/s: %.2f"%ride.fastest)
	# A save here puts cart and rider back at the last stop, together.
	var mid: Dictionary=game.save.snapshot()
	var at: Vector2=Vector2(mid.player[0]-rail.index_x,mid.player[2]-float(mid.equipment.leg_rail.travel_z))
	expect(float(mid.equipment.leg_rail.travel_z)==home and at.distance_to(boarded)<.03 and absf(mid.player[1]-Ride.y[1])<.03,"saved mid-ride, cart and rider are both back at the table: %s"%at)
	var from: float=rail.travel_z
	await let_go();await frames(30)
	expect(not rail.moving and rail.travel_z-from<.5 and floor_piece()==STEP,"let go, it stops in %.2f m with the rider aboard"%(rail.travel_z-from))
	expect(rail.kit.parts.cart.arm.basis.get_euler().x<.01,"the bar springs up")
	# Step off either way between stops, and back on.
	for off in [Vector3(-.53,0,0),Vector3(1.3,0,0),Vector3(0,0,-1.1)]:
		var down: Vector3=step_point()+off;down.y=0
		expect(await driver.walk(down,300,.04) and floor_piece()!=STEP and game.player.global_position.y<.06 and inside().is_empty(),"the player steps off beside the cart (%s)"%game.player.global_position)
		# From under the leg you walk back on round the step's foot end.
		if off.x<0:await driver.walk(step_point(Ride.stand-1.1)+off,300,.1);await driver.walk(step_point(Ride.stand-1.1),300,.1)
		expect(await driver.walk(step_point(),300,.06) and floor_piece()==STEP,"and back on")
	await reload("stopped on the lane")
	if not await grip_bar("ride on"):return false
	ride=await drive(KEY_W,func():return not rail.moving and rail.travel_z==bay)
	rode("ride on to the bay",ride)
	expect(rail.travel_z==bay,"the cart reaches the bay in %.1f s more"%(ride.ticks/60.0))
	await frames(20)
	expect(rail.travel_z==bay and not rail.moving and game.hud.toast_label.text.is_empty(),"held on at the bay it rests there, silent")
	# Without letting go: back a little, then to the stop again.
	ride=await drive(KEY_S,func():return rail.travel_z<bay-1)
	rode("back from the bay",ride)
	ride=await drive(KEY_W,func():return not rail.moving and rail.travel_z==bay)
	expect(rail.travel_z==bay,"and to the bay again, E held throughout")
	await let_go()
	await reload("at the bay")
	# Off the step and round the foot end to the tower's stand, on foot.
	var button: Vector3=stand_for(rail,"kit:tower_"+side())
	var route: Array=[step_point(-6.4),Vector3(button.x,0,step_point(-6.4).z),button] if side()=="left" else [Vector3(button.x,0,step_point().z),button]
	for point in route:
		expect(await driver.walk(Vector3(point.x,0,point.z),600) and inside().is_empty(),"at the bay the player walks from the step to the tower's button (%s)"%game.player.global_position)
	return true

## The workshop saved with the player on the step loads with them on it.
func reload(label: String) -> void:
	var file:=FileAccess.open(PATH,FileAccess.WRITE)
	file.store_string(JSON.stringify(game.save.snapshot(),"",false,true));file.close()
	var other=await boot_workshop("",8,{"save_path":PATH})
	await frames(10)
	var cart=other.equipment.get_equipment("leg_rail");var floor=other.equipment.rider_floor(other)
	expect(other.restored_save and cart.travel_z==rail.travel_z and other.player.global_position.distance_to(game.player.global_position)<.05 and floor!=null and str(floor.get_meta("layout_piece",""))==STEP,"saved "+label+" on the step, it loads on the step (%s, cart %.2f)"%[other.player.global_position,cart.travel_z])
	other.free();Save.delete(PATH);await frames(2)
	game.camera.make_current()

## Holds E on the tower's button from its stand until its cap springs up (or
## `until`); letting go is the caller's.
func hold_button(id: String, verb: String, label: String, until: Callable = Callable(), limit: int = 1500) -> int:
	if not await take(rail,id,label,verb):return 0
	for tick in limit:
		await frames(1)
		if rail.kit.grab.get("spent",false) or (until.is_valid() and until.call()):return tick+1
	expect(false,label+": the button's hold ends (%s)"%rail.blocked_reason)
	return 0

func dock_leg() -> bool:
	var id: String="tower_"+side();var other: String="tower_"+("right" if side()=="left" else "left")
	var top: float=rail.spec.dock_rise
	await refused(rail,"kit:"+id,"Open the lower gantry first.","at the bay, the gantry shut")
	await step_off()
	expect(stages.gantry_front("lower",true).is_empty(),"supplied: the lower gantry opens")
	await refused(rail,"kit:"+other,"Use the "+side()+" tower.","the other tower")
	# Let go on the way: it stops there, and a fresh press goes on up.
	await hold_button(id,"Raise","up, first part",func():return rail.tilt_deg>40)
	await let_go();await frames(24)
	var tilt: float=rail.tilt_deg;await frames(10)
	expect(not rail.moving and rail.tilt_deg==tilt and tilt<45,"let go, the tower stops (%.1f°)"%tilt)
	await skip_to({"tilt_deg":84.0})
	tilt=rail.tilt_deg
	if not await take(rail,id,"up, second part","Raise"):return false
	# The view is free: looking up at the hip keeps the button in hand.
	driver.look(Vector3(rail.index_x,9.0,float(rail.spec.bay_z)));await frames(10)
	expect(game.desktop_input.held_control().get("kit_id","")==id and rail.tilt_deg>tilt,"looking up at the hip, the button stays pressed")
	await frames(60)
	expect(is_equal_approx(rail.tilt_deg,90.0) and rail.rise_m>0,"the tower stands the leg up, then lifts it in the same hold (%.1f°, %.2f m)"%[rail.tilt_deg,rail.rise_m])
	await skip_to({"tilt_deg":90.0,"rise_m":top-rail.SEAT_GAP-.12})
	if not await take(rail,id,"up, last part","Raise"):return false
	for tick in 1500:
		await frames(1)
		if rail.kit.grab.get("spent",false):break
	expect(rail.kit.grab.get("spent",false) and is_equal_approx(rail.rise_m,top-rail.SEAT_GAP) and not rail._mounted(),"it stops %.2f m short of the hip, the leg not seated"%(top-rail.rise_m))
	var rise: float=rail.rise_m;await frames(30)
	expect(rail.rise_m==rise and not rail.moving,"still held, it waits there")
	await let_go();await frames(10)
	expect(rail.kit_lamp(id)==1,"its lamp is green at the short stop")
	await hold_button(id,"Seat","seat")
	expect(rail.supports_seated(side()+"_leg") and game.model.assemblies[side()+"_leg"].parent=="pelvis","the second press seats the leg")
	await let_go();await frames(10)
	await refused(rail,"kit:"+id,"Fit the hip retention and lock pins first.","seated",true)
	await step_off()
	return true

## Z on the seated leg sends it back down on the same button.
func take_off() -> void:
	var id: String="tower_"+side()
	var undone: Dictionary=rail.undo("pelvis")
	expect(undone.handled and undone.error=="Lower the tower to take off the "+side()+" leg.","undo names the tower: "+str(undone))
	await hold_button(id,"Lower","take the leg off",func():return rail.rise_m<float(rail.spec.dock_rise)-.6)
	await let_go();await frames(24)
	expect(game.model.assemblies[side()+"_leg"].parent.is_empty() and rail.engaged,"the leg comes off the hip on the tower")
	expect(rail.kit_verb(id)=="Lower","let go on the way down, the button still lowers")
	await step_off()
	var error: String=stages.jog(rail,"rise-")
	expect(error.is_empty() and rail.tilt_deg==0 and rail.rise_m==0 and rail.kit_verb(id)=="Raise","supplied: it lowers onto the cart; the button's next way is up: "+error)
	error=stages.seat_leg(rail)
	expect(error.is_empty() and rail.supports_seated(side()+"_leg"),"supplied: and it seats again in two holds: "+error)

func release_and_home() -> void:
	var id: String="tower_"+side()
	expect(stages.gantry_front("lower",false).is_empty(),"supplied: the lower gantry closes")
	stages._fill("pelvis")
	expect(stages._mount_cylinders(side()).is_empty(),"supplied: the cylinders")
	stages._fill("pelvis")
	var locks=game.equipment.get_equipment("captive_controls")
	for pin in locks.specs:
		if pin.begins_with(side()+"_"):locks.request(pin)
	stages.settle(game.equipment.get_equipment("workshop_access"))
	await refused(rail,"kit:"+id,"Release the leg clamps first.","retained, the clamps still shut")
	await refused(rail,"kit:cart","Release the leg clamps first.","retained, the leg cart")
	await step_off()
	expect(stages.command(rail,"clamps").is_empty(),"supplied: the leg clamps release")
	await refused(rail,"kit:cart","Lower the tower first.","released, the leg cart")
	await hold_button(id,"Lower","empty tower starts down",func():return rail.rise_m<1.0)
	await skip_to({"rise_m":0.0,"tilt_deg":12.0})
	var ticks: int=await hold_button(id,"Lower","empty tower down")
	expect(rail.tilt_deg==0 and rail.rise_m==0 and not rail.engaged and ticks>0,"the held press lowers the empty tower onto its stop")
	await frames(20)
	expect(rail.tilt_deg==0 and not rail.moving,"held on, it stays down")
	await let_go()
	await skip_to({"travel_z":float(rail.spec.home_z)+9.3})
	if not await board("ride home"):return
	if not await grip_bar("ride home"):return
	var ride: Dictionary=await drive(KEY_S,func():return not rail.moving and rail.travel_z==float(rail.spec.home_z))
	rode("ride home",ride)
	expect(rail.travel_z==float(rail.spec.home_z),"it rides home onto the table's stop")
	await let_go()
	var down: Vector3=beside(1.4)+Vector3(0,0,-.3);down.y=0
	expect(await driver.walk(down,300) and floor_piece()!=STEP and inside().is_empty(),"the player steps off at the table (%s, against %s)"%[game.player.global_position,against()])
	# The step rides the table to every notch without meeting anything.
	await step_off()
	for notch in ["parking","station_x"]:
		var x: float=float(rail.spec[notch]) if rail.spec.has(notch) else float(rail.spec.lanes[notch])
		var error: String=stages.index_to(rail,x)
		expect(error.is_empty(),"the table takes the cart and its step to %.1f: %s"%[x,error])

## The table at this leg's hip lane, both walkways stowed, the foot clamp back.
func at_lane() -> bool:
	if not await begin(side()+"_leg_dock"):return false
	var error: String=stages.tail_stroke(rail,"away")
	if error.is_empty():error=stages.index_to(rail,rail.spec.lanes[side()])
	if error.is_empty():error=stages.gallery_to(rail,"gallery_l" if side()=="left" else "gallery_r",0)
	expect(error.is_empty(),"supplied: the foot clamp back, the table at the hip, the walkway stowed: "+error)
	return error.is_empty()

func run() -> void:
	if not await at_lane():finish(tag());return
	await supply(rail,{"travel_z":float(rail.spec.bay_z)})
	if await dock_leg():
		if side()=="left":await take_off()
		await release_and_home()
	finish(tag())
