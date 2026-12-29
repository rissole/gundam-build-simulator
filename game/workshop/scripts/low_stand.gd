extends "res://scripts/rig_builder.gd"
## EmptyStands lowers a store as a unit, including its attached floor ties.
## Keep the passages open between the separately solid legs.
## Model dimensions and datums are from models/workshop/workshop.py.
static var profiles := {}

static func matches(id: String) -> bool:
	return ("_pauldron_store_" in id or (id.begins_with("head_") and "_store_" in id)) \
		and ("_post" in id or "_saddle" in id)

static func member(id: String, size: Vector3) -> ArrayMesh:
	var post := "_post" in id
	var flat := id.begins_with("head_baseplate_")
	var key := [size,post,flat]
	if profiles.has(key):return profiles[key]
	var b = new()
	if post:b._leg(size)
	else:b._seat(size,flat)
	var full: ArrayMesh=b.baked_mesh()
	b=new()
	if post:b._plain_leg(size)
	else:b._plain_seat(size,flat)
	full.set_meta("far_profile",b.baked_mesh())
	full.set_meta("detail_range",12.0)
	profiles[key]=full
	return full

func _part(id: String, at: Vector3, scale: Vector3) -> void:
	_fold(RigKit.mesh(id,RigKit.parts(id)),Transform3D(Basis.from_scale(scale),at))

func _leg(size: Vector3) -> void:
	var base := Vector3.DOWN*size.y/2
	_part("stand_foot",base,Vector3(size.x/.32,.7,size.z/.32))
	_part("stand_post",base+Vector3.UP*.028,Vector3(size.x/.32,size.y-.028,size.z/.32))
	_knees(size)

func _knees(size: Vector3) -> void:
	# Triangular knees under the saddle. Stock is level on all seven
	# stands, so each spherical pad is seated at zero inclination.
	for s in [-1,1]:
		gusset("knee",Vector3(s*size.x*.1875,size.y/2,0),Vector3.RIGHT*s,Vector3.DOWN,
			.30*size.x,.085,.012,"frame","post")
		gusset("knee",Vector3(0,size.y/2,s*size.z*.1875),Vector3.BACK*s,Vector3.DOWN,
			.30*size.z,.085,.012,"frame","post")

func _seat(size: Vector3, flat: bool) -> void:
	if flat:
		_part("stand_head",Vector3.UP*size.y/2,Vector3(size.x/.24,size.y/.070,size.z/.24))
	else:
		var scale := Vector3(size.x/.210,size.y/.11,size.z/.210)
		_part("stand_cup",Vector3.UP*size.y/2,scale)
		_part("stand_tilt",Vector3.UP*(size.y/2-.050*scale.y),scale)

func _plain_leg(size: Vector3) -> void:
	var base := Vector3.DOWN*size.y/2
	block("sole",base+Vector3.UP*.014,Vector3(size.x,.028,size.z),"foundation","floor")
	block("shaft",Vector3.UP*.014,Vector3(.375*size.x,size.y-.028,.375*size.z),"frame","sole")
	block("sock",base+Vector3.UP*.065,Vector3(.444*size.x,.074,.444*size.z),"frame","sole")
	_knees(size)
	for side in [-1,1]:
		gusset("web",base+Vector3(side*.222*size.x,.028,0),Vector3.RIGHT*side,Vector3.UP,
			.22*size.x,.074,.006,"frame","sole")
		gusset("web",base+Vector3(0,.028,side*.222*size.z),Vector3.BACK*side,Vector3.UP,
			.22*size.z,.074,.006,"frame","sole")

func _plain_seat(size: Vector3, flat: bool) -> void:
	# Preserve the profile from holders.py in millimetres, including the
	# bright ball visible between the socket and its padded pan.
	var scale := size/(Vector3(240,70,240) if flat else Vector3(210,110,210))
	var layers := [[69,15,"frame"],[90,13,"frame"],[120,27,"frame"],[110,15,"pad"]] if flat else [
		[66,18,"frame"],[53,29.5,"frame"],[32,27,"metal"],[68,10.5,"frame"],[105,14,"frame"],[97,11,"pad"]]
	var y := -size.y/2
	for layer in layers:
		var extent := scale*Vector3(2*layer[0],layer[1],2*layer[0])
		block("seat",Vector3.UP*(y+extent.y/2),extent,layer[2],"post")
		y+=extent.y

