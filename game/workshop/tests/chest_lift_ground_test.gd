extends "res://tests/kit/stage_section.gd"
## The chest's build lift needs its ground free. Here in the foot stage, when
## every ready-made part still stands on its stand; stage_sequence_test looks
## again at every stage of the picker.
const LiftGround=preload("res://tests/kit/lift_ground.gd")

func run() -> void:
	if not await start("foot"):finish();return
	await frames(3)
	var found: Array[String]=LiftGround.standing(game)
	expect(found.is_empty(),"nothing stands in the chest lift's ground: "+", ".join(found))
	# The check sees what stands there: a box put on the floor is found.
	var body:=StaticBody3D.new();var shape:=CollisionShape3D.new();shape.shape=BoxShape3D.new()
	body.name="Crate";body.add_child(shape);game.add_child(body);body.global_position=Vector3(-7.4,.5,10.4)
	await frames(3)
	expect(LiftGround.standing(game).size()==1,"a crate put there is found: "+", ".join(LiftGround.standing(game)))
	body.free()
	var tasks: Dictionary=game.equipment.get_equipment("service_crane").tasks
	for key in tasks:
		# What the lift itself receives (the chest's base) belongs on its frame.
		for end in ["source_pose"] if tasks[key].get("receiver_equipment","")=="chest_lift" else ["source_pose","receiver_pose"]:
			var at: Vector3=AssemblyRuntime.vec(tasks[key][end].position)
			expect(not (at.x>LiftGround.X.x and at.x<LiftGround.X.y and at.z>LiftGround.Z.x and at.z<LiftGround.Z.y),key+" is neither fetched from the lift's ground nor set down there: "+str(at))
	finish()

func finish() -> void:
	var passed=checks.all(func(check):return check.passed)
	print("CHEST_LIFT_GROUND ","PASS " if passed else "FAIL ",checks.size()," checks")
	if game!=null:game.free()
	quit(0 if passed else 1)
