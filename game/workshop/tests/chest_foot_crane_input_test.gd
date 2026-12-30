extends "res://tests/chest_frame_crane_input_test.gd"
## The neck's foot by crane and real input: off the west trestles, where it lies upside down, over in its straps as it is
## lifted, and onto the shoulder beam. The crane holds it until its four big screws are in, driven from its platform, where
## the teleporter takes whoever went down for them. The build before it is supplied.
var load_id := "chest_foot"

func named() -> String:return "CHEST_FOOT_CRANE_INPUT"
func trip() -> String:return "neck_foot"
## What holds it, in the order it goes in, and what the crane says until then.
func holds() -> Array:return ["W-24__CH009","W-24__CH010","W-24__CH011","W-24__CH012","H-24100__CH005","H-24100__CH006","H-24100__CH007","H-24100__CH008"]
func held_for() -> String:return "Fasten the neck foot"

func run() -> void:
	if not await start("chest_neck_on"):finish_as(named());return
	bind();driver=PlayerDriver.new(game)
	await before()
	expect(game.model.milestone(load_id,"ready"),"it is ready")
	var page: Dictionary=game.manual_progress.tracked()
	expect(page.owner==BASE and page.definition.machine_scope.service_crane.task==trip(),"the manual turns to its flight: "+str(page.title))
	expect(crane.next_trip()==trip() and crane._ready_error(trip()).is_empty(),"the crane goes for it next: "+crane.next_trip()+" "+crane._ready_error(trip()))
	await seen(trip());game.player.global_position=PlayerDriver.on_pad(crane);await frames(6)
	ends_clear([trip()],BASE);ways_clear([trip()],BASE)
	if await ride_route(trip(),ROUND_Z):
		expect(game.model.assemblies[BASE].slots[load_id]==load_id,"it is in its place")
	expect(game.model.integrity_errors().is_empty(),"the model holds")
	finish_as(named())

func before() -> void:
	Staging.fill(game,load_id);await frames(6)

## Seated, the crane keeps it.
func on_magnets() -> void:
	expect(ride.request("magnets")==held_for() and crane.attached_count()==crane.required_ends,"the crane keeps hold of it: %s"%ride.blocked_reason)
	var lift: Node=game.equipment.get_equipment("chest_lift")
	expect(lift.request("up")==held_for(),"the lift waits for fastening: "+lift.action_error("up"))
	var level: Transform3D=game.assembly_node(load_id).global_transform
	expect(level.basis.y.dot(Vector3.UP)>.9999,"it lies the right way up: %s"%level)
	var path:="user://%s-%d.json"%[named().to_lower(),OS.get_process_id()]
	expect(RoundTrip.Save.new(game,path).write(game.save.snapshot()).is_empty(),"held by the crane it saves")
	var twin: Node=await RoundTrip.boot_isolated(self,path)
	var hook: Node=twin.equipment.get_equipment("service_crane")
	expect(hook.attached_count()==hook.required_ends and hook.uid==load_id,"loaded, the crane still holds it")
	twin.get_parent().free();DirAccess.remove_absolute(path)
	for sid in holds():
		await fasten(sid)
		if str(game.model.assemblies[BASE].slots[sid]).is_empty():return
		if sid!=holds().back():expect(ride.request("magnets")==held_for(),"not all in, the crane keeps hold: "+sid)
	expect(lift.request("up")=="Release the magnets","even fastened the load stays with the crane")
	expect(not crane.request("up").is_empty() and not crane.moving,"the crane cannot lift a fastened load")
	await aboard()

func aboard() -> void:
	var error: String=await teleport_to_crane()
	expect(error.is_empty() and ride.rider()!=null,"the teleporter takes them back up: "+error)
	ride.controls_ui.open();await frames(3)

const RoundTrip = preload("res://tests/kit/save_roundtrip.gd")

