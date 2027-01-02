extends RefCounted
## Plain names for refusals: errors always say what is moving and what it hits,
## never "it" (AGENTS.md "Player-facing text"). Node names are internal ids and
## are never shown; a collider is named by a `player_name` meta on it or an
## ancestor, by the part or assembly it is, by its equipment, or by a fixed
## word for the kind of scenery its id names.

const Refusal = preload("res://scripts/refusal.gd")
## Equipment by id, as the hangar would paint it.
const EQUIPMENT = {
	"foot_jig":"Foot cradle","module_supports":"heavy module rig","core_guide":"core guide",
	"backpack_hinge":"backpack hinge","arm_cassette":"arm rig","left_shoulder":"shoulder stand",
	"right_shoulder":"shoulder stand","leg_rail":"leg rail","left_lift":"work lift","right_lift":"work lift",
	"left_shelf":"lift shelf","right_shelf":"lift shelf","service_crane":"crane","foot_carrier":"foot rig",
	"joint_restraints":"joint brace","workshop_access":"gantry","mobile_platform":"mobile platform",
	"rope_access":"rope rig","work_stands":"workbench stand","hip_rig":"hip rig","sole_pallets":"sole pallet","knee_ram":"knee ram","shin_latches":"harness clamp","line_couplings":"pipe coupling","parts_trolley":"parts trolley","chest_lift":"chest lift","chest_trestles":"trestles","chest_stands":"floor stands","floor_hoist":"floor hoist",
	"coil_winder":"coil winder","engine_crank":"hand knob","band_handle":"clamp handle","pump_drive":"booster pump","ring_catch":"ring catch","left_cup_tools":"trestles","left_socket_fork":"socket stand","left_hub_drive":"shoulder motor","cup_tools":"trestles","socket_fork":"socket stand","armour_drive":"armour stand","hatch_drive":"hatch","intake_drive":"intake","hub_drive":"shoulder motor","mount_latch":"cockpit mount","cockpit_bench":"cockpit bench","cockpit_work":"cockpit","pedal_bench":"pedals","seat_work":"pilot’s seat","chamber_build":"booster chamber","chamber_frames":"crane frame","chamber_valve":"valve disc","fuel_plug":"fuel plug","engine_bed":"axle block","axle_nut":"axle nut","engine_cart":"engine cart","bell_rack":"bell rack","bell_table":"turntable","bell_bed":"bell cradle","bell_turnover":"lifting frame","bell_table_2":"turntable","bell_bed_2":"bell cradle","bell_turnover_2":"lifting frame","engine_rack":"plate rack","engine_head":"crane head","engine_frame":"thrust frame",
	"core_controls":"power core","core_clamps":"lid clamps","core_saddles":"heavy module rig",
}
## Scenery by the first word its id contains; order matters ("gantry_jaw" is gantry).
const SCENERY = [
	["core_rack","waiting rack"],["chamber","low bed"],
	["tailstock","foot clamp"],["headstock","hip clamp"],["baytower","bay tower"],["galleryl_ram","knee ram"],["galleryr_ram","knee ram"],["gallery","walkway"],
	["cradle","leg cart"],["sole_pit_plate","floor plate"],["sole_pit_liner","pit wall"],["sole_pit","pit edge"],
	["outer_inner","railing"],["wreck","wreck"],["lectern","lectern"],["lockhousing","lock housing"],
	["ceiling","ceiling"],["landing","landing"],
	["gantry","gantry"],["wing","gantry"],["crane_column","crane column"],["crane_base","crane column"],["cranerack","storage rack"],["crane","crane"],["lift","lift"],["elevator","lift"],
	["shelf","shelf"],["drawer","parts drawer"],["table","table"],["bench","workbench"],["stand","stand"],
	["pallet","pallet"],["cassette","arm rig"],["rope","rope rig"],["davit","rope rig"],["boom","rope rig"],
	["stair","stairs"],["case","display case"],["ramp","ramp"],["door","door"],["wall","wall"],["roof","roof"],["truss","roof"],
	["_floor","gantry deck"],["floor","floor"],["bulky","heavy module rig"],["store","storage rack"],
	["rail","railing"],["guard","railing"],["post","railing"],["saddle","storage rack"],["pad","storage rack"],["jaw","storage rack"],
	["access_gate","access gate"],["gate","access gate"],["arm_park_pedestal","arm parking stand"],["pedestal","stand"],
	["decksolid","balcony"],["deck","deck"],
]
## Equipment supports by id (or id prefix ending "_"), as the player knows the
## machine or place: the crane carries, the toe carriage holds the forefoot.
const SUPPORTS = [
	["floor_hoist","floor hoist"],["parts_trolley","parts trolley"],
	["crane_rigging","crane"],["foot_jig","Foot cradle"],["foot_cradle_pad","Foot cradle"],["foot_prop","core prop"],
	["foot_carriage","toe carriage"],["foot_carrier","foot rig"],["foot_rig_pallet","sole pallet"],
	["pallet_rest","pallet rest"],["leg_holder","leg holder"],["keel_slide","keel slide"],["socket_stand_","socket stand"],
	["core_guide","core guide"],["chamber_bed_","low bed"],["arm_cassette","arm rig"],["cassette_","arm rig park"],["bulky_fixture","heavy module rig"],["core_saddles","heavy module rig"],
	["heavy_rack_","heavy-part rack"],["leg_queue_","leg parking"],["leg_","leg rack"],["pelvis_gantry","gantry"],
	["left_","lift shelf"],["right_arm_store","arm store"],["right_","lift shelf"],
]
## Supports that only store or carry a build; a refusal names a work place first.
const NOT_WORK_PLACES = ["crane","heavy-part rack","leg parking","leg rack","pallet rest","arm rig park","lift shelf","arm store"]

