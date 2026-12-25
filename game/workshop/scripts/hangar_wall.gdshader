shader_type spatial;
render_mode diffuse_burley, specular_schlick_ggx;
#include "res://scripts/hangar_light.gdshaderinc"

// Coil-coated steel sheet, and the flat panels below it. The mesh gives the ribs
// their outline up close; this rounds them, with one soft lit side and one dark.
// With distance the ribs lie down and their two sides fade into one even blue before
// they are a few pixels wide, so a far wall never breaks into stripes or shimmers.
// The coat is satin and no brighter than its paint: a wet one flashes white on every rib.
uniform vec4 paint : source_color;
uniform vec4 plinth : source_color;
uniform float plinth_height = 1.0;
uniform float sheet = 1.2;
uniform float dado = 3.2;
uniform sampler2D grain_map : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
// The sheet of hangar_shell.gd: rib to rib, how deep, and where a crown's middle is.
const float RIB = 0.4;
const float DEEP = 0.08;
const float CROWN = 0.295;
varying vec3 place;
varying vec3 inward;
varying float ribbed;

float line(float at, float pitch, float width, float pixel) {
	float off = abs(fract(at / pitch + 0.5) - 0.5) * pitch;
	return (1.0 - smoothstep(width * 0.5, width * 0.5 + pixel, off)) * (1.0 - smoothstep(width * 0.4, width * 1.6, pixel));
}

void vertex() {
	inward = normalize((MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz);
	// Sheet carries its height in red and nothing in green; plain boxes are white.
	ribbed = 1.0 - COLOR.g;
	place = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	float flat_from = smoothstep(14.0, 26.0, distance(place.xz, CAMERA_POSITION_WORLD.xz));
	VERTEX += NORMAL * ribbed * (1.0 - COLOR.r) * DEEP * flat_from;
}

void fragment() {
	bool long_wall = abs(inward.x) > abs(inward.z);
	vec3 axis = long_wall ? vec3(0.0, 0.0, 1.0) : vec3(1.0, 0.0, 0.0);
	float along = dot(place, axis);
	// A pixel's width on the wall, smooth over the whole of it.
	vec3 look = place - CAMERA_POSITION_WORLD;
	float reach = length(look);
	float pixel = reach * 2.0 / (abs(PROJECTION_MATRIX[1][1]) * VIEWPORT_SIZE.y);
	float pixel_along = pixel / max(abs(dot(look / reach, inward)), 0.02);

	bool flat_panel = place.y < dado || ribbed < 0.5;
	float wide = flat_panel ? 2.4 : sheet;
	float tall = flat_panel ? 10.0 : 6.4;
	vec2 cell = vec2(floor(along / wide), floor((place.y - dado) / tall));
	float tone = fract(sin(dot(cell, vec2(12.98, 78.23)) + abs(inward.x) * 3.0) * 43758.5);
	float broad = smoothstep(0.86, 0.98, texture(grain_map, vec2(along * 0.33, place.y * 0.018)).r);
	vec3 color = paint.rgb * mix(0.90, 1.10, tone) * mix(0.86, 1.08, broad);

	vec3 normal = inward;
	if (flat_panel) {
		color *= 0.78;
	} else {
		float seen = 1.0 - smoothstep(0.014, 0.085, pixel_along);
		float around = 6.28318 * (along - CROWN) / RIB;
		// From flat pans and crowns up close to a plain wave far off.
		float soft = mix(1.0, 0.62, seen);
		float x = clamp((cos(around) - 0.2 + soft) / (2.0 * soft), 0.0, 1.0);
		float height = x * x * (3.0 - 2.0 * x);
		float slope = -3.0 * x * (1.0 - x) / soft * sin(around) * 6.28318 / RIB * DEEP;
		normal = normalize(inward - axis * slope * 0.55 * seen);
		// Pans lie in the ribs' shade and hold the dust.
		color *= mix(0.80, mix(0.52, 1.08, height), seen);
	}
	color *= 1.0 - 0.45 * line(along, wide, 0.02, pixel_along);
	color *= 1.0 - 0.5 * line(place.y - dado, tall, 0.04, pixel);
	float screws = line(along + 0.095, RIB, 0.035, pixel_along) * line(place.y, 4.0, 0.035, pixel);
	color = mix(color, vec3(0.20, 0.25, 0.32), screws * 0.7);
	// Dirt thickens toward the floor.
	color *= mix(0.72, 1.0, smoothstep(0.0, 6.0, place.y));
	float low = 1.0 - smoothstep(plinth_height, plinth_height + pixel, place.y);
	color = mix(color, plinth.rgb * mix(0.9, 1.05, broad), low);
	ALBEDO = color;
	EMISSION = color * hall_light(place, normal);
	NORMAL = normalize((VIEW_MATRIX * vec4(normal, 0.0)).xyz);
	METALLIC = 0.0;
	SPECULAR = 0.35;
	ROUGHNESS = mix(0.62 - 0.08 * broad, 0.85, low);
}
