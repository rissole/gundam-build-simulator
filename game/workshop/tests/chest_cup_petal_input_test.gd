extends "res://tests/chest_beam_hoist_input_test.gd"
## Each case supplies the rim, earlier petals and travel between the
## rack exit and the trestles. Pickup, turn and landing use real input.
func run() -> void:await petal(0)

func petal(i: int) -> void:
	BASE="chest_cup"
	if not await begin("core_shell"):finish("CUP_PETAL");return
	hoist=game.equipment.get_equipment("floor_hoist")
	trolley=game.equipment.get_equipment("parts_trolley")
	expect(game.model.transfer_supported_assembly(BASE,"cup_rack","cup_trestles").is_empty(),"rim on trestles")
	var page=game.runtime.definition(BASE).manual[1]
	game.manual_progress.pin(BASE,1)
	if i>0:Staging.fill(game,BASE,page.slots.slice(0,i))
	await frames(8)
	first=false
	page_title=page.title
	part="back petal" if i==0 else "side petal"
	off=1.25 if i==3 else .84
	too_low=""
	var sid=page.slots[i]
	expect(await bring(sid,true),"fit "+sid)
	finish("CUP_PETAL")
func way_in(_sid: String) -> Vector3:return Vector3.RIGHT

# The two trestles and the parked timbers leave a walkway on the east.
# Look across the rim from that side and around the hanging load.
func asks(sid: String, feet: Vector3) -> String:
	var why := await super(sid,feet)
	for spot in [Vector3(-4.6,.04,19.685),Vector3(-5.5,.04,18.635),Vector3(-5.5,.04,20.735),Vector3(-6.52,.04,19.685)]:
		if "Hook on" in why or "Turn the" in why or "Lower the" in why:break
		why=await super(sid,spot)
	return why

# The other petals stand 370 mm above the lip. Bring the next one
# over them with another stroke before rolling the hoist forward.
func pump(done: Callable, most := 30) -> int:
	if not hoist.seated and not hoist._place.is_empty() and hoist.global_position.z<22:
		return await super(func():return hoist._along(hoist._hang())>.42,most)
	return await super(done,most)

# Reach each far sling from its own outer face, clear of the rim.
func beside() -> Vector3:
	if hoist.seated:
		if uid=="CH-813__002":return Vector3(-5.5,0,18.635)
		if uid=="CH-813__003":return Vector3(-6.52,0,19.685)
	return super()
