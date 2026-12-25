shader_type spatial;
render_mode diffuse_burley, specular_schlick_ggx;

// The hall's walls: large quiet painted panels with thin joints and a dark
// plinth. Under soft even light a normal map alone says nothing, so the joints
// are drawn into the paint, each fading out before it is thinner than a pixel.
// The paint is brightest at the window band, a little deeper toward the floor.
uniform vec4 paint : source_color = vec4(0.90, 0.895, 0.89, 1.0);
uniform vec4 plinth : source_color = vec4(0.42, 0.425, 0.44, 1.0);
uniform float plinth_height = 0.8;
uniform float panel = 4.0;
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
	float shade = groove(along, panel, 0.022, 0.40);
	float height = mix(0.82, 1.06, smoothstep(0.0, window_height, place.y));
	float pixel = max(fwidth(place.y), 0.0005);
	float low = 1.0 - smoothstep(plinth_height, plinth_height + pixel, place.y);
	ALBEDO = mix(paint.rgb * height * (1.0 - shade), plinth.rgb, low);
	ROUGHNESS = 0.85;
}
