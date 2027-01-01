extends "res://tests/kit/stage_section.gd"
## Empty stands (scripts/empty_stands.gd): each crane rack and store stands while
## its part is on it or on the hook from it, and is gone once the part has left. A
## fresh workshop; the left shin delivered, then lifted back off with the player
## on the rack's spot; the finished robot's hall, saved and reloaded.
const Save = preload("res://scripts/workshop_save.gd")
## Used again after their load leaves, so they stay for the finished robot.
const KEPT: Array[String] = ["CraneRack_foot_cradle","right_foot_store"]
const RACK := "leg_shin_rack"
const SHIN := "LG-100__001"
## Sections that ran to their end: a script error stops one without failing a check.
var ran: Array[String] = []

func run() -> void:
	await fresh()
	await round_trip()
	await finished()
	await reloaded()
	expect(ran == ["fresh","round_trip","finished","reloaded"],"every section ran to its end: "+str(ran))
	var passed: bool = checks.all(func(check):return check.passed)
	print("EMPTY_STANDS ","PASS " if passed else "FAIL ",checks.size()," checks")
	if game != null:game.free()
	quit(0 if passed else 1)

func open(stage: String) -> void:
	if game != null:
		game.free();game = null
		await frames(2)
	game = await boot_workshop(stage)
	stages = Stages.new(game)

func stands() -> Dictionary:return game.leg_layout.stands.stands

## Posts of this stand that physics still meets.
func met(support: String) -> int:
	var count := 0
	for part in stands()[support].parts:
		if part.body == null:continue
		var query := PhysicsPointQueryParameters3D.new()
		query.position = part.body.global_position
		query.collision_mask = PhysicsLayers.WORLD
		if game.get_world_3d().direct_space_state.intersect_point(query,16).any(func(hit):return hit.collider == part.body):count += 1
	return count

func posts(support: String) -> int:return stands()[support].parts.filter(func(part):return part.body != null).size()

## Standing: every post and board there, shown and solid.
func up(support: String) -> bool:
	var stand: Dictionary = stands()[support]
	return stand.solid and stand.depth == 0.0 and met(support) == posts(support) \
		and stand.parts.all(func(part):return part.visual.visible == part.shown and part.visual.global_transform.is_equal_approx(part.rest))

func gone(support: String) -> bool:
	var stand: Dictionary = stands()[support]
	return not stand.solid and stand.depth == 1.0 and met(support) == 0 \
		and stand.parts.all(func(part):return not part.visual.visible and (part.body == null or part.body.collision_layer == 0))

func _plate_visible(text: String) -> bool:
	for label in game.find_children("Nameplate","MeshInstance3D",true,false):
		if label.get_child(0).get_meta("legend") == text:return label.get_child(0).is_visible_in_tree()
	return false

func fresh() -> void:
	await open("")
	var down: Array = stands().keys().filter(func(support):return not up(support))
	var expected := {}
	for spec in game.leg_layout.layout().crane.tasks.values():
		var support: String = spec.source_support
		if support in ["foot_cradle_pad","right_foot_store"]:continue
		if support.ends_with("_store") or not spec.get("rack_contacts",[]).is_empty():expected[support] = true
	expect(stands().size()==expected.size() and stands().has_all(expected.keys()) and "chest_store" not in stands() and "shroud_stand" in stands() and down.is_empty(),"Fresh workshop: every crane store and rack is up and solid, %d of %d, not up %s"%[stands().size(),expected.size(),str(down)])
	ran.append("fresh")

