shader_type spatial;
uniform sampler2D sheet : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
void vertex() {
	UV = INSTANCE_CUSTOM.xy + UV * INSTANCE_CUSTOM.zw;
}
void fragment() {
	ALBEDO = texture(sheet, UV).rgb;
	ROUGHNESS = 0.74;
	SPECULAR = 0.22;
}
