shader_type spatial;
render_mode diffuse_burley, specular_schlick_ggx;

// Robot paint and metal finish from the shared parts kit (models/kit/README.md,
// "Finish contract for Godot 4"). COLOR holds the kit's linear masks:
// R edge-wear susceptibility, G cavity darkness, B grime. UV is the kit's
// detail projection into the shared surface texture (pits, dust, grain).
// A lowers the relief of small parts, whose grain is finer, and is 1 on all
// others (models/kit/src/skin.py).
uniform vec4 base : source_color = vec4(0.82, 0.78, 0.74, 1.0);
uniform float metal = 0.1;
uniform float rough = 0.45;
uniform float wear_gain = 1.0;
uniform bool paint = true;   // Ivory, Ochre, Red: chips show primer
uniform bool bronze = false;
uniform float bump_strength = 0.22;
uniform float glow = 0.0;    // light of its own, as a share of the base colour
uniform sampler2D surface : filter_linear_mipmap_anisotropic, repeat_enable;

vec3 to_linear(vec3 c) {
	return mix(c / 12.92, pow((c + 0.055) / 1.055, vec3(2.4)), step(vec3(0.04045), c));
}

void fragment() {
	vec3 detail = texture(surface, UV).rgb;
	float pits = detail.r;
	float dust = detail.g;
	float grain = detail.b;
	bool low_metal = metal < 0.30;
	float edge = pits + COLOR.r * (paint ? 0.39 : 0.345);
	float chip = max(step(0.001, COLOR.r), step(0.99, COLOR.a)) * wear_gain * clamp(13.0 * edge - (paint ? 12.17 : 12.25), 0.0, 1.0);  // R 0 with A under 1: rubber, foam and belts, no paint to lose
	float dirt = (0.22 * COLOR.b + (bronze ? 0.38 : 0.22)) * dust + 0.56 * COLOR.g;
	vec3 exposed = to_linear(low_metal ? vec3(0.286, 0.278, 0.267) : vec3(0.733, 0.710, 0.659));
	vec3 albedo = mix(base.rgb, exposed, chip) * mix(vec3(1.0), vec3(0.075, 0.046, 0.025), clamp(dirt, 0.0, 1.0));
	ALBEDO = clamp(albedo, 0.0, 1.0);
	METALLIC = clamp(metal + (low_metal ? 0.68 : 0.0) * chip, 0.0, 1.0);
	ROUGHNESS = clamp(rough + (grain - 0.5) * (paint ? 0.22 : 0.15) + 0.18 * dirt, 0.04, 1.0);
	EMISSION = base.rgb * glow;
	// Small grain relief from screen derivatives of the filtered height
	// (Blender: Bump distance 1.1 mm, strength .22; .025 on chrome).
	float height = grain * 0.0011 * COLOR.a;
	vec3 dpdx = dFdx(VERTEX);
	vec3 dpdy = dFdy(VERTEX);
	vec3 r1 = cross(dpdy, NORMAL);
	vec3 r2 = cross(NORMAL, dpdx);
	float det = dot(dpdx, r1);
	vec3 grad = sign(det) * (dFdx(height) * r1 + dFdy(height) * r2);
	if (abs(det) > 1e-14) {
		vec3 bumped = normalize(abs(det) * NORMAL - grad);
		NORMAL = normalize(mix(NORMAL, bumped, bump_strength));
	}
}
