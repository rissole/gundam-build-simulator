shader_type spatial;
render_mode diffuse_burley, specular_schlick_ggx;

// The gantry finish (gantry_finish.gdshader) for a rig group merged into one
// draw call (tinted_kit.gd): the paint is the vertex colour, not a uniform, so
// slate, yellow, black and steel pieces share one surface.
// COLOR.rgb = the piece's palette colour (sRGB, as painted). COLOR.a: 1.0 marks
// chamfer faces (paint chips), 0.5 machined steel, 0.0 a plain painted face.
uniform sampler2D grain_map : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D rough_map : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D normal_map : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;

void fragment() {
	float pixel = max(length(fwidth(UV)), 0.0005);
	float grain = texture(grain_map, UV / 1.5).r;
	float rough = texture(rough_map, UV / 1.5).r;
	float steel = 1.0 - step(0.25, abs(COLOR.a - 0.5));
	float chips = smoothstep(0.90, 0.96, grain) * step(0.75, COLOR.a);
	vec3 paint = mix(COLOR.rgb / 12.92, pow((COLOR.rgb + 0.055) / 1.055, vec3(2.4)), step(0.04045, COLOR.rgb));
	vec3 color = paint * mix(0.84, 1.04, grain);
	color = mix(color, vec3(0.34, 0.36, 0.34), chips * 0.65);
	float detail_visibility = 1.0 - smoothstep(0.008, 0.035, pixel);
	ALBEDO = color;
	METALLIC = mix(chips * 0.25, 0.72, steel);
	ROUGHNESS = mix(clamp(0.43 + rough * 0.38, 0.43, 0.87), mix(0.34, 0.55, rough), steel);
	NORMAL_MAP = mix(vec3(0.5, 0.5, 1.0), texture(normal_map, UV / 1.5).rgb, 0.20 * detail_visibility);
	NORMAL_MAP_DEPTH = 0.25;
}
