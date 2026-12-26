shader_type spatial;
render_mode diffuse_burley, specular_schlick_ggx;

// The gantry finish (gantry_finish.gdshader) for everything drawn for a rig:
// kit models and handles (rig_kit.gd) and built structure (rig_builder.gd).
// The paint is the vertex colour, not a uniform, so slate, yellow, black and
// steel pieces share one surface and one material.
// COLOR.rgb = the piece's palette colour (sRGB, as painted). COLOR.a marks the
// finish: 0.0 plain paint, 0.2 matte rubber, 0.4 machined steel, 0.6 anti-slip
// deck plate (the tread shows on faces that look up), 0.8 coated structure
// (panel lines on faces over 0.24 m), 1.0 a chamfer face (paint chips).
// Built pieces carry metric face UVs, and each face's half-extents in UV2. Kit
// models carry neither (UV2 is zero): their grain lies on metric coordinates
// from the mesh's own space, so it still rides a moving part.
uniform sampler2D grain_map : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D rough_map : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D normal_map : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
varying vec3 model_position;
varying vec3 model_normal;

float band(float distance_to_line, float width, float pixel) {
	return 1.0 - smoothstep(width, width + pixel, distance_to_line);
}

float marks(float code, float alpha) {
	return 1.0 - step(0.1, abs(alpha - code));
}

void vertex() {
	model_position = VERTEX;
	model_normal = NORMAL;
	if (UV2.x <= 0.0) {
		vec3 facing = abs(NORMAL);
		TANGENT = normalize(vec3(facing.y + facing.z, 0.0, facing.x));
		BINORMAL = normalize(vec3(0.0, facing.x + facing.z, facing.y));
	}
}

void fragment() {
	vec3 facing = abs(model_normal);
	vec2 metric = UV;
	if (UV2.x <= 0.0) {
		metric = facing.x > facing.y && facing.x > facing.z ? model_position.zy : (facing.y > facing.z ? model_position.xz : model_position.xy);
	}
	float pixel = max(length(fwidth(metric)), 0.0005);
	float detail_visibility = 1.0 - smoothstep(0.008, 0.035, pixel);
	float grain = texture(grain_map, metric / 1.5).r;
	float rough = texture(rough_map, metric / 1.5).r;
	float rubber = marks(0.2, COLOR.a);
	float steel = marks(0.4, COLOR.a);
	float deck = marks(0.6, COLOR.a) * step(0.9, model_normal.y);
	float panel = marks(0.8, COLOR.a) * step(0.12, min(UV2.x, UV2.y));
	float chips = smoothstep(0.90, 0.96, grain) * step(0.95, COLOR.a);
#if CURRENT_RENDERER == RENDERER_COMPATIBILITY
	// The browser's renderer hands over vertex colours already linear.
	vec3 paint = COLOR.rgb;
#else
	vec3 paint = mix(COLOR.rgb / 12.92, pow((COLOR.rgb + 0.055) / 1.055, vec3(2.4)), step(0.04045, COLOR.rgb));
#endif
	// Rubber is one flat black: no paint grain, no sheen.
	vec3 color = paint * mix(mix(0.84, 1.04, grain), 1.0, rubber);
	color = mix(color, vec3(0.34, 0.36, 0.34), chips * 0.65);
	// Fabricated members: quiet central panels and narrow flange edges.
	float edge = max(0.0, min(UV2.x - abs(UV.x), UV2.y - abs(UV.y)));
	float flange = band(edge - 0.035, 0.0015, pixel) * step(0.035, edge);
	float joint = band(abs(fract((UV.x + UV2.x) / 1.6) - 0.5) * 1.6, 0.002, pixel);
	float seam = max(flange, joint * 0.45) * detail_visibility * panel;
	color *= 1.0 - seam * 0.25;
	// Closed anti-slip plate, as the gantry's decks.
	vec2 cell = abs(fract(vec2(metric.x + metric.y, metric.x - metric.y) / 0.085) - 0.5);
	float tread = band(min(cell.x, cell.y) * 0.085, 0.004, pixel) * detail_visibility * deck;
	color *= 1.0 + tread * 0.18;
	rough = mix(rough, mix(rough, 0.78 - tread * 0.18, 0.65), deck);
	// The screw's V counts complete turns. Filter the thread to the
	// same mean steel colour before its pitch falls below two pixels.
	if (UV2.y < -0.5) {
		float phase = 6.283185 * UV.y;
		float relief = 1.0 - smoothstep(0.15, 0.5, fwidth(UV.y));
		color *= 1.0 + relief * (0.47 * cos(phase) + 0.21 * sin(phase * 2.0));
	}
	ALBEDO = color;
	METALLIC = mix(chips * 0.25, 0.72, steel);
	ROUGHNESS = mix(mix(0.54 + rough * 0.10, mix(0.34, 0.55, rough), steel), 0.96, rubber);
	SPECULAR = mix(0.5, 0.12, rubber);
	NORMAL_MAP = mix(vec3(0.5, 0.5, 1.0), texture(normal_map, metric / 1.5).rgb, 0.20 * detail_visibility * (1.0 - rubber));
	NORMAL_MAP_DEPTH = 0.25;
	AO = 1.0 - seam * 0.12;
}
