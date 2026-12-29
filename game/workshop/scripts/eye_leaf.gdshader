shader_type spatial;
render_mode cull_disabled;

// Each blade pivots off-centre. Its curved inner lip catches light from
// the middle glass. The actual steel mesh masks the glass at every angle.
varying vec2 local;
void vertex() {
	local = VERTEX.xy;
}
void fragment() {
	float rim = 1.0 - smoothstep(0.08,0.48,abs(dot(NORMAL,VIEW)));
	float bevel = 1.0 - smoothstep(0.00025,0.00125,abs(length(local+vec2(0.0199,0.0141))-0.0265));
	ALBEDO = vec3(0.042,0.045,0.055);
	METALLIC = 0.55;
	ROUGHNESS = 0.32;
	EMISSION = vec3(1.0,0.39,0.055)*(0.045 + max(rim,bevel)*0.75);
}
