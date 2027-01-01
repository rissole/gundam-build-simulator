extends "res://tests/kit/harness.gd"
## A left knee cylinder built on a workbench, piece by piece, through real input
## (author_knee_cylinders.py): the player takes the bare rod off its shelf in
## aisle 1 and hangs it on a bench's long hold, then works the eleven pages: E at
## each part's drawer or shelf, a click on its place from the floor around the
## bench. The manual's order must work as written: the valve side faces the
## player for the first seven pages. After that, hold R to reveal hidden places.
## The cylinder only rolls. Half built, it is there again after a load, as it was turned. Then
## it is lifted off, ready.
const Roundtrip=preload("res://tests/kit/save_roundtrip.gd")
const Turning=preload("res://tests/kit/work_turning.gd")
const BUILD="knee_1"
const SPAN="bench_1_span"
## The first page with a place on the far side, as its text says.
const TURNED="Eye bearings"
const SAVED_AFTER="Check valve"
const PATH="user://knee-cylinder-bench.json"
var game: Node
var driver: PlayerDriver
var bench: Dictionary
var stands: Node
var turning: RefCounted
var rolls: Array=[]
var views: Dictionary={}
var ends:=0
var sideways:=0

func _initialize() -> void:call_deferred("run")

func run() -> void:
	var started:=Time.get_ticks_msec()
	game=await boot_workshop("left_leg_build")
	driver=PlayerDriver.new(game)
	stands=game.equipment.get_equipment("work_stands")
	turning=Turning.new(game,driver)
	bench=preload("res://scripts/workshop_world.gd").benches().filter(func(b):return b.get("span",{}).get("id","")==SPAN)[0]
	await driver.frames(30)
	for build in ["knee_1","knee_2"]:
		expect(game.bodies[build].global_position.distance_to(game.home_position(build))<.02,build+": its rod lies still on the shelf, %.3f m from home"%game.bodies[build].global_position.distance_to(game.home_position(build)))
	# Turned over with nothing on it, as it might be left.
	stands.set_pose(SPAN,Basis(Vector3.RIGHT,PI))
	if await hung():
		if await pages() and test_part("lift"):
			expect(game.model.milestone(BUILD,"ready"),"every page done by input leaves the cylinder ready")
			expect(not rolls.is_empty() and rolls[0]==TURNED,"nothing has to come round before the page that says so: "+str(rolls))
			expect(ends>0,"from past the bench's ends the player is told to step along it, %d times"%ends)
			expect(sideways>0,"and the arrow at the edge shows to which side, %d times"%sideways)
			await lifted()
	var failed=checks.filter(func(check):return not check.passed).size()
	print("places seen from: ",views)
	print("KNEE_CYLINDER_BENCH ","PASS " if failed==0 else "FAIL ",checks.size()," checks, %.1f s"%[(Time.get_ticks_msec()-started)/1000.0])
	game.free()
	quit(1 if failed else 0)

func aimed(type: String, field: String, value: String) -> bool:
	var target: Dictionary=game.automation.refresh_target()
	return target.get("type","")==type and target.get(field,"")==value and game.automation.access_error().is_empty()

func told() -> String:
	var target: Dictionary=game.automation.refresh_target()
	return "%s %s %s"%[target.get("type",""),target.get("sid",target.get("build",target.get("station",""))),game.automation.access_error()]

## The rod from its shelf to the bench's long hold.
func hung() -> bool:
	var body: Node3D=game.bodies[BUILD]
	var at: Vector3=body.global_transform*SolidHandling.bounds(body).get_center()
	await driver.stage_aim("in aisle 1, at the bare rod",at,Vector3(9.7,0,at.z))
	await driver.frames(3)
	expect(aimed("assembly","build",BUILD),"aiming at the rod on its shelf targets it: "+told())
	driver.tap(KEY_E)
	await driver.frames(3)
	expect(game.model.assemblies[BUILD].location=="held","E picks up the rod: "+game.model.assemblies[BUILD].location)
	var point: Vector3=game.stations[SPAN].global_position
	await driver.stage_aim("in front of "+str(bench.title)+", at its long hold",point,Vector3(point.x,0,float(bench.z1)+.7))
	for tick in 60:
		await driver.frames(1)
		if body.global_position.distance_to(body.carry_target)<.02:break
	expect(aimed("prep","station",SPAN),"the bench's long hold takes the rod: "+told())
	driver.click();driver.click(MOUSE_BUTTON_LEFT,false,false)
	await driver.frames(3)
	expect(game.model.assemblies[BUILD].location=="station:"+SPAN,"a click hangs it there: "+game.model.assemblies[BUILD].location)
	var along: Vector3=(body.global_transform.basis*Vector3.UP).normalized()
	expect(along.x>.999 and stands.stands[SPAN].pose.is_equal_approx(Basis.IDENTITY),"it lies along the bench, its rod-eye end at the player's right: "+str(along))
	return game.model.assemblies[BUILD].location=="station:"+SPAN

