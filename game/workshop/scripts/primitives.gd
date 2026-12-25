extends RefCounted
## Box, lettering and material construction. `material` returns shared palette
## instances; callers that change a material afterwards use `new_material`.
# Hallmark · pre-emit critique: P4 H4 E4 S4 R4 V3
# Hallmark · practical engineering: neutral structure, restrained safety accents.
# Palette aliases keep existing equipment's semantic colour roles consistent.
const FINISHES = {
	"7c8886":"929894", "abb9b6":"d6d8d2", "506971":"58666b",
	"485f68":"58666b", "edbd59":"bb893b", "49626a":"58666b", "657b80":"798582",
	"263a43":"303c43", "233940":"303c43", "253b45":"303c43",
	"e8b46b":"bb893b", "83bba6":"8daba3", "e0e6dd":"d6d8d2",
}
const Surfaces = preload("res://scripts/hangar_surfaces.gd")
const Lettering = preload("res://scripts/lettering.gd")
var _palette: Dictionary = {}

func material(color: Color, metal: float = 0.0, emissive: bool = false) -> StandardMaterial3D:
	var coated = not emissive and FINISHES.has(color.to_html(false))
	if coated:
		color = Color(FINISHES[color.to_html(false)])
		metal = 0.0 # Intact paint is a dielectric; exposed hardware keeps its metal.
	var key = [color.r,color.g,color.b,color.a,metal,emissive,coated]
	if not _palette.has(key):
		var mat = new_material(color,metal,emissive)
		if coated:Surfaces.coating(mat)
		_palette[key] = mat
	return _palette[key]

func new_material(color: Color, metal: float = 0.0, emissive: bool = false) -> StandardMaterial3D:
	var mat = StandardMaterial3D.new()
	mat.albedo_color = color
	mat.roughness = 0.86 if color.to_html(false) in FINISHES.values() else 0.78
	mat.metallic = metal
	if emissive:
		mat.emission_enabled = true
		mat.emission = color
		mat.emission_energy_multiplier = 1.4
	return mat

func box(parent: Node3D, pos: Vector3, dimensions: Vector3, mat: Material, solid: bool = false) -> MeshInstance3D:
	var mesh = MeshInstance3D.new()
	var shape = BoxMesh.new()
	shape.size = dimensions
	mesh.mesh = shape
	mesh.material_override = mat
	mesh.position = pos
	parent.add_child(mesh)
	if solid:
		var body = StaticBody3D.new()
		parent.add_child(body)
		body.position = pos
		var collision = CollisionShape3D.new()
		var bounds = BoxShape3D.new()
		bounds.size = dimensions
		collision.shape = bounds
		body.add_child(collision)
	return mesh

## Print on a drawer or shelf front. Every other word is a plate, sign or stencil (lettering.gd).
func sign_text(parent: Node3D, text: String, pos: Vector3, font_size: int = 36, color: Color = Color("d5e2df"), pixel_size: float = 0.008) -> Label3D:
	var label = Label3D.new()
	label.text = text
	label.position = pos
	# Render more glyph pixels without changing physical lettering size.
	label.font_size = font_size*2
	label.pixel_size = pixel_size/2.0
	label.modulate = color
	label.font = Lettering.SIGN
	label.offset = Vector2(0,Lettering.drop(Lettering.SIGN)*label.font_size/Lettering.GLYPH)
	Lettering.dress(label)
	parent.add_child(label)
	return label
