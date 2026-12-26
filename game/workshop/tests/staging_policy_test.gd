extends "res://tests/kit/harness.gd"
const Fixture=preload("res://tests/kit/model_workshop.gd")
func _initialize() -> void:call_deferred("run")
func run() -> void:
	var game=Fixture.new();root.add_child(game)
	expect(game.setup().is_empty(),"production content configures without a scene")
	var before=snapshot(game.model)
	Staging.prepare(game)
	expect(game.model.milestone("right_foot","complete"),"production staging prepares right foot")
	for owner in ["ring","forefoot","adapter","pitch","roll_drive","toe_drive","junction_box","foot"]:
		var definition: Dictionary=game.runtime.definition(owner)
		var preserved=true
		for spec in definition.slots.values():
			var uid: String=spec.get("pose_source","")
			if before.items.has(uid) and before.items[uid].owner.is_empty():preserved=preserved and game.model.items[uid]==before.items[uid]
		expect(preserved,"supplied right branch preserves intended stock for "+owner)
	var policy=preload("res://scripts/stock_policy.gd").new(game)
	var candidates: Array[Dictionary]=[{"type":"carry"},{"type":"station"},{"type":"mount"},{"type":"bin","kind":"nonexistent"}]
	expect(policy.filter_candidates(candidates)==candidates.slice(0,3),"filter retains carry/station/mount and removes empty stock")
	expect(game.model.transfer_supported_assembly("foot","foot_jig","foot_carrier").is_empty(),"the jig hands the foot to the sole support through the model")
	expect(game.model.integrity_errors().is_empty(),"staging and transfer conserve ownership")
	var fresh=preload("res://scripts/workshop_content.gd").load_workshop()
	expect(fresh.scenario==game.loaded.scenario,"content loader returns fresh unchanged source data")
	game.loaded.data.assemblies.clear()
	expect(not fresh.data.assemblies.is_empty(),"loader results do not share mutable definitions")
	var passed=checks.all(func(c):return c.passed)
	print("STAGING_POLICY ","PASS " if passed else "FAIL ",checks.size()," checks")
	game.free();quit(0 if passed else 1)
