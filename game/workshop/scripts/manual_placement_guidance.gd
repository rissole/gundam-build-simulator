extends Node3D
## While the player holds a part the tracked manual objective needs, its
## destination pulses amber through walls and equipment so it can be found from
## anywhere. Recipe order still applies: only placements the build would accept
## now glow. Reach, access and sightlines are not checked, so the cue never uses
## the ready green; only the aimed snap preview turns green, when a click works.
## The manual's shared marker (manual_cue_marker.gd) points at one of them, at the
## very point the player aims at: the aimed one, else the nearest in sight. It stays
## on it up close and until another is clearly nearer (playtest 2026-12-29: it stood
## over the middle of the group, and went out within reach).
## Hidden places glow through nearby work. The bent arrow shows which way
## to turn it. From farther off the marker points at the whole work.
## Where turning won't help, shown_instead() can suggest a spot to stand.
## Before the player carries what the step's next stretch of hand work takes,
## the cue points to where to get it instead, all in one trip (pickup_sources(),
## playtest 2026-12-23: "pick up washer and screws" together): every pocket kind
## still short glows at once, with one hand part or build when the current
## objective needs one, and the marker points at the aimed or the nearest one. The
## sources are a stocked bin, drawer or shelf, a loose part, or a build lying loose
## or on a stand (a kit table's ring, a bench's actuator). Empty bins are never cued.
## Each glows like a cued control; aiming at one hands over to its pickup
## outline, as aiming at a destination does. Once everything is carried, the cue
## moves to the destinations as above.

## The most connections glowing at once, besides the one aimed at and the one marked.
const MAX_COMPONENTS = 12
## The most pickup sources glowing at once: a shopping list's ten pocket kinds.
const MAX_SOURCES = 10
const Marker = preload("res://scripts/manual_cue_marker.gd")
const Controller = preload("res://scripts/player_controller.gd")
const FloorWay = preload("res://scripts/floor_way.gd")
const Refusal = preload("res://scripts/refusal.gd")
const Outline = preload("res://scripts/interaction_outline.gd")
const Storage = preload("res://scripts/part_storage.gd")
const Rack = preload("res://scripts/waiting_rack.gd")
## Metres from the eye to the nearest destination within which the turn cue shows.
const TURN_RANGE = 3.5
const READY = Color("5fe08a")
const ComponentInteraction = preload("res://scripts/component_interaction.gd")
var game: Node
var material: ShaderMaterial
## The same glow, stronger, for destinations seen through the work that hides them.
var hidden_material: ShaderMaterial
## And green, while what brings the part lets it in from where it is (the floor hoist).
var ready_material: ShaderMaterial
## The way round that brings a destination to the player (work_stands.gd way_round()), or {}.
var turn_way := {}
## Seconds of play a changed sightline verdict must hold before the cue follows
## it, so a sightline grazing an edge cannot flicker it.
var turn_settle_seconds := 0.2
## Seconds between two looks round the work.
var turn_look_seconds := 0.1
## Seconds a destination must stay in or out of sight before the marker minds, and
## how many it looks at a frame (a look casts several rays).
var sight_settle_seconds := 0.4
const LOOKS_PER_FRAME = 2
## A look from further off than this (metres) says nothing about where the player stands now.
const SAME_SPOT = 0.25
## Seconds the aim must stay on another place before the marker goes there. It goes at
## once when the crosshair is this much nearer to it (a share of the way to the place
## marked): midway between two alike the aim hops with every step.
var aim_settle_seconds := 0.15
const AIM_CLEARLY = 0.5
var _aimed := ""
var _aimed_for := 0.0
## Whether a click fits the part in hand, as the arrow last showed it.
var _fits := false
var _turn_age := INF
var _turn_list: Array[Dictionary] = []
var _turn_seen := {}
var _turn_seen_for := 0.0
## The workshop's shared marker, or this cue's own when it runs alone (tests).
var cue_marker: Node3D
var owns_marker := false
## The build last cued to be moved out of the step's way.
var _moved := ""
## The choice of place the marker points at, and of the source each kind comes
## from (Marker.pick()).
var _marked: Dictionary = {}
var _fetched: Dictionary = {}
## Key -> {"seen","looked","other"} of the destinations near enough to look at:
## whether the player sees each, when it was last looked at, and for how long a
## look has said otherwise.
var _sight: Dictionary = {}
var _sight_clock := 0.0
## Which of a build's place's points the arrow is on (_seat_point()): {"key","at","other"}.
var _outside: Dictionary = {}
var _sight_turn := 0
## Key -> {"looked","so"} of the places looked at from standing and crouched height (_from_below()).
var _below: Dictionary = {}
var _below_clock := 0.0
var _below_frame := -1
var _below_looks := 0
## The way round to a hidden place.
var floor_way: FloorWay
## This near (metres) they are led round what is in the way of it.
const AROUND = 3.5
## Whether they are led along it, and for how long that has looked otherwise.
var _around := false
var _around_other := 0.0
var component_ghosts: Array[MeshInstance3D] = []
var assembly_ghost: Node3D
var assembly_signature := ""
## The glows on the cued pickup sources (a bin's drawer or shelf part, a loose
## part), one per entry of `sources`, in its order.
var source_outlines: Array[Node3D] = []
## Every source the trip still fetches from this frame, in trip order ([] when
## none); `source` is the one the marker points at ({} when none).
var sources: Array[Dictionary] = []
## Whether the hands hold the part or build that goes in first (pickup_sources()).
var _in_hand := false
var source: Dictionary = {}
## Kind -> whether its bin has stock, until the model next changes: the bin
## count scans every stored item, too much to repeat every frame. Only kept
## where the model announces its changes.
var _stocked: Dictionary = {}
var _keep_stock := false

func setup(workshop: Node) -> void:
	game = workshop
	floor_way = FloorWay.new(workshop)
	# The control cue's glow (manual_control_guidance.gd): pulse plus contour.
	var contour := ShaderMaterial.new()
	contour.shader = preload("res://scripts/interaction_outline.gdshader")
	contour.set_shader_parameter("outline_color",Marker.AMBER)
	contour.set_shader_parameter("width_pixels",1.25)
	var source_glow := Marker.glow_material()
	source_glow.set_shader_parameter("dim_alpha",.12)
	source_glow.set_shader_parameter("bright_alpha",.55)
	source_glow.set_shader_parameter("rim_alpha",.35)
	source_glow.set_shader_parameter("brightness",1.4)
	source_glow.next_pass = contour
	for i in MAX_SOURCES:
		var outline: Node3D = Outline.new()
		outline.outline_material = source_glow
		add_child(outline)
		source_outlines.append(outline)
	if game.model.has_signal("changed"):
		game.model.changed.connect(func():_stocked.clear())
		_keep_stock = true
	material = Marker.glow_material()
	ready_material = Marker.glow_material()
	ready_material.set_shader_parameter("glow_color",READY)
	hidden_material = Marker.glow_material()
	hidden_material.set_shader_parameter("dim_alpha",0.45)
	hidden_material.set_shader_parameter("bright_alpha",0.85)
	for i in MAX_COMPONENTS+2:
		var ghost = MeshInstance3D.new()
		ghost.material_override = material
		ghost.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		ghost.visible = false
		add_child(ghost)
		component_ghosts.append(ghost)
	assembly_ghost = Node3D.new()
	assembly_ghost.visible = false
	add_child(assembly_ghost)
	cue_marker = game.get("manual_cue_marker")
	if not is_instance_valid(cue_marker):
		cue_marker = Marker.new();add_child(cue_marker);cue_marker.setup(game);owns_marker = true

func clear() -> void:
	for ghost in component_ghosts:ghost.visible = false
	if is_instance_valid(assembly_ghost):assembly_ghost.visible = false
	for outline in source_outlines:
		if is_instance_valid(outline):outline.clear()
	sources = []
	source = {}
	if owns_marker and is_instance_valid(cue_marker):cue_marker.clear()

