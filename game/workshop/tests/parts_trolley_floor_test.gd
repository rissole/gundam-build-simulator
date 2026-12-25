extends "res://tests/kit/parts_trolley_section.gd"
## The parts trolley where the floor or the room runs out, by real keys: run with Shift
## into a shelf, a lift's ramp, the mobile platform's ramp and a control's plinth;
## mashed about in a shelf corner and an aisle's blind end and brought out again; every
## place on it reached from a bench without a step; and saved from the pause menu with
## its load on, then launched and used. Its starting places are stood, not pushed to.
const KEYS:=[KEY_W,KEY_S,KEY_A,KEY_D,KEY_SHIFT]
const LOAD:=[["fa-100-a","rack",0.0,1.6],["fa-205","top",.3,1.3],["fa-104-b","low",-.2,1.55]]

func run() -> void:
	summary_label="PARTS_TROLLEY_FLOOR"
	if not await start("foot"):finish();return
	trolley=game.equipment.get_equipment("parts_trolley");driver=PlayerDriver.new(game)
	await running()
	await levels()
	await corners()
	await reach()
	await menu_save()
	await let_go_in_load()
	print("TROLLEY_BLOCKED_US ",dearest)
	finish()

func stand(at: Vector3, yaw: float) -> void:
	trolley._stand(Transform3D(Basis(Vector3.UP,yaw),at));await frames(3)
	expect(trolley._depth(trolley.global_transform,trolley._ignored())==0.0,"stood at %s"%str(at))

## Never in anything, always on the floor, and its pusher clear and behind the bar.
func sound() -> String:
	if trolley._depth(trolley.global_transform,trolley._ignored())>.002:return "in something at %s"%str(trolley.global_transform)
	if absf(trolley.global_position.y)>.001 or absf(trolley.global_basis.y.y-1)>.0001:return "off the level"
	for x in [-.62,.62]:
		for z in [-.42,.42]:
			if not trolley._floored(trolley.to_global(Vector3(x,0,z)),0.0):return "a caster off the floor at %s"%str(trolley.global_position)
	if trolley.grip!=0 and trolley._strain(trolley.global_transform,game.player.global_position).y>trolley.ARM+.06:return "its pusher left behind"
	if absf(game.player.global_position.y)>.06:return "its pusher off the floor"
	return ""

## Pushed on with Shift from where it stands until it has stood still a while.
func run_into(what: String, least: float) -> void:
	if not await grab(1):return
	var from: Vector3=trolley.global_position;var quickest:=0.0;var still:=0;var wrong:=""
	driver.key(KEY_SHIFT);driver.key(KEY_W,true,true)
	for tick in 400:
		var was: Vector3=trolley.global_position
		await frames(1)
		quickest=maxf(quickest,absf(trolley.speed))
		if wrong.is_empty():wrong=sound()
		still=still+1 if trolley.global_position.distance_to(was)<.0005 else 0
		if still in [20,25,30]:
			# The dearest tick: blocked, it tries every way round.
			var began:=Time.get_ticks_usec();trolley.speed=-trolley.RUN;trolley._roll(1.0/60);dearest=maxi(dearest,Time.get_ticks_usec()-began)
		if tick>30 and still>30:break
	expect(wrong.is_empty() and still>30 and trolley.global_position.distance_to(from)>least,"run into %s, it stops at %s after %.1f m, up to %.1f m/s: %s"%[what,str(trolley.global_position),trolley.global_position.distance_to(from),quickest,wrong])
	fastest=maxf(fastest,quickest)
	await let_go()

var fastest:=0.0
var dearest:=0

func running() -> void:
	# Pushed from its +x end, it goes toward its own -x.
	await stand(Vector3(7.75,0,5.2),-PI/2)
	await run_into("the shelving",4.0)
	expect(absf(fastest-trolley.RUN)<.05,"Shift pushes at a run: %.2f m/s"%fastest)

