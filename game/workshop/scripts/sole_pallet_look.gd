extends RefCounted
## The sole pallets' look (design/game/rig-redesign/foot.md, "Sole pallets";
## palette B13): one pallet mesh shared by pallets #1 and #2 wherever they are
## drawn, the pallet rest's frame and the right-foot store stand. Visual only,
## bar the collision slabs of the new rails and braces: seats, pad heights,
## twist locks and crane pick points stay where they were.
const Kit = preload("res://scripts/rig_builder.gd")
const FootSources = preload("res://scripts/foot_sources.gd")
## The foot's six grip pads (assets/foot-fa02/sources.json, whose source space
## is the pallet's sole frame): each seats in a black inlay on the pallet's
## top. The layout generator audits the pallet's plate against the same parts.
const PAD_PARTS := ["FA-302__001","FA-302__002","FA-303__001","FA-303__002","FA-304__001","FA-304__002"]

static var _pallet: ArrayMesh

## The pallet in its sole frame, from the leg rig's pallet records (the same
## boxes its collision uses): a chamfered plate round the centre opening, a
## black seat inlay under each sole pad, a rim lining the opening, steel lug
## pins for the foot clamp and four steel lift-lug eyes. One draw call.
static func pallet_mesh(records: Array) -> ArrayMesh:
	if _pallet != null:return _pallet
	var holder := Node3D.new()
	var kit := Kit.new();kit.begin(holder,"pallet")
	var plates: Array = []
	var top := 0.0;var bottom := 0.0;var opening := 0.0
	for record in records:
		var id: String = record.id;var at: Vector3 = record.pose.origin;var size: Vector3 = record.size
		if id.begins_with("Pallet_"):
			kit.box(id,at,size,"moving","",Basis.IDENTITY,.012)
			plates.append(AABB(at-size/2,size))
			top = at.y+size.y/2;bottom = at.y-size.y/2
			if id.begins_with("Pallet_side"):opening = size.z/2
		elif id.begins_with("PalletPin_"):
			kit.tube(id,at-Vector3(size.x/2,0,0),at+Vector3(size.x/2,0,0),size.y/2-.004,"metal","",12)
		elif id.begins_with("PalletLug_"):
			var deck_y: float = at.y+size.y/2-.10
			# A boss on the plate's edge, and an eye above it for the spreader's hook.
			kit.box(id,Vector3(at.x,(at.y-size.y/2+deck_y)/2,at.z),Vector3(size.x,deck_y-(at.y-size.y/2),size.z),"moving","",Basis.IDENTITY,.008)
			for dz in [-1,1]:kit.block(id+"_eye",Vector3(at.x,deck_y+.05,at.z+dz*.0475),Vector3(.03,.10,.025),"metal",id)
			kit.block(id+"_eye",Vector3(at.x,deck_y+.085,at.z),Vector3(.03,.03,.07),"metal",id)
	var sources: Dictionary = FootSources.data().sources
	for uid in PAD_PARTS:
		var bounds: Array = sources[uid].bounds.source
		var lo := AssemblyRuntime.vec(bounds[0]);var hi := AssemblyRuntime.vec(bounds[1])
		var want := AABB(Vector3(lo.x,top-.010,lo.z),Vector3(hi.x-lo.x,.0115,hi.z-lo.z))
		for plate: AABB in plates:
			var cut := want.intersection(AABB(Vector3(plate.position.x,want.position.y,plate.position.z),Vector3(plate.size.x,want.size.y,plate.size.z)))
			if cut.size.x > .01 and cut.size.z > .01:kit.block("seat_inlay",cut.get_center(),cut.size,"pad","")
	if opening > 0:
		var t := .012;var lo := bottom-.02;var hi := top-.003
		for side in [-1,1]:
			kit.block_span("opening_rim",Vector3(side*(opening-t),lo,-opening),Vector3(side*opening,hi,opening),"moving","")
			kit.block_span("opening_rim",Vector3(-opening+t,lo,side*(opening-t)),Vector3(opening-t,hi,side*opening),"moving","")
	kit.finish()
	var drawn: MeshInstance3D = holder.get_child(0)
	_pallet = drawn.mesh
	holder.free()
	return _pallet

## Draw the pallet look in place of the plain boxes `visuals` (kept as the
## pallet's pose and visibility, with no mesh of their own): it rides
## `anchor`, a unit box scaled to `record`'s size at its place in the sole frame.
static func dress_scaled(visuals: Array, anchor: MeshInstance3D, record: Dictionary, records: Array) -> MeshInstance3D:
	for visual: MeshInstance3D in visuals:visual.mesh = null
	var look := _instance(records)
	var size: Vector3 = record.size;var at: Vector3 = record.pose.origin
	anchor.add_child(look)
	look.transform = Transform3D(Basis.from_scale(Vector3.ONE/size),-at/size)
	return look

