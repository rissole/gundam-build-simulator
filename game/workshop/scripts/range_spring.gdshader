shader_type spatial;

uniform vec3 hinge;
uniform float angle;

void vertex() {
	vec3 p = VERTEX - hinge;
	float a = angle * smoothstep(0.0, 0.011, p.y);
	mat2 turn = mat2(vec2(cos(a), sin(a)), vec2(-sin(a), cos(a)));
	VERTEX.yz = hinge.yz + turn * p.yz;
	NORMAL.yz = turn * NORMAL.yz;
}

void fragment() {
	ALBEDO = vec3(0.31, 0.33, 0.36);
	METALLIC = 0.72;
	ROUGHNESS = 0.35;
}
