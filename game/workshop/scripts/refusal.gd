extends RefCounted
## Which control a refusal sends the player to, kept apart from its words: words may change,
## and two refusals may read the same, while each still lights its own control.
##
## Whatever refuses says so with to(), or a machine with its own ask(). That goes into the
## record of the ask under way, and only the answer that comes back keeps its control there:
## one check may throw the first answer away, or ask another machine that says the same words.
## - Who asks several things for one answer opens a record of its own: asked(), or open(),
##   fresh() before each and close().
## - Who shows the answer to the player reads its control at that moment, with show().
## - Who keeps an answer for later keeps its way() too, and gives both back with again().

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
const CONNECTED = "Plug in both ends"
const NO_ROOM = "No room left"
const NONE_LEFT = "None left"
const STAND_TAKEN = "Stand is taken"
const CLOSER = "Get closer"
const UNSEEN = "Can't see from here"
const CROUCH = "Crouch"
const STAND_UP = "Stand up"
const AIM = "Aim at the glow"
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

## The answers of the ask under way, by their words: {"machine", "way"}.
static var _record: Dictionary = {}
## The words the player was shown, with the control each sent them to.
static var _shown: Dictionary = {}
## The answer manual_refusal() just gave the guidance, taken by it at once.
static var _answer: Dictionary = {}

## `words`, which send the player to what `machine` knows as `way`: a control's action, or
## several (WorkshopEquipment.way_controls()).
static func to(machine: String, way: Variant, words: String) -> String:
	return again(words,{"machine":machine,"way":way if way is Array else [way]})

## An answer given again, with the control it was given with; {} is none.
static func again(words: String, sent: Dictionary) -> String:
	if sent.is_empty():_record.erase(words)
	else:_record[words] = sent
	return words

## What `ask` answers, with only that answer's control: nothing else it asked on the way counts.
static func asked(ask: Callable) -> String:
	var outer := open()
	return close(outer,str(ask.call()))

## A record of its own, for close() to give the old one back with only `words` added.
static func open() -> Dictionary:
	var outer := _record
	_record = {}
	return outer
static func close(outer: Dictionary, words: String) -> String:
	var sent := way(words)
	_record = outer
	return words if words.is_empty() else again(words,sent)

## Forgets what was answered so far in this record: a new ask begins.
static func fresh() -> void:
	if not _record.is_empty():_record = {}

## The player reads `words` now: refusal_controls() lights their own control from here on, or none.
static func show(words: String, sent: Dictionary = way(words)) -> void:_shown[words] = sent

## An answer for the guidance, which looks its controls up in the same breath.
static func answer(ask: Callable) -> String:
	var words := asked(ask)
	_answer = {"words":words,"sent":way(words)}
	return words

## Where `words` send the player, for the guidance: the answer just given to it, or what was shown.
static func take(words: String) -> Dictionary:
	var given := _answer
	_answer = {}
	return given.sent if given.get("words","") == words else _shown.get(words,{})

## What keeps the player from a control only for now: where they stand, what they hold, or
## something still on its way.
static func passing(words: String) -> bool:
	return words in [CLOSER,UNSEEN,CROUCH,STAND_UP,STEP_BACK,STAY_CLOSE,HANDS_FULL,MOVING,PAUSED,"Step off the gantry","Climb out"] or \
		words.begins_with("Wait for") or words.begins_with("Get on ") or words.begins_with("Stand on ")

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

## Where the answer `words` sends the player: {"machine", "way"}, or {}. Read it right after the ask.
static func way(words: String) -> Dictionary:return _record.get(words,{})

## Whether `words` send the player to `machine`'s control `control`. Tests ask this, so the words stay free to change.
static func sends(words: String, machine: String, control: String) -> bool:
	var asked := way(words)
	return asked.get("machine","") == machine and asked.way.has(control)