## "FA-100-A · Outer rear rail" -> "Outer rear rail"; "Left foot · frame-up build" -> "Left foot".
static func short(title: String) -> String:
	var parts: PackedStringArray = title.split(" · ")
	if parts.size() < 2:return title
	var first: String = parts[0]
	var numbered: bool = not first.contains(" ") and first.contains("-") and first.to_upper() == first
	return parts[1] if numbered else first

## A name inside a sentence: "Ankle ring" -> "ankle ring", "Diagonal brace, left"
## -> "left diagonal brace", "Structural shin · left hand" -> "left structural shin",
## "Eye pin, 40 mm" -> "40 mm eye pin"; part numbers stay.
static func inline(name: String) -> String:
	for hand in ["left","right"]:
		if name.ends_with(" · "+hand+" hand"):return hand+" "+inline(name.trim_suffix(" · "+hand+" hand"))
	var which := name.get_slice(", ",1) if name.count(", ") == 1 else ""
	if which in ["left","right","front","rear"] or which.ends_with(" mm"):return which+" "+inline(name.get_slice(", ",0))
	if name.length() > 1 and name[0] != name[0].to_lower() and name[1] == name[1].to_lower() and name[1] != name[1].to_upper():
		return name[0].to_lower()+name.substr(1)
	return name

## The name a refusal has room for: no size, nothing after "with" or "/", and of a long
## name its last three words ("inner rear thigh plate" -> "rear thigh plate"), which the
## glow tells apart.
static func brief(name: String) -> String:
	var plain := inline(_size.sub(short(name),"")).get_slice(" / ",0).get_slice(" with ",0).trim_prefix("prepared ")
	return " ".join(plain.split(" ",false).slice(-3))

## "washer first" as its own line: "Washer first".
static func line(words: String) -> String:return words.left(1).to_upper()+words.substr(1)

static func part(model, kind: String) -> String:
	var definition: Dictionary = model.definitions.parts.get(kind,{})
	if definition.is_empty():return kind
	return str(definition.get("short_title",short(str(definition.get("title",kind)))))

## A pocket part as its action bar card reads, with its noun: "H-24060 bolt",
## "FA-524-A clearance collar half". The number carries the size, so "M24 × 60"
## goes.
static func pocket_part(model, kind: String) -> String:
	var definition: Dictionary = model.definitions.parts.get(kind,{})
	var family := str(definition.get("family",kind))
	var noun := inline(_size.sub(short(str(definition.get("title",kind))),"").get_slice(" / ",0).get_slice(", ",0))
	return noun if noun.to_lower() == family.to_lower() else family+" "+noun

## "M24 ", "M24 × 60 ", "M24 / 4 mm ", "Ø40 ", "60 mm " at the start of a title.
static var _size: RegEx = RegEx.create_from_string("^[MØ]?\\d+(\\s*[×/]\\s*\\d+)?(\\s*mm)?\\s+")

static func assembly(model, id: String) -> String:
	if not model.assemblies.has(id):return id
	var definition: Dictionary = model.definitions.assemblies.get(model.assemblies[id].definition,{})
	if model.bare_piece(id):return part(model,definition.slots[definition.root_slot].accepts)
	return str(definition.get("short_title",short(str(definition.get("title",id)))))

## The machine or place a support id stands for ("crane", "toe carriage").
static func support(id: String) -> String:
	for entry in SUPPORTS:
		var key: String = entry[0]
		if id == key or (key.ends_with("_") and id.begins_with(key)):return entry[1]
	if id.ends_with("_store"):return inline(id.trim_suffix("_store").replace("_"," "))+" store"
	return ""

