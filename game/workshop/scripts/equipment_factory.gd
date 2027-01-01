extends RefCounted
## Creates the workshop's shared equipment from one table. Each row names the
## equipment id, its script, its build order (dependencies first: shelves need
## their lifts), its register order (interaction and physics order: earlier
## equipment answers aggregate queries first) and the setup that configures it.
## Staged receivers authored in the content follow whatever has been built.
var game: Node
var _rows: Array[Dictionary] = []

func _init(workshop: Node) -> void:
	game = workshop
	_rows = [
		_row("foot_jig",preload("res://scripts/foot_jig.gd"),0,16,_setup_with_layout),
		_row("module_supports",preload("res://scripts/module_supports.gd"),1,3,_setup_with_blockout),
		_row("core_guide",preload("res://scripts/core_guide.gd"),2,4,_setup_with_content),
		_row("backpack_hinge",preload("res://scripts/backpack_hinge.gd"),3,5,_setup_with_content),
		_row("arm_cassette",preload("res://scripts/arm_cassette.gd"),4,10,_setup_arm_cassette),
		_row("left_shoulder",preload("res://scripts/shoulder_support.gd"),5,11,_setup_with_content),
		_row("right_shoulder",preload("res://scripts/shoulder_support.gd"),6,12,_setup_with_content),
		_row("leg_rail",preload("res://scripts/indexed_leg_rail.gd"),7,9,_setup_with_layout),
		_row("left_lift",preload("res://scripts/work_access_lift.gd"),8,17,_setup_lift),
		_row("right_lift",preload("res://scripts/work_access_lift.gd"),9,18,_setup_lift),
		_row("left_shelf",preload("res://scripts/lift_shelf.gd"),10,13,_setup_shelf),
		_row("right_shelf",preload("res://scripts/lift_shelf.gd"),11,14,_setup_shelf),
		_row("service_crane",preload("res://scripts/service_crane.gd"),12,15,_setup_crane),
		_row("foot_carrier",preload("res://scripts/foot_carrier.gd"),13,8,_setup_with_layout),
		_row("joint_restraints",preload("res://scripts/passive_joint_restraints.gd"),14,7,_setup_plain),
		_row("workshop_access",preload("res://scripts/workshop_access.gd"),15,1,_setup_with_blockout),
		_row("mobile_platform",preload("res://scripts/mobile_work_platform.gd"),16,2,_setup_mobile_platform),
		_row("captive_controls",preload("res://scripts/captive_controls.gd"),17,6,_setup_with_content),
		_row("rope_access",preload("res://scripts/rope_access.gd"),18,0,_setup_with_blockout),
		_row("work_stands",preload("res://scripts/work_stands.gd"),19,19,_setup_plain),
		_row("orientation",preload("res://scripts/orientation_room.gd"),20,20,_setup_orientation),
		_row("hip_rig",preload("res://scripts/hip_rig.gd"),21,21,_setup_with_content),
		_row("sole_pallets",preload("res://scripts/sole_pallets.gd"),22,22,_setup_with_layout),
		_row("knee_ram",preload("res://scripts/knee_ram.gd"),23,23,_setup_with_layout),
		_row("shin_latches",preload("res://scripts/shin_latches.gd"),24,24,_setup_with_content),
		_row("parts_trolley",preload("res://scripts/parts_trolley.gd"),25,25,_setup_plain),
		_row("coil_winder",preload("res://scripts/coil_winder.gd"),26,26,_setup_plain),
		_row("line_couplings",preload("res://scripts/line_couplings.gd"),27,27,_setup_with_content),
		_row("core_clamps",preload("res://scripts/core_clamps.gd"),28,28,_setup_core_clamps),
		_row("core_saddles",preload("res://scripts/core_saddles.gd"),29,29,_setup_core_clamps),
		_row("chest_lift",preload("res://scripts/chest_lift.gd"),30,30,_setup_with_layout),
		_row("chest_stands",preload("res://scripts/chest_stands.gd"),38,38,_setup_with_layout),
		_row("chest_trestles",preload("res://scripts/chest_trestles.gd"),51,51,_setup_with_layout),
		_row("floor_hoist",preload("res://scripts/floor_hoist.gd"),31,31,_setup_with_layout),
		_row("engine_crank",preload("res://scripts/engine_crank.gd"),32,32,_setup_plain),
		_row("band_handle",preload("res://scripts/band_handle.gd"),33,33,_setup_plain),
		_row("pump_drive",preload("res://scripts/pump_drive.gd"),34,34,_setup_plain),
		_row("ring_catch",preload("res://scripts/ring_catch.gd"),35,35,_setup_plain),
		_row("chamber_build",preload("res://scripts/chamber_build.gd"),36,36,_setup_plain),
		_row("mount_latch",preload("res://scripts/mount_latch.gd"),37,37,_setup_plain),
		_row("chamber_valve",preload("res://scripts/chamber_valve.gd"),38,38,_setup_plain),
		_row("chamber_frames",preload("res://scripts/chamber_frames.gd"),39,39,_setup_with_crane),
		_row("eye_drive",preload("res://scripts/eye_drive.gd"),40,40,_setup_plain),
		_row("second_drive",preload("res://scripts/second_drive.gd"),57,57,_setup_plain),
		_row("range_drive",preload("res://scripts/range_drive.gd"),41,41,_setup_plain),
		_row("armour_drive",preload("res://scripts/armour_drive.gd"),53,53,_setup_armour),
		_row("hatch_drive",preload("res://scripts/hatch_drive.gd"),52,52,_setup_plain),
		_row("intake_drive",preload("res://scripts/intake_drive.gd"),46,46,_setup_plain),
		_row("hub_drive",preload("res://scripts/hub_drive.gd"),43,43,_setup_plain),
		_row("socket_fork",preload("res://scripts/socket_fork.gd"),44,44,_setup_plain),
		_row("finger_drive",preload("res://scripts/finger_drive.gd"),42,42,_setup_plain),
		_row("core_controls",preload("res://scripts/core_controls.gd"),43,43,_setup_plain),
		_row("fuel_plug",preload("res://scripts/fuel_plug.gd"),44,44,_setup_plain),
		_row("engine_bed",preload("res://scripts/engine_bed.gd"),45,45,_setup_with_crane),
		_row("axle_nut",preload("res://scripts/axle_nut.gd"),46,46,_setup_plain),
		_row("engine_cart",preload("res://scripts/engine_cart.gd"),47,47,_setup_with_layout),
		_row("engine_rack",preload("res://scripts/engine_rack.gd"),48,48,_setup_with_layout),
		_row("engine_head",preload("res://scripts/engine_head.gd"),49,49,_setup_with_crane),
		_row("thread_wind",preload("res://scripts/thread_wind.gd"),50,50,_setup_plain),
		_row("seat_work",preload("res://scripts/seat_work.gd"),51,51,_setup_plain),
		_row("cockpit_bench",preload("res://scripts/cockpit_bench.gd"),52,52,_setup_plain),
		_row("pedal_bench",preload("res://scripts/pedal_bench.gd"),52,52,_setup_plain),
		_row("engine_frame",preload("res://scripts/engine_frame.gd"),53,53,_setup_with_cart),
		_row("head_stand",preload("res://scripts/head_stand.gd"),54,54,_setup_plain),
		_row("head_hoist",preload("res://scripts/head_hoist.gd"),55,55,_setup_plain),
		_row("left_hub_drive",preload("res://scripts/hub_drive.gd"),57,57,_setup_left),
		_row("left_socket_fork",preload("res://scripts/socket_fork.gd"),58,58,_setup_left),
		_row("left_cup_tools",preload("res://scripts/cup_tools.gd"),59,59,_setup_left),
		_row("cup_tools",preload("res://scripts/cup_tools.gd"),56,56,_setup_plain),
		_row("cockpit_work",preload("res://scripts/cockpit_work.gd"),57,57,_setup_cockpit),
		_row("dock_gauge",preload("res://scripts/dock_gauge.gd"),58,58,_setup_plain),
		_row("bell_rack",preload("res://scripts/bell_rack.gd"),60,60,_setup_with_layout),
		_row("bell_table",preload("res://scripts/bell_table.gd"),61,61,_setup_plain),
		_row("bell_turnover",preload("res://scripts/bell_turnover.gd"),62,62,_setup_with_crane),
		_row("bell_bed",preload("res://scripts/bell_bed.gd"),63,63,_setup_with_crane),
		_row("bell_table_2",preload("res://scripts/bell_table.gd"),64,64,_setup_second_bell),
		_row("bell_turnover_2",preload("res://scripts/bell_turnover.gd"),65,65,_setup_second_bell),
		_row("bell_bed_2",preload("res://scripts/bell_bed.gd"),66,66,_setup_second_bell),
	]
	_rows.sort_custom(func(a,b):return a.build_order < b.build_order)

