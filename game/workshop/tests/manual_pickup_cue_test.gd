extends "res://tests/kit/harness.gd"
## The manual cue's pickup sources (manual_placement_guidance.gd pickup_sources()):
## until the player carries what the step's next stretch of hand work takes,
## every stocked bin, drawer or shelf holding a part of it glows at once and the
## cone points at the nearest, or the aimed one; E at each takes its part, and once
## everything is carried the cone moves to a destination. From the foot stage's staged save:
## the foot's first rail (a shelf in the hall's foot aisles), then by supplied
## stages the forefoot's bushings (a drawer), the hip's pedestal with its washers
## and bolts (a shelf and two drawers, one trip) and the left leg's ankle flange
## washers and bolts (two drawers, into pockets, one trip). The pickups and
## pocket keys are desktop input; the stages between them are supplied progress.
const Stages=preload("res://scripts/build_stages.gd")
const Driver=preload("res://tests/kit/player_driver.gd")
const Marker=preload("res://scripts/manual_cue_marker.gd")
var game: Node
var cue: Node
var driver

func _initialize() -> void:call_deferred("run")

func run() -> void:
	var started:=Time.get_ticks_msec()
	game=await boot_workshop("foot")
	cue=game.manual_placement_guidance
	driver=Driver.new(game)
	var stages=Stages.new(game)
	# Where the stage left the player, clear of the supplied crane trips.
	var rest: Vector3=game.player.global_position
	# Foot: the outer rear rail, carried from its shelf, then dropped loose.
	if await pickup("foot rail","foot",["fa-100-a"]):await loose_source("fa-100-a")
	await put_back()
	if not await advance(stages,["foot","actuator"]):return finish(started)
	# Forefoot: a bushing, carried from its compact kit drawer.
	await pickup("forefoot bushings","forefoot",["fa-211"])
	await put_back()
	if not await advance(stages,["foot_drives","foot_sole"]):return finish(started)
	# Hip: the pedestal from the hip kit shelf, and its washers and bolts into
	# pockets while holding it: one trip.
	await pickup("hip pedestal","pelvis",["pv-101","lg-w36","pv-h36120"])
	await put_back()
	if not await advance(stages,["hip_frame","hip_waist","hip_armour","pelvis"]):return finish(started)
	# Left leg: dock the foot and deliver the shin (supplied), then the ankle
	# flange's washers, into a pocket; another pocket selected still counts as
	# having them.
	driver.stage_pose("clear of the crane",rest)
	await frames(2)
	var error: String=stages.dock_foot(game.equipment.get_equipment("foot_carrier"))
	await frames(2)
	# A crane page (the shin's delivery) keeps the crane's own cues: no source.
	var crane_step: Dictionary=game.manual_progress.tracked()
	expect(error.is_empty() and str(crane_step.get("owner",""))=="left_leg" and cue.objective_slots(crane_step).is_empty() and cue.source.is_empty(),"on the shin's crane page (%s p%s) the cone is left to the crane's cues"%[crane_step.get("owner",""),crane_step.get("page","")])
	if error.is_empty():error=stages._transfer("shin")
	if error.is_empty():error=stages._park()
	await frames(2)
	expect(error.is_empty(),"the left leg's foot docks and its shin is delivered (supplied): "+error)
	# Both pocket kinds of the ankle flange, washers and bolts, in one trip.
	if error.is_empty() and await pickup("leg ankle washers and bolts","left_leg",["lg-w36","lg-m36-90"]):
		var empty: int=game.model.pockets.find("")
		driver.tap([KEY_1,KEY_2,KEY_3,KEY_4,KEY_5,KEY_6,KEY_7,KEY_8,KEY_9,KEY_0][empty])
		await frames(2)
		expect(game.selected_kind.is_empty() and cue.source.is_empty() and not cue.placements().is_empty(),"leg ankle washers and bolts: with another pocket selected, the washers in a pocket still cue their destinations, not the drawer")
	finish(started)

