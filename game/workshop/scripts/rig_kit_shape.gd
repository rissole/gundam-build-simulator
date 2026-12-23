extends RefCounted
## A fabricated carrier in rig kit finish (a wedge seat, a post, a guide rod):
## boxes, prisms and rods gathered into one mesh, one draw call (rig_kit.gd).
## Finished kit meshes fold in too, so a control's fixed body and the seat or
## post that carries it are one piece.
const RigKit = preload("res://scripts/rig_kit.gd")
var tool := SurfaceTool.new()
## Where the next pieces go in the gathered mesh's own frame (rigid).
var frame := Transform3D.IDENTITY
func _init() -> void:
	tool.begin(Mesh.PRIMITIVE_TRIANGLES)

func _face(corners: Array) -> void:
	# Corners clockwise seen from outside (Godot's front face).
	var normal: Vector3 = ((corners[2] as Vector3)-(corners[0] as Vector3)).cross((corners[1] as Vector3)-(corners[0] as Vector3)).normalized()
	for k in range(1,corners.size()-1):
		for vertex in [corners[0],corners[k],corners[k+1]]:
			tool.set_normal(frame.basis*normal);tool.add_vertex(frame*vertex)

## A box of `size` centred on `xform`.
func box(xform: Transform3D, size: Vector3, finish: String) -> void:
	var h := size/2
	prism([xform*Vector3(-h.x,-h.y,-h.z),xform*Vector3(h.x,-h.y,-h.z),xform*Vector3(h.x,-h.y,h.z),xform*Vector3(-h.x,-h.y,h.z)],xform.basis.y*size.y,finish)

## A flat convex outline pushed along `rise` (either winding).
func prism(outline: Array, rise: Vector3, finish: String) -> void:
	loft(outline,outline.map(func(point):return point+rise),finish)

## Two flat convex outlines of matching corners joined by flat sides
## (either winding): a wedge, a taper.
func loft(from: Array, to: Array, finish: String) -> void:
	tool.set_color(RigKit.color(finish))
	var a: Array = from.duplicate();var b: Array = to.duplicate()
	var facing := Vector3.ZERO;var rise := Vector3.ZERO
	for k in a.size():
		facing += (a[k] as Vector3-a[0]).cross(a[(k+1)%a.size()] as Vector3-a[0])
		rise += (b[k] as Vector3)-(a[k] as Vector3)
	if facing.dot(rise) > 0:a.reverse();b.reverse()
	for k in a.size():
		var next := (k+1)%a.size()
		_face([a[k],a[next],b[next],b[k]])
	_face(b)
	a.reverse();_face(a)

## A round bar from `a` to `b`.
func rod(a: Vector3, b: Vector3, radius: float, finish: String, sides: int = 10) -> void:
	tool.set_color(RigKit.color(finish))
	var axis := (b-a).normalized()
	var u := axis.cross(Vector3.UP if absf(axis.y) < .9 else Vector3.RIGHT).normalized();var v := axis.cross(u)
	for k in sides:
		var n0 := u*cos(TAU*k/sides)+v*sin(TAU*k/sides);var n1 := u*cos(TAU*(k+1)/sides)+v*sin(TAU*(k+1)/sides)
		for pair in [[a,n0],[b,n1],[a,n1],[a,n0],[b,n0],[b,n1]]:
			tool.set_normal(frame.basis*pair[1]);tool.add_vertex(frame*(pair[0]+pair[1]*radius))
		for cap in [[a,-axis,n0,n1],[b,axis,n1,n0]]:
			for vertex in [cap[0],cap[0]+cap[2]*radius,cap[0]+cap[3]*radius]:
				tool.set_normal(frame.basis*cap[1]);tool.add_vertex(frame*vertex)

## A finished kit mesh (rig_kit.gd) at `xform`, which may stretch it.
func mesh(source: Mesh, xform: Transform3D = Transform3D.IDENTITY) -> void:
	var at := frame*xform
	var turn := at.basis.inverse().transposed()
	for surface in source.get_surface_count():
		var arrays: Array = source.surface_get_arrays(surface)
		var vertices: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
		var normals: PackedVector3Array = arrays[Mesh.ARRAY_NORMAL]
		var colors: PackedColorArray = arrays[Mesh.ARRAY_COLOR]
		var indices = arrays[Mesh.ARRAY_INDEX]
		for k in (indices.size() if indices != null else vertices.size()):
			var i: int = indices[k] if indices != null else k
			tool.set_color(colors[i]);tool.set_normal((turn*normals[i]).normalized());tool.add_vertex(at*vertices[i])

## The gathered mesh under `parent`.
func commit(parent: Node3D, name: String) -> MeshInstance3D:
	var instance := MeshInstance3D.new();instance.name = name
	tool.index()
	instance.mesh = tool.commit();instance.mesh.surface_set_material(0,RigKit.material())
	instance.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	parent.add_child(instance)
	return instance
