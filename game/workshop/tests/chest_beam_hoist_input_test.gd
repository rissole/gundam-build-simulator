extends "res://tests/chest_ribs_hoist_input_test.gd"
## What the floor hoist brings to the shoulder beam on its stands, by real input: both shoulder blocks, off the parts
## trolley and pushed into the channel's ends. The neck pad: chest_beam_pad_input_test. What it brings to the beam on the
## chest: chest_beam_back_, _rails_ and _second_rail_input_test. Supplied: the crane's flights, what goes in by hand, and the drives.
const STANDS := Vector3(-7.1,0,15.4)
const JOBS: Array = [
	["chest_beam","Shoulder blocks","shoulder block",{"ch-222":2}],
	["chest_beam","Neck pad","neck pad",{"ch-224":1}],
	["chest_base","First back plate","beam back plate",{}],
	["chest_base","Second back plate","beam back plate",{}],
	["chest_base","First backpack rail","rail channel",{}],
	["chest_base","Second backpack rail","rail channel",{}]]
var stands: Node3D

func named() -> String:return "CHEST_BEAM_HOIST_INPUT"
## The pages this case brings parts to.
func pages() -> Array:return ["Shoulder blocks"]

func run() -> void:
	if not await begin("chest_beam"):finish(named());return
	hoist=game.equipment.get_equipment("floor_hoist");trolley=game.equipment.get_equipment("parts_trolley");stands=game.equipment.get_equipment("chest_stands")
	too_low="";off=.6
	stands.apply({"version":1,"height":float(stands.data.rise)})
	expect(game.model.transfer_supported_assembly("chest_beam",game.model.assemblies.chest_beam.location.trim_prefix("support:"),"chest_stands_bed").is_empty(),"the channel lies on the stands")
	await frames(6)
	for job in JOBS.filter(func(row):return row[1] in pages()):
		BASE=job[0];page_title=job[1];part=job[2];brought=job[3];first=true
		off=.95 if part=="neck pad" else .6  # it swings round behind the beam
		var manual: Array=game.runtime.definition(BASE).manual
		var page: int=manual.find_custom(func(row):return row.title==page_title)
		if BASE=="chest_base" and game.model.assemblies.chest_beam.parent.is_empty():await flown(manual)
		for before in page:await supplied(BASE,manual[before].slots)
		var track: Dictionary=game.manual_progress.tracked()
		expect(track.owner==BASE and track.title==page_title,"the manual is at %s: %s %s"%[page_title,track.owner,track.title])
		var heavy: Array=manual[page].slots.filter(func(sid):return game.components.mover(BASE,sid)==hoist)
		for sid in heavy:
			if not await bring(sid,sid==heavy.back()):finish(named());return
		await supplied(BASE,manual[page].slots)
		expect(game.manual_progress.status(BASE,page)=="done",page_title+" is done")
	expect(game.model.integrity_errors().is_empty(),"the model holds")
	finish(named())

func supplied(owner: String, slots: Array) -> void:
	var open: Array=slots.filter(func(sid):return game.model.assemblies[owner].slots[sid].is_empty())
	if not open.is_empty():Staging.fill(game,owner,open);await frames(4)

## The finished beam on the chest, as the crane leaves it; the pages between are supplied after it.
func flown(manual: Array) -> void:
	await supplied("chest_beam",game.runtime.definition("chest_beam").slots.keys())
	var top: int=manual.find_custom(func(row):return row.title=="Beam on top")
	for before in top:await supplied("chest_base",manual[before].slots)
	expect(game.model.transfer_supported_assembly("chest_beam","chest_stands_bed","crane_rigging").is_empty() and game.model.install_supported("chest_base","chest_beam","chest_beam","crane_rigging").get("ok",false),"the beam lies on the chest")
	game.runtime.mount("chest_base","chest_beam","chest_beam");game.refresh_assembly_collision("chest_base")
	stands.apply({"version":1,"height":0.0});await frames(6)

## Along its own way in, or for one let down from the side the hoist has room.
func way_in(sid: String) -> Vector3:
	var out: Vector3=hoist._out_of(BASE,sid).normalized()
	return Vector3.BACK if out.y>.5 else out
