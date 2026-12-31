extends "res://tests/kit/crane_ride_check.gd"
## "Attach the backpack struts" finished by a player on the rear ropes, which no
## floor reaches (tests/geometry_review_known.json lists the page's parts and
## controls for that reason): clipped in at the upper walkway, lowered, each
## strut run out, pinned and locked by real aim, clicks and keys, and climbed
## back up between them. Supplied: the crane's delivery up to its landing and the hinge pins.
const OWNER="chest_base"
const TITLE="Attach the backpack struts"
## Each strut's outer rear rope.
const ROPES=["rear_11.0","rear_15.0"]
var rope: Node
var pack: Node
var page: Dictionary

func run() -> void:
	if await start("backpack") and await supplied():await struts()
	finish_as("BACKPACK_STRUTS_INPUT")

## The open backpack landed, its crane gone and its two hinges pinned, as the page before leaves it.
func supplied() -> bool:
	hang()
	page=game.model.definitions.assemblies[OWNER].manual.filter(func(each):return each.title==TITLE)[0]
	var error:=await landed()
	stages._fill(OWNER,pack.spec.hinge_slots)
	expect(error.is_empty() and pack.active and row()=="extend_struts","supplied: the open backpack hinged on the chest; the page asks for its struts: "+error+row())
	return error.is_empty()

func hang() -> void:
	bind();driver=PlayerDriver.new(game);rope=game.equipment.get_equipment("rope_access");pack=game.equipment.get_equipment("backpack_hinge")

## The crane's delivery up to its landing, and its rider gone up again.
func landed() -> String:
	var error: String=stages.command(game.equipment.get_equipment("module_supports"),"template:backpack")
	if error.is_empty():error=stages._transfer("backpack_store")
	if error.is_empty():error=stages._park()
	if error.is_empty():error=stages._transfer("backpack")
	return error if not error.is_empty() else await rider_away()

## The rider lets go of what has landed, and Space takes the empty hook up: the work holds itself.
func rider_away() -> String:
	stages.supply_rig(crane,false)
	await board()
	var deck: float=ride._deck_world().y
	await hold_key(KEY_SPACE,func():return ride.phase=="fly" and ride._deck_world().y>deck+4.0,900)
	ride.controls_ui.shut()
	return "" if ride.phase=="fly" else "the empty hook stays: "+ride.blocked_reason

## The row the page asks for now.
func row() -> String:
	var now: int=preload("res://scripts/manual_objectives.gd").evaluate(game,OWNER,page).current
	return "done" if now<0 else str(page.objectives[now].get("command",page.objectives[now].op))

func struts() -> void:
	for kind in page.slots.map(func(sid):return game.model.slot_definition(OWNER,sid).accepts):
		if game.model.pocket_for(kind)<0:game.model.stock_pocket(kind)
	await frames(2)
	for n in 2:
		if not await clip_in(ROPES[n]) or not await operate("strut:%d"%n,func():return pack.struts[n]==1.0):return
		for part in ["pin","keeper"]:
			if not await fit("backpack/strut_%s_%d"%[part,n+1]):return
		# The second strut's lock needs both pinned; the first's waits for another trip.
		if n==1 and not await operate("lock:1",func():return pack.locks[1]):return
		if not await climb_out():return
	expect(row()=="lock_struts","one lock is left: "+row())
	if await clip_in(ROPES[0]) and await operate("lock:0",func():return pack.locks[0]) and await climb_out():
		expect(pack.retained() and row()=="done","both struts hold the backpack open and the page is done: "+row())

## Beside the rope's gate, E on its clip and out over the edge.
func clip_in(id: String) -> bool:
	var gate: Vector3=rope.gate_point(id);var deck: float=rope.deck_height(id);var back: Vector3=rope.deck_direction(id)
	driver.stage_pose("behind the rope's gate",Vector3(gate.x,deck+.02,gate.z)+back*.9);await frames(6)
	driver.look(rope.fixtures[id].clip.global_position);await frames(3)
	driver.tap(KEY_E);await frames(3)
	expect(rope.attachment==id,"E clips in to "+id+": "+str(game.hud.target_label.text))
	if rope.attachment!=id:return false
	driver.look_angles(atan2(back.x,back.z));driver.key(KEY_W);await until(func():return rope.horizontal(game.player.global_position-rope.anchor(id)).length()<=.05,200);driver.key(KEY_W,false)
	var out: float=rope.horizontal(game.player.global_position-rope.anchor(id)).length()
	expect(out<=rope.SLACK+.02,"and W walks out under the davit: %.2f m from it, %s"%[out,str(game.player.global_position)])
	return true