func finish(started: int) -> void:
	var failed=checks.filter(func(check):return not check.passed).size()
	print("MANUAL_PICKUP_CUE ","PASS " if failed==0 else "FAIL ",checks.size()," checks, %.1f s"%((Time.get_ticks_msec()-started)/1000.0))
	game.free()
	quit(1 if failed else 0)

## Supplied stages, a frame apart as the stage runner leaves them.
func advance(stages: RefCounted, names: Array) -> bool:
	for stage in names:
		var error: String=stages.complete(stage)
		expect(error.is_empty(),stage+" completes (supplied): "+error)
		if not error.is_empty():return false
		await frames(2)
	return true

## The cue seen from `feet` after a frame of play; a staging pose, not a walk.
func view_from(label: String, feet: Vector3) -> void:
	driver.stage_pose(label,feet)
	await frames(2)

## Whether the arrow is on the thing in `box`: the cone, or off-screen the edge arrow to it.
func marker_on(box: Variant) -> bool:
	var marker=cue.cue_marker
	return box is AABB and marker.pointed is Vector3 and (box as AABB).grow(.1).has_point(marker.pointed) and marker.marker.visible!=marker.edge_arrow.visible

func where() -> String:
	var marker=cue.cue_marker
	var at: Variant=marker.pointed
	return "%s, on screen %s, cone %s, edge arrow %s"%[at,game.camera.unproject_position(at) if at is Vector3 else "-",marker.marker.visible,marker.edge_arrow.visible]

## The places the held part goes, as the player aims at them.
func destinations() -> Array:
	return cue.placements().map(func(goal):return game.components.slot_point(goal.owner,goal.sid))

## The bin kinds the cue's sources are, sorted.
func source_kinds() -> Array:
	var kinds: Array=cue.sources.map(func(found):return str(found.get("bin",found.get("loose",found.get("build","?")))))
	kinds.sort()
	return kinds

func glow_of(kind: String) -> Node3D:
	var bin: Node3D=game.bins[kind]
	return bin.get_node("ShelfPart") if bin.has_node("ShelfPart") else bin

## Fitted drawers and the hardware bank trace one plain front. Other
## cabinets still include the pull. Cards and lamps never get a contour.
func drawer_outline(kind: String, outline: Node3D) -> bool:
	var bin: Node3D = game.bins[kind]
	return outline.focused==bin and outline.copies.size()==(1 if bin.has_meta("front") else 2)

## Whether the cue glows on the `kind` bin as one of the trip's sources.
func glows(kind: String) -> bool:
	for i in mini(cue.sources.size(),cue.source_outlines.size()):
		if cue.sources[i].get("bin","")!=kind:continue
		var outline = cue.source_outlines[i]
		if outline.focused!=glow_of(kind):return false
		return not game.bins[kind].get_meta("drawer") or drawer_outline(kind,outline)
	return false