## The same for a body whose origin is the sole frame (pallet #1's model).
static func dress_body(body: Node3D, records: Array) -> MeshInstance3D:
	for mesh: MeshInstance3D in body.find_children("*","MeshInstance3D",true,false):mesh.visible = false
	var look := _instance(records)
	body.add_child(look)
	return look

static func _instance(records: Array) -> MeshInstance3D:
	var look := MeshInstance3D.new();look.name = "SolePalletLook"
	look.mesh = pallet_mesh(records)
	return look

## The pallet rest: two rails on four short legs with base plates, each leg
## capped by an end plate with gussets, the rails tied across through end
## plates, a black locator pad at each of `pads` (the old cubes' specs: same
## places, same top). The rails reach from the first to the last of `reach` along
## z; the first end is bolted to the right foot's stand. Returns the rails'
## collision bodies.
static func rest(parent: Node3D, pads: Array, reach: Array) -> Array:
	var node := Node3D.new();node.name = "PalletRest";parent.add_child(node)
	var kit := Kit.new();kit.begin(node,"rest")
	var columns: Dictionary = {}
	for pad in pads:
		var at := AssemblyRuntime.vec(pad.position);var size := AssemblyRuntime.vec(pad.size)
		var key: float = at.x
		if not columns.has(key):columns[key] = []
		columns[key].append([at,size])
	var bodies: Array = []
	var xs: Array = columns.keys();xs.sort()
	var z_lo := INF;var z_hi := -INF
	for x: float in xs:
		var column: Array = columns[x]
		column.sort_custom(func(a,b):return a[0].z < b[0].z)
		var top: float = column[0][0].y+column[0][1].y/2
		var z0: float = reach[0]+.012;var z1: float = reach[1]
		z_lo = minf(z_lo,column[0][0].z);z_hi = maxf(z_hi,column[-1][0].z)
		var rail := "rest_rail_%d"%xs.find(x)
		kit.span(rail,Vector3(x-.05,top-.195,z0),Vector3(x+.05,top-.045,z1),"frame",rail+"_leg0_cap")
		kit.block_span(rail+"_end",Vector3(x-.06,top-.215,z0-.012),Vector3(x+.06,top-.025,z0),"frame",rail)
		for y: float in [top-.205,top-.035]:kit.bolt(Vector3(x,y,z0),Vector3.BACK,1.0)
		bodies.append(Kit.slab(parent,"PalletRestRail",Vector3(x,top-.12,(z0+z1)/2),Vector3(.10,.15,z1-z0)))
		for k in column.size():
			var at: Vector3 = column[k][0]
			var base: String = kit.base_plate("%s_base%d"%[rail,k],Vector3(at.x,0,at.z),.22)
			var leg := "%s_leg%d"%[rail,k];var cap: float = top-.207
			kit.span(leg,Vector3(at.x-.05,.04,at.z-.05),Vector3(at.x+.05,cap,at.z+.05),"frame",base)
			kit.block_span(leg+"_cap",Vector3(at.x-.07,cap,at.z-.11),Vector3(at.x+.07,top-.195,at.z+.11),"frame",leg)
			for end in [-1,1]:kit.gusset("rest_gusset",Vector3(at.x,cap,at.z+end*.05),Vector3(0,0,end),Vector3.DOWN,.05,.04,.012,"frame",leg)
			var saddle := "%s_saddle%d"%[rail,k]
			kit.block_span(saddle,Vector3(at.x-.15,top-.05,at.z-.15),Vector3(at.x+.15,top-.038,at.z+.15),"frame",rail)
			kit.box("rest_pad",Vector3(at.x,top-.019,at.z),Vector3(.28,.038,.28),"pad",saddle,Basis.IDENTITY,.006)
	if xs.size() == 2:
		var top: float = columns[xs[0]][0][0].y+columns[xs[0]][0][1].y/2
		for f in [.22,.78]:
			var z := lerpf(z_lo,z_hi,f)
			var a: float = float(xs[0])+.05;var b: float = float(xs[1])-.05
			for k in 2:
				var face: float = a if k == 0 else b;var into := 1.0 if k == 0 else -1.0
				kit.block_span("rest_tie_plate%d"%k,Vector3(face,top-.185,z-.05),Vector3(face+into*.012,top-.075,z+.05),"frame","rest_rail_%d"%k)
			kit.span("rest_tie",Vector3(a+.012,top-.17,z-.03),Vector3(b-.012,top-.09,z+.03),"frame","rest_tie_plate0")
	kit.finish()
	return bodies

