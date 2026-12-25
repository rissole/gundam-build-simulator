extends "res://tests/kit/harness.gd"
## The power core's bench work by real input (the coil winder's suites): aim, E,
## clicks and drags from real floor at a workbench's front (z1 + 0.7), and in
## front of wherever a build or part is found. Each suite starts from the core_coils stage's staged
## save; supplied progress is only ever setup, never what a suite checks.
const World = preload("res://scripts/workshop_world.gd")
const Stands = preload("res://scripts/work_stands.gd")
const LETTERS = {"prep":"A","prep2":"B","prep3":"C","prep4":"D"}
## Where along the bench the player stands, from the stand's own middle.
const ALONG = [0.0,-.45,.45]
var game: Node
var driver: PlayerDriver
var winder: Node
var work: Node
var started := 0

func begin() -> void:
	started = Time.get_ticks_msec()
	adopt(await boot_workshop("core_coils"))

func adopt(workshop: Node) -> void:
	game = workshop
	driver = PlayerDriver.new(game)
	winder = game.equipment.get_equipment("coil_winder")
	work = game.equipment.get_equipment("work_stands")

func finish(name: String) -> void:
	var failed := checks.filter(func(check):return not check.passed).size()
	print(name," ","PASS " if failed == 0 else "FAIL ",checks.size()," checks, %.1f s"%((Time.get_ticks_msec()-started)/1000.0))
	game.free()
	quit(1 if failed else 0)

## The prompt and the toast as the player reads them.
func shown() -> String:return game.hud.target_label.text if game.hud.target_panel.visible else ""
func toast() -> String:return game.hud.toast_label.text if game.hud.toast_time > 0 else ""

func target() -> Dictionary:return game.automation.refresh_target()

func click() -> void:
	driver.click()
	driver.click(MOUSE_BUTTON_LEFT,false,false)

func bench_of(station: String) -> Dictionary:
	for bench in World.benches():
		if bench.stations.any(func(spec):return spec.id == station):return bench
	return {}

## A standing place on the floor at the front of `station`'s bench.
func front(station: String, along := 0.0) -> Vector3:
	var bench: Dictionary = bench_of(station)
	var x: float = bench.stations.filter(func(spec):return spec.id == station)[0].x
	return Vector3(x+along,.025,float(bench.z1)+.7)

func aim(label: String, point: Vector3, feet: Vector3) -> void:
	await driver.stage_aim(label,point,feet)
	await frames(2)
	# Feet settle on the floor after the pose; a player's aim follows.
	driver.look(point)
	await frames(2)
	await bring_carried()
	game.hud.refresh()

func filled(build: String, sid: String) -> bool:
	return not str(game.model.assemblies[build].slots[sid]).is_empty()

func at(build: String) -> String:return game.model.assemblies[build].location

func middle(build: String) -> Vector3:
	var body: Node3D = game.bodies[build]
	return body.global_transform*SolidHandling.bounds(body).get_center()

## A carried part comes along, as on a walk: posing the player would leave it
## snagged behind the shelves it was taken from.
func bring_carried() -> void:
	var carried: WorkshopPart = game.components.held_body
	if not is_instance_valid(carried) or carried.global_position.distance_to(carried.carry_target) < .05:return
	carried.global_position = carried.carry_target
	await frames(6)

## A carried build catches up with the player, as on a walk.
func caught_up(body: WorkshopPart) -> void:
	for tick in 90:
		await frames(1)
		if body.global_position.distance_to(body.carry_target) < .02:return

## Stands in front of wherever `build` is until it is aimed at.
func aim_build(build: String) -> bool:
	var point := middle(build)
	for reach in [1.3,.9]:
		for side in [Vector3.FORWARD,Vector3.BACK,Vector3.LEFT,Vector3.RIGHT]:
			await aim("in front of "+build,point,Vector3(point.x+side.x*reach,.025,point.z+side.z*reach))
			if target().get("build","") == build and game.automation.access_error().is_empty():return true
	return false

