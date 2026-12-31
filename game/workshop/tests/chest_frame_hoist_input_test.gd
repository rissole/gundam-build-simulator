extends "res://tests/chest_beam_hoist_input_test.gd"
## What the floor hoist brings to the top frame, by real input: the front lifting brackets, each in the one strap round
## its thick end. The hoist stands before the chest (behind it for the rear pair, chest_rear_hoist_input_test.gd), rolls
## straight in beside the bracket's slot and swings it out into the band. Supplied: the bands, what goes in by hand, the drives.

func named() -> String:return "CHEST_FRAME_HOIST_INPUT"
func pair() -> String:return "Front brackets"

func run() -> void:
	if not await begin("chest_frame"):finish(named());return
	hoist=game.equipment.get_equipment("floor_hoist");trolley=game.equipment.get_equipment("parts_trolley");stands=game.equipment.get_equipment("chest_stands")
	too_low="";BASE="chest_base";part="lifting bracket";first=pair()=="Front brackets"
	var manual: Array=game.runtime.definition(BASE).manual
	await banded()
	if first:expect(game.station_error("floor_track","cockpit_frame")=="Fit the front brackets","keep the approach clear")
	for title in ["Front brackets","Rear brackets"]:
		if title!=pair():
			if title=="Front brackets":await supplied(BASE,manual[manual.find_custom(func(row):return row.title==title)].slots)
			continue
		page_title=title;brought={"ch-243":2}
		var page: int=manual.find_custom(func(row):return row.title==title)
		var track: Dictionary=game.manual_progress.tracked()
		expect(track.owner==BASE and track.title==title,"the manual is at %s: %s %s"%[title,track.owner,track.title])
		var heavy: Array=manual[page].slots.filter(func(sid):return game.components.mover(BASE,sid)==hoist)
		for sid in heavy:
			if not await swung(sid,sid==heavy.back()):finish(named());return
			if title=="Front brackets":expect(not game.station_error("floor_track","cockpit_frame").is_empty(),"secure both brackets before parking")
			for screwed_in in manual[page].slots.slice(manual[page].slots.find(sid)+1,manual[page].slots.find(sid)+3):await supplied(BASE,[screwed_in])
		expect(game.manual_progress.status(BASE,page)=="done",title+" is done")
	expect(game.station_error("floor_track","cockpit_frame").is_empty(),"release the track after the front bolts")
	expect(game.model.integrity_errors().is_empty(),"the model holds")
	finish(named())

## The band floors and both bands on the ribs, pinned, the stands down again.
func banded() -> void:
	await supplied(BASE,["CH-244__001","CH-244__002"])
	for side in [["chest_band_r","D-20260__CH001"],["chest_band_l","D-20260__CH002"]]:
		expect(stages._flown_over(side[0]).is_empty(),side[0]+" is on the ribs")
		await supplied(BASE,[side[1]])
	stands.apply({"version":1,"height":0.0});await frames(6)

func front(sid: String) -> Vector3:return AssemblyRuntime.vec(game.model.slot_definition(BASE,sid).stood)
## Where the player reads the place: under it, inside the chest.
func before(sid: String) -> Vector3:
	var at: Vector3=game.components.slot_point(BASE,sid)
	return at*Vector3(1,0,1)+hoist._out_of(BASE,sid).normalized()*.9+Vector3.UP*.05

## Home in its slot it is in sight from the hoist's inner side before the chest, from its outer side behind it.
func beside() -> Vector3:
	if not hoist.home_in():return super()
	var back:=front(uid);var out: Vector3=hoist._out_of(BASE,uid).normalized()
	return game.components.slot_point(BASE,uid)*Vector3(1,0,1)+(out*1.3+back*1.2 if back.z<0 else -out*.75+back*1.65)+Vector3.UP*.05

func loaded(_sid: String) -> bool:
	# West of the hoist before the chest; behind it on the floor stands' lowered pads; for the rail beside them.
	var spot: Vector3={"Front brackets":Vector3(-10.1,0,7.7),"Rear brackets":STANDS+Vector3(-.3,0,-.2)}.get(page_title,STANDS+Vector3(3.1,0,2.0))
	var keep:=page_title;page_title="Neck pad"
	var done: bool=await super("")
	page_title=keep;await roll(spot,0)
	return done

