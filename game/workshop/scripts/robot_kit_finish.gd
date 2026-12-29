extends RefCounted
## Binds the shared parts kit's finish (models/kit/README.md) to imported robot
## meshes: each surface whose material is a kit material (K.Ivory, K.Frame, ...)
## gets the kit shader with that material's factors. Other surfaces are left
## alone. One ShaderMaterial per kit material is shared by every mesh.

const SHADER = preload("res://scripts/robot_kit_finish.gdshader")
const GLASS_SHADER = preload("res://scripts/robot_kit_glass.gdshader")
const SURFACE = preload("res://assets/robot-kit/surface.png")
# Both steels spread window highlights. Give plain steel more diffuse colour
# under the hall probe and keep the brighter machined faces below white in
# the aisles. Set false to compare roughness alone in the same views.
const BALANCE_STEEL := true
## name: [base sRGB, metal, roughness, wear gain]
const FINISHES = {
	"K.Ivory": ["d2c8bc", .09, .41, 1.0],
	"K.Frame": ["4c4c4b", .64, .47, .62],
	"K.Ochre": ["d4861d", .13, .40, 1.0],
	"K.Red": ["c2332a", .06, .48, 1.0],
	"K.Chrome": ["d6d4d0", .98, .11, 0.0],
	"K.Steel": ["898881", .56 if BALANCE_STEEL else .89, .48, .35],
	"K.Bronze": ["b97a39", .84, .31, .42],
	"K.Rubber": ["202024", .02, .59, 0.0],
	"K.Gap": ["111116", .18, .68, 0.0],
	"K.Grey": ["777674", .08, .48, .8],
	"K.Copper": ["aa6840", 1.0, .38, 0.0],
	"K.CoreGlass": ["f59a0a", 0.0, .25, 0.0],
	"K.CoreGlow": ["f59a0a", 0.0, .6, 0.0],
	"K.Glass": ["cfdad8", 0.0, .12, 0.0],
	"K.BlueGlass": ["12303f", 0.0, .08, 0.0],
	"K.Leather": ["4a3024", 0.0, .6, 0.0],
	"K.MotorGreen": ["3a5e4b", .08, .45, .8],
	# Only in the game, for work done close by hand (tools/author_leg_engine.py): brighter
	# cut faces and castings keep small mechanisms legible on the bench.
	"K.Machined": ["bcbab4" if BALANCE_STEEL else "dcdad3", .50, .46, .2],
	"K.Milled": ["8f8e89", .60, .42, .3],
	"K.Cast": ["6f6f6b", .45, .50, .5],
}
## Glass: its opacity. The models export it solid (design/torso/core/for-the-game.md).
const CLEAR = {"K.CoreGlass": .35, "K.Glass": .2}
## Light a finish gives off by itself, as a share of its base colour.
const GLOW = {"K.CoreGlow": .6}
const PAINTS = ["K.Ivory", "K.Ochre", "K.Red"]
## Glass that isn't see-through: a plain picture in place of the dust and grain.
const CLEAN = ["K.BlueGlass"]

static var _materials: Dictionary = {}

static func material(kit_name: String) -> ShaderMaterial:
	if _materials.has(kit_name):
		return _materials[kit_name]
	var spec: Array = FINISHES[kit_name]
	var made := ShaderMaterial.new()
	made.resource_name = kit_name
	made.shader = GLASS_SHADER if CLEAR.has(kit_name) else SHADER
	made.set_shader_parameter("base", Color(spec[0]))
	made.set_shader_parameter("metal", spec[1])
	made.set_shader_parameter("rough", spec[2])
	if CLEAR.has(kit_name):
		made.set_shader_parameter("opacity", CLEAR[kit_name])
		_materials[kit_name] = made
		return made
	made.set_shader_parameter("wear_gain", spec[3])
	made.set_shader_parameter("paint", PAINTS.has(kit_name))
	made.set_shader_parameter("bronze", kit_name == "K.Bronze")
	made.set_shader_parameter("bump_strength", .025 if kit_name == "K.Chrome" else .22)
	made.set_shader_parameter("surface", _plain() if CLEAN.has(kit_name) else SURFACE)
	made.set_shader_parameter("glow", GLOW.get(kit_name, 0.0))
	_materials[kit_name] = made
	return made

## No pits, no dust, even grain.
static func _plain() -> ImageTexture:
	var image := Image.create_empty(4, 4, false, Image.FORMAT_RGB8)
	image.fill(Color(0.0, 0.0, .5))
	return ImageTexture.create_from_image(image)

## Replace kit materials under `root`; returns how many surfaces were bound.
static func apply(root: Node) -> int:
	var bound := 0
	var stack: Array[Node] = [root]
	while not stack.is_empty():
		var node: Node = stack.pop_back()
		stack.append_array(node.get_children())
		if not node is MeshInstance3D or (node as MeshInstance3D).mesh == null:
			continue
		var mesh: Mesh = (node as MeshInstance3D).mesh
		for i in mesh.get_surface_count():
			var source: Material = mesh.surface_get_material(i)
			if source == null or not FINISHES.has(source.resource_name):
				continue
			(node as MeshInstance3D).set_surface_override_material(i, material(source.resource_name))
			bound += 1
	return bound
