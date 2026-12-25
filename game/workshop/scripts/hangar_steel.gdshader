shader_type spatial;
render_mode diffuse_burley, specular_schlick_ggx;
#include "res://scripts/hangar_light.gdshaderinc"

// Painted structural steel, mapped by place so bars of any length keep one grain:
// a satin coat that varies a little from bar to bar and gathers dust on its upper faces.
uniform vec4 paint : source_color;
uniform float gloss = 0.42;
uniform float metal = 0.25;
uniform sampler2D grain_map : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
varying vec3 place;
varying vec3 facing;
varying float tone;

void vertex() {
	place = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	facing = normalize((MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz);
	vec3 home = MODEL_MATRIX[3].xyz;
	tone = fract(sin(dot(home, vec3(12.98, 78.23, 37.72))) * 43758.5);
}

void fragment() {
	vec3 side = abs(facing);
	vec2 at = side.y > 0.6 ? place.xz : (side.x > side.z ? place.zy : place.xy);
	float broad = texture(grain_map, at * vec2(0.21, 0.07)).r;
	vec3 color = to_light(paint.rgb) * mix(0.93, 1.06, tone) * mix(0.90, 1.05, smoothstep(0.86, 0.98, broad));
	float dust = max(facing.y, 0.0) * 0.35;
	color = mix(color, vec3(0.20, 0.23, 0.27), dust);
	// The lamps hang below the roof's steel and light none of it.
	float fill = mix(1.0, 0.55, smoothstep(15.0, 23.0, place.y));
	ALBEDO = to_shown(color * fill);
	EMISSION = over(ALBEDO, color * hall_light(place, normalize(facing)) * 0.45, 1.0);
	METALLIC = metal * (1.0 - dust) * fill;
	SPECULAR = 0.35 * fill;
	ROUGHNESS = clamp(gloss + 0.1 + dust, 0.3, 0.95);
}
