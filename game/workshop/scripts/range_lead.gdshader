shader_type spatial;
// Mast coordinates relative to the pin. Keep the socket end still while the
// straight run rides the mast. The bow uses the drawing's cubic centre line.
uniform vec3 hinge;
uniform float swing;
uniform float handle;
uniform float home_handle;

vec2 curve(float t, float k, vec2 axis) {
	float u = 1.0-t;
	vec2 bottom = vec2(-0.0195, 0.05);
	vec2 top = 0.0705*axis;
	return u*u*u*bottom + 3.0*u*u*t*(bottom+vec2(k,0.0))
		+ 3.0*u*t*t*(top-k*axis) + t*t*t*top;
}

void vertex() {
	vec2 p = VERTEX.yz-hinge.yz;
	float c = cos(swing);
	float s = sin(swing);
	mat2 back = mat2(vec2(c,-s),vec2(s,c));
	if (p.x < 0.0705) {
		float lo = 0.0;
		float hi = 1.0;
		for (int i=0; i<9; i++) {
			float t = (lo+hi)*0.5;
			if (curve(t, home_handle, vec2(1.0,0.0)).x < p.x) lo = t;
			else hi = t;
		}
		float t = 0.5*(lo+hi);
		vec2 home = curve(t,home_handle,vec2(1.0,0.0));
		vec2 bent = curve(t,handle,vec2(c,s));
		VERTEX.yz += back*bent-home;
	}
}

void fragment() {
	ALBEDO = vec3(0.022,0.108,0.073);
	ROUGHNESS = 0.5;
}
