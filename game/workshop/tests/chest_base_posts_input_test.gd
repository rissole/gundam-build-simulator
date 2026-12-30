extends "res://tests/chest_base_hoist_input_test.gd"
## The base's leg posts by real input: hung on the hoist's lift pin where they stand in aisle 6, the
## first one driven out into the aisle, lowered over the blade of its shoe, let go.
## Supplied: the pages before and the drive from the aisle to the lift.
var first:=true
var part:="leg post"
var off:=.6
## How far over its place it hangs there, and the middle of what the player walks round.
var held_over:=.1
var about:=Vector3(-7.4,0,10.4)
## What the hoist says when it rolls in as it first hangs there, "" where that depends on the way in.
var too_low:="Raise the %s"

func run() -> void:
	if page_title=="Rear feet":page_title="Leg posts"
	await super()

func named() -> String:return "CHEST_BASE_POSTS_INPUT"

func bring(sid: String, last: bool) -> bool:
	# The two between go in as these do.
	if not first and not last:Staging.fill(game,BASE,[sid]);await frames(6);return true
	uid="";var lit: Dictionary=await cue()
	for found in lit.fetch:
		if found.has("hook"):uid=found.hook
	expect(lit.fetch.any(func(found):return found.has("hook")) and lit.fetch.any(func(found):return found.has("push")),"%s: its part and the hoist's bar glow: %s"%[sid,str(lit.fetch).left(200)])
	if uid.is_empty():return false
	var out:=way_in(sid);var round:=before(sid)
	expect((await asks(sid,round)).contains("Hook on the %s"%part),"with nothing on the hook the place asks for it: "+shown())
	await fetch()
	if hoist.load_uid!=uid:return false
	first=false
	var home: Transform3D=hoist._home_in(BASE,sid,uid)
	# In front of its place and too low; then over it.
	await stood(home.origin+out*off,out,home.origin.y+hoist._reach(uid)+held_over)
	expect(hoist._depth(hoist.global_transform)==0.0,"the hoist has room beside the lift at %s: %s"%[hoist.global_position,hoist._met])
	lit=await cue()
	expect(lit.fetch.is_empty() and lit.place.any(func(row):return row.get("sid","")==sid),"%s: its place glows with the post on the hook: %s"%[sid,str(lit).left(300)])
	for turn in 3:
		if absf(hoist._askew(hoist._hang()))<=.3:break
		# What hangs before its place offers the turn itself.
		expect((await asks(sid,round)).contains("Turn the %s"%part) or str(game.target.get("action","")).begins_with("turn:"),"hanging across, the place says to turn it: "+shown())
		await aim("turn:",eyes,beside());await driver.tap(KEY_E);await ticks(240)
	expect(absf(hoist._askew(hoist._hang()))<.05,"turned, it hangs as it goes in: %.2f"%hoist._askew(hoist._hang()))
	if not too_low.is_empty():
		said.clear();await push(KEY_W,func():return not said.is_empty(),240)
		expect(said==[too_low%part],"rolled in too low, the hoist says so: "+str(said))
		expect((await asks(sid,round)).contains(too_low%part),"and so does the place: "+shown())
	await push(KEY_S,func():return hoist._flat(hoist._beside(hoist._hang())).length()>.55,240)
	# Stood as high as the pump goes, there is nothing to pump.
	if hoist.height<float(hoist.data.hook[1])-.01:await pump(func():return hoist._along(hoist._hang())>.30,12)
	said.clear();await ticks(120)
	await push(KEY_W,func():return hoist.lets_in(BASE,sid),300)
	expect(hoist.lets_in(BASE,sid) and (await cue()).place.any(func(row):return row.sid==sid and row.get("ready",false)),"over its blade, its place turns green: %.2f up, %s, %s"%[hoist._along(hoist._hang()),hoist._beside(hoist._hang()),said])
	expect((await asks(sid,round)).contains("Lower the %s"%part),"and says to lower it: "+shown())
	await stood_behind();expect(asked()==["lower"],"behind the hoist its knob glows: "+str(asked()))
	await driver.stage_aim("across the work from it",about+Vector3.UP*.5,about*2-round+Vector3.UP*round.y*2);await frames(3)
	var arrow: Variant=game.manual_cue_marker.pointed
	expect(arrow is Vector3 and arrow.distance_to(game.components.slot_point(BASE,sid))<.8,"from the far side too the arrow is on that place, not on a nearer one: "+str(arrow))
	if last:await saved("the post over its blade")
	await let_down(func():return hoist.seated,1200)
	expect(hoist.home_in() and said.is_empty(),"let down, it goes home: %s %s"%[hoist._hang().origin-home.origin,said])
	lit=await cue()
	# What its screws hold goes on with those (released()).
	if not game.model.slot_definition(BASE,sid).has("hold"):expect(lit.fetch.size()==1 and lit.fetch[0].get("hook","")==uid,"home, the post itself glows to be unhooked: "+str(lit.fetch).left(200))
	await released(sid)
	said.clear();await push(KEY_S,func():return hoist._flat(hoist.hook()-home.origin).length()>1.2,300)
	expect(hoist._flat(hoist.hook()-home.origin).length()>1.1 and said.is_empty(),"and the hoist rolls away empty: "+str(said))
	return game.model.assemblies[BASE].slots[sid]==uid

