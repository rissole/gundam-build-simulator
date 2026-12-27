extends "res://tests/calf_armour_input_test.gd"
## The engine cradle's trip on the live game, worked by hand in the manual's order
## (design/legs/turnover.md): the leg turned rear up with the hip clamp's wheel, the leg
## clamps' handle, the lift's chain and the roll ring; the ride flown on held keys from the
## shelf top down onto the leg; each walkway climbed by its stair, ridden up to HIGH by its
## own lever, and the cradle bolted down from its deck. The way back is rear_up_return_test.
## Along the way: what the crane, the holes and the rig refuse, saves with the cradle on the
## hook and with the player up on a walkway, half bolted, and a walkway left HIGH by a player
## who jumped off it, brought down from the stair.
## Each control is worked from its own stand; the walk between two places far apart is placed.
## While a machine only travels, it runs at `pace` 4 (rig_input_section.gd).
const CRADLE="engine_cradle"
const HOLES=["engine_cradle/washer_1","engine_cradle/bolt_1","engine_cradle/washer_4","engine_cradle/bolt_4"]
## The holes each walkway shows.
const SIDES={"l":[3,4],"r":[1,2]}
## The foot-end holes stand behind the cradle's own body, which the game's aim forgives: any
## place in reach takes the click, but only this many show the hole. The other pages ask for 10.
const FRONT_HOLES:=3
## What stands round the cradle and the knee manifold.
const REAR:=AABB(Vector3(-2.6,.8,-2.6),Vector3(5.2,6.6,5.2))
var flown_saves:=0
var check_fit_cues:=false
var scene: Array

func run() -> void:
	await trip()
	preload("res://scripts/workshop_save.gd").delete(PATH)
	finish_as("REAR_UP_RIDE")

func trip() -> void:
	if not await start("left_leg_build"):return
	bind();driver=PlayerDriver.new(game);pace=4
	if not dock(carrier) or not await supplied(["shin","fork","spar"]):return
	expect(crane.next_route()==CRADLE and asks(CRADLE)=="headstock:grip","the cradle is the next trip, and its page starts at the leg rig: "+crane.next_route()+", "+asks(CRADLE))
	if not await turned_up():return

	# The ride, straight from the console (along the lane first, the crane meets the stairs);
	# the cradle hangs over the hall in the first save.
	if not await ride_route(CRADLE):return
	expect(flown_saves==1,"a save with the cradle on the hook")
	expect(filled(CRADLE) and not crane.secured(),"the leg holds the cradle before its bolts")
	for control in [["roll",-1],["lift",-1],["hip",-1],["table",3]]:
		expect(rail.kit_error(control[0],control[1])=="Secure the Engine cradle before moving the rig.","unbolted, it holds %s: %s"%[control[0],rail.kit_error(control[0],control[1])])
	expect(HOLES.all(func(sid):return game.equipment.slot_state_error(LEG,sid).is_empty()),"its holes are open")
	for side in SIDES:
		if not await bolted_down(side):return
	expect(crane.secured() and crouched.is_empty(),"four washers and four bolts secure the cradle, all fitted standing: "+str(crouched))
	expect(asks(HOLES[0])=="done" and asks(HOLES[3])=="done" and asks("feed_manifold")=="gallery_r:high" and asks("outer_front_stay")=="fit","both walkways down again, their pages done (rear_up_return_test): %s, %s"%[asks(HOLES[0]),asks("outer_front_stay")])
	drawn_cradle()

## Left for later, as in the manual: the thigh stays and the knee's armour.
func on_calf(sid: String) -> bool:return super.on_calf(sid) or sid.get_slice("/",0) in ["outer_stay","inner_stay"]+KNEE.keys()

## The page's rows in turn, each by its own control; after each, the crane and the holes name
## the next one that goes.
func turned_up() -> bool:
	expect(crane._ready_error("inner_shell").begins_with("Fit the LG-440 · Engine cradle before"),"the calf shell waits for the cradle: "+crane._ready_error("inner_shell"))
	waits_for("headstock:grip","Close the hip clamp first.")
	if not await whole_wheel(1,"hip clamp closed"):return false
	waits_for("clamps:release","Release the leg clamps first.")
	if not await clamps("clamps_left","leg clamps open","Release",-1):return false
	waits_for("lift:up","Raise the leg and roll it rear up first.")
	if not await whole_chain(1,"leg raised"):return false
	waits_for("roll:180","Roll the leg rear up first.")
	if not await whole_roll(1,"rolled rear up"):return false
	waits_for("ride_call","")
	var seat: Transform3D=game.components.slot_pose(LEG,CRADLE);var lands: Transform3D=preload("res://scripts/hangar_layout.gd").authored_pose(crane.tasks[CRADLE].receiver_pose)
	expect(seat.origin.distance_to(lands.origin)<.001 and seat.basis.is_equal_approx(lands.basis),"it lands exactly on its seat on the turned leg: "+str(seat.origin-lands.origin))
	return true

