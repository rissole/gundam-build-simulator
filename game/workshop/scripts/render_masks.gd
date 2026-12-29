extends RefCounted
## Godot 4.7.2 Forward+ can leave stale light pairs when a live mask
## changes (#121989). Withdraw the instance under its OLD mask and restore
## it synchronously. Hiding the node would also hide its outline children.

static func set_layers(visual: VisualInstance3D, mask: int, server = RenderingServer) -> void:
	if visual.layers != mask:
		_change(visual,&"layers",mask,server)

static func set_light_mask(light: Light3D, mask: int, server = RenderingServer) -> void:
	if light.light_cull_mask != mask:
		_change(light,&"light_cull_mask",mask,server)

static func _change(visual: VisualInstance3D, property: StringName, mask: int, server) -> void:
	var live := visual.is_inside_tree()
	if live:server.instance_set_visible(visual.get_instance(),false)
	visual.set(property,mask)
	if live:server.instance_set_visible(visual.get_instance(),visual.is_visible_in_tree())
