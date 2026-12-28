extends "res://tests/kit/rig_input_section.gd"
## The manual's arrow on small places by real input: left-foot frame STEP 9, two nut
## plates' four washer places in one plane (playtest 2026-12-29: the arrow stood 8 to
## 30 cm over the nearest and up to 1.2 m from the others, and went out in reach).
## From the washers' drawer to the washer in: the arrow is on one exact place every
## frame, stays through reach, a shift of weight and the aim, and never covers the
## place. The pages before are supplied.
const Walk=preload("res://tests/kit/manual_walk.gd")
const WASHER="w-12"
const BOLT="h-12030"
var cue: Node
var marker: Node

func run() -> void:
	if not await begin("foot"):return finish("CUE_ARROW_INPUT")
	cue=game.manual_placement_guidance;marker=game.manual_cue_marker
	var walk=Walk.new(game)
	await walk.walk("foot",9999,9,1)
	walk.close();await frames(3)
	var step: Dictionary=game.manual_progress.tracked()
	expect(step.title=="Cradle nut plates" and int(step.index)==9,"the page is STEP 9, Cradle nut plates: STEP %d %s"%[step.index,step.title])
	await fetched(WASHER);await fetched(BOLT)
	expect(cue.pickup_sources().is_empty() or cue.source.get("bin","")!=WASHER,"the washers are in a pocket")
	# As many of each as the page takes, from the same drawers.
	for kind in [WASHER,BOLT]:
		while game.model.count_at(kind,"pocket")<4:game.components.collect(kind)
	await driver.select_kind(WASHER);await frames(3)
	var seats: Dictionary={}
	for goal in cue.placements():seats[goal.sid]=game.components.slot_point("foot",goal.sid)
	expect(seats.size()==4,"four washer places glow: "+str(seats.keys()))
	if seats.size()!=4:return finish("CUE_ARROW_INPUT")
	var middle:=Vector3.ZERO
	for sid in seats:middle+=seats[sid]/4.0
	# Walked up to from across the bay, round the end of the cradle's bed: on one of the places at
	# every step. Followed, the arrow stays put. Looking between the places, it goes only where the
	# aim has stayed 0.15 s, and never back.
	for follow in [true,false]:
		driver.stage_pose("across from the cradle",Vector3(middle.x-5.0,.05,middle.z+1.7));driver.look(middle);await frames(3)
		var out:=0;var astray:=0;var apart:=0;var longest:=0;var marks: Array=[];var was:=""
		driver.key(KEY_W)
		for tick in 600:
			await frames(1)
			driver.look(marker.pointed if follow and marker.pointed!=null else middle)
			if not marker.marker.visible:out+=1
			if not marker.pointed in seats.values():astray+=1
			elif marks.is_empty() or marks[-1]!=marker.pointed:marks.append(marker.pointed)
			var fits: bool=game.ghost.visible and game.target.get("type","")=="component" and seats.has(game.target.get("sid",""))
			apart=apart+1 if fits and marker.pointed!=seats[game.target.sid] and game.target.sid==was else 0
			was=game.target.get("sid","")
			longest=maxi(longest,apart)
			if Vector2(game.player.global_position.x-middle.x,game.player.global_position.z-middle.z).length()<1.35:break
		driver.key(KEY_W,false);await frames(12)
		var gaze: String="following it" if follow else "looking between the places"
		expect(out==0 and astray==0,"walking up %s, the arrow never goes out (%d frames) nor off the places (%d frames)"%[gaze,out,astray])
		expect(longest<=(1 if follow else 10),"nor stays off a place the aim rests on (%d frames)"%longest)
		if follow:
			expect(marks.size()==1,"and it keeps to one place: "+str(marks))
			expect(is_nearest(seats),"the arrow is on the nearest place")
		else:expect(marks.all(func(at):return marks.count(at)==1),"and goes back to none it left: "+str(marks))
	expect(game.camera.global_position.distance_to(marker.pointed)<game.REACH,"it is within reach now, %.2f m"%game.camera.global_position.distance_to(marker.pointed))
	# Aimed straight at each in turn, the arrow is there before a click can be.
	var straight:=0
	for sid in seats:
		driver.look(seats[sid]);await frames(2)
		if game.target.get("sid","")!=sid:continue
		straight+=1
		expect(marker.pointed==seats[sid] and marker.marker.color==marker.READY,"aimed straight at %s, the arrow is on it at once, green"%sid)
	expect(straight>=2,"%d of the four are in reach there"%straight)
	# Shifting weight, a step to each side and back.
	var kept: Vector3=marker.pointed
	var swayed:=0.0;var from: Vector3=game.player.global_position;var hops:=0
	for code in [KEY_A,KEY_D,KEY_D,KEY_A,KEY_A,KEY_D]:
		driver.key(code)
		for tick in 5:
			await frames(1)
			swayed=maxf(swayed,game.player.global_position.distance_to(from))
			if marker.pointed!=kept or not marker.marker.visible:hops+=1
		driver.key(code,false);await frames(2)
	expect(swayed>.08 and hops==0,"shifting %.2f m on the spot, the arrow holds still (%d frames off it)"%[swayed,hops])
	# Aimed at, green, and the arrow beside it without covering it.
	var sid: String=seats.find_key(marker.pointed)
	driver.look(marker.pointed);await frames(3);game.automation.refresh_target();await frames(1)
	expect(game.target.get("sid","")==sid and game.ghost.visible and game.ghost_material.albedo_color==game.SNAP_READY_COLOR,"aimed where the arrow points, the place turns green: "+str(game.target.get("sid","")))
	expect(marker.marker.visible and marker.pointed==seats[sid] and marker.marker.color==marker.READY,"the arrow is still on it, green as well")
	clear_of(sid)
	driver.click();await frames(4)
	expect(not str(game.model.assemblies.foot.slots[sid]).is_empty(),"a click fits the washer there")
	seats.erase(sid)
	expect(marker.pointed in seats.values() or marker.pointed!=null and cue.placements().is_empty(),"and the arrow goes on to a place still open: "+str(marker.pointed))
	expect(marker.marker.visible or marker.edge_arrow.visible,"at once")
	# Clicked from too far: the red tag goes above the arrow, not over it.
	var open: Vector3=seats.values()[0]
	driver.stage_pose("three metres off",Vector3(open.x-2.8,.05,open.z+1));driver.look(open);await frames(12)
	driver.click();await frames(2)
	var tag: Control=game.hud.refusal_tag
	expect(tag.visible and marker.marker.visible,"a click from too far raises the red tag: "+tag.label.text)
	expect(not tag.get_global_rect().grow(tag.SHAKE).intersects(marker.marker.covers()),"the tag %s is off the arrow %s"%[tag.get_global_rect(),marker.marker.covers()])
	finish("CUE_ARROW_INPUT")