func waits_for(row: String, reason: String) -> void:
	expect(asks(CRADLE)==row,"the page asks for %s: %s"%[row,asks(CRADLE)])
	expect(crane._ready_error(CRADLE)==reason,"and the crane says \"%s\": %s"%[reason,crane._ready_error(CRADLE)])
	expect(HOLES.all(func(sid):return game.equipment.slot_state_error(LEG,sid)==reason),"and so do the holes: "+game.equipment.slot_state_error(LEG,HOLES[0]))

## One side of the cradle in the page's order: up the stair, up to HIGH on the walkway, its two
## bolts from the deck, and down again. The left side by its lever and the stair, with the save up there;
## the right side by a jump over the low rail, and its lever from the stair.
func bolted_down(side: String) -> bool:
	var stand: Vector3=rail.kit.stand("walkway_"+side)
	var at: String="engine_cradle/bolt_%d"%SIDES[side][0]
	expect(asks(at)=="gallery_%s:high"%side,"the page asks for the walkway: "+asks(at))
	# The knee manifold on the inner side, the lower knee bracket on the outer: in the hands all the way up.
	var in_hand: String={"l":"knee_manifold","r":"outer_lower_bracket"}[side]
	game.components.collect({"l":"lg-500","r":"lg-346-a"}[side]);await frames(4)
	if not await up_stair(side,Vector3(stand.x,0,stand.z)) or not await throw_walkway(side,2,"up to the cradle"):return false
	expect(on_deck(side,3.2) and asks(at)=="fit","ridden up, the player stands at the holes: %s, %s"%[game.player.global_position,asks(at)])
	var up: Vector3=game.player.global_position
	scene=await looked(REAR)
	driver.stage_pose("back on the walkway",up);await frames(4)
	if not await walked_fit(in_hand,10,30):return false
	if side=="l":
		# Its own body stands before its other two bolts.
		scene=await looked(REAR)
		driver.stage_pose("back on the walkway",up);await frames(4)
	elif not await bracket_bolts(in_hand):return false
	for n in SIDES[side]:
		for small in [["washer","w-12"],["bolt","h-12040"]]:
			game.model.stock_pocket(small[1]);driver.select_kind(small[1]);await frames(2)
			if not await walked_fit("knee_manifold/%s_%d"%[small[0],n],10):return false
	for n in SIDES[side]:
		for part in [["washer","lg-w36"],["bolt","h-36140"]]:
			var sid: String="engine_cradle/%s_%d"%[part[0],n]
			game.model.stock_pocket(part[1]);driver.select_kind(part[1]);await frames(2)
			if not await walked_fit(sid,FRONT_HOLES if n in [1,3] else 10):return false
	expect(asks(at)=="gallery_%s:low"%side,"then for the walkway down: "+asks(at))
	if side=="r":return await jumped_off(side)
	await saved([2,0],func(loaded):return not str(loaded.model.assemblies[LEG].slots["engine_cradle/bolt_4"]).is_empty() and str(loaded.model.assemblies[LEG].slots["engine_cradle/washer_1"]).is_empty() and absf(loaded.player.global_position.y-3.2)<.1,"half bolted, the player up on the walkway")
	if not await walked(Vector3(stand.x,0,stand.z),400) or not await throw_walkway(side,1,"down again"):return false
	var foot: Vector3=stair(side,false)
	expect(await walked(stair(side,true),300) and await walked(foot,400) and game.player.global_position.y<.2,"and walks down the stair: "+str(game.player.global_position))
	return true

