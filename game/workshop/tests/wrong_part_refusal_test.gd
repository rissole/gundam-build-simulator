extends "res://tests/kit/harness.gd"
## Every manual page with hand-fitted pocket parts, clicked with the wrong one:
## at each connection the page highlights, each other fastener of the same family
## the player could be carrying by then must be told which part to pick, never a
## machine's reason or another connection's (playtest 2026-12-24: H-24070
## selected at an H-24060 hole said "Roll the foot sideways"). Model and
## refusal functions only: no scene, no walking.
const Names = preload("res://scripts/player_names.gd")
const Targeting = preload("res://scripts/targeting.gd")
const Guidance = preload("res://scripts/manual_placement_guidance.gd")
const Components = preload("res://scripts/component_interaction.gd")
## Kinds that get mistaken for each other, by the word in their name.
const FAMILIES = [["washer"],["bolt","screw"],["keeper"],["pin"],["collar half"],["gasket"],["nut plate"],["bearing"],["wiper"],["coupling"],["ring"],["loom","plug"]]

## Every machine refuses everything, so a machine's reason would always show.
class StubbornEquipment extends EquipmentRegistry:
	func placement_error(_owner: String, _sid: String) -> String:return "MACHINE"
class Steps extends RefCounted:
	var step := {}
	var current := 0
	func tracked() -> Dictionary:return step
	func status(_owner, _page) -> String:return "current"
	func evaluation(_owner, _page) -> Dictionary:return {"current":current}
class Shop extends "res://tests/kit/model_workshop.gd":
	var manual_progress = Steps.new()
	var manual_placement_guidance: Node
	var selected_kind := ""
	var target := {}
	func held_build() -> String:return ""
	func interactable_assembly(_owner) -> bool:return true
	func equipment_access_error(_owner) -> String:return "MACHINE"
var game: Shop
var targeting: RefCounted
var pairs := {}
var pages := {}

func _initialize() -> void:run.call_deferred()

func family(kind: String) -> int:
	var name: String = Names.pocket_part(game.model,kind).to_lower()
	for i in FAMILIES.size():
		if FAMILIES[i].any(func(word):return name.contains(word)):return i
	return -1

func pocketed(kind: String) -> bool:return game.model.definitions.parts[kind].carry_class=="pocket"

func fill(owner: String, sid: String) -> void:
	var spec: Dictionary = game.model.slot_definition(owner,sid)
	game.model.assemblies[owner].slots[sid] = str(spec.get("pose_source",spec.get("assembly","fixture")))
	if spec.has("assembly") and game.model.assemblies.has(str(spec.assembly)):game.model.assemblies[str(spec.assembly)].parent = owner

## Empty connections on the workpiece (the build and those mounted on it), by the kind they take.
func empties(owner: String) -> Dictionary:
	var found := {}
	for id in game.model.assemblies:
		if game.model.top_level(id)!=game.model.top_level(owner):continue
		for sid in game.model.assemblies[id].slots:
			if not str(game.model.assemblies[id].slots[sid]).is_empty():continue
			var kind := str(game.model.slot_definition(id,sid).get("accepts",""))
			if not found.has(kind):found[kind] = []
			found[kind].append({"owner":id,"sid":sid})
	return found

## The refusal at `aimed` with `uid` selected, another connection that takes
## `uid` lying hidden on the same workpiece, scored as the aim pass scores them.
func refusal(aimed: Dictionary, hidden: Array, uid: String) -> Dictionary:
	var scored: Array[Dictionary] = [{"candidate":{"type":"component","owner":aimed.owner,"sid":aimed.sid,"compatible":false},"score":.1}]
	for other in hidden:scored.append({"candidate":{"type":"component","owner":other.owner,"sid":other.sid,"compatible":true,"discovery_only":true},"score":-.05})
	targeting._valid_memo = {}
	var chosen: Dictionary = scored[targeting.aimed_connection(scored)].candidate
	return {"at":chosen.sid,"text":game.components.placement_error(chosen.owner,chosen.sid,uid)}

