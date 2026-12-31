extends "res://tests/kit/rig_input_section.gd"
## Rough aim on the left foot's first steps, from floors the player stands on, by mouse and keys
## (playtest 2026-12-29, a new player on a trackpad): a rail aimed at by its end and a nut plate missed by 10
## degrees go in, the nearer of two holes wins, the wrong part is refused at the hole aimed at,
## and the foot rig's own controls keep E.
const MISS := 10.0
## Holes this alike in angle (radians) are a tie: the one already shown stays.
const KEEP := .006

## Clear floor round a connection from which it is seen in reach, the furthest first.
func stands(owner: String, sid: String) -> Array[Vector3]:
	var found: Array[Vector3]=[]
	var point: Vector3=game.components.slot_point(owner,sid)
	var body:=PhysicsShapeQueryParameters3D.new();var capsule:=CapsuleShape3D.new();capsule.radius=.3;capsule.height=1.7;body.shape=capsule
	body.collision_mask=game.WORLD_MASK;body.exclude=[game.player.get_rid()]
	for radius in [1.8,1.5,1.2,.9]:
		for i in 16:
			var feet:=Vector3(point.x+cos(TAU*i/16)*radius,.05,point.z+sin(TAU*i/16)*radius)
			var eye:=feet+Vector3(0,1.63,0)
			if eye.distance_to(point)>float(game.REACH)-.1:continue
			body.transform=Transform3D(Basis.IDENTITY,feet+Vector3(0,.95,0))
			if game.get_world_3d().direct_space_state.intersect_shape(body,1).is_empty() and seen(owner,sid,eye):found.append(feet)
	return found

func seen(owner: String, sid: String, eye: Vector3) -> bool:
	return game.targeting.can_see(game.components.slot_point(owner,sid),game.components.receiving_bodies(owner,sid),game.components.service_access(owner,sid),game.components.sight_depth(owner,sid),eye)

## The connection the ghost shows in ready green, or "".
func shown() -> String:
	return str(game.target.get("sid","")) if game.ghost.visible and game.ghost_material.albedo_color==game.SNAP_READY_COLOR else ""

func full() -> Array:return game.model.assemblies.foot.slots.keys().filter(func(sid):return not str(game.model.assemblies.foot.slots[sid]).is_empty())

## Clicks; the connections it filled.
func click() -> Array:
	var before:=full()
	driver.click();await frames(2)
	return full().filter(func(sid):return not before.has(sid))

## Empty connections of the foot that take `kind` now.
func ready_for(kind: String) -> Array:
	var foot: Dictionary=game.model.assemblies.foot.slots
	return foot.keys().filter(func(sid):
		var spec: Dictionary=game.model.slot_definition("foot",sid)
		return str(spec.get("accepts",""))==kind and str(foot[sid]).is_empty() and game.model.next_connection("foot",sid)==sid and EquipmentRegistry.gate_error(game,"foot",sid).is_empty())

func off(sid: String) -> float:return game.targeting.off_aim(game.components.slot_point("foot",sid))

func run() -> void:
	if not await begin("foot"):finish("FORGIVING_AIM_INPUT");return
	await rail_before_the_trolley()
	await rail_by_its_end()
	var jig: Node=game.equipment.get_equipment("foot_jig")
	for step in [func():return stages._foot_fill("foot",["F01","F02"]),func():return game.automation.suspend_at_station("forefoot","foot_carriage"),func():return stages._foot_fill("forefoot",["F04"]),func():return stages.command(jig,"clamps"),func():return stages.command(jig,"toe"),func():return stages.jog(jig,"roll+")]:
		var error: String=step.call();expect(error.is_empty(),"supplied: "+error)
	await frames(4)
	var plates: String=game.model.slot_definition("foot",stages._step_slots("foot",["F08"])[0]).accepts
	game.model.stock_pocket(plates);driver.select_kind(plates);await frames(2)
	await near_miss(plates)
	await wrong_part(plates)
	await rig_control(jig)
	stages._fill("foot",stages._step_slots("foot",["F08"]).filter(func(sid):return game.model.slot_definition("foot",sid).accepts==plates))
	await what_the_hand_holds("w-12")
	await neighbours("w-12")
	finish("FORGIVING_AIM_INPUT")