## Destinations for the held part on the tracked step's current objective:
## {"owner","sid"} for a component, {"owner","sid","build"} for a held assembly
## and {"station","build"} for the step's own build. Before the step's own
## build is on a stand, {"pickup","build"} cues the build where it lies, and
## {"home","build"} where another one in the hands goes back to ({"home"} for a part).
func placements() -> Array[Dictionary]:
	var result := _places()
	return _back() if _aside(result) else result

func _places() -> Array[Dictionary]:
	var result: Array[Dictionary] = []
	var step: Dictionary = game.manual_progress.tracked()
	if step.is_empty() or game.manual_progress.status(str(step.owner),int(step.page))=="locked":return result
	var owner := str(step.owner)
	var held_build: String = game.held_build()
	if current_objective(step).get("command")=="shelve":
		return _back() if game.model.hands_occupied() else _lying(owner)
	if not held_build.is_empty() and game.get("builds") is Dictionary and game.builds.get(held_build,{}).has("finished_rest") and game.components.finished_rest(held_build)!=null and not objective_slots(step).any(
		func(sid):return game.model.slot_definition(owner,sid).get("assembly","")==game.model.assemblies[held_build].definition):
		return _back()
	var taken := machine_load(step)
	if not taken.is_empty():
		if held_build==taken.build and game.station_error(taken.station,taken.build).is_empty():result.append(taken)
		return result
	# A workbench build not yet started lies loose (on its bench or wherever it
	# was set down); nothing fits until it hangs on a stand, so cue the build.
	var builds = game.get("builds")
	if held_build.is_empty() and builds is Dictionary and builds.has(owner) and _bench_build(owner) and str(game.model.assemblies[owner].get("location",""))=="loose":
		var first := _clears_stand(owner) if _free_station(owner).is_empty() else ""
		_moved = first
		if first.is_empty():first = owner
		result.append({"pickup":first,"build":first})
		return result
	# The step's own build is worked on on a workbench stand.
	if held_build==owner:
		var station := _free_station(owner)
		var other := _clears_stand(owner) if station.is_empty() else ""
		if not station.is_empty():result.append({"station":station,"build":owner})
		elif not other.is_empty():
			_moved = other
			result.append({"pickup":other,"build":other})
		return result
	if not game.interactable_assembly(owner):return result
	var slots := objective_slots(step)
	if not held_build.is_empty():
		result = _destinations(owner,slots,held_build,true)
		if result.is_empty():result = _taken_early(step)
		# One with a place on the waiting rack is shown it there (coil_winder.gd).
		var winder = game.equipment.get_equipment("coil_winder") if result.is_empty() and moves(held_build) and not _at_its_place() else null
		if winder!=null and winder.carried()!=held_build:
			var station := _free_station(held_build,_bench_of(owner))
			if not station.is_empty():result.append({"station":station,"build":held_build})
		return result
	var uid: String = game.components.selected_uid(game.selected_kind)
	if not uid.is_empty():result = _destinations(owner,slots,uid,false)
	# A heavy part on the parts trolley or the floor hoist counts as in hand.
	if result.is_empty():
		for sid in slots:
			if not _brought(game.model.slot_definition(owner,str(sid))) or game.model.hands_occupied():continue
			for found in _destinations(owner,[sid],game.components.part_for(owner,str(sid)),false):
				found.ready = game.components.mover(owner,str(sid)).lets_in(owner,str(sid))
				result.append(found)
	# Rolled up on the trolley, what the hoist takes off its deck shows where it goes, too.
	var cart = game.equipment.get_equipment("parts_trolley") if game.get("equipment") is EquipmentRegistry else null
	if result.is_empty() and cart != null and cart.grip != 0:
		for sid in slots:
			var spec: Dictionary = game.model.slot_definition(owner,str(sid));var assembly: Dictionary = game.model.assemblies[owner]
			if _brought(spec) and str(assembly.slots[sid]).is_empty() and not cart.heavy_piece(spec.accepts).is_empty() and _prerequisites_met(assembly,spec,{}):result.append({"owner":owner,"sid":str(sid)})
	if result.is_empty():result = _taken_early(step)
	# A part the objective takes, waiting in another pocket, counts as in hand:
	# the one that goes in next, which the action bar marks (next_pocket()).
	if result.is_empty():
		var tried := [game.model.items[uid].kind] if not uid.is_empty() else []
		for entry in slots:
			var kind := str(game.model.slot_definition(owner,str(entry)).get("accepts",""))
			if tried.has(kind) or not game.model.pockets.has(kind):continue
			tried.append(kind)
			var pocketed: String = game.model.find_item(kind,"pocket")
			if not pocketed.is_empty():result = _destinations(owner,slots,pocketed,false)
			if not result.is_empty():break
	return result

## Whether what fills the hands has no place now, by these `places`, while the step's work wants
## the hands. It goes back first: another pickup would only refuse (2026-12-30: one swirler ring
## on the low bed and the other in the hands, the arrow went to the inner ring's shelf, "Hands full").
func _aside(places: Array[Dictionary]) -> bool:
	var held: String = game.held_build()
	var kind := str(game.model.items.get(game.model.held_item(),{}).get("kind",""))
	var step: Dictionary = game.manual_progress.tracked()
	if held.is_empty() and kind.is_empty() or step.is_empty() or game.manual_progress.status(str(step.owner),int(step.page))=="locked":return false
	var what := str(game.model.assemblies[held].definition) if not held.is_empty() else kind
	var takes := func(sid):return game.model.slot_definition(str(step.owner),str(sid)).get("accepts" if held.is_empty() else "assembly","")==what
	if places.any(func(place):return (not held.is_empty() and place.get("build","")==held or place.has("sid") and takes.call(place.sid)) and not place.has("pickup")):return false
	if _at_its_place():return false
	# What the lit work takes stays in the hands, whatever still keeps it out or stands before it.
	var batch := batch_slots(step)
	if held!=str(step.owner) and not _waits(str(step.owner)) and batch.any(func(entry):return entry.objective==batch[0].objective and str(game.model.assemblies[step.owner].slots.get(entry.sid,"")).is_empty() and takes.call(entry.sid)):return false
	var load := machine_load(step)
	if not load.is_empty() and load.build==held:return false
	if load.is_empty() and batch.is_empty() and not _waits(str(step.owner)):return _wants_hands(step)
	return not _back().is_empty() or moves(held)

## Whether the step's control wants the hands free: what is in them goes back first.
func _wants_hands(step: Dictionary) -> bool:
	var objective := current_objective(step)
	if objective.get("op","") != "operate" or game.get("equipment") == null:return false
	var machine = game.equipment.get_equipment(str(objective.get("machine","")))
	return machine != null and machine.manual_refusal(objective) == Refusal.HANDS_FULL

## Whether the player is at an open place for what is in the hands, on any work: the aim is on it, or
## that work is turned to it. Then it goes in there, whatever page is lit.
func _at_its_place() -> bool:
	var build: String = game.held_build()
	var what: String = build if not build.is_empty() else game.model.held_item()
	var target: Dictionary = game.target if game.target.get("type","") in ["mount","component"] else {}
	var turned: Dictionary = _stands().last_offer() if _stands()!=null else {}
	for place in [target,turned if turned.get("connection",false) else {}]:
		if not what.is_empty() and place.has("owner") and _goes_in(place.owner,str(place.get("sid",place.get("mount",""))),what,not build.is_empty()):return true
	return false

## Whether `owner` is a build that waits to be hung up.
func _waits(owner: String) -> bool:
	var builds = game.get("builds")
	return builds is Dictionary and builds.has(owner) and str(game.model.assemblies[owner].get("location",""))=="loose"

