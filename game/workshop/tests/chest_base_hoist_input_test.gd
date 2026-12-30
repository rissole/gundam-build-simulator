extends "res://tests/kit/floor_hoist_section.gd"
## What the floor hoist brings to the chest's base, by real input: a rear foot hooked on at
## the chest rack, turned by hand as it hangs, let down level with its place, rolled in from
## the side till it is home, and unhooked. Supplied: the pages before,
## and the drive from the rack to the lift (floor_hoist_rack_input_test and its section have
## the way out of the rack).
const RoundTrip=preload("res://tests/kit/save_roundtrip.gd")
## The build it brings to.
var BASE:="chest_base"
var page_title:="Rear feet"
var said: Array[String]=[]

func watch() -> void:
	if not hoist.blocked_reason.is_empty() and not said.has(hoist.blocked_reason):said.append(hoist.blocked_reason)

func run() -> void:
	if not await begin(BASE):finish(named());return
	hoist=game.equipment.get_equipment("floor_hoist")
	expect(game.model.transfer_supported_assembly(BASE,game.model.assemblies[BASE].location.trim_prefix("support:"),"chest_lift_bed").is_empty(),"the first beam lies on the lift")
	var manual: Array=game.runtime.definition(BASE).manual
	var page: int=manual.find_custom(func(row):return row.title==page_title)
	# Supply the earlier pages in one model update, including the track arms.
	var supplied: Array = []
	for before in page:supplied.append_array(manual[before].slots)
	if not supplied.is_empty():Staging.fill(game,BASE,supplied);await frames(4)
	var slots: Array=manual[page].slots
	for sid in slots:
		if not await bring(sid,sid==slots[-1]):break
	expect(game.manual_progress.status(BASE,page)=="done",page_title+" is done")
	expect(game.model.integrity_errors().is_empty(),"the model holds")
	finish(named())

func named() -> String:return "CHEST_BASE_HOIST_INPUT"

func cue() -> Dictionary:
	await frames(3)
	return {"fetch":game.manual_placement_guidance.pickup_sources(),"place":game.manual_placement_guidance.placements()}

func beside() -> Vector3:return hoist.to_global(Vector3(-.85,0,-.75))

func hook_on(feet: Vector3) -> void:
	await super(feet)
	if hoist.load_uid!=uid:return
	var lit := await cue()
	expect(hoist.seated and not hoist.home_in() and not hoist.action_error("push").is_empty(),"hooked at stock, the load still needs pumping")
	expect(not lit.place.is_empty() and not lit.place.any(func(row):return row.get("ready",false)),"at stock the destination is lit but not green: "+uid)

## The hoist stood at `at`, its front to -`back`, the part on its hook hanging `high` with its eyes, or as high as the pump goes.
func stood(at: Vector3, back: Vector3, high: float) -> void:
	hoist.height=clampf(high,hoist.data.hook[0],hoist.data.hook[1]);hoist._stand(Transform3D(Basis(Vector3.UP,atan2(back.x,back.z)),at*Vector3(1,0,1)+back*float(hoist.data.reach)))
	if not hoist.load_uid.is_empty():
		hoist.seated=false;hoist._yaw=hoist.global_rotation.y+hoist._yaw_from;hoist._bob=hoist.hook()+Vector3.DOWN*hoist._reach(hoist.load_uid);hoist._drift=Vector2.ZERO;hoist._yaw_speed=0.0
		hoist.laid[hoist.load_uid]=hoist._hang()
	hoist._swung_at=hoist.global_transform;hoist._pose();await frames(4)

## What the place says from where the player can aim at it.
func asks(sid: String, feet: Vector3) -> String:
	var point: Vector3=game.components.slot_point(BASE,sid)
	await driver.stage_aim("the place of "+sid,point,feet);await frames(3)
	return game.hud.target_label.text if game.hud.target_panel.visible and game.target.get("sid","")==sid else "nothing: "+shown()

