extends "res://scripts/pit_stand.gd"
## The engines' service bed with the axle block as its end piece (models/rigs/engine-stands), one machine
## on a plate in the floor. It comes up once both chambers are finished, or as soon as an axle is wanted.
const CHAMBERS := ["booster_chamber_1","booster_chamber_2"]
const AXLES := ["booster_axle_1","booster_axle_2"]

func setup(workshop: Node, layout: Node) -> void:
	_pit(workshop,"engine_bed",layout.layout().workshop.engine_bed,"bed_pit","axle block")
	var drawn: Array = RigKit.parts("service_bed").filter(func(node):return not node.begins_with("Contact"))
	# Folded in the frame of the first: the spine's is the bed's own.
	drawn.erase("Spine");drawn.push_front("Spine")
	for model in [["service_bed",drawn,Vector3.ZERO],["axle_block",["AxleBlock"],AssemblyRuntime.vec(data.block)]]:
		RigKit.add(plate,model[0],model[1],Transform3D(Basis.IDENTITY,model[2])).cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON
	for box in data.solids:_solid(plate,box)
	# What the axles stand on: the crane's sweeps pass it over (guided_receiver.gd).
	var block := StaticBody3D.new();block.name = "Block";block.set_meta("player_name","axle block")
	plate.add_child(block)
	for box in data.rests:_solid(block,box)
	hardware = [block.get_rid()]
	for index in AXLES.size():
		if game.model.assemblies.has(AXLES[index]):_place(AXLES[index],AssemblyRuntime.vec(data.shoulders[index]))
	_begin()

## The shoulder of the block an axle stands on.
func _place(build: String, at: Vector3) -> void:
	var place := Node3D.new()
	var station: String = game.runtime.definition(build).only_station
	place.name = station.to_pascal_case()
	place.set_meta("player_name","axle block")
	add_child(place)
	place.global_position = at
	place.set_meta("accepts_builds",[build])
	place.set_meta("work_volume",Vector3.ONE*3.0);place.set_meta("work_radius",1.5)
	place.set_meta("station_error",func(_build: String) -> String:return "" if way == 1.0 else Refusal.MOVING)
	game.stations[station] = place

# ------------------------------------------------------------------ where the crane takes the axles
func source_error(_uid: String = "") -> String:return "" if way == 1.0 else Refusal.MOVING
## Nothing is gripped or lifted before the crane's head is down round it.
func lift_error(_uid: String = "") -> String:return game.equipment.get_equipment("engine_head").frame_error()

## Wanted from the end of the chambers on, and by whoever begins with an axle.
func needed() -> bool:
	if AXLES.any(func(id):return game.model.assemblies.has(id) and game.model.assemblies[id].location != "loose"):return true
	if CHAMBERS.all(func(id):return game.model.assemblies.has(id) and game.model.milestone(id,"ready")):return true
	return str(game.manual_progress.tracked().get("owner","")) in AXLES if game.get("manual_progress") != null else false