## Where what is in the hands goes back to (coil_winder.gd carried() takes the click): a part to its
## shelf, a build to its home, or with that full to a bench this step has no use for, or to the
## floor in front of its home. A place on the waiting rack glows by itself.
func _back() -> Array[Dictionary]:
	var result: Array[Dictionary] = []
	var step: Dictionary = game.manual_progress.tracked()
	var held: String = game.held_build()
	if held.is_empty():
		var uid: String = game.model.held_item()
		_moved = uid if not game.components.shelf_place(uid).is_empty() else ""
		if not _moved.is_empty():result.append({"home":uid})
		return result
	var owner := str(step.owner)
	var station := ""
	# The next of two alike goes on its own place beside the lit one (the crossover pipes' rests).
	if held!=owner and game.model.assemblies[held].definition==game.model.assemblies[owner].definition and game.runtime.definition(held).has("only_station") and not _waits(owner):
		station = _free_station(held)
	if station.is_empty() and game.components.home_full(held) and not (held==_moved and _waits(owner)):
		# Only what waits for a bench itself needs one kept free.
		var wanted := _free_station(owner) if _waits(owner) else ""
		var bench := _bench_of(owner)
		if bench==null and not wanted.is_empty():bench = game.stations[wanted].get_parent()
		station = _free_station(held,bench)
	var room: bool = station.is_empty() and game.components.set_down_pose(held)!=null
	_moved = held if room else ""
	if room and not Rack.has(held):result.append({"home":held,"build":held})
	elif not station.is_empty():result.append({"station":station,"build":held})
	return result

## The build the current objective has the player set on a machine's own place
## (equipment.gd manual_load()): {"station","build"}, or {}. No connection is
## filled and no control pressed, so it is guided like a part: the build glows
## where it lies, then its place on the machine glows.
func machine_load(step: Dictionary) -> Dictionary:
	var objective := current_objective(step)
	if objective.get("op","") != "operate" or game.get("equipment") == null:return {}
	var machine = game.equipment.get_equipment(str(objective.get("machine","")))
	return machine.manual_load(objective) if machine != null else {}

## The tracked step's objective to do now, or {}.
func current_objective(step: Dictionary) -> Dictionary:
	var objectives: Variant = step.definition.get("objectives")
	if not objectives is Array:return {}
	var index := int(game.manual_progress.evaluation(str(step.owner),int(step.page)).get("current",-1))
	return objectives[index] if index>=0 and index<objectives.size() else {}

## The connections of the tracked step's current objective that hands could fill
## now but for a machine out of place, in its order: "owner/slot" -> part kind.
func open_connections() -> Dictionary:
	var result := {}
	var step: Dictionary = game.manual_progress.tracked()
	if step.is_empty() or game.manual_progress.status(str(step.owner),int(step.page))=="locked":return result
	var owner := str(step.owner)
	if not game.interactable_assembly(owner):return result
	var assembly: Dictionary = game.model.assemblies[owner]
	for entry in objective_slots(step):
		var sid := str(entry)
		if not str(assembly.slots.get(sid,"")).is_empty():continue
		var slot: Dictionary = game.model.slot_definition(owner,sid)
		if not slot.has("accepts") or slot.has("assembly") or (not _brought(slot) and (slot.get("support_required",false) or _carry(slot.accepts)=="equipment")):continue
		if _prerequisites_met(assembly,slot,{}):result[owner+"/"+sid] = str(slot.accepts)
	return result

## The part to pick in the action bar: the one the aimed prompt asks for, else
## the first the current objective takes now that waits in a pocket ("" when the
## selected one goes in, or hands are full).
func next_pocket() -> String:
	if not game.held_build().is_empty() or not game.model.held_item().is_empty():return ""
	var uid: String = game.components.selected_uid(game.selected_kind)
	if game.target.get("type","") == "component":
		var asked: String = game.components.wrong_part(game.target.owner,game.target.sid,uid).get("kind","")
		if not asked.is_empty():return asked
	var next := ""
	for kind in open_connections().values():
		if not uid.is_empty() and kind==game.model.items[uid].kind:return ""
		if next.is_empty() and game.model.pockets.has(kind):next = kind
	return next

## Whether `build` is the one last cued to be moved out of the step's way.
func moves(build: String) -> bool:return not build.is_empty() and build==_moved

## If the player starts a piece from another group, finish its hardware
## before fetching another load. A segment can have several open holes.
func _held_fasteners(step: Dictionary) -> Array:
	var page: Dictionary = step.definition
	if not page.has("fasten_first"):return []
	var slots: Dictionary = game.model.assemblies[step.owner].slots
	for piece in page.fasten_first:
		if slots[piece].is_empty():continue
		var group: Variant = page.fasten_first[piece]
		if group is Array:
			var open: Array = group.filter(func(sid):return slots[sid].is_empty())
			if not open.is_empty():return open
		elif slots[group].is_empty():return [group]
	return []

## The connections the tracked step's current objective fills by hand.
func objective_slots(step: Dictionary) -> Array:
	var fasteners := _held_fasteners(step)
	if not fasteners.is_empty():return fasteners
	var page: Dictionary = step.definition
	if not page.has("objectives"):return page.get("slots",[]) if page.get("slots") is Array else []
	var objective := current_objective(step)
	var op := str(objective.get("op",""))
	if op=="fit":return objective.get("slots",[]) if objective.get("slots") is Array else []
	# A seat performed through a machine is guided by its controls instead.
	if op=="seat" and not objective.has("via"):return [objective.get("slot","")]
	return []

## The empty connections among `slots` that take `what` (a part uid or a held
## build) and that the build would accept now.
func _destinations(owner: String, slots: Array, what: String, build: bool) -> Array[Dictionary]:
	var result: Array[Dictionary] = []
	for i in slots.size():
		if _goes_in(owner,str(slots[i]),what,build):
			var slot: Dictionary = game.model.slot_definition(owner,str(slots[i]))
			if slot.has("cable_ends"):
				for socket in slot.cable_ends:
					if socket != game.components.cable.first:result.append({"owner":owner,"sid":str(slots[i]),"socket":socket})
			else:result.append({"owner":owner,"sid":str(slots[i])})
		if result.size()<MAX_COMPONENTS:continue
		# Past the most that glow, still the ones aimed at and marked (2026-12-29: aimed
		# at a turbine wheel's 14th blade, the arrow stood on another).
		var rest := slots.slice(i+1)
		for sid in rest:
			if _is_aimed(owner,str(sid)) or "sid:%s/%s"%[owner,sid]==_marked.get("key",""):
				if _goes_in(owner,str(sid),what,build):result.append({"owner":owner,"sid":str(sid)})
		break
	if build:
		for found in result:found.build = what
	return result

func _goes_in(owner: String, sid: String, what: String, build: bool) -> bool:
	if not str(game.model.assemblies[owner].slots.get(sid,"")).is_empty():return false
	var definition: Dictionary = game.model.slot_definition(owner,sid)
	if build:return definition.get("assembly","")==game.model.assemblies[what].definition and game.model.placement_error(owner,sid,what).is_empty()
	return definition.get("accepts","")==game.model.items.get(what,{}).get("kind") and game.components.placement_error(owner,sid,what).is_empty()

func _is_aimed(owner: String, sid: String) -> bool:
	return game.target.get("owner","")==owner and str(game.target.get("sid",game.target.get("mount","")))==sid

## Where what is in the hands goes when it is for a later one of the page's hand objectives,
## taken before the lit one, and could go in now (2026-12-26: with foot
## STEP C03's second part first in the hands its place stayed dark, and the lit shelf refused).
func _taken_early(step: Dictionary) -> Array[Dictionary]:
	var held_build: String = game.held_build()
	var held: String = held_build if not held_build.is_empty() else game.model.held_item()
	if held.is_empty() or objective_slots(step).is_empty():return []
	return _destinations(str(step.owner),batch_slots(step).map(func(entry):return entry.sid),held,not held_build.is_empty())