func _row(id: String, script: Script, build_order: int, register_order: int, setup: Callable) -> Dictionary:
	return {"id":id,"script":script,"build_order":build_order,"register_order":register_order,"setup":setup}

## Every equipment id, in build order.
func ids() -> Array:
	return _rows.map(func(row):return row.id)

func has(id: String) -> bool:
	return _rows.any(func(row):return row.id == id)

## Creates `wanted` in build order, registers them in register order, then adds a
## staged receiver for every authored receiver that is not yet registered.
func build(wanted: Array) -> void:
	if game.zones == null:
		var zones: Array = game.leg_layout.layout().get("workshop",{}).get("zones",[]) if is_instance_valid(game.leg_layout) else []
		game.zones = preload("res://scripts/zone_register.gd").new(zones)
	var made: Dictionary = {}
	for row in _rows:
		if row.id not in wanted:continue
		var item: Node3D = row.script.new()
		game.add_child(item)
		row.setup.call(item,row.id,made)
		made[row.id] = item
	var by_register: Array[Dictionary] = _rows.duplicate()
	by_register.sort_custom(func(a,b):return a.register_order < b.register_order)
	for row in by_register:
		if made.has(row.id):game.equipment.register(made[row.id])
	var receivers: Dictionary = game.leg_content.get("equipment",{}).get("receivers",{})
	for id in receivers:
		if game.equipment.get_equipment(id) != null:continue
		var receiver = preload("res://scripts/staged_receiver.gd").new()
		game.add_child(receiver)
		receiver.setup(game,id,game.leg_content.equipment.receivers[id])
		game.equipment.register(receiver)