func levels() -> void:
	var lift: Node=game.equipment.get_equipment("left_lift");var platform: Node=game.equipment.get_equipment("mobile_platform")
	await stand(Vector3(lift.global_position.x,0,19.3),PI/2)
	await run_into("the lift's ramp",.4)
	await stand(platform.global_position+Vector3(0,0,4.6),-PI/2)
	await run_into("the mobile platform's ramp",.4)
	await stand(Vector3(12.9,0,9.1),PI)
	await run_into("the leg rig's plinth",.3)
	# The foot rig's pit has a plate over it, walked on; wherever the trolley has room there, it holds.
	var open:=0;var sunk:=0
	for x in range(26,31):
		for z in range(3,13):
			for yaw in 4:
				var at:=Transform3D(Basis(Vector3.UP,yaw*PI/4),Vector3(x*.5,0,z*.5))
				if trolley._depth(at,trolley._ignored())>0.0:continue
				open+=1
				if not [Vector3(.62,0,.42),Vector3(-.62,0,.42),Vector3(.62,0,-.42),Vector3(-.62,0,-.42)].all(func(caster):return trolley._floored(at*caster,0.0)):sunk+=1
	expect(open>0 and sunk==0,"over the foot rig's pit the plate carries it wherever it has room (%d places)"%open)

## Let go while pushed off their place, into a long load: they come free of it on the
## floor and walk away.
func let_go_in_load() -> void:
	expect(trolley.request("store:rack:%d:0"%trolley.free_hole(LOAD[0][0])).is_empty() and not game.model.hands_occupied(),"the rail back on the rack")
	await stand(Vector3(6.0,0,-.5),PI/2)
	expect(trolley._solids.rack.shape.size.x>1.9 and not trolley._solids.rack.disabled,"a long part on the rack: %s"%str(trolley._solids.rack.shape.size))
	for end in [1,-1]:
		if not await grab(end):continue
		var reach: float=trolley._solids.rack.position.x*end+trolley._solids.rack.shape.size.x/2
		game.player.global_position=trolley.to_global(Vector3(end*minf(reach-.1,1.2),.02,trolley.DECK_Z+trolley.ARM))
		driver.key(KEY_E,false)
		await frames(40)
		var stood: Vector3=game.player.global_position
		var person:=AABB(Vector3(-.2,.1,-.2),Vector3(.4,1.5,.4))
		expect(trolley.grip==0 and absf(stood.y)<.06 and trolley._overlap(person,Transform3D(Basis.IDENTITY,stood),PhysicsLayers.ALL,[game.player.get_rid()] as Array[RID])==null,"let go inside the load, they stand clear of it at %s"%str(trolley.to_local(stood)))
		driver.key(KEY_S,true);await frames(40);driver.key(KEY_S,false);await frames(5)
		expect(game.player.global_position.distance_to(stood)>.5 and absf(game.player.global_position.y)<.06,"and walk away: %.2f m"%game.player.global_position.distance_to(stood))

func corners() -> void:
	var dice:=RandomNumberGenerator.new();dice.seed=25
	for place in [["the aisle's blind end",Vector3(10.2,0,-6.9),PI/2],["the corner of bench and foot",Vector3(16.9,0,2.9),0.0],["the gap by the foot cradle",Vector3(13.6,0,.7),PI]]:
		await stand(place[1],place[2])
		var end:=1 if standing([beside(1.2,trolley.DECK_Z)]).size()==1 else -1
		if not await grab(end):continue
		var wrong:="";var bumps:=0
		for burst in 45:
			for code in KEYS:driver.key(code,dice.randf()<(.7 if code==KEY_W else .35))
			for tick in 12:
				await frames(1)
				if wrong.is_empty():wrong=sound()
			if is_zero_approx(trolley.speed):bumps+=1
			if trolley.grip==0:break
		for code in KEYS:driver.key(code,false)
		await frames(20)
		expect(wrong.is_empty() and trolley.grip==end,"mashed about in %s for 9 s, it touches nothing (%d stops): %s"%[place[0],bumps,wrong])
		# Whatever it got into, some key brings it out.
		var from: Transform3D=trolley.global_transform;var best:=0.0
		for keys in [[KEY_S],[KEY_W],[KEY_S,KEY_A],[KEY_S,KEY_D],[KEY_W,KEY_A],[KEY_W,KEY_D]]:
			for code in keys:driver.key(code)
			await frames(50)
			for code in keys:driver.key(code,false)
			await frames(20)
			best=maxf(best,trolley.global_position.distance_to(from.origin))
			if best>.5:break
		expect(best>.5,"and it comes out of there: %.2f m"%best)
		await let_go()
		expect(trolley._overlap(AABB(Vector3(-.2,.1,-.2),Vector3(.4,1.5,.4)),Transform3D(Basis.IDENTITY,game.player.global_position),game.WORLD_MASK,[game.player.get_rid()] as Array[RID])==null,"the player stands free of it")