func round_trip() -> void:
	await open("left_leg_build")
	# The orientation room deliberately hides the whole hangar on a fresh start.
	expect(not _plate_visible("CHEST"),"no store plate for the chest built on the lift")
	for text in ["BACKPACK","STRUCTURAL SHIN","RIGHT STRUCTURAL SHIN"]:
		expect(_plate_visible(text),text+" starts on its stand")
	var crane = game.equipment.get_equipment("service_crane")
	var error: String = stages.dock_foot(game.equipment.get_equipment("foot_carrier"))
	if error.is_empty():error = stages.gantry_front("upper",true)
	expect(error.is_empty(),"the foot is docked and the upper gantry open: "+error)
	await frames(45)
	var standing: Array = stands().keys().filter(up)
	expect(RACK in standing and standing.size() > 10,"before the pickup the shin's rack stands among the others still in use: "+str(standing))
	if not command(crane,"pickup") or not command(crane,"down"):return
	expect(crane.task == "shin","the crane's next pickup is the shin: "+crane.task)
	supply_rig(crane,true)
	if not command(crane,"up") or not command(crane,"go:receiver"):return
	await frames(40)
	expect(game.model.items[SHIN].location == "support:crane_rigging" and up(RACK),"with the shin on the hook on its way out, its rack still stands")
	if not command(crane,"down"):return
	await frames(3)
	var stand: Dictionary = stands()[RACK]
	expect(game.model.items[SHIN].location == "installed" and not stand.solid and met(RACK) == 0 and stand.depth > 0.0 and stand.depth < .5 and stand.parts[0].visual.visible,"delivered: the posts stop being solid at once and start to sink: depth "+str(stand.depth))
	await frames(40)
	var fallen: Array = standing.filter(func(support):return support != RACK and not up(support))
	expect(gone(RACK),"half a second later the shin's rack is gone, its title board too")
	expect(not _plate_visible("STRUCTURAL SHIN") and _plate_visible("RIGHT STRUCTURAL SHIN"),"the delivered shin takes down only its own rack plate")
	expect(fallen.is_empty(),"and every other stand is still up: "+str(fallen))

	# Lifted back off with the player standing where the rack was.
	var spot: Vector3 = stand.bounds.get_center();spot.y = .01
	game.automation.place_player(spot)
	await frames(10)
	var stood: Vector3 = game.player.global_position
	if not command(crane,"up"):return
	await frames(40)
	expect(game.model.items[SHIN].location == "support:crane_rigging" and game.leg_layout.stands.needed(RACK,SHIN),"lifted back off, the shin needs its rack again")
	expect(gone(RACK) and game.player.global_position.distance_to(stood) < .05,"the rack waits for the player standing on its spot, who is not held or moved")
	var lying := RigidBody3D.new();lying.freeze = true;lying.collision_layer = PhysicsLayers.LOOSE_PARTS;lying.collision_mask = 0
	var shape := CollisionShape3D.new();shape.shape = BoxShape3D.new();shape.shape.size = Vector3.ONE*.1;lying.add_child(shape)
	game.add_child(lying);lying.global_position = stand.solids[0].at.origin
	game.player_controller.spawn(game.SPAWN)
	await frames(10)
	expect(gone(RACK),"and it waits for a loose part lying where a post goes")
	var trolley: Node3D = game.equipment.get_equipment("parts_trolley")
	var parked: Transform3D = trolley.global_transform
	trolley.global_position = Vector3(stand.solids[0].at.origin.x,parked.origin.y,stand.solids[0].at.origin.z)
	await frames(3)
	lying.free()
	await frames(10)
	expect(gone(RACK),"and for the parts trolley parked there")
	trolley.global_transform = parked
	await frames(3)
	expect(stand.solid and met(RACK) == posts(RACK) and stand.depth > .5 and stand.depth < 1.0,"the spot clear, the posts are solid and rising: depth "+str(stand.depth))
	await frames(40)
	expect(up(RACK) and game.model.items[SHIN].location == "support:crane_rigging","the rack stands again while the shin is still on the hook")
	if not command(crane,"go:source") or not command(crane,"down"):return
	await frames(10)
	expect(game.model.items[SHIN].location == "support:"+RACK and up(RACK),"the shin lands on its standing rack")
	ran.append("round_trip")

## Files a visible or solid post under its rack or store.
func note(group: String, id: String, piece: Dictionary, shown: Dictionary, solid: Dictionary) -> void:
	if piece.visual.visible:
		if not shown.has(group):shown[group] = []
		shown[group].append(id)
	if piece.has("body") and piece.body.collision_layer != 0:solid[group] = true

func finished() -> void:
	await open("complete")
	await frames(45)
	# Every post the hall was built with, whether or not a stand lists it.
	var shown := {}
	var solid := {}
	for piece in game.leg_layout.static_pieces:
		if piece.id.begins_with("CraneRack_"):note(piece.id.trim_suffix("_tie"),piece.id,piece,shown,solid)
	for id in game.leg_layout.blockout.pieces:
		if "_store_" in id:note(id.get_slice("_store_",0)+"_store",id,game.leg_layout.blockout.pieces[id],shown,solid)
	if shown.is_empty():print("VISIBLE_AT_COMPLETE none")
	for group in shown:print("VISIBLE_AT_COMPLETE ",group," ",shown[group])
	expect(shown.keys().all(func(group):return group in KEPT) and solid.keys().all(func(group):return group in KEPT),"at complete only posts that are used again are visible or solid: shown %s, solid %s"%[str(shown.keys()),str(solid.keys())])
	for text in ["CHEST","BACKPACK","STRUCTURAL SHIN","RIGHT STRUCTURAL SHIN"]:
		expect(not _plate_visible(text),text+" is stowed with its own stand")
	for text in ["ANKLE CRADLE","WAIST BEARING","ARM PARKING"]:
		expect(_plate_visible(text),text+" remains on its fixed frame")
	# On the hook every trip reads alike: only the store's own trip raises it.
	var crane = game.equipment.get_equipment("service_crane")
	var backpack: Dictionary = game.model.assemblies.backpack
	var held: String = backpack.location
	var task: String = crane.task
	backpack.location = "support:crane_rigging"
	var wanted: Array = []
	for trip in ["backpack","backpack_store"]:
		crane.task = trip
		wanted.append(game.leg_layout.stands.needed("backpack_store","backpack"))
	backpack.location = held;crane.task = task
	expect(wanted == [false,true],"on the hook for the robot the backpack's store is not needed; on its own store trip it is: "+str(wanted))
	ran.append("finished")

## A save loads with its empty stands already down, and a player saved where a
## post stood is put back there.
func reloaded() -> void:
	var post: Vector3 = stands()[RACK].solids[0].at.origin
	game.automation.place_player(Vector3(post.x,.01,post.z))
	await frames(15)
	var stood: Vector3 = game.player.global_position
	var path := "user://empty-stands-%d.json"%OS.get_process_id()
	var error: String = Save.new(game,path).write(game.save.snapshot())
	game.free();game = null
	await frames(2)
	game = await boot_save(ProjectSettings.globalize_path(path),"complete",0)
	Save.delete(path)
	expect(error.is_empty() and game != null,"the finished hall saves and loads: "+error)
	if game == null:return
	expect(game.model.assemblies.power_core.parent=="chest_base" and not stands().has("core_store"),"loaded, the core stays in the chest and has no store")
	var left: Array = stands().keys().filter(func(support):return not gone(support))
	expect(left.is_empty(),"loaded, every empty stand is simply down: "+str(left))
	expect(game.player.global_position.distance_to(stood) < .1,"the player saved where a post stood is put back there: "+str(game.player.global_position))
	ran.append("reloaded")
