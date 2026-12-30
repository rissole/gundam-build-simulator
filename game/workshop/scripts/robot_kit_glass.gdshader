shader_type spatial;
// Back faces are culled and depth is written only for the nearest pane, so a
// tube's far wall adds no second tint: one blend a pixel in the browser build.
render_mode blend_mix, depth_draw_always, cull_back, diffuse_burley, specular_schlick_ggx;

// The kit's clear glass (K.CoreGlass): no wear, no dirt, no screen reads, which
// the browser's Compatibility renderer would pay for with a copy of the frame.
uniform vec4 base : source_color = vec4(0.96, 0.60, 0.04, 1.0);
uniform float metal = 0.0;
uniform float rough = 0.25;
uniform float glow = 0.0;
uniform float opacity = 0.35;

void fragment() {
	ALBEDO = base.rgb;
	METALLIC = metal;
	ROUGHNESS = rough;
	EMISSION = base.rgb * glow;
	ALPHA = opacity;
}
