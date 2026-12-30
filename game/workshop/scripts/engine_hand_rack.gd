extends Node3D
## The shelves for the thrust frame's pieces of 40 to 60 kg, carried in both hands: its beams and the
## barrels' halves (models/rigs/engine-racks, numbers from tools/engine_stands.py). A number is one bin
## (part_storage.gd), at the next piece to go; the first engine's lie on the upper shelf.
const RigKit = preload("res://scripts/rig_kit.gd")
const Signs = preload("res://scripts/primitives.gd")
const Layout = preload("res://scripts/hangar_layout.gd")
## Its cards are printed with aisle 8's, but that sign lamp must not light for these (pick_lights.gd).
const SHEET := "booster_engines"
const SECTION := "engine_hand_rack"
var storage: Node
var data: Dictionary
## kind -> {bin, props, solids, seats}
var stocked := {}

func setup(shelves: Node) -> void:
	storage = shelves;name = "EngineHandRack"
	data = Layout.layout().workshop.engine_hand_rack
	transform = Transform3D(Basis(Vector3.UP,deg_to_rad(data.turn)),AssemblyRuntime.vec(data.origin))
	RigKit.add(self,"engine_hand_rack","HandRack").cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON
	var body := StaticBody3D.new();body.name = "HandRackSolid";body.collision_layer = PhysicsLayers.WORLD
	body.set_meta("player_name","beam rack")
	add_child(body)
	for box in data.solids:preload("res://scripts/pit_stand.gd")._solid(body,box)
	var kinds: Array = data.places.filter(func(place):return storage.game.type_sources.has(place.kind))
	for place in kinds:_bin(place)
	_draw_cards(kinds)

func _bin(place: Dictionary) -> void:
	var kind: String = place.kind
	# Only as many as there are engines so far: the rest of its seats stay empty.
	var total: int = storage.game.model.items.values().filter(func(item):return item.kind == kind).size()
	var seats: Array = place.seats.slice(0,total).map(func(at):return Transform3D(Basis.from_euler(AssemblyRuntime.vec(at.turn)*PI/180.0),AssemblyRuntime.vec(at.at)))
	var bin: StaticBody3D = storage._new_bin(self,kind,SECTION,Vector3.ZERO,false)
	var mesh: MeshInstance3D = storage.game._mesh(storage.game.type_sources[kind])
	var record := {"bin":bin,"props":[],"solids":[],"seats":seats,"size":AssemblyRuntime.vec(place.size)}
	for k in seats.size():
		var prop: MeshInstance3D = mesh if k == 0 else mesh.duplicate()
		prop.name = "ShelfPart" if k == 0 else "Stock%d"%k
		bin.add_child(prop);record.props.append(prop)
		storage._collision(bin,Vector3.ZERO,record.size)
		record.solids.append(bin.get_child(-1))
	bin.set_meta("stands",record.size.y);bin.set_meta("deck_x",0.0)
	bin.set_meta("opening",Vector2(record.size.x/2,record.size.y+.12))
	stocked[kind] = record
	restock(kind,seats.size())

## `count` pieces of a kind are left: each lies where it lay, and the bin is at the next one.
func restock(kind: String, count: int) -> void:
	if not stocked.has(kind):return
	var record: Dictionary = stocked[kind]
	var total: int = record.seats.size()
	var next: int = clampi(total-count,0,total-1)
	# Taken from the shelf's front edge, in the middle of the piece.
	var middle: Vector3 = record.seats[next].origin
	record.bin.position = Vector3(middle.x,middle.y-record.size.y/2,data.front-.27)
	for k in total:
		var here: bool = k < count
		record.props[k].visible = here
		record.solids[k].disabled = not here
		if not here:continue
		var seat: Transform3D = record.seats[next+k].translated(-record.bin.position)
		record.props[k].transform = seat
		record.solids[k].position = seat.origin

func _draw_cards(kinds: Array) -> void:
	var sheet: Texture2D = load("res://assets/lettering/"+SHEET+".png")
	var finish := ShaderMaterial.new();finish.shader = preload("res://scripts/card_sheet.gdshader")
	finish.set_shader_parameter("sheet",sheet)
	var batch := MultiMesh.new()
	batch.transform_format = MultiMesh.TRANSFORM_3D;batch.use_custom_data = true
	batch.mesh = QuadMesh.new();batch.mesh.size = Vector2.ONE
	batch.instance_count = kinds.size()
	for i in kinds.size():
		var clip := Transform3D(Basis.IDENTITY,AssemblyRuntime.vec(kinds[i].card))
		RigKit.add(self,"clip_200",RigKit.parts("clip_200"),clip)
		batch.set_instance_transform(i,clip*Transform3D(Basis.from_scale(Vector3(.20,.10,1)),RigKit.at("clip_200","Card").origin))
		batch.set_instance_custom_data(i,Signs.region(SHEET,kinds[i].number,sheet))
	var node := MultiMeshInstance3D.new();node.name = "Cards"
	node.multimesh = batch;node.material_override = finish
	node.visibility_range_end = 14.0;node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	node.set_meta("visual_only",true)
	add_child(node)