## Off a HIGH walkway over the low rail at its work edge. Its lever is up on the deck, and
## still comes to hand from the stair's head: left up there, the walkway would hold the roll.
func jumped_off(side: String) -> bool:
	var in_way:=Vector3.RIGHT if side=="l" else Vector3.LEFT
	driver.look(game.camera.global_position+in_way*5);await frames(2)
	driver.key(KEY_W);await frames(12);driver.tap(KEY_SPACE);await frames(80);driver.key(KEY_W,false);await frames(20)
	expect(game.player.global_position.y<1.0 and rail.get("gallery_"+side)==2.0,"a jump over the low rail lands under the leg, the walkway still HIGH: "+str(game.player.global_position))
	expect(rail.kit_error("roll",-1)=="Lower the walkways from HIGH first.","which holds the roll: "+rail.kit_error("roll",-1))
	if not await up_stair(side,stair(side,true),false):return false
	return await throw_walkway(side,1,"down from the stair")

## The walkway's stair, from its foot on the floor (or its head).
func stair(side: String, head: bool) -> Vector3:
	var g: Dictionary=rail.spec.galleries;var s: float=-1.0 if side=="l" else 1.0
	return Vector3(rail.index_x+s*(float(g.stair.x[0])+float(g.stair.x[1]))/2,0,float(g.stair.z[1])-.35 if head else float(g.stair.z[0])-.6)

func up_stair(side: String, to: Vector3, onto: bool = true) -> bool:
	driver.stage_pose("at the foot of the walkway's stair",stair(side,false)+Vector3(0,.1,0));await frames(8)
	var there: bool=await walked(to,500)
	expect(there and (on_deck(side,1.5) or not onto),"up the stair to the walkway's lever: "+str(game.player.global_position))
	return there

## A walk on real keys and real ticks, with the aim and cues resting until it is over: working
## them out beside the leg costs more than the walk.
func walked(to: Vector3, ticks: int) -> bool:
	game.set_process(false)
	var there: bool=await driver.walk(to,ticks,.09,0)
	game.set_process(true);await frames(6)
	return there and game.player.is_on_floor()

func on_deck(side: String, height: float) -> bool:
	var at: Vector3=game.player.global_position
	return absf(at.y-height)<.05 and (at.x<rail.index_x)==(side=="l") and game.player.is_on_floor()

## The walkway's lever, from where the player stands: aimed at, held, moved to its notch, let go.
func throw_walkway(side: String, notch: int, label: String, from_below := false) -> bool:
	var id: String="walkway_"+side
	driver.look(control(rail,"kit:"+id).point);await frames(1)
	var p: Dictionary=prompt()
	expect(game.target.get("action","")=="kit:"+id and p.key=="Hold E" and p.verb=="Move","%s: the lever is at hand where the player stands, got %s"%[label,_said(p)])
	driver.key(KEY_E);await frames(1)
	var spec: Dictionary=rail.kit.specs[id]
	var pivot: Transform3D=rail.kit.parts[id].lower.root.global_transform if from_below else handle_frame(rail,id)
	await look_to(pivot*(Basis(Vector3.BACK,-deg_to_rad(float(spec.notches[notch].angle)))*Vector3(0,float(spec.length),0)),24)
	await frames(24);await let_go()
	await travel(700,at_rest)
	expect(rail.get("gallery_"+side)==float(notch),"%s: the walkway gets there (%.2f) %s"%[label,rail.get("gallery_"+side),rail.blocked_reason])
	return rail.get("gallery_"+side)==float(notch)

## A knee bracket's four washers and bolts, from pockets.
func bracket_bolts(bracket: String) -> bool:
	for n in range(1,5):
		for part in [["washer","washer"],["bolt","h-24070"]]:
			game.model.stock_pocket(part[1]);driver.select_kind(part[1]);await frames(2)
			if not await walked_fit("%s/%s_%d"%[bracket,part[0],n]):return false
	return true

