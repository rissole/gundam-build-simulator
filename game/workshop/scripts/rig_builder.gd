extends "res://scripts/platform_kit.gd"
## Builds a rig's drawn structure (game/workshop/README.md, "Rig look"): the
## platform kit with each group merged into ONE draw call (rig redesign
## language B9: one mesh per group that moves as one). Pieces are painted by
## role (platform_kit.gd ROLES) into their vertex colours, and the group draws
## with the one rig material (rig_kit.gd). Rig kit models fold into a group with
## fitting(), or move on their own with moving_part(). Every piece is recorded
## as PlatformKit records it, so rig_support_chain_test walks every chain.
const RigKit = preload("res://scripts/rig_kit.gd")
const SURFACE := "rig"

## `mesh`'s first surface painted for `role`: its vertex colours shade the
## role's paint, alpha marks the finish. Chamfer faces keep their paint chips,
## except on steel and rubber.
static func painted(mesh: Mesh, role: String) -> ArrayMesh:
	var arrays: Array = mesh.surface_get_arrays(0)
	var paint := RigKit.color(role)
	var bare: bool = ROLES[role][1] >= 3
	var colors: PackedColorArray = arrays[Mesh.ARRAY_COLOR]
	for i in colors.size():
		var shade := colors[i]
		var tint := paint
		if shade.r < 1:
			# The gantry finish shades recesses in linear light.
			tint = paint.srgb_to_linear()*shade.r;tint = tint.linear_to_srgb()
		tint.a = paint.a if bare or shade.a < .5 else 1.0
		colors[i] = tint
	arrays[Mesh.ARRAY_COLOR] = colors
	var out := ArrayMesh.new();out.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,arrays)
	out.surface_set_material(0,RigKit.material())
	return out

func _add(role: String, mesh: Mesh, xf: Transform3D) -> void:_fold(painted(mesh,role),xf)

func _fold(mesh: Mesh, xf: Transform3D) -> void:
	if not _surfaces.has(SURFACE):
		var surface := SurfaceTool.new();surface.begin(Mesh.PRIMITIVE_TRIANGLES);_surfaces[SURFACE] = surface
	_surfaces[SURFACE].append_from(mesh,0,xf)

## Repeated fittings can instance just the finished mesh.
func baked_mesh() -> ArrayMesh:
	var mesh: ArrayMesh = _surfaces[SURFACE].commit()
	mesh.surface_set_material(0,RigKit.material())
	return mesh

## One MeshInstance3D for the whole group.
func _draw() -> void:
	if not _surfaces.has(SURFACE):return
	var mesh := MeshInstance3D.new();mesh.name = "Rig_"+_group_name
	mesh.mesh = baked_mesh()
	mesh.set_meta("platform_kit_mesh",true)
	group.add_child(mesh)

# Pieces ---------------------------------------------------------------------
## A plain twelve-triangle box for small or hidden pieces (bolts, pads, links).
func block(id: String, center: Vector3, size: Vector3, role: String, carried_by: String, basis: Basis = Basis.IDENTITY) -> void:
	var xf := Transform3D(basis,center)
	_add(role,plain_box(size),xf)
	_piece(id,xf,size,carried_by,role)

func block_span(id: String, lo: Vector3, hi: Vector3, role: String, carried_by: String) -> void:
	block(id,(lo+hi)/2,(hi-lo).abs(),role,carried_by)

static func plain_box(size: Vector3) -> ArrayMesh:
	var key := "plain/"+str(size.snapped(Vector3.ONE*.0005))
	if _meshes.has(key):return _meshes[key]
	var surface := SurfaceTool.new();surface.begin(Mesh.PRIMITIVE_TRIANGLES)
	var h := size/2
	for axis in 3:
		var u := (axis+1)%3;var v := (axis+2)%3
		for side in [-1.0,1.0]:
			var normal := Vector3.ZERO;normal[axis] = side
			var corners: Array = []
			for pair in [[-1,-1],[1,-1],[1,1],[-1,1]]:
				var p := Vector3.ZERO;p[axis] = side*h[axis];p[u] = pair[0]*h[u];p[v] = pair[1]*h[v]
				corners.append(p)
			for tri in [[corners[0],corners[1],corners[2]],[corners[0],corners[2],corners[3]]]:_tri(surface,tri,normal,Vector2(h[u],h[v]))
	surface.index();surface.generate_tangents()
	_meshes[key] = surface.commit()
	return _meshes[key]

