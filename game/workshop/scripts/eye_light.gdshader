shader_type spatial;
render_mode unshaded, blend_add, depth_draw_never, cull_disabled;

uniform float power : hint_range(0,1) = 0.0;

void fragment() {
	float d = abs(length(UV - vec2(0.5)) * 0.29 - 0.089);
	float filament = 1.0 - smoothstep(0.0006, 0.0028, d);
	float guide = 1.0 - smoothstep(0.003, 0.008, d);
	float halo = exp(-d * 77.0);
	ALBEDO = vec3(1.0,0.26,0.015) * (0.63 * halo + guide) + vec3(1.0,0.94,0.62) * filament;
	ALPHA = power * (1.0 - smoothstep(0.028, 0.052, d));
}
