extends "res://tests/kit/rig_input_section.gd"
## Two real drags on the rim. The neck trip, fittings, where the loose
## plate ring lies and a physical stop in one roller's path are supplied.
const Refusal = preload("res://scripts/refusal.gd")
const Roundtrip = preload("res://tests/kit/save_roundtrip.gd")
var BELL := "booster_bell_1"
var UPPER := "BP-256__001"
var table: Node
var platen: Node
var unit := 1

func run() -> void:
	if test_part("second") and not test_part("first"):
		unit = 2
		BELL = "booster_bell_2"
		UPPER = "BP-256__002"
	if not await begin("booster_bell_second" if unit==2 else "booster_bell"):finish("BELL_TABLE");return
	platen = game.equipment.get_equipment("bell_table")
	table = game.equipment.get_equipment("bell_table_2") if unit==2 else platen
	expect(table.raised and table.home() and table.controls().is_empty(),"The empty table cannot turn")
	expect(platen.carries(table.deck),"The deck is a riding surface")
	expect(not table.placement_error(BELL,"BP-252__005" if unit==2 else "BP-252__001").is_empty(),"No roller work on the rack")
	var error: String = stages._transfer("bell_neck_%d"%unit)
	expect(error.is_empty(),"Supply the neck trip "+error)
	if not error.is_empty():finish("BELL_TABLE");return
	expect(table.action_error("turn:0") == "Release the magnets","Magnets lock the rim")
	supply_rig(game.equipment.get_equipment("service_crane"),false)
	expect(table.action_error("turn:0") == "Raise the crane","The loose slings must clear the rim")
	error = stages._park()
	expect(error.is_empty() and table.reacquire_error(BELL).is_empty(),"Bare ring and clear crane "+error)
	var bell: Node3D = game.assembly_node(BELL)
	var seated := bell.global_transform
	var sealed: Array = game.runtime.definition(BELL).milestones.sealed
	stages._fill(BELL,sealed)
	await frames(4)
	expect(game.model.milestone(BELL,"sealed") and not table.reacquire_error(BELL).is_empty(),"The fitted roller gear stays on the table")
	var upper_page: int = game.runtime.definition(BELL).manual.find_custom(func(page):return UPPER in page.slots)
	game.manual_progress.pin(BELL,upper_page)
	var point: Vector3 = table.global_position+Vector3.BACK*.58
	var feet: Vector3 = Vector3(point.x,.025,point.z+.68)
	await driver.stage_aim("beside the front grip",point,feet)
	driver.look(point)
	var aimed: bool = game.target.get("controller")==table
	expect(aimed and game.target.get("input")=="drag","A front grip offers a turn from the floor "+prompt_text(game))
	if not aimed:finish("BELL_TABLE");return
	await driver.drag(Vector2(150,0))
	await frames(2)
	expect(not table.action_error("turn:0").is_empty(),"Let the grip reach the next stop before taking another")
	expect(table.moving and not table.placement_error(BELL,UPPER).is_empty(),"No insertion during the stroke")
	expect(game.equipment.save_capture()[table.equipment_id].index==0,"A save in motion uses the last detent")
	await frames(50)
	expect(not table.moving and table.index==1,"The rim catches at a quarter turn "+table.blocked_reason)
	expect(bell.global_position.is_equal_approx(seated.origin) and bell.global_basis.is_equal_approx(Basis(Vector3.UP,PI/2)*seated.basis),"The whole bell turns on its axis")
	expect(not table.receiving_error(UPPER).is_empty(),"The upper ring waits for the home stop")
	if table.index==1:
		await _check_home_cue(point)
		await _reload_at_stop()
		await _blocked_return(point)
		expect(table.home() and table.receiving_error(UPPER).is_empty(),"The other way brings the key home for the upper ring")
		expect(bell.global_transform.is_equal_approx(seated),"The exported seat is exact again")
		var guide: Node = game.manual_control_guidance
		expect(not table.ghost.visible and guide.machine==game.equipment.get_equipment("service_crane")
			and guide.objective.get("task")=="bell_upper_%d"%unit,"At home the marker leaves the table for the upper trip")
	finish("BELL_TABLE")

func _check_home_cue(point: Vector3) -> void:
	driver.look(point)
	await frames(2,false)
	var guide: Node = game.manual_control_guidance
	expect(guide.machine==table and guide.objective_owner==BELL and guide.objective.get("command")=="home",
		"Upper ring asks for the table first: "+str(guide.objective))
	var tip: Variant = guide.cue_marker.pointed
	var lit := false
	for entry in guide.asked_entries():
		if entry.controller!=table or entry.node!=guide.marked or entry.node not in table.handles:continue
		lit = entry.node==game.target.get("node") and tip is Vector3 and tip.distance_to(entry.point)<.001
	expect(lit,"The live marker points to the front grip on the indexed rim")
	var target: Variant = table.manual_target(guide.objective)
	var key: Vector3 = table.key.get_aabb().get_center()
	expect(table.ghost.is_visible_in_tree() and target is AABB and target.get_center().distance_to(table.to_global(key))<.001
		and target.get_center().distance_to(table.key.to_global(key))>.5,"The key ghost stays on the fixed home mark")

