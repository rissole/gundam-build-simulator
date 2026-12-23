shader_type spatial;
render_mode diffuse_burley, specular_schlick_ggx;

// The gantry finish (gantry_finish.gdshader) for a rig group merged into one
// draw call (tinted_kit.gd): the paint is the vertex colour, not a uniform, so
// slate, yellow, black and steel pieces share one surface.
// COLOR.rgb = the piece's palette colour (sRGB, as painted). COLOR.a marks the
// finish: 0.0 plain paint, 0.2 matte rubber (pads, hoses), 0.4 machined steel,
// 0.6 anti-slip deck plate (the tread shows on faces that look up), 1.0 a
// chamfer face (paint chips).
uniform sampler2D grain_map : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D rough_map : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D normal_map : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
varying vec3 face_normal;

float band(float distance_to_line, float width, float pixel) {
	return 1.0 - smoothstep(width, width + pixel, distance_to_line);
}

void vertex() {
	face_normal = NORMAL;
}

void fragment() {
	float pixel = max(length(fwidth(UV)), 0.0005);
	float grain = texture(grain_map, UV / 1.5).r;
	float rough = texture(rough_map, UV / 1.5).r;
	float rubber = 1.0 - step(0.1, abs(COLOR.a - 0.2));
	float steel = 1.0 - step(0.1, abs(COLOR.a - 0.4));
	float deck = (1.0 - step(0.1, abs(COLOR.a - 0.6))) * step(0.9, face_normal.y);
	float chips = smoothstep(0.90, 0.96, grain) * step(0.9, COLOR.a);
	vec3 paint = mix(COLOR.rgb / 12.92, pow((COLOR.rgb + 0.055) / 1.055, vec3(2.4)), step(0.04045, COLOR.rgb));
	// Rubber is one flat black: no paint grain, no sheen.
	vec3 color = paint * mix(mix(0.84, 1.04, grain), 1.0, rubber);
	color = mix(color, vec3(0.34, 0.36, 0.34), chips * 0.65);
	float detail_visibility = 1.0 - smoothstep(0.008, 0.035, pixel);
	// Closed anti-slip plate, as the gantry's decks.
	vec2 cell = abs(fract(vec2(UV.x + UV.y, UV.x - UV.y) / 0.085) - 0.5);
	float tread = band(min(cell.x, cell.y) * 0.085, 0.004, pixel) * detail_visibility * deck;
	color *= 1.0 + tread * 0.18;
	rough = mix(rough, mix(rough, 0.78 - tread * 0.18, 0.65), deck);
	ALBEDO = color;
	METALLIC = mix(chips * 0.25, 0.72, steel);
	ROUGHNESS = mix(mix(clamp(0.43 + rough * 0.38, 0.43, 0.87), mix(0.34, 0.55, rough), steel), 0.96, rubber);
	SPECULAR = mix(0.5, 0.12, rubber);
	NORMAL_MAP = mix(vec3(0.5, 0.5, 1.0), texture(normal_map, UV / 1.5).rgb, 0.20 * detail_visibility * (1.0 - rubber));
	NORMAL_MAP_DEPTH = 0.25;
}
