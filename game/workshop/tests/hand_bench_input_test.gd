extends "res://tests/arm_mast_input_test.gd"
var bench: Node

func run() -> void:
	game = await boot_workshop()
	expect(game.equipment.get_equipment("hand_bench")==null,"absent in open play")
	expect(await game.run_stage("arm_mast")=="","standalone")
	driver = PlayerDriver.new(game)
	mast = game.equipment.get_equipment("arm_mast")
	bench = game.equipment.get_equipment("hand_bench")
	game.save.path = "res://verification/bench-%d.json"%OS.get_process_id()
	await frames(5)
	await exercise()
	game.save.delete(game.save.path)
	finish("HAND_BENCH_INPUT")

func exercise() -> void:
	expect(bench.model.find_children("*","MeshInstance3D",true,false).all(func(n):return n.mesh.get_surface_count()==1),"one surface per mesh")
	await walk_to(21.12,-4.28)
	await walk_to(21.12,-1.9)
	await walk_to(21.23,.03)
	await walk_to(24.52,.03)
	await walk_to(24.52,3.45)
	await walk_to(23.29,3.45)
	await obstruction_on_rails()
	if not await push(KEY_W,1.15):return
	check_return()
	await restore("halfway")
	check_return()
	if not await push(KEY_W,0):return

	await stand(1.44,3.35)
	await drive_bench("lift",.93,18)
	await restore("lift")
	expect(mast.guide.active==bench.model.parts.Spider,"lower the thumb post before parking")
	await drive_bench("lift",.93)
	await drive_bench("lift",1.17)
	await stand(0,5.95)
	await refused(bench,"kit:bar","Lower the thumb post","spider",true)
	await stand(1.44,3.35)
	await drive_bench("lift",.93)
	await drive_bench("lift",0)
	for side in ["L","R"]:
		await stand(-1.5 if side=="L" else 1.5,3.35)
		var stops: Array = bench.STOPS[side].duplicate()
		stops.reverse()
		for h in stops.slice(1):await drive_bench(side,h)
		stops.reverse()
		for h in stops.slice(1):await drive_bench(side,h)
	await stand(.1,5.89)
	await drive_bench("front",.68)
	await stand(-.40,5.95)
	await drive_bench("hub",0)
	await drive_bench("row",1.05645)
	await drive_bench("row",1.33645)
	await drive_bench("row",1.61645)
	expect(not bench.model.parts.Chain_01.visible,"chain disappears into hood")
	await drive_bench("row",1.33645)
	await stand(1.30,4.85)
	await drive_bench("feed",.36)
	await stand(-.30,5.99)
	await refused(bench,"kit:row","Centre the beam","beam drawn",true)
	await stand(1.30,4.85)
	await drive_bench("feed",0)
	await drive_bench("feed",-.346)
	await drive_bench("feed",0)
	await stand(-.40,5.95)
	await drive_bench("row",1.05645)
	await drive_bench("row",.95)
	await drive_bench("row",.77645)
	expect(bench.model.parts.Chain_01.visible,"chain unwinds")
	await drive_bench("row",.95)
	await drive_bench("hub",1)
	await drive_bench("post",.62)
	await stand(1.30,4.65)
	await drive_bench("down",-.626)
	await drive_bench("up",.35)
	await drive_bench("bridge",bench.Model.RUN,75)
	await restore("bridge")
	await stand(-1.30,4.65)
	await drive_bench("far_bridge",bench.Model.RUN)
	await stand(.0,5.95)
	await refused(bench,"kit:bar","Return the bridge","bridge over hand",true)
	await stand(1.30,4.65)
	await drive_bench("down",0)
	await drive_bench("shoes",1)
	await drive_bench("up",.45)
	await drive_bench("bridge",0)
	await stand(.5,5.95)
	await drive_bench("shoes",0)
	await stand(0,5.95)
	await obstruction_on_rails(true)
	await push(KEY_S,2.3)
	await frames(2)
	expect(mast.guide.active==mast.cart.bar and not mast.guide.goal.visible,"parked bench releases the cart light")