## The connections one trip fetches parts for: the current objective's, then
## those of the hand-fitting objectives straight after it, up to the page's next
## machine objective still to do (operate, connect, detach, or a seat through a
## machine). Each entry is {"sid","objective"} (the objective's index). Empty
## while the current objective is machine work: its control cues guide it. But
## where that work takes the player up (equipment.gd manual_climbs()), what goes on
## from up there is fetched first (2026-12-25: the feed manifold's page lit the
## walkway's lever, up the stair, before the shelf on the floor).
func batch_slots(step: Dictionary) -> Array[Dictionary]:
	var result: Array[Dictionary] = []
	var fasteners := _held_fasteners(step)
	if not fasteners.is_empty():
		for sid in fasteners:result.append({"sid":sid,"objective":0})
		return result
	var page: Dictionary = step.definition
	if not page.has("objectives"):
		for sid in objective_slots(step):result.append({"sid":str(sid),"objective":0})
		return result
	var evaluation: Dictionary = game.manual_progress.evaluation(str(step.owner),int(step.page))
	var index := int(evaluation.get("current",-1))
	var ticked: Array = evaluation.get("ticked",[]) if evaluation.get("ticked") is Array else []
	var objectives: Array = page.get("objectives",[])
	if index<0:return result
	# The nuts to turn up there come before the hoses, but need nothing fetched
	# (2026-12-26: "Inner hoses" lit the lever with its hoses still on their shelf).
	var up := _climbs(objectives[index])
	while index<objectives.size() and (_climbs(objectives[index]) or (up and _by_hand(objectives[index])) or (index<ticked.size() and bool(ticked[index]))):index += 1
	for i in range(index,objectives.size()):
		var objective: Dictionary = objectives[i]
		var op := str(objective.get("op",""))
		if op=="fit":
			for sid in objective.get("slots",[]) if objective.get("slots") is Array else []:result.append({"sid":str(sid),"objective":i})
		elif op=="seat" and not objective.has("via"):result.append({"sid":str(objective.get("slot","")),"objective":i})
		# A machine state already right (an open clamp) is no step between.
		elif not (i<ticked.size() and bool(ticked[i])):break
	return result

func _brought(slot: Dictionary) -> bool:return not ComponentInteraction.mover_id(slot).is_empty()

func _climbs(objective: Dictionary) -> bool:
	if objective.get("op","")!="operate" or game.get("equipment") == null:return false
	var machine = game.equipment.get_equipment(str(objective.get("machine","")))
	return machine != null and machine.manual_climbs(objective)

func _by_hand(objective: Dictionary) -> bool:
	if objective.get("op","")!="operate" or game.get("equipment") == null:return false
	var machine = game.equipment.get_equipment(str(objective.get("machine","")))
	return machine != null and machine.manual_by_hand(objective)

## Whether the current objective takes the player up and its trip isn't all in hand
## yet: the shelves glow, and its control waits.
func fetching_first() -> bool:
	if shopping():return true
	var step: Dictionary = game.manual_progress.tracked()
	return not step.is_empty() and _climbs(current_objective(step)) and not pickup_sources().is_empty()

## The objective of the tracked step the player is on now, by the light: while its
## parts come first, the one they are for (the manual panel marks its row).
func leading_objective(current: int) -> int:
	return int(batch_slots(game.manual_progress.tracked())[0].objective) if fetching_first() and not shopping() else current

## Whether the chapter's shopping list is still being fetched (manual_list.gd).
func shopping() -> bool:
	var list = game.manual_progress.get("list")
	return list != null and not list.missing().is_empty()

## The drawers with what the list still lacks.
func _list_sources() -> Array[Dictionary]:
	var found: Array[Dictionary] = []
	for kind in game.manual_progress.list.missing():found.append_array(_bin_source(kind))
	return found

## Every place the trip for batch_slots() still fetches from, in trip order
## (the hand part first, as it goes in first, then the pocket kinds in the order
## the trip needs them), so each keeps its glow as the player moves; [] once the
## player carries it all. Under the carry rules: every pocket kind at
## once (a pocket per kind, STACK_LIMIT to a stack), and one hand part or build
## (one pair of hands), and only the current objective's whose connection could
## take it now: nothing comes out of a pocket while the hands are full, so the
## held part must go in first. A pocket kind counts once its connections on the
## trip are reachable through other connections on it (a screw behind its
## washer); it is short while the pocket holds fewer than they take, up to a full
## stack. Connections that need handling equipment are never fetched. Each entry
## is {"bin":kind,"node","point"}, {"loose":uid,"node","point"} or
## {"pickup":build,"build":build,"point"}.
func pickup_sources() -> Array[Dictionary]:
	if shopping():
		_in_hand = false
		return _list_sources()
	var found := _trip()
	if not game.model.hands_occupied():return found
	var places := _places()
	if not _aside(places) and not (moves(game.held_build()) and not places.is_empty()):return found
	_in_hand = true
	return found.filter(func(each):return each.has("bin") and _carry(each.bin)=="pocket")

func _trip() -> Array[Dictionary]:
	var found: Array[Dictionary] = []
	_in_hand = false
	var step: Dictionary = game.manual_progress.tracked()
	if step.is_empty() or game.manual_progress.status(str(step.owner),int(step.page))=="locked":return found
	var owner := str(step.owner)
	# A build the machine takes by hand, once its place is ready for it.
	var taken := machine_load(step)
	if not taken.is_empty():
		if game.held_build()!=taken.build and game.station_error(taken.station,taken.build).is_empty():found.append_array(_lying(taken.build))
		return found
	if not game.interactable_assembly(owner):return found
	# What must be moved before the step's work can go on comes before its parts.
	var other := _in_the_way(owner,step)
	if not other.is_empty() and game.held_build()!=other:
		_moved = other
		return _lying(other)
	var batch := batch_slots(step)
	if batch.is_empty():return found
	var assembly: Dictionary = game.model.assemblies[owner]
	var current := int(batch[0].objective)
	# The trip's empty connections; those whose prerequisites are fitted
	# (`ready`); and those whose prerequisites are fitted or on the trip.
	var specs := {}
	var in_current := {}
	for entry in batch:
		if not str(assembly.slots.get(entry.sid,"")).is_empty():continue
		specs[entry.sid] = game.model.slot_definition(owner,entry.sid)
		if int(entry.objective)==current:in_current[entry.sid] = true
	var ready := {}
	for sid in specs:
		if not specs[sid].get("support_required",false) and _prerequisites_met(assembly,specs[sid],{}):ready[sid] = true
	var reachable := ready.duplicate()
	var grew := true
	while grew:
		grew = false
		for sid in specs:
			if reachable.has(sid) or specs[sid].get("support_required",false) or not _prerequisites_met(assembly,specs[sid],reachable):continue
			reachable[sid] = true
			grew = true
	# Pocket kinds (in the order the trip first needs them) -> pieces it takes,
	# which of them the current objective takes and which could go in now; the
	# current objective's hand parts and builds (-> their milestone) ready now,
	# and all it still takes in the hands.
	var pocket_need := {}
	var pocket_current := {}
	var fits_now := {}
	var hand_kinds := {}
	var hand_builds := {}
	var hand_wanted := {}
	var heavy := {}
	for sid in specs:
		var slot: Dictionary = specs[sid]
		var what := str(slot.get("assembly",slot.get("accepts","")))
		if in_current.has(sid) and _brought(slot) and _prerequisites_met(assembly,slot,{}):heavy.get_or_add(ComponentInteraction.mover_id(slot),[]).append(sid)
		var carry := "hand" if slot.has("assembly") else _carry(what)
		if carry=="equipment":continue
		if carry=="pocket":
			if reachable.has(sid):
				pocket_need[what] = int(pocket_need.get(what,0))+1
				if in_current.has(sid):pocket_current[what] = true
			if ready.has(sid):fits_now[what] = true
			continue
		if not in_current.has(sid):continue
		hand_wanted[what] = true
		if not ready.has(sid):continue
		if slot.has("assembly"):hand_builds[what] = str(slot.get("milestone",""))
		else:hand_kinds[what] = true
	# With a later part taken first that can't go in yet, the machine stays lit: there the work goes on.
	if not heavy.is_empty() and (not game.model.hands_occupied() or not _holds(hand_wanted) and _taken_early(step).is_empty()):
		for machine in heavy:found.append_array(game.equipment.get_equipment(machine).heavy_sources(owner,heavy[machine]))
	var eye: Vector3 = game.camera.global_position
	_in_hand = _holds(hand_wanted)
	if not (hand_kinds.is_empty() and hand_builds.is_empty()) and not _in_hand and _taken_early(step).is_empty():
		var candidates: Array[Dictionary] = []
		for kind in hand_kinds:candidates.append_array(_part_sources(kind))
		candidates.append_array(_build_sources(hand_builds))
		var nearest := _nearest(candidates,eye,"hands")
		if not nearest.is_empty():found.append(nearest)
	# A part hanging on the hoist goes to its place first; pocket parts wait until it is home.
	if heavy.get("floor_hoist",[]).any(func(sid):return not game.equipment.get_equipment("floor_hoist").piece_for(owner,sid).is_empty()):return found
	for kind in _pocket_fetch(pocket_need,pocket_current,fits_now):
		var nearest := _nearest(_part_sources(kind),eye,kind)
		if not nearest.is_empty():found.append(nearest)
	return found

