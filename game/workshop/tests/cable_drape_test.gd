extends "res://tests/kit/harness.gd"

func _initialize() -> void:run.call_deferred()

func run() -> void:
	# Snap the far end below a lip. The cable between the endpoints has to go around the edge.
	var lip := StaticBody3D.new()
	var obstacle := CollisionShape3D.new()
	var shape := BoxShape3D.new()
	shape.size=Vector3(.6,.035,1)
	obstacle.shape=shape;lip.add_child(obstacle)
	root.add_child(lip)
	await frames(2)
	var rope=preload("res://scripts/cable_drape.gd").new()
	var a:=lip.global_position+Vector3(-.6,.18,0)
	var b:=lip.global_position+Vector3(.6,.18,0)
	var space: PhysicsDirectSpaceState3D=lip.get_world_3d().direct_space_state
	rope.update(a,b,1.78,space,RID(),1.0/60)
	var clear:=true
	for i in 24:
		rope.update(a,b-Vector3.UP*.72,1.78,space,RID(),1.0/60)
		for n in rope.SEGMENTS:
			if not space.intersect_ray(PhysicsRayQueryParameters3D.create(rope.points[n],rope.points[n+1])).is_empty():
				if clear:print("First drape intersection at tick ",i,", segment ",n,": ",rope.points[n]," to ",rope.points[n+1])
				clear=false
	expect(clear,"an abrupt aim change keeps every drape segment clear of the intervening shelf")
	lip.free()
	print("CABLE_DRAPE ", "PASS " if clear else "FAIL ",checks.size()," checks")
	quit(0 if clear else 1)
