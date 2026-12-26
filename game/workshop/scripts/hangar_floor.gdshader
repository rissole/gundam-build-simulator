shader_type spatial;
render_mode diffuse_burley, specular_schlick_ggx;
#include "res://scripts/hangar_light.gdshaderinc"

// Sealed concrete in poured slabs. Its satin coat carries each high lamp as a long soft
// streak below it, and the high windows as a cool band: a real floor's, drawn from the
// lamps' places. The engine's own reflections stay tight round a lamp's pool, and miss
// whatever is above the picture. Streaks are pale and weak, never a cue's amber.
uniform vec4 paint : source_color;
uniform vec4 lamp : source_color;
uniform vec4 sky : source_color;
uniform float streak = 0.1;
uniform float window = 0.03;
uniform sampler2D grain_map : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D cloud_map : filter_linear_mipmap_anisotropic, repeat_enable;
// Three rows of five lamps: the first one's x and z, the steps between, one height.
uniform vec4 lamps;
uniform float lamp_height = 24.0;
varying vec3 place;
varying float up;

void vertex() {
	place = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	up = NORMAL.y;
}

// How bright something `rise` above the floor shows at a slope of `down`: longest
// toward the eye, as a satin coat smears it.
float smear(float down, float rise) {
	float off = log2(max(down, 0.001) / (rise * 0.42));
	return exp(-off * off * 1.5);
}

void fragment() {
	vec2 slab = floor((place.xz + vec2(14.0, 9.0)) / 4.0);
	float tone = fract(sin(dot(slab, vec2(12.98, 78.23))) * 43758.5);
	float cloud = texture(cloud_map, place.xz / 11.0).r;
	vec3 color = paint.rgb * texture(grain_map, place.xz / 4.0).rgb * mix(0.92, 1.07, tone);
	// Wear is faint and wide, and the polish even: patches of gloss look like dirt here.
	float wear = smoothstep(0.35, 0.9, cloud);
	color *= mix(0.97, 1.04, wear);
	float fine = smoothstep(0.94, 0.99, texture(grain_map, place.xz * vec2(0.9, 0.7)).r);

	vec3 eye = CAMERA_POSITION_WORLD;
	vec2 ahead = place.xz - eye.xz;
	float run = max(length(ahead), 0.05);
	vec2 way = ahead / run;
	float tall = eye.y - place.y;
	float down = tall / run;
	float light = 0.0;
	for (int i = 0; i < 15; i++) {
		vec2 to = lamps.xy + lamps.zw * vec2(float(i / 5), float(i % 5)) - eye.xz;
		float away = max(length(to), 0.1);
		float front = dot(to, way) / away;
		float side = (to.x * way.y - to.y * way.x) / away;
		// They all run to the player's own feet: within two metres they spread out and fade.
		float width = 0.018 + 0.38 / away;
		float spread = length(vec2(width, 0.4 / (run * run)));
		light += step(0.0, front) * exp(-side * side / (spread * spread)) * width / spread * smoothstep(4.0, 12.0, away) * smear(down, (lamp_height + tall) / away);
	}
	// The windows run along both long walls: find the pane this line of sight mirrors.
	float wall = way.x > 0.0 ? 25.85 : -13.85;
	float far = (wall - eye.x) / (abs(way.x) < 0.02 ? 0.02 * sign(way.x + 0.0001) : way.x);
	float pane = eye.z + way.y * far;
	float glass = smoothstep(-9.5, -6.0, pane) * (1.0 - smoothstep(36.0, 39.5, pane)) * (0.7 + 0.3 * cos(pane * 1.5708));
	glass *= smear(down, (19.3 + tall) / max(far, 1.0)) * smoothstep(3.0, 8.0, far);

	ALBEDO = color;
	vec3 mirrored = (to_light(lamp.rgb) * light * streak + to_light(sky.rgb) * glass * window) * mix(0.82, 1.08, fine);
	EMISSION = up > 0.5 ? over(color, mirrored, 1.07) : vec3(0.0);
	SPECULAR = 0.3;
	ROUGHNESS = 0.28 + 0.04 * wear;
}
