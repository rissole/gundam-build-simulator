extends RefCounted
## Plain names for refusals: errors always say what is moving and what it hits,
## never "it" (AGENTS.md "Player-facing text"). Node names are internal ids and
## are never shown; a collider is named by a `player_name` meta on it or an
## ancestor, by the part or assembly it is, by its equipment, or by a fixed
## word for the kind of scenery its id names.

## Equipment by id, as the hangar would paint it.
const EQUIPMENT = {
	"foot_jig":"Foot cradle","module_supports":"module stand","core_guide":"core guide",
	"backpack_hinge":"backpack hinge","arm_cassette":"arm cassette","left_shoulder":"shoulder stand",
	"right_shoulder":"shoulder stand","leg_rail":"leg rail","left_lift":"work lift","right_lift":"work lift",
	"left_shelf":"lift shelf","right_shelf":"lift shelf","service_crane":"crane","foot_carrier":"foot carrier",
	"joint_restraints":"joint brace","workshop_access":"gantry","mobile_platform":"mobile platform",
	"rope_access":"rope rig","work_stands":"workbench stand","hip_rig":"hip rig","sole_pallets":"sole pallet",
}
## Scenery by the first word its id contains; order matters ("gantry_jaw" is gantry).
const SCENERY = [
	["gantry","gantry"],["wing","gantry"],["crane","crane"],["lift","lift"],["elevator","lift"],
	["shelf","shelf"],["drawer","parts drawer"],["table","table"],["bench","workbench"],["stand","stand"],
	["pallet","pallet"],["cassette","arm cassette"],["rope","rope rig"],["davit","rope rig"],["boom","rope rig"],
	["stair","stairs"],["ramp","ramp"],["door","door"],["wall","wall"],["roof","roof"],["truss","roof"],
	["floor","floor"],["rail","railing"],["guard","railing"],["post","railing"],["store","storage rack"],
	["saddle","storage rack"],["pad","storage rack"],["bulky","storage rack"],["jaw","storage rack"],
]

## "FA-100-A · Outer rear rail" -> "Outer rear rail"; "Left foot · frame-up build" -> "Left foot".
static func short(title: String) -> String:
	var parts: PackedStringArray = title.split(" · ")
	if parts.size() < 2:return title
	var first: String = parts[0]
	var numbered: bool = not first.contains(" ") and first.contains("-") and first.to_upper() == first
	return parts[1] if numbered else first

## A name inside a sentence: "Ankle ring" -> "ankle ring"; part numbers stay.
static func inline(name: String) -> String:
	if name.length() > 1 and name[0] != name[0].to_lower() and name[1] == name[1].to_lower() and name[1] != name[1].to_upper():
		return name[0].to_lower()+name.substr(1)
	return name

static func part(model, kind: String) -> String:
	var definition: Dictionary = model.definitions.parts.get(kind,{})
	if definition.is_empty():return kind
	return str(definition.get("short_title",short(str(definition.get("title",kind)))))

static func assembly(model, id: String) -> String:
	if not model.assemblies.has(id):return id
	var definition: Dictionary = model.definitions.assemblies.get(model.assemblies[id].definition,{})
	return str(definition.get("short_title",short(str(definition.get("title",id)))))

## A carried or loose body: its part, or the assembly it belongs to.
static func body(model, node: Node) -> String:
	if node.has_meta("assembly_id"):return assembly(model,model.top_level(str(node.get_meta("assembly_id"))))
	if node is WorkshopPart and not node.kind.is_empty():return part(model,node.kind)
	return ""

## The player's name for a collider, or "" when nothing names it.
static func obstacle(model, collider: Object) -> String:
	if not collider is Node:return ""
	var node: Node = collider
	if node.has_meta("blockout_id"):return scenery(str(node.get_meta("blockout_id")))
	var named: String = body(model,node)
	if not named.is_empty():return named
	while node != null:
		if node.has_meta("player_name"):return str(node.get_meta("player_name"))
		var id: Variant = node.get("equipment_id")
		if id is String and EQUIPMENT.has(id):return EQUIPMENT[id]
		node = node.get_parent()
	return scenery(str(collider.name))

static func scenery(id: String) -> String:
	var lower: String = id.to_lower()
	for entry in SCENERY:
		if lower.contains(entry[0]):return entry[1]
	return ""

## One short refusal for a carried body that cannot reach its destination:
## what is carried, what it hits, and what to do next.
static func blocked(model, carried: Node, contact: Dictionary) -> String:
	if contact.is_empty():return ""
	var moving: String = body(model,carried)
	if moving.is_empty():moving = "The part"
	var hit: String = obstacle(model,contact.get("collider"))
	if hit.is_empty() or hit == moving:return "%s is blocked. Try from another side." % moving
	return "%s hits the %s. Try from another side." % [moving,inline(hit)]