## Whether every prerequisite of `slot` is fitted, or in `also`.
func _prerequisites_met(assembly: Dictionary, slot: Dictionary, also: Dictionary) -> bool:
	for required in slot.get("requires",[]):
		if str(assembly.slots.get(required,"")).is_empty() and not also.has(required):return false
	return true

## The pocket kinds of `need` (kind -> pieces, in trip order) still short, that
## the pockets can take this trip, in trip order. A short kind already in a
## pocket tops up its stack; a new kind needs an empty pocket, the best ranked
## first. With every pocket full, taking a kind swaps out the selected stack:
## one new kind may come then if the trip doesn't need that stack, or if the
## new kind ranks strictly above it. The rank is the current objective's parts
## first, then those that could go in now, then trip order: a strict order, so
## two kinds can never keep swapping each other out.
func _pocket_fetch(need: Dictionary, current: Dictionary, fits_now: Dictionary) -> Array[String]:
	var order: Array = need.keys()
	var rank := {}
	for i in order.size():
		rank[order[i]] = (0 if current.has(order[i]) else 2000)+(0 if fits_now.has(order[i]) else 1000)+i
	var chosen := {}
	var fresh: Array = []
	var pockets: Array = game.model.pockets
	for kind in order:
		if game.model.count_at(kind,"pocket")>=mini(int(need[kind]),AssemblyModel.STACK_LIMIT):continue
		if pockets.has(kind):chosen[kind] = true
		else:fresh.append(kind)
	fresh.sort_custom(func(a,b):return rank[a]<rank[b])
	var room: int = pockets.count("")
	if room==0 and not fresh.is_empty():
		var selected = game.model.get("selected_pocket")
		var swapped := str(pockets[selected]) if selected is int and selected>=0 and selected<pockets.size() else ""
		room = 1 if not rank.has(swapped) or rank[fresh[0]]<rank[swapped] else 0
	for kind in fresh.slice(0,room):chosen[kind] = true
	var result: Array[String] = []
	for kind in order:
		if chosen.has(kind):result.append(kind)
	return result

## Whether the hands hold a part kind or build definition in `wanted`.
func _holds(wanted: Dictionary) -> bool:
	var held_build: String = game.held_build()
	if not held_build.is_empty() and wanted.has(game.model.assemblies[held_build].definition):return true
	var held: String = game.model.held_item()
	return not held.is_empty() and wanted.has(game.model.items[held].kind)

func _carry(kind: String) -> String:
	return str(game.model.definitions.get("parts",{}).get(kind,{}).get("carry_class","hand"))

## The places to take a `kind` from: its bin while stocked, and loose ones.
func _part_sources(kind: String) -> Array[Dictionary]:
	var result: Array[Dictionary] = []
	var trolley = game.equipment.get_equipment("parts_trolley") if game.get("equipment") != null else null
	if trolley != null and trolley.supplies(kind):return trolley.manual_sources(kind)
	result.append_array(_bin_source(kind))
	for uid in game.loose:
		var body = game.loose[uid]
		if is_instance_valid(body) and body.is_visible_in_tree() and game.model.items[uid].kind==kind and game.model.items[uid].location=="loose":
			# A parked coil rides with the work. Raise the walkway to it first.
			if preload("res://scripts/cable_run.gd").connected(game,uid) and _climbs(current_objective(game.manual_progress.tracked())):continue
			result.append({"loose":uid,"node":body,"point":body.global_position})
	return result

## The drawer or shelf of `kind`, while it has any.
func _bin_source(kind: String) -> Array[Dictionary]:
	var bin = game.bins.get(kind)
	if not _keep_stock or not _stocked.has(kind):_stocked[kind] = game.model.count_at(kind,"bin")>0
	if not bin is Node3D or not bin.is_visible_in_tree() or not _stocked[kind]:return []
	return [{"bin":kind,"node":bin.get_node("ShelfPart") if bin.has_node("ShelfPart") else bin,"point":Storage.aim_point(bin)}]

## Builds of `definitions` (-> the milestone they need) lying loose or on a
## stand, unparented, carried by hand and prepared.
func _build_sources(definitions: Dictionary) -> Array[Dictionary]:
	var result: Array[Dictionary] = []
	if definitions.is_empty():return result
	var builds = game.get("builds")
	for id in builds if builds is Dictionary else {}:
		var build: Dictionary = game.model.assemblies[id]
		if not definitions.has(build.definition):continue
		if game.model.definitions.assemblies.get(build.definition,{}).get("carry_class","")=="equipment":continue
		var milestone: String = definitions[build.definition]
		if not milestone.is_empty() and not game.model.milestone(id,milestone):continue
		result.append_array(_lying(id))
	return result

## The build `id` as a pickup source while it lies loose or on a stand.
func _lying(id: String) -> Array[Dictionary]:
	var result: Array[Dictionary] = []
	var build: Dictionary = game.model.assemblies[id]
	var location := str(build.get("location",""))
	if str(build.get("parent","")).is_empty() and (location=="loose" or location.begins_with("station:")):result.append({"pickup":id,"build":id,"point":game.bodies[id].global_position})
	return result

## The nearest place to take `what` from, kept until another is clearly nearer.
func _nearest(candidates: Array[Dictionary], eye: Vector3, what: String) -> Dictionary:
	var places := candidates.map(func(found):return {"key":_key(found),"point":found.point,"for":found})
	var last: Dictionary = _fetched.get_or_add(what,{})
	# One that has just come there (a part set down) may be nearer from here.
	var keys := places.map(func(place):return place.key)
	if keys.any(func(key):return key not in last.get("among",[])):last.clear()
	last.among = keys
	return Marker.pick(places,last,eye).get("for",{})

## What tells one destination or source from the others.
func _key(place: Dictionary) -> String:
	if place.has("socket"):return "socket:"+str(place.socket)
	for id in ["sid","bin","loose","trolley","hook","pickup","station","home"]:
		if place.has(id):return "%s:%s/%s"%[id,place.get("owner",""),place[id]]
	return str(place.get("node"))

## The nearest station that is empty and large enough for the build, one where its work
## can go on before one where another build must be moved first; none on bench `except`.
func _free_station(build: String, except: Node = null) -> String:
	var best := ""
	var best_distance := INF
	var best_clear := false
	var registry = game.get("equipment")
	for station in game.stations:
		var node: Node3D = game.stations[station]
		if (except!=null and node.get_parent()==except) or not _takes(station,build):continue
		if game.has_method("station_error") and not game.station_error(station,build).is_empty():continue
		if game.model.assemblies.keys().any(func(id):return id!=build and game.model.assemblies[id].location=="station:"+station):continue
		var clear: bool = registry==null or not registry.has_method("in_the_way") or registry.in_the_way(build,station).is_empty()
		var distance: float = game.camera.global_position.distance_squared_to(node.global_position)
		if (clear and not best_clear) or (clear==best_clear and distance<best_distance):
			best = station
			best_distance = distance
			best_clear = clear
	return best

## Whether `station` is one for `build`, and large enough.
func _takes(station: String, build: String) -> bool:
	if game.has_method("station_accepts") and not game.station_accepts(station,build):return false
	return SolidHandling.fits_station(game.bodies[build],game.stations[station],game.station_hold(build) if game.has_method("station_hold") else Transform3D.IDENTITY,not game.has_method("station_turns") or game.station_turns(build))

func _bench_of(build: String) -> Node:
	var node = game.stations.get(str(game.model.assemblies[build].location).trim_prefix("station:"))
	return node.get_parent() if node is Node3D else null

