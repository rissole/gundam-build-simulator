shader_type spatial;
render_mode diffuse_burley, specular_schlick_ggx;

// The hall's painted wall sheets. Under soft even light a normal map alone
// says nothing, so the ribs, sheet joints and laps are drawn into the paint,
// each fading out before it is thinner than a pixel. The paint is brightest at
// the window band and a little deeper toward the floor.
uniform vec4 paint : source_color = vec4(0.91, 0.91, 0.905, 1.0);
uniform float rib_pitch = 0.6;
uniform float sheet = 4.8;
uniform float lap = 5.4;
uniform float window_height = 17.0;
varying vec3 place;
varying vec3 facing;

// Darkness of a groove of `width` metres repeated every `pitch` metres.
float groove(float at, float pitch, float width, float depth) {
	float pixel = max(fwidth(at), 0.0005);
	float off = abs(fract(at / pitch + 0.5) - 0.5) * pitch;
	float line = 1.0 - smoothstep(width * 0.5, width * 0.5 + pixel, off);
	return line * depth * (1.0 - smoothstep(pitch * 0.15, pitch * 0.45, pixel));
}

void vertex() {
	place = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	facing = abs(normalize((MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz));
}

void fragment() {
	float along = facing.x > facing.z ? place.z : place.x;
	float shade = groove(along, rib_pitch, 0.09, 0.16);
	shade = max(shade, groove(along, sheet, 0.035, 0.34));
	shade = max(shade, groove(place.y, lap, 0.035, 0.30));
	float height = mix(0.80, 1.06, smoothstep(0.0, window_height, place.y));
	ALBEDO = paint.rgb * height * (1.0 - shade);
	ROUGHNESS = 0.85;
}