## One fetching trip on `owner`'s tracked step (playtest 2026-12-23, "pick up
## washer and screws" together): with empty hands every bin in `kinds` glows at
## once and the cone is on the nearest; E at each in turn takes its part
## (a hand part first, the pocket parts while holding it), and each bin stops
## glowing once its part is carried while the others keep glowing. With
## everything carried, the cone moves to one of the destinations.
func pickup(label: String, owner: String, kinds: Array) -> bool:
	var step: Dictionary=game.manual_progress.tracked()
	expect(str(step.get("owner",""))==owner,label+": the tracked step is "+owner+"'s (%s p%s)"%[step.get("owner",""),step.get("page","")])
	var first: Node3D=game.bins[kinds[0]]
	var wanted: Array=kinds.duplicate();wanted.sort()
	await view_from(label+": above the aisle, away from the "+kinds[0]+" bin",game.storage.aim_point(first)+first.global_basis.z*4+Vector3.UP*4)
	expect(source_kinds()==wanted,label+": with empty hands the cue's sources are the bins of "+", ".join(kinds)+" (got "+", ".join(source_kinds())+")")
	expect(kinds.all(glows),label+": every bin of the trip glows at once")
	expect(not cue.source.is_empty() and marker_on(Marker.bounds_of(cue.source.get("node"))),label+": the arrow is on the nearest of them: "+where())
	for n in kinds.size():
		var kind: String=kinds[n]
		var pocket: bool=game.model.definitions.parts[kind].carry_class=="pocket"
		var bin: Node3D=game.bins[kind]
		var front: Vector3=game.storage.aim_point(bin)
		var feet: Vector3=front+bin.global_basis.z*1.25;feet.y=.025
		await driver.stage_aim(label+": at the "+kind+" bin",front,feet)
		await frames(2)
		expect(game.target.get("type","")=="bin" and game.target.get("kind","")==kind,label+": aiming at the "+kind+" bin targets it")
		expect(cue.source.get("bin","")==kind and marker_on(Marker.bounds_of(cue.source.node)) and not glows(kind),label+": aimed at, the "+kind+" bin's pickup outline replaces its glow, the arrow still on it")
		if bin.get_meta("drawer"):expect(drawer_outline(kind,game.interaction_outline),label+": the drawer keeps its pickup contour")
		driver.tap(KEY_E)
		await frames(3)
		var held: String=game.model.find_item(kind,"pocket") if pocket else game.model.held_item()
		expect(not held.is_empty() and game.model.items[held].kind==kind,label+": E at the bin takes a "+kind)
		if held.is_empty():return false
		var rest: Array=kinds.slice(n+1);rest.sort()
		expect(source_kinds()==rest,label+": carrying the "+kind+", the cue's sources are "+(", ".join(rest) if not rest.is_empty() else "none")+" (got "+", ".join(source_kinds())+")")
		if not rest.is_empty():expect(rest.all(glows),label+": the trip's other bins still glow")
	expect(cue.source.is_empty() and not cue.placements().is_empty(),label+": carrying everything, the cue leaves the bins for the destinations")
	var goals:=destinations()
	expect(not goals.is_empty() and cue.component_ghosts.any(func(ghost):return ghost.visible),label+": the destinations glow")
	if goals.is_empty():return false
	await view_from(label+": away from the destinations",goals[0]+Vector3(4,4,0))
	expect(cue.source.is_empty() and cue.cue_marker.pointed in destinations(),label+": from afar, the arrow is on one of the %d destinations: %s"%[goals.size(),cue.cue_marker.pointed])
	return true

## The held part dropped loose: nearer than any other stock, it is the source;
## with its bin empty, it stays the source even from the bin.
func loose_source(kind: String) -> void:
	driver.tap(KEY_Q)
	await frames(30)
	var uid: String=game.loose.keys().filter(func(id):return game.model.items[id].kind==kind).front() if game.loose.keys().any(func(id):return game.model.items[id].kind==kind) else ""
	expect(not uid.is_empty(),"Q drops the "+kind+" loose")
	if uid.is_empty():return
	var body: Node3D=game.loose[uid]
	await view_from("beside the dropped "+kind,body.global_position+Vector3(0,4,3))
	expect(cue.source.get("loose","")==uid and marker_on(Marker.bounds_of(body)),"the dropped "+kind+" is the nearest source: the arrow is on it: "+where())
	if game.model.count_at(kind,"bin")==0:
		var bin: Node3D=game.bins[kind]
		await view_from("at the empty "+kind+" bin",game.storage.aim_point(bin)+bin.global_basis.z*1.25)
		expect(cue.source.get("loose","")==uid,"the empty "+kind+" bin is never cued; the loose one is")

## Returns whatever the checks took to its bin, so the next stage starts from
## its boundary (teardown, not player input).
func put_back() -> void:
	var held: String=game.model.held_item()
	if not held.is_empty():game.components.drop(true)
	for uid in game.loose.keys():
		if game.model.items[uid].location=="loose" and game.part_defs.get(uid,{}).get("location","bin")=="bin":
			game.model.set_item_location(uid,"bin")
			game.loose[uid].queue_free()
			game.loose.erase(uid)
	for kind in game.model.pockets.duplicate():
		while not kind.is_empty() and not game.model.find_item(kind,"pocket").is_empty():game.model.transfer(kind,"pocket","bin")
	game.model.changed.emit()
	await frames(2)
