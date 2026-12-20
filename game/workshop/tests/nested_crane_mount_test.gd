extends "res://tests/kit/harness.gd"
## Nested crane mounts on synthetic definitions: a crane-supported child is
## seated into a slot of an assembly that is itself mounted (cradle → yoke →
## body on its rig), worked on there, and lifted back off, through the same
## model and runtime calls the service crane makes (install_supported,
## runtime.mount, undo_supported). Mounted access is authored once on each
## child definition (`access_policy: mounted`).
const ServiceCrane = preload("res://scripts/service_crane.gd")

class Fixture extends Node3D:
	var model := AssemblyModel.new()
	var runtime: AssemblyRuntime

func definitions() -> Dictionary:
	var crane_slot := func(child: String, at: Array) -> Dictionary:
		return {"assembly":child,"milestone":"prepared","support_required":true,"source_supports":["crane_rigging"],"undo_requires_support":"crane_rigging","snap_position":at}
	return {"version":1,"parts":{
		"body_frame":{"family":"BODY","title":"Body frame","carry_class":"equipment"},
		"yoke":{"family":"YOKE","title":"Yoke","carry_class":"equipment"},
		"cradle":{"family":"CRADLE","title":"Cradle","carry_class":"equipment"},
		"bolt":{"family":"BOLT","title":"Bolt","carry_class":"pocket"},
		"plate":{"family":"PLATE","title":"Plate","carry_class":"hand"}},
		"assemblies":{
			"body":{"root_slot":"root","carry_class":"equipment","work_locations":["support"],"slots":{
				"root":{"accepts":"body_frame","pose_source":"body_frame"},
				"yoke":crane_slot.call("yoke",[0,1,0])},"milestones":{"built":["root","yoke"]}},
			"yoke":{"root_slot":"root","carry_class":"equipment","access_policy":"mounted","work_locations":["support"],"slots":{
				"root":{"accepts":"yoke","pose_source":"yoke"},
				"cradle":crane_slot.call("cradle",[0,.5,.2]),
				"bolt":{"accepts":"bolt","requires":["cradle"]}},"milestones":{"prepared":["root"]}},
			"cradle":{"root_slot":"root","carry_class":"equipment","access_policy":"mounted","work_locations":["support"],"slots":{
				"root":{"accepts":"cradle","pose_source":"cradle"},
				"plate":{"accepts":"plate"}},"milestones":{"prepared":["root"]}}}}

func scenario() -> Dictionary:
	return {"version":1,"parts":[
		{"instance_id":"body_1","kind":"body_frame"},{"instance_id":"yoke_1","kind":"yoke"},
		{"instance_id":"cradle_1","kind":"cradle"},{"instance_id":"bolt_1","kind":"bolt"},
		{"instance_id":"plate_1","kind":"plate"}],
		"builds":[
			{"id":"body","definition":"body","base":"body_1","location":"support:rig"},
			{"id":"yoke","definition":"yoke","base":"yoke_1","location":"support:yoke_rack"},
			{"id":"cradle","definition":"cradle","base":"cradle_1","location":"support:cradle_rack"}],
		"parents":[],
		"supports":{"rig":{"assemblies":["body"]},"yoke_rack":{"assemblies":["yoke"]},"cradle_rack":{"assemblies":["cradle"]},"crane_rigging":{"assemblies":["yoke","cradle"]}}}

func _initialize() -> void:call_deferred("run")

## The crane's seat: hook support → slot, then the scene mount.
func seat(game: Fixture, owner: String, sid: String, child: String, rack: String) -> bool:
	var error: String = game.model.transfer_supported_assembly(child,rack,"crane_rigging")
	if not error.is_empty():
		push_error(error);return false
	var result: Dictionary = game.model.install_supported(owner,sid,child,"crane_rigging")
	if not result.ok:
		push_error(str(result));return false
	game.runtime.mount(owner,sid,child)
	return true