## A hex bolt head standing on a face at `at`, its axis along `normal`:
## machined steel, or painted over with the member it holds (`role`). Not a
## piece of its own: no chain or clearance reads it.
func bolt(at: Vector3, normal: Vector3, scale: float = 1.0, role: String = "metal") -> void:
	var y := normal.normalized()
	var x := (Vector3.UP.cross(y) if absf(y.y) < .99 else Vector3.RIGHT).normalized()
	if not _meshes.has("bolt"):_meshes.bolt = _tube_mesh(.012,.013,6)
	_add(role,_meshes.bolt,Transform3D(Basis(x,y,x.cross(y).normalized())*Basis.from_scale(Vector3.ONE*scale),at+y*.006*scale))

## A triangular gusset plate `thick` wide (language B3 rule 4): its right
## angle at `corner`, one leg `a` long toward `along`, the other `b` long
## toward `up` (unit vectors, square to each other).
func gusset(id: String, corner: Vector3, along: Vector3, up: Vector3, a: float, b: float, thick: float, role: String, carried_by: String) -> void:
	var key := "gusset/%.3f/%.3f/%.3f"%[a,b,thick]
	if not _meshes.has(key):
		var surface := SurfaceTool.new();surface.begin(Mesh.PRIMITIVE_TRIANGLES)
		var h := thick/2
		var outline: Array = [Vector2(0,0),Vector2(a,0),Vector2(0,b)]
		for side in [-1.0,1.0]:_tri(surface,[Vector3(0,0,side*h),Vector3(a,0,side*h),Vector3(0,b,side*h)],Vector3(0,0,side))
		for k in 3:
			var p: Vector2 = outline[k];var q: Vector2 = outline[(k+1)%3]
			var edge := q-p;var n := Vector3(edge.y,-edge.x,0).normalized()
			if n.dot(Vector3((p.x+q.x)/2-a/3,(p.y+q.y)/2-b/3,0)) < 0:n = -n
			_tri(surface,[Vector3(p.x,p.y,-h),Vector3(q.x,q.y,-h),Vector3(q.x,q.y,h)],n)
			_tri(surface,[Vector3(p.x,p.y,-h),Vector3(q.x,q.y,h),Vector3(p.x,p.y,h)],n)
		surface.index();surface.generate_tangents()
		_meshes[key] = surface.commit()
	var xf := Transform3D(Basis(along,up,along.cross(up)),corner)
	_add(role,_meshes[key],xf)
	_piece(id,xf*Transform3D(Basis.IDENTITY,Vector3(a/2,b/2,0)),Vector3(a,b,thick),carried_by,role)
	_pieces[-1]["outline"] = {"xf":xf,"points":PackedVector2Array([Vector2.ZERO,Vector2(a,0),Vector2(0,b)]),"width":thick}

## A hazard-striped flat patch (language B2: pinch faces and floor bands
## only): diagonal yellow and black stripes, each `pitch` long on the patch's
## edge, drawn as coplanar quads. `u` and `v` are the patch's half-extent
## vectors; it faces u × v, and the stripes lean from +v toward +u.
func stripes(id: String, center: Vector3, u: Vector3, v: Vector3, pitch: float, carried_by: String, paint: String = "moving") -> void:
	var lu := u.length();var lv := v.length()
	var ux := u/lu;var vx := v/lv;var normal := ux.cross(vx)
	var tools: Array = []
	for t in 2:
		var surface := SurfaceTool.new();surface.begin(Mesh.PRIMITIVE_TRIANGLES);tools.append(surface)
	var s := -lu-2*lv;var k := 0
	while s < lu:
		var poly := _clip([Vector2(s,-lv),Vector2(s+pitch,-lv),Vector2(s+pitch+2*lv,lv),Vector2(s+2*lv,lv)],-lu,lu)
		for i in range(1,poly.size()-1):
			var points: Array = []
			for p: Vector2 in [poly[0],poly[i],poly[i+1]]:points.append(center+ux*p.x+vx*p.y)
			_tri(tools[k%2],points,normal)
		s += pitch;k += 1
	for i in 2:
		tools[i].index();tools[i].generate_tangents()
		_add(paint if i==0 else "stripe",tools[i].commit(),Transform3D.IDENTITY)
	_piece(id,Transform3D(Basis(ux,vx,normal),center),Vector3(lu*2,lv*2,.001),carried_by,paint)

