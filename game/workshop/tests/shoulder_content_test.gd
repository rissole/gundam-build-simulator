extends "res://tests/kit/stage_section.gd"
## Both arms' own solids and shoulder hardware, set where they go on the built chest: every bolt and pin has its bore, and
## the brace and drives clear each other, the arm and the chest. No walking or aiming sweep.
const Sweep=preload("res://scripts/motion_sweep.gd")
const Solids=preload("res://tests/kit/chest_solids.gd")
## Known fault of the ready-made arms, drawn for the old chest (RD3-handoff.md): their four ring bolts stand in the cup's
## petals and their three drives in the turning part. The arm the player builds brings its own shoulder and replaces them.
## Exactly these may touch: any other piece fails here, and so does one of these once it is clear, to come off the list.
const STAND_IN_BOLTS := ["CH-811","CH-812","CH-813"]
const STAND_IN_DRIVES := ["CH-836","CH-837","CH-840"]
var fixture: Node3D
## From where the arms are laid out to the chest.
var built: Transform3D
var bodies: Dictionary={}
func source_body(uid: String,frame: Transform3D) -> StaticBody3D:
	var body=StaticBody3D.new();body.name=uid;body.collision_layer=1<<18;body.collision_mask=0;fixture.add_child(body)
	var primitives: Array=game.leg_content.sources[uid].primitives
	for n in range(primitives.size()):
		var col=CollisionShape3D.new();col.shape=LegSourceGeometry.make_mesh({"primitives":[primitives[n]]}).create_trimesh_shape();col.set_meta("primitive",n);body.add_child(col)
	body.global_transform=frame*game.source[uid].transform
	bodies[uid]=body
	return body
