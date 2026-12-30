extends "res://tests/kit/harness.gd"
## Sample live meshes, including the other line when two lifts share the mast.
var game: Node
var mast: Node
var geometry := {}
var stage: String
var label := {}
var player := MeshInstance3D.new()
var j
var selected := PackedStringArray()
var strokes := 0

func _initialize() -> void:call_deferred("run")

func run() -> void:
	var route := OS.get_cmdline_user_args()[0]
	stage = route.get_slice(":",0)
	selected = route.get_slice(":",1).split(",",false)
	game = await boot_workshop()
	expect(await game.run_stage(stage)=="",stage+" starts")
	mast = game.equipment.get_equipment("arm_mast")
	var capsule := CapsuleMesh.new()
	var shape: CapsuleShape3D = game.player_collision.shape
	capsule.radius = shape.radius
	capsule.height = shape.height
	player.mesh = capsule
	player.name = "Operator"
	game.add_child(player)
	j = mast.job
	for r in j.rows:
		if not r.has("fixture"):label[r.mesh]=r.uid
	for index in selected:
		var i := int(index)
		var state: Dictionary = mast.capture()
		state.job.step=i
		state.job.held=true
		state.job.stroke=0.0
		if stage=="arm_joint":
			state.travel=mast.Cart.END
			var stop := i
			while not j.STOPS.has(stop):stop+=1
			state.trip.step=j.STOPS[stop]
		mast.apply(state)
		if stage=="arm_joint":
			var spot: Vector3 = j.lift_stand()
			game.player.global_position = spot-Vector3.RIGHT*signf(spot.x-23.29)*.46
			j.point(game.manual_cue_marker)
			expect(mast.action_error("fit")=="Step back" and game.manual_cue_marker.pointed.is_equal_approx(spot),"direct operator out of load path")
			game.player.global_position = spot
			expect(mast.action_error("fit")=="","lift available from marked stance")
		sweep(i)
	expect(strokes==selected.size() and strokes>0,"all requested routes sampled")
	print("LIFT ",stage," ",strokes," routes ", "PASS " if checks.all(func(c):return c.passed) else "FAIL ",checks.size()," checks")
	game.free()
	quit(0 if checks.all(func(c):return c.passed) else 1)

func move(k: int) -> void:
	j.stroke=k*.01
	j.jack_pose()
	j.follow()

func data(node: MeshInstance3D) -> Array:
	var key=node.mesh
	if not geometry.has(key):
		var faces=key.get_faces()
		var tree=TriangleMesh.new()
		tree.create_from_faces(faces)
		# Broad meshes (for instance a shelf and the remote stock in one
		# mesh) have large empty regions. Bound batches of source triangles.
		var chunks := []
		for i in range(0,faces.size(),96):
			var bounds := AABB(faces[i],Vector3.ZERO)
			for k in range(i+1,mini(i+96,faces.size())):bounds = bounds.expand(faces[k])
			chunks.append(bounds)
		geometry[key]=[faces,tree,chunks]
	return geometry[key]

func cut(a: MeshInstance3D,b: MeshInstance3D) -> bool:
	var source := data(a)
	var v: PackedVector3Array = source[0]
	var tri: TriangleMesh = data(b)[1]
	var t := b.global_transform.affine_inverse()*a.global_transform
	var box := b.get_aabb()
	for n in source[2].size():
		if not box.intersects(t*source[2][n]):continue
		for i in range(n*96,mini(n*96+96,v.size()),3):
			var p := t*v[i]
			var q := t*v[i+1]
			var r := t*v[i+2]
			if not AABB(p,Vector3.ZERO).expand(q).expand(r).intersects(box):continue
			if tri.intersect_segment(p,q) or tri.intersect_segment(q,r) or tri.intersect_segment(r,p):return true
	return false

func overlap(a: MeshInstance3D,b: MeshInstance3D) -> bool:
	var t := b.global_transform.affine_inverse()*a.global_transform
	if not b.get_aabb().intersects(t*a.get_aabb()):return false
	if not a.get_aabb().intersects(t.affine_inverse()*b.get_aabb()):return false
	for chunk in data(b)[2]:
		if chunk.intersects(t*a.get_aabb()):return cut(a,b) or cut(b,a)
	return false

func tag(n: Node) -> String:
	if label.has(n):return label[n]
	return str(n.name).get_slice("__",0)

