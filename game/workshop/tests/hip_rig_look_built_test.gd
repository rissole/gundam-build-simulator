extends "res://tests/hip_rig_look_test.gd"
## hip_rig_look_test with the finished hip on the heavy module rig: the drawn rig,
## its top jaws at every height, the drawer pushed in and along its way out, and
## the hip lifted straight up by the crane. The hip's own parts are read by their
## drawn triangles.
## The lift is read against what cannot give way: the hip is built round its
## saddles and jaws (LIFTED), whose solids it has always been lifted through
## (its sweep leaves the rig's own hardware out).
const LIFTED := ["bracket","saddle_","jaw_"]

func run() -> void:
	game=await boot_workshop("pelvis")
	await _ready_rig()
	var body: Node3D=game.runtime.node("pelvis")
	var frame:=body.global_transform
	var robot:=triangles([body],frame,AABB(Vector3(-1.4,-1.3,-1.6),Vector3(2.8,3.0,3.4)))
	expect(robot.count>150000,"the built hip is read (%d triangles)"%robot.count)
	var still: Dictionary={}
	for k in 26:
		pose(1.0,0.0,k/25.0)
		into(drawn_groups(),robot,frame,"jaws at %.2f"%(k/25.0),still)
	expect(still.is_empty(),"the finished hip clears the rig with its jaws at every height"+brief(still))
	var out: Dictionary={}
	for k in 27:
		pose(1.0,k/26.0,0.0);into(drawn_groups([hip.slide_node,hip.slide_middle]),robot,frame,"drawer at %.2f"%(k/26.0),out)
	expect(out.is_empty(),"the empty drawer runs clear under the built hip"+brief(out))
	pose(1.0,0.0,1.0)
	var lift: Dictionary={};var through: Dictionary={}
	for k in range(1,51):
		var at:=frame.translated(Vector3.UP*k*.05)
		into(drawn_groups(),robot,at,"lifted %.2f m"%(k*.05),lift,LIFTED)
		into(drawn_groups([roots[1]]),robot,at,"lifted %.2f m"%(k*.05),through,["sill","jack","crossbeam","beam_shoe","column","hose"])
	expect(lift.is_empty(),"the hip lifts clear of the rig's feet, crossbeam and columns, and of the galleries"+brief(lift))
	print("HIP_RIG_LOOK lifted through (as its solids are): ",brief(through))
	pose(1.0,0.0,0.0)
	var flat:=flush(robot,frame)
	expect(flat.is_empty(),"no rig face lies in the plane of a hip face"+brief(flat))
	coplanar()
	hip.sync();supports._pose()
	await over_the_wells()
	_end("HIP_RIG_LOOK_BUILT")

## The stands are empty here: a person walks over each well, its rim no kerb.
func over_the_wells() -> void:
	game.automated_test=true
	for id in hip.stands:
		var center: Vector3=hip._socket_pose(id,1.0).origin
		game.player.rotation.y=0.0;game.player.velocity=Vector3.ZERO
		game.player.global_position=Vector3(center.x,.05,center.z-1.4);await frames(5)
		game.scripted_controls={KEY_S:true}
		for k in 120:
			await frames(1)
			if game.player.global_position.z>center.z+1.2:break
		game.scripted_controls={}
		expect(game.player.global_position.z>center.z+1.2,"a person walks over the well of %s (reached %.2f of it)"%[id,game.player.global_position.z-center.z])
