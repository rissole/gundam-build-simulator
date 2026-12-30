extends "res://tests/kit/crane_ride_section.gd"
## The crane's key caps by real input (playtest 2026-12-29, PT9): all six on the
## first ride, each gone once it has moved the crane, the rest back on the next
## ride, none ever again. The hip's trip; the hook is placed over its pickup.
var KEPT := "user://crane-keys-test-%d.json"%OS.get_process_id()
const Keys := preload("res://scripts/crane_keys.gd")
## The deck this high, the hip hangs clear of its rig and can go sideways.
const CLEAR := 7.0

func run() -> void:
	summary_label="CRANE_KEYS"
	evidence="res://verification/crane-keys.json"
	evidence_scope="real keys and mouse on the hip's trip; the hook placed over its pickup; positions on the 1440x900 screen, not looks"
	if not await start("pelvis"):finish();return
	bind();driver=PlayerDriver.new(game)
	await frames(2)
	expect(game.crane_keys_path.is_empty(),"a test never writes the player's own file")
	game.crane_keys_path=KEPT
	var error: String=await driver.teleport_to_crane()
	expect(error.is_empty() and ride.rider()!=null and ride.controls_ui.keys==null,"on the platform, nothing shows before the controls are taken: "+error)
	await take_controls()
	expect(shown()=="W A S D Space C","the first ride shows every key: "+shown())
	screen("aimed at Operate")
	# On the floor C can't lower: it has taught nothing.
	await hold_key(KEY_C,20)
	expect(shown()=="W A S D Space C","C on the floor moves nothing and stays: "+shown())
	await over_the_pickup()
	await until(KEY_C,func():return ride.docked())
	expect(ride.docked() and shown()=="W A S D Space","C lowered the hook onto the hip, so its cap is gone: "+shown())
	await hold_key(KEY_SPACE,20,false)
	expect(ride.blocked_reason=="Engage the magnets" and ride.controls_ui.panel.visible and shown()=="W A S D Space","a refused Space stays: "+ride.blocked_reason+" "+shown())
	screen("with a refusal up")
	driver.key(KEY_SPACE,false)
	# Let go halfway: the rest is there on the next ride.
	driver.tap(KEY_Q);await frames(2)
	expect(not ride.controls_ui.is_open and not ride.controls_ui.keys.visible,"letting go of the crane takes the caps away")
	await take_controls()
	expect(shown()=="W A S D Space","the next ride shows the keys that are left: "+shown())
	driver.look(ride.magnets_cap.global_position);driver.tap(KEY_E);await frames(2)
	await until(KEY_SPACE,func():return ride.phase=="fly" and ride._deck_world().y>CLEAR)
	expect(shown()=="W A S D","Space lifted the hip, so its cap is gone: "+shown())
	expect(ride.controls_ui.keys.groups[1][0].modulate.a<.01,"and the panel of the two with it")
	var left := "W A S D"
	for code in [KEY_S,KEY_W,KEY_A,KEY_D]:
		var from: Vector3=crane._beam_pose().origin
		await hold_key(code,50)
		left=" ".join(Array(left.split(" ")).filter(func(letter):return letter!=Keys.LETTERS[code]))
		expect(shown()==left and crane._beam_pose().origin.distance_to(from)>.1,Keys.LETTERS[code]+" moved the crane, so only its cap goes: "+shown())
	driver.tap(KEY_Q);await frames(2)
	await take_controls()
	expect(ride.controls_ui.is_open and not ride.controls_ui.keys.visible,"with every key used, the next ride shows none")
	var view: float=game.camera.fov
	for i in 3:driver.wheel(false)
	expect(game.camera.fov<view-4.0 and ride.controls_ui.is_open,"the wheel zooms while driving the crane: "+str(view-game.camera.fov))
	for i in 3:driver.wheel(true)
	driver.tap(KEY_Q);await frames(2)
	# Another launch reads the same file. A new player starts without it (orientation_test).
	var again := Keys.new();root.add_child(again);again.setup(game.hud,KEPT);again.begin()
	expect(again.done() and not again.visible,"nor does the next launch")
	again.free()
	var spoilt := FileAccess.open(KEPT,FileAccess.WRITE);spoilt.store_string("{not json");spoilt.close()
	again=Keys.new();root.add_child(again);again.setup(game.hud,KEPT);again.begin()
	expect(again.visible and not again.done(),"a spoilt file only teaches the keys again")
	again.free()
	ride.controls_ui.teach_again()
	await take_controls()
	expect(shown()=="W A S D Space C" and not FileAccess.file_exists(KEPT),"a new player's first ride shows every key: "+shown())
	finish()

func take_controls() -> void:
	driver.look(ride.operate_cap.global_position);driver.tap(KEY_E);await frames(3)
	expect(ride.controls_ui.is_open,"E at Operate takes the controls")

## The caps a player sees now, in the keyboard's order.
func shown() -> String:
	var keys: Control=ride.controls_ui.keys
	var letters: Array=[]
	for code in Keys.LETTERS:
		if keys.visible and keys.caps[code].is_visible_in_tree() and keys.caps[code].modulate.a>.5:letters.append(Keys.LETTERS[code])
	return " ".join(letters)

func hold_key(code: Key, count: int, let_go: bool = true) -> void:
	driver.key(code);await frames(count)
	if let_go:driver.key(code,false)
	await frames(30)

func until(code: Key, reached: Callable, limit: int = 900) -> void:
	driver.key(code)
	for tick in limit:
		if reached.call():break
		await frames(1)
	driver.key(code,false);await frames(30)

func over_the_pickup() -> void:
	var stood: Vector3=game.player.global_position-ride._deck_world()
	ride.hook=ride._pickup_beam().origin+Vector3.UP*.5
	ride.velocity=Vector3.ZERO;crane._refresh();ride._pose()
	game.player.global_position=ride._deck_world()+stood;game.player.velocity=Vector3.ZERO;await frames(3)
	if not ride.controls_ui.is_open:await take_controls()

## The caps keep clear of what else is on the screen, all of it on.
func screen(when: String) -> void:
	var hud: CanvasLayer=game.hud
	var caps: Rect2=ride.controls_ui.keys.get_global_rect()
	var toast: Control=hud.toast_panel
	hud.toast_label.text="Move the parts trolley off the Heavy Module Bay first, then lower the crane."
	toast.visible=true;toast.size=Vector2(500,0)
	var others := {"crosshair":hud.crosshair,"refusal line":ride.controls_ui.panel,"step panel":hud.manual,"toast":toast,"pockets":hud.action_bar,"held part":hud.pocket_bar.carry_panel}
	if hud.target_panel.visible:others["prompt"]=hud.target_panel
	for what in others:
		var rect: Rect2=others[what].get_global_rect()
		expect(not caps.intersects(rect),"the caps clear the %s %s: %s, %s"%[what,when,str(caps),str(rect)])
	expect(hud.root.get_rect().encloses(caps) and absf(caps.get_center().x-hud.root.size.x/2)<2.0,"and stand in the middle of the screen: "+str(hud.root.size))
	toast.visible=hud.toast_time>0