## The right-foot store stand: the old masts on base plates with cap plates
## and black pads (they touch the pallet), X-braced along both long sides on
## gusset tabs and tied across the ends through end plates. Returns the
## braces' collision bodies.
static func store(parent: Node3D, masts: Array, pads: Array) -> Array:
	var node := Node3D.new();node.name = "RightFootStoreStand";parent.add_child(node)
	var kit := Kit.new();kit.begin(node,"store")
	var columns: Dictionary = {}
	for k in masts.size():
		var at := AssemblyRuntime.vec(masts[k].position);var size := AssemblyRuntime.vec(masts[k].size)
		var id := "store_mast_%d"%k
		var base: String = kit.base_plate("store_base_%d"%k,Vector3(at.x,0,at.z),.26)
		kit.box(id,Vector3(at.x,(.04+at.y+size.y/2-.02)/2,at.z),Vector3(size.x,at.y+size.y/2-.06,size.z),"frame",base,Basis.IDENTITY,.008)
		kit.block_span("store_cap_%d"%k,Vector3(at.x-.15,at.y+size.y/2-.02,at.z-.15),Vector3(at.x+.15,at.y+size.y/2,at.z+.15),"frame",id)
		if not columns.has(at.x):columns[at.x] = []
		columns[at.x].append([at,size,id])
	for k in pads.size():
		var at := AssemblyRuntime.vec(pads[k].position);var size := AssemblyRuntime.vec(pads[k].size)
		var cap := ""
		for m in masts.size():
			var mast := AssemblyRuntime.vec(masts[m].position)
			if Vector2(mast.x-at.x,mast.z-at.z).length() < .01:cap = "store_cap_%d"%m
		kit.box("store_pad",at,size,"pad",cap,Basis.IDENTITY,.006)
	var bodies: Array = []
	var xs: Array = columns.keys();xs.sort()
	var mid_x := 0.0
	for x: float in xs:mid_x += x/xs.size()
	for x: float in xs:
		var column: Array = columns[x]
		column.sort_custom(func(a,b):return a[0].z < b[0].z)
		var a: Vector3 = column[0][0];var b: Vector3 = column[-1][0]
		var out := signf(x-mid_x)
		var face: float = x+out*float(column[0][1].x)/2
		var lo := .14;var hi: float = a.y+float(column[0][1].y)/2-.10
		var run := b.z-a.z
		var length := Vector2(run,hi-lo).length();var slope := atan2(hi-lo,run)
		var mid := Vector3(face,(lo+hi)/2,(a.z+b.z)/2)
		var tag := "%d"%xs.find(x)
		# A gusset tab on the mast's face under each brace end.
		for end in 2:
			var mast: Array = column[0] if end == 0 else column[-1]
			var toward := 1.0 if end == 0 else -1.0
			for y: float in [lo,hi]:kit.block("store_brace_tab",Vector3(face+out*.003,y,float(mast[0].z)+toward*.04),Vector3(.006,.14,.16),"frame",str(mast[2]))
		kit.box("store_brace_a"+tag,mid+Vector3(out*.004,0,0),Vector3(.008,.05,length),"frame",str(column[0][2]),Basis(Vector3.RIGHT,-slope),.002)
		kit.box("store_brace_b"+tag,mid+Vector3(out*.012,0,0),Vector3(.008,.05,length),"frame","store_brace_a"+tag,Basis(Vector3.RIGHT,slope),.002)
		kit.block("store_brace_bolt",mid+Vector3(out*.019,0,0),Vector3(.006,.03,.03),"metal","store_brace_b"+tag)
		bodies.append(Kit.slab(parent,"StoreStandBrace",Vector3(face+out*.008,(lo+hi)/2,(a.z+b.z)/2),Vector3(.03,hi-lo,run-float(column[0][1].z))))
	if xs.size() == 2:
		for k in columns[xs[0]].size():
			var a: Vector3 = columns[xs[0]][k][0];var size: Vector3 = columns[xs[0]][k][1]
			var y: float = a.y+size.y/2-.14
			var west: float = float(xs[0])+size.x/2;var east: float = float(xs[1])-size.x/2
			for end in 2:
				var face: float = west if end == 0 else east;var into := 1.0 if end == 0 else -1.0
				kit.block_span("store_tie_plate%d_%d"%[k,end],Vector3(face,y-.06,a.z-.05),Vector3(face+into*.012,y+.06,a.z+.05),"frame",str(columns[xs[end]][k][2]))
			kit.span("store_tie",Vector3(west+.012,y-.04,a.z-.03),Vector3(east-.012,y+.04,a.z+.03),"frame","store_tie_plate%d_0"%k)
	kit.finish()
	return bodies