## Whether the hoist comes aslant to its way in.
func slanted(_sid: String) -> bool:return false
func before(sid: String) -> Vector3:
	var out:=way_in(sid)
	return game.components.slot_point(BASE,sid)*Vector3(1,0,1)+out*.9+out.cross(Vector3.UP)*.7+Vector3.UP*.05

func bring(sid: String, last: bool) -> bool:
	if hoist._out_of(BASE,sid).normalized().y>.5:return await super(sid,last)
	return await pushed(sid,last)

## Off the trolley, or hung on in front of its rack.
func fetch() -> void:
	if not brought.is_empty():
		if trolley.pieces()==0 and not await loaded(""):return
		await super();driver.stage_pose("aside",STANDS+Vector3(-3.4,.05,2.6));await frames(2);return
	var at: Transform3D=hoist._stands(uid);var out: Vector3=game.bins[game.model.items[uid].kind].global_basis.z*Vector3(1,0,1)
	await stood(at.origin,out.normalized(),at.origin.y+hoist._reach(uid))
	expect(hoist._depth(hoist.global_transform)<.03 and hoist._hook_error(uid).is_empty(),"the hook is over it in its rack: %s %s"%[hoist._hook_error(uid),hoist._met])
	await hook_on(beside())
	if hoist.load_uid!=uid:return
	await pump(func():return hoist.laid[uid].origin.y>at.origin.y+.46,16)
	said.clear();var stood_at: Vector3=hoist.global_position
	await push(KEY_S,func():return (hoist.global_position-stood_at).dot(out.normalized())>.5,240)
	if (hoist.global_position-stood_at).dot(out.normalized())>.4:expect(said.is_empty(),"and rolls back out with it: "+str(said));return
	# Something stands close behind it here: it turns with the part and drives out along the aisle.
	var yaw: float=hoist.global_rotation.y;said.clear()
	await push(KEY_D,func():return absf(wrapf(hoist.global_rotation.y-yaw,-PI,PI))>1.5,500)
	stood_at=hoist.global_position;await push(KEY_W,func():return hoist.global_position.distance_to(stood_at)>2.0,400)
	expect(hoist.global_position.distance_to(stood_at)>1.9 and said.is_empty(),"with little room behind it turns and drives out with it: %.2f %s"%[hoist.global_position.distance_to(stood_at),said])

## Whether a long part's turn has something to meet at its place.
func cramped() -> bool:return hoist._round()>.8