## The drawer glows with the arrow on it from afar and at arm's length, and E takes one.
func fetched(kind: String) -> void:
	var bin: Node3D=game.bins[kind]
	var at: Vector3=game.storage.aim_point(bin)
	var front: Vector3=bin.global_basis.z
	for away in [3.0,1.1]:
		var feet: Vector3=at+front*away;feet.y=.025
		await driver.stage_aim("%.1f m before the %s drawer"%[away,kind],at,feet);await frames(3)
	expect(game.target.get("kind","")==kind,"the %s drawer is aimed at"%kind)
	expect(marker.marker.visible and marker.pointed is Vector3 and marker.pointed.is_equal_approx(at),"the arrow is on the %s drawer, aimed at and in reach: %s, %s"%[kind,marker.pointed,at])
	driver.tap(KEY_E);await frames(4)
	expect(game.model.count_at(kind,"pocket")>0,"E takes one %s"%kind)

func is_nearest(seats: Dictionary) -> bool:
	var eye: Vector3=game.camera.global_position
	return seats.values().all(func(at):return eye.distance_to(marker.pointed)<=eye.distance_to(at)+marker.CLOSER+.1)

## On screen the whole arrow is off the part's place and off the crosshair.
func clear_of(sid: String) -> void:
	var view: Rect2=game.camera.get_viewport().get_visible_rect()
	var mesh: Mesh=game.source[game.model.slot_definition("foot",sid).pose_source].mesh
	var spot: Rect2=drawn(game.slot_pose("foot",sid),mesh.get_aabb())
	var arrow: Rect2=marker.marker.covers()
	var cross:=Rect2(view.get_center(),Vector2.ZERO).grow(6)
	expect(not arrow.intersects(spot) and not arrow.intersects(cross),"the arrow %s covers neither the washer's place %s nor the crosshair"%[arrow,spot])
	expect(arrow.size.y>view.size.y*.05 and arrow.get_center().distance_to(spot.get_center())<view.size.y*.08,"and stands right by it, %.0f px of %.0f"%[arrow.get_center().distance_to(spot.get_center()),view.size.y])

func drawn(pose: Transform3D, box: AABB) -> Rect2:
	var result:=Rect2(game.camera.unproject_position(pose*box.get_center()),Vector2.ZERO)
	for corner in 8:result=result.expand(game.camera.unproject_position(pose*box.get_endpoint(corner)))
	return result
