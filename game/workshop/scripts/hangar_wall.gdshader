shader_type spatial;
render_mode diffuse_burley, specular_schlick_ggx;

// Coil-coated steel sheet, and the flat panels below it. The ribs are real; this
// adds what a sheet wall has besides: one sheet a touch lighter than the next, laps,
// rows of screws on the rails, dark pans, streaks run down from laps and sills, and
// a satin coat that catches the lamps. Lines fade before they are thinner than a pixel.
uniform vec4 paint : source_color;
uniform vec4 plinth : source_color;
uniform float plinth_height = 1.0;
uniform float sheet = 1.2;
uniform float dado = 3.2;
uniform sampler2D grain_map : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
varying vec3 place;
varying vec3 facing;

float line(float at, float pitch, float width) {
	float pixel = max(fwidth(at), 0.0005);
	float off = abs(fract(at / pitch + 0.5) - 0.5) * pitch;
	return (1.0 - smoothstep(width * 0.5, width * 0.5 + pixel, off)) * (1.0 - smoothstep(width * 0.8, width * 5.0, pixel));
}

void vertex() {
	place = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	facing = abs(normalize((MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz));
}

void fragment() {
	bool long_wall = facing.x > facing.z;
	float along = long_wall ? place.z : place.x;
	bool flat_panel = place.y < dado;
	float wide = flat_panel ? 2.4 : sheet;
	float tall = flat_panel ? 10.0 : 6.4;
	vec2 cell = vec2(floor(along / wide), floor((place.y - dado) / tall));
	float tone = fract(sin(dot(cell, vec2(12.98, 78.23)) + facing.x * 3.0) * 43758.5);
	float broad = smoothstep(0.86, 0.98, texture(grain_map, vec2(along * 0.33, place.y * 0.018)).r);
	float fine = texture(grain_map, vec2(along, place.y) * 0.5).r;
	vec3 color = paint.rgb * mix(0.86, 1.12, tone) * mix(0.82, 1.10, broad);
	// Pans lie in the ribs' shade and hold the dust.
	color *= flat_panel ? 0.78 : mix(0.62, 1.05, COLOR.r);
	color *= 1.0 - 0.5 * line(along, wide, 0.014);
	color *= 1.0 - 0.55 * line(place.y - dado, tall, 0.03);
	float screws = line(along + 0.095, 0.4, 0.035) * line(place.y - 0.1, 2.0, 0.035);
	color = mix(color, vec3(0.45, 0.48, 0.52), screws * 0.8);
	// Dirt thickens toward the floor.
	color *= mix(0.72, 1.0, smoothstep(0.0, 6.0, place.y));
	float pixel = max(fwidth(place.y), 0.0005);
	float low = 1.0 - smoothstep(plinth_height, plinth_height + pixel, place.y);
	ALBEDO = mix(color, plinth.rgb * mix(0.9, 1.05, broad), low);
	METALLIC = mix(0.35, 0.0, low);
	ROUGHNESS = mix(clamp(0.40 + (0.95 - fine) * 1.3 + (1.0 - broad) * 0.12, 0.3, 0.8), 0.85, low);
}
