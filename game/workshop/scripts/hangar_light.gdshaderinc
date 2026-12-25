// Light that only the hall's own steel gets, worked out where it lands: high lamps
// that rake down the walls, and the low sun. No lamp has a hard cone here and no bar
// a broken shadow, it costs no shadow map, and the browser draws the same.
const vec3 LAMP_TINT = vec3(1.0, 0.94, 0.84);
const vec3 SUN_TINT = vec3(1.0, 0.95, 0.86);
// The browser's renderer hands a shader its colours as painted and adds light to them
// as shown, where the normal one works in light itself: the same sum comes out with
// twice the contrast there. Work in light, and hand each renderer what it expects.
#if CURRENT_RENDERER == RENDERER_COMPATIBILITY
vec3 to_light(vec3 shown) { return pow(max(shown, vec3(0.0)), vec3(2.2)); }
vec3 to_shown(vec3 light) { return pow(max(light, vec3(0.0)), vec3(0.4545)); }
// What to emit over a surface painted `base` to add `extra` light to it. `lit` is how
// much of its paint the hall's own fill already shows there, by comparing pictures.
vec3 over(vec3 base, vec3 extra, float lit) { return to_shown(to_light(base) * 1.15 + extra) - base * lit; }
#else
vec3 to_light(vec3 shown) { return shown; }
vec3 to_shown(vec3 light) { return light; }
vec3 over(vec3 base, vec3 extra, float lit) { return extra; }
#endif

// Lamps over the walls, x and z. West, east, north, south.
const vec2 RAKES[10] = {vec2(-11.0, -3.0), vec2(-11.0, 14.5), vec2(-11.0, 32.6), vec2(23.0, 5.5), vec2(23.0, 23.6),
	vec2(-6.0, 36.0), vec2(13.0, 36.0), vec2(-3.0, -6.0), vec2(8.2, -6.0), vec2(15.8, -6.0)};

// `near` and `far` are the lit and unlit side of an edge `soft` metres wide.
float shaft(float across, float pitch, float offset, float seed) {
	float at = (across - offset) / pitch;
	float off = abs(fract(at) - 0.5) * pitch;
	float strength = mix(0.35, 1.0, fract(sin(floor(at) * 12.98 + seed) * 43758.5));
	float bars = 1.0 - 0.4 * (1.0 - smoothstep(0.0, 0.34, abs(fract(across / 1.45) - 0.5) * 1.45));
	return (1.0 - smoothstep(1.0, 2.7, off)) * strength * bars;
}

vec3 hall_light(vec3 place, vec3 normal) {
	float rake = 0.0;
	for (int i = 0; i < 10; i++) {
		vec3 to = vec3(RAKES[i].x, 23.0, RAKES[i].y) - place;
		float beside = dot(to.xz, to.xz);
		rake += max(dot(normal, normalize(to)), 0.0) * exp(-beside / 34.0);
	}
	// Brightest at two thirds of the wall's height, dying away to the floor and the roof.
	rake *= smoothstep(1.0, 14.0, place.y) * (1.0 - smoothstep(15.0, 24.0, place.y));
	// The sun comes down from the west and south, so a bar's shadow slants on the
	// walls it meets: the east wall and the door's.
	float sun = 0.0;
	if (place.x > 23.6) {
		sun = shaft(place.z + place.y, 9.4, 1.2, 0.3) * smoothstep(3.5, 9.0, place.y) * (1.0 - smoothstep(13.5, 17.2, place.y));
	} else if (place.z > 36.6) {
		sun = shaft(place.x + place.y, 10.6, 0.1, 4.1) * smoothstep(3.0, 9.0, place.y) * (1.0 - smoothstep(14.0, 20.0, place.y));
	}
	sun *= max(dot(normal, vec3(-0.577, 0.577, -0.577)), 0.0);
	return LAMP_TINT * rake * 2.2 + SUN_TINT * sun * 7.0;
}