func bring(sid: String, last: bool) -> bool:
	uid="";var lit: Dictionary=await cue()
	for found in lit.fetch:
		if found.has("hook"):uid=found.hook
	expect(lit.fetch.any(func(found):return found.has("hook")) and lit.fetch.any(func(found):return found.has("push")),"%s: its part and the hoist's bar glow: %s"%[sid,str(lit.fetch).left(200)])
	if uid.is_empty():return false
	var way: Vector3=hoist._out_of(BASE,sid);var out:=way.normalized()
	var round: Vector3=game.components.slot_point(BASE,sid)*Vector3(1,0,1)+out*.9+Vector3.UP*.05
	expect((await asks(sid,round)).contains("Hook on the rear foot"),"with nothing on the hook the place asks for it: "+shown())
	# At the rack, its hook over the eyes.
	var at: Transform3D=hoist._stands(uid)
	await stood(at.origin,Vector3.RIGHT,at.origin.y+hoist._reach(uid))
	expect(hoist._depth(hoist.global_transform)<.03 and hoist._hook_error(uid).is_empty(),"the hook is at %s: %s %s"%[uid,hoist._hook_error(uid),hoist._met])
	await hook_on(beside())
	if hoist.load_uid!=uid:return false
	# Beside its place, a hand's breadth too high and hanging as it lay in the rack.
	var home: Transform3D=hoist._home_in(BASE,sid,uid)
	await stood(home.origin+out*.6,out,home.origin.y+hoist._reach(uid)+.1)
	expect(hoist._depth(hoist.global_transform)==0.0,"the hoist has room beside the lift at %s: %s"%[hoist.global_position,hoist._met])
	lit=await cue()
	expect(lit.fetch.is_empty() and lit.place.any(func(row):return row.get("sid","")==sid) and lit.place.size()==1,"%s: only its place glows with the foot on the hook: %s"%[sid,str(lit).left(300)])
	if absf(hoist._askew(hoist._hang()))>.3:
		expect((await asks(sid,round+out.cross(Vector3.UP)*.9)).contains("Turn the rear foot"),"hanging across, the place says to turn it: "+shown())
		await aim("turn:",eyes,beside());await driver.tap(KEY_E);await ticks(240)
		expect(absf(hoist._askew(hoist._hang()))<.05,"E turns it as it goes in: %.2f"%hoist._askew(hoist._hang()))
	expect((await asks(sid,round+out.cross(Vector3.UP)*.9)).contains("Lower the rear foot"),"too high, the place says to lower it: "+shown())
	said.clear();await push(KEY_W,func():return not said.is_empty(),240)
	expect(said==["Lower the rear foot"],"rolled in too high, the hoist says the same: "+str(said))
	await push(KEY_S,func():return hoist._along(hoist._hang())>.55,240)
	await let_down(func():return hoist._hang().origin.y<home.origin.y+.03)
	said.clear();await ticks(120)
	await push(KEY_W,func():return hoist._along(hoist._hang())<.3 and hoist.lets_in(BASE,sid),300)
	expect(hoist.lets_in(BASE,sid) and (await cue()).place[0].get("ready",false),"level and in line, its place turns green: %.2f out, %s, %s"%[hoist._along(hoist._hang()),hoist._beside(hoist._hang()),said])
	if last:await saved("the foot halfway in")
	await push(KEY_W,func():return hoist.seated,300)
	expect(hoist.home_in() and said.is_empty(),"rolled on, it goes home: %s %s"%[hoist._hang().origin-home.origin,said])
	lit=await cue()
	expect(lit.fetch.size()==1 and lit.fetch[0].get("hook","")==uid,"home, the foot itself glows to be unhooked: "+str(lit.fetch).left(200))
	await let_down(func():return hoist._slack()>.05)
	await aim("unhook:",eyes,beside());await driver.tap(KEY_E);await frames(5)
	expect(hoist.load_uid.is_empty() and game.model.assemblies[BASE].slots[sid]==uid and game.model.items[uid].location=="installed","unhooked, it is fitted: "+shown())
	said.clear();await push(KEY_S,func():return hoist.hook().distance_to(home.origin)>1.2,300)
	expect(hoist.hook().distance_to(home.origin)>1.1 and said.is_empty(),"and the hoist rolls away empty: "+str(said))
	return game.model.assemblies[BASE].slots[sid]==uid

## Home in the work, its chain slackened, it is let go. What only its own screws hold stays on the hook until enough
## of them are in, by hand past the hook, and saved with none, one and two.
func released(sid: String) -> void:
	await let_down(func():return hoist._slack()>.05)
	var hold: Dictionary=game.model.slot_definition(BASE,sid).get("hold",{})
	if not hold.is_empty():await screwed(sid,hold)
	await aim("unhook:",eyes,beside());await driver.tap(KEY_E);await frames(5)
	expect(hoist.load_uid.is_empty() and game.model.assemblies[BASE].slots[sid]==uid and game.model.items[uid].location=="installed","unhooked, it is fitted: "+shown())

func screwed(sid: String, hold: Dictionary) -> void:
	expect(game.model.assemblies[BASE].slots[sid]==uid and hoist.load_uid==uid and hoist._sling.visible,"home, it is in the work and still on the hook")
	var seat: Transform3D=game.assembly_node(BASE).global_transform*game.runtime.local_slot_pose(BASE,sid,false)
	var short: Vector3=AssemblyRuntime.vec(hold.get("short",[0,0,0]))
	var drawn := func() -> float:return hoist._hold.node().global_position.distance_to(seat.origin)
	expect(absf(drawn.call()-short.length())<.001,"as far from its place as its screws draw it: %.4f"%drawn.call())
	await kept(asked_for(int(hold.count)));await saved("held with no screw in")
	var row: Dictionary=game.manual_placement_guidance.current_objective(game.manual_progress.tracked())
	expect(row.get("op","")=="fit" and row.slots.size()==int(hold.count) and row.slots.all(func(one):return one in hold.screws),"the manual asks for the screws that hold it: "+str(row).left(200))
	for n in row.slots.size():
		await screw(row.slots[n])
		if n==0:await kept(asked_for(int(hold.count)-1));await saved("held by one screw")
	await ticks(60)
	expect(drawn.call()<.001 and hoist._bob.distance_to(hoist._home_in(BASE,sid,uid).origin)<.001,"they draw it home, and the hook goes along: %.4f"%drawn.call())
	var lit: Dictionary=await cue()
	expect(lit.fetch.is_empty() and game.manual_control_guidance.asked_entries().map(func(entry):return str(entry.action))==["unhook:"+uid],"now the hook's own control glows: %s %s"%[game.manual_control_guidance.asked_entries().size(),str(lit.fetch).left(200)])
	await saved("held by its screws")