## With no workbench free for `build`: the nearest build to take off one that could hold
## it, a finished one if any.
func _clears_stand(build: String) -> String:
	var benches := {}
	for station in game.stations:
		if (not game.stations[station].has_meta("accepts_builds") or game.makes(station,build)) and _takes(station,build):benches[game.stations[station].get_parent()] = true
	var best := ""
	var best_score := INF
	for id in game.builds:
		if id==build or not benches.has(_bench_of(id)):continue
		if game.get("equipment") is EquipmentRegistry and not game.equipment.busy_reason("build:"+id).is_empty():continue
		var score: float = game.camera.global_position.distance_to(game.bodies[id].global_position)
		if game.model.assemblies[id].slots.values().any(func(uid):return str(uid).is_empty()):score += 1000
		if game.components.home_full(id):score += 2000
		if score<best_score:
			best = id
			best_score = score
	return best

## The build that keeps the step's current work from going on where `owner` hangs, or "".
func _in_the_way(owner: String, step: Dictionary) -> String:
	var registry = game.get("equipment")
	var at := str(game.model.assemblies[owner].get("location",""))
	if registry==null or not registry.has_method("in_the_way") or not at.begins_with("station:"):return ""
	var other: String = registry.in_the_way(owner,at.trim_prefix("station:"))
	if other.is_empty():return ""
	for sid in objective_slots(step):
		if str(game.model.assemblies[owner].slots.get(sid,"-")).is_empty() and not registry.placement_error(owner,sid).is_empty():return other
	return ""

func update() -> void:
	clear()
	if game.paused:
		_reset_turn()
		return
	var hud = game.get("hud")
	if hud != null and hud.get("pocket_bar") != null:hud.pocket_bar.mark(next_pocket())
	var used := 0
	# Something the trip takes still to fetch: cue where to get it, not where
	# it goes, unless the hands are full of what goes in first. A build to fetch
	# glows where it lies, as the step's own build does.
	var list: Array[Dictionary] = []
	sources = pickup_sources()
	# When the selected pocket part already fits, keep its destination visible
	# while the same trip still points to stock for the next holes.
	var selected: String = game.components.selected_uid(game.selected_kind)
	var can_fit := not selected.is_empty() and not placements().is_empty()
	if shopping():pass
	elif sources.is_empty() or _in_hand or can_fit:
		list = placements()
		# A build's first piece that lies in a drawer is fetched like the stock beside it.
		var drawer: Node3D = game.components.drawer_of(list[0].pickup) if list.size() == 1 and list[0].has("pickup") else null
		if drawer != null:
			sources.append({"pickup":list[0].pickup,"build":list[0].build,"node":drawer,"point":Storage.aim_point(drawer)})
			list = []
	else:
		for found in sources:
			if found.has("build"):list = [found]
	var turning := _update_turn(list)
	var brought := _suggested_place(list)
	# Where the marker may point: every destination, or every source of the trip.
	var places: Array[Dictionary] = []
	var aimed := {}
	for placement in list:
		# The aimed snap preview already shows this destination: green when a
		# click would place it, amber otherwise. The pulse would only double it.
		var previewed := _previewed(placement)
		places.append({"key":_key(placement),"for":placement})
		if previewed:aimed = places[-1]
		if placement.has("home") and not placement.has("build"):
			var shelf: Dictionary = game.components.shelf_place(placement.home)
			places[-1].merge({"point":shelf.at*shelf.mesh.get_aabb().get_center(),"box":shelf.mesh.get_aabb(),"frame":shelf.at})
			if not previewed:
				_show_component(used,shelf.mesh,shelf.at,material)
				used += 1
			continue
		if placement.has("build"):
			_show_assembly(placement,hidden_material if turning or brought.get("listed") == placement else material)
			assembly_ghost.visible = not previewed
			places[-1].merge(_build_place(placement))
			continue
		var mesh: Mesh
		if placement.has("socket"):
			var plug: MeshInstance3D = game.components.cable.plug(placement.socket)
			mesh = plug.mesh
			places[-1].merge({"point":game.components.cable.point(placement.socket),"box":mesh.get_aabb(),"frame":plug.global_transform})
		else:
			mesh = game.components.preview_mesh(game.model.slot_definition(placement.owner,placement.sid).pose_source)
			places[-1].merge({"point":game.components.slot_point(placement.owner,placement.sid),"box":mesh.get_aabb(),"frame":game.slot_pose(placement.owner,placement.sid)})
		if previewed:continue
		_show_component(used,mesh,places[-1].frame,hidden_material if turning or brought.get("listed") == placement else ready_material if placement.get("ready",false) else material)
		used += 1
	if brought.has("build"):_show_assembly(brought,hidden_material)
	elif brought.has("sid") and used < component_ghosts.size():_show_component(used,game.components.preview_mesh(game.model.slot_definition(brought.owner,brought.sid).pose_source),game.slot_pose(brought.owner,brought.sid),hidden_material)
	# Every source of the trip glows; the marker points at one.
	var outline = game.get("interaction_outline")
	var focus: Node3D = outline.focused if outline != null else null
	for i in sources.size():
		var found: Dictionary = sources[i]
		if not found.has("node"):continue
		places.append({"key":_key(found),"for":found,"point":found.point})
		if _previewed(found):
			aimed = places[-1]
			continue
		# Pickup focus (aiming near the source) wins over the quieter cue.
		if i<source_outlines.size() and not (is_instance_valid(focus) and (focus==found.node or focus.is_ancestor_of(found.node))):source_outlines[i].focus(found.node)
	var eye: Vector3 = game.camera.global_position
	var place: Dictionary = Marker.take(aimed,_marked,eye) if _aim_settled(aimed,places) else Marker.pick(_in_sight(places),_marked,eye)
	# The place a machine holds its load over is the one it goes in, whichever is nearest.
	for each in places:
		if each["for"].get("ready",false):place = Marker.take(each,_marked,eye)
	# Refused with "Crouch", it stays on the place aimed at.
	var low := places.find_custom(func(each):return _asks_crouch(each["for"]))
	if low >= 0:place = Marker.take(places[low],_marked,eye)
	if place.get("for") in sources:source = place["for"]
	# Prefer the hidden place indicated by the turn cue.
	var offered: Dictionary = _stands().offer() if _stands() != null else {}
	for each in places:
		if not offered.is_empty() and each["for"].get("owner","") == offered.get("owner") and each["for"].get("sid","") == offered.get("sid"):place = Marker.take(each,_marked,eye)
	var controls = game.get("manual_control_guidance")
	if is_instance_valid(controls) and controls.leading:return
	var on := _arrow_on(place)
	if on == "work":_stands().mark_work(cue_marker,place["for"].owner,"part")
	elif on == "place":
		if not place.has("box"):
			var box: Variant = Marker.bounds_of(place["for"].node,true)
			place.merge({"box":box if box is AABB else AABB(),"frame":place["for"].node.global_transform})
		# While the aim hops between places a click fits one or the other: it keeps its colour.
		_fits = not aimed.is_empty() and not aimed["for"] in sources and (_fits or place.key == aimed.key) and game.ghost_material.albedo_color == game.SNAP_READY_COLOR or place["for"].get("ready",false)
		cue_marker.mark(place.point,place.box,place.frame,"part",AABB(),_fits,low >= 0 or _from_below(place,true))
	# What a turn of the work brings round is not walked to.
	var spot: Variant = brought.get("spot") if turning or brought.has("spot") else _walk_round(place)
	if spot != null:cue_marker.step_to(spot)
	if offered.get("connection",false):_stands().point_way(cue_marker,offered)
	elif turning:_stands().point_way(cue_marker,turn_way)

## What the arrow stands on for `place`: "place", "work" or "" (work_stands.gd arrow_on()).
func _arrow_on(place: Dictionary) -> String:
	if place.is_empty():return ""
	var found: Dictionary = place["for"]
	return _stands().arrow_on(found.owner,found.sid,place.point,game.components.sight_depth(found.owner,found.sid)) if _stands() != null and found.has("sid") and not found.has("build") else "place"

