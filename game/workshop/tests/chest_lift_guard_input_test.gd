extends "res://tests/kit/rig_input_section.gd"
## What stops the chest's build lift, and what a save keeps of it. By real input:
## Down refused for what stands on the closed plate, the stop under what hangs over
## the frame, the boom drawn round by the hand, a save made on the moving plate, and
## the parts trolley pushed at the open pit. Supplied: where the trolley, the mobile
## platform and the loose part stand, the crane's load (a box), the mobile platform's
## drive calls, and the walks between. Positions here are in the lift's frame.
const Roundtrip=preload("res://tests/kit/save_roundtrip.gd")
var hoist: Node3D
var path:="user://chest_lift_guard_%d.json"%OS.get_process_id()

func at(x: float, z: float) -> Vector3:return hoist.global_position+Vector3(x,0,z)
func feet() -> Vector3:return game.player.global_position-hoist.global_position
func shown() -> String:return prompt_text(game)+(" / "+game.hud.target_action_label.text if game.hud.target_panel.visible else "")
func lamps(colour: Material) -> bool:return hoist._lamps.all(func(lamp):return lamp.material_override==colour)

func run() -> void:
	if not await begin("foot"):finish("CHEST_LIFT_GUARD");return
	hoist=game.equipment.get_equipment("chest_lift")
	if test_part("plate"):
		await what_stands_on_it()
		# The band shoe stands above the machinery check's clearance.
		# The blade ring lies flat below it.
		await loose_part("bp-302")
		await loose_part("bp-103")
	if test_part("pit"):
		await boom_and_save()
		await open_pit()
		await under_the_crane()
	DirAccess.remove_absolute(path)
	finish("CHEST_LIFT_GUARD")

## Stood in front of the pendant wherever its boom was left, aiming at a button.
func aim(button: String) -> void:
	var out: Vector3=(hoist._rest.origin-hoist.boom.position)*Vector3(1,0,1)
	var post: Vector3=hoist.to_global(hoist.boom.position)*Vector3(1,0,1)
	await driver.stage_aim("in front of the pendant",point(button),post+out*2.0)
	driver.look(point(button));await frames(3)

func point(button: String) -> Vector3:return hoist.pendant.global_transform*hoist.RigKit.at("lift_pendant",button).origin

func turned_down(button: String, why: String, what: String) -> void:
	var stood: float=hoist.height
	await aim(button)
	expect(str(game.target.get("action",""))==button.to_lower() and game.targeting.refusal.contains(why) and not game.hud.target_panel.visible,what+" keeps the button from going: "+game.targeting.refusal)
	driver.key(KEY_E);await frames(20)
	expect(hoist.height==stood and not hoist.moving and game.hud.toast_label.text.contains(why),"and pressing E moves nothing and says so: "+game.hud.toast_label.text)
	driver.key(KEY_E,false);await frames(3)

func what_stands_on_it() -> void:
	var trolley: Node=game.equipment.get_equipment("parts_trolley");var home: Transform3D=trolley.global_transform
	trolley._stand(Transform3D(Basis.IDENTITY,at(0,1.1)));await frames(4)
	await turned_down("Down","Move the parts trolley","the trolley on the plate")
	trolley._stand(home)
	var platform: Node=game.equipment.get_equipment("mobile_platform");var parked: Transform3D=platform.global_transform
	platform.global_transform=Transform3D(Basis.IDENTITY,at(-2.1,0));await frames(4)
	await turned_down("Down","Move the mobile platform","the mobile platform on the plate's edge")
	platform.global_transform=parked;await frames(4)
	expect(hoist.action_error("down").is_empty(),"with both gone it may go down: "+hoist.action_error("down"))
	expect(hoist._refusal(game.player,-1,"")=="Step back","the player's own refusal")