func check(owner: String, page: Dictionary, carried: Array, wrong: Array[String]) -> void:
	var open: Dictionary = game.manual_placement_guidance.open_connections()
	var others := empties(owner)
	var seen := {}
	for key in open:
		var right: String = open[key]
		if seen.has(right) or not pocketed(right):continue
		seen[right] = true
		var aimed := {"owner":owner,"sid":key.trim_prefix(owner+"/")}
		var rivals: Array = carried.filter(func(kind):return kind!=right and family(kind)==family(right) and family(right)>=0)
		if rivals.is_empty():continue
		var uid: String = game.model.find_item(right,"bin")
		if uid.is_empty():continue
		for selected in rivals:
			var pair: String = owner+"/"+str(page.get("step",page.title))+" "+right+"<"+selected
			if pairs.has(pair):continue
			pairs[pair] = not others.get(selected,[]).is_empty()
			pages[owner+"/"+str(page.get("step",page.title))] = true
			var item: String = rival_uid(selected)
			game.selected_kind = selected
			var hidden: Array = others.get(selected,[])
			# In another pocket: "Wrong part"; in none: "Get the …". The card to pick is marked either way.
			game.model.pockets[0] = "";game.model.pockets[1] = selected
			var name: String = Names.pocket_part(game.model,right)
			var got := refusal(aimed,hidden,item)
			if got.at!=aimed.sid or got.text!="Get the %s"%name:wrong.append(pair+": "+str(got))
			game.model.pockets[0] = right
			got = refusal(aimed,hidden,item)
			if got.at!=aimed.sid or got.text!="Wrong part":wrong.append(pair+": "+str(got))
			if game.manual_placement_guidance.next_pocket().is_empty() and not open.values().has(selected):wrong.append(pair+": no card marked")
			game.target = {"type":"component","owner":aimed.owner,"sid":aimed.sid}
			var outlined: String = game.manual_placement_guidance.next_pocket()
			if outlined!=right:wrong.append(pair+": the outlined card is "+outlined)
			game.target = {}
			game.model.pockets[0] = "";game.model.pockets[1] = "";game.selected_kind = ""

## The right part for the step keeps its own connection's reason, seen or not.
func right_part() -> void:
	var rank := func(aimed,ready,cued,meant):return Targeting.connection_rank(aimed,ready,cued,meant)
	expect(rank.call(true,true,false,true)<rank.call(true,false,true,false),"free order: a ready connection aimed at beats the step's highlighted one")
	expect(rank.call(true,false,true,false)<rank.call(false,true,true,true) and rank.call(true,false,true,false)<rank.call(false,false,false,true),"the highlighted hole aimed at beats every hidden one")
	expect(rank.call(false,false,true,true)<rank.call(true,false,false,false),"the step's own part, its seat hidden or waiting on a machine, isn't told about another hole")
	expect(rank.call(true,false,false,false)<rank.call(false,true,false,false),"an unrelated pocket part's hidden hole never speaks for the hole aimed at")

## A hand part's own hole: fetch it, but first empty your hands. Until what it
## waits on is in, it names that, whatever is held.
func hand_part() -> void:
	var uid: String = rival_uid("pv-103")
	var said := func():return game.components.placement_error("pelvis","pedestal",uid)
	expect(said.call()=="Get the central pedestal","an empty-handed player is told to get the hand part ("+said.call()+")")
	expect(game.model.carry_item(uid).is_empty() and said.call()=="Hands full","with another in hand, that they are full ("+said.call()+")")
	game.model.release_item("bin")
	game.model.assemblies.pelvis.slots.pedestal = ""
	for held in [uid,rival_uid("pv-102-l")]:
		var error: String = game.components.placement_error("pelvis","brace_l",held)
		expect(error=="Central pedestal first","until the pedestal is in, the brace's place names it, right part or wrong ("+error+")")
	expect(game.model.fit_first(game.model.slot_definition("pelvis","brace_l"))=="Left diagonal brace first","a side goes before the name in a sentence")
	expect(Names.inline("Eye pin, 40 mm")=="40 mm eye pin","so does a size")

