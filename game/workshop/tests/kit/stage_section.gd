extends "res://tests/kit/harness.gd"
## Independent section fixture. Earlier work is supplied by the shared sequence;
## assertions belong to the section that exercises them.
const Stages=preload("res://scripts/build_stages.gd")
var game: Node
var rail: Node
var carrier: Node
var stages: RefCounted

func _initialize() -> void:call_deferred("run")

## Loads the runner's save at `stage` when it made one, else stages here.
func start(stage: String) -> bool:
	game=await boot_fixture(stage)
	var error: String=""
	if game==null:
		var Recipes=preload("res://tests/kit/stage_recipes.gd")
		game=await boot_workshop();stages=Stages.new(game)
		error=await stages.run_to(Recipes.base(stage))
		if error.is_empty():error=await Recipes.make(game,stage)
	else:stages=Stages.new(game)
	rail=game.equipment.get_equipment("leg_rail");carrier=game.equipment.get_equipment("foot_carrier")
	expect(error.is_empty(),"shared sequence reaches "+stage+": "+error)
	return error.is_empty()

func settle(controller: Node, limit: int = 1600) -> bool:return stages.settle(controller,limit).is_empty()

func command(controller: Node, action: String) -> bool:
	var error: String=stages.command(controller,action)
	expect(error.is_empty(),controller.equipment_id+" accepts and completes "+action+": "+error)
	return error.is_empty()

func teleport_to_crane() -> String:return await PlayerDriver.new(game).teleport_to_crane()

func supply_rig(crane: Node, attached: bool) -> void:stages.supply_rig(crane,attached)

## The foot rig's controls run to their stops: lift, drive, tip (the dock),
## or T05's back-off, lower, tip upright, drive home and lower.
func dock(carrier: Node) -> bool:
	var error: String=stages.dock_foot(carrier)
	expect(error.is_empty(),"the foot rig docks the foot (lift, drive, turn): "+error)
	return error.is_empty()
func send_home(carrier: Node) -> bool:
	var error: String=stages._carrier_jogs(carrier,["drive-","lift-","turn-","drive-","lift-"])
	expect(error.is_empty(),"the foot rig backs off, lowers and goes home: "+error)
	return error.is_empty()

## Holds one leg rig arrow as Hold E does until it reaches its next stop.
func jog(controller: Node, action: String) -> bool:
	var error: String=stages.jog(controller,action)
	expect(error.is_empty(),controller.equipment_id+" holds "+action+" to its stop: "+error)
	return error.is_empty()

func index_to(x: float) -> bool:
	var error: String=stages.index_to(rail,x)
	expect(error.is_empty(),"transfer table lever reaches X"+str(x)+": "+error)
	return error.is_empty()

## One tailstock stroke (in, away, open) as the player's push or pull runs it.
func tail_stroke(kind: String) -> bool:
	var error: String=stages.tail_stroke(rail,kind)
	expect(error.is_empty(),"tailstock "+kind+" completes: "+error)
	return error.is_empty()

func head_stroke(kind: String) -> bool:
	var error: String=stages.head_stroke(rail,kind)
	expect(error.is_empty(),"headstock "+kind+" completes: "+error)
	return error.is_empty()

## Diagnostics operate the fronts explicitly; the crane and leg rig only query.
func gantry_front(front: String, open: bool) -> bool:
	var error: String=stages.gantry_front(front,open)
	var access=game.equipment.get_equipment("workshop_access")
	var reached: bool=access.front_open(front) if open else access.front_closed(front)
	expect(error.is_empty() and reached,"explicit "+front+" front "+("OPEN" if open else "CLOSE")+" completes: "+error)
	return error.is_empty() and reached