func loose_part(kind: String) -> void:
	var bin: Node3D=game.bins[kind];var aims: Vector3=game.storage.aim_point(bin)
	await driver.stage_aim("at the shelf of "+kind,aims,aims*Vector3(1,0,1)+bin.global_basis.z+Vector3.UP*.02)
	expect(game.target.get("type")=="bin" and game.target.get("kind")==kind,"aim at the "+kind)
	driver.tap(KEY_E);await frames(3)
	var body: RigidBody3D=game.components.held_body
	if body==null:expect(false,"a part to lay on the plate");return
	driver.stage_pose("beside the lift",at(2.3,-.4));driver.look(at(1.5,-.2)+Vector3.UP*.6);await frames(4)
	driver.tap(KEY_Q);await frames(30)
	expect(not is_instance_valid(game.components.held_body),"Q lets go of the "+kind)
	var size: AABB=SolidHandling.bounds(body)
	var edge: float=hoist.cargo_decks()[0].bounds.end.x
	var stand:=func(x: float):
		body.global_transform=Transform3D(Basis.IDENTITY,at(x,0)+Vector3.UP*(.012-size.position.y)-Vector3(size.get_center().x,0,size.get_center().z))
		body.linear_velocity=Vector3.ZERO
		body.angular_velocity=Vector3.ZERO
	stand.call(edge+size.size.x/2+.01)
	await frames(40)
	expect(hoist.action_error("down").is_empty(),kind+" clear of the plate by 10 mm")
	stand.call(edge+.005)
	await frames(40)
	await turned_down("Down","Move the ","the "+kind+" lying half on the floor")
	stand.call(1.2)
	await frames(40)
	expect(hoist.action_error("down").is_empty(),kind+" clear to ride on the plate")
	var over: float=body.global_position.y
	await aim("Down");driver.key(KEY_E)
	for tick in 700:
		await frames(1)
		if hoist.plate.position.y<-.3:break
	driver.key(KEY_E,false);await frames(40)
	expect(absf(body.global_position.y-hoist.plate.position.y-over)<.02,"whole on the plate, it goes down with it: %.3f, the plate %.3f"%[body.global_position.y-over,hoist.plate.position.y])
	await aim("Up")
	driver.key(KEY_E)
	for tick in 1200:
		await frames(1)
		if hoist.height>=1.0:break
	driver.key(KEY_E,false);await frames(20)
	expect(hoist.height==1.0,"and comes up again: %.3f %s"%[hoist.height,hoist.blocked_reason])
	body.global_position=at(3.0,2.2 if kind=="bp-103" else 2.5)+Vector3.UP*.3;await frames(20)

func hand_way() -> float:
	var hand: Vector3=hoist.to_local(game.camera.global_position)-hoist.boom.position
	return atan2(-hand.x,-hand.z)

func boom_and_save() -> void:
	await aim("Down");driver.key(KEY_E);await frames(3)
	for goal in [at(2.4,-2.6),at(1.9,-1.9),at(1.28,-.98)]:expect(await driver.walk(goal),"the player walks onto the plate, the button held: "+str(goal))
	for tick in 1200:
		await frames(1)
		if hoist.plate.position.y<-.6:break
	expect(hoist.moving and absf(angle_difference(hoist.boom_yaw,hand_way()))<.05,"the boom has turned to the hand: %.2f, %.2f"%[hoist.boom_yaw,hand_way()])
	# Saved while it runs, the player on the plate.
	var saved: Dictionary=game.save.snapshot();var height: float=hoist.height;var stood: Vector3=game.player.global_position
	var file:=FileAccess.open(path,FileAccess.WRITE);file.store_string(JSON.stringify(saved,"",false,true));file.close()
	driver.key(KEY_E,false);await frames(70)
	var left: float=hoist.boom_yaw
	expect(absf(left)>.6 and hoist.pendant.position.distance_to(hoist._rest.origin)<.02 and hoist._rest.origin.distance_to(hoist.boom.transform*hoist._hang.origin)<.001,"let go, the boom stays there and the pendant hangs from it: %.2f"%left)
	var other: Node=await Roundtrip.boot_isolated(game.get_tree(),path)
	var there: Node3D=other.equipment.get_equipment("chest_lift")
	expect(there.height==height and there.rate==0.0 and absf(there.boom_yaw-saved.equipment.chest_lift.boom)<.0001,"loaded, it stands where it was saved, still: %.4f, %.4f"%[there.height,height])
	expect(other.player.global_position.distance_to(stood)<.05 and other.player.is_on_floor() and there.in_pit(),"the player stands on its plate: %s, %s"%[other.player.global_position,stood])
	expect(there.action_error("climb").is_empty() and there.controls().size()==3,"with the ladder to climb out by: "+there.action_error("climb"))
	other.get_parent().free()
	# A stage picked in the running game reloads the workshop into that stage, never into the save.
	var script=game.get_script();var was=script.menu_start
	script.menu_start="hip_frame"
	other=await Roundtrip.boot_isolated(game.get_tree(),path)
	script.menu_start=was
	there=other.equipment.get_equipment("chest_lift")
	expect(there.height==1.0 and there.plate.position.y==0.0 and there.boom_yaw==0.0,"a stage started from here has the lift raised, its boom to the front")
	expect(not there.in_pit() and other.player.global_position.y>-.05 and other.player.is_on_floor(),"and the player on the floor: "+str(other.player.global_position))
	other.get_parent().free()