## Everywhere in the game: a place that waits for a piece, clicked with that very piece in hand.
func right_part_wrong_place() -> void:
	var asked := 0
	var owners := {}
	var bad: Array[String] = []
	for owner in game.model.assemblies:
		for sid in game.model.assemblies[owner].slots:
			var next: Dictionary = game.model.slot_definition(owner,game.model.next_connection(owner,sid))
			if is_same(next,game.model.slot_definition(owner,sid)) or not str(game.model.assemblies[owner].slots[sid]).is_empty():continue
			if next.has("assembly") or next.get("support_required",false) or next.get("wound",false) or Names.captive(next.get("source_supports",[])):continue
			asked += 1
			owners[game.model.assemblies[owner].definition] = true
			for said in [game.components.placement_error(owner,sid,rival_uid(next.accepts)),game.model.waits_for(next,rival_uid(next.accepts))]:
				if said != "Wrong place":bad.append("%s/%s with a %s: %s"%[owner,sid,next.accepts,said])
	expect(asked > 500 and bad.is_empty(),"%d waiting places on %d builds call the piece they wait for in the wrong place, never that piece first (%d not: %s)"%[asked,owners.size(),bad.size(),"; ".join(bad.slice(0,6))])

var _uids := {}
func rival_uid(kind: String) -> String:
	if _uids.is_empty():
		for uid in game.model.items:
			if not _uids.has(game.model.items[uid].kind):_uids[game.model.items[uid].kind] = uid
	return _uids[kind]

func run() -> void:
	var started := Time.get_ticks_msec()
	game = Shop.new();root.add_child(game)
	expect(game.setup().is_empty(),"authored model loads")
	game.equipment = StubbornEquipment.new()
	game.components = Components.new(game);game.add_child(game.components)
	right_part_wrong_place()
	game.manual_placement_guidance = Guidance.new();game.add_child(game.manual_placement_guidance);game.manual_placement_guidance.game = game
	targeting = Targeting.new(game)
	var chapters: Array = preload("res://scripts/manual_progress.gd").new(game).chapters()
	var carried: Array = []
	var wrong: Array[String] = []
	for chapter in chapters:
		for step in chapter.steps:
			var owner := str(step.owner)
			var page: Dictionary = step.definition
			for sid in page.get("slots",[]):
				var kind := str(game.model.slot_definition(owner,str(sid)).get("accepts",""))
				if game.model.definitions.parts.has(kind) and pocketed(kind) and not carried.has(kind):carried.append(kind)
			game.manual_progress.step = step
			var objectives: Array = page.get("objectives",[])
			for k in objectives.size():
				game.manual_progress.current = k
				var left: Array = preload("res://scripts/manual_objectives.gd")._objective_slots(objectives[k]).duplicate()
				# Washers first, then what waits on them, as a player fits them.
				while not left.is_empty():
					check(owner,page,carried,wrong)
					var ready: Array = left.filter(func(sid):return game.model.next_connection(owner,str(sid))==str(sid))
					if ready.is_empty():ready = left.duplicate()
					for sid in ready:fill(owner,str(sid));left.erase(sid)
	var trapped: int = pairs.values().count(true)
	expect(pairs.size()>300 and pages.size()>40,"the check covers the manual (%d page/part pairs on %d pages, %d with another hole that takes the wrong part)"%[pairs.size(),pages.size(),trapped])
	expect(wrong.is_empty(),"every wrong fastener is told the right part at the hole aimed at (%d not: %s)"%[wrong.size(),"; ".join(wrong.slice(0,6))])
	right_part()
	hand_part()
	var names := {}
	for kind in game.model.definitions.parts:
		if pocketed(kind):names[Names.pocket_part(game.model,kind)] = kind
	expect(["H-24060 bolt","W-24 washer","H-24070 clevis bolt","SH-W24 shoulder washer","PD-H20120-A carrier bolt","FA-524-A clearance collar half","FA-527-B eye retaining ring","BP-P60 hinge pin"].all(func(name):return names.has(name)),"parts are named as their action bar cards: number, then noun")
	var passed=checks.all(func(c):return c.passed)
	print("WRONG_PART_REFUSAL ","PASS " if passed else "FAIL ",checks.size()," checks in %d ms"%(Time.get_ticks_msec()-started))
	game.free();quit(0 if passed else 1)