func run() -> void:
	var game := Fixture.new();root.add_child(game)
	expect(game.model.configure(definitions(),scenario()).is_empty(),"nested crane definitions validate")
	var sources := {}
	for id in ["body_frame","yoke","cradle"]:sources[id] = {"mesh":BoxMesh.new(),"transform":Transform3D.IDENTITY}
	game.runtime = AssemblyRuntime.new(game.model,sources)
	for owner in ["body","yoke","cradle"]:
		var node := StaticBody3D.new();node.name = owner.capitalize();game.add_child(node)
		game.runtime.register_node(owner,node)
	game.runtime.node("body").position = Vector3(2,0,0)
	game.runtime.node("body").rotation = Vector3(0,.4,0)

	expect(seat(game,"body","yoke","yoke","yoke_rack"),"the crane seats the yoke on the body on its rig")
	expect(game.model.assembly_access_error("yoke","cradle").is_empty(),"a mounted child's definition-level mounted policy opens its slots")
	expect(seat(game,"yoke","cradle","cradle","cradle_rack"),"the crane seats the cradle into the mounted yoke")
	expect(game.model.top_level("cradle") == "body" and game.model.assemblies.cradle.parent == "yoke","the cradle is two mounts deep under the body")
	expect(game.runtime.node("cradle").get_parent() == game.runtime.node("yoke") and game.runtime.node("cradle").global_transform.is_equal_approx(game.runtime.slot_pose("yoke","cradle")),"the scene mount follows the nested slot pose")
	var members: Array[String] = game.runtime.descendants("body")
	expect(members.size() == 3 and members[1] == "yoke" and members[2] == "cradle","the body's compound covers every nested frame")
	var crane = ServiceCrane.new()
	crane.game = game
	crane.config = {"spec":{}}
	crane.load_owner = "yoke"
	expect(crane.receiver_mating_body() == game.runtime.node("yoke"),"by default a nested delivery exempts only its receiving owner, never the whole robot")
	crane.config = {"spec":{"mate_top_level":true}}
	expect(crane.receiver_mating_body() == game.runtime.node("body"),"a route opts in to mating with the top-level compound near the receiver")
	crane.config = {"spec":{}}
	crane.load_owner = "body"
	expect(crane.receiver_mating_body() == game.runtime.node("body"),"a top-level receiver is its own mating body")
	crane.free()

	# Work inside the nested children while the crane seat holds.
	game.model.transfer("bolt","bin","pocket","bolt_1")
	expect(game.model.install("yoke","bolt","bolt_1").ok,"a part fits the mounted yoke after its cradle")
	expect(game.model.carry_item("plate_1").is_empty() and game.model.install("cradle","plate","plate_1").ok,"a part fits the cradle two mounts deep")
	expect(game.model.undo("cradle").ok,"two-deep mounted work reverses under the same definition policy")
	expect(not game.model.undo_supported("yoke","crane_rigging").ok,"the bolt keeps the cradle seated")
	expect(game.model.undo("yoke").ok,"the yoke's own hardware comes out first")
	var lift: Dictionary = game.model.undo_supported("yoke","crane_rigging")
	expect(lift.ok and game.model.assemblies.cradle.location == "support:crane_rigging" and game.model.assemblies.cradle.parent.is_empty(),"the crane lifts the cradle back off the mounted yoke")
	var reject: Dictionary = game.model.undo("yoke")
	expect(not reject.ok,"the emptied yoke has nothing left to undo")
	var strict := definitions()
	strict.assemblies.yoke.erase("access_policy")
	var model := AssemblyModel.new()
	model.configure(strict,scenario())
	model.transfer_supported_assembly("yoke","yoke_rack","crane_rigging")
	model.install_supported("body","yoke","yoke","crane_rigging")
	model.transfer_supported_assembly("cradle","cradle_rack","crane_rigging")
	expect(not model.install_supported("yoke","cradle","cradle","crane_rigging").ok,"without mounted access a mounted child stays closed")
	game.queue_free()
	await process_frame
	finish()

func finish() -> void:
	print("NESTED_CRANE_MOUNT ","PASS " if checks.all(func(c):return c.passed) else "FAIL ",checks.size()," checks")
	quit(0 if checks.all(func(c):return c.passed) else 1)