## Whether the marker goes to the place aimed at, {} for none.
func _aim_settled(aimed: Dictionary, places: Array[Dictionary]) -> bool:
	_aimed_for = _aimed_for+get_process_delta_time() if aimed.get("key","") == _aimed else 0.0
	_aimed = aimed.get("key","")
	if aimed.is_empty():return false
	var marked := places.find_custom(func(place):return place.key == _marked.get("key",""))
	if marked < 0 or places[marked].key == aimed.key or _aimed_for >= aim_settle_seconds:return true
	var ahead: Vector3 = -game.camera.global_basis.z
	var eye: Vector3 = game.camera.global_position
	return ahead.angle_to(aimed.point-eye) < ahead.angle_to(places[marked].point-eye)*AIM_CLEARLY

## The point the player aims at to put or take the build of `placement`, and its
## ghost's box in the ghost's own axes.
func _build_place(placement: Dictionary) -> Dictionary:
	var box: Variant = null
	for child in assembly_ghost.get_children():
		if not child.visible:continue
		var part: AABB = child.transform*child.mesh.get_aabb()
		box = part if box == null else box.merge(part)
	if box == null:box = AABB()
	var point: Vector3 = assembly_ghost.global_transform*box.get_center()
	if placement.has("station"):point = game.stations[placement.station].global_position
	elif placement.has("sid"):point = _seat_point(placement)
	return {"point":point,"box":box,"frame":assembly_ghost.global_transform}

## Where the arrow points at a build's place: where it is aimed at, or while the work hides that from
## the player, a part of it further out (`outside` in the slot) that shows.
func _seat_point(placement: Dictionary) -> Vector3:
	var points: Array = [game.mount_point(placement.sid,placement.owner,placement.build)]
	var outside: Array = game.model.slot_definition(placement.owner,placement.sid).get("outside",[])
	if outside.is_empty():return points[0]
	for at in outside:points.append(game.assembly_node(placement.owner).global_transform*AssemblyRuntime.vec(at))
	var shows := 0
	for i in range(points.size()-1,-1,-1):
		if game.targeting.can_see(points[i],[game.bodies[placement.build],game.assembly_node(game.model.top_level(placement.owner))]):shows = i
	var key := _key(placement)
	if _outside.get("key","")!=key:_outside = {"key":key,"at":shows,"other":0.0}
	_outside.other = 0.0 if shows==_outside.at else _outside.other+get_process_delta_time()
	if _outside.other>=sight_settle_seconds:_outside.merge({"at":shows,"other":0.0},true)
	return points[_outside.at]

## Those of `places` the player sees, once near enough to use one: the marker
## never leads through the work to its far side while a place on this side is free.
## All of them while none shows, and for anything but connections on a build.
func _in_sight(places: Array[Dictionary]) -> Array[Dictionary]:
	var targeting = game.get("targeting")
	var eye: Vector3 = game.camera.global_position
	if places.size() < 2 or targeting == null or not targeting.has_method("can_see") \
			or places.any(func(place):return not place["for"].has("sid") or place["for"].has("build")) \
			or not places.any(func(place):return eye.distance_to(place.point) <= game.SNAP_DISCOVERY_RANGE):
		_sight.clear()
		return places
	_sight_clock += get_process_delta_time()
	var known := _sight
	_sight = {}
	var fresh: Array[Dictionary] = []
	for place in places:
		if known.has(place.key):_sight[place.key] = known[place.key]
		else:fresh.append(place)
	# New ones first, the nearest of them first; until one shows, the marker stays put.
	fresh.sort_custom(func(a,b):return eye.distance_squared_to(a.point) < eye.distance_squared_to(b.point))
	for place in fresh.slice(0,LOOKS_PER_FRAME):_sight[place.key] = {"seen":_sees(place),"looked":_sight_clock,"other":0.0}
	for n in (mini(LOOKS_PER_FRAME,places.size()) if fresh.is_empty() else 0):
		_sight_turn = (_sight_turn+1)%places.size()
		var look: Dictionary = _sight[places[_sight_turn].key]
		look.other = 0.0 if _sees(places[_sight_turn]) == look.seen else look.other+_sight_clock-look.looked
		look.looked = _sight_clock
		if look.other >= sight_settle_seconds:look.merge({"seen":not look.seen,"other":0.0},true)
	var seen := places.filter(func(place):return _sight.get(place.key,{}).get("seen",false))
	if seen.is_empty():seen = places.filter(_from_below)
	return seen if not seen.is_empty() else places

func _sees(place: Dictionary) -> bool:return game.targeting.can_see.callv(_look_at(place))

func _look_at(place: Dictionary) -> Array:
	var owner: String = place["for"].owner
	var sid: String = place["for"].sid
	return [place.point,game.components.receiving_bodies(owner,sid),game.components.service_access(owner,sid),game.components.sight_depth(owner,sid)]

func _asks_crouch(found: Dictionary) -> bool:
	var targeting = game.get("targeting")
	return targeting != null and targeting.get("refusal") == Refusal.CROUCH and found.has("sid") and not found.has("build") and game.target.get("sid","") == found.sid and game.target.get("owner","") == found.owner

## Whether a connection near them is hidden from the player standing here and shows crouched: the
## arrow then points up at it, whichever they do. What was seen from another spot doesn't count;
## `marked`, the arrow's own place is looked at again at once.
func _from_below(place: Dictionary, marked: bool = false) -> bool:
	if not game.get("crouched") is bool or not place["for"].has("sid") or place["for"].has("build"):return false
	var up: Vector3 = game.camera.global_position-Vector3.UP*game.camera.position.y
	if up.distance_to(place.point) > game.SNAP_DISCOVERY_RANGE:return false
	var now := Engine.get_process_frames()
	if now != _below_frame:
		_below_frame = now;_below_looks = LOOKS_PER_FRAME;_below_clock += get_process_delta_time()
	var known: Dictionary = _below.get(place.key,{})
	var elsewhere: bool = known.is_empty() or up.distance_to(known.spot) > SAME_SPOT
	if elsewhere and marked or _below_looks > 0 and (elsewhere or _below_clock-known.looked >= sight_settle_seconds):
		_below_looks -= 1
		var sees := func(height: float) -> bool:return game.targeting.can_see.callv(_look_at(place)+[up+Vector3.UP*height])
		_below[place.key] = {"looked":_below_clock,"spot":up,"so":not sees.call(Controller.EYE) and sees.call(Controller.crouch_eye(game,up))}
	elif elsewhere:return false
	return _below[place.key].so

## Where to step for the arrow's place while they are near it and neither see it, standing or crouched, nor
## get to it straight ahead: on the way round, to the nearest spot that shows it within reach. Else null.
## Not for what the floor hoist brings to its place ("ready"): nobody has to step there. Whoever pushes it from the
## wrong side is led to where it goes in from.
func _walk_round(place: Dictionary) -> Variant:
	# The cable drawers face the long aisle. Enter it at the cross-aisle
	# instead of pointing diagonally through the closed shelf backs.
	if place.get("for",{}).get("bin","") in ["ch-194","ch-192","ch-193","ch-193-f","ch-191","ch-197"]:
		var feet: Vector3=game.player.global_position
		if feet.z>1.0 and feet.x<1.6:
			if feet.z>12.2 and feet.x< -5.65:return Vector3(-5,0,12.8)
			return Vector3(-5,0,.3) if feet.x< -4.4 else Vector3(2.28,0,.3)
		if feet.z>=-.5 and feet.x<1.6:return Vector3(2.28,0,.3)
		if absf(feet.x-2.28)<1 and feet.z> -16:return Vector3(2.28,0,-19)
	var targeting = game.get("targeting")
	var hoist = game.equipment.get_equipment("floor_hoist") if game.equipment!=null else null
	if hoist != null and hoist.gripped and not place.is_empty() and place["for"].has("sid") and place["for"].has("owner"):
		var side: Variant = hoist.come_round(place["for"].owner,place["for"].sid)
		if side != null:return side
	if floor_way == null or targeting == null or place.is_empty() or not place["for"].has("sid") or place["for"].has("build") or place["for"].has("ready") \
			or game.camera.global_position.distance_to(place.point) > AROUND or not targeting.on_foot():
		_around = false;_around_other = 0.0
		if floor_way != null:floor_way.forget()
		return null
	# Either way it holds for a moment first, so that an edge they pass can't flicker it.
	var shows: bool = _comes_to(place) or _from_below(place)
	_around_other = _around_other+get_process_delta_time() if shows == _around else 0.0
	if _around_other >= sight_settle_seconds:
		_around = not _around;_around_other = 0.0
	if not _around:
		floor_way.forget()
		return null
	return floor_way.to(str(place.key),place.point,func(eye):return targeting.can_see.callv(_look_at(place)+[eye]))

