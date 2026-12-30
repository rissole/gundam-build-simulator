extends "res://tests/stage_sequence_test.gd"
## The second half of the shared sequence, from the power core on.

func run() -> void:
	var game=await boot_workshop();var stages=Stages.new(game)
	var error: String=await stages.run_to(HALF)
	expect(error.is_empty(),"reaches "+HALF+": "+error)
	var all: Array=Stages.STAGES
	await sequence(game,stages,all.slice(all.find(HALF)))