func swung(sid: String, last: bool) -> bool:
	uid="";var lit: Dictionary=await cue()
	if trolley.pieces()==0:
		if not await loaded(sid):return false
		lit=await cue()
	for found in lit.fetch:
		if found.has("hook"):uid=found.hook
	expect(not uid.is_empty() and lit.fetch.any(func(found):return found.has("push")),"%s: its part and the hoist's bar glow: %s"%[sid,str(lit.fetch).left(200)])
	if uid.is_empty():return false
	expect((await asks(sid,before(sid))).contains("Hook on the "+part),"with nothing on the hook the place asks for it: "+shown())
	var on: Transform3D=hoist._stands(uid)
	await stood(on.origin,Vector3.LEFT if page_title=="Front brackets" else Vector3.BACK,on.origin.y+hoist._reach(uid))
	await hook_on(beside())
	if hoist.load_uid!=uid:return false
	expect(hoist._straps.visible and not hoist._sling.visible,"it hangs in one strap on the hook, without the chain")
	await pump(func():return hoist.laid[uid].origin.y>on.origin.y+.1,8)
	if first:first=false;await floored(on)
	var home: Transform3D=hoist._home_in(BASE,sid,uid);var out: Vector3=hoist._out_of(BASE,sid);var back:=front(sid)
	# Straight before its line, the bracket a slot's depth short of the band, high enough and hanging as it lay.
	await stood(home.origin+out+back*.6,back,home.origin.y+hoist._reach(uid)+.1)
	expect(hoist._depth(hoist.global_transform)==0.0,"the hoist has room outside at %s: %s"%[hoist.global_position,hoist._met])
	lit=await cue()
	expect(lit.fetch.is_empty() and lit.place.any(func(row):return row.get("sid","")==sid),"its place glows with the bracket on the hook: "+str(lit).left(300))
	for turn in 3:
		if absf(hoist._askew(hoist._hang()))<=.2:break
		expect((await asks(sid,before(sid))).contains("Turn the "+part),"hanging across, the place says to turn it: "+shown())
		driver.stage_pose("beside it",beside());await frames(3)
		expect(hoist.next_controls().any(func(entry):return entry.action=="turn:"+uid),"and the turn itself lights: "+str(hoist.next_controls().map(func(entry):return entry.action)))
		await aim("turn:",eyes,beside());await driver.tap(KEY_E);await ticks(240)
	expect(absf(hoist._askew(hoist._hang()))<.05,"turned, it hangs as it goes in: %.2f"%hoist._askew(hoist._hang()))
	said.clear()
	await push(KEY_W,func():return hoist._flat(hoist._beside(hoist._hang())).length()<.03,400)
	expect(said.is_empty(),"rolled straight in it touches nothing: "+str(said))
	# At the very top of its lift the hook has it level with its slot: it can't hang too high.
	var over: float=float(hoist.data.hook[1])-hoist._reach(uid)-home.origin.y
	expect(absf(over)<=.01,"pumped as high as it goes, it is level with its slot: %.3f over"%over)
	expect((await asks(sid,before(sid))).contains("Push the %s in"%part),"and the place says so: "+shown())
	await ticks(120)
	expect((await asks(sid,before(sid))).contains("Push the %s in"%part) and (await cue()).place.any(func(row):return row.sid==sid and row.get("ready",false)),"level and beside its slot, the place turns green: %s, %.2f out, %s"%[shown(),hoist._along(hoist._hang()),hoist._beside(hoist._hang())])
	if last:await saved("the bracket before its slot")
	var side: float=out.normalized().dot(back.cross(Vector3.UP))
	await push(KEY_D if side>0 else KEY_A,func():return hoist.seated,400)
	expect(hoist.home_in() and said.is_empty(),"swung outwards, its tongue goes home: %s %s, %.1f degrees"%[hoist._hang().origin-home.origin,said,rad_to_deg(hoist.global_rotation.y-atan2(back.x,back.z))])
	await released(sid)
	said.clear();await push(KEY_A if side>0 else KEY_D,func():return absf(wrapf(hoist.global_rotation.y-atan2(back.x,back.z),-PI,PI))<.02,300)
	await push(KEY_S,func():return hoist._flat(hoist.hook()-home.origin).length()>1.0,300)
	expect(hoist._flat(hoist.hook()-home.origin).length()>.9 and said.is_empty(),"and the hoist swings back and rolls away empty: "+str(said))
	return game.model.assemblies[BASE].slots[sid]==uid

func roomy(feet: Vector3) -> bool:
	var body:=PhysicsShapeQueryParameters3D.new();body.shape=CapsuleShape3D.new();body.shape.radius=.3;body.shape.height=1.7;body.collision_mask=PhysicsLayers.WORLD
	body.transform=Transform3D(Basis.IDENTITY,feet+Vector3.UP*.95)
	return game.get_world_3d().direct_space_state.intersect_shape(body,1).is_empty()

## Every load of the hoist goes down to the floor, so the hook always comes free; the bracket does it, and comes up again.
func floored(on: Transform3D) -> void:
	for kind in hoist._copies():
		for copy in hoist._copies()[kind]:
			var under: float=hoist._reach(copy)-hoist._box(copy).position.y
			expect(under+hoist.CLEAR/2>=float(hoist.data.hook[0]),"%s reaches the floor from the lowest hook: %.3f"%[copy,under])
	# The nearest open floor, with room for the player at the bar and at the hook.
	var open:=Vector3.INF
	for out in [1.4,1.8,2.2,2.6,3.0]:
		for turn in 16:
			var over: Vector3=on.origin*Vector3(1,0,1)+Vector3.BACK.rotated(Vector3.UP,turn*TAU/16)*out
			if open!=Vector3.INF or not hoist._flat_at(over,0.0):continue
			await stood(over,Vector3.LEFT if page_title=="Front brackets" else Vector3.BACK,.75)
			if hoist._depth(hoist.global_transform)==0.0 and [behind(),beside()].all(roomy):open=over
	expect(open!=Vector3.INF,"there is open floor near")
	await let_down(func():return hoist.seated)
	await aim("unhook:",eyes,beside());await driver.tap(KEY_E);await frames(5)
	expect(hoist.load_uid.is_empty() and game.model.items[uid].location=="floor","and is let go")
	expect((await cue()).fetch.any(func(found):return found.get("hook","")==uid),"on the floor it glows again")
	if not hoist._hook_error(uid).is_empty():await let_down(func():return hoist._hook_error(uid).is_empty(),60)
	await hook_on(beside())
	await pump(func():return hoist.laid[uid].origin.y>.6,14)
