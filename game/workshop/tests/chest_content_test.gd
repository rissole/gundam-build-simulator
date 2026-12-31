extends "res://tests/kit/crane_ride_check.gd"
## The built chest on its lift, ready to fly: its own pieces leave room for what joins it at the waist and at the back,
## it is no wider or taller than the hall allows for, and its flight is clear.
## Places come from the waist's own slots, and are looked at in the chest's own pieces. No walking, no flight at the levers.
const Solids=preload("res://tests/kit/chest_solids.gd")
const Sweep=preload("res://scripts/motion_sweep.gd")
const KEY="PV-321__"
var chest: Node3D

func run() -> void:
	if not await start("chest"):done();return
	await frames(3)
	var model: AssemblyModel=game.model
	chest=game.runtime.node("chest_base")
	expect(model.assemblies.chest_base.location=="support:chest_lift_bed","the chest stands on its lift")
	expect(model.milestone("chest_base","flight") and not model.milestone("chest_base","unknown"),"it is whole, and only what was built counts as done")
	var invalid=model.definitions.duplicate(true)
	invalid.assemblies.left_arm.context_sources=[]
	expect(not AssemblyModel.validate_definitions(invalid).is_empty(),"slotless prepared assemblies require physical source context")
	# Where the waist is, seen from the chest as it will sit on it.
	var waist: Transform3D=chest.global_transform*game.runtime.local_slot_pose("pelvis","chest").affine_inverse()
	var joint:=waist*Transform3D(Basis.IDENTITY,Vector3(0,AssemblyRuntime.vec(model.slot_definition("pelvis","chest").snap_position).y,0))
	expect(Solids.add(game,game,joint,AABB(Vector3(-1.2,-.2,-.9),Vector3(2.4,1.5,3)))>20,"the chest's pieces round the joint and behind it")
	await frames(3)
	var bolts: Array=model.definitions.assemblies[model.assemblies.pelvis.definition].slots.keys().filter(func(sid):return sid.begins_with("chest/bolt_"))
	expect(bolts.size()==4,"four waist bolts")
	for sid in bolts:
		var at: Vector3=joint.affine_inverse()*(waist*game.runtime.local_slot_pose("pelvis",sid)).origin
		expect(inside(joint,Vector3(at.x,.30,at.z),Vector3(at.x,-.10,at.z)).is_empty(),"the waist bolt's bore is open at %s: %s"%[at,inside(joint,Vector3(at.x,.30,at.z),Vector3(at.x,-.10,at.z))])
	# The waist's four keys as they stand in it, let into the chest's key blocks.
	var pelvis: Node3D=game.runtime.node("pelvis")
	var keys:=0
	for owner in model.assemblies:
		if owner!="pelvis" and model.top_level(owner)!="pelvis":continue
		var slots: Dictionary=game.runtime.definition(owner).slots
		for sid in slots:
			if not str(slots[sid].get("pose_source","")).begins_with(KEY):continue
			keys+=1
			var at: Transform3D=waist*pelvis.global_transform.affine_inverse()*game.runtime.node(owner).global_transform*game.runtime.local_slot_pose(owner,sid)
			var shape:=BoxShape3D.new();shape.size=game.source[slots[sid].pose_source].mesh.get_aabb().size-Vector3.ONE*.002
			var hit:=Sweep.overlap(game.get_world_3d().direct_space_state,shape,at,Solids.LAYER,[],0.0)
			var spot: Vector3=(joint.affine_inverse()*at).origin.snapped(Vector3.ONE*.001)
			expect(hit.is_empty(),"the key at %s enters its block freely: %s"%[spot,"" if hit.is_empty() else hit.collider.name])
			# In the block, not beside it: the block's own top is over the key.
			var over:=inside(joint,spot,spot+Vector3.UP*.3)
			expect(over.contains("CH-103"),"a key block closes over the key at %s: %s"%[spot,over])
	expect(keys==4,"four waist keys: %d"%keys)
	for y in [.25,.65,1.05]:
		var hit:=inside(joint,Vector3(0,y,2),Vector3(0,y,.8))
		expect(hit.is_empty(),"the back is open to the core at %.2f: %s"%[y,hit])
	var size:=size_of("chest_base",joint.affine_inverse())
	expect(size.position.x>=-2.99 and size.end.x<=2.99 and size.end.y<=4.28,"the whole chest keeps to its width and height: %s to %s"%[size.position,size.end])
	bind()
	ends_clear(["chest"],"chest")
	ways_clear(["chest"],"chest")
	done()

## The space a build's pieces take, seen from `frame`.
func size_of(owner: String, frame: Transform3D) -> AABB:
	var box:=AABB()
	var slots: Dictionary=game.runtime.definition(owner).slots
	for sid in slots:
		var fitted: String=str(game.model.assemblies[owner].slots.get(sid,""))
		if fitted.is_empty():continue
		var piece: AABB=size_of(fitted,frame) if slots[sid].has("assembly") else frame*game.runtime.node(owner).global_transform*game.runtime.local_slot_pose(owner,sid)*game.source[slots[sid].pose_source].mesh.get_aabb()
		box=piece if box.size==Vector3.ZERO else box.merge(piece)
	return box

## The first of the chest's pieces on the line, or "".
func inside(frame: Transform3D, from: Vector3, to: Vector3) -> String:
	var hit: Dictionary=game.get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(frame*from,frame*to,Solids.LAYER))
	return "" if hit.is_empty() else "%s at %s"%[hit.collider.name,(frame.affine_inverse()*hit.position).snapped(Vector3.ONE*.001)]

func done() -> void:
	var passed=checks.all(func(check):return check.passed)
	write_evidence("res://verification/chest-content.json",{"scope":"the built chest's bores, key pockets, rear way in, size and flight; no visibility/reach acceptance","checks":checks})
	print("CHEST_CONTENT ","PASS " if passed else "FAIL ",checks.size()," checks")
	if game!=null:game.free()
	quit(0 if passed else 1)
