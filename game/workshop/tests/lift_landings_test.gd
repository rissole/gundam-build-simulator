extends "res://tests/kit/harness.gd"
## Approach each vacant stop under walk input. Shaft exposure is reported
## separately from the call contract until landing guards have been agreed.
var game: Node
var driver: PlayerDriver
func _initialize() -> void:run.call_deferred()
func run() -> void:
	game=await boot_workshop("foot")
	driver=PlayerDriver.new(game)
	for side in ["left","right"]:
		var lift=game.equipment.get_equipment(side+"_lift")
		for index in [1,2,0]:
			var level: float=lift.stops[index]
			var sign_x: float=lift.layout_options.door_sides[index]
			var approach: Vector3=lift.global_position+Vector3(sign_x*2.32,level+.02,0)
			var tag: String=side+" "+str(level)
			var entry: Dictionary=lift.controls().filter(func(c):return c.action=="stop"+str(index))[0]
			await driver.stage_aim(tag,entry.point,approach,6)
			expect(not is_equal_approx(lift.height,level),tag+" starts with the car elsewhere")
			driver.look_angles(sign_x*PI/2)
			driver.key(KEY_W)
			await frames(52)
			driver.key(KEY_W,false)
			var finish: Vector3=game.player.global_position
			var gap: float= sign_x*(finish.x-lift.global_position.x)
			var result := "ground" if index==0 else ("open" if level-finish.y>.5 else "held")
			print("SHAFT ",tag," ",result," ",finish," drop ",level-finish.y)
			expect(gap<2.2,tag+" walked towards the shaft")
			if index==0:expect(finish.y>=-.05,tag+" ground floor holds")
			await driver.stage_aim(tag,entry.point,approach,6)
			driver.look(entry.point)
			await frames(2)
			var hud=game.hud
			var feet: Vector3=game.player.global_position
			var prompt: String=hud.target_label.text+" "+hud.target_action_label.text
			var aimed: bool=game.target.get("node")==entry.node
			print("LANDING ",tag," ",feet," key ",entry.point," aim ",aimed," prompt ",hud.target_panel.visible," ",prompt," ",game.target.get("action"))
			expect(aimed and hud.target_panel.visible and hud.target_action.visible and hud.target_key.visible and hud.target_key.get_child(0).text=="E",tag+" offers E on the landing key")
			driver.tap(KEY_E)
			await frames(2)
			for tick in 65:
				if not lift.moving:break
				await frames(1)
			print("CALL ",tag," ",lift.height," ",lift.blocked_reason)
			expect(is_equal_approx(lift.height,level),tag+" E brings the car")
	game.free()
	var passed := checks.all(func(c):return c.passed)
	print("LIFT_LANDINGS ","PASS " if passed else "FAIL ",checks.size()," checks")
	quit(0 if passed else 1)
