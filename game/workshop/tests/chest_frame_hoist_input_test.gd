extends "res://tests/chest_beam_hoist_input_test.gd"
## What the floor hoist brings to the top frame, by real input: the four lifting brackets, each in the one strap round
## its thick end. The hoist stands before the chest for the front pair and behind it for the rear pair, rolls straight in
## beside the bracket's slot and swings it out into the band. Supplied: the bands, what goes in by hand, and the drives.

func named() -> String:return "CHEST_FRAME_HOIST_INPUT"

func run() -> void:
	if not await begin("chest_frame"):finish(named());return
	hoist=game.equipment.get_equipment("floor_hoist");trolley=game.equipment.get_equipment("parts_trolley");stands=game.equipment.get_equipment("chest_stands")
	too_low="";BASE="chest_base";part="lifting bracket";first=true
	var manual: Array=game.runtime.definition(BASE).manual
	await banded()
	# `-- --rear` starts with the rear pair, for one short run.
	for title in ["Front brackets","Rear brackets"]:
		if title=="Front brackets" and "--rear" in OS.get_cmdline_user_args():await supplied(BASE,manual[manual.find_custom(func(row):return row.title==title)].slots);continue
		page_title=title;brought={"ch-243":2}
		var page: int=manual.find_custom(func(row):return row.title==title)
		var track: Dictionary=game.manual_progress.tracked()
		expect(track.owner==BASE and track.title==title,"the manual is at %s: %s %s"%[title,track.owner,track.title])
		var heavy: Array=manual[page].slots.filter(func(sid):return game.components.mover(BASE,sid)==hoist)
		for sid in heavy:
			if not await swung(sid,sid==heavy.back()):finish(named());return
			for screwed_in in manual[page].slots.slice(manual[page].slots.find(sid)+1,manual[page].slots.find(sid)+3):await supplied(BASE,[screwed_in])
		expect(game.manual_progress.status(BASE,page)=="done",title+" is done")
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
	var home: Transform3D=hoist._home_in(BASE,sid,uid);var out: Vector3=hoist._out_of(BASE,sid);var back:=front(sid)
	# Straight before its line, the bracket a slot's depth short of the band, high enough and hanging as it lay.
	await stood(home.origin+out+back*.6,back,home.origin.y+hoist._reach(uid)+.1)
	expect(hoist._depth(hoist.global_transform)==0.0,"the hoist has room outside at %s: %s"%[hoist.global_position,hoist._met])
	lit=await cue()
	expect(lit.fetch.is_empty() and lit.place.any(func(row):return row.get("sid","")==sid),"its place glows with the bracket on the hook: "+str(lit).left(300))
	for turn in 3:
		if absf(hoist._askew(hoist._hang()))<=.2:break
		expect((await asks(sid,before(sid))).contains("Turn the "+part),"hanging across, the place says to turn it: "+shown())
		await aim("turn:",eyes,beside());await driver.tap(KEY_E);await ticks(240)
	expect(absf(hoist._askew(hoist._hang()))<.05,"turned, it hangs as it goes in: %.2f"%hoist._askew(hoist._hang()))
	said.clear()
	await push(KEY_W,func():return hoist._flat(hoist._beside(hoist._hang())).length()<.03,400)
	expect(said.is_empty(),"rolled straight in it touches nothing: "+str(said))
	expect((await asks(sid,before(sid))).contains("Lower the "+part),"too high, the place says to lower it: "+shown())
	await let_down(func():return hoist._hang().origin.y<home.origin.y+.03)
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
