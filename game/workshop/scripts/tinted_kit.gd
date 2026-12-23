extends "res://scripts/platform_kit.gd"
## The platform kit with each group merged into ONE draw call (rig redesign
## language B9: one mesh per moving group). A piece's paint goes into its
## vertex colours and the whole group draws with rig_finish.gdshader, so a
## group of slate, yellow, black and steel pieces costs one call, not one per
## finish. Pieces are recorded exactly as PlatformKit records them (meta
## "platform_kit_pieces"), so rig_support_chain_test walks every chain.
## Also bakes the rig kit's GLB fittings (models/rig-kit) into a group.
const RIG_FINISH = preload("res://scripts/rig_finish.gdshader")
## Palette B13 by role. `pad` is the kit's rubber black, `chrome` a ground rod,
## `stripe` the black of a hazard stripe.
const TINTS := {"frame":"58666b","foundation":"39464b","deck":"465359","rail":"bb893b","moving":"f6ad22",
	"metal":"b3b9bf","grip":"31363e","pad":"1c2025","chrome":"d5d9dc","stripe":"222526"}
## Roles drawn as machined steel (metallic).
const STEEL := ["metal","chrome"]
## Vertex alpha marks the finish for rig_finish.gdshader: plain paint 0,
## matte rubber, machined steel, anti-slip deck plate, chamfer faces 1.
const RUBBER := .2
const MACHINED := .4
const TREAD := .6
## Chamfers of the roles PlatformKit does not know.
const BEVELS := {"pad":.004,"chrome":.001,"stripe":.001}
## Rig kit GLB material names to roles (models/rig-kit/NOTES.md).
const GLB_ROLES := {"slate":"frame","deep_slate":"foundation","deck":"deck","yellow":"moving","ochre":"rail",
	"steel":"metal","steel_thread":"metal","graphite":"grip","rubber":"pad","bronze":"rail"}
const SURFACE := "rig"

static var _shared: ShaderMaterial
static var _tinted: Dictionary = {}
static var _plain: Dictionary = {}

## The one material every merged rig group draws with.
static func rig_material() -> ShaderMaterial:
	if _shared != null:return _shared
	var maps: Dictionary = Surfaces.maps()
	_shared = ShaderMaterial.new();_shared.shader = RIG_FINISH
	_shared.set_shader_parameter("grain_map",maps.paint)
	_shared.set_shader_parameter("rough_map",maps.roughness)
	_shared.set_shader_parameter("normal_map",maps.normal)
	return _shared

## `mesh`'s surface painted for `role`: its vertex colours times the role's
## paint, alpha marking the finish (pads are rubber, deck plates carry the
## tread on their flat faces). `keep` caches shared meshes.
static func tinted(mesh: Mesh, index: int, role: String, keep: bool = true) -> ArrayMesh:
	var key := [mesh.get_instance_id(),index,role]
	if keep and _tinted.has(key):return _tinted[key][0]
	var arrays: Array = mesh.surface_get_arrays(index)
	var count: int = arrays[Mesh.ARRAY_VERTEX].size()
	var source: Variant = arrays[Mesh.ARRAY_COLOR]
	var tint := Color(TINTS[role])
	var colors := PackedColorArray();colors.resize(count)
	for i in count:
		var c: Color = source[i] if source != null else Color(1,1,1,0)
		var mark: float = c.a
		if role in STEEL:mark = MACHINED
		elif role == "pad":mark = RUBBER
		elif role == "deck" and c.a < .5:mark = TREAD
		colors[i] = Color(c.r*tint.r,c.g*tint.g,c.b*tint.b,mark)
	arrays[Mesh.ARRAY_COLOR] = colors
	# Kit GLBs carry no UVs: give every surface the same vertex format.
	for slot in [Mesh.ARRAY_TEX_UV,Mesh.ARRAY_TEX_UV2]:
		if arrays[slot] == null:
			var blank := PackedVector2Array();blank.resize(count);arrays[slot] = blank
	var out := ArrayMesh.new();out.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,arrays)
	# The source stays referenced, so its instance id is never reused.
	if keep:_tinted[key] = [out,mesh]
	return out

func _add(role: String, mesh: Mesh, xf: Transform3D) -> void:_append(role,mesh,0,xf,true)

func _append(role: String, mesh: Mesh, index: int, xf: Transform3D, keep: bool) -> void:
	if not _surfaces.has(SURFACE):
		var surface := SurfaceTool.new();surface.begin(Mesh.PRIMITIVE_TRIANGLES);_surfaces[SURFACE] = surface
	_surfaces[SURFACE].append_from(tinted(mesh,index,role,keep),0,xf)

## Commit the current group: one MeshInstance3D, pieces as meta.
func finish() -> void:
	if group == null:return
	if _surfaces.has(SURFACE):
		var mesh := MeshInstance3D.new();mesh.name = "Rig_"+_group_name
		mesh.mesh = _surfaces[SURFACE].commit();mesh.material_override = rig_material()
		mesh.set_meta("platform_kit_mesh",true)
		group.add_child(mesh)
	var held: Array = group.get_meta("platform_kit_pieces",[])
	held.append_array(_pieces)
	group.set_meta("platform_kit_pieces",held)
	group = null;_surfaces = {};_pieces = []

