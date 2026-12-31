extends RefCounted
## Follow the rounded GLB, including the tight turns of a cockpit coil.
## Give each vertex its distance along the design rods once. Feeding the
## cable only advances a cut plane in that coordinate, never scales a bend.

static func distance_on(point: Vector3, line: PackedVector3Array) -> float:
	var best := INF
	var along := 0.0
	var length := 0.0
	for i in range(1,line.size()):
		var start := line[i-1]
		var near := Geometry3D.get_closest_point_to_segment(point,start,line[i])
		var gap := near.distance_squared_to(point)
		if gap < best:
			best = gap
			along = length + start.distance_to(near)
		length += start.distance_to(line[i])
	return along / length

static func feed(piece: MeshInstance3D, points: Array, fraction: float, slack: Vector3, length: float) -> void:
	if fraction >= 1.0 and slack.is_zero_approx():
		if piece.has_meta("unrolled"):
			piece.mesh = piece.get_meta("unrolled")
			piece.remove_meta("unrolled")
		return
	if not piece.has_meta("unrolled"):
		var line := PackedVector3Array()
		for p in points:line.append(Vector3(p[0],p[1],p[2]))
		var mesh := ArrayMesh.new()
		var shader := Shader.new()
		shader.code = """shader_type spatial;
uniform float fed;
uniform float cut;
uniform float run;
uniform vec3 slack;
uniform float copy_offset;
uniform bool boot;
void vertex() {
	VERTEX += slack * copy_offset;
}
uniform vec4 tint : source_color;
void fragment() {
	if (UV2.x > fed || UV2.x < cut) discard;
	// Join copies of the last straight at matching cross sections.
	// No vertex changes its distance from any other on the same pass.
	float back = (1.0-UV2.x)*run;
	if (boot) {
		if (back > 0.04) discard;
	} else if (run > 1.0) {
		if (back < 0.04) discard;
		if (copy_offset > 0.0 && back >= 0.04+length(slack)/3.0) discard;
	}
	ALBEDO = tint.rgb;
	ROUGHNESS = 0.65;
}"""
		for i in piece.mesh.get_surface_count():
			var arrays := piece.mesh.surface_get_arrays(i)
			var uv := PackedVector2Array()
			for vertex in arrays[Mesh.ARRAY_VERTEX]:
				uv.append(Vector2(distance_on(vertex,line),0))
			arrays[Mesh.ARRAY_TEX_UV2] = uv
			mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,arrays)
			var material := ShaderMaterial.new()
			material.shader = shader
			var old := piece.mesh.surface_get_material(i) as BaseMaterial3D
			material.set_shader_parameter("tint",old.albedo_color if old else Color("302d29"))
			mesh.surface_set_material(i,material)
			if length>1.0:
				var previous:=material
				for step in range(1,5):
					var layer:=material.duplicate() as ShaderMaterial
					layer.next_pass=null
					layer.set_shader_parameter("copy_offset",minf(step/3.0,1.0))
					layer.set_shader_parameter("boot",step==4)
					previous.next_pass=layer
					previous=layer
		piece.set_meta("unrolled",piece.mesh)
		piece.mesh = mesh
	for i in piece.mesh.get_surface_count():
		var mat := piece.mesh.surface_get_material(i) as ShaderMaterial
		while mat!=null:
			mat.set_shader_parameter("fed",fraction)
			mat.set_shader_parameter("run",length)
			mat.set_shader_parameter("slack",slack)
			mat.set_shader_parameter("cut",slack.length()/length)
			mat=mat.next_pass as ShaderMaterial

## Loose cut lengths travel rolled in the hand. Each turn is 22 mm thick.
static func rolled(length: float) -> ArrayMesh:
	var mesh := ArrayMesh.new()
	var turns := ceili(length/(TAU*.14))
	var radius := length/(TAU*turns)
	var ring := TorusMesh.new()
	ring.inner_radius = radius-.011
	ring.outer_radius = radius+.011
	ring.rings = 40
	ring.ring_segments = 10
	var tool := SurfaceTool.new()
	tool.begin(Mesh.PRIMITIVE_TRIANGLES)
	for i in turns:
		tool.append_from(ring,0,Transform3D(Basis.IDENTITY,Vector3.UP*(i-(turns-1)*.5)*.022))
	var rubber := StandardMaterial3D.new()
	rubber.albedo_color = Color("242527")
	tool.set_material(rubber)
	return tool.commit(mesh)
