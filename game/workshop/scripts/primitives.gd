extends RefCounted
## Box, sign and material construction. `material` returns shared palette
## instances; callers that change a material afterwards use `new_material`.
# Hallmark · pre-emit critique: P4 H4 E4 S4 R4 V3
# Hallmark · practical engineering: neutral structure, restrained safety accents.
# Palette aliases keep existing equipment's semantic colour roles consistent.
const SLATE: String = preload("res://scripts/platform_kit.gd").ROLES.frame[0]
const FINISHES = {
	"7c8886":"929894", "abb9b6":"d6d8d2", "506971":SLATE,
	"485f68":SLATE, "edbd59":"bb893b", "49626a":SLATE, "657b80":"798582",
	"263a43":"303c43", "233940":"303c43", "253b45":"303c43",
	"e8b46b":"bb893b", "83bba6":"8daba3", "e0e6dd":"d6d8d2",
}
const Surfaces = preload("res://scripts/hangar_surfaces.gd")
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
		# Bright beside a blue hall, short of where linear tone mapping bleaches it.
		mat.emission_energy_multiplier = .75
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

const CONDENSED = preload("res://assets/fonts/SairaCondensed-SemiBold.ttf")
const SMALL_PRINT = preload("res://assets/fonts/SairaCondensed-Medium.ttf")
const INK := Color("f6efdd")
const Builder = preload("res://scripts/rig_builder.gd")
static var _plates := {}

static func _print(parent: Node3D, text: String, pos: Vector3, font: Font, pixels: int, scale: float, color: Color) -> Label3D:
	var label := Label3D.new()
	label.font = font
	label.text = text
	label.position = pos
	label.font_size = pixels
	label.pixel_size = scale
	label.modulate = color
	label.outline_size = 0
	# Keep the cream ink legible on the unlit side of a gate.
	label.shaded = false
	label.double_sided = false
	label.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	parent.add_child(label)
	return label

func sign_text(parent: Node3D, text: String, pos: Vector3, font_size: int, color: Color, pixel_size: float) -> Label3D:
	var face := SMALL_PRINT if font_size <= 16 else CONDENSED
	var label := _print(parent,text,pos,face,font_size*2,pixel_size/2,color)
	print_range(label)
	return label

static func print_range(label: Label3D) -> void:
	# Cull fine print below about three pixels at 900p. Keep at least 4 m.
	label.visibility_range_end = maxf(4.0,.69*label.font_size*label.pixel_size*235)

## Both Sairas have a 0.69 em cap height. Fit the measured line between its fixings.
static func lettering(parent: Node3D, text: String, at: Vector3, width: float, caps: float, face: Font = CONDENSED) -> Label3D:
	var length := face.get_string_size(text,HORIZONTAL_ALIGNMENT_LEFT,-1,96).x
	return _print(parent,text,at,face,96,minf(caps/(.69*96),width/maxf(1,length)),INK)

static var _regions: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://assets/lettering/regions.json"))
static var _transfers := {}

## Normalized xy and extent. Card instances carry these four values in INSTANCE_CUSTOM.
static func region(section: String, text: String, sheet: Texture2D) -> Color:
	var r: Array = _regions[section][text]
	var size := sheet.get_size()
	return Color(r[0]/size.x,r[1]/size.y,r[2]/size.x,r[3]/size.y)

static func _transfer(parent: Node3D, text: String, at: Vector3, size: Vector2, paint: bool) -> MeshInstance3D:
	var key := [text,size]
	if not _transfers.has(key):
		var sheet := preload("res://assets/lettering/signs.png")
		var uv := region("signs",text,sheet)
		var finish := StandardMaterial3D.new()
		finish.albedo_texture = sheet
		finish.uv1_offset = Vector3(uv.r,uv.g,0)
		finish.uv1_scale = Vector3(uv.b,uv.a,1)
		finish.texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
		finish.roughness = .78 if paint else .44
		if paint:
			finish.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA_SCISSOR
		else:
			# Keep the baked relief and pale highlights in shadow. Only the
			# transfer carries this colour, with no lights or extra passes.
			finish.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		var quad := QuadMesh.new()
		quad.size = size
		quad.material = finish
		_transfers[key] = quad
	var node := MeshInstance3D.new()
	node.mesh = _transfers[key]
	node.position = at
	node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	node.set_meta("visual_only",true)
	node.set_meta("legend",text)
	parent.add_child(node)
	return node

static func stencil(parent: Node3D, text: String, at: Vector3, width: float, yaw: float) -> MeshInstance3D:
	var r: Array = _regions.signs[text]
	var size := Vector2(r[2],r[3])
	var label := _transfer(parent,text,at,size*minf(width/size.x,.11/size.y),true)
	label.rotation.y = yaw
	return label

## Origin is the steel face. A brushed steel rim surrounds the dark enamel.
## One shared mesh per size, including both screws, even on a moving support.
static func plate(parent: Node3D, text: String, at: Vector3, width: float, yaw := 0.0) -> MeshInstance3D:
	var h := .085 if width <= .30 else .135
	var plate_node := MeshInstance3D.new()
	plate_node.name = "Nameplate"
	plate_node.set_meta("visual_only",true)
	plate_node.position = at
	plate_node.rotation.y = yaw
	parent.add_child(plate_node)
	if not _plates.has(width):
		var rig := Builder.new()
		rig.block("rim",Vector3(0,0,.004),Vector3(width,h,.008),"metal","support")
		rig.block("inset",Vector3(0,0,.009),Vector3(width-.012,h-.012,.002),"foundation","rim")
		for side in [-1,1]:rig.bolt(Vector3(side*(width/2-.019),0,.010),Vector3.BACK,.7)
		_plates[width] = rig.baked_mesh()
	plate_node.mesh = _plates[width]
	plate_node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var title := _transfer(plate_node,text,Vector3(0,0,.011),Vector2(width-.062,h-.022),false)
	# Cull the entire fitting together when the screws are below a pixel.
	plate_node.visibility_range_end = 12.0 if width <= .30 else 18.0
	title.visibility_range_end = plate_node.visibility_range_end
	return plate_node