func check_return() -> void:
	var g = mast.guide
	g.refresh()
	expect(mast.action_error("kit:bar")=="Park the bench" and g.cue=="dock","bench interrupts first cart page")
	expect(g.active==bench.model.parts.Bail and not g.lit.is_empty() and g.goal.visible,"bench bail and way home")
	var at: Transform3D = bench._at(2.3)*bench.global_transform.affine_inverse()*g.active.global_transform
	expect(g.goal.global_transform.is_equal_approx(at),"ghost at parked bail")

func obstruction_on_rails(behind := false) -> void:
	var wall := StaticBody3D.new()
	var col := CollisionShape3D.new()
	col.shape = BoxShape3D.new()
	col.shape.size = Vector3(.22,1,.12)
	wall.add_child(col)
	game.add_child(wall)
	wall.global_position = mast.to_global(Vector3(0,.5,-6.70) if behind else Vector3(.80,.5,-4.85))
	await frames(3)
	if await take(bench,"bar","brake test"):
		var key := KEY_S if behind else KEY_W
		driver.key(key)
		await travel(70,func():return bench.reason!="")
		driver.key(key,false)
		await frames(2)
		expect(bench.reason=="Path blocked" and prompt().detail==bench.reason,"bar reports obstruction "+_said(prompt()))
		if behind:
			expect(bench.state.away>.15 and bench.state.away<.85,"stops before trapping player "+str(bench.state.away))
		else:expect(bench.state.away>1.94 and bench.state.away<2,"stops at obstacle")
		expect(bench.model.parts.Brake_L.rotation.x>0 and bench.model.parts.Latch.position.y>.04,"brakes off and pin withdrawn")
		await let_go()
	wall.free()
	await frames(2)

func stand(x: float, f: float) -> void:
	driver.stage_pose("bench side",mast.to_global(Vector3(x,.035,-f)))
	await frames(4)

func drive_bench(id: String, goal: float, ticks := 0) -> void:
	if not await take(bench,id,id):return
	var h: Array = bench.HANDLES[id]
	var key: String = h[4]
	var before: float = bench.state[key]
	if key!="head":
		var direction: Vector3 = mast.global_basis*h[5]*signf(goal-before)
		driver.look(game.camera.global_position+direction*6.0-game.camera.global_basis.z*.5)
	pace = 4
	await travel(ticks if ticks else 225,func():return bench.held=="" or bench.reason!="")
	pace = 1
	var after: float = bench.state[key]
	var why: String = bench.reason
	await let_go()
	var reached := after==goal if ticks==0 else minf(before,goal)<after and after<maxf(before,goal)
	expect(reached,id+" from "+str(before)+" to "+str(goal)+" got "+str(after)+" "+why)

func restore(label: String) -> void:
	var saved: Dictionary = bench.capture()
	await reload_mast(label)
	bench = game.equipment.get_equipment("hand_bench")
	expect(bench.capture()==saved and bench.held=="" and bench.grip==0,label+" restored stopped")

func push(key: Key, goal: float) -> bool:
	if not await take(bench,"bar","bench","Pull" if mast.job!=null and mast.job.book()=="arm_grip" and key==KEY_S else "Push"):return false
	driver.key(key)
	await travel(150,func():return (bench.state.away<=goal if key==KEY_W else bench.state.away>=goal) or bench.reason!="")
	driver.key(key,false)
	var reason: String = bench.reason
	await let_go()
	var arrived := absf(bench.state.away-goal)<.06
	expect(arrived,"bench at "+str(goal)+" got "+str(bench.state.away)+" "+reason+" "+str(game.player.global_position))
	expect(bench.model.parts.Brake_R.rotation.x==0,"brakes applied")
	expect(is_equal_approx(bench.model.parts.Latch.position.y,0.0 if goal in bench.STOPS.away else .045),"pin drops at sockets only")
	expect(absf(angle_difference(bench.model.parts.Wheel_FL.rotation.x,(2.3-bench.state.away)/.098))<.001,"wheel rolls")
	return arrived