# The standing places used by the input cases. Keep an actual capsule
# in the sweep even though headless play draws no player mesh.
func operator() -> Vector3:
	var p: Vector3 = j.entry().point
	match stage:
		"arm_cooler":return Vector3(20.07,0,-2.48 if j.step==25 else p.z+.14)
		"arm_joint":return j.lift_stand()-Vector3.UP*.04
		"arm_wrist_rams":return Vector3(22.23,0,-2.22) if j.verb()=="Hoist" else Vector3(23.78,0,p.z+.22)
	if p.x<18.3:return Vector3(16.68,0,p.z)
	if p.x<21:return Vector3(18.48,0,-1.66)
	return Vector3(22.11 if p.x<23.29 else 24.47,0,p.z+.13)

func identify_gear() -> void:
	match stage:
		"arm_cooler":
			# Keep the parked bench fall and jib distinct from the transfer rig.
			label[j.fall]="TransferFall"
		"arm_wrist_rams":
			for node in j.rigs:label[node]="WristSling"
			for node in j.supports:label[node]="RodSupport"
			for node in j.falls:label[node]="WristFall"
			for node in j.hoists:label[node]="WristHoist"
		"arm_joint":
			for node in j.pilots:label[node]="Pilot"
			for node in j.slings:label[node]="AxleSling"
		"arm_rams":
			for node in j.rear_pads:label[node]="RearPad"
			for node in j.straps:label[node]="RamSling"
			for node in j.inserts:label[node]="RodSupport"
			for node in j.reeving.wrap:label[node]="Groove"

func connected(a: Node,b: Node,k: int) -> bool:
	var x:=tag(a).get_slice("__",0)
	var y:=tag(b).get_slice("__",0)
	# A paired check is symmetric, independent of scene allocation order.
	return mates(x,y,k) or mates(y,x,k)

func mates(x: String,y: String,k: int) -> bool:
	match x:
		"TransferJib":return y in ["TransferPost","TransferFall","Trolley"]
		"TransferFall":return y=="Trolley" or y==tag(j.current().mesh).get_slice("__",0)
		"AR-447":return k==100 and y in ["AR-431","AR-445"]
		"AR-255-L","AR-255-R":return y=="AR-256" and k>=94
		"AR-259":return y=="AR-257" and k>=80
		# Packing seats in the barrel and the sling saddle joins its crossbar.
		"AR-305":return y in ["AR-303","AR-304"] and k>=97
		# The rubber loop bears against the tie rods (0.6 mm compression).
		"RamSling":return y=="AR-313"
		"Jib":return y in ["Stock","Hoist","Fall"]
		"Fall":return y in ["Trolley","Hoist","Groove","RamSling","EyeSlings"]
		"WristFall":return y=="WristSling"
		"ReevedFall":return y in ["Groove","RamSling"]
		"BeamSheave":return y in ["ReevedFall","Fall"]
		"AxleArm":return y in ["SwivelSupport","BeamSheave"]
		"Groove":return y in ["Groove","BeamSheave"]
		"WristSling":return y=="RodSupport"
		"AR-515":return y in ["AR-513","AR-514"] and k>=99
	return false

func supported() -> bool:
	if stage=="arm_cooler":
		var r: Dictionary = j.current()
		var centre: Vector3 = r.mesh.to_global(r.box.get_center())
		return j.fall.visible and j.fall.to_global(Vector3.DOWN).distance_to(centre)<.001
	if stage=="arm_rams" and j.lifting():
		var tip: Vector3 = mast.build.rope.to_global(Vector3.DOWN)
		var wheel = j.reeving
		for span in wheel.wrap:
			if not span.visible or tip.distance_to(span.global_position)>.001:return false
			if absf(tip.distance_to(j.SHEAVE)-wheel.RADIUS)>.00001:return false
			if absf((tip-j.SHEAVE).dot(wheel.wheel.global_basis.z))>.00001:return false
			tip = span.to_global(Vector3.DOWN)
		if tip.distance_to(j.return_line.global_position)>.001:return false
		if absf((wheel.entry-j.SHEAVE).dot(mast.build.rope.global_basis.y.normalized()))>.00001:return false
		if absf((wheel.exit-j.SHEAVE).dot(j.return_line.global_basis.y.normalized()))>.00001:return false
		return j.return_line.to_global(Vector3.DOWN).distance_to(j.straps[int(j.step>=j.SPAN)].to_global(j.PICKUP))<.001
	if stage=="arm_wrist_rams":
		var side := int(j.step>=j.SPAN)
		var tip: Vector3 = j.falls[side].to_global(Vector3.DOWN)
		return j.falls[side].visible and tip.distance_to(j.rigs[side].to_global(j.tip(side)))<.001
	return true

