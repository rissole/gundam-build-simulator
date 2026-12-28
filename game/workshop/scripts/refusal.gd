extends RefCounted
## Which control a refusal sends the player to, kept apart from its words: words may change,
## and two refusals may read the same, while each still lights its own control.
##
## Whatever refuses says so with to(), or a machine with its own ask(). The guidance looks the
## words up right after they were said (EquipmentRegistry.refusal_controls()), so where two
## refusals share their words, the one the player just met wins.

## What drives a machine that is in the way or is to be used, by its player name (player_names.gd EQUIPMENT).
const DRIVEN_BY = {"crane":["service_crane","ride:teleport"],"parts trolley":["parts_trolley","push"],
	"floor hoist":["floor_hoist","push"],"mobile platform":["mobile_platform","operate"]}

## The shared words (design/game/error-words.md): one situation, one line, wherever it is met.
const HANDS_FULL = "Hands full"
const EMPTY_HANDED = "Nothing in your hands"
const POCKETS_IT = "Goes in your pocket"
const BY_HAND = "Carry by hand"
const WRONG_PLACE = "Wrong place"
const WRONG_LOAD = "Wrong load"
const FITTED = "Already fitted"
const NO_ROOM = "No room left"
const STAND_TAKEN = "Stand is taken"
const CLOSER = "Get closer"
const UNSEEN = "Can't see from here"
const STEP_BACK = "Step back"
const STAY_CLOSE = "Stay close"
const IN_THE_WAY = "Something's in the way"
const WRONG_SIDE = "Wrong side"
const OTHER_WAY = "Other way"
const MOVING = "Still moving"
const PAUSED = "Game is paused"
const LOAD_DOWN = "Put the load down"
const RAISE_CRANE = "Raise the crane"
const LOWER_CRANE = "Lower the crane"
const MAGNETS_OFF = "Release the magnets"
const MAGNETS_STAY = "Keep the magnets on"

static var _ways: Dictionary = {}

## `words`, which send the player to what `machine` knows as `way`: a control's action, or
## several (WorkshopEquipment.way_controls()).
static func to(machine: String, way: Variant, words: String) -> String:
	_ways[words] = {"machine":machine,"way":way if way is Array else [way]}
	return words

## `words` about a machine, by its player name: what drives it lights. Anything else has no control.
static func machine(named: String, words: String) -> String:
	return to(DRIVEN_BY[named][0],DRIVEN_BY[named][1],words) if DRIVEN_BY.has(named) else words

## "Move the crane": what is in the way, by its player name.
static func move(named: String) -> String:return machine(named,"Move the %s" % named)

## "Use the crane", or "Use a workbench" for work any stand takes. "" is a place with no name.
static func use(named: String) -> String:
	if named.is_empty():return WRONG_PLACE
	return "Use a workbench" if named.begins_with("workbench") else machine(named,"Use the %s" % named)

## A crane that is down or still holds the load, from anything else: the teleporter takes the player to it.
static func crane(words: String) -> String:return machine("crane",words)

## The gantry front, "upper" or "lower", that has to move first.
static func gantry(front: String, way: String) -> String:
	return to("workshop_access",front+"_"+way,"%s the %s gantry" % [way.capitalize(),front])

## Where `words` last sent the player: {"machine", "way"}, or {}.
static func way(words: String) -> Dictionary:return _ways.get(words,{})

## Whether `words` send the player to `machine`'s control `control`. Tests ask this, so the words stay free to change.
static func sends(words: String, machine: String, control: String) -> bool:
	var asked := way(words)
	return asked.get("machine","") == machine and asked.way.has(control)
