extends "res://tests/kit/harness.gd"
## The left cartridge batch (hip_cylinders_a) can start, and its connections
## can be seen. From the stage's boundary (staged save) the player carries each
## bare barrel from its rack onto its jig station through real input: E on the
## barrel, a click on the station, with the manual's cue pointing at the barrel
## and then the station. The jig's work radius had been smaller than the bare
## barrel's, so the station refused it, no cue showed where it went and the
## first page ("Fit Rod with piston") could not be done (playtest, 2026-12-22).
## With the first barrel on the jig, a carried rod is cued at its connection.
## Then the shared stage sequence builds the batch and the audit
## (tests/kit/aim_visibility.gd) checks every cartridge connection just before
## it is filled. Last, each finished cartridge still fits its station, so it
## can be lifted off and set back.
const Stages=preload("res://scripts/build_stages.gd")
const Audit=preload("res://tests/kit/aim_visibility.gd")
const BATCH=["cyl_1","cyl_2","cyl_3"]
## A cartridge's nine connections after its barrel, each audited once.
const PER_CARTRIDGE=9
var game: Node
var audit: RefCounted

func _initialize() -> void:call_deferred("run")

func run() -> void:
	var started:=Time.get_ticks_msec()
	game=await boot_workshop("hip_cylinders_a")
	var driver:=PlayerDriver.new(game)
	var cue: Node3D=game.manual_placement_guidance
	var step: Dictionary=game.manual_progress.tracked()
	expect(str(step.get("owner",""))=="cyl_1" and int(step.get("page",-1))==0,"the batch opens on cyl_1's first page: "+str(step.get("owner",""))+" "+str(step.get("page","")))
	cue.update()
	expect(cue.placements()==[{"pickup":"cyl_1","build":"cyl_1"}],"the manual cues the first bare barrel where it lies: "+str(cue.placements()))
	for index in BATCH.size():
		await carry_to_jig(driver,cue,BATCH[index],"jig_"+str(index+1))
	await rod_cued(cue)
	audit=Audit.new(game,func(owner,_sid):return owner in BATCH)
	var stages=Stages.new(game);stages.observer=audit
	var error: String=stages._hip_cylinders("left")
	expect(error.is_empty(),"the batch builds on the jig: "+error)
	var keys: Array=audit.audited.keys()
	expect(keys.size()==PER_CARTRIDGE*BATCH.size(),"every cartridge connection is audited (%d of %d)"%[keys.size(),PER_CARTRIDGE*BATCH.size()])
	print("cartridge aims ",", ".join(keys.map(func(key):return "%s %.2f"%[key,audit.audited[key]])))
	expect(audit.buried.is_empty(),"no cartridge aim point is buried (seen from under %d%% of clear viewpoints): %s"%[int(Audit.BURIED*100),"; ".join(audit.buried.keys().map(func(key):return key+" "+audit.buried[key]))])
	if not audit.narrow.is_empty():print("NARROW (under 15%, not failing): ",", ".join(audit.narrow))
	for index in BATCH.size():
		var build: String=BATCH[index]
		game.refresh_assembly_collision(build)
		expect(game.model.milestone(build,"ready") and SolidHandling.fits_station(game.bodies[build],game.stations["jig_"+str(index+1)]),build+": the finished cartridge still fits its jig station")
	var failed=checks.filter(func(check):return not check.passed).size()
	print("HIP_CYLINDER_AIM_VISIBILITY ","PASS " if failed==0 else "FAIL ",checks.size()," checks, %d aim points, %.1f s"%[audit.audited.size(),(Time.get_ticks_msec()-started)/1000.0])
	game.free()
	quit(1 if failed else 0)

## E on the barrel at its rack, then a click on its jig station, as the player.
func carry_to_jig(driver: PlayerDriver, cue: Node3D, build: String, station: String) -> void:
	var body: Node3D=game.bodies[build]
	var at: Vector3=body.global_transform*SolidHandling.bounds(body).get_center()
	driver.stage_aim("beside the barrel rack, at "+build,at,Vector3(3.2,0,at.z))
	await driver.frames(3)
	var target: Dictionary=game.automation.refresh_target()
	expect(target.get("type","")=="assembly" and target.get("build","")==build,build+": aiming at the barrel targets it: "+str(target.get("type",""))+" "+str(target.get("build","")))
	driver.tap(KEY_E)
	await driver.frames(3)
	expect(game.model.assemblies[build].location=="held",build+": E picks up the bare barrel")
	var point: Vector3=game.stations[station].global_position
	driver.stage_aim("west of the cylinder jig, by its wheel, at "+station,point,Vector3(point.x-1.2,0,point.z))
	# The staged step leaves the barrel behind; it catches up as on a walk.
	for tick in 60:
		await driver.frames(1)
		if body.global_position.distance_to(body.carry_target)<.02:break
	cue.update()
	if build=="cyl_1":expect(cue.placements()==[{"station":station,"build":build}],build+": carried, the manual cues "+station+": "+str(cue.placements()))
	else:expect(cue._free_station(build)==station,build+": "+station+" is the free station with room for it: "+cue._free_station(build))
	target=game.automation.refresh_target()
	expect(target.get("type","")=="prep" and target.get("station","")==station,build+": aiming at "+station+" targets it: "+str(target.get("type",""))+" "+str(target.get("station","")))
	expect(game.automation.access_error().is_empty(),build+": "+station+" accepts the barrel: "+game.automation.access_error())
	driver.click();driver.click(MOUSE_BUTTON_LEFT,false,false)
	await driver.frames(3)
	expect(game.model.assemblies[build].location=="station:"+station,build+": a click sets the barrel on "+station+": "+game.model.assemblies[build].location)

## The first page's rod, carried, glows at cyl_1's rod connection.
func rod_cued(cue: Node3D) -> void:
	game.components.collect("pv-203")
	await frames(2)
	cue.update()
	expect(cue.placements()==[{"owner":"cyl_1","sid":"rod"}] and cue.component_ghosts[0].visible,"a carried rod is cued at cyl_1's rod connection: "+str(cue.placements()))
	game.drop_selected()
	await frames(2)
	expect(game.model.held_item().is_empty(),"the rod is set down again")