## A recessed steel skid joins each set of feet. Only 4 mm proud of the
## floor, it leaves the space between posts open to the player and loads.
## Size it from the post spacing. Position changes move it with its store.
static func join_feet(pieces: Dictionary) -> void:
	var groups := {}
	for id: String in pieces:
		if not matches(id) or not "_post" in id:continue
		var group := id.get_slice("_store_",0)
		groups.get_or_add(group,[]).append(pieces[id].visual)
	for posts: Array in groups.values():
		var first: MeshInstance3D=posts[0]
		var ties := []
		for a: MeshInstance3D in posts:
			for b: MeshInstance3D in posts:
				var span := b.position-a.position
				if not ((is_zero_approx(span.x) and span.z>0) or (is_zero_approx(span.z) and span.x>0)):continue
				var length := span.length()+.004-a.mesh.get_aabb().size.dot(span.normalized())
				var width := minf(a.mesh.get_aabb().size.x*.8,.12)
				var size := Vector3(length,.004,width) if span.x>0 else Vector3(width,.004,length)
				var mid := a.position-first.position+span/2
				mid.y=.002-first.mesh.get_aabb().size.y/2
				ties.append([mid.snapped(Vector3.ONE*.0001),size.snapped(Vector3.ONE*.0001)])
		if ties.is_empty():continue
		if not profiles.has(ties):
			var builder = new()
			for tie in ties:
				builder.block("skid",tie[0],tie[1],"foundation","floor")
			profiles[ties]=builder.baked_mesh()
		var frame := MeshInstance3D.new()
		frame.name="WeldedSkid"
		frame.mesh=profiles[ties]
		first.add_child(frame)

## LG-200 stays in its crane pose. The two tips slope outwards at different
## angles. Seat each on rubber, with open cheeks beside the tip's narrow
## section. Local origin is the centre of the original solid post.
static func thigh_saddle(height: float, outward: float, spacing: float) -> ArrayMesh:
	var b = new()
	var rail := .12-height/2
	var seat := height/2
	# Two halves of the channel meet midway along the existing floor tie.
	var run := spacing/2-.099
	var center := -outward*(.099+run/2)
	b.box("sill",Vector3(center,rail+.010,0),Vector3(run,.020,.116),"foundation","host")
	b.box("channel",Vector3(center,rail+.035,0),Vector3(run,.030,.072),"frame","sill")
	b.box("cap",Vector3(center,rail+.056,0),Vector3(run,.012,.116),"frame","channel")
	b.box("foot",Vector3(0,rail+.01,0),Vector3(.198,.020,.214),"foundation","host")
	for x in [-.043,.043]:
		for z in [-.042,.042]:
			b.bolt(Vector3(x,rail+.020,z),Vector3.UP)
	b.box("web",Vector3(0,rail+.036,0),Vector3(.056,.032,.166),"frame","foot")
	b.box("pan",Vector3(0,seat-.021,0),Vector3(.190,.021,.176),"rail","web")
	b.box("lining",Vector3(0,seat-.0055,0),Vector3(.060,.011,.152),"pad","pan")
	for side in [-1.0,1.0]:
		var direction: float = side*outward
		var edge := .052 if side > 0 else .038
		var jaw := Transform3D(Basis(Vector3.UP,acos(direction)),Vector3(0,seat,.017))
		var tag := "jaw_"+str(side)
		b.prism(tag,PackedVector2Array([Vector2(edge,-.011),Vector2(.095,-.011),
			Vector2(.095,.042),Vector2(.081,.061),Vector2(edge+.012,.061)]),jaw,.080,"rail","pan")
		b.prism(tag+"_pad",PackedVector2Array([Vector2(edge-.008,-.011),Vector2(edge,-.011),
			Vector2(edge+.012,.061),Vector2(edge+.004,.061)]),jaw,.080,"pad",tag)
		b.gusset(tag+"_rib",Vector3(.079*direction,seat-.011,.057),Vector3.BACK,Vector3.UP,.029,.050,.013,"rail",tag)
	return b.baked_mesh()