## `poly` cut to lo <= x <= hi.
static func _clip(poly: Array, lo: float, hi: float) -> Array:
	for bound in [[lo,1.0],[hi,-1.0]]:
		var out: Array = []
		for i in poly.size():
			var a: Vector2 = poly[i];var b: Vector2 = poly[(i+1)%poly.size()]
			var ina: bool = (a.x-bound[0])*bound[1] >= 0;var inb: bool = (b.x-bound[0])*bound[1] >= 0
			if ina:out.append(a)
			if ina != inb:out.append(a.lerp(b,(bound[0]-a.x)/(b.x-a.x)))
		poly = out
		if poly.is_empty():break
	return poly

## A lead screw along z about its own axis: a core with one raised thread of
## `lead` metres per turn, so it reads as turning.
static func screw_mesh(length: float, radius: float, lead: float, per_turn := 8) -> ArrayMesh:
	var surface := SurfaceTool.new();surface.begin(Mesh.PRIMITIVE_TRIANGLES)
	surface.append_from(_tube_mesh(length,radius,maxi(10,per_turn)),0,Transform3D(Basis(Vector3.RIGHT,PI/2),Vector3.ZERO))
	# The core comes indexed; loose thread triangles after it would be dropped.
	surface.deindex()
	var crest := radius*1.25;var half := lead*.2
	var steps := int((length-2*half)/(lead/per_turn))
	for k in steps:
		var a0 := TAU*k/per_turn;var a1 := TAU*(k+1)/per_turn
		var za := -length/2+half+lead*k/per_turn;var zb := za+lead/per_turn
		var d0 := Vector3(cos(a0),sin(a0),0);var d1 := Vector3(cos(a1),sin(a1),0)
		var out := (d0+d1).normalized()
		var quads: Array = [
			[[d0*crest+Vector3(0,0,za-half),d1*crest+Vector3(0,0,zb-half),d1*crest+Vector3(0,0,zb+half),d0*crest+Vector3(0,0,za+half)],out],
			[[d0*radius+Vector3(0,0,za-half),d1*radius+Vector3(0,0,zb-half),d1*crest+Vector3(0,0,zb-half),d0*crest+Vector3(0,0,za-half)],Vector3(0,0,-1)],
			[[d0*radius+Vector3(0,0,za+half),d1*radius+Vector3(0,0,zb+half),d1*crest+Vector3(0,0,zb+half),d0*crest+Vector3(0,0,za+half)],Vector3(0,0,1)]]
		for quad: Array in quads:
			var q: Array = quad[0]
			_tri(surface,[q[0],q[1],q[2]],quad[1]);_tri(surface,[q[0],q[2],q[3]],quad[1])
	surface.index();surface.generate_tangents()
	return surface.commit()

