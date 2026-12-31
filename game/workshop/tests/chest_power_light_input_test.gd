extends "res://tests/chest_power_service_input_test.gd"
func named() -> String:return "CHEST_POWER_LIGHT_INPUT"
func pages() -> Array:return ["First light"]

func run() -> void:
	started=Time.get_ticks_msec()
	adopt(await boot_workshop(stage()))
	prepare()
	await frames(6)
	var gauge: Node=game.equipment.get_equipment("dock_gauge")
	for key in gauge.POWER:
		var entries: Array=gauge.controls()
		expect(gauge.current==key and not entries.is_empty(),"control for "+key)
		if entries.is_empty():break
		var reached:=await aim_from_floor(key,func():return entries[0].point,func():return target().get("controller")==gauge and game.targeting.offered_key=="Hold E")
		expect(reached,"reach "+key+" "+shown())
		if not reached:break
		driver.key(KEY_E)
		await frames(3)
		var motion:=Vector2.UP*300 if key=="feed" else Vector2.DOWN*300 if key=="withdraw" else Vector2.DOWN*70
		await move_mouse(motion*.5)
		expect(is_equal_approx(gauge.progress,.5) and gauge.in_dock(),"half stroke holds lift")
		await move_mouse(motion*.51)
		driver.key(KEY_E,false)
		await frames(4)
		if key.begins_with("breaker"):
			var n:=int(key.right(1))
			expect(gauge.buttons.filter(func(b):return b.material_override.emission_enabled).size()==n,"one more breaker lit")
			expect(gauge.lamp.material_override.emission_enabled==(n==3),"rear lamp needs all three")
	# The gauge comes back for the air test, once the roof is on.
	expect(gauge.current=="air_in" and gauge.controls().is_empty() and not gauge.visible and not gauge.in_dock(),"gauge out and away until the air test")
	expect(not gauge.lamp.material_override.emission_enabled and not gauge.buttons.any(func(b):return b.material_override.emission_enabled),"lamps dark")
	finish(named())
