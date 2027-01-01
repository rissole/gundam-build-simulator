extends RefCounted
## The two grippable plugs of a single inventory item. Until the second
## click the item is still in hand or hanging loose at the first socket.
## Only the existing slot installation owns the finished run.
const Refusal = preload("res://scripts/refusal.gd")
const DockLine = preload("res://scripts/dock_line.gd")
const Drape = preload("res://scripts/cable_drape.gd")
var game: Node
var uid := ""
var first := ""
var other := ""
var length := 0.0
var rope: MeshInstance3D
var tip: MeshInstance3D
var fixed: MeshInstance3D
var drape: Drape
var coils := {}

## Attached stock stays on the fitting even when the player parks its loose end.
static func connected(workshop: Node, item: String) -> bool:
	if item.is_empty() or workshop.get("components") == null:return false
	var run = workshop.components.get("cable")
	return run != null and run.uid == item

func lines() -> Node:return game.equipment.get_equipment("line_couplings")
func point(socket: String) -> Vector3:
	var node: Dictionary = lines().nodes[socket]
	var aim: Vector3 = AssemblyRuntime.vec(lines().specs[socket].socket_aim)
	return node.root.global_transform*(node.into*aim)

func plug(socket: String) -> MeshInstance3D:return lines().nodes[socket].end

func refusal(target: Dictionary, spec: Dictionary) -> String:
	var socket: String = target.get("socket","")
	if socket not in spec.cable_ends:return Refusal.AIM
	if socket == first:return Refusal.FITTED
	if not first.is_empty() and (socket != other or uid != game.model.held_item()):return Refusal.WRONG_PLACE
	return ""

func _piece(mesh: Mesh) -> MeshInstance3D:
	var result := MeshInstance3D.new()
	result.mesh = mesh
	game.add_child(result)
	return result

func start(item: String, socket: String) -> void:
	uid = item
	first = socket
	var spec: Dictionary = lines().specs[first]
	var ends: Array = game.model.slot_definition(spec.owner,spec.slot).cable_ends
	other = ends[1] if ends[0] == first else ends[0]
	length = game.model.definitions.parts[game.model.items[uid].kind].rolled
	drape = Drape.new()
	rope = _piece(drape.mesh)
	rope.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	fixed = _piece(plug(first).mesh)
	fixed.global_transform = plug(first).global_transform
	tip = _piece(plug(other).mesh)
	tip.hide()
	coils = {1:DockLine.rolled(length/3.0),2:DockLine.rolled(2.0*length/3.0),3:DockLine.rolled(length)}

func finish() -> void:
	for piece in [tip,fixed,rope]:piece.queue_free()
	first = ""
	other = ""
	uid = ""
	drape = null
	coils.clear()

## Releasing the loose end leaves the coil hanging on the same socket.
## Follow the work if the rig moves. Nothing on the line pushes equipment.
func _rest() -> Transform3D:
	var root: Node3D = lines().nodes[first].root
	var basis := root.global_basis
	return Transform3D(basis,point(first)+basis*Vector3(.14,0,.14))

func park(body: WorkshopPart) -> void:
	body.stand_still(_rest())
	body.collision_layer = 0
	body.collision_mask = 0
	_show_coil(body,3)
	tip.hide()

func resume(body: WorkshopPart) -> void:
	body.collision_layer = PhysicsLayers.LOOSE_PARTS
	body.collision_mask = game.WORLD_MASK

func restore(saved: Variant) -> void:
	if not saved is Dictionary or not saved.get("socket") is String or not saved.get("uid") is String:return
	var machine := lines()
	if machine == null or not machine.specs.has(saved.socket):return
	var grip: Dictionary = machine.specs[saved.socket]
	var slot: Dictionary = game.model.slot_definition(grip.owner,grip.slot)
	if saved.socket not in slot.get("cable_ends",[]) or machine.fitted(saved.socket):return
	var item: Dictionary = game.model.items.get(saved.uid,{})
	if item.get("kind") != slot.accepts or item.get("location") != "bin":return
	if not game.model.carry_item(saved.uid).is_empty():return
	game.model.release_item()
	game._spawn_loose(saved.uid)
	start(saved.uid,saved.socket)
	park(game.loose[uid])

func _show_coil(body: WorkshopPart, turns: int) -> void:
	var visual: MeshInstance3D = body.get_child(0)
	visual.visible = turns > 0
	if turns > 0:visual.mesh = coils[turns]

func physics(delta: float) -> void:
	var body: WorkshopPart = game.loose.get(uid)
	if body == null and game.model.held_item() == uid:body = game.components.held_body
	if not is_instance_valid(body) or body.uid != uid:return
	fixed.global_transform = plug(first).global_transform
	var start_at: Vector3 = fixed.global_transform*fixed.mesh.get_aabb().get_center()
	# Past the player's reach plus the paid-out length, leave the free
	# coil on the fitting. Walking back and taking it uses ordinary E.
	if body.held and start_at.distance_to(game.camera.global_position) > length+game.REACH:
		game.components.drop()
	if not body.held:body.global_transform = _rest()
	var end_at := body.global_position
	var ready: bool = body.held and game.target.get("socket") == other and game.ghost.visible and game.ghost_material.albedo_color == game.SNAP_READY_COLOR
	if ready:
		var end_plug := plug(other)
		end_at = end_plug.global_transform*end_plug.mesh.get_aabb().get_center()
	else:
		end_at = start_at+(end_at-start_at).limit_length(length)
	var span := start_at.distance_to(end_at)
	var turns := roundi(3.0*maxf(0.0,length-span-.14)/length) if body.held else 3
	_show_coil(body,turns)
	if turns > 0:
		end_at += body.global_basis.x*(length/(3*TAU))
	tip.visible = body.held and not ready
	if tip.visible:
		tip.global_transform = Transform3D(body.global_basis,end_at-body.global_basis*tip.mesh.get_aabb().get_center())
	drape.update(start_at,end_at,length,game.get_world_3d().direct_space_state,body.get_rid(),delta)
