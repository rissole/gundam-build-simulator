extends "res://tests/kit/stage_section.gd"
## The chest's build lift by real input: the closed pit is floor to walk on;
## Down held on the pendant while the player steps on the plate, the frame meeting
## the plate and the ride to the bottom; the lowered plate's edges; out by the
## ladder, past the parts trolley and the mobile platform left at its top; Up in two
## holds; and the pendant's cable running out. Supplied: where those two stand, and the
## second and third time in the pit. Positions here are in the lift's frame.
var driver: RefCounted
var lift: Node3D

func at(x: float, z: float) -> Vector3:return lift.global_position+Vector3(x,0,z)
func feet() -> Vector3:return game.player.global_position-lift.global_position

func run() -> void:
	if not await start("foot"):finish();return
	lift = game.equipment.get_equipment("chest_lift");driver = PlayerDriver.new(game)
	if test_part("down"):
		stands_proud()
		await closed_pit()
		await ride_down()
		await lowered_plate()
	else:
		lift.height=float(lift.data.head[0]);lift._pose()
		await in_the_pit()
		await to_ladder()
	if test_part("up"):
		await climb_out()
		await up_in_two_holds()
		await cable_runs_out()
	finish()

## Buttons and lamps show in front of the case they sit in: they were drawn inside it.
func stands_proud() -> void:
	var case: MeshInstance3D = lift.pendant.get_node("Pendant");var front: Vector3 = lift.pendant.global_basis.z
	for run in lift._buttons:
		var ahead := proud(lift._buttons[run],case,front)
		expect(ahead > .001 and ahead < .02,"the pendant's %s button stands proud of its case by %.4f m"%[run,ahead])
	var post: Node3D = lift.get_node("ChestLiftFixed")
	expect(lift._lamps.size() == 2,"a lamp on the post and one on the pendant")
	for lamp in lift._lamps:
		var held: bool = lamp.get_parent() == lift.pendant
		var ahead := proud(lamp,case if held else post.get_node("Power"),front if held else -post.global_basis.x)
		expect(ahead > .001 and ahead < .05,"the %s lamp stands proud by %.4f m"%["pendant's" if held else "post's",ahead])

## How far `piece` shows before `case`, looked at against `out`: the least over its face.
func proud(piece: MeshInstance3D, case: MeshInstance3D, out: Vector3) -> float:
	var bounds: AABB = piece.global_transform*piece.get_aabb();var least := INF
	var across := out.cross(Vector3.UP).normalized()
	for u in [-.5,0.0,.5]:
		for v in [-.5,0.0,.5]:
			var from: Vector3 = bounds.get_center()+across*u*bounds.size.y/2+Vector3.UP*v*bounds.size.y/2+out*.2
			var shows := seen(piece,from,-out)
			if shows == INF:return -INF
			least = minf(least,seen(case,from,-out)-shows)
	return least

## From `from` along `way` to the piece's surface. In centimetres inside: the engine's
## ray skips triangles as small as a button's in metres.
func seen(piece: MeshInstance3D, from: Vector3, way: Vector3) -> float:
	var faces: PackedVector3Array = Transform3D(Basis.from_scale(Vector3.ONE*100),Vector3.ZERO)*piece.mesh.get_faces()
	var mesh := TriangleMesh.new();mesh.create_from_faces(faces)
	var inverse := piece.global_transform.affine_inverse();var begin := inverse*from*100
	var hit: Dictionary = mesh.intersect_ray(begin,inverse.basis*way)
	return INF if hit.is_empty() else begin.distance_to(hit.position)/100

func closed_pit() -> void:
	expect(lift.height == 1.0 and lift.plate.position.y == 0.0 and not lift.moving,"it parks raised, its plate flush")
	expect(lamps_lit(),"its lamps are lit")
	driver.stage_pose("beside the lift",at(-2.3,-1.05))
	await driver.frames(5)
	var low := 0.0;var high := 0.0
	for goal in [at(2.4,-1.05),at(2.4,-2.2)]:
		expect(await driver.walk(goal),"the player walks over the closed pit to "+str(goal))
		low = minf(low,feet().y);high = maxf(high,feet().y)
	expect(low > -.03 and high < .03,"level with the floor, %.3f to %.3f"%[low,high])

## Up to the pendant, which hangs where its boom was left.
func to_pendant(button: String) -> void:
	var out: Vector3 = lift._rest.origin-lift.boom.position;out.y = 0
	var goal: Vector3 = (lift.global_position+lift.boom.position)*Vector3(1,0,1)+out*2.0
	expect(await driver.walk(at(2.9,-3.9) if lift.boom_yaw < .7 else at(2.4,-2.6)) and await driver.walk(goal),"the player walks up to the pendant")
	driver.look(button_point(button))
	await driver.frames(3)
	expect(str(game.target.get("action","")) == button.to_lower(),button+" is aimed at: "+str(game.target.get("action",""))+", "+shown())
	expect(shown().contains("Raise" if button == "Up" else "Lower"),"and the prompt says so: "+shown())

