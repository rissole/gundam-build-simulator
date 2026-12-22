extends "res://tests/kit/harness.gd"
## The leg pages' foot-side connections, on both legs, can be seen and lie in
## free space: the ankle flange's washers and bolts and the shin disconnect's
## plug. From the left leg build (staged save) the shared stage sequence runs to
## the end of the right leg build, and the audit (tests/kit/aim_visibility.gd)
## checks each of those connections just before it is filled. An aim point
## inside any foot solid (FA- or the right foot's mirrored R-FA-) fails even
## when the sight check sees through it, so a foot-side change can't bury a
## leg aim unseen: the 08a FA-201's bounds box held the right leg's W-36 seats
## and parked plug (FA-02 Phase 2 review, 2026-12-22).
const Stages=preload("res://scripts/build_stages.gd")
const Audit=preload("res://tests/kit/aim_visibility.gd")
const STAGES=["left_leg_build","hip_cylinders_a","left_leg_dock","right_leg_build"]
const AUDITED={"left_leg_build":"left_leg","right_leg_build":"right_leg"}
## The ankle flange's four washers and four bolts, and the plug.
const PER_LEG=9
var game: Node
var audit: RefCounted

func _initialize() -> void:call_deferred("run")

func run() -> void:
	var started:=Time.get_ticks_msec()
	game=await boot_workshop("left_leg_build")
	audit=Audit.new(game,wanted)
	audit.forbidden_inside=["FA-","R-FA-"]
	var stages=Stages.new(game)
	for stage in STAGES:
		stages.observer=audit if AUDITED.has(stage) else null
		var error: String=stages.complete(stage)
		expect(error.is_empty(),stage+" completes: "+error)
		if not error.is_empty():break
		await process_frame
	for leg in AUDITED.values():
		var keys: Array=audit.audited.keys().filter(func(key):return key.begins_with(leg+" "))
		expect(keys.size()==PER_LEG,"%s: its %d ankle and plug connections are audited (%d)"%[leg,PER_LEG,keys.size()])
		print(leg," ",", ".join(keys.map(func(key):return "%s %.2f"%[key.get_slice(" ",1),audit.audited[key]])))
	expect(audit.buried.is_empty(),"no leg ankle or plug aim point is buried or inside a foot solid: "+"; ".join(audit.buried.keys().map(func(key):return key+" "+audit.buried[key])))
	if not audit.narrow.is_empty():print("NARROW (under 15%, not failing): ",", ".join(audit.narrow))
	var failed=checks.filter(func(check):return not check.passed).size()
	print("LEG_AIM_VISIBILITY ","PASS " if failed==0 else "FAIL ",checks.size()," checks, %d aim points, %.1f s"%[audit.audited.size(),(Time.get_ticks_msec()-started)/1000.0])
	game.free()
	quit(1 if failed else 0)

## A leg's ankle flange or plug connection, once the structure it goes on is in
## place (hardware carries no collision, so its own prerequisites don't count).
func wanted(owner: String, sid: String) -> bool:
	if owner not in AUDITED.values() or not (sid.begins_with("ankle/") or sid=="main_input"):return false
	return game.model.slot_definition(owner,sid).get("requires",[]).all(func(id):return audit.pocket(owner,id) or not game.model.assemblies[owner].slots[id].is_empty())
