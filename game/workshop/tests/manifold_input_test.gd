extends "res://tests/service_block_input_test.gd"
## The second pair of rides up to HIGH on the live game, by real input, the leg rear up and the outer
## knee cylinder in: the feed manifold and the outer hoses on the outer side's walkway, the manifold
## onto the cradle's knee end and the hoses to the knee manifold, their nuts wound on by hand; the inner lower knee bracket on the inner side's, then the feed manifold's other two bolts. Every bolt
## in plain sight past the manifold's own body. A save up there, half bolted, and what is said front up.
## (The first pair, with the knee manifold: rear_up_ride_test.)

func run() -> void:
	await manifolds()
	preload("res://scripts/workshop_save.gd").delete(PATH)
	finish_as("MANIFOLD_INPUT")

func manifolds() -> void:
	if not await start("left_leg_build"):return
	bind();driver=PlayerDriver.new(game);pace=4
	if not dock(carrier) or not await supplied(["shin","fork","spar"]):return
	expect(asks("feed_manifold")=="headstock:grip" and not game.equipment.slot_state_error(LEG,"feed_manifold").is_empty(),"front up, its page starts at the leg rig and the manifold doesn't go on: "+game.equipment.slot_state_error(LEG,"feed_manifold"))
	stages._fill(LEG,stages._slots(LEG,SERVICES))
	var error: String=stages._transfer(CRADLE)
	stages._fill(LEG,game.model.definitions.assemblies[LEG].slots.keys().filter(func(sid):return sid.begins_with(CRADLE+"/") or sid.contains("upper_bracket") or sid.begins_with("outer_lower_bracket") or sid.begins_with("knee_manifold")))
	if error.is_empty():error=stages._bench_build("knee_1","the knee cylinder")
	if error.is_empty():error=stages._mount_cylinder("knee_1",LEG,"outer_cylinder")
	stages._fill(LEG,stages._slots(LEG,["outer_cylinder"]).slice(1))
	if error.is_empty():error=stages._park()
	for side in ["gallery_l","gallery_r"]:
		if error.is_empty():error=stages.gallery_to(rail,side,1)
	expect(error.is_empty() and rail.roll_deg==180 and filled("service_loop") and filled("outer_cylinder/upper_bolt"),"supplied: the leg rear up with its cradle, knee manifold and outer knee cylinder, the service loop on: "+error)
	if not error.is_empty():return

	if not await pocketed("lg-502-a") or not await ridden("feed_manifold","lg-505","r"):return
	# The hoses before the manifold's bolts, picked in the bar: their place glows too, and the bolts still show past them.
	driver.select_kind("lg-502-a");await frames(4)
	var lit: Array=game.manual_placement_guidance.placements().map(func(goal):return goal.get("sid",""))
	expect(lit==["outer_hoses"],"the manifold on and the hoses picked, their place glows: %s"%[lit])
	if not await seated("outer_hoses") or not await bolted("feed_manifold",[1,2],"w-12","h-12040"):return
	expect(asks("feed_manifold")=="outer_nuts","the hoses on, the page asks for their nuts: "+asks("feed_manifold"))
	if not await worked("outer_nut_1") or not await worked("outer_nut_2") or not await down("feed_manifold","r"):return
	expect(asks("feed_manifold")=="done" and asks("outer_lower_bracket")=="done","its page is done, and the first ride's stays so: "+asks("outer_lower_bracket"))

	if not await ridden("inner_lower_bracket","lg-346-b","l") or not await bracket_bolts("inner_lower_bracket"):return
	if not await bolted("feed_manifold",[3],"w-12","h-12040"):return
	await saved([2,1],func(loaded):return not str(loaded.model.assemblies[LEG].slots["feed_manifold/bolt_3"]).is_empty() and str(loaded.model.assemblies[LEG].slots["feed_manifold/washer_4"]).is_empty() and absf(loaded.player.global_position.y-3.2)<.1,"half bolted, the player up on the walkway")
	if not await bolted("feed_manifold",[4],"w-12","h-12040"):return
	expect(rail.kit_error("roll",-1)=="Lower the walkways from HIGH first.","up there the walkway holds the roll: "+rail.kit_error("roll",-1))
	if not await down("inner_lower_bracket","l"):return
	expect(asks("inner_lower_bracket")=="done" and asks("knee_manifold")=="done" and rail.kit_error("roll",-1).is_empty(),"all four pages stay done and the leg may turn: %s %s"%[asks("inner_lower_bracket"),asks("knee_manifold")])
	error=stages.turn_front_up(rail)
	expect(error.is_empty() and asks("feed_manifold")=="done" and filled("feed_manifold/bolt_4"),"the manifold stays fastened after turning front up")