## A coil spring along -z from the origin, `length` long as drawn: `turns`
## working coils of round bar (`wire`: its radius) at `radius`, and a closed
## turn at each end to stand on its seats. Scale it along z to squeeze or
## stretch it between them.
static func coil_mesh(length: float, radius: float, wire: float, turns: float, around := 12, sides := 6) -> ArrayMesh:
	var surface := SurfaceTool.new();surface.begin(Mesh.PRIMITIVE_TRIANGLES)
	var total := turns+2.0;var closed := 2*wire
	var steps := int(total*around)
	var rings: Array = []
	for k in steps+1:
		var t := float(k)/around
		var along: float = closed*t if t < 1 else (length-closed*(total-t) if t > total-1 else closed+(length-2*closed)*(t-1)/turns)
		var out := Vector3(cos(TAU*t),sin(TAU*t),0)
		var ring: Array = []
		for j in sides:
			var n := out*cos(TAU*j/sides)+Vector3.BACK*sin(TAU*j/sides)
			ring.append([out*radius+Vector3(0,0,-along)+n*wire,n])
		rings.append(ring)
	var half := Vector2(wire*PI/sides,TAU*radius/around/2)
	for k in steps:
		for j in sides:
			var quad: Array = [rings[k][j],rings[k+1][j],rings[k+1][(j+1)%sides],rings[k][(j+1)%sides]]
			for tri: Array in [[quad[0],quad[1],quad[2]],[quad[0],quad[2],quad[3]]]:
				var face: Vector3 = (tri[1][0]-tri[0][0]).cross(tri[2][0]-tri[0][0])
				if face.dot(tri[0][1]+tri[1][1]+tri[2][1]) > 0:tri.reverse()
				for v: Array in tri:
					surface.set_normal(v[1]);surface.set_color(Color(1,1,1,1))
					surface.set_uv(Vector2(0,0));surface.set_uv2(half)
					surface.add_vertex(v[0])
	# The bar's cut ends.
	for end: Array in [[rings[0],-1.0],[rings[steps],1.0]]:
		var ring: Array = end[0]
		var centre := Vector3.ZERO
		for v: Array in ring:centre += v[0]/sides
		# The bar runs round the coil's axis: its end faces along the turn.
		var facing: Vector3 = Vector3(-centre.y,centre.x,0).normalized()*float(end[1])
		for j in sides:
			var tri: Array = [centre,ring[j][0],ring[(j+1)%sides][0]]
			if (tri[1]-tri[0]).cross(tri[2]-tri[0]).dot(facing) > 0:tri.reverse()
			for p: Vector3 in tri:
				surface.set_normal(facing);surface.set_color(Color(1,1,1,0))
				surface.set_uv(Vector2(0,0));surface.set_uv2(Vector2(wire,wire))
				surface.add_vertex(p)
	surface.index();surface.generate_tangents()
	return surface.commit()

## The turn of a screw_mesh() standing upright in a nut at height `y`: a
## right-hand thread, whose crests climb with the nut.
static func screw_turn(y: float, lead: float) -> Basis:
	return Basis(Vector3.UP,-TAU*y/lead)*Basis(Vector3.RIGHT,-PI/2)

# Rig kit models --------------------------------------------------------------
## Fold a rig kit model into the group at `xf` (its mount frame) as one piece:
## the mesh nodes `nodes` (all of them when empty), less the kit materials in
## `skip`. A node that moves on its own goes to moving_part() instead.
func fitting(id: String, model: String, xf: Transform3D, carried_by: String, nodes: Array = [], skip: Array = []) -> void:
	var names: Array = RigKit.parts(model) if nodes.is_empty() else nodes
	var mesh := RigKit.mesh(model,names,skip)
	var local := xf*RigKit.at(model,names[0])
	_fold(mesh,local)
	var bounds := mesh.get_aabb()
	_piece(id,local*Transform3D(Basis.IDENTITY,bounds.get_center()),bounds.size,carried_by,"frame")

## One rig kit node as its own mesh under `parent`, for the caller to move (a
## cylinder's barrel and rod): one draw call and one piece each.
static func moving_part(parent: Node3D, model: String, node: String, id: String, carried_by: String) -> MeshInstance3D:
	var part := RigKit.add(parent,model,node)
	part.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON
	part.set_meta("platform_kit_mesh",true)
	var bounds: AABB = part.mesh.get_aabb()
	part.set_meta("platform_kit_pieces",[{"id":id,"xf":Transform3D(Basis.IDENTITY,bounds.get_center()),"size":bounds.size,"carried_by":carried_by,"role":"frame"}])
	return part