## Offset the loose plate ring slightly on the exposed annulus so its centre
## must travel. Let it settle and let the normal deck registry take it up.
func _blocked_return(point: Vector3) -> void:
	game.components.collect("bp-258")
	var ring: WorkshopPart = game.components.held_body
	if ring==null:expect(false,"Plate ring available for the loose load");return
	game.components.drop()
	var height: float = .002-SolidHandling.bounds(ring).position.y
	ring.global_transform = Transform3D(Basis.IDENTITY,table.global_position+Vector3(0,height,-.022))
	await frames(25)
	expect(game.equipment.loose_passengers(platen).has(ring),"The loose plate ring settles on the deck")
	var start := ring.global_transform
	var carried: Transform3D = table.deck.global_transform.affine_inverse()*start
	var stop := _cargo_stop(start.origin.y) if unit==2 else _roller_stop()
	await frames(2)
	driver.look(point)
	expect(game.target.get("controller")==table and table.blocked_reason.is_empty(),"The front grip is clear with the stop ahead")
	await driver.drag(Vector2(-150,0))
	for tick in 50:
		if not table.blocked_reason.is_empty() or not table.moving:break
		await frames(1)
	expect(not game.desktop_input.dragging() and table.moving and table.index==1 and table.offset<0 and table.offset>-1
		and table.blocked_reason==Refusal.IN_THE_WAY,"The released table stops partway at the obstruction: "+table.blocked_reason)
	expect(game.hud.refusal_tag.visible and game.hud.toast_label.text==Refusal.IN_THE_WAY,"The obstruction is reported on the red banner")
	var bell: Node3D = game.assembly_node(BELL)
	var halted := bell.global_transform
	var stopped_ring := ring.global_transform
	await frames(6)
	expect(bell.global_transform.is_equal_approx(halted) and ring.global_transform.is_equal_approx(stopped_ring)
		and not table.receiving_error(UPPER).is_empty(),"The ring and bell stay put and the crane waits")
	expect(start.origin.distance_to(stopped_ring.origin)>.01 and _riding(ring,carried),"The loose ring turned with the bell up to the obstruction")
	stop.free()
	await frames(50)
	expect(table.blocked_reason.is_empty() and table.home() and _riding(ring,carried),"Clearing the stop lets the same stroke finish with its loose ring")

func _riding(ring: WorkshopPart, carried: Transform3D) -> bool:
	var expected: Transform3D = table.deck.global_transform*carried
	return game.model.items[ring.uid].location=="loose" and game.equipment.loose_passengers(platen).has(ring) \
		and ring.global_position.distance_to(expected.origin)<.001 and ring.global_basis.x.distance_to(expected.basis.x)<.001

## This pin reaches only the loose, eccentric ring. The fitted rollers run further in
## and above its height.
func _cargo_stop(height: float) -> StaticBody3D:
	var stop := StaticBody3D.new()
	var shape := CollisionShape3D.new()
	var pin := SphereShape3D.new()
	pin.radius = .003
	shape.shape = pin
	stop.add_child(shape)
	game.add_child(stop)
	stop.global_position = Vector3(table.global_position.x+.569,height,table.global_position.z)
	return stop

## A fixed pin on the roller centreline, clear of the round neck and
## the loose plate ring below. The roller reaches it only after release.
func _roller_stop() -> StaticBody3D:
	var stop := StaticBody3D.new()
	var shape := CollisionShape3D.new()
	var pin := SphereShape3D.new()
	pin.radius = .007
	shape.shape = pin
	stop.add_child(shape)
	game.add_child(stop)
	var roller: Vector3 = game.slot_pose(BELL,"BP-254__001").origin
	stop.global_position = table.global_position+(roller-table.global_position).rotated(Vector3.UP,deg_to_rad(-65))
	return stop

func _reload_at_stop() -> void:
	var path := "user://bell-table-%d.json"%OS.get_process_id()
	game.save.path = path
	var error: String = game.save.save_now()
	var before: Dictionary = Roundtrip.state(game)
	var loaded: Node = await Roundtrip.boot_isolated(self,path)
	var changed: Array = Roundtrip.differences(before,Roundtrip.state(loaded))
	expect(error.is_empty() and loaded.restored_save and changed.is_empty(),"The indexed load and its stock reload "+error+str(changed.slice(0,4)))
	loaded.get_parent().free()
	preload("res://scripts/workshop_save.gd").delete(path)
	await frames(2)