func couplings() -> Node:return game.equipment.get_equipment("line_couplings")

## A pocket part from its drawer.
func pocketed(kind: String, count: int = 1) -> bool:
	var bin: Node3D=game.bins[kind];var point: Vector3=game.storage.aim_point(bin)
	driver.stage_pose(kind,Vector3(point.x,.01,point.z)+bin.global_basis.z*1.25);await frames(2)
	driver.look(point);await frames(3)
	driver.tap(KEY_E);await frames(4)
	expect(game.model.count_at(kind,"pocket")==count,"E takes %s from its drawer into the pocket: %s"%[kind,game.hud.target_label.text])
	return game.model.count_at(kind,"pocket")==count

## An end of a pipe, hose or lead joined by hand (or taken off again), from the nearest places on
## this floor that really see it. A nut: half a turn, looked at, then the rest.
func worked(id: String, on: bool = true, finish: bool = true) -> bool:
	var lines:=couplings();var spec: Dictionary=lines.specs[id];var here: Vector3=game.player.global_position
	var at: Vector3=lines.point(id);var nut: bool=spec.kind=="nut"
	var within:=places_near(at).filter(func(feet):return here.y<1.0 or (feet.x<rail.index_x)==(here.x<rail.index_x))
	# In plain sight past everything drawn, and by the game's own aim too.
	var legs: Array=control(lines,id).allowed
	var seen: Array=within.filter(func(feet):return shows(feet,at));var stands: Array=seen.filter(func(feet):return game.targeting.can_see(at,legs,false,.065,feet+Vector3.UP*STAND))
	print("COUPLING_SIGHT %s %s %d of %d places, %d by the game's aim"%[id,"to join" if on else "to take off",seen.size(),within.size(),stands.size()])
	# On a walkway, from half of it at least; from the floor, all round the leg, from a hundred places.
	expect(stands.size()>=(100 if here.y<1.0 else ceili(within.size()/2.0)),"%s shows from this floor: %d of %d places in reach, standing"%[id,stands.size(),within.size()])
	# Not on the very edge of the view: a step on, as anyone would take.
	var places:={}
	for feet in stands:places[Vector2i(roundi((feet.x-at.x)*10),roundi((feet.z-at.z)*10))]=true
	var clear: Array=stands.filter(func(feet):return [Vector2i.LEFT,Vector2i.RIGHT,Vector2i.UP,Vector2i.DOWN].filter(func(step):return places.has(Vector2i(roundi((feet.x-at.x)*10),roundi((feet.z-at.z)*10))+step)).size()>=3)
	if not clear.is_empty():stands=clear
	stands.sort_custom(func(a,b):return a.distance_to(here)<b.distance_to(here))
	var verb: String=lines.VERBS[spec.kind][0 if on or lines.drawn[id]<1 else 1]
	# Round whatever is in the way: a few places apart, until the end comes to hand.
	var tried: Array=[]
	for feet in stands:
		if tried.size()==6:break
		if tried.any(func(at_feet):return at_feet.distance_to(feet)<.35):continue
		tried.append(feet)
		game.set_process(false);await driver.walk(feet,240,.05,2);game.set_process(true)
		# Stood still first: the ends are 3 cm apart.
		await frames(8);driver.look(lines.point(id));await frames(3)
		var p: Dictionary=prompt()
		if game.target.get("controller")!=lines or game.target.get("action","")!=id or p.name.is_empty():
			print("COUPLING_AIM %s not from %s (walked to %s): %s"%[id,feet.snapped(Vector3.ONE*.01),game.player.global_position.snapped(Vector3.ONE*.01),_said(p)]);continue
		expect(p.name==spec.label and p.verb==verb and p.key==("Hold E" if nut else "E") and p.detail.is_empty(),"%s: the prompt is its name and one action: %s"%[id,_said(p)])
		if nut:await wound_by_hand(id,1.0 if on else -1.0,finish)
		else:
			driver.tap(KEY_E);await frames(3)
			expect(lines.drawn[id]>0 and lines.drawn[id]<1,"%s is seen to move: %.2f"%[id,lines.drawn[id]])
			await frames(20)
		if not finish:return lines.drawn[id]>0 and lines.drawn[id]<1
		expect(lines.made[id]==on and lines.drawn[id]==(1.0 if on else 0.0),"%s is %s"%[id,"joined" if on else "off"])
		return lines.made[id]==on
	expect(false,"%s comes to hand where the player walked to: %s %s"%[id,game.player.global_position,_said(prompt())+str(game.target.get("action",""))])
	return false

