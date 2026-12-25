shader_type spatial;
render_mode diffuse_burley, specular_schlick_ggx, cull_back;

// Paint sprayed through a stencil (lettering.gd): flat, lit like the surface it
// is on, and gone where that surface is worn. Up close the wear has an edge;
// far away it only thins the paint, so nothing glitters.
uniform vec3 paint : source_color = vec3(0.85);
uniform sampler2D grain_map : filter_linear_mipmap_anisotropic, repeat_enable;
varying vec3 at;

void vertex() {
	at = VERTEX;
}

void fragment() {
	float chips = texture(grain_map, at.xy / 0.31).r;
	float scuffs = texture(grain_map, at.yx / vec2(1.9, 0.43) + 0.37).r;
	float near = 1.0 - smoothstep(0.002, 0.012, length(fwidth(at.xy)));
	float worn = smoothstep(0.945, 0.955, max(chips, scuffs - 0.004));
	if (near > 0.0 && worn * near > 0.5) {
		discard;
	}
	ALBEDO = paint * mix(0.80, 1.0, smoothstep(0.86, 0.94, chips));
	ROUGHNESS = 0.86;
	SPECULAR = 0.25;
}
