extends WorkshopEquipment
## Ready-made equipment. The seat is the common datum of all Head A exports.
const Core = preload("res://scripts/core_parts.gd")
var base: StaticBody3D

func setup(workshop: Node) -> void:
	game = workshop
	equipment_id = "head_stand"
	game.model.changed.connect(_sync)
	_sync()

# The bench takes the floor space vacated by the chest armour racks.
# Both covers must be fitted. The manual also waits for the restraints.
static func available(model: AssemblyModel) -> bool:
	return model.milestone("chest_base","left_pauldron_closed") and model.milestone("chest_base","right_pauldron_closed")

func _sync() -> void:
	if not game.model.assemblies.has("head_frame"):return
	var ready := available(game.model)
	if base == null:
		if not ready:return
		position = game.runtime.node("head_frame").global_position
		base = StaticBody3D.new()
		base.name = "HeadStand"
		add_child(base)
		for page in Core.data(Core.EYE).stand:
			for uid in page.slots:
				var part := MeshInstance3D.new()
				part.name = uid
				part.mesh = Core.mesh(uid)
				part.transform = Core.seat(uid)
				base.add_child(part)
		_box(Vector3(1.30,.012,1.30),-.744)
		_box(Vector3(.90,.07,.90),-.703)
		_box(Vector3(.67,.598,.67),-.369)
		_cylinder(.44,.07,-.035)
		_cylinder(.16,.18,.09)
	base.visible = ready
	base.collision_layer = PhysicsLayers.WORLD if ready else 0

func _box(size: Vector3, y: float) -> void:
	var shape := BoxShape3D.new()
	shape.size = size
	_solid(shape,y)

func _cylinder(radius: float, height: float, y: float) -> void:
	var shape := CylinderShape3D.new()
	shape.radius = radius
	shape.height = height
	_solid(shape,y)

func _solid(shape: Shape3D, y: float) -> void:
	var solid := CollisionShape3D.new()
	solid.shape = shape
	solid.position.y = y
	base.add_child(solid)
