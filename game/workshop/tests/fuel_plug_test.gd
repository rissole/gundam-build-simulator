extends "res://tests/chamber_bed_test.gd"
## The first engine's fuel plug by real input, from its drawers in aisle 8 to stand G of Workbench 4:
## the spring holds what goes on it up out of the plug's mouth, E held with the mouse circled screws the
## seat ring down, and E held on the valve opens it until it is let go. Half screwed in it stays.
const PLUG := "booster_fuel_plug_1"
const Target = preload("res://scripts/rig_target.gd")
var machine: Node
var spec: Dictionary

func work_on(id: String) -> void:
	build = id
	station = game.runtime.definition(id).only_station
	bench = bench_of(station)

func run() -> void:
	started = Time.get_ticks_msec()
	adopt(await boot_workshop("booster_axles"))
	machine = game.equipment.get_equipment("fuel_plug")
	spec = machine.plugs[PLUG].spec
	# Setup only: both axles stand finished on their block (axle_build_test, axle_swap_test).
	var stages := Stages.new(game)
	for id in Stages.BOOSTER_AXLES[0]:
		stages._on_stand(id);stages._fill(id)
		expect(game.equipment.get_equipment("axle_nut").finished(id),"setup: "+id)
	await frames(6)
	work_on(PLUG)
	expect(tracked() == [PLUG,0],"the manual asks for the fuel plug: "+str(tracked()))
	expect(game.manual_placement_guidance.placements().any(func(place):return place.get("pickup","") == PLUG),"its body is lit in its drawer")
	if await from_drawer() and await filled_up() and await screwed_down() and await pressed():
		expect(game.build_finished(PLUG) and tracked() == ["booster_engine_1",0],"the plug is finished and the manual goes on: "+str(tracked()))
		await cart_up()
		await kept("the finished plug",1.0)
	expect(game.model.integrity_errors().is_empty(),"every piece is in one place: "+str(game.model.integrity_errors()))
	finish("FUEL_PLUG")

## Nothing but the finished plug brings the engine cart up, its own pads on it, and the crane may start.
func cart_up() -> void:
	var cart: Node3D = game.equipment.get_equipment("engine_cart")
	expect(cart.needed() and cart.way < .2 and cart.start_error() != "","the engine cart is on its way: %.2f '%s'"%[cart.way,cart.start_error()])
	for i in 60:
		if cart.way == 1.0:break
		await frames(10)
	expect(cart.way == 1.0 and cart.blocked_reason.is_empty() and cart.start_error().is_empty(),"it comes all the way up: %.3f '%s' '%s'"%[cart.way,cart.blocked_reason,cart.start_error()])

func from_drawer() -> bool:
	var drawer: Node3D = game.components.drawer_of(PLUG)
	expect(drawer != null,"the plug's body lies in a drawer")
	if drawer == null:return false
	var point: Vector3 = drawer.global_transform*Vector3(0,.02,.27)
	for reach in [1.2,.9,1.5]:
		var feet: Vector3 = point+drawer.global_basis.z*reach
		await aim("in aisle 8, at the plug bodies' drawer",point,Vector3(feet.x,.025,feet.z))
		if aimed("assembly","build",PLUG):break
	expect(aimed("assembly","build",PLUG),"the drawer offers the body: "+told()+" "+shown())
	driver.tap(KEY_E)
	await frames(6)
	expect(at(PLUG) == "held","E takes it out: "+at(PLUG)+" "+toast())
	return at(PLUG) == "held" and await set_on_bench()

## Every place is seen as the plug hangs: nothing here asks for a turn.
func turned(_title: String) -> bool:return false

## How far a piece stands out of its seat, along the plug.
func out(sid: String) -> float:
	var mesh: MeshInstance3D = machine._mesh(PLUG,sid)
	return (mesh.transform.origin-game.runtime.local_slot_pose(PLUG,sid,false).origin).y

func filled_up() -> bool:
	for sid in [spec.spring,spec.valve,spec.seal,spec.ring]:
		var up: Vector3 = game.slot_pose(PLUG,sid).origin-game.runtime.node(PLUG).global_transform*game.runtime.local_slot_pose(PLUG,sid,false).origin
		expect(sid == spec.spring or absf(up.length()-machine.PROUD) < .0002,sid+": its place is up on the spring: %.4f"%up.length())
		if not await taken(sid) or (await fitted([sid],"Fuel plug")).is_empty():return false
	await frames(4)
	for sid in [spec.valve,spec.seal,spec.ring]:expect(absf(out(sid)-machine.PROUD) < .0002,"the spring holds "+sid+" up: %.4f"%out(sid))
	expect(not page_done(PLUG,0) and machine.controls().size() == 1,"the seat ring is on and still to be screwed down")
	return true

