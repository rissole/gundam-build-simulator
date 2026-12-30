extends "res://tests/kit/leg_engine_bench.gd"

func run() -> void:
	await exercise("cockpit_wheels",3,"spin1")

func exercise(stage: String, before: int, cmd: String) -> void:
	adopt(await boot_workshop(stage))
	var stages := Stages.new(game)
	var error := stages.supply_cockpit(stage,before)
	expect(error.is_empty(),"Prepare "+stage+" "+error)
	var machine: Node = game.equipment.get_equipment("cockpit_work")
	var step: Dictionary = game.manual_progress.chapters().filter(func(c):return c.id==stage)[0].steps[before]
	game.manual_progress.pin(step.owner,step.page)
	for obj in step.definition.objectives:
		if obj.get("command")==cmd:break
		match obj.op:
			"seat":expect(stages._mount_cylinder(obj.slot,step.owner,obj.slot).is_empty(),"seat "+obj.slot)
			"fit":stages._fill(step.owner,obj.slots)
			"operate":machine.work(step.owner,obj.command)
	await frames(8)
	var entries: Array = machine.controls().filter(func(e):return e.action==cmd)
	expect(entries.size()==1,"offer "+cmd)
	if entries.size()==1:
		var row: Dictionary = entries[0]
		var feet := Vector3(-6.15,.025,6.5) if stage=="cockpit_floor" else front(game.runtime.definition(step.owner).only_station)
		await aim(cmd,row.point,feet)
		expect(aimed("equipment","action",cmd),cmd+" in reach "+told())
		var tyre: MeshInstance3D = machine._mesh(step.owner,"CH-413")
		var start := tyre.global_basis
		driver.click()
		await frames(2)
		for tick in 12:
			var event := InputEventMouseMotion.new()
			event.relative = machine._direction(cmd)*16
			game.automation.send(event)
			await frames(1)
			if cmd=="roll" and tick in [2,5,8]:check_fixed(game)
			if tick==(1 if cmd=="lock1" else 4):
				expect(machine.stroke>0 and machine.stroke<1,"partial stroke")
				expect(tyre.global_basis.is_equal_approx(start)==(cmd=="lock1"),"only the brake holds the tyre")
		driver.click(MOUSE_BUTTON_LEFT,false,false)
		await frames(4)
		expect(machine.made.has(cmd),"finish "+cmd)
		expect(machine.validate(machine.capture()).is_empty(),"save "+cmd)
	if cmd=="lock1":
		var release: Array = machine.controls().filter(func(e):return e.action=="pull1")
		expect(release.size()==1,"the ring frees the braked drive")
		if not release.is_empty():
			var tyre: MeshInstance3D = machine._mesh("drive_1","CH-413")
			var start := tyre.global_basis
			await aim("pull1",release[0].point,front("prep7"))
			expect(aimed("equipment","action","pull1"),"reach the ring "+told())
			driver.click()
			await frames(2)
			for tick in 10:
				var event := InputEventMouseMotion.new()
				event.relative = Vector2.UP*16
				game.automation.send(event)
				await frames(1)
				if tick==4:expect(not tyre.global_basis.is_equal_approx(start),"the released wheel turns")
			driver.click(MOUSE_BUTTON_LEFT,false,false)
			await frames(3)
			expect(machine.made.has("pull1"),"the cover is released")
	if cmd=="roll":
		check_fixed(game)
		game.save.path = path
		expect(game.save.save_now().is_empty(),"save parked floor")
		var loaded := await Roundtrip.boot_isolated(self,path)
		expect(loaded.restored_save,"restore parked floor")
		check_fixed(loaded)
		loaded.get_parent().free()
		preload("res://scripts/workshop_save.gd").delete(path)
		var lift: Node = game.equipment.get_equipment("chest_lift")
		var floor_body: Node3D = game.runtime.node(step.owner)
		expect(floor_body.global_position.is_equal_approx(Vector3(-7.4,.254,7.35)),"floor stands 15 cm down the track")
		expect(not lift._own().has(floor_body.get_rid()),"lift still sweeps against a parked load")
		expect(preload("res://tests/kit/lift_ground.gd").standing(game).is_empty(),"only lift equipment in the reserved ground")
		expect(lift._in_the_way(-1).is_empty(),"the loaded track leaves the lift free")
	finish("COCKPIT_"+cmd.to_upper())

func check_fixed(workshop: Node) -> void:
	for owner in ["ear_1","ear_2","cockpit_frame","drive_1","drive_2","plain_1","plain_2"]:
		var checked := 0
		for mesh in workshop.runtime.node(owner).get_children():
			var sid := str(mesh.get_meta("slot_id",""))
			if sid.is_empty():continue
			if not owner.begins_with("ear") and sid.get_slice("__",0) not in ["CH-401","CH-435","CH-434","CH-453"]:continue
			expect(mesh.transform.is_equal_approx(workshop.runtime.local_slot_pose(owner,sid,false)),sid+" stays on its seat")
			checked += 1
		expect(checked>0,owner+" has fixed parts")