## Whether they see it and have it in reach, or straight on.
func _comes_to(place: Dictionary) -> bool:
	if not _sees(place):return false
	var eye: Vector3 = game.camera.global_position
	var delta: Vector3 = place.point-eye
	var span: float = game.REACH*game.REACH-delta.y*delta.y
	var ahead := delta.slide(Vector3.UP)
	var further := ahead.length()-sqrt(maxf(span,0.0))
	if further <= 0 and span > 0:return true
	var feet: Vector3 = eye-Vector3.UP*game.camera.position.y
	return span > 0 and (_stands() == null or _stands().walks_to(feet,feet+ahead.normalized()*(further+.01)))

## Whether hands take `owner` to a stand to be worked on: any of the workbenches', or its own.
func _bench_build(owner: String) -> bool:
	var definition: Dictionary = game.runtime.definition(owner)
	return not definition.has("only_station") or definition.get("carry_class") in ["hand","two_hand"]

func _stands() -> Node:return game.equipment.get_equipment("work_stands") if game.get("equipment") != null else null

## The connection a turn at the bench reveals, a step along the bench shows, or the
## prompt sends the aim to, as a placement: without its "owner" and "sid" when `list` has it, else
## the step still has parts to fetch, or the part in hand is for another page. "spot" is where to
## step. Or {}.
func _suggested_place(list: Array[Dictionary]) -> Dictionary:
	var stands = _stands()
	if stands == null:return {}
	var way: Dictionary = stands.offer()
	if way.is_empty():way = stands.shown_instead()
	if not way.get("connection",false):return {}
	var result := {"spot":way.spot} if way.has("spot") else {}
	for placement in list:
		if placement.get("build","") == way.child and placement.get("owner","") == way.owner and placement.get("sid","") == way.sid:
			result.listed = placement
			return result
	result.merge({"owner":way.owner,"sid":way.sid})
	if not way.child.is_empty():result.build = way.child
	return result

func _show_component(index: int, mesh: Mesh, at: Transform3D, glow: ShaderMaterial) -> void:
	var ghost := component_ghosts[index]
	ghost.mesh = mesh
	ghost.global_transform = at
	ghost.material_override = glow
	ghost.visible = true

## Whether every destination in `list` is a connection on one workbench's work, near, and hidden
## only because it faces away: then the cue shows the turn. Gone as soon as the work can't be
## turned for them; otherwise a changed sightline verdict must hold for turn_settle_seconds first.
func _update_turn(list: Array[Dictionary]) -> bool:
	_turn_age += get_process_delta_time()
	_turn_seen_for += get_process_delta_time()
	if _turn_age >= turn_look_seconds or list != _turn_list:
		var station := _turn_station(list)
		if station.is_empty() or station != turn_way.get("station",station):_reset_turn()
		if station.is_empty():return false
		var way := _turn_candidate(list,station)
		if way.is_empty() != _turn_seen.is_empty():_turn_seen_for = 0.0
		_turn_seen = way
		_turn_list = list
		_turn_age = 0.0
	if _turn_seen.is_empty() == turn_way.is_empty() or _turn_seen_for >= turn_settle_seconds:turn_way = _turn_seen
	return not turn_way.is_empty()

## The workbench hold with the work every one of `list` is a connection on, near enough, or "".
func _turn_station(list: Array[Dictionary]) -> String:
	var stands = _stands()
	if stands == null or list.is_empty():return ""
	var station: String = stands.hold_of(list[0].get("owner",""))
	if station.is_empty() or list.any(func(placement):return not placement.has("sid") or stands.hold_of(placement.owner) != station):return ""
	var eye: Vector3 = game.camera.global_position
	return station if stands.places(list).any(func(found):return eye.distance_to(found.point) <= TURN_RANGE) else ""

## Suggested turn, empty when a destination is already in sight.
func _turn_candidate(list: Array[Dictionary], station: String) -> Dictionary:
	var stands = _stands()
	var found: Array = stands.places(list)
	if found.any(stands.seen):return {}
	var offered: Dictionary = stands.offer()
	if offered.get("station","") == station:return offered
	# With the work in the hand it keeps to one place, however near another alike comes.
	var same: Array = found.filter(func(each):return each.owner == turn_way.get("owner","") and each.sid == turn_way.get("sid","")) if stands.turning() == station else []
	return stands.way_round(station,same if not same.is_empty() else found)

func _reset_turn() -> void:
	turn_way = {}
	_turn_seen = {}
	_turn_age = INF

func _previewed(placement: Dictionary) -> bool:
	var target: Dictionary = game.target
	# Aiming at a source to take from it: its pickup outline takes over.
	if placement.has("bin"):return (target.get("type","")=="bin" and target.get("kind","")==placement.bin) or target.get("on_stock","")==placement.bin
	if placement.has("hook"):return str(target.get("action","")).ends_with(":"+placement.hook)
	if placement.has("push"):return str(target.get("action","")).begins_with("push:") and target.get("node")==placement.node
	if placement.has("loose"):return target.get("type","")=="loose" and target.get("uid","")==placement.loose
	if placement.has("trolley"):return target.get("action","")=="take:"+placement.trolley
	# Aiming at the build to pick it up: its pickup outline takes over.
	if placement.has("pickup"):return target.get("type","")=="assembly" and target.get("build","")==placement.build
	if placement.has("home"):return target.get("action","")=="put:"+placement.home
	if not is_instance_valid(game.ghost) or not game.ghost.visible:return false
	if placement.has("station"):return target.get("type","")=="prep" and target.get("station","")==placement.station
	if placement.has("socket"):return target.get("socket")==placement.socket
	if placement.has("build"):return target.get("type","")=="mount" and target.get("owner","")==placement.owner and target.get("mount","")==placement.sid
	return target.get("type","")=="component" and target.get("owner","")==placement.owner and target.get("sid","")==placement.sid

func _show_assembly(placement: Dictionary, glow: ShaderMaterial) -> void:
	var build: String = placement.build
	var key := build
	for member in game.runtime.descendants(build):key += ":"+member+":"+str(game.assembly_node(member).get_meta("visual_revision",0))
	if key!=assembly_signature:
		for child in assembly_ghost.get_children():
			assembly_ghost.remove_child(child)
			child.queue_free()
		for piece in game.runtime.visual_pieces(build):
			var preview = MeshInstance3D.new()
			preview.mesh = piece.visual.mesh
			preview.transform = piece.transform
			preview.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			preview.set_meta("body_visual",piece.visual)
			assembly_ghost.add_child(preview)
		assembly_signature = key
	var body: Node3D = game.assembly_node(build)
	for child in assembly_ghost.get_children():
		var visual = child.get_meta("body_visual")
		child.visible = is_instance_valid(visual) and visual.visible
		# A drive can move a part without replacing its mesh.
		if child.visible and visual.get_parent()==body:child.transform = visual.transform
		child.material_override = glow
	if placement.has("pickup"):assembly_ghost.global_transform = game.assembly_node(build).global_transform
	elif placement.has("home"):assembly_ghost.global_transform = game.components.set_down_pose(build)
	elif placement.has("station"):assembly_ghost.global_transform = game.stations[placement.station].global_transform*(game.station_hold(build) if game.has_method("station_hold") else Transform3D.IDENTITY)
	else:assembly_ghost.global_transform = game.runtime.mount_pose(placement.owner,placement.sid,build)
	assembly_ghost.visible = true