## The machine's own cue for `command`: its ghost, amber, and arrowheads before the hand starts.
func lit(command: String) -> void:
	expect(machine.ghost.is_visible_in_tree() and machine.goal == command and machine.ghost.material.get_shader_parameter("glow_color").is_equal_approx(Target.GHOST_COLOR),command+": where it goes shows")
	expect(machine.arrows.ghost.is_visible_in_tree() and machine.arrows.ghost.get_children().size() >= 2,command+": arrowheads show the way")
	expect(not game.manual_control_guidance.asked_entries().is_empty(),command+": its piece is lit")

func reached(command: String) -> bool:
	var action := command+":"+PLUG
	await aim("workbench, at the "+command,machine._spot(PLUG,command),front(station))
	driver.look(machine._spot(PLUG,command))
	await frames(2)
	return aimed("equipment","action",action)

func screwed_down() -> bool:
	lit("screw")
	await hands_full("the seat ring")
	var there := await reached("screw")
	expect(there and key_line() == "Hold E Screw in","the seat ring is offered: "+told()+" '"+key_line()+"' "+shown().replace("\n"," | "))
	if not there:return false
	driver.key(KEY_E);await frames(2)
	await driver.circle(1.0,60.0,72)
	expect(not machine.arrows.ghost.visible,"the arrowheads are gone once it turns")
	driver.key(KEY_E,false);await frames(3)
	var half := out(spec.ring)
	expect(half > .001 and half < machine.PROUD-.001 and is_equal_approx(out(spec.valve),half),"let go half way, it stays and holds the valve there: %.4f"%half)
	await kept("the seat ring half screwed in",machine.plugs[PLUG].wound)
	if not await reached("screw"):return false
	driver.key(KEY_E);await frames(2)
	await driver.circle(2.0,60.0,96)
	driver.key(KEY_E,false);await frames(3)
	expect(absf(out(spec.ring)) < .0001 and absf(out(spec.valve)) < .0001,"screwed down, all are in the plug: %.4f"%out(spec.ring))
	expect(machine.controls().map(func(entry):return entry.action) == ["press:"+PLUG] and not page_done(PLUG,0),"then the valve is offered")
	return true

func pressed() -> bool:
	lit("press")
	await hands_full("the fuel valve")
	var there := await reached("press")
	expect(there and key_line() == "Hold E Press","the valve is offered: "+told()+" '"+key_line()+"' "+shown().replace("\n"," | "))
	if not there:return false
	driver.key(KEY_E);await frames(4)
	driver.key(KEY_E,false);await frames(8)
	expect(is_zero_approx(out(spec.valve)) and not page_done(PLUG,0),"a short tap doesn't open it")
	driver.key(KEY_E);await frames(24)
	expect(absf(out(spec.valve)+machine.OPEN) < .0001 and is_zero_approx(out(spec.seal)),"held, the valve is off its seal: %.4f"%out(spec.valve))
	expect(machine.ghost.material.get_shader_parameter("glow_color").is_equal_approx(Target.GHOST_READY_COLOR) and not page_done(PLUG,0),"green while it is open")
	expect(machine.validate(machine.capture()).is_empty() and machine.capture()[PLUG].made.has("press"),"a save made now has it pressed")
	driver.key(KEY_E,false);await frames(12)
	expect(is_zero_approx(out(spec.valve)) and page_done(PLUG,0) and machine.controls().is_empty(),"let go, the spring shuts it and it is done")
	return page_done(PLUG,0)

func kept(what: String, wound: float) -> void:
	path = "user://fuel-plug-%d.json"%OS.get_process_id()
	game.save.path = path
	var error: String = game.save.save_now()
	var before: Dictionary = Roundtrip.state(game)
	var loaded: Node = await Roundtrip.boot_isolated(self,path)
	var differences: Array = Roundtrip.differences(before,Roundtrip.state(loaded))
	expect(error.is_empty() and loaded.restored_save and differences.is_empty() and is_equal_approx(loaded.equipment.get_equipment("fuel_plug").plugs[PLUG].wound,wound),what+" is the same after a load: "+error+" "+"; ".join(differences))
	loaded.get_parent().free()
	preload("res://scripts/workshop_save.gd").delete(path)
	await frames(2)
