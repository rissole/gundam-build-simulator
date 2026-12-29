extends "res://tests/kit/harness.gd"
const Masks = preload("res://scripts/render_masks.gd")

class Recorder:
	var target: VisualInstance3D
	var property: StringName
	var calls := []
	func instance_set_visible(rid: RID, visible: bool) -> void:
		calls.append([rid,visible,target.get(property),target.visible])

func _initialize() -> void:run.call_deferred()

func run() -> void:
	for target in [MeshInstance3D.new(),MultiMeshInstance3D.new(),SpotLight3D.new()]:
		var recorder := Recorder.new()
		recorder.target = target
		var light := target is Light3D
		recorder.property = &"light_cull_mask" if light else &"layers"
		var change := Masks.set_light_mask if light else Masks.set_layers
		var label: String = target.get_class()
		var rid: RID = target.get_instance()
		change.call(target,7,recorder)
		expect(target.get(recorder.property)==7 and recorder.calls.is_empty(),label+" detached")
		var parent := Node3D.new()
		root.add_child(parent)
		parent.add_child(target)
		var outline := Node3D.new()
		target.add_child(outline)
		var changes := []
		outline.visibility_changed.connect(func():changes.append(true))
		change.call(target,7,recorder)
		expect(recorder.calls.is_empty(),label+" unchanged")
		change.call(target,0,recorder)
		expect(recorder.calls==[[rid,false,7,true],[rid,true,0,true]],label+" withdraw before write and restore after")
		expect(changes.is_empty() and outline.is_visible_in_tree(),label+" outline never hidden")
		parent.hide()
		recorder.calls.clear()
		change.call(target,5,recorder)
		expect(recorder.calls==[[rid,false,0,true],[rid,false,5,true]],label+" respect hidden ancestor")
		parent.free()
	var passed := checks.all(func(c):return c.passed)
	print("RENDER_MASKS ","PASS " if passed else "FAIL ",checks.size()," checks")
	quit(0 if passed else 1)