func _setup_armour(item: Node3D, _id: String, made: Dictionary) -> void:
	item.setup(game,made.get("floor_hoist"))

func _setup_cockpit(item: Node3D, _id: String, made: Dictionary) -> void:
	item.setup(game,made.get("chest_lift"))

func _setup_left(item: Node3D, _id: String, _made: Dictionary) -> void:
	item.setup(game,"left_")

func _setup_plain(item: Node3D, _id: String, _made: Dictionary) -> void:
	item.setup(game)

func _setup_with_blockout(item: Node3D, _id: String, _made: Dictionary) -> void:
	item.setup(game,game.leg_layout.blockout)

func _setup_with_layout(item: Node3D, _id: String, _made: Dictionary) -> void:
	item.setup(game,game.leg_layout)

## Equipment authored under its own id in the content's equipment section.
func _setup_with_content(item: Node3D, id: String, _made: Dictionary) -> void:
	item.setup(game,game.leg_content.equipment[id])

func _setup_core_clamps(item: Node3D, _id: String, made: Dictionary) -> void:
	item.setup(game,made.module_supports)

func _setup_arm_cassette(item: Node3D, _id: String, _made: Dictionary) -> void:
	item.setup(game,game.leg_layout.blockout,game.leg_content.equipment.arm_cassette)

func _setup_mobile_platform(item: Node3D, _id: String, _made: Dictionary) -> void:
	item.setup(game,game.leg_layout.layout().workshop.mobile_platform)

func _setup_orientation(item: Node3D, _id: String, _made: Dictionary) -> void:
	item.setup(game,game.leg_layout.layout().workshop.orientation)

func _setup_crane(item: Node3D, _id: String, _made: Dictionary) -> void:
	item.setup(game,game.leg_layout,game.leg_layout.crane_contract())

## Rows name a method: a lambda that uses `game` holds this factory, and it holds the row.
func _setup_with_crane(item: Node3D, _id: String, made: Dictionary) -> void:
	item.setup(game,made.get("service_crane"))

## One platen and one lift, separate work and retention on each bell.
func _setup_second_bell(item: Node3D, id: String, made: Dictionary) -> void:
	var common: Node = made.get(id.trim_suffix("_2"))
	item.configure_second(common)
	if id=="bell_table_2":item.setup(game)
	else:item.setup(game,made.get("service_crane"))

func _setup_with_cart(item: Node3D, _id: String, made: Dictionary) -> void:
	item.setup(game,made.get("engine_cart"))

func _setup_lift(item: Node3D, id: String, _made: Dictionary) -> void:
	var side: String = id.trim_suffix("_lift")
	var lift_data: Dictionary = game.leg_layout.layout().workshop.elevators[side]
	var levels: Array[float] = []
	levels.assign(lift_data.levels)
	var size := Vector2(lift_data.size[0],lift_data.size[1])
	item.setup(game,side,AssemblyRuntime.vec(lift_data.origin),size,levels,lift_data)

func _setup_shelf(item: Node3D, id: String, made: Dictionary) -> void:
	var side: String = id.trim_suffix("_shelf")
	item.setup(game,made[side+"_lift"],game.leg_layout.layout().workshop.elevators[side].shelf)
