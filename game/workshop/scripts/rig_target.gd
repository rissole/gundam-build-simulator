extends Node3D
## Visual-only target for one active payload. Construct with the shared runtime,
## parent outside the carried assembly, then show_target(id, world_pose) while
## jogging and clear() at rest. No processing, collision, or target registration.
## A model change (or explicit invalidate after articulation) rebuilds on next use.
const GLOW = preload("res://scripts/manual_cue_glow.gdshader")
const READY_COLOR = Color("73d995")
## A ghost target's look: cyan "move here", then a bright, saturated green and a
## stronger glow once the next press will act, so it can't be mistaken for cyan.
const GHOST_COLOR = Color("80cdd9")
const GHOST_READY_COLOR = Color(0.25,1.0,0.3)

static func show_ready(glow: ShaderMaterial, ready: bool) -> void:
	glow.set_shader_parameter("glow_color",GHOST_READY_COLOR if ready else GHOST_COLOR)
	glow.set_shader_parameter("brightness",1.5 if ready else .85)
	glow.set_shader_parameter("bright_alpha",.34 if ready else .18)
	glow.set_shader_parameter("rim_alpha",.30 if ready else .10)
const ADJUST_COLOR = Color("edc378")
var runtime: AssemblyRuntime
var assembly_id = ""
var _dirty = true
var material = ShaderMaterial.new()
## Bumped when the copies are rebuilt or a copied mesh resource changes.
var _revision := 0
var _bounds_key: Array = []
var _bounds: Variant = null

func _init(shared: AssemblyRuntime) -> void:
	runtime = shared
	material.shader = GLOW
	material.set_shader_parameter("glow_color",GHOST_COLOR)
	material.set_shader_parameter("brightness",.85)
	material.set_shader_parameter("dim_alpha",.06)
	material.set_shader_parameter("bright_alpha",.18)
	material.set_shader_parameter("rim_alpha",.10)
	runtime.model.changed.connect(invalidate)
	visible = false

func invalidate() -> void:
	_dirty = true
	# Never leave an obsolete payload silhouette on screen after an undo/mount.
	clear()

## A machine keeps updating its pose while the hand cannot reach it.
var _requested := false
var _accessible := true

## Access can hide a valid target without cancelling the machine's request.
func requested() -> bool:return _requested

func stroke_access(accessible: bool) -> void:
	_accessible = accessible
	visible = _requested and _accessible

func _show_if_accessible(wanted: bool) -> void:
	_requested = wanted
	visible = wanted and _accessible

func clear() -> void:
	_show_if_accessible(false)

func show_target(id: String, target: Transform3D) -> void:
	if not is_instance_valid(runtime.node(id)):
		clear()
		return
	if id != assembly_id or _dirty:
		for child in get_children():child.free()
		assembly_id = id
		# Copy meshes only, including mounted children and captive brace hardware.
		# Skip renderer proxies/outlines; batching keeps the originals at layer 0.
		_copy_meshes(runtime.node(id),runtime.node(id).global_transform.affine_inverse())
		_dirty = false
		_revision += 1
	# Jogging re-sends the same pose most ticks; re-setting it would re-dirty
	# every copied mesh.
	if global_transform != target:global_transform = target
	_show_if_accessible(get_child_count() > 0)

## The same ghost for a machine part (a prop pad, a carriage) at its next stop.
func show_node(node: Node3D, key: String, target: Transform3D) -> void:
	if not is_instance_valid(node):
		clear()
		return
	if key != assembly_id or _dirty:
		for child in get_children():child.free()
		assembly_id = key
		_copy_meshes(node,node.global_transform.affine_inverse())
		_dirty = false
		_revision += 1
	if global_transform != target:global_transform = target
	_show_if_accessible(get_child_count() > 0)

## Several parts of a machine at once, each at its own target: a rig at its next
## stop with what it carries. `parts` is [{node, pose}], where each node will
## stand (`without`: a node under it left out, moving on its own); `key` names
## the list, and a new one copies the parts again.
func show_parts(parts: Array, key: String) -> void:
	if key != assembly_id or _dirty:
		for child in get_children():child.free()
		assembly_id = key
		for part in parts:
			var holder := Node3D.new();add_child(holder)
			_copy_meshes(part.node,part.node.global_transform.affine_inverse(),holder,part.get("without"))
		_dirty = false
		_revision += 1
	if global_transform != Transform3D.IDENTITY:global_transform = Transform3D.IDENTITY
	for i in parts.size():
		var holder: Node3D = get_child(i)
		if holder.transform == parts[i].pose:continue
		holder.transform = parts[i].pose
		_revision += 1
	_show_if_accessible(not parts.is_empty())

## ManualCueMarker.bounds_of(self), reused while this ghost's pose, copies and
## their mesh resources are unchanged (a payload ghost has ~1,000 copies).
func bounds() -> Variant:
	if not is_visible_in_tree():return null
	var key: Array = [global_transform,_revision,get_child_count()]
	if key != _bounds_key:
		_bounds = preload("res://scripts/manual_cue_marker.gd").bounds_of(self)
		_bounds_key = key
	return _bounds

func _mesh_changed() -> void:
	_revision += 1

func _copy_meshes(node: Node, inverse: Transform3D, into: Node3D = self, without: Node = null) -> void:
	# Visual-only models (visual_models.gd) stay out of the ghost.
	if node.has_meta("assembly_render_proxy") or node.has_meta("pickup_outline") or node.has_meta("visual_only"):return
	if node == without or node is Node3D and not node.is_visible_in_tree():return
	if node is MeshInstance3D and node.mesh != null:
		var copy = MeshInstance3D.new()
		copy.mesh = node.mesh
		# Captive hardware (brace boxes) resizes its shared mesh in place.
		if not node.mesh.changed.is_connected(_mesh_changed):node.mesh.changed.connect(_mesh_changed)
		copy.material_override = material
		copy.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		into.add_child(copy)
		copy.transform = inverse*node.global_transform
	for child in node.get_children():_copy_meshes(child,inverse,into,without)

## Deltas are target minus current, in the supplied display unit. Each record is
## {label, delta, tolerance, unit?}; order is the caller's panel axis order.
## Label3D has one color per label: use rows[i].text / rows[i].color for separate
## axis labels; text is the joined plain-text fallback. Empty/invalid input never
## grants SEAT. Controllers still own support/interlock checks and the commit.
static func axis_readout(axes: Array) -> Dictionary:
	var rows: Array[Dictionary] = []
	var captions = PackedStringArray()
	var all_in_tolerance = not axes.is_empty()
	for axis in axes:
		var delta: float = axis.delta
		var tolerance: float = axis.tolerance
		var valid = is_finite(delta) and is_finite(tolerance) and tolerance >= 0
		var ready = valid and absf(delta) <= tolerance
		all_in_tolerance = all_in_tolerance and ready
		var value = "%+.2f" % (0.0 if is_zero_approx(delta) else delta) if valid else "—"
		var caption = "%s %s%s" % [axis.label,value,axis.get("unit","")]
		rows.append({"text":caption,"in_tolerance":ready,"color":READY_COLOR if ready else ADJUST_COLOR})
		captions.append(caption)
	return {"text":"  ".join(captions),"rows":rows,"all_in_tolerance":all_in_tolerance}