## Walks along the floor the player is on to the nearest places that really see the
## connection, and clicks. `enough`: how many of them, 0.1 m apart, there must be (0: a part
## held up in front of the player, which hides its own seat).
func walked_fit(sid: String, enough: int = 10, settle_ticks: int = 3) -> bool:
	var here: Vector3=game.player.global_position
	if check_fit_cues:
		driver.look(here+Vector3(0,1.63,-3));await frames(3)
		var guide=game.manual_placement_guidance
		var glow: Color=guide.material.get_shader_parameter("glow_color")
		var targets: Array=guide.placements().map(func(goal):return goal.get("sid",""))
		expect(sid in targets and glow.is_equal_approx(Color(game.SNAP_DISTANT_COLOR,1.0)) and guide.component_ghosts.any(func(ghost):return ghost.visible),sid+" shows in amber before aiming: "+str(targets))
	var within:=floor_places(sid);var stands: Array=within.filter(func(feet):return enough==0 or open_view(feet,sid,scene))
	print("REAR_UP_SIGHT %s %d of %d places"%[sid,stands.size(),within.size()])
	expect(not stands.is_empty() and stands.size()>=enough,"%s shows from this floor: %d of %d places in reach, standing"%[sid,stands.size(),within.size()])
	stands.sort_custom(func(a,b):return a.distance_to(here)<b.distance_to(here))
	for feet in stands.slice(0,5):
		game.set_process(false);await driver.walk(feet,240,.05,2);game.set_process(true)
		driver.look(game.components.slot_point(LEG,sid));await frames(settle_ticks)
		if game.target.get("sid","")!=sid:continue
		if check_fit_cues:expect(game.ghost.visible and game.ghost_material.albedo_color.is_equal_approx(game.SNAP_READY_COLOR),sid+" turns green before the click")
		driver.click();await frames(2)
		if filled(sid):return true
	expect(false,"%s goes in from where the player walked to: %s %s"%[sid,game.player.global_position,str(game.hud.target_label.text)])
	return false

## Clear places to stand within reach of a connection, 0.1 m apart, on the floor the player is on.
func floor_places(sid: String) -> Array[Vector3]:return places_near(game.components.slot_point(LEG,sid))

func places_near(point: Vector3) -> Array[Vector3]:
	var found: Array[Vector3]=[]
	var level: float=game.player.global_position.y
	var space: PhysicsDirectSpaceState3D=game.get_world_3d().direct_space_state
	var body:=PhysicsShapeQueryParameters3D.new();var capsule:=CapsuleShape3D.new();capsule.radius=.3;capsule.height=1.7;body.shape=capsule
	body.collision_mask=game.WORLD_MASK;body.exclude=[game.player.get_rid()]
	for i in range(-22,23):
		for k in range(-22,23):
			var feet:=Vector3(point.x+i*.1,level+.04,point.z+k*.1)
			if (feet+Vector3.UP*1.63).distance_to(point)>float(game.REACH)-.03:continue
			var ground:=space.intersect_ray(PhysicsRayQueryParameters3D.create(feet+Vector3.UP*.4,feet+Vector3.DOWN*.1,game.WORLD_MASK,[game.player.get_rid()]))
			if ground.is_empty() or absf(ground.position.y-level)>.06:continue
			body.transform=Transform3D(Basis.IDENTITY,feet+Vector3(0,.95,0))
			if space.intersect_shape(body,1).is_empty():found.append(feet)
	return found

func fly_legs(legs: Array, label: String) -> bool:
	if not await super(legs,label):return false
	if ride.carrying() and flown_saves==0 and str(legs[0][1])=="the loaded rise":
		flown_saves+=1
		await saved([0,0],func(loaded):return str(loaded.model.assemblies[LEG].slots[CRADLE]).is_empty(),"on the hook")
	return true

func saved(walkways_at: Array, holds: Callable, at: String) -> void:
	await frames(8)
	game.save.path=PATH
	var error: String=game.save.save_now()
	expect(error.is_empty(),"the cradle %s saves: %s"%[at,error])
	var before: Dictionary=Roundtrip.state(game)
	var loaded: Node=await Roundtrip.boot_isolated(self,PATH)
	before.poses.erase("sole_pallet")
	var differences: Array=Roundtrip.differences(before,Roundtrip.state(loaded))
	expect(loaded.restored_save and differences.is_empty() and loaded.model.integrity_errors().is_empty(),"and loads as it was: "+"; ".join(differences))
	var rig=loaded.equipment.get_equipment("leg_rail")
	expect(rig.roll_deg==180 and [int(rig.gallery_l),int(rig.gallery_r)]==walkways_at and holds.call(loaded),"rear up, the walkways and the player where they were: %s %s"%[[rig.gallery_l,rig.gallery_r],loaded.player.global_position])
	loaded.get_parent().free();await frames(2)

## The cradle and its fixed bolts are one part; each fitted washer and bolt is one more.
func drawn_cradle() -> void:
	var on:={}
	for m in game.runtime.node(LEG).find_children("*","MeshInstance3D",true,false):
		var sid: String=str(m.get_meta("slot_id",""))
		if sid.get_slice("/",0)==CRADLE and m.mesh!=null:on[sid]=int(on.get(sid,0))+1
	expect(on.size()==9 and on.values().all(func(n):return n==1),"the cradle and its hardware are drawn once each: "+str(on))