func climb_out() -> bool:
	var deck: float=rope.deck_height(rope.attachment)
	driver.key(KEY_SPACE);await until(func():return game.player.global_position.y>=deck,600);driver.key(KEY_SPACE,false)
	var gate: Vector3=rope.gate_point(rope.attachment);var back: Vector3=rope.deck_direction(rope.attachment)
	driver.look_angles(atan2(-back.x,-back.z));driver.key(KEY_W);await until(func():return (game.player.global_position-gate).dot(back)>.5,200);driver.key(KEY_W,false);await frames(10)
	var on: String=rope.attachment
	driver.tap(KEY_Q);await frames(3)
	expect(not rope.attached() and game.player.is_on_floor() and absf(game.player.global_position.y-deck)<.1,"Space climbs %s, W steps through the gate and Q unclips: %s"%[on,str(game.player.global_position)])
	return not rope.attached()

## Frames on the way somewhere: nothing is aimed at, so the aim and the manual's cues rest.
func until(done: Callable, limit: int) -> void:
	game.set_process(false)
	for tick in limit:
		if done.call():break
		await frames(1)
	game.set_process(true)
func rest(ticks: int) -> void:await until(func():return false,ticks)

## Up or down the rope with Space or C until the eye is `above` over `point`.
func hang_at(point: Vector3, above: float) -> void:
	var goal: float=point.y+above
	var way: Key=KEY_C if game.camera.global_position.y>goal else KEY_SPACE
	driver.key(way);await until(func():return (way==KEY_C)==(game.camera.global_position.y<=goal),600)
	driver.key(way,false);await rest(10)

## Aims at `point` from heights on the rope, hanging straight and then swung with W against
## what is in front, until `aimed`; empty, or what stood in the way. W stays held.
func aim(point: Vector3, aimed: Callable) -> String:
	var said:={}
	for above in [.3,1.5,1.7,1.3,-.3]:
		await hang_at(point,above)
		for swung in 2:
			if swung==1:driver.look(point);driver.key(KEY_W);await rest(150)
			driver.look(point);await frames(3)
			if aimed.call():
				var why: String=game.automation.access_error()
				if why.is_empty():return ""
				said[why]=true
			else:said["aim: "+str(game.target.get("sid",game.target.get("action","nothing")))]=true
		driver.key(KEY_W,false)
		await rest(60)
	return "from %s: %s"%[str(game.player.global_position),str(said.keys())]

func operate(action: String, reached: Callable) -> bool:
	var point: Vector3=pack.controls().filter(func(entry):return entry.action==action)[0].point
	var missed: String=await aim(point,func():return game.target.get("controller")==pack and game.target.get("action","")==action)
	expect(missed.is_empty(),"%s is in reach and sight on the rope: %s"%[action,missed])
	if not missed.is_empty():return false
	driver.key(KEY_E);await frames(2);driver.key(KEY_E,false);driver.key(KEY_W,false)
	await until(reached,600)
	expect(reached.call(),"E works "+action+": "+pack.blocked_reason)
	return reached.call()

func fit(sid: String) -> bool:
	driver.select_kind(game.model.slot_definition(OWNER,sid).accepts);await frames(2)
	var missed: String=await aim(game.components.slot_point(OWNER,sid),func():return game.target.get("sid","")==sid)
	expect(missed.is_empty(),"%s is in reach and sight on the rope: %s"%[sid,missed])
	if not missed.is_empty():return false
	driver.click();await frames(4);driver.key(KEY_W,false)
	var on: bool=not str(game.model.assemblies[OWNER].slots[sid]).is_empty()
	expect(on,"a click fits "+sid+": "+str(game.hud.target_label.text))
	return on
