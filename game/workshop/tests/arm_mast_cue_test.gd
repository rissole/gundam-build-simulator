extends "res://tests/arm_forearm_input_test.gd"

# Read the tree, including previously lit objects outside the guide.
func audit(id: String, target: Node = null) -> void:
	var g = mast.guide
	game.manual_progress.refresh()
	game.hud.refresh()
	var page: Dictionary = game.manual_progress.tracked()
	if id in ["empty","done"]:
		expect(page.is_empty() and not game.hud.manual.visible,"panel clear "+id)
	else:
		expect(not page.is_empty() and id.trim_suffix("true").trim_suffix("false") in page.definition.cues and game.hud.manual.visible and game.hud.goal_label.text==page.definition.goal,"panel follows "+id)
	if target!=null or g.held:
		var command: String = g.action(id)
		var why: String = mast.action_error(command)
		expect(why=="" or (why=="Stand behind the bar" and g.stand_here is Vector3),id+" offered or directed behind bar "+why)
		game.paused = true
		g.refresh()
		expect(mast.action_error(command)=="Game is paused" and g.active==null and g.lit.is_empty() and not g.goal.visible,id+" pause clears guidance")
		game.paused = false
		g.refresh()
	var directional := id in ["lift","raise","pump","press_top","press_low","bend","level","straight"]
	expect(g.arrows.visible==directional,id+" direction visible only on directed strokes")
	if directional:
		var axis: Vector3 = g.arrows.get_child(1).global_basis.x
		var way := Vector3.DOWN
		if id not in ["lift","raise","pump"]:
			way = mast.kit.parts[mast.trip.wheel()].root.global_basis.x*(-1 if id=="level" else 1)
		expect(g.arrows.get_child_count()==3 and axis.is_equal_approx(way),id+" arrow sense")
	var found := 0
	var wrong := []
	for mesh in mast.find_children("*","GeometryInstance3D",true,false):
		if g.arrows.is_ancestor_of(mesh):
			if mesh.material_override!=g.arrows.material:wrong.append(mesh.name)
			continue
		if g.goal.is_ancestor_of(mesh):
			if mesh.is_visible_in_tree():
				if not g.operating or mesh.material_override!=g.goal.material:wrong.append(mesh.name)
				found += 1
			continue
		for mat in [mesh.material_overlay,mesh.material_override]:
			if mat is ShaderMaterial and mat.shader==g.Target.GLOW:
				if mat!=g.amber or target==null or (mesh!=target and (target is GeometryInstance3D or not target.is_ancestor_of(mesh))):wrong.append(mesh.name)
				found += 1
	expect(id==g.cue and wrong.is_empty() and (found>0)==(target!=null or g.operating),id+" cue only "+str(wrong))

func run() -> void:
	game = await boot_workshop()
	expect(await game.run_stage("arm_mast")=="","standalone")
	mast = game.equipment.get_equipment("arm_mast")
	var state: Dictionary = mast.HOME.duplicate(true)
	var t = mast.trip
	var g = mast.guide
	var bar = mast.cart.bar
	var chain = mast.kit.parts.chain.grip
	await frames(4)
	driver = PlayerDriver.new(game)
	expect(game.hud.step_number.text=="STEP 1 OF 17","opens at first page")
	driver.tap(KEY_TAB)
	expect(not game.hud.manual.visible,"Tab hides")
	driver.tap(KEY_TAB)
	expect(game.hud.manual.visible,"Tab restores")
	driver.tap(KEY_M)
	expect(game.hud.browser.visible and game.hud.browser.detail_goal.text==game.hud.goal_label.text,"M opens current goal")
	driver.tap(KEY_M)
	audit("dock",bar)
	state.travel = mast.Cart.END
	mast.apply(state)
	audit("jaws",mast.kit.parts.jaws.grip)
	state.phase = 1.0
	state.closed = true
	mast.apply(state)
	audit("lift",chain)
	state.height = 3.0
	mast.apply(state)
	audit("return",bar)
	state.travel = 0.0
	for i in 5:
		state.swap = i
		mast.apply(state)
		audit("insert%dfalse"%i,g.pieces[i])
		g.use()
		audit("insert%dtrue"%i)
	state.swap = 5
	for id in t.ORDER:
		state.trip.step = id
		state.height = 3.0 if id=="raise" else 4.5
		state.travel = mast.Cart.END if t.ORDER.find(id) in range(2,t.ORDER.find("out")+1) else 0.0
		if id.begins_with("screw"):
			await stand(1.24,-.8)
			mast.apply(state)
			expect(mast.action_error("kit:"+id)=="Path blocked" and g.stand_here is Vector3 and g.lit.is_empty(),"step out of screw path "+id)
			await stand(1.95,-.8)
		mast.apply(state)
		match id:
			"raise":audit(id,chain)
			"in","out","pump":audit(id,bar)
			"release":audit(id,t.valve)
			"done":audit(id)
			"bend","level","straight":audit(id,mast.kit.parts.elbow.grip)
			"press_top","press_low":audit(id,mast.kit.parts.press.grip)
			"catch_top","catch_low":audit(id,t.catcher)
			"screw_top","screw_low":audit(id,t.screw)
			"draw","home":audit(id,t.holds.R.Shoe)
			_:audit(id,t.holds[id.right(1)].Pin if id.begins_with("pin") else t.holds[id.right(1)].Shoe)
	await full_hands()
	state = mast.HOME.duplicate()
	state.empty = true
	mast.apply(state)
	audit("empty")
	finish("ARM_MAST_CUE")

func full_hands() -> void:
	var bin: Node3D = game.bins["fa-205"]
	var point: Vector3 = game.storage.aim_point(bin)
	var feet := point+bin.global_basis.z
	feet.y = .02
	await driver.stage_aim("bushing shelf",point,feet)
	driver.tap(KEY_E)
	await frames(3)
	var uid: String = game.model.held_item()
	expect(uid.begins_with("FA-205"),"took bushing")
	for row in [["jaws","jaws",1.62,.5],["lift","chain",2.24,-1.9],["pump","pump",.45,2.75],
			["press_top","press",2.25,.38],["close_R","close_R",1.55,.36],
			["bend","elbow",1.65,.35],["pin_R","pin_R",1.55,0]]:
		var state: Dictionary = mast.HOME.duplicate(true)
		state.travel = 0.0 if row[0]=="pin_R" else mast.Cart.END
		if row[0]!="jaws":
			state.phase = 1.0
			state.closed = true
		if row[0] in mast.trip.ORDER:
			state.swap = 5
			state.height = 4.5
			state.trip.step = row[0]
		mast.apply(state)
		await stand(row[2],row[3])
		expect(mast.guide.active==game.components.held_body and mast.guide.recovery=="hands","point to held part "+row[0])
		await refused(mast,"kit:"+row[1],"Hands full",row[0],true)
		expect(game.model.held_item()==uid and game.desktop_input.held_control().is_empty(),"still carrying at "+row[0])