func run() -> void:
	if not await start("chest"):finish();return
	fixture=Node3D.new();game.add_child(fixture)
	# The arms are laid out off to the side, as they would sit on the chest.
	var scene=Transform3D(Basis.IDENTITY,Vector3(70,20,0))
	built=game.runtime.node("chest_base").global_transform*scene.affine_inverse()
	for side in ["left","right"]:
		var id=side+"_arm";var arm_frame=scene*game.runtime.local_slot_pose("chest_base",id)
		for uid in game.runtime.definition(id).context_sources:source_body(uid,arm_frame)
		expect(Solids.add(game,fixture,built*arm_frame,AABB(Vector3(-.9,-.9,-.3),Vector3(1.8,1.8,2.2)))>10,"the chest's pieces round "+id)
		for sid in game.runtime.definition("chest_base").slots:
			if not sid.begins_with(id+"/") or "pin" in sid or "keeper" in sid or "bolt" in sid or "washer" in sid or "service" in sid:continue
			var uid: String=game.model.slot_definition("chest_base",sid).pose_source
			source_body(uid,scene*game.runtime.local_slot_pose("chest_base",sid)*game.source[uid].transform.affine_inverse())
	await frames(3)
	var space=game.get_world_3d().direct_space_state
	for side in ["left","right"]:
		var sign_f=-1 if side=="left" else 1;var id=side+"_arm";var frame=scene*game.runtime.local_slot_pose("chest_base",id)
		for theta in [45,135,225,315]:
			var a=deg_to_rad(theta);var p=Vector3(sign_f*.405*sin(a),.405*cos(a),.12)
			var hit=space.intersect_ray(PhysicsRayQueryParameters3D.create(frame*(p-Vector3.BACK*.2),frame*(p+Vector3.BACK*.2),1<<18))
			expect(hit.is_empty(),id+" ring/cup M24 through bore "+str(theta)+": "+str(hit.get("collider","")))
			var bolt=CylinderShape3D.new();bolt.radius=.012;bolt.height=.4
			var cup:=in_chest(bolt,frame*Transform3D(Basis(Vector3.RIGHT,PI/2),p))
			expect(known(cup,STAND_IN_BOLTS),id+" stand-in M24 "+str(theta)+" is in the cup's petal and nothing else: "+cup)
		for theta in [100,180,260]:
			var a=deg_to_rad(theta);var b=deg_to_rad(theta+45)
			for entry in [["A",Vector3(sign_f*.46*sin(a),.46*cos(a),.64)],["B",Vector3(sign_f*.34*sin(b),.34*cos(b),1.5)]]:
				var shape=CylinderShape3D.new();shape.radius=.020;shape.height=.14
				var hit=Sweep.overlap(space,shape,frame*Transform3D(Basis(Vector3.BACK,-PI/2),entry[1]),1<<18,[],-.0001)
				expect(hit.is_empty(),id+" actual Ø40 drive "+str(theta)+" "+entry[0]+" pin fits arm, fixed clevis and cartridge: "+str(hit.get("collider","")))
		for key in [Vector3(sign_f*.25,.05,1.05),Vector3(-sign_f*.25,-.15,1.05)]:
			var shape=CylinderShape3D.new();shape.radius=.020;shape.height=.14
			var hit=Sweep.overlap(space,shape,frame*Transform3D(Basis(Vector3.BACK,-PI/2),key),1<<18,[],-.0001)
			expect(hit.is_empty(),id+" keyed brace has a clear Ø40 pin bore: "+str(hit.get("collider","")))
			expect(in_chest(shape,frame*Transform3D(Basis(Vector3.BACK,-PI/2),key)).is_empty(),id+" brace pin clears the chest: "+in_chest(shape,frame*Transform3D(Basis(Vector3.BACK,-PI/2),key)))
		for suffix in ["brace","drive_1","drive_2","drive_3"]:
			var uid: String=game.model.slot_definition("chest_base",id+"/"+suffix).pose_source
			var body: StaticBody3D=bodies[uid];var contact=""
			for primitive in game.leg_content.sources[uid].primitives:
				var shape: Shape3D;var basis=Basis.IDENTITY
				if primitive.shape=="box":shape=BoxShape3D.new();shape.size=AssemblyRuntime.vec(primitive.size)
				else:
					shape=CylinderShape3D.new();shape.radius=primitive.outer;shape.height=primitive.length
					var axis=Vector3.RIGHT if primitive.axis is String else AssemblyRuntime.vec(primitive.axis)
					basis=Basis(Quaternion(Vector3.UP,axis))
				var hit=Sweep.overlap(space,shape,body.global_transform*Transform3D(basis,AssemblyRuntime.vec(primitive.center)),1<<18,[body.get_rid()],-.0005)
				var part:=in_chest(shape,body.global_transform*Transform3D(basis,AssemblyRuntime.vec(primitive.center)))
				if not part.is_empty():contact="chest "+part;break
				if not hit.is_empty():
					var col=hit.collider.shape_owner_get_owner(hit.collider.shape_find_owner(hit.shape))
					contact=str(hit.collider.name)+" primitive "+str(col.get_meta("primitive"))+" at "+str(primitive.center);break
			if suffix=="brace":expect(contact.is_empty(),id+" brace source clears other installed solids at neutral: "+contact)
			else:expect(contact.begins_with("chest ") and known(contact,STAND_IN_DRIVES),id+" stand-in "+suffix+" is in the turning part and nothing else: "+contact)
	finish()

## The first of the chest's pieces a shape is in, or "".
func in_chest(shape: Shape3D, at: Transform3D) -> String:
	var hit:=Sweep.overlap(game.get_world_3d().direct_space_state,shape,built*at,Solids.LAYER,[],-.0005)
	return "" if hit.is_empty() else str(hit.collider.name)

func known(piece: String, numbers: Array) -> bool:
	return numbers.any(func(number):return piece.get_slice(" ",piece.get_slice_count(" ")-1).begins_with(number+"__"))

func finish() -> void:
	var passed=checks.all(func(check):return check.passed)
	write_evidence("res://verification/shoulder-content.json",{"scope":"the arms' shoulder hardware on the built chest; no reach, walking or rendered review","checks":checks})
	print("SHOULDER_CONTENT ","PASS " if passed else "FAIL ",checks.size()," checks")
	if game!=null:game.free()
	quit(0 if passed else 1)
