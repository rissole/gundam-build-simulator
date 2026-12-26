extends Node3D
## The second calf engine's stand, on the floor beside Workbench 1 (workshop-layout.json
## engine_stand, from tools/author_engine_fit.py): a square rim on four legs. The engine hangs in
## it by its chamber flange, bell up, its narrow end inside.
const Builder = preload("res://scripts/rig_builder.gd")
const Layout = preload("res://scripts/hangar_layout.gd")
const RAIL := .08   # the rim's rails, across
const DEEP := .06
const PAD := .02    # rubber under the ring
const LEG := .06

func _init(storage: Node) -> void:
	name = "EngineStand"
	var spec: Dictionary = Layout.layout().workshop.engine_stand
	position = AssemblyRuntime.vec(spec.position)
	var body := StaticBody3D.new();body.name = "EngineStandSolid";body.collision_layer = PhysicsLayers.WORLD
	body.set_meta("player_name","engine stand")
	add_child(body)
	var build := Builder.new()
	build.begin(self)
	var middle: float = spec.inside/2+RAIL/2
	var outside: float = spec.inside+RAIL*2
	var top: float = spec.rim-PAD
	var member := func(id: String, at: Vector3, size: Vector3, role: String, by: String) -> void:
		build.box(id,at,size,role,by)
		storage._collision(body,at,size)
	for x in [-1,1]:
		for z in [-1,1]:
			var leg := "leg_%d_%d"%[x,z]
			var at := Vector3(x*middle,0,z*middle)
			member.call(leg,at+Vector3.UP*(top-DEEP)/2,Vector3(LEG,top-DEEP,LEG),"frame","sole_%d_%d"%[x,z])
			build.box("sole_%d_%d"%[x,z],at+Vector3.UP*.006,Vector3(.14,.012,.14),"foundation","floor")
			for bolt in [Vector3(-.05,.012,-.05),Vector3(.05,.012,.05)]:build.bolt(at+bolt,Vector3.UP,.8)
			for way in [Vector3(-x,0,0),Vector3(0,0,-z)]:build.gusset("%s_%s"%[leg,"x" if way.x != 0 else "z"],at+Vector3.UP*(top-DEEP)+way*LEG/2,way,Vector3.DOWN,.14,.14,.010,"frame",leg)
	# Stop the rubber under the shoulder (r308–349). Even the pad
	# corners must miss the loose retaining ring starting at r356.
	var pad_centre: float = spec.inside/2+.014
	for side in [-1,1]:
		member.call("rim_x_%d"%side,Vector3(0,top-DEEP/2,side*middle),Vector3(outside,DEEP,RAIL),"frame","leg_-1_%d"%side)
		member.call("rim_z_%d"%side,Vector3(side*middle,top-DEEP/2,0),Vector3(RAIL,DEEP,spec.inside),"frame","leg_%d_-1"%side)
		member.call("tie_x_%d"%side,Vector3(0,.16,side*middle),Vector3(outside-LEG*2-.02,.05,.04),"frame","leg_-1_%d"%side)
		member.call("tie_z_%d"%side,Vector3(side*middle,.16,0),Vector3(.04,.05,outside-LEG*2-.02),"frame","leg_%d_-1"%side)
		build.block("pad_x_%d"%side,Vector3(0,top+PAD/2,side*pad_centre),Vector3(.13,PAD,.024),"pad","rim_x_%d"%side)
		build.block("pad_z_%d"%side,Vector3(side*pad_centre,top+PAD/2,0),Vector3(.024,PAD,.13),"pad","rim_z_%d"%side)
	build.finish()
