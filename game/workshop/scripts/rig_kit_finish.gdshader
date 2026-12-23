shader_type spatial;
render_mode diffuse_burley, specular_schlick_ggx;

// One material for every rig kit model (rig_kit.gd). A model's palette
// materials are folded into vertex colour when it loads: RGB is the paint
// colour (sRGB), alpha the finish: 0 coated paint, 0.5 rubber and grips,
// 1 bare steel. The grain is the hangar's, laid on metric coordinates taken
// from the model's own space, so it rides a moving part.
uniform sampler2D grain_map : filter_linear_mipmap, repeat_enable;
uniform sampler2D rough_map : filter_linear_mipmap, repeat_enable;
varying vec3 model_position;
varying vec3 model_normal;

void vertex() {
	model_position = VERTEX;
	model_normal = NORMAL;
}

void fragment() {
	vec3 facing = abs(model_normal);
	vec2 metric = facing.x > facing.y && facing.x > facing.z ? model_position.zy : (facing.y > facing.z ? model_position.xz : model_position.xy);
	float grain = texture(grain_map, metric / 1.5).r;
	float rough = texture(rough_map, metric / 1.5).r;
	vec3 paint = mix(COLOR.rgb / 12.92, pow((COLOR.rgb + 0.055) / 1.055, vec3(2.4)), step(0.04045, COLOR.rgb));
	float steel = step(0.75, COLOR.a);
	float soft = step(0.25, COLOR.a) * (1.0 - steel);
	ALBEDO = paint * mix(0.84, 1.04, grain);
	METALLIC = steel * 0.72;
	ROUGHNESS = mix(mix(clamp(0.43 + rough * 0.38, 0.43, 0.87), 0.9, soft), mix(0.34, 0.55, rough), steel);
}
