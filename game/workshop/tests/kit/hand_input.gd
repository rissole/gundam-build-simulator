extends RefCounted
## Both the isolated bench and the manual walk use these desktop events.
## The caller aims first and proves completion afterwards.
const Motion = preload("res://scripts/hand_motion.gd")
const Driver = preload("res://tests/kit/player_driver.gd")

static func perform(driver: Driver, row: Dictionary, axis := Vector2.ZERO, slot_turns := 0.0) -> void:
	match Motion.input_for(row):
		"spin":
			driver.key(KEY_E)
			await driver.frames(2)
			var turns := slot_turns if row.turns is String else float(row.turns)
			await driver.circle(turns+.125)
			driver.key(KEY_E,false)
		"drag":
			var steps := 1 if row.has("trigger") else 14
			var by := Motion.direction(row,axis)*float(row.get("pixels",row.get("trigger",0)))*1.05
			driver.click()
			await driver.frames(1)
			for step in steps:
				var event := InputEventMouseMotion.new()
				event.relative = by/steps
				driver.game.automation.send(event)
				await driver.frames(1)
			if row.has("rate"):await driver.frames(ceili(Engine.physics_ticks_per_second/float(row.rate)))
			driver.click(MOUSE_BUTTON_LEFT,false,false)
		"click":driver.tap(KEY_E)
	await driver.frames(3)
