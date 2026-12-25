shader_type spatial;
render_mode diffuse_burley, specular_schlick_ggx;

// Metric face UVs keep the tread and panel joints consistent on every member.
// UV2 holds the face half-extents. COLOR alpha marks actual chamfer faces;
// RGB shades recessed pockets without extra surfaces or transparent overlays.
uniform vec4 paint : source_color = vec4(0.34, 0.40, 0.42, 1.0);
uniform sampler2D grain_map : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D rough_map : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D normal_map : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform vec4 nosing : source_color;
uniform vec4 beam : source_color;
uniform float nose_fraction;
uniform vec4 anchor_centres = vec4(0.0);
uniform int finish = 0; // 0 coated frame, 1 safety paint, 2 tread deck, 3 machined steel, 5 gantry deck
varying vec3 face_normal;

float band(float distance_to_line, float width, float pixel) {
	return 1.0 - smoothstep(width, width + pixel, distance_to_line);
}

void vertex() {
	face_normal = NORMAL;
	// The recessed foundation faces have a darker tint than the plate.
	// Reuse their metric UVs for position relative to the nearest nut.
	if (anchor_centres.x > 0.0 && COLOR.r < 0.8) {
		UV = VERTEX.xz - sign(VERTEX.xz) * anchor_centres.xz - vec2(0.0, anchor_centres.w);
		UV2 = vec2(VERTEX.y - anchor_centres.y, -1.0);
	}
}

void fragment() {
	float pixel = max(length(fwidth(UV)), 0.0005);
	float grain = texture(grain_map, UV / 1.5).r;
	float rough = texture(rough_map, UV / 1.5).r;
	vec3 color = paint.rgb * mix(0.84, 1.04, grain) * COLOR.rgb;
	float edge = max(0.0, min(UV2.x - abs(UV.x), UV2.y - abs(UV.y)));
	// Deck alpha selects a fold, never exposed steel.
	float chips = finish == 5 ? 0.0 : smoothstep(0.90, 0.96, grain) * COLOR.a;
	color = mix(color, vec3(0.34, 0.36, 0.34), chips * 0.65);
	float seam = 0.0;
	float detail_visibility = 1.0 - smoothstep(0.008, 0.035, pixel);
	if (finish == 0 && min(UV2.x, UV2.y) > 0.12) {
		// Long fabricated members: quiet central panels and narrow flange edges.
		float flange = band(edge - 0.035, 0.0015, pixel) * step(0.035, edge);
		float joint = band(abs(fract((UV.x + UV2.x) / 1.6) - 0.5) * 1.6, 0.002, pixel);
		seam = max(flange, joint * 0.45) * detail_visibility;
		color *= 1.0 - seam * 0.25;
	}
	if (finish == 2 && face_normal.y > 0.9) {
		// Closed anti-slip plate, not cut-through grating over solid collision.
		vec2 cell = abs(fract(vec2(UV.x + UV.y, UV.x - UV.y) / 0.085) - 0.5);
		float tread = band(min(cell.x, cell.y) * 0.085, 0.004, pixel) * detail_visibility;
		float border = band(edge, 0.035, pixel);
		color = mix(color * (1.0 + tread * 0.18), vec3(0.43, 0.29, 0.095), border * 0.75);
		rough = mix(rough, 0.78 - tread * 0.18, 0.65);
	}
	// Gantry channel sections use the alpha of each fold as its finish.
	// Close up the lattice has raised edges and dark wells. Fade the cells
	// into a solid mid-tone on the far walk, before they can shimmer.
	if (finish == 5) {
		if (COLOR.a > 0.9) {
			vec2 pitch = vec2(0.041, 0.069);
			vec2 grid = (fract(UV / pitch) - 0.5) * pitch;
			vec2 dist = abs(grid);
			float bars = band(min(dist.x, dist.y), 0.003, pixel);
			float bevel = band(min(dist.x, dist.y), 0.001, pixel);
			float relief = dot(sign(grid), vec2(0.13, 0.09));
			float grate = mix(0.26, 1.34, bars) + (bars - bevel) * relief;
			float rim = band(edge, 0.048, pixel);
			// Both walking face and soffit resolve to even dark steel.
			color = paint.rgb * COLOR.rgb * mix(0.69, mix(grate, 1.22, rim), detail_visibility);
			rough = mix(0.78, mix(0.88, 0.60, bars), detail_visibility);
		} else {
			bool trim = COLOR.a < 0.4;
			color = (trim ? nosing.rgb : beam.rgb) * COLOR.rgb * mix(0.85, 1.08, grain);
			if (trim) {
				float dx = abs(face_normal.x) > 0.5 ? UV.y : UV.x;
				float dy = abs(face_normal.x) > 0.5 ? UV.x - UV2.x : UV.y - UV2.y;
				float half_height = abs(face_normal.x) > 0.5 ? UV2.x : UV2.y;
				vec2 screw = vec2(mod(dx + 0.4, 0.8) - 0.4, dy + half_height * nose_fraction);
				float d = length(screw);
				color = mix(color, vec3(0.045), band(d, 0.012, pixel) * detail_visibility);
				color = mix(color, vec3(0.38 - 11.0*screw.y), band(d, 0.008, pixel) * detail_visibility);
			}
		}
	}
	// At range the washer, hex and stud occupy a few pixels. Project
	// along the sightline so the rim still hides them at grazing angles.
	if (anchor_centres.x > 0.0 && UV2.y < 0.0 && length(VERTEX) > 8.0) {
		vec3 eye = mat3(INV_VIEW_MATRIX) * VIEW;
		vec2 slope = eye.xz / max(eye.y, 0.01);
		float rise = -dot(UV, slope) / max(dot(slope, slope), 0.0001);
		float height = UV2.x + rise;
		vec2 nut = abs(UV + slope * (clamp(height, 0.004, 0.022) - UV2.x));
		float hex = max(nut.x, dot(nut, vec2(0.5, 0.866025)));
		float aa = clamp(pixel, 0.003, 0.012);
		float washer = band(length(UV + slope * (0.004 - UV2.x)), 0.055, aa) * step(UV2.x, 0.004);
		float head = band(hex, 0.037, aa) * step(UV2.x, 0.022);
		float stud = band(length(UV + slope * (0.026 - UV2.x)), 0.020, aa) * step(UV2.x, 0.026);
		float steel = max(max(washer, head), stud) * smoothstep(8.0, 9.0, length(VERTEX));
		color = mix(color, vec3(0.17, 0.19, 0.18) * (0.68 + 0.32 * head + 0.3 * stud), steel);
	}
	ALBEDO = color;
	METALLIC = finish == 3 ? 0.72 : chips * 0.25;
	ROUGHNESS = finish == 3 ? mix(0.34, 0.55, rough) : 0.54 + rough * 0.10;
	NORMAL_MAP = mix(vec3(0.5, 0.5, 1.0), texture(normal_map, UV / 1.5).rgb, 0.20 * detail_visibility);
	NORMAL_MAP_DEPTH = 0.25;
	AO = 1.0 - seam * 0.12;
}
