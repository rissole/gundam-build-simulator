shader_type spatial;
render_mode unshaded;
#include "res://scripts/hangar_light.gdshaderinc"

// Coil-coated steel sheet down to the kerb, and the deep aisles' flat panels. The mesh gives the ribs
// their outline up close; this rounds them, with a lit side, a dark side and a glint
// down each crown. The shading is averaged over a pixel's width, so ribs stay crisp
// without shimmer until one is about two pixels wide, and only then fade to one blue.
// Little of the hall's fill reaches a wall: dark until a lamp or the sun lands on it.
// Only for the second, object-ID frame of the hall-front colour check.
uniform bool wall_mask = false;
uniform vec4 paint : source_color;
uniform vec4 plinth : source_color;
uniform float plinth_height = 0.5;
uniform float sheet = 1.2;
uniform sampler2D grain_map : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
// The sheet of hangar_shell.gd: rib to rib, how deep, and where a crown's middle is.
const float RIB = 0.4;
const float DEEP = 0.08;
const float CROWN = 0.295;
// From flat pans and crowns, 0.6, to a plain wave, 1.
const float SOFT = 0.7;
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

	bool flat_panel = ribbed < 0.5;
	float wide = flat_panel ? 2.4 : sheet;
	float tall = flat_panel ? 10.0 : 6.4;
	vec2 cell = vec2(floor(along / wide), floor((place.y - plinth_height) / tall));
	float tone = fract(sin(dot(cell, vec2(12.98, 78.23)) + abs(inward.x) * 3.0) * 43758.5);
	float broad = smoothstep(0.86, 0.98, texture(grain_map, vec2(along * 0.33, place.y * 0.018)).r);
	vec3 color = to_light(paint.rgb) * mix(0.95, 1.05, tone) * mix(0.94, 1.03, broad);

	vec3 normal = inward;
	float glint = 0.0;
	if (flat_panel) {
		color *= 0.6;
	} else {
		float height = 0.0;
		float slope = 0.0;
		for (int i = 0; i < 4; i++) {
			float turn = (along - CROWN) / RIB + (float(i) - 1.5) * 0.25 * pixel_along / RIB;
			float x = clamp((cos(6.28318 * turn) - 0.2 + SOFT) / (2.0 * SOFT), 0.0, 1.0);
			height += x * x * (3.0 - 2.0 * x) * 0.25;
			slope -= 1.5 * x * (1.0 - x) * sin(6.28318 * turn);
			float off = (fract(turn + 0.44) - 0.5) / 0.07;
			glint += exp(-off * off) * 0.25;
		}
		float seen = 1.0 - smoothstep(0.13, 0.22, pixel_along);
		height = mix(0.45, height, seen);
		slope *= seen;
		// No two ribs hold the light quite alike.
		float rib = floor((along - CROWN) / RIB + 0.5);
		float whole = fract(sin(rib * 127.1) * 43758.5);
		float part = fract(sin(rib * 311.7 + cell.y * 74.7) * 43758.5);
		glint = mix(0.12, glint * mix(0.2, 1.8, part), seen);
		normal = normalize(inward - axis * slope * 0.5);
		// Pans lie in the ribs' shade and hold the dust.
		color *= mix(0.64, 1.0, height) * (1.0 + 0.09 * slope);
		color *= 1.0 + (whole * 0.6 + part * 0.4 - 0.5) * 0.16 * seen;
	}
	color *= 1.0 - 0.45 * line(along, wide, 0.02, pixel_along);
	color *= 1.0 - 0.5 * line(place.y - plinth_height, tall, 0.04, pixel);
	float screws = line(along + 0.095, RIB, 0.035, pixel_along) * line(place.y, 4.0, 0.035, pixel);
	color = mix(color, vec3(0.11, 0.14, 0.17), screws * 0.7);
	// Dirt thickens toward the floor.
	color *= mix(0.8, 1.0, smoothstep(0.0, 6.0, place.y));
	float low = 1.0 - smoothstep(plinth_height, plinth_height + pixel, place.y);
	color = mix(color, to_light(plinth.rgb) * mix(0.9, 1.05, broad), low);
	// Only the cladding uses this light balance. Keep the hall's sky,
	// windows and reflection probes off the paint to avoid a second blue wash.
	float fill = mix(0.64, 0.43, smoothstep(15.0, 23.0, place.y));
	float wash = dot(hall_light(place, normal), vec3(0.30, 0.59, 0.11));
	float lit = wash / (wash + 1.2);
	vec3 steel = color * (fill + 1.06 * lit);
	steel += vec3(0.0015 + 0.009 * lit + glint * (0.001 + 0.003 * lit));
	ALBEDO = to_shown(steel);
	if (wall_mask) {
		ALBEDO = lit > 0.20 ? vec3(1.0, 0.0, 1.0) : vec3(0.0, 1.0, 0.0);
	}
}