func open_pit() -> void:
	driver.stage_pose("on the floor",at(2.4,-2.6));await frames(3)
	var trolley: Node=game.equipment.get_equipment("parts_trolley");var home: Transform3D=trolley.global_transform
	trolley._stand(Transform3D(Basis.IDENTITY,at(3.1,.6)));await frames(4)
	await driver.stage_aim("behind the push bar",trolley.to_global(Vector3(.62,trolley.BAR_Y,trolley.DECK_Z)),trolley.to_global(Vector3(1.45,.02,trolley.DECK_Z)),6)
	driver.key(KEY_E);await frames(20)
	expect(trolley.grip==1,"E takes the trolley's bar: "+str(game.target.get("action","")))
	driver.key(KEY_W);await frames(200)
	var nose: float=trolley.global_position.x-hoist.global_position.x-trolley.HALF.x
	expect(nose>1.60 and nose<1.9,"pushed at the open pit, the trolley stops at its edge: %.2f"%nose)
	for code in [KEY_W,KEY_E]:driver.key(code,false)
	await frames(20)
	trolley._stand(home)
	var platform: Node=game.equipment.get_equipment("mobile_platform");var parked: Transform3D=platform.global_transform
	platform.global_transform=Transform3D(Basis(Vector3.UP,PI),at(-2.2,-3.5));await frames(4)
	var why:=""
	for tick in 240:
		platform.drive(Vector2(0,-1),1.0/60);await frames(1)
		if not platform.blocked_reason.is_empty():why=platform.blocked_reason
	var front: float=platform.global_position.z-hoist.global_position.z+platform.spec.size[1]/2
	expect(front>-1.6 and front<-1.39 and why=="Raise the chest lift","the mobile platform stops at its edge: %.2f %s"%[front,why])
	platform.drive(Vector2(0,1),1.0/60);await frames(1)
	expect(platform.blocked_reason.is_empty(),"and may back away: "+platform.blocked_reason)
	platform.halt();platform.global_transform=parked;await frames(4)

## The crane's load over the rising frame: a box on the crane stands in for it.
func under_the_crane() -> void:
	var crane: Node3D=game.equipment.get_equipment("service_crane")
	var body:=StaticBody3D.new();var solid:=CollisionShape3D.new();solid.shape=BoxShape3D.new();solid.shape.size=Vector3(.3,.3,.3)
	body.add_child(solid);crane.add_child(body);body.global_position=at(.86,.58)+Vector3.UP*1.0;await frames(3)
	await aim("Up");driver.key(KEY_E)
	for tick in 1500:
		await frames(1)
		if not hoist.blocked_reason.is_empty():break
	var top: float=hoist.height
	expect(hoist.blocked_reason=="Move the crane" and top<=.85 and top>.75,"the frame stops under the crane's load: %.3f %s"%[top,hoist.blocked_reason])
	await frames(5)
	expect(lamps(hoist._held) and hoist.rate==0.0 and game.hud.toast_label.text.contains("Move the crane"),"its lamps red, the reason told: "+game.hud.toast_label.text)
	body.free();await frames(6)
	expect(hoist.moving and lamps(hoist._dark),"the load gone, it goes on, the button still held")
	for tick in 600:
		await frames(1)
		if hoist.height>=1.0:break
	driver.key(KEY_E,false);await frames(60)
	expect(hoist.height==1.0 and lamps(hoist._lit),"to the top")
