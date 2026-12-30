extends "res://tests/arm_joint_test.gd"

func bench_start(stage: String, first: int) -> void:
	game = await boot_workshop()
	expect(await game.run_stage(stage)=="",stage+" starts")
	driver = PlayerDriver.new(game)
	mast = game.equipment.get_equipment("arm_mast")
	var scratch := OS.get_environment("SWARM_SCRATCH")
	game.save.path = (scratch+"/AL8/" if scratch!="" else "user://")+stage+"-%d.json"%OS.get_process_id()
	if first:
		var state: Dictionary = mast.capture()
		state.job.step = first
		mast.apply(state)
	await frames(4)

func position_for_fit() -> void:
	var p: Vector3 = mast.job.entry().point
	var feet := Vector3(18.45,.04,p.z+.14)
	if p.x>22.5:feet = Vector3(22.32,.04,-2.86)
	elif p.x>20:feet = Vector3(20.07,.04,p.z+.14)
	if mast.job.book()=="arm_cooler" and mast.job.step==25 and mast.job.held:feet = Vector3(20.07,.04,-2.48)
	if mast.job.book()=="arm_cooler" and p.x>22:feet = Vector3(21.30,.04,-3.48)
	if mast.job.verb()=="Push":feet = Vector3(21.1 if not mast.job.held else 22.05,.04,-2.34)
	driver.stage_pose("work",feet)
	await frames(4)

func exercise(stage: String, first: int, end: int, saves: Array) -> void:
	await bench_start(stage,first)
	var j = mast.job
	expect(j.ops.size()==j.END,"operation count")
	if stage=="arm_cooler" and first==32:check_cart(j)
	while mast.job.step<end:
		if not await fit(mast.job.step in saves):break
	expect(mast.job.step==end,"end of bench run")
	game.save.delete(game.save.path)
	finish(stage.to_upper())

func run() -> void:
	await exercise("arm_tray",0,15,[4])

# Sample the moving meshes at the same interrupted stroke used by fit().
# The input and save assertions in the parent do not inspect the load.
func let_go() -> void:
	var j = mast.job
	var pulse: bool = j.held and j.verb()=="Pulse"
	var before: int = j.step
	var full: bool = j.stroke==.5
	if j.held and j.stroke>0:
		match j.verb():
			"Pulse":
				var k: int = j.current().index-67
				var spool: Node3D = j.rows[40+floori(k*.5)].mesh
				var shift: Vector3 = j.bench().affine_inverse()*spool.global_position
				expect(shift.x*(1-2*(k%2))>0,"selected spool moves towards coil")
				if j.stroke==.5:
					expect(is_equal_approx(absf(shift.x),.011),"11 mm stop")
					expect((j.flags[1].position.y-j.flags[0].position.y)*shift.x>0,"height follows polarity")
					expect(absf(j.flags[0].position.z-(j.bench()*j.current().at).z)<.001,"flags beside selected coil")
			"Turn":
				var turn: Basis = j.table().basis.inverse()*j.rows[7].mesh.global_basis
				var back: Basis = j.table().basis.inverse()*j.rows[8].mesh.global_basis
				expect(turn.is_equal_approx(Basis(Vector3.RIGHT,TAU*j.stroke/16)) and back.is_equal_approx(turn.inverse()),"reverse idler at tooth pitch")
			"Spin":
				var rotor: Transform3D = j.rows[58].mesh.global_transform
				expect(not rotor.basis.is_equal_approx(j.table().basis),"spindle turns")
				for i in range(66,72):expect(j.rows[i].mesh.global_transform.is_equal_approx(rotor),"blade on spindle")
			"Lift":
				for i in range(28,39):expect(j.rows[i].mesh.global_transform.is_equal_approx(j.rows[27].mesh.global_transform),"matrix stays tied")
			"Push":
				expect(j.rows[0].mesh.global_transform.is_equal_approx(j.rows[87].mesh.global_transform),"loom travels with casting")
			"Pull":
				var tip: Vector3 = j.fall.to_global(Vector3.DOWN)
				expect(tip.distance_to(j.harness.to_global(j.CENTRE+Vector3.FORWARD*.49))<.001,"fall follows the four eyes")
	await super.let_go()
	if pulse:
		expect(j.step==before+int(full),"only full pulse advances")
		for i in [40,41,42]:expect(j.rows[i].mesh.global_transform==j.bench(),"spool centred after release")

func check_cart(j: Node) -> void:
	var original: Dictionary = j.capture()
	var blocked := false
	var aligned := false
	for i in 101:
		j.step = j.places.Push
		j.stroke = i*.01
		j.jack_pose()
		var deck: AABB = j.deck.global_transform*j.deck.get_aabb()
		var slide: AABB = j.slide.global_transform*j.slide.get_aabb()
		for node in mast.rig.fixed.get_children():
			if not node is CollisionShape3D or node.disabled:continue
			var box: AABB = node.global_transform*node.shape.get_debug_mesh().get_aabb()
			if box.end.y<=.021:continue # The floor plates carry the wheels.
			if box.intersects(deck) or box.intersects(slide):blocked = true
		var rails: AABB = j.rails.global_transform*j.rails.get_aabb()
		expect(rails.position.x<deck.end.x and rails.end.x>slide.position.x,"ways bridge table and deck")
		if i==58:aligned = j.table().origin.distance_to(j.dock.origin+Vector3.LEFT*.6)<.001
	expect(not blocked and aligned,"cart clears mast and aligns before the 600 mm slide")
	j.restore(original)
