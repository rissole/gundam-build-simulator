extends RefCounted
## Every word in the world: card, engraved plate, enamel sign or stencil
## (design/game/workshop-look/kit.md, "Lettering"). A word is always on a thing
## and lit with it; nothing hangs in the air. Sizes are the height of the
## capitals, in metres, and a word sits by the middle of its capitals.
##
## The typefaces are chosen in assets/fonts/: one role file each. To try another
## face, point a role file at it; nothing else names a font. Screens use the
## `screen` and `strong` roles through assets/screen-theme.tres.
const STENCIL: Font = preload("res://assets/fonts/stencil.tres")
const SIGN: Font = preload("res://assets/fonts/sign.tres")
const PLAIN: Font = preload("res://assets/fonts/plain.tres")
const RigKit = preload("res://scripts/rig_kit.gd")
const PAINT = preload("res://scripts/stencil_paint.gdshader")
## Lettering colours: enamel and engraving, stencil on steel, stencil on pale
## walls and floors, print on a pale card.
const CREAM := Color("efebe0")
const ON_STEEL := Color("dad8ce")
const ON_PALE := Color("5d6a78")
const INK := Color("1f2a2f")
## Glyphs are drawn once at this size, with mipmaps, so far words don't shimmer.
const GLYPH := 128
## Lettering stands this far off its face, a stencil less.
const PROUD := .0015
const COAT := .0008
static var _capitals: Dictionary = {}
static var _meshes: Dictionary = {}
static var _paints: Dictionary = {}

## Height of the capitals in units of the type size, from the face's own H.
static func capitals(face: Font) -> float:
	if not _capitals.has(face):
		var server := TextServerManager.get_primary_interface()
		var rid: RID = face.get_rids()[0]
		var shape := server.font_get_glyph_contours(rid,GLYPH,server.font_get_glyph_index(rid,GLYPH,"H".unicode_at(0),0))
		var top := 0.0
		for point in shape.get("points",PackedVector3Array()):top = maxf(top,absf(point.y))
		_capitals[face] = top/GLYPH if top>0.0 else .69
	return _capitals[face]

## How wide `text` sets, in units of the capitals' height.
static func width(text: String, face: Font) -> float:
	return face.get_string_size(text,HORIZONTAL_ALIGNMENT_LEFT,-1,GLYPH).x/GLYPH/capitals(face)

## The capitals' height, at most `cap`, at which `text` fits in `room` metres.
static func fitted(text: String, face: Font, cap: float, room: float) -> float:
	return minf(cap,room/maxf(width(text,face),.001))

## Pixels between the middle of a centred line's box and the middle of its capitals.
static func drop(face: Font) -> float:
	return (face.get_ascent(GLYPH)-face.get_descent(GLYPH))/2-capitals(face)*GLYPH/2

## The part of a line that is ink, from a comma's tail to the capitals' tops, in
## the label's own frame. Its AABB is the typeface's line, half as high again.
static func ink(label: Label3D) -> AABB:
	var line := label.get_aabb()
	var cap: float = capitals(label.font)*label.font_size*label.pixel_size
	return AABB(Vector3(line.position.x,-cap*.8,0),Vector3(line.size.x,cap*1.3,0))

## One printed line centred on `at`, facing +Z of `parent` (turned by `basis`).
static func words(parent: Node3D, text: String, at: Vector3, cap: float, colour: Color = CREAM, face: Font = SIGN, basis: Basis = Basis.IDENTITY) -> Label3D:
	var label := Label3D.new()
	label.text = text
	label.font = face
	label.font_size = GLYPH
	label.pixel_size = cap/capitals(face)/GLYPH
	label.offset = Vector2(0,drop(face))
	label.modulate = colour
	dress(label)
	label.transform = Transform3D(basis,at)
	parent.add_child(label)
	return label

## Lit like the thing it sits on, and never seen from behind.
static func dress(label: Label3D) -> void:
	label.outline_size = 0
	label.shaded = true
	label.double_sided = false
	label.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF

## An engraved plate `size` wide and high with a screw at each end: a machine's
## name, or a part number on its rack. `at` is on the face it is screwed to.
static func plate(parent: Node3D, text: String, at: Vector3, size: Vector2, basis: Basis = Basis.IDENTITY) -> Node3D:
	var mount := _thing(parent,"Plate",Transform3D(basis,at),size,_plate)
	var screws := size.y*.62
	words(mount,text,Vector3(0,0,.006+PROUD),fitted(text,SIGN,size.y*.44,size.x-screws*2),CREAM)
	return mount

## An enamel sign with a folded edge and four screws. The caller sets its words
## with words() at z = ENAMEL.
const ENAMEL := .020+PROUD
static func enamel(parent: Node3D, at: Vector3, size: Vector2, basis: Basis = Basis.IDENTITY) -> Node3D:
	return _thing(parent,"EnamelSign",Transform3D(basis,at),size,_enamel)

## Painted through a stencil: lit, and worn off where the paint under it is. `at`
## is on the painted face; the paint faces +Z of `basis`.
static func stencil(parent: Node3D, text: String, at: Vector3, cap: float, colour: Color = ON_STEEL, basis: Basis = Basis.IDENTITY, align: int = HORIZONTAL_ALIGNMENT_CENTER) -> MeshInstance3D:
	var mesh := TextMesh.new()
	mesh.horizontal_alignment = align
	mesh.font = STENCIL
	mesh.font_size = 64
	mesh.pixel_size = cap/capitals(STENCIL)/64
	mesh.depth = 0.0
	mesh.curve_step = 2.0
	mesh.offset = Vector2(0,drop(STENCIL)*64/GLYPH)
	mesh.text = text
	var node := MeshInstance3D.new()
	node.name = "Stencil"
	node.mesh = mesh
	node.material_override = paint(colour)
	node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	node.transform = Transform3D(basis,at+basis.z*COAT)
	parent.add_child(node)
	return node

