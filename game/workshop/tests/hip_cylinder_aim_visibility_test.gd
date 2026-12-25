extends "res://tests/kit/harness.gd"
## The left cartridge batch (hip_cylinders_a) is built on the workbenches (user,
## 2026-12-23: no cylinder bench). From the stage's boundary (staged save) the
## player carries each bare barrel from its deck in aisle 3 and hangs it between a bench's
## two stands through real input: E on the barrel, a click on the bench's long
## hold, with the manual's cue on the barrel and then the hold. (On the jig, a
## work radius smaller than the barrel had refused it: playtest, 2026-12-22.)
## Then cyl_1's nine pages are worked through real input: E at each part's bin
## in the hip aisles, then a click on its connection from a standing place
## around the bench, so every cyl_1 connection is in sight and in reach of a
## player on the floor. The shared stage sequence builds cyl_2 and cyl_3 and
## the audit (tests/kit/aim_visibility.gd) checks each of their connections
## just before it is filled. Last, each finished cartridge still fits its hold,
## so it can be lifted off and hung back.
const Stages=preload("res://scripts/build_stages.gd")
const Audit=preload("res://tests/kit/aim_visibility.gd")
const WorkStands=preload("res://scripts/work_stands.gd")
const BATCH=["cyl_1","cyl_2","cyl_3"]
## A cartridge's nine connections after its barrel.
const PER_CARTRIDGE=9
var game: Node
var driver: PlayerDriver
var audit: RefCounted

func _initialize() -> void:call_deferred("run")

func run() -> void:
	var started:=Time.get_ticks_msec()
	game=await boot_workshop("hip_cylinders_a")
	driver=PlayerDriver.new(game)
	var cue: Node3D=game.manual_placement_guidance
	var step: Dictionary=game.manual_progress.tracked()
	expect(str(step.get("owner",""))=="cyl_1" and int(step.get("page",-1))==0,"the batch opens on cyl_1's first page: "+str(step.get("owner",""))+" "+str(step.get("page","")))
	await driver.frames(30)
	for build in ["cyl_1","cyl_2","cyl_3","cyl_4","cyl_5","cyl_6"]:
		var body: Node3D=game.bodies[build]
		expect(body.global_position.distance_to(game.home_position(build))<.02 and (body.global_basis*Vector3.DOWN).normalized().y>.999,build+": the bare barrel stands on its deck, %.3f m from home"%body.global_position.distance_to(game.home_position(build)))
	cue.update()
	expect(cue.placements()==[{"pickup":"cyl_1","build":"cyl_1"}],"the manual cues the first bare barrel where it lies: "+str(cue.placements()))
	for index in BATCH.size():
		await carry_to_bench(cue,BATCH[index],Stages.CYLINDER_BENCHES[index])
	await pages_by_input(cue,"cyl_1")
	audit=Audit.new(game,func(owner,_sid):return owner in BATCH)
	var stages=Stages.new(game);stages.observer=audit
	var error: String=stages._hip_cylinders("left")
	expect(error.is_empty(),"the batch builds on the workbenches: "+error)
	var keys: Array=audit.audited.keys()
	expect(keys.size()==PER_CARTRIDGE*2,"every cyl_2 and cyl_3 connection is audited (%d of %d)"%[keys.size(),PER_CARTRIDGE*2])
	print("cartridge aims ",", ".join(keys.map(func(key):return "%s %.2f"%[key,audit.audited[key]])))
	expect(audit.buried.is_empty(),"no cartridge aim point is buried (seen from under %d%% of clear viewpoints): %s"%[int(Audit.BURIED*100),"; ".join(audit.buried.keys().map(func(key):return key+" "+audit.buried[key]))])
	if not audit.narrow.is_empty():print("NARROW (under 15%, not failing): ",", ".join(audit.narrow))
	for index in BATCH.size():
		var build: String=BATCH[index]
		var span: String=Stages.CYLINDER_BENCHES[index]
		game.refresh_assembly_collision(build)
		expect(game.model.milestone(build,"ready") and game.model.assemblies[build].location=="station:"+span and SolidHandling.fits_station(game.bodies[build],game.stations[span],game.station_hold(build)),build+": the finished cartridge still fits its hold on "+span)
	await lift_off_and_back("cyl_1",Stages.CYLINDER_BENCHES[0])
	var failed=checks.filter(func(check):return not check.passed).size()
	print("HIP_CYLINDER_AIM_VISIBILITY ","PASS " if failed==0 else "FAIL ",checks.size()," checks, %d aim points, %.1f s"%[audit.audited.size(),(Time.get_ticks_msec()-started)/1000.0])
	game.free()
	quit(1 if failed else 0)

