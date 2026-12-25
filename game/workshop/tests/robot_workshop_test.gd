extends "res://tests/kit/harness.gd"
## The single robot workshop: the left foot is built frame-up on the foot jig at
## dispatch, its kit and bench interludes a short walk away in the Foot Bay,
## then the structure continues. Mechanical checks only; walking, reach and
## visibility in the hangar are the user's playtest.
const Stages=preload("res://scripts/build_stages.gd")
const World=preload("res://scripts/workshop_world.gd")
## "A short walk" from the jig panel, metres in plan.
const KIT_WALK=10.0

func _initialize() -> void:call_deferred("run")

func plan_distance(a: Vector3, b: Vector3) -> float:return Vector2(a.x,a.z).distance_to(Vector2(b.x,b.z))

func run() -> void:
	expect(Stages.stage_flag(["--stage=actuator"])=="actuator" and Stages.stage_flag([]).is_empty(),"--stage chooses a later start")
	expect(Stages.ALL.has("foot") and Stages.ALL.back()=="complete","stages run from the foot build to the complete structure")

	var game=await boot_workshop("foot");var stages=Stages.new(game)
	var jig=game.equipment.get_equipment("foot_jig");var carrier=game.equipment.get_equipment("foot_carrier")
	expect(game.model.assemblies.foot.location=="support:foot_jig" and game.runtime.node("foot").global_transform.is_equal_approx(World.foot_jig_home()),"the unbuilt left foot sits on the jig at the sole support's handover pose")
	expect(jig!=null and carrier.park==1.0 and not jig.rear_clamps_closed and jig.roll_stop()=="0" and jig.prop_stop()=="retracted" and jig.carriage_stop()=="build","the jig starts open and upright over the parked sole support")
	var pieces: Dictionary=game.leg_layout.blockout.pieces
	expect(not pieces.keys().any(func(id):return id.begins_with("foot_store_")),"the Foot Bay turning fixture and its left store are gone")
	var stand: Node=game.equipment.get_equipment("sole_pallets").find_child("RightFootStoreStand",true,false)
	expect(pieces.keys().filter(func(id):return id.begins_with("right_foot_store_")).all(func(id):return pieces[id].body.collision_layer==1) and stand!=null and stand.is_visible_in_tree(),"right foot store is unchanged: the same solids, drawn as its stand")
	expect(["ring","forefoot","adapter","pitch","roll_drive","toe_drive","junction_box"].all(func(owner):return game.model.assemblies[owner].parent.is_empty()),"the foot's subassemblies start unbuilt")
	expect(game.model.milestone("right_foot","complete"),"right foot is still supplied complete")
	expect(str(game.manual_progress.tracked().get("title",""))=="Outer rear rail","the first foot-frame step is tracked first")
	expect(stages.stage_errors("foot").is_empty(),"fresh game starts at the foot stage: "+str(stages.stage_errors("foot")))
	expect(not game.journey.undo_locked("roll_drive") and game.journey.undo_locked("right_pad_1"),"player-built foot work can be undone; the supplied right foot cannot")
	expect(jig.action_error("clamps")=="Lay both rear rails first.","the rear clamps name one reason before the rails are laid")

	# The kit stands in the parts hall's foot aisles (reorganise 2026-12-22:
	# one parts hall); the bench interludes are a short walk from the jig panel.
	var panel: Vector3=AssemblyRuntime.vec(game.leg_layout.layout().foot_jig.panel)
	var families: Array=JSON.parse_string(FileAccess.get_file_as_string("res://assets/foot-build-content.json")).kit.map(func(k):return k.family)
	var kit: Array=families.map(func(f):return game.bins.get(game.storage.by_family.get(f,""))).filter(func(bin):return bin!=null)
	var stray: Array=kit.filter(func(bin):return bin.get_meta("section","") not in ["foot_1","foot_2","fasteners"]).map(func(bin):return str(bin.get_meta("bin_kind")))
	expect(kit.size()>=90 and stray.is_empty(),"every foot kit bin stands in the hall's foot aisles, or in the hardware bank at their mouth: %s"%str(stray))
	for station in ["prep7","prep8","prep9","prep10"]:
		expect(game.stations.has(station) and plan_distance(game.stations[station].global_position,panel)<=KIT_WALK,station+" stands beside the jig")
	for build in ["roll_drive","toe_drive","junction_box","adapter"]:
		expect(plan_distance(game.runtime.node(build).global_position,panel)<=KIT_WALK,build+" starts a short walk from the jig")
	game.free();await frames(2)

	game=await boot_workshop()
	expect((await game.run_stage("actuator")).is_empty(),"the actuator stage supplies the foot frame and its cradle")
	expect(game.model.milestone("foot","cradle_secured") and game.model.assemblies.ring.parent.is_empty() and game.model.assemblies.pitch.parent.is_empty(),"the ring and pitch actuator are left to build")
	game.free();await frames(2)
	game=await boot_workshop()
	expect((await game.run_stage("left_leg_dock")).is_empty(),"later stages build the foot on the jig and drive it to the leg")
	jig=game.equipment.get_equipment("foot_jig")
	expect(game.model.assemblies.foot.parent=="left_leg" and not jig.foot_on_jig() and jig.beams_stop()=="up","the foot rides the left leg; the empty cradle's clamp beams stand up")
	game.free();await frames(2)

	var passed=checks.all(func(check):return check.passed)
	print("ROBOT_WORKSHOP ","PASS " if passed else "FAIL ",checks.size()," checks")
	quit(0 if passed else 1)