## Hung on, held level before its place, rolled in along its way, home and let go.
func pushed(sid: String, last: bool) -> bool:
	uid="";var lit: Dictionary=await cue()
	if not brought.is_empty() and trolley.pieces()==0:
		if not await loaded(sid):return false
		lit=await cue()
	for found in lit.fetch:
		if found.has("hook"):uid=found.hook
	expect(not uid.is_empty() and lit.fetch.any(func(found):return found.has("push")),"%s: its part and the hoist's bar glow: %s"%[sid,str(lit.fetch).left(200)])
	if uid.is_empty():return false
	expect((await asks(sid,before(sid))).contains("Hook on the %s"%part),"with nothing on the hook the place asks for it: "+shown())
	await fetch()
	if hoist.load_uid!=uid:return false
	first=false
	var home: Transform3D=hoist._home_in(BASE,sid,uid);var out:=way_in(sid)
	# As it hung in the rack, first too near to turn it if it is long, then with room.
	if cramped():
		await stood(home.origin+out*.7,out,home.origin.y+hoist._reach(uid)+.12)
		if absf(hoist._askew(hoist._hang()))>.3:
			expect((await asks(sid,before(sid))).contains("No room to turn"),"across and too near, the place says so: "+shown())
			await aim("turn:",eyes,beside());var was: float=hoist._yaw_from;await driver.tap(KEY_E);await frames(5)
			expect(hoist._yaw_from==was and told("No room to turn"),"nor does E turn it there: "+shown())
	await stood(home.origin+out*maxf(.7,hoist._round()+.35),out,home.origin.y+hoist._reach(uid)+.12)
	expect(hoist._depth(hoist.global_transform)==0.0,"the hoist has room before it at %s: %s"%[hoist.global_position,hoist._met])
	lit=await cue()
	expect(lit.fetch.is_empty() and lit.place.any(func(row):return row.get("sid","")==sid),"its place glows with the part on the hook: "+str(lit).left(300))
	for turn in 3:
		if absf(hoist._askew(hoist._hang()))<=.2:break
		expect((await asks(sid,before(sid))).contains("Turn the %s"%part),"hanging across, the place says to turn it: "+shown())
		await aim("turn:",eyes,beside());await driver.tap(KEY_E);await ticks(240)
	expect(absf(hoist._askew(hoist._hang()))<.05,"turned, it hangs as it goes in: %.2f"%hoist._askew(hoist._hang()))
	var away := func() -> float:return hoist._flat(hoist._hang().origin-home.origin).length()
	if away.call()>hoist.AT_WORK:
		expect((await asks(sid,before(sid))).contains("Bring the %s closer"%part),"turned with room round it, the place wants it closer: "+shown())
		await push(KEY_W,func():return away.call()<.7,300)
	expect((await asks(sid,before(sid))).contains("Lower the %s"%part),"too high, the place says to lower it: "+shown())
	await let_down(func():return hoist._hang().origin.y<home.origin.y+.03)
	said.clear();await ticks(120)
	# Coming aslant it is on its line only for the last 10 cm: there in short pushes, so that it doesn't roll on.
	if slanted(sid):
		await push(KEY_W,func():return hoist._along(hoist._hang())<.3,300)
		for n in 40:
			if hoist.lets_in(BASE,sid):break
			await push(KEY_W,func():return hoist.lets_in(BASE,sid),12)
	else:await push(KEY_W,func():return hoist._along(hoist._hang())<.2 and hoist.lets_in(BASE,sid),300)
	expect(hoist.lets_in(BASE,sid) and (await cue()).place.any(func(row):return row.sid==sid and row.get("ready",false)),"level and in line, its place turns green: %.2f out, %s, %s"%[hoist._along(hoist._hang()),hoist._beside(hoist._hang()),said])
	if last:await saved("it halfway in")
	await push(KEY_W,func():return hoist.seated,300)
	expect(hoist.home_in() and said.is_empty(),"rolled on, it goes home: %s %s"%[hoist._hang().origin-home.origin,said])
	await released(sid)
	# West of the stands the stairs of the walkway are near: it rolls back so far and turns there.
	var clear: float=.45 if out.x<-.5 else 1.2
	said.clear();await push(KEY_S,func():return hoist._flat(hoist.hook()-home.origin).length()>clear,300)
	expect(hoist._flat(hoist.hook()-home.origin).length()>clear-.1 and said.is_empty(),"and the hoist rolls away empty: "+str(said))
	return game.model.assemblies[BASE].slots[sid]==uid

## Behind the stands, or east of there where the hoist itself has to stand behind them.
func parking() -> Vector3:return STANDS+Vector3(0 if page_title=="Shoulder blocks" else 3.1,0,2.0)

func loaded(sid: String) -> bool:
	# The hoist takes it off its rack itself.
	if brought.is_empty():return true
	for kind in brought:
		var bin: Node3D=game.bins[kind];var out: Vector3=bin.global_basis.z*Vector3(1,0,1);var lit: Dictionary=await cue()
		expect(lit.fetch.any(func(row):return row.get("bin","")==kind),kind+" glows on its shelf: "+str(lit.fetch).left(300))
		# Beside the shelf, where the aisle has the room.
		var yaw:=atan2(-out.z,out.x)+PI/2;var own: Array[RID]=trolley._ignored()+([game.player.get_rid()] as Array[RID])
		var spots: Array=[1.1,-1.1].map(func(side):return (bin.global_position+bin.global_basis.x*side)*Vector3(1,0,1)+out)
		await roll(spots[0] if trolley._depth(Transform3D(Basis(Vector3.UP,yaw),spots[0]),own)<=.005 else spots[1],yaw)
		for n in brought[kind]:
			await aim("load:"+kind,func():return game.targeting._bin_point(bin),bin.global_position*Vector3(1,0,1)+out*1.75+Vector3.UP*.05)
			await driver.tap(KEY_E);await frames(100)
			expect(trolley.kinds().get(kind,0)==n+1,"%d of %s on the deck: %s"%[n+1,kind,game.hud.toast_label.text])
	if not sid.is_empty():expect((await asks(sid,before(sid))).contains("Bring the parts trolley"),"far off, the place asks for the trolley: "+shown())
	await roll(parking(),0)
	return trolley.pieces()>0