## Lying on the floor, read by someone facing `yaw` (degrees about Y; 0 faces -Z).
static func on_floor(yaw: float) -> Basis:
	return Basis(Vector3.UP,deg_to_rad(yaw))*Basis(Vector3.RIGHT,-PI/2)

static func paint(colour: Color) -> ShaderMaterial:
	if not _paints.has(colour):
		var material := ShaderMaterial.new()
		material.shader = PAINT
		material.set_shader_parameter("paint",colour)
		material.set_shader_parameter("grain_map",preload("res://scripts/hangar_surfaces.gd").maps().paint)
		_paints[colour] = material
	return _paints[colour]

## One mesh for each kind and size, drawn with the rigs' own paint.
static func _thing(parent: Node3D, title: String, xform: Transform3D, size: Vector2, make: Callable) -> Node3D:
	var key := [title,size]
	if not _meshes.has(key):
		var surface := SurfaceTool.new()
		surface.begin(Mesh.PRIMITIVE_TRIANGLES)
		make.call(surface,size)
		surface.index()
		_meshes[key] = surface.commit()
	var node := MeshInstance3D.new()
	node.name = title
	node.mesh = _meshes[key]
	node.material_override = RigKit.material()
	node.transform = xform
	parent.add_child(node,true)
	return node

static func _plate(surface: SurfaceTool, size: Vector2) -> void:
	# Bright bevelled edge round a dark engraved face.
	_formed(surface,size,.006,[[0.0,0.0,"metal"],[0.0,.005,"metal"],[.0015,.0065,"metal"],[.005,.0065,"metal"],[.0055,.006,"foundation"]],"foundation")
	for side in [-1,1]:_screw(surface,Vector3(side*(size.x/2-size.y*.34),0,.006),minf(.009,size.y*.11))

static func _enamel(surface: SurfaceTool, size: Vector2) -> void:
	# A sheet folded back all round, with its rounded fold catching the light.
	_formed(surface,size,.028,[[.004,0.0,"foundation"],[0.0,.006,"foundation"],[0.0,.014,"frame"],[.003,.019,"frame"],[.008,.021,"frame"],[.014,.0205,"foundation"],[.017,.020,"foundation"]],"foundation")
	for x in [-1,1]:
		for y in [-1,1]:_screw(surface,Vector3(x*(size.x/2-.05),y*(size.y/2-.05),.020),.013)

## A rounded rectangle pressed through `rings`: [inset, height, paint] from the
## back outward and round to the face, which closes the last ring.
static func _formed(surface: SurfaceTool, size: Vector2, radius: float, rings: Array, face: String) -> void:
	var outline := func(inset: float, z: float) -> Array:
		var points: Array = []
		var r := maxf(radius-inset,.0005)
		for corner in 4:
			var turn := corner*PI/2
			var centre := Vector2(size.x/2-radius,size.y/2-radius)*Vector2(-1 if corner in [1,2] else 1,-1 if corner in [2,3] else 1)
			for step in 5:
				var at := centre+Vector2.from_angle(turn+step*PI/8)*r
				points.append(Vector3(at.x,at.y,z))
		return points
	var before: Array = outline.call(rings[0][0],rings[0][1])
	for ring in range(1,rings.size()):
		var after: Array = outline.call(rings[ring][0],rings[ring][1])
		surface.set_color(RigKit.color(rings[ring][2]))
		for i in before.size():
			var j := (i+1)%before.size()
			_face(surface,[before[i],before[j],after[j],after[i]])
		before = after
	surface.set_color(RigKit.color(face))
	_face(surface,before)

## A pan head with its slot.
static func _screw(surface: SurfaceTool, at: Vector3, radius: float) -> void:
	var ring := func(r: float, z: float) -> Array:return range(10).map(func(i):return at+Vector3(cos(i*TAU/10)*r,sin(i*TAU/10)*r,z))
	surface.set_color(RigKit.color("metal"))
	var rims: Array = [ring.call(radius,0.0),ring.call(radius,radius*.28),ring.call(radius*.72,radius*.42)]
	for level in 2:
		for i in 10:_face(surface,[rims[level][i],rims[level][(i+1)%10],rims[level+1][(i+1)%10],rims[level+1][i]])
	_face(surface,rims[2])
	surface.set_color(RigKit.color("pad"))
	var slot := Vector2.from_angle(.5+at.x*7+at.y*11)
	var along := Vector3(slot.x,slot.y,0)*radius*.68
	var across := Vector3(-slot.y,slot.x,0)*radius*.11
	var up := at+Vector3(0,0,radius*.43)
	_face(surface,[up-along-across,up+along-across,up+along+across,up-along+across])

## A flat convex polygon, given counter-clockwise from outside.
static func _face(surface: SurfaceTool, points: Array) -> void:
	var normal: Vector3 = Vector3.ZERO
	for i in range(1,points.size()-1):normal += (points[i]-points[0]).cross(points[i+1]-points[0])
	surface.set_normal(normal.normalized())
	for i in range(1,points.size()-1):
		for point in [points[0],points[i+1],points[i]]:
			surface.set_uv(Vector2(point.x,point.y))
			surface.add_vertex(point)
