extends "res://tests/kit/crane_ride_check.gd"
## One complete ridden flight. The trip groups check other loads in their
## actual stages. Only the independent stock extraction uses the full racks.
func run() -> void:
	if not await start("foot"):finish_as("CRANE_RIDE_CLEARANCE");return
	bind()
	_check_knees()
	_off_the_racks()
	for key in ["foot_cradle","right_foot","empty_pallet"]:expect(ride.ridden(key),key+" is ridden")
	if fill_to_cradle():
		ends_clear(["foot_cradle"],"foot")
		ways_clear(["foot_cradle"],"foot",[])
		await ride_route("foot_cradle",NAN,Vector3(-2.0,0,0))
	finish_as("CRANE_RIDE_CLEARANCE")

## What the crane takes from the chest's open racks comes straight up past everything that lies there in stock, so in any
## order: only the upper one of a pile goes first.
func _off_the_racks() -> void:
	var keep: String=crane.task;var caught: Array[String]=[];var count:=0;var bodies:={}
	var keys: Array=crane.tasks.keys().filter(func(key):return ride.ridden(key) and str(crane.tasks[key].source_support).begins_with("chest_") and str(crane.tasks[key].source_support).contains("_rack"))
	for key in keys:crane._select_route(key);bodies[key]=crane.load_body
	for key in keys:
		crane._select_route(key);count+=1
		var from: Transform3D=preload("res://scripts/hangar_layout.gd").authored_pose(crane.tasks[key].source_pose)
		var own: Array[RID]=[]
		MotionSweep.collect_rids(bodies[key],own)
		for other in keys:
			if other!=key and Vector2(bodies[other].global_position.x-from.origin.x,bodies[other].global_position.z-from.origin.z).length()<.01 and bodies[other].global_position.y>from.origin.y:MotionSweep.collect_rids(bodies[other],own)
		var hit: Dictionary=EquipmentRegistry.Motion.sweep(crane,[{"shapes":crane.load_geometry().shapes,"linear":true,"margin":-.003}],4,func(p):return from.translated(Vector3.UP*p*1.2),own)
		if not hit.is_empty():caught.append("%s: %s"%[key,hit.get("collider")])
	crane._select_route(keep);crane._refresh()
	expect(count>0 and caught.is_empty(),"%d loads come straight up off the chest's racks past all that lies there: %s"%[count,"; ".join(caught)])

## The left foot's frame-up steps until C01 is the next pickup.
func fill_to_cradle() -> bool:
	var jig=game.equipment.get_equipment("foot_jig")
	for step in [func():return stages._foot_fill("foot",["F01","F02"]),
			func():return game.automation.suspend_at_station("forefoot","foot_carriage"),
			func():return stages._foot_fill("forefoot",["F04"]),
			func():return stages.command(jig,"clamps"),
			func():return stages.command(jig,"toe"),
			func():return stages.jog(jig,"roll+"),
			func():return stages._foot_fill("foot",["F08","F09"]),
			func():return stages._foot_fill("forefoot",["F10"]),
			func():return stages.jog(jig,"roll-"),
			func():return stages._foot_fill("foot",["F12","F13"]),
			func():return stages._foot_fill("forefoot",["F14","F15"])]:
		var error: String=step.call()
		if not error.is_empty():expect(false,"the left foot's frame-up reaches C01: "+error);return false
	expect(crane.next_route()=="foot_cradle","C01 is the next pickup: "+crane.next_route())
	return crane.next_route()=="foot_cradle"

## Only the continuous knees bridge gaps in the old stepped solids.
## Test the entire bay behind each mast against the loads along every
## authored leg, including routes with known clashes elsewhere.
func _check_knees() -> void:
	var keep: String = crane.task
	var blocked := []
	var count := 0
	for key in crane.tasks:
		crane._select_route(key)
		var bounds := AABB()
		for item in crane.load_geometry().shapes:
			var box = MotionSweep.local_bounds(item.shape)
			if box==null:continue
			var local: AABB = item.transform*box
			bounds = local if bounds==AABB() else bounds.merge(local)
		for i in range(1,crane.route.size()):
			var a: Transform3D = crane.route[i-1]
			var b: Transform3D = crane.route[i]
			var sweep: AABB = (a*bounds).merge(b*bounds)
			if not a.basis.is_equal_approx(b.basis):
				# A sphere encloses every intervening orientation.
				sweep = AABB(a.origin,Vector3.ZERO).expand(b.origin).grow((bounds.get_center().abs()+bounds.size/2).length())
			for x in [8.8,17.2]:
				if sweep.intersects(AABB(Vector3(x-.2,0,31.4),Vector3(.4,2.87,1.48))):blocked.append([key,i])
			count+=1
	crane._select_route(keep)
	expect(count>0 and blocked.is_empty(),"Knee bays clear of "+str(count)+" crane load strokes "+str(blocked))