## The part taken from its drawer and put in, from the first stand it shows and answers from.
func fasten(sid: String) -> void:
	var kind: String=game.model.slot_definition(BASE,sid).accepts
	ride.controls_ui.shut()
	if game.model.definitions.parts[kind].carry_class=="pocket":expect(not game.model.transfer(kind,"bin","pocket").is_empty(),"one "+kind+" in the pocket")
	else:expect(game.model.carry_item(game.model.find_item(kind,"bin")).is_empty(),"one "+kind+" in the hands")
	var extra: Array=[]
	if load_id=="chest_foot" and sid==holds().front():
		var drawer: Node3D=game.bins[game.model.slot_definition(BASE,holds().back()).accepts]
		var point_at: Vector3=game.storage.aim_point(drawer)
		game.player.global_position=(point_at+drawer.global_basis.z*1.2)*Vector3(1,0,1)+Vector3.UP*.025
		for i in 3:extra.append(game.model.transfer(kind,"bin","pocket"))
		await frames(6)
		expect(game.manual_cue_marker.pointed.is_equal_approx(point_at),"With the washers, fetch the nearby screws before returning to the crane")
	await frames(4)
	var lit: Array=game.manual_placement_guidance.placements().map(func(row):return row.get("sid",""))
	expect(sid in lit or lit.any(func(one):return game.model.slot_definition(BASE,one).accepts==kind),"with it its place glows: %s %s"%[sid,lit])
	game.player.global_position=PlayerDriver.on_pad(crane);await frames(6)
	var cue: Node=game.manual_control_guidance
	expect((cue.marked==crane.console_node and cue.leading)==(load_id=="chest_foot"),sid+": only work from above sends the player back up")
	for uid in extra:game.model.transfer(kind,"pocket","bin",uid)
	var point: Vector3=game.components.slot_point(BASE,sid);var seen:=false;var told: Array=[]
	for feet: Vector3 in stands_for(point):
		game.player.global_position=feet;game.player.velocity=Vector3.ZERO;await frames(4)
		driver.look(point);await frames(4)
		seen=game.target.get("type","")=="component" and game.target.get("sid","")==sid and game.automation.access_error().is_empty()
		if seen:break
		var said: String=game.hud.target_label.text
		if not told.has(said):told.append(said)
	expect(seen,"%s is in sight and in reach: %s"%[sid,told])
	if not seen:return
	driver.click();await frames(4)
	expect(not str(game.model.assemblies[BASE].slots[sid]).is_empty(),"a click puts it in: "+game.hud.toast_label.text)

## The platform's floor, along its rail.
func stands_for(_point: Vector3) -> Array:
	var deck: Vector3=ride._deck_world();var found: Array=[]
	for z in [0.0,-.3,.3]:
		for x in [0.0,-.3,.3,-.5,.5]:found.append(deck+Vector3(x,.05,z))
	return found

## Stop in the straps and finish the turn by hand in the reloaded workshop.
func engage(label: String) -> bool:
	if not await super(label):return false
	if load_id!="chest_foot" or not test_part("turn"):return true
	expect(ride._lift_through()>1,"the foot turns in its straps")
	if ride._lift_through()<=1:return false
	if not await hold_key(KEY_SPACE,func():return ride.phase=="lift" and ride.weight>=.45,1500):
		expect(false,"the load turns halfway");return false
	var pose: Transform3D=ride.load_pose()
	for key in [KEY_W,KEY_C]:
		expect("Finish lifting" in await heard([key],4),"the crane asks for the rest of the lift")
	var path:="user://turn-%d.json"%OS.get_process_id()
	expect(RoundTrip.Save.new(game,path).write(game.save.snapshot()).is_empty(),"the half turn saves")
	var twin: Node=await RoundTrip.boot_isolated(self,path)
	var hook: Node=twin.equipment.get_equipment("service_crane")
	expect(hook.ride.phase=="lift" and hook.ride.load_pose().is_equal_approx(pose),"the half turn loads in place")
	if hook.ride.phase=="lift":
		hook.ride.controls_ui.open()
		twin.scripted_controls[KEY_SPACE]=true
		for tick in 600:
			if hook.ride.phase!="lift":break
			await frames(1)
		twin.scripted_controls[KEY_SPACE]=false
		expect(hook.ride.phase=="fly" and hook.ride.load_pose().basis.y.dot(Vector3.UP)>.999,"held Space finishes the loaded turn upright")
	twin.get_parent().free();DirAccess.remove_absolute(path)
	# A separate ride goes all the way to fastening. Direct runs do both.
	return test_part("landing")
