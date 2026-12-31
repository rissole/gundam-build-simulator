extends "res://tests/chest_beam_hoist_input_test.gd"
## Each case supplies the rim, earlier petals and travel between the
## rack exit and the trestles. Pickup, turn and landing use real input.
func run() -> void:await petal(0)

func petal(i: int) -> void:
	BASE="chest_cup"
	if not await begin("chest_cup"):finish("CUP_PETAL");return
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

func fetch() -> void:
	await super()
	if hoist.load_uid!=uid:return
	await aim("push",bar,behind())
	driver.key(KEY_E)
	await frames(4)
	expect(hoist._place.owner==BASE,"the hoist aims at the rim on the trestles")
	var home: Vector3=hoist._place.to.origin
	var feet: Vector3=game.player.global_position
	game.player.global_position=home+Vector3.LEFT*2
	var side: Variant=hoist.come_round(BASE,hoist._place.sid)
	expect(side is Vector3 and side.x>home.x+1 and absf(side.z-home.z)<.01,"west sends the pusher east of the trestles")
	game.player.global_position=home+Vector3.RIGHT*2
	expect(hoist.come_round(BASE,hoist._place.sid)==null,"already east")
	game.player.global_position=feet
	# Reproduce the shelf behind the pusher without depending on rack stock.
	var shelf:=StaticBody3D.new()
	shelf.set_meta("player_name","Shelf")
	var solid:=CollisionShape3D.new()
	solid.shape=BoxShape3D.new()
	solid.shape.size=Vector3(.12,1,.12)
	shelf.add_child(solid)
	game.add_child(shelf)
	shelf.global_position=feet+Vector3.UP*.6+hoist.global_basis.z*.45
	await frames(2)
	expect(hoist._clear_of(game.player)=="Blocked by the shelf","name the obstacle behind the bar")
	shelf.free()
	driver.key(KEY_E,false)
	await frames(4)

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
