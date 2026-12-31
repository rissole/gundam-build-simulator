extends RefCounted
## Power-on runs in tile order under the glass, then blends to a single field.
var glass: ShaderMaterial
var rotor: ShaderMaterial

func illuminate(panel: Node3D, main: bool, amount: float) -> void:
	if glass==null:
		glass = ShaderMaterial.new()
		glass.shader = Shader.new()
		glass.shader.code = """
shader_type spatial;
uniform float progress;
uniform vec2 size;
uniform float columns;
varying vec2 grid;
void vertex(){
	grid = clamp((VERTEX.zy / size + 0.5),vec2(0.0),vec2(0.9999))*vec2(columns,2.0);
}
void fragment(){
	float index = floor(grid.x)*2.0 + 1.0-floor(grid.y);
	float lit = smoothstep(index,index+0.8,progress*columns*2.6);
	vec2 edge = abs(fract(grid)-0.5);
	float gap = smoothstep(0.465,0.49,max(edge.x,edge.y))*(1.0-smoothstep(0.8,1.0,progress));
	vec3 blue = vec3(0.045,0.32,0.56)*lit*(1.0-gap);
	ALBEDO = vec3(0.012,0.028,0.044)+blue;
	EMISSION = blue*0.44;
	ROUGHNESS = 0.23;
}
"""
		glass.set_shader_parameter("columns",3.0 if main else 5.0)
		glass.set_shader_parameter("size",Vector2(.748,.558) if main else Vector2(1.128,.473))
		# The sealed fan's blade tips end at 32 mm. Leave the housing and
		# rear spider fixed while the front rotor runs up.
		rotor = ShaderMaterial.new()
		rotor.shader = Shader.new()
		rotor.shader.code = """
shader_type spatial;
uniform float progress;
void vertex(){
	if(length(VERTEX.yz)<0.0325 && VERTEX.x<0.004){
		float a = TIME*24.0*progress;
		mat2 r = mat2(vec2(cos(a),sin(a)),vec2(-sin(a),cos(a)));
		VERTEX.yz = r*VERTEX.yz;
		NORMAL.yz = r*NORMAL.yz;
	}
}
void fragment(){ALBEDO=vec3(0.07,0.085,0.095);METALLIC=0.4;}
"""
	glass.set_shader_parameter("progress",amount)
	rotor.set_shader_parameter("progress",amount)
	for mesh in panel.get_children():
		if not mesh is MeshInstance3D:continue
		match str(mesh.get_meta("slot_id","")).get_slice("__",0):
			"CH-669","CH-686":mesh.material_override = glass
			"CH-659":mesh.material_override = rotor

static func _tube(parent: Node3D, material: Material, radius: float, height: float, pos: Vector3) -> MeshInstance3D:
	var cylinder := CylinderMesh.new()
	cylinder.top_radius = radius
	cylinder.bottom_radius = radius
	cylinder.height = height
	cylinder.radial_segments = 16
	var mesh := MeshInstance3D.new()
	mesh.mesh = cylinder
	mesh.material_override = material
	parent.add_child(mesh)
	mesh.position = pos
	return mesh

static func bottle(parent: Node3D, game: Node) -> void:
	var base := Vector3(18.39,.8,1.75)
	var brass: Material = game.material(Color("d19033"),.45)
	var dark: Material = game.material(Color("243038"))
	_tube(parent,game.material(Color("377183"),.5),.078,.36,base+Vector3.UP*.18)
	_tube(parent,brass,.03,.055,base+Vector3.UP*.3875)
	var hose := _tube(parent,dark,.007,1,base)
	hose.name = "Hose"
	hose.hide()

static func connect_hose(parent: Node3D, pair: Node3D, sid: String) -> void:
	var hose: Node3D = parent.get_node("Hose")
	for mesh in pair.get_children():
		if mesh.get_meta("slot_id","")!=sid:continue
		var start := Vector3(18.39,1.205,1.75)
		var line: Vector3 = mesh.global_position-start
		hose.global_transform = Transform3D(Basis(Quaternion(Vector3.UP,line.normalized()))*Basis.from_scale(Vector3(1,line.length(),1)),start+line*.5)
		hose.show()


## Rotate only the bronze surface of the sealed sensor. Keep the kit
## finish and its wear masks on both the pinion and the fixed case.
static func pinion(sensor: MeshInstance3D) -> ShaderMaterial:
	for surface in sensor.mesh.get_surface_count():
		var stock := sensor.mesh.surface_get_material(surface) as ShaderMaterial
		if stock==null or not stock.get_shader_parameter("bronze"):continue
		var moving := stock.duplicate() as ShaderMaterial
		moving.shader = Shader.new()
		moving.shader.code = stock.shader.code+"""
uniform float turn;
void vertex(){
	mat2 r=mat2(vec2(cos(turn),sin(turn)),vec2(-sin(turn),cos(turn)));
	VERTEX.yz=r*VERTEX.yz;
	NORMAL.yz=r*NORMAL.yz;
}
"""
		sensor.set_surface_override_material(surface,moving)
		return moving
	return null
