extends "res://tests/arm_mast_input_test.gd"
## Staged feet, real aim, E and mouse motion. The previous section supplies
## the fitted prefix, including the four completed quarter turns.
func first() -> int:return 0
func last() -> int:return 45

func run() -> void:
	game = await boot_workshop()
	var error: String = await game.run_stage("arm_bone")
	expect(error.is_empty(),"stage "+error)
	driver = PlayerDriver.new(game)
	mast = game.equipment.get_equipment("arm_mast")
	var scratch := OS.get_environment("SWARM_SCRATCH")
	if scratch!="":game.save.path = scratch+"/AL1/input.json"
	else:game.save.path = "res://verification/bone-%d.json"%OS.get_process_id()
	if first()==0:
		var occupied := []
		for r in mast.build.rows:
			var box: AABB = r.mesh.global_transform*r.mesh.get_aabb()
			if r.part=="AR-163":
				var points: PackedVector3Array = r.mesh.global_transform*r.mesh.mesh.get_faces()
				box = AABB(points[0],Vector3.ZERO)
				for v in points:box = box.expand(v)
			expect(not occupied.any(func(previous):return box.intersects(previous)),r.uid+" clear of other stock")
			occupied.append(box)
	if first()>0:mast.build.restore({"count":first(),"turn":4,"held":false,"stroke":0})
	await frames(3)
	for i in range(first(),last()):
		if not await fit(i):break
	expect(mast.build.count==last(),"all seats through "+str(last()))
	if FileAccess.file_exists(game.save.path):DirAccess.remove_absolute(ProjectSettings.globalize_path(game.save.path))
	finish("ARM_BONE_INPUT")

func aim(action: String, label: String) -> bool:
	var p: Vector3 = control(mast,action).point
	var feet := Vector3(18.53,.04,p.z)
	if p.x<0:feet.x = -6.52
	driver.stage_pose(label,feet)
	await frames(1)
	return await approach(mast,action,label)

func fit(i: int) -> bool:
	var b = mast.build
	var label: String = b.current().uid
	if b.winding():
		if not await aim("kit:cradle",label):return false
		if not await take(mast,"cradle",label):return false
		expect(not mast.guide.lit.is_empty(),label+" wheel lit")
		if i==37:
			await turn(mast,"cradle",.6,24)
			await let_go()
			expect(b.turn>0 and b.turn<1,"between detents")
			await reload_mast("cradle")
			b = mast.build
			if not await take(mast,"cradle",label):return false
		await turn(mast,"cradle",2.3,24)
		await let_go()
		await frames(2)
		expect(not b.winding(),label+" quarter turn "+str(b.turn))
		if b.winding():return false
	expect(b.highlighted.material_overlay!=null and mast.guide.cue==b.current().page,label+" lit stock")
	var page: Dictionary = game.manual_progress.tracked()
	expect(not page.is_empty() and b.current().page in page.definition.cues,label+" tracked")
	if not b.held:
		if not await aim("bone",label):return false
		for j in range(i,b.stack_end()):
			expect(b.rows[j].mesh.is_visible_in_tree() and b.rows[j].mesh.material_overlay!=null,label+" stack lit")
		driver.tap(KEY_E)
		await frames(2)
	else:
		expect(i>0 and b.current().part==b.rows[i-1].part,label+" next from pocket")
	expect(b.held and mast.guide.goal.visible,label+" held and ghost "+_said(prompt()))
	if not b.held:return false
	if not await aim("bone",label):return false
	await frames(2,false)
	expect(mast.guide.arrows.visible,label+" direction")
	driver.key(KEY_E)
	await frames(2)
	var motion := InputEventMouseMotion.new()
	var axis := Vector2.RIGHT if b.verb() in ["Tighten","Wind","Slide"] else (Vector2.UP if b.verb()=="Hook" else Vector2.DOWN)
	if b.verb() in ["Seat","Thread"]:axis = Vector2.LEFT
	motion.relative = axis*80
	game.automation.send(motion)
	await frames(1)
	expect(b.stroke>0 and b.stroke<1,label+" part way "+_said(prompt()))
	if b.stroke==0:return false
	if i in [1,3,8,37,45,86,91,106,157]:
		await let_go()
		await reload_mast(label)
		b = mast.build
		if i==3:expect(b.held and b.current().mesh.visible and not b.rows[4].mesh.visible,"restored screw stack")
		if i==157:expect(b.feed!=null and b.feed.visible and not b.cable.visible,"interrupted thread restored")
		if not await aim("bone",label):return false
		driver.key(KEY_E)
		await frames(2)
	motion.relative = axis*560
	game.automation.send(motion)
	await let_go()
	await frames(2)
	expect(b.count==i+1,label+" seated")
	return b.count==i+1