## What the manual lights on the machines, and where that shows.
func asked() -> Array:return game.manual_control_guidance.asked_entries().map(func(entry):return str(entry.action).get_slice(":",0))
func stood_behind() -> void:driver.stage_pose("behind the hoist",hoist.to_global(Vector3(.6,.05,1.0)));await frames(4)

## The side the hoist comes from, and where the player stands to look at the place.
func way_in(sid: String) -> Vector3:return Vector3(signf(game.components.slot_point(BASE,sid).x+7.4),0,0)
func before(sid: String) -> Vector3:
	var at: Vector3=game.components.slot_point(BASE,sid)
	return at*Vector3(1,0,1)+way_in(sid)*.5+Vector3(0,.05,signf(at.z-10.4)*.95)

## Hung on the hoist where it waits.
func fetch() -> void:
	var at: Transform3D=hoist._stands(uid);var front: Vector3=game.bins["ch-111"].global_basis.z
	await stood(at.origin,front,at.origin.y+hoist._reach(uid))
	expect(hoist._depth(hoist.global_transform)<.03 and hoist._hook_error(uid).is_empty(),"the hook is over the post on its shelf: %s %s"%[hoist._hook_error(uid),hoist._met])
	expect(hoist._pin.visible and not hoist._eyes[0].visible,"the lift pin shows in its cross hole, no eyes")
	await hook_on(beside())
	if hoist.load_uid!=uid:return
	if first:await out_of_aisle(front)

## Pumped off its shelf, rolled back out of the bay and turned to face the way out of the aisle.
func out_of_aisle(front: Vector3) -> void:
	var shelf: float=hoist.laid[uid].origin.y
	await pump(func():return hoist.laid[uid].origin.y>shelf+.08,6)
	said.clear();var stood_at: Vector3=hoist.global_position
	await push(KEY_S,func():return (hoist.global_position-stood_at).dot(front)>.42,240)
	expect((hoist.global_position-stood_at).dot(front)>.35 and said.is_empty(),"it rolls back out of the bay: %.2f %s"%[(hoist.global_position-stood_at).dot(front),said])
	await push(KEY_D,func():return absf(wrapf(hoist.global_rotation.y-PI,-PI,PI))<.03,600)
	expect(absf(wrapf(hoist.global_rotation.y-PI,-PI,PI))<.1 and said.is_empty(),"and turns to face the way out: %.0f degrees %s"%[rad_to_deg(hoist.global_rotation.y),said])
	await push(KEY_W,func():return hoist.global_position.z>-8.0,600)
	expect(hoist.global_position.z>-8.2 and said.is_empty(),"and drives out of the aisle with the post: %s %s"%[hoist.global_position,said])
