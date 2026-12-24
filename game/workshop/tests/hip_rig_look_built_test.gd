extends "res://tests/hip_rig_look_test.gd"
## hip_rig_look_test with the finished hip on the heavy module rig: the drawn rig,
## its top jaws along their stroke, the drawer pushed in and along its way out, and
## the hip lifted straight up by the crane. The hip's own parts are read by their
## drawn triangles.
## The lift is read against everything on the rig, drawn or solid, over its
## whole height. Only COARSE is left out. The crane's own sweep leaves the rig's
## hardware out, so this check is what keeps the hip from being lifted through
## its saddles and jaws, as it was until 2026-12-24.
const LIFT := 4.0
## The crossbeam's collision boxes stand 40 mm over the beam as drawn, round the
## hip's lugs just above it; the drawn beam is read instead.
const COARSE := ["solid bulky_crossbeam","solid bulky_inner_"]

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
		into(drawn_groups()+solid_groups([roots[1]]),robot,frame,"jaws at %.2f"%(k/25.0),still,COARSE)
	expect(still.is_empty(),"the finished hip clears the rig with its jaws anywhere on their stroke"+brief(still))
	var out: Dictionary={}
	for k in 27:
		pose(1.0,k/26.0,0.0);into(drawn_groups([hip.slide_node,hip.slide_middle]),robot,frame,"drawer at %.2f"%(k/26.0),out)
	expect(out.is_empty(),"the empty drawer runs clear under the built hip"+brief(out))
	pose(1.0,0.0,1.0)
	var lift: Dictionary={}
	risen(drawn_groups()+solid_groups(),robot,frame,LIFT,"lifted off",lift,COARSE)
	expect(lift.is_empty(),"the crane lifts the finished hip straight up, jaws open, through nothing on the rig"+brief(lift))
	# The check itself: closed, the jaws hold the hip down.
	pose(1.0,0.0,0.0)
	var held: Dictionary={}
	risen(drawn_groups([roots[1]])+solid_groups([roots[1]]),robot,frame,.2,"",held)
	expect(["l","r"].all(func(side):return held.has("jaw_head_"+side) and held.has("jaw_pad_"+side)) and held.keys().any(func(id):return id.begins_with("solid bulky_jaw_pelvis")),"closed, both jaws stand in the hip's way up"+brief(held))
	stands(robot,frame)
	pose(1.0,0.0,0.0)
	var flat:=flush(robot,frame)
	expect(flat.is_empty(),"no rig face lies in the plane of a hip face"+brief(flat))
	coplanar()
	hip.sync();supports._pose()
	await over_the_wells()
	_end("HIP_RIG_LOOK_BUILT")

## The hip stands on both saddles and is held by all four jaws: let down 4 mm it
## meets each saddle's pad, raised 4 mm each jaw's.
func stands(robot: Dictionary, frame: Transform3D) -> void:
	for contact in [["saddle_pad",-.004,2],["jaw_pad",.004,4]]:
		var pads: Array=[[]]
		for group in drawn_groups([roots[1]]):
			for box in group:
				if box.id.begins_with(contact[0]):var each: Dictionary=box.duplicate();each.id="%s@%.2f"%[box.id,box.c.z];pads[0].append(each)
		var on: Dictionary={};into(pads,robot,frame.translated(Vector3.UP*contact[1]),"",on)
		expect(pads[0].size()==contact[2] and on.size()==contact[2],"the hip bears on all %d of %s (%d)"%[contact[2],contact[0],on.size()])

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