## The bench a long hold belongs to.
func bench_of(span: String) -> Dictionary:
	for bench in preload("res://scripts/workshop_world.gd").benches():
		if bench.get("span",{}).get("id","")==span:return bench
	return {}

## E on the barrel on its deck, then a click on the bench's long hold, as the
## player, from the aisle and in front of the bench.
func carry_to_bench(cue: Node3D, build: String, span: String) -> void:
	var body: Node3D=game.bodies[build]
	var at: Vector3=body.global_transform*SolidHandling.bounds(body).get_center()
	await driver.stage_aim("in aisle 3, at "+build,at,Vector3(at.x+1.3,0,at.z))
	await driver.frames(3)
	var target: Dictionary=game.automation.refresh_target()
	expect(target.get("type","")=="assembly" and target.get("build","")==build,build+": aiming at the barrel targets it: "+str(target.get("type",""))+" "+str(target.get("build","")))
	driver.tap(KEY_E)
	await driver.frames(3)
	expect(game.model.assemblies[build].location=="held",build+": E picks up the bare barrel")
	var bench: Dictionary=bench_of(span)
	var point: Vector3=game.stations[span].global_position
	await driver.stage_aim("in front of "+str(bench.title)+", at its long hold",point,Vector3(point.x,0,float(bench.z1)+.7))
	# The staged step leaves the barrel behind; it catches up as on a walk.
	for tick in 60:
		await driver.frames(1)
		if body.global_position.distance_to(body.carry_target)<.02:break
	cue.update()
	if build=="cyl_1":expect(cue.placements()==[{"station":span,"build":build}],build+": carried, the manual cues "+span+": "+str(cue.placements()))
	else:expect(cue._free_station(build)==span,build+": "+span+" is the free hold nearest: "+cue._free_station(build))
	target=game.automation.refresh_target()
	expect(target.get("type","")=="prep" and target.get("station","")==span,build+": aiming at the bench targets its long hold: "+str(target.get("type",""))+" "+str(target.get("station","")))
	expect(game.automation.access_error().is_empty(),build+": "+span+" accepts the barrel: "+game.automation.access_error())
	driver.click();driver.click(MOUSE_BUTTON_LEFT,false,false)
	await driver.frames(3)
	expect(game.model.assemblies[build].location=="station:"+span,build+": a click hangs the barrel on "+span+": "+game.model.assemblies[build].location)

## The finished cartridge, aimed at its middle (where its ghost was, 0.66 m
## from its rod-eye origin) from in front of the bench: E lifts it off, and a
## click hangs it back on the same long hold.
func lift_off_and_back(build: String, span: String) -> void:
	var body: Node3D=game.bodies[build]
	var middle: Vector3=body.global_transform*SolidHandling.bounds(body).get_center()
	var bench: Dictionary=bench_of(span)
	await driver.stage_aim("1.1 m in front of "+str(bench.title)+", at the middle of the finished "+build,middle,Vector3(middle.x,0,game.stations[span].global_position.z+1.1))
	await driver.frames(2)
	var target: Dictionary=game.automation.refresh_target()
	expect(target.get("type","")=="assembly" and target.get("build","")==build,build+": aiming at the middle of the hung cartridge targets it: "+str(target.get("type",""))+" "+str(target.get("build","")))
	driver.tap(KEY_E)
	await driver.frames(3)
	expect(game.model.assemblies[build].location=="held",build+": E lifts the finished cartridge off its bench: "+game.model.assemblies[build].location)
	for tick in 60:
		await driver.frames(1)
		if body.global_position.distance_to(body.carry_target)<.02:break
	await driver.stage_aim("in front of "+str(bench.title)+", at its long hold",game.stations[span].global_position,Vector3(middle.x,0,float(bench.z1)+.7))
	target=game.automation.refresh_target()
	expect(target.get("type","")=="prep" and target.get("station","")==span and game.automation.access_error().is_empty(),build+": the empty long hold takes it back: "+str(target.get("station",""))+" "+game.automation.access_error())
	driver.click();driver.click(MOUSE_BUTTON_LEFT,false,false)
	await driver.frames(3)
	expect(game.model.assemblies[build].location=="station:"+span,build+": a click hangs it back on "+span+": "+game.model.assemblies[build].location)

