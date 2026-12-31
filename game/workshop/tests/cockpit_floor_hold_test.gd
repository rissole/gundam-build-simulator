extends "res://tests/kit/seat_bench.gd"
func run() -> void:
	adopt(await boot_workshop("cockpit_floor"))
	var m=game.equipment.get_equipment("cockpit_work")
	var stages=Stages.new(game)
	expect(stages.supply_cockpit("cockpit_floor",4).is_empty(),"through ear two")
	expect(m.busy_reason("build:ear_1")=="Pocket M16 washers","stock hardware first")
	for k in ["w-16","h-16040"]:expect(game.model.stock_pocket(k).ok,k)
	expect(m.busy_reason("build:ear_1")=="","pick up")
	expect(stages._mount_cylinder("ear_1","cockpit_frame","ear_1").is_empty(),"seat")
	var hold=m.ears.ear_1
	for sid in hold.washers+hold.bolts.slice(0,2):
		expect(game.hands.occupant()=="ear_1","brace at "+sid)
		var kind=game.model.slot_definition("cockpit_frame",sid).accepts
		var uid=game.model.find_item(kind,"pocket")
		expect(game.model.install("cockpit_frame",sid,uid).ok,"fasten "+sid)
	expect(game.hands.occupant()=="","released after two")
	stages._fill("cockpit_frame",hold.bolts)
	expect(stages._mount_cylinder("ear_2","cockpit_frame","ear_2").is_empty(),"seat ear two")
	stages._fill("cockpit_frame",m.ears.ear_2.washers+m.ears.ear_2.bolts)
	expect(stages.supply_cockpit("cockpit_floor",7,0,5).is_empty(),"fit drives")
	await frames(5)
	for i in 4:
		var cmd="wedge"+str(i)
		var mesh=m.fixtures[cmd]
		var start=mesh.global_position
		await aim(cmd,start,Vector3(-8.66,.025,7.21))
		var screen=game.camera.unproject_position(start)
		var dir=m._direction(cmd)
		m.drag(cmd,dir*80)
		expect(dir.dot((game.camera.unproject_position(mesh.global_position)-screen).normalized())>.99,"wedge follows")
		m.drag(cmd,dir*90)
	expect(m.track.global_position.y>m.rest.y+.019,"last support clears")
	await frames(5)
	expect(m.track.global_position.y<m.rest.y+.006,"landing")
	await frames(10)
	expect(is_equal_approx(m.track.global_position.y,m.rest.y),"rest")
	finish("COCKPIT_FLOOR_HOLD")