## The parts trolley parked past the first rail's place, where its own point is under every look: with
## the rail in hand, a look a little off the place's middle fits it as one at its middle does.
func rail_before_the_trolley() -> void:
	var sid: String=stages._step_slots("foot",["F01"])[0]
	game.components.collect(game.model.slot_definition("foot",sid).accepts);await frames(20)
	var trolley: Node=game.equipment.get_equipment("parts_trolley")
	var home: Transform3D=trolley.global_transform
	var point: Vector3=game.components.slot_point("foot",sid)
	var tried:=0;var showed:=0
	for i in 12:
		for turn in [0.0,PI/2]:
			var park:=Transform3D(Basis(Vector3.UP,turn),Vector3(point.x+cos(TAU*i/12)*.8,0,point.z+sin(TAU*i/12)*.8))
			if trolley._depth(park,trolley._ignored())>0:continue
			trolley._stand(park);await frames(2)
			for feet in stands("foot",sid):
				driver.stage_pose("rail before the trolley",feet);await frames(1)
				driver.look(point)
				if shown()!=sid:continue
				var away: Vector3=(point-game.camera.global_position).normalized()
				for miss in [.5,4.0]:
					for side in 4:
						driver.look(game.camera.global_position+away.rotated(away.cross(Vector3.UP).normalized().rotated(away,TAU*side/4),deg_to_rad(miss)))
						if trolley._aim_entry().is_empty():continue
						tried+=1
						if shown()==sid:showed+=1
	expect(tried>=16 and showed==tried,"with the parts trolley behind its place, the rail in hand still goes to the foot (%d of %d looks)"%[showed,tried])
	trolley._stand(home);await frames(2)

## The first rail, in hand, looked at 60 cm from its middle, where its place glows.
func rail_by_its_end() -> void:
	var sid: String=stages._step_slots("foot",["F01"])[0]
	var box: AABB=game.source[game.model.slot_definition("foot",sid).pose_source].mesh.get_aabb()
	var long: int=box.size.max_axis_index()
	var end:=box.get_center();end[long]+=box.size[long]*.38
	var at: Vector3=game.slot_pose("foot",sid)*end
	expect(at.distance_to(game.components.slot_point("foot",sid))>.5,"the rail's end is well off its middle")
	var went:=[]
	for feet in stands("foot",sid):
		driver.stage_pose("rail",feet);await frames(1)
		driver.look(at);await frames(20)
		if shown()!=sid:continue
		went=await click();break
	expect(went==[sid],"aimed at by its glowing end, the outer rear rail goes in "+str(went))

func near_miss(kind: String) -> void:
	var tried:=0;var showed:=0
	for sid in ready_for(kind).slice(0,4):
		var places:=stands("foot",sid)
		if places.is_empty():continue
		driver.stage_pose("near miss",places[0]);await frames(2)
		var away: Vector3=(game.components.slot_point("foot",sid)-game.camera.global_position).normalized()
		for side in 8:
			driver.look(game.camera.global_position+away.rotated(away.cross(Vector3.UP).normalized().rotated(away,TAU*side/8),deg_to_rad(MISS)))
			tried+=1
			if not shown().is_empty():showed+=1
	expect(tried>=16 and showed==tried,"from the furthest floor in reach, every look %d degrees off a hole for the plate in hand shows it going in (%d of %d)"%[int(MISS),showed,tried])
	var expected:=shown()
	var went:=await click()
	expect(went==[expected],"and the click fits it where the ghost was (%s, %s)"%[expected,str(went)])

