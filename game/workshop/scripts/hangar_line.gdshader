shader_type spatial;
render_mode diffuse_burley, specular_schlick_ggx;

// Floor paint that has been driven over for years: matt, scuffed through to the concrete
// in patches. Always duller than the manual's amber, which has to own its corner of a bay.
uniform vec4 paint : source_color;
uniform vec4 floor_paint : source_color;
uniform sampler2D wear_map : filter_linear_mipmap_anisotropic, repeat_enable;
uniform bool arrow = false;
varying vec3 place;

void vertex() {
	place = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

void fragment() {
	if (arrow) {
		float side = abs(UV.x - 0.5);
		if (UV.y < 0.5 ? side > UV.y : side > 0.14) discard;
	}
	float patches = texture(wear_map, place.xz / 2.3).r;
	float grit = texture(wear_map, place.zx / 0.37).r;
	float worn = smoothstep(0.78, 1.04, patches * 0.6 + grit * 0.5);
	ALBEDO = mix(paint.rgb, floor_paint.rgb, worn * 0.75);
#if CURRENT_RENDERER == RENDERER_COMPATIBILITY
	ALBEDO *= 0.9; // Its lights add up brighter: see hangar_light.gdshaderinc.
#endif
	SPECULAR = 0.25;
	ROUGHNESS = 0.8;
}