## E on a bare build where it stands.
func take_home(build: String) -> void:
	expect(await aim_build(build),build+": aimed at where it stands: "+str(target().get("type",""))+" "+str(target().get("build","")))
	driver.tap(KEY_E)
	await frames(3)
	expect(at(build) == "held",build+": E takes the bare one into the hands "+toast())
	await caught_up(game.bodies[build])

## The carried build hung on `station` by a click from the bench's front.
func hang(build: String, station: String) -> void:
	await aim("at the front of the bench, at stand "+LETTERS.get(station,station),game.stations[station].global_position,front(station))
	await caught_up(game.bodies[build])
	click()
	await frames(3)
	expect(at(build) == "station:"+station,build+": a click hangs it on "+station+": "+at(build)+" "+toast())

## E on the hung build from the bench's front.
func lift(build: String) -> void:
	var station: String = at(build).trim_prefix("station:")
	await aim("at the front of the bench, at "+build,middle(build),front(station))
	driver.tap(KEY_E)
	await frames(3)

## The part of `kind` in hand or in the selected pocket: from the pocket it is
## already in, else by E at its place on the core shelves.
func fetch(kind: String) -> bool:
	if game.model.definitions.parts[kind].carry_class == "pocket" and driver.select_kind(kind):
		await frames(2)
		return true
	var bin: Node3D = game.bins.get(kind)
	if bin == null:
		expect(false,kind+" has a shelf place")
		return false
	var point: Vector3 = game.storage.aim_point(bin)
	# The drawers are close set: stand then crouch, straight on then to a side,
	# until the prompt names this one.
	var seen: Array = []
	for crouch in [false,true]:
		for place in [[1.2,0.0],[.8,0.0],[1.6,0.0],[1.0,.4],[1.0,-.4]]:
			await stand_up()
			var feet: Vector3 = point+bin.global_basis.z*place[0]+bin.global_basis.x*place[1]
			feet.y = .025
			await aim("in front of the "+kind+" shelf",point,feet)
			if crouch:
				driver.tap(KEY_C)
				await frames(20)
				driver.look(point)
				await frames(2)
				game.hud.refresh()
			seen.append(shown())
			if names(kind):break
		if names(kind):break
	if not names(kind):print("never aimed at ",kind," in ",bin.global_position,": ",seen)
	driver.tap(KEY_E)
	await frames(3)
	await stand_up()
	var got: bool = game.model.pocket_for(kind) >= 0 or (not game.model.held_item().is_empty() and game.model.items[game.model.held_item()].kind == kind)
	expect(got,"E at the shelf takes "+kind+": "+shown()+" "+toast())
	return got

## Whether the prompt is `kind`'s shelf or drawer.
func names(kind: String) -> bool:return shown().to_lower().get_slice("\n",0).get_slice(" ",0) == kind

func stand_up() -> void:
	if not game.crouched:return
	driver.tap(KEY_C)
	await frames(20)

## Drags a stand's TURN dial or TILT wheel to `goal` radians, from the front.
func turn_to(station: String, axis: String, goal: float) -> void:
	var delta: float = wrapf(goal-float(work.stands[station][axis]),-PI,PI)
	if absf(delta) < .02:return
	var node: Node3D = work.stands[station].dial if axis == "turn" else work.stands[station].wheel
	await aim("at the front of the bench, at the stand "+axis,node.global_position,front(station))
	expect(target().get("action","") == axis+":"+station,"the "+axis+" control of "+station+" is aimed at: "+str(target().get("action","")))
	var motion: float = delta/Stands.SENSITIVITY
	await driver.drag(Vector2(motion,0) if axis == "turn" else Vector2(0,motion),6)

## The TURN angle that brings `point` round to the player's side, at this TILT.
func facing(station: String, point: Vector3) -> float:
	var offset: Vector3 = point-game.stations[station].global_position
	var about: float = work.turn_axis(station).y
	if absf(about) < .3 or Vector2(offset.x,offset.z).length() < .03:return work.stands[station].turn
	return wrapf(float(work.stands[station].turn)-atan2(offset.x,offset.z)*signf(about),-PI,PI)

