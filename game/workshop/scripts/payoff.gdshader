shader_type spatial;
// Light laid over a finished piece (payoff.gd): a bright band with a soft tail at
// `head`, and a glow over all it has passed. `along` turns a place in the world into
// how far along the piece it is, 0 at one end and 1 at the other. Nothing here is
// lit, so the hall's lamps change nothing about it, and there is one shader for all.
render_mode unshaded, blend_add, depth_draw_never, cull_back, shadows_disabled, fog_disabled;

uniform vec3 band_color : source_color = vec3(1.0);
uniform vec3 glow_color : source_color = vec3(1.0);
uniform vec4 along = vec4(0.0);
uniform float head = -1.0;
uniform float width = 0.1;
uniform float band = 0.0;
uniform float glow = 0.0;
varying vec3 place;

void vertex() {
	place = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	// Just off the surface, whether the piece is drawn by itself or merged with others.
	VERTEX += NORMAL * (0.0005 + 0.0001 * distance(place, CAMERA_POSITION_WORLD));
}

void fragment() {
	float behind = head - dot(along, vec4(place, 1.0));
	float lit = smoothstep(-0.15, 0.0, behind / width) * exp(-max(behind, 0.0) / width * 1.6);
	float rim = pow(1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0), 2.0);
	// Edges take more of both, so a pale plate keeps its shape under the light.
	ALBEDO = band_color * band * lit * (0.35 + 0.65 * rim) + glow_color * glow * step(0.0, behind) * (0.35 + rim);
}
