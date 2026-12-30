extends "res://tests/kit/stage_section.gd"
## A routine case a stage (CUE_WALKS in tools/test_inventory.py): `--walk=stage[:from:to[:state]]`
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
	if part.size()==6:
		# Two independent halves of one paired page, with an exclusive end.
		await walk_.walk(part[0],int(part[1]),int(part[2]),int(part[5]),int(part[4]))
		expect(walk_.rows.size()>=int(part[5])-int(part[4]),"All requested objectives visited")
	else:await walk_.walk(part[0],int(part[1]) if part.size()>1 else 1,int(part[2]) if part.size()>2 else 9999)
	for line in walk_.table():print(line)
	for line in walk_.faults:expect(false,line)
	expect(walk_.rows.size()>0 and walk_.saves>0,"%s: %d pages, %d objectives looked at, %d saves loaded, %d parts taken first in %d ms"%[part[0],walk_._steps().size(),walk_.rows.size(),walk_.saves,walk_.others,Time.get_ticks_msec()-began])
	# The last click can still be playing when its scene exits. Only wait for
	# active one-shots and bound the wait even if the audio driver stalls.
	var playing: Array=game.find_children("*","AudioStreamPlayer3D",true,false).filter(func(sound):
		return sound.playing and sound.stream is AudioStreamWAV and sound.stream.loop_mode==AudioStreamWAV.LOOP_DISABLED)
	var by:=Time.get_ticks_msec()+600
	while Time.get_ticks_msec()<by and playing.any(func(sound):return is_instance_valid(sound) and sound.playing):
		await process_frame
	walk_.close();game.free();game=null
