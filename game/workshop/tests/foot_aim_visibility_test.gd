extends "res://tests/kit/harness.gd"
## Every connection on the left foot's pages can be seen from somewhere. From
## the start of the frame stage (staged save), the shared stage sequence runs
## the four foot stages, and before each connection is filled the audit
## (tests/kit/aim_visibility.gd) samples clear viewpoints around its aim point
## through the real sight check. FA-02 Phase 1 put the F10 and F15 fasteners
## inside FA-104's bounds box (review, 2026-12-22). The leg pages' ankle
## connections are leg_aim_visibility_test's (and its right-leg twin).
const Stages=preload("res://scripts/build_stages.gd")
const Audit=preload("res://tests/kit/aim_visibility.gd")
const FOOT_STAGES=["foot","actuator","foot_drives","foot_sole"]
## Buried before the FA-02 switch too, and fixed by a later phase: owner slot -> reason.
const KNOWN={}

func _initialize() -> void:call_deferred("run")

func run() -> void:
	var started:=Time.get_ticks_msec()
	var game=await boot_workshop("foot")
	var audit=Audit.new(game)
	var stages=Stages.new(game);stages.observer=audit
	for stage in FOOT_STAGES:
		var error: String=stages.complete(stage)
		expect(error.is_empty(),stage+" completes with every connection audited: "+error)
		if not error.is_empty():break
		await process_frame
	expect(audit.audited.size()>600,"the foot pages' connections are audited (%d)"%audit.audited.size())
	var unexpected: Array=audit.buried.keys().filter(func(key):return not KNOWN.has(key))
	expect(unexpected.is_empty(),"no foot aim point is buried (seen from under %d%% of clear viewpoints): %s"%[int(Audit.BURIED*100),"; ".join(unexpected.map(func(key):return key+" "+audit.buried[key]))])
	var cleared: Array=KNOWN.keys().filter(func(key):return not audit.buried.has(key))
	expect(cleared.is_empty(),"known buried aim points that are now visible (or gone) leave KNOWN: "+str(cleared))
	if not audit.narrow.is_empty():print("NARROW (under 15%, not failing): ",", ".join(audit.narrow))
	var failed=checks.filter(func(check):return not check.passed).size()
	print("FOOT_AIM_VISIBILITY ","PASS " if failed==0 else "FAIL ",checks.size()," checks, %d aim points, %.1f s"%[audit.audited.size(),(Time.get_ticks_msec()-started)/1000.0])
	game.free()
	quit(1 if failed else 0)
