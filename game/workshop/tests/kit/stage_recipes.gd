extends RefCounted
## Named mid-stage states for staged-save fixtures: a stage boundary plus a few
## supplied machine moves, so a long test can be split into cases that each
## start partway through (crane_ride_test, then crane_ride_landing_test from
## the hip hanging in free flight). Supplied progress through the same console
## commands stage setup uses, never player evidence. A name that is a stage is
## its own base and needs no moves.
const Stages = preload("res://scripts/build_stages.gd")
const Codec = preload("res://scripts/pose_codec.gd")
## Recipe -> the stage boundary it starts from.
const BASES = {"pelvis_flight": "pelvis", "pelvis_seated": "pelvis"}

static func is_recipe(name: String) -> bool:return BASES.has(name)
static func base(name: String) -> String:return BASES.get(name,name)
static func known(name: String) -> bool:return is_recipe(name) or name in Stages.ALL

## Applies a recipe's moves to a workshop at its base boundary. Returns why not.
static func make(game: Node, name: String) -> String:
	match name:
		"pelvis_flight":return _pelvis_flight(game)
		"pelvis_seated":return _pelvis_seated(game)
	return ""

## Why a restored workshop is not in the named state (empty when it is).
static func errors(game: Node, name: String) -> Array[String]:
	if not is_recipe(name):return Stages.new(game).stage_errors(name)
	var problems: Array[String] = []
	match name:
		"pelvis_flight":
			var crane=game.equipment.get_equipment("service_crane")
			if not (crane.ride.carrying() and crane._crane_owned() and crane.attached_count()==crane.required_ends and crane.task=="pelvis"):
				problems.append("The hip should hang on the hook in free flight.")
		"pelvis_seated":
			var crane=game.equipment.get_equipment("service_crane")
			var jaws=game.equipment.get_equipment("module_supports")
			if not (crane._installed() and crane.attached_count()==0 and crane.station=="receiver" and not crane.raised and game.model.assemblies.pelvis.location=="support:pelvis_gantry" and not jaws.support_secured()):
				problems.append("The hip should sit released on the gantry, jaws open, the empty hook above it.")
	return problems

## The hip lifted off the heavy module rig on its four magnets, hanging in free
## flight as a ride's held Space leaves it; the upper gantry is still closed and
## nobody is aboard the platform.
static func _pelvis_flight(game: Node) -> String:
	var stages = Stages.new(game)
	var crane = game.equipment.get_equipment("service_crane")
	if crane.next_route()!="pelvis":return "pelvis_flight: the next pickup is "+crane.next_route()+"."
	var error: String = stages._commands(crane,(["pickup"] if crane.station!="source" else [])+["down"])
	if not error.is_empty():return "pelvis_flight: "+error
	stages.supply_rig(crane,true)
	error = stages._commands(crane,["up"])
	if not error.is_empty():return "pelvis_flight: "+error
	crane.ride.apply({"load":Codec.pose(crane.load_pose())})
	return ""

## The hip seated on the gantry bearings with the magnets released and the jaws
## still open, the crane lowered on it, the upper gantry open: where a rider's
## release on the magnet switch leaves it.
static func _pelvis_seated(game: Node) -> String:
	var stages = Stages.new(game)
	var crane = game.equipment.get_equipment("service_crane")
	if crane.next_route()!="pelvis":return "pelvis_seated: the next pickup is "+crane.next_route()+"."
	var error: String = stages.gantry_front("upper",true)
	if error.is_empty():error = stages._commands(crane,(["pickup"] if crane.station!="source" else [])+["down"])
	if not error.is_empty():return "pelvis_seated: "+error
	stages.supply_rig(crane,true)
	error = stages._commands(crane,["up","go:receiver","down"])
	if not error.is_empty():return "pelvis_seated: "+error
	# Released and still lowered: held Space from the platform lifts the empty hook.
	stages.supply_rig(crane,false)
	return ""
