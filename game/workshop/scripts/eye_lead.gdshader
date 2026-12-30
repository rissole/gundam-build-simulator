shader_type spatial;
// The mesh rides the turntable. Undo that turn at the fixed socket,
// distributing the twist over the 28 mm coil inside the hub (camera.py).
uniform vec3 axis;
uniform float yaw;

void vertex() {
	vec3 p = VERTEX - axis;
	float t = clamp((p.y + 0.0045) / 0.028, 0.0, 1.0);
	float a = (1.0 - t) * yaw;
	mat2 back = mat2(vec2(cos(a), sin(a)), vec2(-sin(a), cos(a)));
	// Tighten the coil as it winds. Blend back to the drawn radius
	// before the straight section enters the saddle.
	float coil = smoothstep(0.001, 0.010, p.y) * (1.0 - smoothstep(0.016, 0.0235, p.y));
	VERTEX.xz = axis.xz + back * p.xz * mix(1.0, TAU / (TAU + yaw), coil);
	NORMAL.xz = back * NORMAL.xz;
}

void fragment() {
	ALBEDO = vec3(0.022, 0.108, 0.073);
	ROUGHNESS = 0.5;
}