func pages() -> bool:
	var supplied:=not test_part("rod")
	for page in game.runtime.definition(BUILD).manual:
		if supplied:
			Staging.fill(game,BUILD,page.slots)
			if page.title==SAVED_AFTER:supplied=false
			continue
		var open: Array=page.slots.duplicate()
		while not open.is_empty():
			var sid: String=open[0]
			if not await taken(sid):return false
			var kind: String=game.model.slot_definition(BUILD,sid).accepts
			# The part goes in any place like it: one in sight beats one the work hides.
			var fit: String=await fitted(sid,str(page.title),open.filter(func(at):return game.model.slot_definition(BUILD,at).accepts==kind))
			if fit.is_empty():return false
			open.erase(fit)
		if page.title==SAVED_AFTER:
			await saved()
			if not test_part("lift"):return true
	return true

func on() -> Array:
	return game.model.assemblies[BUILD].slots.values().filter(func(uid):return not str(uid).is_empty())

func saved() -> void:
	await driver.frames(4)
	game.save.path=PATH
	var error: String=game.save.save_now()
	var before: Dictionary=Roundtrip.state(game)
	var loaded: Node=await Roundtrip.boot_isolated(self,PATH)
	var differences: Array=Roundtrip.differences(before,Roundtrip.state(loaded))
	var there: Dictionary=loaded.model.assemblies[BUILD]
	expect(error.is_empty() and loaded.restored_save and differences.is_empty() and there.location=="station:"+SPAN and there.slots.values().filter(func(uid):return not str(uid).is_empty())==on(),
		"half built (%d pieces), it is on its bench again after a load: %s %s"%[on().size(),error,"; ".join(differences)])
	loaded.get_parent().free()
	preload("res://scripts/workshop_save.gd").delete(PATH)
	await driver.frames(2)

## E at the part's drawer or shelf.
func taken(sid: String) -> bool:
	var kind: String=str(game.model.slot_definition(BUILD,sid).accepts)
	# One E takes all a drawer has, so later pieces of a kind are in the pockets already.
	if game.model.pocket_for(kind)>=0:
		driver.select_kind(kind);await driver.frames(2)
		return true
	var bin: Node3D=game.bins.get(kind)
	if bin==null:
		expect(false,sid+": "+kind+" has a place in the parts hall");return false
	var front: Vector3=bin.global_transform*Vector3(0,.02 if bin.get_meta("drawer",false) else .1,.27)
	var feet: Vector3=front+bin.global_basis.z*1.2;feet.y=.025
	await driver.stage_aim("at the "+kind+" bin",front,feet)
	await driver.frames(3)
	expect(game.target.get("kind","")==kind,sid+": the aimed bin is the "+kind+" one: "+str(game.target.get("kind",""))+" from "+str(game.camera.global_position-front))
	driver.tap(KEY_E)
	await driver.frames(3)
	var item: String=game.model.held_item()
	var held: bool=game.model.pocket_for(kind)>=0 or (not item.is_empty() and game.model.items[item].kind==kind)
	expect(held,sid+": E at the bin takes a "+kind+": "+told())
	if game.model.pocket_for(kind)>=0:driver.select_kind(kind);await driver.frames(2)
	return held

## A click on its place or one of those `like` it, from the first standing place around the bench that sees it.
func fitted(sid: String, title: String, like: Array) -> String:
	var mid: Vector3=game.stations[SPAN].global_position
	var tried: Array=[]
	if views.size()<3:await from_the_end(sid)
	for turned in 2:
		if turned==1:
			var before: Vector3=stands.stands[SPAN].pose*Vector3.RIGHT
			var hidden: Vector3=game.components.slot_point(BUILD,sid)
			for x in [mid.x,hidden.x]:
				await driver.stage_aim("by "+str(bench.title)+", at the hidden "+sid,hidden,Vector3(x,0,float(bench.z1)+.45))
				await driver.frames(2)
				# A wrong hole in front of it answers for itself: the look moves along the work.
				if stands.offer().is_empty():await turning.look_at_work(SPAN);await driver.frames(2)
				if not stands.offer().is_empty():break
			var offered: bool=game.hud.target_panel.visible and game.hud.target_action_label.text=="Turn" and game.hud.target_key.get_child(0).text=="Hold R"
			expect(offered and await turning.brought(SPAN) and before.distance_to(stands.stands[SPAN].pose*Vector3.RIGHT)<.001,title+", "+sid+": the suggested turn rolls its place round: "+told())
			rolls.append(title)
		var point: Vector3=game.components.slot_point(BUILD,sid)
		for x in [point.x,mid.x,point.x-.5,point.x+.5,mid.x-.9,mid.x+.9]:
			await driver.stage_aim("by "+str(bench.title)+", at "+sid,point,Vector3(x,0,float(bench.z1)+.45))
			await driver.frames(1)
			for at in like.filter(func(each):return aimed("component","sid",each)):
				driver.click();driver.click(MOUSE_BUTTON_LEFT,false,false)
				await driver.frames(2)
				var there: bool=not game.model.assemblies[BUILD].slots[at].is_empty()
				expect(there,title+", "+at+": a click fits it: "+told())
				views[at]=snappedf(x-mid.x,.1)
				return at if there else ""
			tried.append("%.1f: %s"%[x-mid.x,told()])
	expect(false,title+", "+sid+": its place is in sight and in reach from in front of the bench: "+"; ".join(tried))
	return ""