## Every page of `build`, as the player: on each tracked page, E at the part's
## bin in the hip aisles, then a click on its connection from the first standing
## place around the bench (front, ends, back) where it is targeted, in sight
## and in reach. Records where each connection was worked from.
func pages_by_input(cue: Node3D, build: String) -> void:
	var span: String=game.model.assemblies[build].location.trim_prefix("station:")
	var bench: Dictionary=bench_of(span)
	var mid: Vector3=game.stations[span].global_position
	var places: Array=[["front",Vector3(mid.x,0,float(bench.z1)+.45)],["front left",Vector3(mid.x-.7,0,float(bench.z1)+.45)],["front right",Vector3(mid.x+.7,0,float(bench.z1)+.45)],
		["west end",Vector3(float(bench.x0)-.45,0,mid.z)],["east end",Vector3(float(bench.x1)+.45,0,mid.z)],["back",Vector3(mid.x,0,float(bench.z0)-.45)]]
	var worked: Array=[]
	var turned: Array=[]
	var stands=game.equipment.get_equipment("work_stands")
	for page in PER_CARTRIDGE:
		var step: Dictionary=game.manual_progress.tracked()
		if str(step.get("owner",""))!=build:
			expect(false,build+": page %d is tracked (got %s p%s)"%[page,step.get("owner",""),step.get("page","")])
			return
		var sid: String=game.runtime.definition(build).manual[int(step.page)].slots[0]
		var kind: String=str(game.model.slot_definition(build,sid).accepts)
		var bin: Node3D=game.bins.get(kind)
		expect(bin!=null,build+" "+sid+": the "+kind+" bin stands in the hip aisles")
		if bin==null:return
		expect(shelf_glows(game,kind),"%s %s: the shelf with %s glows for its page"%[build,sid,kind])
		var front: Vector3=game.storage.aim_point(bin)
		var feet: Vector3=front+bin.global_basis.z*1.25;feet.y=.025
		expect(bin.get_meta("section")=="hip_1",kind+"'s bin is in aisle 3 with the rest of the cylinders' kit: "+str(bin.get_meta("section")))
		await driver.stage_aim("at the "+kind+" bin in aisle 3",front,feet)
		driver.tap(KEY_E)
		await driver.frames(3)
		var held: String=game.model.held_item()
		expect(not held.is_empty() and game.model.items[held].kind==kind,build+" "+sid+": E at the bin takes a "+kind)
		if held.is_empty():return
		var from:=""
		var tried: Array=[]
		# Facing away, the cue says "Turn the stand": the player drags a pod
		# (TURN half a turn, then TILT a quarter and a half) and looks again.
		for turn in [Vector2.ZERO,Vector2(PI/WorkStands.SENSITIVITY,0),Vector2(0,PI/2/WorkStands.SENSITIVITY),Vector2(0,PI/WorkStands.SENSITIVITY)]:
			if turn!=Vector2.ZERO:
				if not tried.any(func(t):return t.ends_with("Turn the stand")):break
				var control: Dictionary=stands.turn_control(span)
				var axis: String="turn" if turn.x!=0 else "tilt"
				var node: Node3D=control.node if axis=="turn" else game.find_child(str(control.node.name).replace("_turn","_tilt"),true,false)
				await driver.stage_aim("in front of "+str(bench.title)+", at its stand "+axis+" control",node.global_position,places[0][1])
				await driver.drag(turn,12)
				turned.append(sid+" "+axis)
			for place in places:
				await driver.stage_aim("by "+str(bench.title)+" ("+str(place[0])+"), at "+build+" "+sid,game.components.slot_point(build,sid),place[1])
				await driver.frames(2)
				var target: Dictionary=game.automation.refresh_target()
				if target.get("type","")=="component" and target.get("owner","")==build and target.get("sid","")==sid and game.automation.access_error().is_empty():
					from=place[0];break
				tried.append("%s: %s %s %s"%[place[0],target.get("type",""),target.get("sid",target.get("build","")),game.automation.access_error()])
			if not from.is_empty():break
		expect(not from.is_empty(),build+" "+sid+": the connection is targeted, in sight and in reach from a standing place by the bench ("+"; ".join(tried)+")")
		if from.is_empty():return
		driver.click();driver.click(MOUSE_BUTTON_LEFT,false,false)
		await driver.frames(3)
		expect(not game.model.assemblies[build].slots[sid].is_empty(),build+" "+sid+": a click fits the "+kind+" (from the "+from+")")
		worked.append(sid+" from the "+from)
	print(build+" worked by input: ",", ".join(worked),"; stand turned for: ",", ".join(turned))
	expect(game.model.milestone(build,"ready"),build+": every page done by input leaves the cartridge ready")
