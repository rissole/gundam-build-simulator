extends Node
## Silence behind the loading bar. The stage runner works the real machines, so
## their knocks and hums, and the finish chime, would play before the player is in.
## The master bus is muted, then put back as it was: a mute already on stays on.
const MASTER := 0
## A stopped sound fades out in the next mix, well within this.
const FADE_MSEC := 100
var _on := false
var _was_muted := false
var _until := 0

func _init() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	set_process(false)

func begin() -> void:
	set_process(false)
	if _on:return
	_on = true
	_was_muted = AudioServer.is_bus_mute(MASTER)
	AudioServer.set_bus_mute(MASTER,true)

## The player is in. What the build left playing is cut off, not let through; a
## machine that really runs starts its hum again on its next tick.
func finish() -> void:
	if not _on:return
	for kind in ["AudioStreamPlayer3D","AudioStreamPlayer"]:
		for player in get_parent().find_children("*",kind,true,false):
			if player.playing:player.stop()
	_until = Time.get_ticks_msec()+FADE_MSEC
	set_process(true)

func _process(_delta: float) -> void:
	if Time.get_ticks_msec() >= _until:_restore()

## The bus outlives this scene: leaving mid-build (a reload) gives the sound back.
func _exit_tree() -> void:_restore()

func _restore() -> void:
	set_process(false)
	if not _on:return
	_on = false
	AudioServer.set_bus_mute(MASTER,_was_muted)
