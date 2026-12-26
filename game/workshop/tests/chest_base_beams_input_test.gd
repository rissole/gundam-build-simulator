extends "res://tests/chest_base_posts_input_test.gd"
## The base's track beams by real input: slid from their shelf onto the parts trolley, hooked off its
## deck by the floor hoist beside the lift, lowered onto the arms, let go; Z hooks the last one on again.
## Supplied: the pages before, and the drives.
const AT_LIFT:=Vector3(-10.3,0,9.4)
var trolley: Node3D

func run() -> void:
	page_title="Track beams";part="track beam";off=1.0;too_low=""
	await super()

func named() -> String:return "CHEST_BASE_BEAMS_INPUT"

func bring(sid: String, last: bool) -> bool:
	if first:
		trolley=game.equipment.get_equipment("parts_trolley")
		if not await loaded(sid):return false
	return await super(sid,last)

## From the front the two in front, from the rear the two behind: between the arms there is no way in.
## Behind, the hoist's mast passes inside the rear foot, so it comes in from the middle, at an angle.
func way_in(sid: String) -> Vector3:
	var at: Vector3=game.components.slot_point(BASE,sid)
	return Vector3.FORWARD if at.z<10.0 else Vector3.BACK.rotated(Vector3.UP,-signf(at.x+7.4)*deg_to_rad(18))
func before(sid: String) -> Vector3:return Vector3(-7.4,.05,10.4+signf(way_in(sid).z)*1.6)

## All four on the trolley, two of each hand, and the trolley at the lift.
func loaded(sid: String) -> bool:
	for kind in ["ch-120-r","ch-120-l"]:
		var bin: Node3D=game.bins[kind];var out: Vector3=bin.global_basis.z*Vector3(1,0,1)
		var lit: Dictionary=await cue()
		expect(lit.fetch.any(func(row):return row.get("bin","")==kind),kind+" glows on its shelf: "+str(lit.fetch).left(300))
		expect(not lit.fetch.any(func(row):return row.has("hook")),"and asks for no hook there")
		if kind=="ch-120-r":expect((await asks(sid,before(sid))).contains("Load the track beam on the parts trolley."),"the place says so: "+shown())
		# Beside the bay, so the shelf stays in view past it.
		await roll((bin.global_position+bin.global_basis.x*1.1)*Vector3(1,0,1)+out,atan2(-out.z,out.x)+PI/2)
		for n in 2:
			await aim("load:"+kind,func():return game.targeting._bin_point(bin),bin.global_position*Vector3(1,0,1)+out*1.75+Vector3.UP*.05)
			await driver.tap(KEY_E);await frames(100)
			expect(trolley.kinds().get(kind,0)==n+1,"%d of %s on the deck: %s"%[n+1,kind,game.hud.toast_label.text])
	expect(trolley.pieces()==4,"all four lie on the trolley")
	expect((await asks(sid,before(sid))).contains("Roll the parts trolley up to the chest base."),"far off, the place asks for the trolley: "+shown())
	await roll(AT_LIFT,PI/2)
	return trolley.pieces()==4

func roll(at: Vector3, yaw: float) -> void:
	var pose:=Transform3D(Basis(Vector3.UP,yaw),at);var own: Array[RID]=trolley._ignored()+([game.player.get_rid()] as Array[RID])
	expect(trolley._depth(pose,own)<=.005,"the trolley has room at %s: %s"%[at,trolley._depth(pose,own)])
	trolley._stand(pose);await frames(4)

func fetch() -> void:
	var at: Transform3D=hoist._stands(uid)
	expect(trolley.holders.has(uid),"it hangs off the trolley: "+uid)
	await stood(at.origin,Vector3.LEFT,at.origin.y+hoist._reach(uid))
	expect(hoist._depth(hoist.global_transform)<.03 and hoist._hook_error(uid).is_empty(),"the hook is over the beam on the deck: %s %s"%[hoist._hook_error(uid),hoist._met])
	await hook_on(beside())
	if hoist.load_uid!=uid:return
	expect(trolley.pieces()==trolley.holders.size() and not trolley.holders.has(uid),"on the hook it is the hoist's")
	if first:
		var told: String=trolley.action_error("push")
		expect(told=="Pump the track beam off the parts trolley, or unhook it.","hooked on its deck, the trolley stays: "+told)
		await aim("unhook:",eyes,beside());await driver.tap(KEY_E);await frames(5)
		expect(trolley.holders.has(uid) and hoist.load_uid.is_empty(),"unhooked there, it is the trolley's again")
		await hook_on(beside())
	await pump(func():return hoist.laid[uid].origin.y>at.origin.y+.12,8)
	expect(not hoist.seated and trolley.action_error("push").is_empty(),"pumped up, it hangs free: "+trolley.action_error("push"))