func reach() -> void:
	# In the passage between the bench rows, behind someone at the bench.
	trolley.apply({});await stand(Vector3(21.25,0,3.45),PI)
	for entry in LOAD:
		var uid: String=game.model.uids_at("bin").filter(func(held):return game.model.items[held].kind==entry[0])[0]
		expect(game.model.carry_item(uid).is_empty() and game.model.load_trolley(uid).is_empty(),"%s supplied"%entry[0])
		var room: Array=trolley.room_for(entry[0]) if entry[1]!="top" else ["top",[10,4]]
		trolley._add(uid,room[0],room[1]);trolley._reconcile()
	var bench:=Vector3(21.25,.02,2.52)
	driver.stage_pose("at the bench",bench);await frames(6)
	var feet: Vector3=game.player.global_position
	for entry in trolley.cargo:
		# The top deck hides the lower one from this near: C, as under any bench.
		if entry.at=="low":driver.tap(KEY_C);await frames(20)
		driver.look(trolley.to_global(trolley._box_of(entry).get_center()));await frames(4)
		expect(aimed("take:"+entry.uids[0]) and game.targeting.offered_key=="E","turned round at the bench, E takes the %s off the %s: %s"%[entry.kind,entry.at,game.hud.target_label.text.replace("\\n"," | ")])
		if entry.at=="low":driver.tap(KEY_C);await frames(20)
	expect(game.player.global_position.distance_to(feet)<.01,"without a step")

func press(button: Button) -> void:
	var over:=InputEventMouseMotion.new();over.position=button.get_global_rect().get_center();over.global_position=over.position
	game.get_viewport().push_input(over,true);await frames(2)
	for down in [true,false]:
		var event:=InputEventMouseButton.new();event.button_index=MOUSE_BUTTON_LEFT;event.pressed=down
		event.position=over.position;event.global_position=over.position
		game.get_viewport().push_input(event,true);await frames(2)

func menu_save() -> void:
	var file:=ProjectSettings.globalize_path("user://parts-trolley-floor-%d.json"%OS.get_process_id())
	game.save.path=file;game.save_path=file
	driver.tap(KEY_ESCAPE);await frames(6)
	var menu: RefCounted=game.hud.pause_menu
	expect(game.paused and menu.save_button.is_visible_in_tree(),"Esc opens the menu with Save")
	await press(menu.save_button)
	expect(menu.save_message=="Saved, with your position." and FileAccess.file_exists(file),"Save: "+menu.save_message)
	var before: Dictionary=trolley.capture()
	game.free();await frames(2)
	var Workshop=load("res://scripts/workshop.gd");Workshop.menu_start=""
	game=instantiate_workshop(self,{"automated_test":false,"save_path":file});await _until_started(game);await frames(12)
	Workshop.menu_start=null;game.automated_test=true;game.set_paused(false)
	game.save.path="";game.save_path="";DirAccess.remove_absolute(file)
	trolley=game.equipment.get_equipment("parts_trolley");driver=PlayerDriver.new(game);await frames(6)
	var after: Dictionary=trolley.capture()
	expect(game.restored_save and range(3).all(func(i):return absf(after.at[i]-before.at[i])<.001) and JSON.stringify(after.load)==JSON.stringify(before.load) and trolley.holders.size()==3,"launched again, it stands where it was with its load: "+str(after.at))
	var rail: Dictionary=trolley.cargo.filter(func(entry):return entry.at=="rack")[0]
	var uid: String=rail.uids[0]
	driver.look(trolley.to_global(trolley._box_of(rail).get_center()));await frames(4)
	driver.tap(KEY_E);await frames(4)
	expect(game.model.held_item()==uid,"and the player, still at the bench, takes the rail off it")
