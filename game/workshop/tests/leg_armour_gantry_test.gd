extends "res://tests/kit/gantry_plates.gd"
## The plates that go on the hanging left leg, on the live game with the leg
## pinned in the hip and the rig home. Each plate's way in clears the gantry,
## hip and leg. The two rear stays go on from the rear deck by real aim and
## clicks, and come off again with the player's undo; the three crane plates
## make their swept trips in the shared stage sequence, and leg_armour_ride_test
## rides one. While any is on, the hip keeps its pins.
## Plate -> its way back out from the seat, in the leg's frame (the crane
## plates': author_leg_armour.py STANDS `out`).
const PATHS={"rear_outer_stay":[Vector3(0,.12,.12),Vector3(0,0,.4),Vector3(0,1.0,0)],"rear_inner_stay":[Vector3(0,.12,.12),Vector3(0,0,.4),Vector3(0,1.0,0)],
	"outer_cheek":[Vector3(-.5,0,0),Vector3(0,8.7,0)],"rear_inner_plate":[Vector3(0,0,.5),Vector3(0,8.7,0)],"rear_outer_plate":[Vector3(0,0,.5),Vector3(.5,0,0),Vector3(0,8.7,0)]}
## A plate rests on what it bolts to.
const REST=.012
var said_no:=""

func _initialize() -> void:
	create_timer(100).timeout.connect(func():print("LEG_ARMOUR_GANTRY FAIL timed out");quit(1))
	call_deferred("run")

## The player's Z on the page in hand, looking at the connection, or
## away from the robot when the hip's next connection takes the aim.
func undo(sid: String) -> bool:
	for feet in places(sid):
		driver.stage_pose("undo "+sid,feet);await frames(1)
		var point: Vector3=game.components.slot_point(LEG,sid)
		for at in [point,feet+(feet-point)*Vector3(3,0,3)]:
			driver.look(at);await frames(2)
			if str(game.target.get("owner",game.hud.manual_id))!=LEG:continue
			driver.tap(KEY_Z);await frames(2)
			if not filled(sid):return true
			said_no=str(game.hud.toast_label.text) if game.hud.get("toast_label")!=null else ""
	return false

## What the plate's solids touch along its way in, off the leg.
func path(sid: String) -> void:
	var spec: Dictionary=game.model.slot_definition(LEG,sid)
	var shapes: Array=game.model.definitions.parts[spec.accepts].collision_shapes
	var seat: Transform3D=game.components.slot_pose(LEG,sid)
	var frame: Basis=game.runtime.node(LEG).global_transform.basis
	var space: PhysicsDirectSpaceState3D=game.get_world_3d().direct_space_state
	var touched: Dictionary={};var at:=Vector3.ZERO
	for leg in PATHS[sid]:
		var from: Vector3=at+(leg.normalized()*REST if at==Vector3.ZERO else Vector3.ZERO)
		for step in range(0,ceili(leg.length()/.04)+1):
			var offset: Vector3=from.move_toward(at+leg,step*.04)
			for shape in shapes:
				var query:=PhysicsShapeQueryParameters3D.new();var box:=BoxShape3D.new()
				box.size=AssemblyRuntime.vec(shape.size);query.shape=box;query.collision_mask=0xffffffff;query.exclude=[game.player.get_rid()]
				query.transform=Transform3D(seat.basis,seat.origin+frame*offset)*Transform3D(Basis.IDENTITY,AssemblyRuntime.vec(shape.position))
				for hit in space.intersect_shape(query,4):
					var piece=hit.collider.shape_owner_get_owner(hit.collider.shape_find_owner(hit.shape))
					var uid: String=str(piece.get_meta("physical_uid",hit.collider.name)) if piece!=null else str(hit.collider.name)
					# The beam, fork and other thigh plates: leg_armour_test, on their triangles. The upper knee
					# brackets and knee cylinders too while the stay is under 2 cm off: their coarse boxes touch there.
					if uid in ["LG-110__001","LG-120__001"] or uid.begins_with("LG-2") or (uid.begins_with("LG-345-") or uid.begins_with("LG-341__")) and offset.length()<.02:continue
					touched[uid]=str(touched.get(uid,"at"))+" "+str(offset.snapped(Vector3.ONE*.01))
		at+=leg
	expect(touched.is_empty(),sid+"'s way in is clear: "+str(touched).left(700))

func stay(sid: String) -> bool:
	game.components.collect(game.model.slot_definition(LEG,sid).accepts);await frames(4)
	return await fit(sid,20)

func run() -> void:
	if not await start("left_leg_hung"):finish_as("LEG_ARMOUR_GANTRY");return
	bind();driver=PlayerDriver.new(game)
	expect(PATHS.keys().all(func(sid):return not filled(sid)) and game.equipment.undo_gate_error("pelvis","cylinder_3/lower_pin").is_empty(),"no gantry plate is on yet, and nothing holds the hip pins in")
	for sid in PATHS:path(sid)
	expect(not crane._ready_error("outer_cheek").is_empty() == not game.model.milestone(LEG,"structural_ready"),"the outer plate may come: "+crane._ready_error("outer_cheek"))
	expect(crane._ready_error("rear_inner_plate").begins_with("Fit the "),"the inner rear plate waits for its stay: "+crane._ready_error("rear_inner_plate"))
	expect(stages.gantry_front("upper",true).is_empty(),"the upper gantry opens for the crane plates")
	ends_clear(["outer_cheek","rear_inner_plate","rear_outer_plate"],"hanging leg")
	expect(stages.gantry_front("upper",false).is_empty(),"and closes again")
	if checks.any(func(c):return not c.passed):finish_as("LEG_ARMOUR_GANTRY");return
	# The rear stays by hand; one off again by the player's undo, and back on.
	if not await stay("rear_outer_stay") or not await bolt_up("rear_outer_stay") or not await stay("rear_inner_stay"):finish_as("LEG_ARMOUR_GANTRY");return
	var held: String=game.equipment.undo_gate_error("pelvis","cylinder_3/lower_pin")
	expect(held.begins_with("Remove the "),"the hip pins stay while a plate hangs on the leg: "+held)
	# With a crane plate landed over the stay, nothing the player can do frees it.
	game.model.assemblies[LEG].slots.rear_outer_plate="fixture"
	held=game.equipment.undo_gate_error("pelvis","cylinder_3/lower_pin")
	expect(held=="Carry on with the build: the outer rear thigh plate can't come off.","a landed plate is never asked off: "+held)
	game.model.assemblies[LEG].slots.rear_outer_plate=""
	var uid: String=game.model.assemblies[LEG].slots.rear_inner_stay
	expect(await undo("rear_inner_stay") and game.model.held_item()==uid,"undoing the inner rear stay puts it back in the hands: "+said_no)
	if not await fit("rear_inner_stay",20) or not await bolt_up("rear_inner_stay"):finish_as("LEG_ARMOUR_GANTRY");return
	finish_as("LEG_ARMOUR_GANTRY")
