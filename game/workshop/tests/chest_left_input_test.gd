extends "res://tests/kit/stage_section.gd"
## One supplied sequence for both sets of stock. The right-side input
## cases exercise the individual movements. Exercise the new screw grip
## on the second motor here, without replaying the crane flights.

func run() -> void:
	game = await boot_workshop()
	stages = Stages.new(game)
	for side in ["","left_"]:
		if not await build(side):break
	var ok := checks.all(func(c):return c.passed)
	print("CHEST_LEFT ", "PASS" if ok else "FAIL", " ",checks.size()," checks")
	quit(0 if ok else 1)

func build(side: String) -> bool:
	var fork = game.equipment.get_equipment(side+"socket_fork")
	var drive = game.equipment.get_equipment(side+"hub_drive")
	var motor: String = drive.ID
	var issue: String = game.automation.suspend_at_station(motor,"prep4")
	expect(issue.is_empty(),motor+" on D "+issue)
	if not issue.is_empty():return false
	for page in game.runtime.definition(motor).manual:
		for row in page.objectives:
			if row.op=="fit":Staging.fill(game,motor,row.slots)
			elif row.command.begins_with("run_"):
				expect(not drive.controls().is_empty(),"grip "+row.command)
				drive.drag(row.command,Vector2(80,0))
				expect(drive.stroke>0 and drive.validate(drive.capture()).is_empty(),"part turn "+row.command)
				drive.drag(row.command,Vector2(80,0))
			else:drive.work(motor,row.command)
	expect(drive._done("power"),motor+" powered")
	for method in ["_shoulder_joint","_finish_cup","_bearing","_ring_halves"]:
		issue = stages.call(method,side)
		expect(issue.is_empty(),side+method+" "+issue+" next "+fork._next())
		if not issue.is_empty():return false
	issue = stages._socket_pages(31,47,side)
	expect(issue.is_empty(),side+"socket "+issue)
	await frames(3)
	expect(fork._done("collar") and fork.validate(fork.capture()).is_empty(),side+"socket secured")
	expect(game.model.assemblies[motor].parent==fork.ID and game.model.assemblies[side+"chest_cup"].parent==fork.ID,"motor and cup on "+fork.ID)
	for half in [fork.trial.A,fork.trial.B]:
		expect(game.model.assemblies[half].location=="support:"+half+"_saddle",half+" retained")
	return issue.is_empty()