## Poses `station` and looks from the bench's front until `seen` says the point
## `of` is under the crosshair and usable. Tries the pose as it is first, then
## TILT and TURN; returns what it saw when nothing worked, else "".
func find_view(station: String, of: Callable, seen: Callable, label: String) -> String:
	var tried: Array = []
	for tilt in [null,PI,0.0,PI/2,-PI/2]:
		if tilt != null:await turn_to(station,"tilt",tilt)
		var turned: Array = [null] if tilt == null else ([facing(station,of.call()),facing(station,of.call())+PI/2,facing(station,of.call())-PI/2] if not winder.holds(station) else [null])
		for turn in turned:
			if turn != null:
				if winder.holds(station):continue
				await turn_to(station,"turn",wrapf(turn,-PI,PI))
			for along in ALONG:
				await aim(label,of.call(),front(station,along))
				if seen.call():return ""
				var found := target()
				tried.append("%s %s %s"%[found.get("type",""),found.get("sid",found.get("action","")),game.automation.access_error()])
	return "; ".join(tried.slice(-6))

## One connection fitted by hand: the part fetched, the stand posed, the ghost
## green, a click.
func fit(build: String, sid: String) -> void:
	var kind: String = game.model.slot_definition(build,sid).accepts
	var held: String = game.model.held_item()
	if held.is_empty() or game.model.items[held].kind != kind:
		if not await fetch(kind):return
	var station: String = at(build).trim_prefix("station:")
	var error := await find_view(station,func():return game.components.slot_point(build,sid),func():
		var found := target()
		return found.get("type","") == "component" and found.get("owner","") == build and found.get("sid","") == sid and game.automation.access_error().is_empty(),
		"at the front of the bench, at "+build+" "+sid)
	expect(error.is_empty(),build+" "+sid+": in sight and in reach from the bench's front ("+error+")")
	if not error.is_empty():return
	await frames(1)
	expect(game.ghost.visible and game.ghost_material.albedo_color.is_equal_approx(game.SNAP_READY_COLOR),build+" "+sid+": its ghost is green")
	click()
	await frames(3)
	expect(filled(build,sid),build+" "+sid+": a click fits the "+kind+" "+toast())

## Aims at `station`'s TURN dial from the bench's front, stepping along the bench
## if a connection on the build is in the way.
func at_dial(station: String) -> void:
	var dial: Node3D = work.stands[station].dial
	for along in ALONG:
		await aim("at the front of the bench, at the stand's TURN",dial.global_position,front(station,along))
		if str(target().get("action","")).ends_with(":"+station):return

## Holds E on the dial until `layer` has `turns` turns, then lets go unless
## `keep`. Returns the physics ticks it took.
func wind(build: String, layer: String, turns: float, keep := false) -> int:
	driver.key(KEY_E)
	var ticks := 0
	while winder.turns_of(build,layer) < turns and ticks < 1600:
		await frames(1)
		ticks += 1
	if not keep:driver.key(KEY_E,false)
	await frames(1)
	return ticks

## Turns of `layer` drawn one by one; 0 once the layer is its own mesh again.
func turns_drawn(build: String, layer: String) -> int:
	var holder: Node = game.bodies[build].get_node_or_null("Turns_"+layer)
	return 0 if holder == null else holder.get_children().filter(func(turn):return turn.visible).size()

func layer_mesh(build: String, layer: String) -> MeshInstance3D:
	return winder._slot_mesh(build,winder.coils[build][layer])

## The page's slots of `build`, in page order.
func page_slots(build: String, page: int) -> Array:
	return game.runtime.definition(build).manual[page].slots

func page_done(build: String, page: int) -> bool:
	return game.manual_progress.status(build,page) == "done"

## Setup only: `build` hung on `station` with the parts of its first `pages`
## pages supplied.
func supply(build: String, station: String, pages: int) -> void:
	var permitted: Array = []
	for page in pages:permitted.append_array(page_slots(build,page))
	var error: String = game.automation.suspend_at_station(build,station)
	expect(error.is_empty(),"setup: "+build+" on "+station+" "+error)
	Staging.fill(game,build,permitted)
	game.refresh_assembly_collision(build)
	await frames(4)