## Where a build is worked on, for "Put the ‹build› on the ‹place› first.":
## the rig support that holds it, else a workbench stand; a build too long for
## one stand (`bench_span`, the hip cylinder) hangs across a workbench.
static func work_place(model, id: String) -> String:
	if not model.assemblies.has(id):return "workbench stand"
	var definition: String = model.assemblies[id].definition
	if model.definitions.assemblies.get(definition,{}).get("bench_span",false):return "workbench"
	var locations: Array = model.definitions.assemblies.get(definition,{}).get("work_locations",[])
	if "support" in locations:
		var named: Array[String] = []
		for support_id in model.support_definitions:
			var held: Dictionary = model.support_definitions[support_id]
			if not held.get("assemblies",[]).has(definition):continue
			if held.has("assembly_ids") and not held.assembly_ids.has(id):continue
			var name: String = support(support_id)
			if not name.is_empty():named.append(name)
		for name in named:
			if name not in NOT_WORK_PLACES:return name
		if not named.is_empty() and "station" not in locations:return named[0]
	return "workbench stand"

## Hip armour washers and screws captive in their panel (supports "captive_…"):
## the player fastens them with the panel's "Captive screw: Fasten" control.
static func captive(source_supports: Array) -> bool:
	return source_supports.any(func(id):return str(id).begins_with("captive_"))

## The machine that moves a part kind or a build that hands cannot carry.
static func handler(model, kind: String = "", definition: String = "", source_supports: Array = []) -> String:
	for support_id in source_supports:
		var name: String = support(str(support_id))
		if not name.is_empty():return name
	var found: Array[String] = []
	for support_id in model.support_definitions:
		var held: Dictionary = model.support_definitions[support_id]
		if (not kind.is_empty() and held.get("parts",[]).has(kind)) or (not definition.is_empty() and held.get("assemblies",[]).has(definition)):
			found.append(support(support_id))
	# Stock that waits on a shelf names its machine itself, but its prompt doesn't until the machine takes it (targeting.gd).
	if found.is_empty() and model.definitions.parts.get(kind,{}).has("carry"):
		return {"trolley":"parts trolley","hoist":"floor hoist"}.get(model.definitions.parts[kind].carry,"crane")
	# Equipment-class loads go to and from their stores on the crane.
	return "crane" if found.is_empty() or "crane" in found or found.all(func(name):return name.ends_with("store") or name.ends_with("rack")) else found[0]

## A carried or loose body: its part, or the assembly it belongs to. A crane load on
## its stand is a child of the crane, and still the part it is.
static func body(model, node: Node) -> String:
	if model == null:return ""
	var load_uid: String = str(node.get_meta("equipment_item_uid",""))
	if model.items.has(load_uid):return part(model,model.items[load_uid].kind)
	if node.has_meta("assembly_id"):return assembly(model,model.top_level(str(node.get_meta("assembly_id"))))
	if node is WorkshopPart and not node.kind.is_empty():return part(model,node.kind)
	return ""

## The model of the workshop a node stands in, for a shared sweep that is given none.
static func model_of(node: Node) -> Variant:
	while node != null:
		if node.get("model") is AssemblyModel:return node.get("model")
		node = node.get_parent()
	return null

## A part or build hanging on the crane: only moving the crane moves it.
static func hanging(model, node: Node) -> bool:
	if model == null:return false
	var id: String = str(node.get_meta("equipment_item_uid",""))
	if id.is_empty():id = model.top_level(str(node.get_meta("assembly_id","")))
	var record: Dictionary = model.items.get(id,model.assemblies.get(id,{}))
	return record.get("location","") == "support:crane_rigging"

## The name of something a rig met that can be told to go: the crane with what hangs on
## it, a part, or a build on a bench or the floor. "" for a build held by a machine.
static func movable(node: Node) -> String:
	var model = model_of(node)
	var named: String = obstacle(model,node)
	if named == EQUIPMENT.service_crane or model == null:return named if named == EQUIPMENT.service_crane else ""
	var root: String = model.top_level(str(node.get_meta("assembly_id","")))
	if model.assemblies.has(root) and str(model.assemblies[root].location).begins_with("support:"):return ""
	return inline(body(model,node))

## The player's name for a collider, or "" when nothing names it.
static func obstacle(model, collider: Object) -> String:
	if not collider is Node:return ""
	var node: Node = collider
	if node.has_meta("blockout_id"):return scenery(str(node.get_meta("blockout_id")))
	if model == null:model = model_of(node)
	if hanging(model,node):return EQUIPMENT.service_crane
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

## Why a carried body cannot reach its destination. What lies loose or hangs on the crane
## can go; anything else is passed by coming from another side, where the player can (`round`).
static func blocked(model, _carried: Node, contact: Dictionary, round: bool = true) -> String:
	if contact.is_empty():return ""
	var met: Object = contact.get("collider")
	var hit := brief(obstacle(model,met))
	if met is WorkshopPart and met.collision_layer & PhysicsLayers.LOOSE_PARTS or hit == EQUIPMENT.service_crane:return Refusal.move(hit)
	if round:return Refusal.WRONG_SIDE
	return Refusal.IN_THE_WAY if hit.is_empty() else "Blocked by the %s" % hit