func overlap_floor(n: MeshInstance3D) -> bool:
	for v in n.global_transform*n.mesh.get_faces():
		if v.y<0:return true
	return false

# The outer sling turns 60 degrees in four percent of the hoist.
# Check the full thickness of both falls and the loops between whole percentages.
func check_roll(nodes: Array) -> void:
	var rim := nodes.filter(func(n):return tag(n) in ["AR-211","AR-212","AR-213"])
	expect(rim.size()>=9,"ring and all six spokes in the roll check")
	var lines := [mast.build.rope,j.return_line,j.straps[1]]
	for k in 1001:
		j.stroke = k*.001
		j.follow()
		for line in lines:
			var box: AABB = line.global_transform*line.get_aabb()
			for part in rim:
				if box.intersects(part.global_transform*part.get_aabb()) and overlap(line,part):
					expect(false,"%s crosses %s at %d/1000" % [tag(line),part.name,k])
					return
	expect(true,"outer sling and falls clear the rim through 1001 poses")

func sweep(i: int) -> void:
	strokes+=1
	player.position=operator()+game.player_collision.position
	identify_gear()
	move(0)
	if stage=="arm_rams" and not j.lifting():
		var base: AABB = j.block.global_transform*j.block.get_aabb()
		expect(absf(base.position.y-1.33)<.00001,"ram blocks seat on the shelf")
		for support in j.inserts:
			var bounds: AABB = support.global_transform*support.get_aabb()
			expect(absf(bounds.position.y-base.end.y)<.00001,"rod jack seats on its block")
			expect(absf(bounds.end.y-(j.BENCH.y-.033))<.00001,"jack supports the piston rod")
	var nodes := []
	var zone := AABB(Vector3(15,-.1,-9),Vector3(12,8,11))
	for n in game.find_children("*","MeshInstance3D",true,false):
		if n.mesh==null or mast.guide.goal.is_ancestor_of(n) or mast.guide.arrows.is_ancestor_of(n):continue
		if not n.is_visible_in_tree():continue
		if not zone.intersects(n.global_transform*n.get_aabb()):continue
		if n.mesh.get_surface_count()>0 and n.get_aabb().has_volume():nodes.append(n)
	if stage=="arm_rams" and i==53:
		check_roll(nodes)
		move(0)
	var fixed := {}
	var moving := []
	for n in nodes:fixed[n]=n.global_transform
	for k in [1,25,50,75,99]:
		move(k)
		for n in fixed.keys():
			if not n.global_transform.is_equal_approx(fixed[n]):
				moving.append(n)
				fixed.erase(n)
	var parts := {}
	for r in j.rows:
		if not r.has("fixture"):parts[r.mesh]=true
	var boxes := {}
	for n in fixed:boxes[n]=n.global_transform*n.get_aabb()
	var contacts := {}
	var lost := -1

	var candidates := {}
	for a in moving:
		var envelope := AABB(a.global_position,Vector3.ZERO)
		candidates[a]=envelope
	for k in 101:
		move(k)
		for a in moving:
			candidates[a]=candidates[a].merge(a.global_transform*a.get_aabb())
	for a in moving:
		var envelope:AABB=candidates[a]
		candidates[a]=moving.duplicate()
		for b in fixed:
			if envelope.intersects(boxes[b]):candidates[a].append(b)
	for k in 101:
		move(k)
		if not supported() and lost<0:lost=k
		for n in moving:
			boxes[n]=n.global_transform*n.get_aabb()
			if n.visible and boxes[n].position.y<0 and overlap_floor(n):contacts[tag(n)+" vs floor"]=k
		for a in moving:
			if not a.visible:continue
			var box:AABB=boxes[a]
			for b in candidates[a]:
				if a==b or not b.visible or not box.intersects(boxes[b]):continue
				if not fixed.has(b) and (a.get_instance_id()>b.get_instance_id() or parts.has(a) and parts.has(b)):continue
				if connected(a,b,k):continue
				var key=tag(a)+" vs "+tag(b)
				if not contacts.has(key) and overlap(a,b):contacts[key]=k
	expect(lost<0,stage+" "+str(i)+" supported through travel, first break "+str(lost))
	expect(not moving.is_empty() and contacts.is_empty(),stage+" "+str(i)+" first contact by pose "+str(contacts))