## The washers of the plates, a few centimetres from each other.
## Looked at with the washers in hand, a screw hole that waits on a washer never asks for one: the
## washer's own place answers for it (playtest 2026-12-29).
func what_the_hand_holds(kind: String) -> void:
	expect(game.model.stock_pocket(kind).ok,"the washers are in the pocket");driver.select_kind(kind);await frames(4)
	var foot: Dictionary=game.model.assemblies.foot.slots
	var looks:=0;var asked: Dictionary={};var answered: Dictionary={};var alike: Dictionary={}
	for sid in foot:
		var next: String=game.model.next_connection("foot",sid)
		if not str(foot[sid]).is_empty() or next==sid or str(game.model.slot_definition("foot",next).get("accepts",""))!=kind:continue
		# The foot has 159 such holes, alike but for the screw: three of each screw, from four sides.
		var screw: String=game.model.slot_definition("foot",sid).get("accepts","")
		if alike.get(screw,0)>=3:continue
		var places:=stands("foot",sid)
		if places.is_empty():continue
		alike[screw]=alike.get(screw,0)+1
		for i in mini(4,places.size()):
			driver.stage_pose("a hole that waits on the washer",places[i*places.size()/mini(4,places.size())]);await frames(2)
			driver.look(game.components.slot_point("foot",sid));await frames(1)
			looks+=1
			var said: String=game.hud.target_label.text if game.hud.target_panel.visible else ""
			if said.contains(game.model.fit_first(game.model.slot_definition("foot",next))):asked[sid]="%s %s: %s"%[game.target.get("type",""),game.target.get("sid",game.target.get("action","")),said]
			elif str(game.target.get("type",""))=="component" and game.model.slot_definition("foot",game.target.sid).get("accepts","")==kind:answered[sid]=game.target.sid
	expect(looks>=8 and asked.is_empty(),"no prompt asks for the washer in hand (%d looks): %s"%[looks,asked])
	expect(answered.size()>0,"a washer's own place answers instead: "+str(answered))

func neighbours(kind: String) -> void:
	expect(game.model.stock_pocket(kind).ok,"the washers are in the pocket");driver.select_kind(kind);await frames(4)
	var holes:=ready_for(kind);var tried:=0;var right:=0;var last:=""
	for a in holes:
		for b in holes:
			var gap: float=game.components.slot_point("foot",a).distance_to(game.components.slot_point("foot",b))
			if a>=b or gap<.03 or gap>.6:continue
			var both:=stands("foot",a).filter(func(feet):return seen("foot",b,feet+Vector3(0,1.63,0)))
			if both.is_empty():continue
			driver.stage_pose("neighbours",both[0]);await frames(2)
			for share in [.25,.75]:
				driver.look(game.components.slot_point("foot",a).lerp(game.components.slot_point("foot",b),share))
				var nearest: float=holes.filter(func(sid):return seen("foot",sid,game.camera.global_position)).map(off).min()
				last=shown();tried+=1
				if not last.is_empty() and off(last)<=nearest+KEEP:right+=1
	expect(tried>=6 and right==tried,"between two washer holes the nearer one shows (%d of %d looks, %d holes)"%[right,tried,holes.size()])
	var went:=await click()
	expect(went==[last],"and the click fits that one (%s, %s)"%[last,str(went)])

func wrong_part(kind: String) -> void:
	var sid: String=ready_for(kind)[0]
	var wrong:=""
	for each in ["lg-w36","washer","h-24060"]:
		if each!=kind and game.model.definitions.parts.has(each) and ready_for(each).is_empty():wrong=each;break
	expect(not wrong.is_empty() and game.model.stock_pocket(wrong).ok,"another fastener is in the pocket ("+wrong+")")
	driver.select_kind(wrong)
	driver.stage_pose("wrong part",stands("foot",sid)[0]);await frames(2)
	driver.look(game.components.slot_point("foot",sid));await frames(1)
	game.hud.toast_time=0
	var went:=await click()
	expect(shown().is_empty() and went.is_empty() and game.hud.toast_time>0 and game.hud.toast_label.text.begins_with("Wrong part"),"the wrong part at that hole is refused with its reason [%s] %s"%[game.hud.toast_label.text,str(went)])
	driver.select_kind(kind);await frames(1)

## With plates in the pocket and their holes around, the rig's own control still has the crosshair and E.
func rig_control(jig: Node) -> void:
	for id in jig.kit.specs:
		if control(jig,"kit:"+id).is_empty():continue
		driver.stage_pose(id,jig.kit.stand(id));await frames(2)
		driver.look(jig.kit.grip_point(id));await frames(1)
		expect(str(game.target.get("action",""))=="kit:"+id,"with plates in the pocket the %s control is aimed at (%s)"%[id,str(game.target.get("action",game.target.get("sid","")))])
	if await take(jig,"roll","with plates in the pocket"):
		expect(game.desktop_input.held_control().get("kit_id","")=="roll","and E takes hold of the roll ring")
	driver.key(KEY_E,false);await frames(1)
