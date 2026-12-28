extends "res://tests/kit/harness.gd"
## Nothing is heard while the stage picker builds a stage, and the first machine
## the player works is heard again (playtest 2026-12-29, PT15). A player's launch:
## the loading bar, then the stage runner working the real machines. The finish
## chime never plays headless, so this plays it all through the build.
const STAGE := "foot_sole"
var CRANE_KEYS := "user://crane-keys-stage-test-%d.json"%OS.get_process_id()
var game: Node
## What played with the sound on, by player.
var heard := {}
## What played at all: the silence has to have something to hide.
var played := {}

func _initialize() -> void:call_deferred("run")

func listen() -> void:
	for kind in ["AudioStreamPlayer3D","AudioStreamPlayer"]:
		for player in game.find_children("*",kind,true,false):
			if not player.playing:continue
			played[player] = true
			if not AudioServer.is_bus_mute(0):heard[player] = true

func watch(ticks: int) -> void:
	for tick in ticks:
		await frames(1)
		listen()

## The bus opens a tenth of a second by the clock after the build, whatever the frame rate.
func until_open() -> void:
	for tick in 600:
		if not game.silence._on:return
		await process_frame
		listen()

func names(from: Dictionary) -> String:return str(from.keys().map(func(player):return str(player.get_parent().name)))

func run() -> void:
	var Workshop = load("res://scripts/workshop.gd")
	Workshop.menu_start = STAGE
	var used := FileAccess.open(CRANE_KEYS,FileAccess.WRITE);used.store_string('["W"]');used.close()
	game = instantiate_workshop(self,{"automated_test":false,"crane_keys_path":CRANE_KEYS})
	while not game.started or game.staging:
		await process_frame
		if game.staging and game.chime != null and not game.chime.playing:game.chime.play()
		listen()
	Workshop.menu_start = null
	expect(game.stage_notice.begins_with("Started at"),"the stage picker's launch builds the stage: "+game.stage_notice)
	expect(FileAccess.file_exists(CRANE_KEYS),"whoever picks a later stage still knows the crane's keys they used")
	DirAccess.remove_absolute(ProjectSettings.globalize_path(CRANE_KEYS))
	expect(played.size() > 2 and played.has(game.chime),"machines and the chime play while it builds: "+names(played))
	expect(heard.is_empty(),"none of them is heard: "+names(heard))
	expect(not game.chime.playing,"a chime still ringing at the end is cut off, not let through")
	await until_open()
	expect(not AudioServer.is_bus_mute(0),"the sound is back once the player is in")
	await watch(60)
	expect(heard.is_empty(),"and nothing left over from the build is heard: "+names(heard))
	# The player's own press sounds again.
	game.automated_test = true
	var driver = PlayerDriver.new(game)
	expect((await driver.teleport_to_crane()).is_empty() and game.equipment.get_equipment("service_crane").ride.rider() != null,"E at the crane teleporter works")
	listen()
	expect(heard.has(game.equipment.get_equipment("service_crane").ride.clunk),"and its clunk is heard: "+names(heard))
	# A mute that was on stays on; leaving mid-build gives the sound back.
	AudioServer.set_bus_mute(0,true)
	game.silence.begin();game.silence.begin();game.silence.finish()
	await until_open()
	expect(AudioServer.is_bus_mute(0),"a mute that was already on is still on after a build")
	AudioServer.set_bus_mute(0,false)
	game.silence.begin();game.free()
	expect(not AudioServer.is_bus_mute(0),"leaving in the middle of a build gives the sound back")
	var passed = checks.all(func(check):return check.passed)
	print("STAGE_SOUND ","PASS " if passed else "FAIL ",checks.size()," checks")
	quit(0 if passed else 1)