func wound_by_hand(id: String, way: float, finish: bool) -> void:
	var lines:=couplings();var before: float=lines.drawn[id];var looks: Basis=game.camera.global_basis
	driver.key(KEY_E);await frames(4)
	expect(game.hud.grip_ring.visible and lines.drawn[id]==before,"%s in hand: the grip ring goes round it, the nut waits for the mouse"%id)
	if before in [0.0,1.0]:
		await driver.circle(-.3*way,60,48)
		expect(lines.drawn[id]==before,"%s doesn't go past its end the wrong way round: %.2f"%[id,lines.drawn[id]])
	await driver.circle(.5*way,60,48)
	expect((lines.drawn[id]-before)*way>.1 and not lines.made[id] and lines.drawn[id]>0 and lines.drawn[id]<1,"half a circle winds it part of the way: %.2f to %.2f"%[before,lines.drawn[id]])
	if finish:
		await driver.circle(2.2*way,60,48)
		expect(not game.hud.grip_ring.visible,"home, the ring lets go")
	expect(game.camera.global_basis.is_equal_approx(looks),"and the view holds still")
	driver.key(KEY_E,false);await frames(20)

func shows(feet: Vector3, at: Vector3) -> bool:
	var eye:=feet+Vector3.UP*STAND;var to: Vector3=at+(eye-at).normalized()*.004
	return not scene.any(func(s):return s.box.intersects_segment(eye,to) and not s.tree.intersect_segment(s.into*eye,s.into*to).is_empty())

## Supplied: the leg rear up as the knee cylinders' last page leaves it, both walkways LOW, the
## outer hoses' nuts tight.
func knee_done() -> bool:
	stages._fill(LEG,stages._slots(LEG,SERVICES))
	var error: String=stages._transfer(CRADLE)
	stages._fill(LEG,game.model.definitions.assemblies[LEG].slots.keys().filter(func(sid):return sid.begins_with(CRADLE+"/") or sid.contains("er_bracket") or sid.contains("_manifold")))
	expect(filled("rear_lug/bolt_1") and filled("rear_lug/bolt_2"),"the supplied cradle trip includes both rear hip lug bolts")
	if error.is_empty():error=stages._knee_cylinders()
	stages._fill(LEG,["outer_hoses"])
	if error.is_empty():error=stages._park()
	for side in ["gallery_l","gallery_r"]:
		if error.is_empty():error=stages.gallery_to(rail,side,1)
	if error.is_empty():error=stages._join_couplings(LEG)
	expect(error.is_empty() and rail.roll_deg==180 and couplings().made.outer_nut_2 and not couplings().made.outer_end_1,"supplied: the leg rear up, both knee cylinders in, the outer hoses on: "+error)
	return error.is_empty()

## A part from its place in the hall, up the stair and ridden up to HIGH in the hands, then onto its seat.
func ridden(sid: String, kind: String, side: String) -> bool:
	expect(asks(sid)=="gallery_%s:high"%side,"%s: the page asks for the walkway up: %s"%[sid,asks(sid)])
	var lever: Vector3=rail.kit.stand("walkway_"+side)
	if not await lit_once_up(sid,kind,side) or not await take_from_bin(kind,false) or not await up_stair(side,Vector3(lever.x,0,lever.z)) or not await throw_walkway(side,2,"up over the leg"):return false
	expect(on_deck(side,3.2) and asks(sid)=="fit","%s: ridden up with it in the hands: %s"%[sid,asks(sid)])
	await look_again()
	return await seated(sid)

## The page lights the walkway's lever until the walkway is up, then the part's shelf. Tried with the
## walkway supplied up and back, so the ride itself is still the player's.
## The light on the ride up, the shelf before the lever: walkway_fetch_input_test.
func lit_once_up(sid: String, kind: String, side: String) -> bool:
	game.manual_progress.pin(LEG,game.runtime.definition(LEG).manual.find_custom(func(page):return sid in page.get("slots",[])))
	var error: String=stages.gallery_to(rail,"gallery_"+side,2)
	await frames(2)
	expect(error.is_empty() and asks(sid)=="fit" and glows(kind),"%s: with the walkway up, its page lights the shelf with %s: %s %s"%[sid,kind,asks(sid),error])
	if error.is_empty():error=stages.gallery_to(rail,"gallery_"+side,1)
	await frames(2)
	expect(error.is_empty() and asks(sid)=="gallery_%s:high"%side,"%s: and with it down again, the lever: %s %s"%[sid,asks(sid),error])
	return error.is_empty()

func down(sid: String, side: String) -> bool:
	expect(asks(sid)=="gallery_%s:low"%side,"%s: bolted, the page asks for the walkway down: %s"%[sid,asks(sid)])
	var lever: Vector3=rail.kit.stand("walkway_"+side)
	return await walked(Vector3(lever.x,0,lever.z),400) and await throw_walkway(side,1,"down again")
