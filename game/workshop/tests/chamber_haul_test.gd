extends "res://tests/kit/leg_engine_bench.gd"
## WB3. The lower fuel ring and the armour ring, the two widest pieces the hands carry to the
## low bed, walked there from aisle 8 by the keys with everything before them on its benches.
const WAY_SOUTH := 16.3
## Out of the aisle first: the arm cart stands across its mouth.
const AISLE := 17.40
const OUT := -7.6
## North of the low bed and south of where the parts trolley waits.
const WAY_WEST := .5

func run() -> void:
	started = Time.get_ticks_msec()
	adopt(await boot_workshop("booster_chambers"))
	build = "booster_chamber_1"
	var groups := {}
	for sid in game.runtime.definition(build).slots:groups.get_or_add(sid.get_slice("__",0),[]).append(sid)
	if await hauled("BP-159__001",groups["BP-158"]):
		var fuel: Array = game.runtime.definition(build).manual[0].slots
		await hauled("BP-161__001",fuel+groups["BP-160"])
	finish("CHAMBER_HAUL")

## Setup only for what goes on before `sid`; `sid` itself by hand.
func hauled(sid: String, before: Array) -> bool:
	var error: String = Stages.new(game).fill_whole(build,before)
	expect(error.is_empty(),"setup before "+sid+": "+error)
	await frames(4)
	if not await taken_from_the_aisle(sid):return false
	var body: WorkshopPart = game.components.held_body
	# Broad face to the shelf, back to the middle of the aisle, then south.
	driver.look_angles(PI/2)
	await caught_up(body)
	if not await stride(body,KEY_S,Vector3.AXIS_X,18.375):return false
	driver.look_angles(PI)
	await caught_up(body)
	if not await stride(body,KEY_D,Vector3.AXIS_X,AISLE):return false
	if not await stride(body,KEY_W,Vector3.AXIS_Z,OUT):return false
	if not await stride(body,KEY_D,Vector3.AXIS_X,WAY_SOUTH):return false
	if not await stride(body,KEY_W,Vector3.AXIS_Z,WAY_WEST):return false
	driver.look_angles(PI/2)
	await caught_up(body)
	var flare: Vector3 = game.runtime.node(build).global_position
	if not await stride(body,KEY_W,Vector3.AXIS_X,flare.x):return false
	driver.look(game.components.slot_point(build,sid))
	await caught_up(body)
	expect(aimed("component","sid",sid),sid+"'s place is aimed at from the floor it was walked to: "+told())
	click()
	await frames(4)
	expect(filled(build,sid),sid+" goes on: "+toast())
	return filled(build,sid)

## E at its card from the middle of the aisle, where there is room to bring a wide ring out.
func taken_from_the_aisle(sid: String) -> bool:
	var kind: String = str(game.model.slot_definition(build,sid).accepts)
	var point: Vector3 = game.storage.aim_point(game.bins[kind])
	await aim("in the middle of aisle 8, at the "+kind,point,Vector3(18.275,.025,point.z))
	expect(target().get("kind","")==kind,sid+" is aimed at from the middle of the aisle: "+told())
	driver.tap(KEY_E)
	await frames(4)
	var item: String = game.model.held_item()
	expect(not item.is_empty() and game.model.items[item].kind==kind,"E takes it: "+toast())
	return not item.is_empty()

func stride(body: WorkshopPart, code: Key, axis: int, goal: float) -> bool:
	var direction := signf(goal-game.player.global_position[axis])
	var worst := 0.0
	driver.key(code)
	for tick in 900:
		await frames(1)
		worst = maxf(worst,body.global_position.distance_to(body.carry_target))
		var v: float = game.player.velocity[axis]
		if (goal-game.player.global_position[axis])*direction<=v*v/32.0:break
	driver.key(code,false)
	await frames(14)
	var reached: bool = absf(game.player.global_position[axis]-goal)<.06 and game.player.is_on_floor()
	var held: bool = game.components.held_body==body and worst<.04
	expect(reached and held,"%s to %.3f, feet %s, worst lag %.3f m%s"%[game.model.held_item(),goal,game.player.global_position,worst,"" if reached else ", against "+against()])
	return reached and held

## What stands within a step of the feet, for a walk that stopped short.
func against() -> String:
	var query := PhysicsShapeQueryParameters3D.new()
	query.shape = CylinderShape3D.new();query.shape.radius = .5;query.shape.height = 1.5
	query.transform.origin = game.player.global_position+Vector3.UP*.85
	query.exclude = [game.player.get_rid(),game.components.held_body.get_rid()]
	var met := {}
	for hit in game.get_world_3d().direct_space_state.intersect_shape(query):met["%s %s"%[hit.collider.get_path(),hit.collider.global_position.snappedf(.01)]] = true
	return "; ".join(met.keys())