## From the bench's ends no roll shows some hidden places: a click turns nothing
## and says to step along it, and the arrow is on the floor where one does. From there the
## place is in sight, or holding R brings it round.
func from_the_end(sid: String) -> void:
	var hidden: Vector3=game.components.slot_point(BUILD,sid)
	for end in [float(bench.x0)-.3,float(bench.x0)+.2,float(bench.x1)-.2,float(bench.x1)+.3]:
		for z in [float(bench.z1)+.45,float(bench.z0)-.45]:
			var from: String="%s from %.1f, %.1f"%[sid,end-game.stations[SPAN].global_position.x,z]
			await driver.stage_aim("at the end of "+str(bench.title)+", at the hidden "+sid,hidden,Vector3(end,0,z))
			await driver.frames(8)
			var said: String=game.targeting.refusal
			if not said.contains("Step along the bench"):
				expect(not said.contains("Wrong side") or not stands.offer().is_empty(),from+": \"Wrong side\" is only said where a turn helps: "+said)
				if said=="Wrong side":
					driver.click();driver.click(MOUSE_BUTTON_LEFT,false,false);await driver.frames(1)
					expect(game.hud.toast_label.text==said,from+": with Hold R on the prompt a click says so: "+game.hud.toast_label.text)
				continue
			ends+=1
			var pose: Basis=stands.stands[SPAN].pose
			driver.click();driver.click(MOUSE_BUTTON_LEFT,false,false)
			await driver.frames(4)
			expect(stands.stands[SPAN].pose.is_equal_approx(pose) and game.hud.toast_label.text=="Step along the bench",from+": a click there is refused in the same words: "+game.hud.toast_label.text)
			expect(turning.glows_through(BUILD,sid),from+": its place glows through the work")
			var spot: Variant=stands.shown_instead().get("spot")
			var marker: Node=game.manual_cue_marker
			expect(spot is Vector3 and marker.pointed==spot and (marker.marker.visible or marker.edge_arrow.visible),from+": the arrow is on the floor where to step: %s, %s"%[spot,marker.pointed])
			if not spot is Vector3:continue
			var aside: float=(spot-game.camera.global_position).dot(game.camera.global_basis.x)
			if marker.edge_arrow.visible and absf(aside)>.15:
				expect(Vector2.from_angle(marker.edge_arrow.rotation).x*signf(aside)>.99,from+": off screen, the arrow points to the side they step")
				sideways+=1
			expect((spot.z-game.stations[SPAN].global_position.z)*(z-game.stations[SPAN].global_position.z)>0.0,from+": on their side of the bench")
			await driver.stage_aim("a step along "+str(bench.title),hidden,Vector3(spot.x,0,spot.z))
			await driver.frames(8)
			expect(aimed("component","sid",sid) or not stands.offer().is_empty(),from+": %.1f m along the bench it is in sight or holding R brings it round: %s"%[spot.x-end,told()])

## The finished cylinder in both hands, and back on its bench.
func lifted() -> void:
	var body: Node3D=game.bodies[BUILD]
	var span: Node3D=game.stations[SPAN]
	expect(SolidHandling.fits_station(body,span,game.station_hold(BUILD),false),"finished, it still fits between the bench's ends")
	var middle: Vector3=body.global_transform*SolidHandling.bounds(body).get_center()
	expect(absf(middle.x-span.global_position.x)<.03,"it hangs centred on the bench, %.3f m off"%(middle.x-span.global_position.x))
	await driver.stage_aim("in front of "+str(bench.title)+", at the finished cylinder",middle,Vector3(middle.x,0,span.global_position.z+1.1))
	await driver.frames(2)
	expect(aimed("assembly","build",BUILD),"aiming at the finished cylinder targets it: "+told())
	driver.tap(KEY_E)
	await driver.frames(3)
	expect(game.model.assemblies[BUILD].location=="held","E lifts it off the bench: "+game.model.assemblies[BUILD].location)
	await driver.stage_aim("in front of "+str(bench.title)+", at its long hold",span.global_position,Vector3(middle.x,0,float(bench.z1)+.7))
	for tick in 60:
		await driver.frames(1)
		if body.global_position.distance_to(body.carry_target)<.02:break
	expect(aimed("prep","station",SPAN),"the empty long hold takes it back: "+told())
