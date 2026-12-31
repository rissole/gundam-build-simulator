extends "res://tests/kit/stage_section.gd"
## CUE_WALKS uses stage[:from:to[:state[:first_row:end_row]]]. Row intervals are zero-based, end exclusive. Each run
## walks the stage's manual pages (manual_walk.gd) from its staged save, or from the save of
## `state`, partway through it (stage_recipes.gd). Prints a line an objective (CUE); every
## fault fails the case.
const Walk=preload("res://tests/kit/manual_walk.gd")
func run() -> void:
	for argument in OS.get_cmdline_user_args():
		if argument.begins_with("--walk="):await walk(argument.trim_prefix("--walk=").split(":"))
	var failed: int=checks.filter(func(check):return not check.passed).size()
	print("CUE_WALK ","PASS " if failed==0 and checks.size()>1 else "FAIL ",checks.size()," checks, ",failed," failed")
	quit(0 if failed==0 and checks.size()>1 else 1)

func walk(part: PackedStringArray) -> void:
	if not await start(part[3] if part.size()>3 else part[0]):return
	var began:=Time.get_ticks_msec()
	var walk_=Walk.new(game)
	# Not "chest_neck_walls": its cover is wound from below, where the walk finds no footing yet; chest_neck_cover_input_test does it by hand.
	walk_.drive_hands = part[0] in ["chest_neck","cockpit_seat","cockpit_pedals"]
	var stop := int(part[5]) if part.size()>5 else 9999
	var start := int(part[4]) if part.size()>4 else 0
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--rows="):
			var span := arg.trim_prefix("--rows=").split(":")
			start = int(span[0])
			stop = int(span[1])
	await walk_.walk(part[0],int(part[1]) if part.size()>1 else 1,int(part[2]) if part.size()>2 else 9999,stop,start)
	if stop<9999 and part[0]=="head_skull":expect(walk_.rows.size()>=stop-start,"All requested objectives visited")
	for line in walk_.table():print(line)
	for line in walk_.faults:expect(false,line)
	print("CLOCK ",", ".join(walk_.clock.keys().map(func(part_):return "%s %d ms"%[part_,walk_.clock[part_]/1000])))
	expect(walk_.rows.size()>0 and walk_.saves>0,"%s: %d pages, %d objectives looked at, %d saves loaded, %d parts taken first in %d ms"%[part[0],walk_._steps().size(),walk_.rows.size(),walk_.saves,walk_.others,Time.get_ticks_msec()-began])
	# The last click can still be playing when its scene exits. Only wait for
	# active one-shots and bound the wait even if the audio driver stalls.
	var playing: Array=game.find_children("*","AudioStreamPlayer3D",true,false).filter(func(sound):
		return sound.playing and sound.stream is AudioStreamWAV and sound.stream.loop_mode==AudioStreamWAV.LOOP_DISABLED)
	var by:=Time.get_ticks_msec()+600
	while Time.get_ticks_msec()<by and playing.any(func(sound):return is_instance_valid(sound) and sound.playing):
		await process_frame
	walk_.close();game.free();game=null