func button_point(button: String) -> Vector3:
	return lift.pendant.global_transform*lift.RigKit.at("lift_pendant",button).origin

func shown() -> String:return game.hud.target_label.text+" / "+game.hud.target_action_label.text if game.hud.target_panel.visible else ""

func lamps_lit() -> bool:return lift._lamps.all(func(lamp):return lamp.material_override == lift._lit)

func ride_down() -> void:
	await to_pendant("Down")
	driver.key(KEY_E)
	await driver.frames(4)
	var early: float = absf(lift.rate)
	expect(early > 0 and early < .5,"it starts gently, at %.2f of its speed"%early)
	expect(not lamps_lit(),"its lamps go dark while it runs")
	expect(await driver.walk(at(2.7,-3.6)) and await driver.walk(at(1.9,-1.9)) and await driver.walk(at(1.28,-.98)),"the player walks onto the plate, the button still held")
	expect(lift.way == -1 and lift.plate.position.y == 0.0 and lift.height > .44,"the frame is still coming down to the plate: "+str(lift.height))
	var together := true;var met := 0.0;var ticks := 0;var gap := 0.0;var before: float = lift.height;var fastest := 0.0
	while lift.height > lift.data.head[0] and ticks < 1600:
		await driver.frames(1);ticks += 1
		if lift.plate.position.y == 0.0:met = lift.height
		else:
			together = together and absf(lift.height-lift.plate.position.y-.44) < .0001
			gap = maxf(gap,absf(feet().y-lift.plate.position.y))
		fastest = maxf(fastest,before-lift.height);before = lift.height
	expect(met >= .44 and met < .45,"the plate waits until the frame meets it: "+str(met))
	expect(together,"and goes down with it from there")
	expect(gap < .03,"the player rides the plate, at most %.3f m off it"%gap)
	expect(fastest*Engine.physics_ticks_per_second < .125,"never faster than its speed")
	await driver.frames(30)
	expect(lift.height == -1.1 and absf(lift.plate.position.y+1.54) < .0001 and lift.rate == 0.0,"it stops at the bottom, the button still held: "+str(lift.height))
	driver.key(KEY_E,false)
	await driver.frames(70)
	expect(lift.way == 0 and lift.pendant.position.distance_to(lift._rest.origin) < .02,"let go, the pendant hangs under its boom again")
	expect(lamps_lit(),"and the lamps are lit")

func lowered_plate() -> void:
	var low := 0.0
	for goal in [at(-1.28,-1.0),at(-1.32,1.1),at(1.32,1.1),at(1.32,-.98)]:
		expect(await driver.walk(goal,900),"the player walks the lowered plate's edge to "+str(goal))
		low = minf(low,feet().y)
	# Pressed against each wall in turn: nobody slips through beside the plate.
	for way in [Vector3(1,0,-.2),Vector3(.2,0,-1)]:
		driver.look(game.camera.global_position+way)
		driver.key(KEY_W);await driver.frames(40);driver.key(KEY_W,false)
		low = minf(low,feet().y)
	expect(low > -1.57,"nobody falls through beside the plate: %.3f"%low)
	expect(feet().y < -1.5,"the walls keep the player on the plate")

func to_ladder() -> void:
	driver.look(at(1.28,-1.28)+Vector3.DOWN*.45)
	await driver.frames(4)
	expect(str(game.target.get("action","")) == "climb","the ladder is aimed at: "+str(game.target.get("action","")))

## Set back on the lowered plate, an arm's length from the ladder.
func in_the_pit() -> void:
	driver.stage_pose("on the lowered plate",at(1.28,-.85)+Vector3.UP*lift.plate.position.y)
	await driver.frames(5)
	expect(lift.in_pit(),"the player stands in the pit: "+str(feet()))

func climb_out() -> void:
	expect(await driver.walk(at(1.28,-.85)),"the player steps back from the ladder")
	await past_the_trolley()
	await in_the_pit()
	await all_round_taken()
	await to_ladder()
	driver.tap(KEY_E)
	await driver.frames(20)
	expect(absf(feet().y) < .03 and Vector2(feet().x-1.28,feet().z+1.95).length() < .1,"E sets the player on the floor beside the pit: "+str(feet()))
	expect(not lift.in_pit() and offers() == ["up"],"up here only Up is offered, the lift being down: "+str(offers()))
	expect(lift.height == -1.1,"and the lift has not moved by itself")