func asked_for(left: int) -> String:return "One more screw" if left==1 else ["","","Two","Three","Four"][left]+" screws first"

## Neither Unhook, bar nor pump lets it go, and each says why.
func kept(words: String) -> void:
	await aim("unhook:",eyes,beside())
	expect(shown().contains(words) and game.targeting.offered_key.is_empty(),"its hook stays on: "+shown().replace("\n"," / "))
	await driver.tap(KEY_E);await frames(4)
	expect(hoist.load_uid==uid,"E lets nothing go")
	if BASE=="chest_base":expect(game.equipment.get_equipment("chest_lift").action_error("up")==words,"nor does the lift take the chest up from under it: "+game.equipment.get_equipment("chest_lift").action_error("up"))
	for control in [["push",bar],["pump",handle]]:
		await aim(control[0],control[1],behind());expect(shown().contains(words),"nor does %s: %s"%[control[0],shown().replace("\n"," / ")])

## Out of the pocket and into its hole, past the hook that holds the part.
func screw(sid: String) -> void:
	var kind: String=game.model.slot_definition(BASE,sid).accepts
	expect((await cue()).fetch.any(func(found):return found.get("bin","")==kind),"its drawer glows: "+kind)
	expect(not game.model.transfer(kind,"bin","pocket").is_empty(),"one "+kind+" in the pocket")
	await frames(4)
	expect((await cue()).place.any(func(found):return found.get("sid","")==sid),"with it in hand the hole glows: "+sid)
	var point: Vector3=game.components.slot_point(BASE,sid);var seen:=false;var told: Array=[]
	for feet in round_about(point):
		await driver.stage_aim("at "+sid,point,feet);await frames(3)
		seen=game.target.get("type","")=="component" and game.target.get("sid","")==sid and game.automation.access_error().is_empty()
		if seen:break
		if not told.has(shown()):told.append(shown())
	expect(seen,"%s is in sight and in reach past the hook: %s"%[sid,str(told)])
	driver.click();await frames(4)
	expect(not str(game.model.assemblies[BASE].slots[sid]).is_empty(),"a click screws it in: "+game.hud.toast_label.text)

## Floor to stand on near a hole, clear of everything, the nearest first.
func round_about(point: Vector3) -> Array:
	var space: PhysicsDirectSpaceState3D=game.get_world_3d().direct_space_state;var found: Array=[]
	var body:=PhysicsShapeQueryParameters3D.new();body.shape=CapsuleShape3D.new();body.shape.radius=.3;body.shape.height=1.7;body.collision_mask=PhysicsLayers.WORLD
	for out in [.6,.8,1.0,1.25,1.5]:
		for turn in 16:
			var over: Vector3=point+Vector3.BACK.rotated(Vector3.UP,turn*TAU/16)*out
			var floor:=space.intersect_ray(PhysicsRayQueryParameters3D.create(over+Vector3.UP*.3,over+Vector3.DOWN*3.5,PhysicsLayers.WORLD))
			if floor.is_empty() or floor.normal.y<.9:continue
			var feet: Vector3=floor.position+Vector3.UP*.05;body.transform=Transform3D(Basis.IDENTITY,feet+Vector3.UP*.9)
			if space.intersect_shape(body,1).is_empty() and point.y-feet.y<2.3:found.append(feet)
	return found

func saved(what: String) -> void:
	var path:="user://chest-hoist-%d.json"%OS.get_process_id()
	var error: String=RoundTrip.Save.new(game,path).write(game.save.snapshot())
	expect(error.is_empty(),what+" saves: "+error)
	if not error.is_empty():return
	var twin: Node=await RoundTrip.boot_isolated(self,path)
	var other: Node3D=twin.equipment.get_equipment("floor_hoist")
	expect(other.load_uid==uid and other._bob.distance_to(hoist._bob)<.03,"%s, loaded, hangs where it hung: %s, %s"%[what,other._bob,hoist._bob])
	twin.get_parent().free();DirAccess.remove_absolute(path)

## The same approaches and turn beside the stairs in the input cases and
## the trip clearance sweep.
static func track_direction(at: Vector3) -> Vector3:
	return Vector3.FORWARD if at.z<10.0 else Vector3.BACK.rotated(Vector3.UP,-signf(at.x+7.4)*deg_to_rad(18))

static func post_direction(at: Vector3) -> Vector3:
	return Vector3(signf(at.x+7.4),0,0)

static func rib_direction(at: Vector3) -> Vector3:
	return Vector3.BACK if absf(at.x+7.4)<.5 else post_direction(at)

static func roll_clear(out: Vector3) -> float:
	return .45 if out.x<-.5 else 1.2