func box(id: String, center: Vector3, size: Vector3, role: String, carried_by: String, basis: Basis = Basis.IDENTITY, bevel: float = -1.0) -> void:
	super.box(id,center,size,role,carried_by,basis,bevel if bevel >= 0 or ROLES.has(role) else float(BEVELS.get(role,.003)))

## A plain twelve-triangle box for small or hidden pieces (bolts, pads, links).
func block(id: String, center: Vector3, size: Vector3, role: String, carried_by: String, basis: Basis = Basis.IDENTITY) -> void:
	var xf := Transform3D(basis,center)
	_add(role,plain_box(size),xf)
	_piece(id,xf,size,carried_by,role)

func block_span(id: String, lo: Vector3, hi: Vector3, role: String, carried_by: String) -> void:
	block(id,(lo+hi)/2,(hi-lo).abs(),role,carried_by)

static func plain_box(size: Vector3) -> ArrayMesh:
	var key := str(size.snapped(Vector3.ONE*.0005))
	if _plain.has(key):return _plain[key]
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
			_tri(surface,[corners[0],corners[1],corners[2]],normal)
			_tri(surface,[corners[0],corners[2],corners[3]],normal)
	surface.index();surface.generate_tangents()
	_plain[key] = surface.commit()
	return _plain[key]

## A triangular gusset plate `thick` wide (language B3 rule 4): its right
## angle at `corner`, one leg `a` long toward `along`, the other `b` long
## toward `up` (unit vectors, square to each other).
func gusset(id: String, corner: Vector3, along: Vector3, up: Vector3, a: float, b: float, thick: float, role: String, carried_by: String) -> void:
	var key := "gusset/%.3f/%.3f/%.3f"%[a,b,thick]
	if not _plain.has(key):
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
		_plain[key] = surface.commit()
	var xf := Transform3D(Basis(along,up,along.cross(up)),corner)
	_add(role,_plain[key],xf)
	_piece(id,xf*Transform3D(Basis.IDENTITY,Vector3(a/2,b/2,0)),Vector3(a,b,thick),carried_by,role)

## A hazard-striped flat patch (language B2: pinch faces and floor bands
## only): diagonal yellow and black stripes `pitch` wide, drawn as coplanar
## quads in the group's one surface. `u` and `v` are the patch's half-extent
## vectors; it faces u × v.
func stripes(id: String, center: Vector3, u: Vector3, v: Vector3, pitch: float, carried_by: String) -> void:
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
		_append("moving" if i==0 else "stripe",tools[i].commit(),0,Transform3D.IDENTITY,false)
	_piece(id,Transform3D(Basis(ux,vx,normal),center),Vector3(lu*2,lv*2,.001),carried_by,"moving")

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

## Bake a rig kit GLB's meshes into the group at `xf` (its mount frame).
## `only` names the mesh nodes to take (all when empty); moving nodes go to
## fused() instead. Each baked node is one piece, carried by `carried_by`.
func fitting(id: String, scene: PackedScene, xf: Transform3D, carried_by: String, only: Array = []) -> void:
	var root: Node3D = scene.instantiate()
	for node in [root]+root.find_children("*","MeshInstance3D",true,false):
		if not node is MeshInstance3D or node.mesh == null:continue
		if not only.is_empty() and not str(node.name) in only:continue
		var local := xf*_relative(root,node)
		for index in node.mesh.get_surface_count():_append(_glb_role(node.mesh,index),node.mesh,index,local,true)
		var bounds: AABB = node.mesh.get_aabb()
		_piece(id,local*Transform3D(Basis.IDENTITY,bounds.get_center()),bounds.size,carried_by,"frame")
	root.free()

## One kit GLB node's own mesh as a single-surface MeshInstance3D, for a
## fitting's moving nodes (a cylinder's barrel and rod): one draw call each.
static func fused(scene: PackedScene, node_name: String) -> MeshInstance3D:
	var root: Node3D = scene.instantiate()
	var source: MeshInstance3D = root.find_child(node_name,true,false)
	var surface := SurfaceTool.new();surface.begin(Mesh.PRIMITIVE_TRIANGLES)
	for index in source.mesh.get_surface_count():surface.append_from(tinted(source.mesh,index,_glb_role(source.mesh,index)),0,Transform3D.IDENTITY)
	var out := MeshInstance3D.new();out.name = node_name
	out.mesh = surface.commit();out.material_override = rig_material()
	out.set_meta("platform_kit_mesh",true)
	root.free()
	return out

static func _glb_role(mesh: Mesh, index: int) -> String:
	var mat: Material = mesh.surface_get_material(index)
	return str(GLB_ROLES.get(str(mat.resource_name) if mat != null else "","frame"))

static func _relative(root: Node3D, node: Node3D) -> Transform3D:
	var xf := Transform3D.IDENTITY
	var at: Node3D = node
	while at != root:
		xf = at.transform*xf;at = at.get_parent()
	return xf