func offers() -> Array:return lift.controls().map(func(entry):return entry.action)

## The trolley left at the ladder's top, then the mobile platform beside it too: the
## player still gets out by the ladder, onto free floor.
func past_the_trolley() -> void:
	var trolley: Node3D = game.equipment.get_equipment("parts_trolley");var platform: Node3D = game.equipment.get_equipment("mobile_platform")
	var homes := [trolley.global_transform,platform.global_transform]
	for both in [false,true]:
		trolley._stand(Transform3D(Basis.IDENTITY,at(1.28,-1.95)))
		if both:platform.global_transform = Transform3D(Basis.IDENTITY,at(2.8,-.55))
		await driver.frames(4)
		if both:await in_the_pit()
		await to_ladder()
		expect(shown().contains("Climb out"),"the ladder offers the way out with the trolley at its top: "+shown())
		driver.tap(KEY_E)
		await driver.frames(20)
		var out := feet()
		expect(absf(out.y) < .03 and game.player.is_on_floor() and not lift.in_pit(),"E sets the player on the floor%s: %s"%[", the mobile platform there too" if both else "",out])
		expect(absf(out.x-1.28) > .95 or absf(out.z+1.95) > .75,"beside the trolley, not in it")
		expect(await driver.walk(at(out.x,out.z-1.2)),"and the player walks off from there")
	trolley._stand(homes[0]);platform.global_transform = homes[1]
	await driver.frames(4)

## Every place round the pit taken: the refusal names what stands at the ladder's top.
func all_round_taken() -> void:
	var trolley: Node3D = game.equipment.get_equipment("parts_trolley");var home: Transform3D = trolley.global_transform
	trolley._stand(Transform3D(Basis.IDENTITY,at(1.28,-1.95)))
	var others: Array = lift._ways_out().filter(func(place):return place.distance_to(lift._vec(lift.data.ladder.out)) > .6)
	var crates: Array = others.map(func(place):
		var crate := StaticBody3D.new();var shape := CollisionShape3D.new();shape.shape = BoxShape3D.new();shape.shape.size = Vector3.ONE*.4
		crate.add_child(shape);game.add_child(crate);crate.global_position = lift.to_global(place)+Vector3.UP*.5
		return crate)
	await driver.frames(4)
	await to_ladder()
	expect(game.targeting.hushed=="Move the parts trolley","with no free floor round the pit it would name the trolley: "+game.targeting.hushed)
	driver.tap(KEY_E)
	await driver.frames(5)
	expect(feet().y < -1.5,"and the player stays in the pit")
	trolley._stand(home)
	for crate in crates:crate.free()
	await driver.frames(4)

func up_in_two_holds() -> void:
	await to_pendant("Up")
	driver.key(KEY_E)
	await driver.frames(120)
	expect(absf(lift.rate-1.0) < .001 and lift.plate.position.y > -1.4,"Up raises both")
	driver.key(KEY_E,false)
	await driver.frames(2)
	expect(lift.rate > .5,"let go, it runs down to rest")
	await driver.frames(25)
	var rest: float = lift.height
	await driver.frames(60)
	expect(lift.rate == 0.0 and lift.height == rest and rest < 0,"and stands where it stopped: "+str(rest))
	await to_pendant("Up")
	driver.key(KEY_E)
	for tick in 1600:
		await driver.frames(1)
		if lift.height >= 1.0:break
	await driver.frames(20)
	driver.key(KEY_E,false)
	await driver.frames(70)
	expect(lift.height == 1.0 and lift.plate.position.y == 0.0,"it ends raised, the plate flush: %s, %s"%[lift.height,lift.plate.position.y])
	driver.look(button_point("Up"))
	await driver.frames(3)
	expect(offers() == ["down"] and not shown().contains("Raise"),"raised, it no longer offers Raise: "+str(offers())+", "+shown())

func cable_runs_out() -> void:
	await to_pendant("Down")
	driver.key(KEY_E)
	await driver.frames(5)
	expect(await driver.walk(at(3.9,-8.3)),"the player walks off with the button held")
	expect(lift.way == 0,"past the cable's end it lets go")
	await driver.frames(30)
	var rest: float = lift.height
	await driver.frames(30)
	expect(lift.height == rest and rest < 1.0 and rest > .5,"and the lift stands: "+str(rest))
	driver.key(KEY_E,false)
	await driver.frames(3)

func finish() -> void:
	var passed=checks.all(func(check):return check.passed)
	print("CHEST_LIFT_INPUT ","PASS " if passed else "FAIL ",checks.size()," checks")
	if game!=null:game.free()
	quit(0 if passed else 1)
