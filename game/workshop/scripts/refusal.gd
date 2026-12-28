extends RefCounted
## Which control a refusal sends the player to, kept apart from its words: words may change,
## and two refusals may read the same, while each still lights its own control.
##
## Whatever refuses says so with to(), or a machine with its own ask(). The guidance looks the
## words up right after they were said (EquipmentRegistry.refusal_controls()), so where two
## refusals share their words, the one the player just met wins.

## What takes a machine out of another's way, by its player name (player_names.gd EQUIPMENT).
const MOVED_BY = {"crane":["service_crane","ride:teleport"],"parts trolley":["parts_trolley","push"],
	"floor hoist":["floor_hoist","push"],"mobile platform":["mobile_platform","operate"]}

static var _ways: Dictionary = {}

## `words`, which send the player to what `machine` knows as `way`: a control's action, or
## several (WorkshopEquipment.way_controls()).
static func to(machine: String, way: Variant, words: String) -> String:
	_ways[words] = {"machine":machine,"way":way if way is Array else [way]}
	return words

## `words`, about what stands in the way, by its player name. Only a machine has a control to light.
static func away(named: String, words: String) -> String:
	return to(MOVED_BY[named][0],MOVED_BY[named][1],words) if MOVED_BY.has(named) else words

## Where `words` last sent the player: {"machine", "way"}, or {}.
static func way(words: String) -> Dictionary:return _ways.get(words,{})

## Whether `words` send the player to `machine`'s control `control`. Tests ask this, so the words stay free to change.
static func sends(words: String, machine: String, control: String) -> bool:
	var asked := way(words)
	return asked.get("machine","") == machine and asked.way.has(control)
