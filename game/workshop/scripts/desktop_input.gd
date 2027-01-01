extends RefCounted
## Desktop key and mouse dispatch. While a modal handler is open it receives
## every event and walking is suppressed. A blocking modal (a menu or panel)
## also suppresses look, targeting, prompts, manual cues and world actions. A
## drive mode declares `world_interactive = true`: the world stays live under it
## and E operates the aimed control whose prompt offers E before the modal sees
## the key, so drive keys stay held while a switch is pressed.
var game: Node
var _modals: Array[Object] = []
const Refusal = preload("res://scripts/refusal.gd")
const EquipmentButton = preload("res://scripts/equipment_button.gd")
var _held_control: Dictionary = {}
var _interact_held = false
var _drag := {}
var _sweep := ""
var _last_swept := ""

## Keep a held click on the same authored run. Each new seat still needs
## the player to aim, reach it and have the correct fastener in a pocket.
func _sweep_target() -> String:
	var t: Dictionary = game.target
	if t.get("type")!="component":return ""
	return game.model.slot_definition(t.owner,t.sid).get("sweep","")

func _follow_run() -> void:
	if _sweep.is_empty():return
	if not game.automated_test and not Input.is_mouse_button_pressed(MOUSE_BUTTON_LEFT):
		_sweep = ""
		return
	if _sweep_target()!=_sweep or game.target.sid==_last_swept:return
	var kind: String = game.model.slot_definition(game.target.owner,game.target.sid).accepts
	if game.model.selected_kind()!=kind or not game.components.access().is_empty():return
	_last_swept = game.target.sid
	game.components.attach()

var _turn := ""
## While a click or a press of E acts on the thing aimed at: a refusal gives the reason a look kept back (hud.gd toast()).
var pressing := false
## After a spin that ended in hand: seconds its leftover pull is kept from the
## view, and its way (1 down the screen, -1 up).
const PULL_SETTLE = .2
var _pull_left := 0.0
var _pull_way := 0
## Zoom: camera degrees a mouse notch, and the narrowest and widest view.
const ZOOM_STEP = 5.0
const ZOOM_RANGE = [42.0,85.0]
## A wheel event this long after the last one starts a new scroll, and counts for
## at least this much of a notch: a slow mouse notch in Chrome on a Mac is 4 pixels.
const SCROLL_REST_MSEC = 150
const SCROLL_FIRST = .4
## Whether a wheel event says how far it scrolled. The browser sends a trackpad's
## every small scroll as a wheel press; on a Mac's desktop only a mouse sends those.
var sized_wheel := not OS.has_feature("macos")
var _scrolled_msec := -SCROLL_REST_MSEC
# Browser pointer lock. Only menus free the mouse; see watch_pointer_lock().
var _lock_wanted := false
var _lock_held := false
var _unlocked_time := 0.0

func _init(workshop: Node) -> void:
	game = workshop

## A modal handler implements `handle_modal_input(event: InputEvent)`. Opening
## another modal over a drive mode leaves the drive first.
func push_modal(handler: Object) -> void:
	release_control()
	for open in _modals.duplicate():
		if open!=handler and is_instance_valid(open) and _interactive(open) and open.has_method("shut"):open.shut()
	if not _modals.has(handler):_modals.append(handler)

func pop_modal(handler: Object) -> void:
	_modals.erase(handler)

## Machines carrying the view can restrict interaction and save the exit view.
func accepts_target(candidate: Dictionary) -> bool:
	for handler in _modals:
		if is_instance_valid(handler) and handler.has_method("accepts_target") and not handler.accepts_target(candidate):return false
	return true

func exit_view() -> Transform3D:
	for handler in _modals:
		if is_instance_valid(handler) and handler.has_method("exit_view"):return handler.exit_view()
	return game.camera.transform

func modal_active() -> bool:
	for handler in _modals.duplicate():
		if not is_instance_valid(handler):_modals.erase(handler)
	return not _modals.is_empty()

## Paused, or a modal that is not a drive mode is open: the world takes no aim,
## prompts, cues or actions.
func world_blocked() -> bool:
	if game.paused:return true
	for handler in _modals.duplicate():
		if not is_instance_valid(handler):_modals.erase(handler)
		elif not _interactive(handler):return true
	return false

static func _interactive(handler: Object) -> bool:
	return handler.get("world_interactive") == true

## Every mouse-mode change goes through here so the browser watch knows
## whether the game is in a menu (free cursor) or in play (pointer lock).
func capture_mouse(captured: bool) -> void:
	_lock_wanted = captured
	_lock_held = false
	_unlocked_time = 0.0
	Input.mouse_mode = Input.MOUSE_MODE_CAPTURED if captured else Input.MOUSE_MODE_VISIBLE

func _web_pointer() -> bool:
	return OS.has_feature("web") and not game.automated_test

## In play but the browser has not granted the lock: it refuses a lock not
## requested from a click (an Esc resume), and the cursor then moves freely.
func pointer_waiting() -> bool:
	return _web_pointer() and _lock_wanted and Input.mouse_mode != Input.MOUSE_MODE_CAPTURED

## Browsers drop pointer lock themselves on Esc or a tab switch without passing
## the key on, which left look steering behind a visible cursor. A lost lock
## acts as Esc (pause menu); until it is granted again the crosshair hides and
## mouse look stops, and the next click asks for it.
func watch_pointer_lock(delta: float) -> void:
	if not _web_pointer() or not _lock_wanted or not game.started or game.paused:return
	var locked = Input.mouse_mode == Input.MOUSE_MODE_CAPTURED
	if game.hud:game.hud.crosshair.visible = locked
	if locked:
		_lock_held = true
		_unlocked_time = 0.0
		return
	if not _lock_held:return
	# Short grace: if the browser does deliver Esc, its own pause wins.
	_unlocked_time += delta
	if _unlocked_time < 0.2:return
	_lock_held = false
	_end_turn()
	var esc = InputEventKey.new()
	esc.physical_keycode = KEY_ESCAPE
	esc.pressed = true
	handle(esc)

## Called before equipment physics so releasing never leaves one extra jog tick.
func physics(delta: float) -> void:
	watch_pointer_lock(delta)
	_pull_left = maxf(0.0,_pull_left-delta)
	# GUI controls may consume key-up before _unhandled_input sees it.
	if not game.automated_test and _interact_held and not Input.is_physical_key_pressed(KEY_E):
		_interact_held = false
		_release_interact()
	if not game.started or world_blocked():
		release_control()
		return
	if not _turn.is_empty():_keep_turning()
	if dragging():
		# A wheel's spin ends with E; it also keeps its hold handler ticking.
		if _drag.has("key"):
			if not game.automated_test and not Input.is_physical_key_pressed(_drag.key):
				release_control()
				return
		else:
			if not game.automated_test and not Input.is_mouse_button_pressed(_drag.button):
				_end_drag()
			return
	if _held_control.is_empty():return
	if not is_instance_valid(_held_control.node) or not _held_control.handler.is_valid():
		release_control()
		return
	_held_control.handler.call(true,delta)

## The control E is holding, for cues that should rest while it is in hand.
func held_control() -> Dictionary:return _held_control

## E holds a control you stand still at (a hand chain, a drive bar): its keys are W and S,
## and the mouse still looks.
func standing() -> bool:return bool(_held_control.get("stands",false))

func release_control() -> void:
	_sweep = ""
	_end_drag()
	_end_turn()
	_release_interact()

func _release_interact() -> void:
	var previous = _held_control
	_held_control = {}
	if _drag.has("key"):_end_drag()
	if not previous.is_empty() and previous.handler.is_valid():previous.handler.call(false,0.0)

func handle(event: InputEvent) -> void:
	if event is InputEventMouseButton and not event.pressed and event.button_index==MOUSE_BUTTON_LEFT:_sweep = ""
	# Track E before any menu consumes it. Closing a menu while E is still down
	# must not reacquire a control; only release followed by a fresh press can.
	var fresh_interact = false
	if event is InputEventKey and event.physical_keycode == KEY_E:
		fresh_interact = event.pressed and not event.echo and not _interact_held
		_interact_held = event.pressed
		if not event.pressed:_release_interact()
	if event is InputEventKey and event.physical_keycode == KEY_R and not event.pressed and not _turn.is_empty():
		_end_turn()
		return
	if event is InputEventMouseButton and not event.pressed and dragging() and event.button_index==_drag.get("button",-1):
		_end_drag()
		return
	if game.started and not game.paused and pointer_waiting() and (event is InputEventMouseMotion or event is InputEventMouseButton):
		if event is InputEventMouseButton and event.pressed:capture_mouse(true)
		return
	if game.started and modal_active():
		if game.paused:
			# A paused drive keeps its modal. Outside a modal the manual
			# browser and normal pause handling below own Escape.
			if event is InputEventKey and event.physical_keycode==KEY_ESCAPE and event.pressed and not event.echo:
				game.set_paused(false)
				game.get_viewport().set_input_as_handled()
			return
		# A handwheel or roll pin on a ridden platform keeps the mouse
		# until E is released. An aimed refusal belongs to the control too.
		if event is InputEventMouseMotion and _drag.has("key") and not world_blocked():
			_drag.controller.drag(_drag.action,event.relative)
			return
		if fresh_interact and not world_blocked() and (not game.targeting.offered_key.is_empty() or game.target.get("type")=="equipment" and not game.targeting.refusal.is_empty()) and game.target.get("input","")!="drag":
			_use_target(event.shift_pressed)
			game.hud.refresh()
			game._update_target()
			return
		_modals.back().handle_modal_input(event)
		return
	if game.automated_test and event is InputEventKey:game.scripted_controls[event.physical_keycode] = event.pressed
	# Track releases even when a menu consumes input. Only a fresh press can
	# request a jump, so holding Space through landing or a menu cannot repeat it.
	if event is InputEventKey and event.physical_keycode == KEY_SPACE:
		var fresh_press = event.pressed and not event.echo and not game.jump_held
		game.jump_held = event.pressed
		if not game.started:return
		if game.hud.handle_manual_browser_input(event):
			game.jump_requested = false
			return
		if fresh_press and not game.paused and not dragging():game.jump_requested = true
		return
	if not game.started: return
	if game.hud.handle_manual_browser_input(event):
		_end_drag()
		_end_turn()
		game.jump_requested = false
		return
	if event is InputEventKey and event.pressed and not event.echo:
		if event.physical_keycode == KEY_ESCAPE:
			game.set_paused(not game.paused)
			game.get_viewport().set_input_as_handled()
			return
		if game.paused or dragging(): return
		match event.physical_keycode:
			KEY_1: game.model.select_pocket(0)
			KEY_2: game.model.select_pocket(1)
			KEY_3: game.model.select_pocket(2)
			KEY_4: game.model.select_pocket(3)
			KEY_5: game.model.select_pocket(4)
			KEY_6: game.model.select_pocket(5)
			KEY_7: game.model.select_pocket(6)
			KEY_8: game.model.select_pocket(7)
			KEY_9: game.model.select_pocket(8)
			KEY_0: game.model.select_pocket(9)
			KEY_C when not standing(): game.player_controller.crouch_on = not game.player_controller.crouch_on
			KEY_R when _held_control.is_empty():_grab_work()
			KEY_E:
				_end_turn()
				if fresh_interact and game.target.get("input","")!="drag":_use_target(event.shift_pressed)
			KEY_Q:
				var rope = game.equipment.get_equipment("rope_access")
				# Hanging, the first Q drops what the hand holds; the next lets go of the rope.
				var hanging_full: bool=rope!=null and rope.hanging and game.hands.occupied()
				if rope!=null and rope.attached() and not hanging_full:
					var error: String=rope.unclip()
					if not error.is_empty():game.hud.toast(error)
				else:game.drop_selected()
			KEY_B: game.deposit()
			KEY_TAB: game.hud.toggle_panel()
			KEY_PAGEUP: game.hud.body_scroll.scroll_vertical -= 140
			KEY_PAGEDOWN: game.hud.body_scroll.scroll_vertical += 140

		game.hud.refresh()
		# Pocket changes can switch between pickup and placement intent. Resolve
		# that immediately so selecting a part and clicking in one frame works.
		game._update_target()
	if game.paused: return
	if event is InputEventMouseMotion:
		if not _turn.is_empty():game.equipment.get_equipment("work_stands").turn(_turn,event.relative)
		elif dragging():
			if event.relative.is_zero_approx():return
			_drag.controller.drag(_drag.action,event.relative)
		else:
			game.player_controller.look(_without_pull(event.relative))
			if not _sweep.is_empty() and not event.relative.is_zero_approx():
				game._update_target()
				_follow_run()
	if event is InputEventMouseButton and event.pressed and not dragging():
		# macOS reports Control + left click as right + Control while crouching.
		var control_click = (OS.has_feature("macos") or OS.has_feature("web_macos")) and event.button_index == MOUSE_BUTTON_RIGHT and event.ctrl_pressed
		if event.button_index == MOUSE_BUTTON_LEFT or control_click:
			if event.double_click:game._update_target()
			pressing = true
			if game.target.get("input","")=="drag":_begin_drag(event)
			else:
				var stands: Node = game.equipment.get_equipment("work_stands")
				if stands != null and stands.hidden_at_aim():game.hud.toast(Refusal.WRONG_SIDE)
				else:
					if event.button_index==MOUSE_BUTTON_LEFT:
						_sweep = _sweep_target()
						_last_swept = game.target.get("sid","")
					game.attach()
			pressing = false
	if not dragging():zoom_with(event)

## Zooms if `event` is a wheel, or two fingers scrolling or pinching on a Mac's trackpad, on the
## desktop: a browser sends both as a wheel, whose unit the scroll shares. Also for a modal handler
## that leaves the player the view (the crane).
func zoom_with(event: InputEvent) -> void:
	if event is InputEventMouseButton and event.pressed:
		if event.button_index == MOUSE_BUTTON_WHEEL_UP:_zoom(-_notches(event))
		elif event.button_index == MOUSE_BUTTON_WHEEL_DOWN:_zoom(_notches(event))
	elif event is InputEventPanGesture:_zoom(event.delta.y)
	elif event is InputEventMagnifyGesture and event.factor > 0.0:
		game.camera.fov = clampf(game.camera.fov/event.factor,ZOOM_RANGE[0],ZOOM_RANGE[1])

func _zoom(notches: float) -> void:
	game.camera.fov = clampf(game.camera.fov+clampf(notches,-1.0,1.0)*ZOOM_STEP,ZOOM_RANGE[0],ZOOM_RANGE[1])

## How much of a mouse notch a wheel event is. Counting each as a whole one, a
## single swipe on a trackpad ran the zoom from end to end in the browser.
func _notches(event: InputEventMouseButton) -> float:
	var now := Time.get_ticks_msec()
	var first := now-_scrolled_msec >= SCROLL_REST_MSEC
	_scrolled_msec = now
	return maxf(event.factor,SCROLL_FIRST if first else 0.0) if sized_wheel else 1.0

## E at the aimed target: latch a hold control, otherwise interact.
func _use_target(shift: bool) -> void:
	# Refusals answer an action the prompt offered, or a target whose
	# reason a look kept back; pressing E at anything else is silent.
	var unsaid: String = game.targeting.refusal
	game.hud.quiet_errors = game.targeting.offered_key.is_empty() and unsaid.is_empty()
	pressing = true
	if EquipmentButton.hold_handler(game.target).is_valid():
		if not unsaid.is_empty():game.hud.toast(unsaid)
		_held_control = game.targeting.latch_control()
		# A wheel turns with the view held: mouse motion goes to it while E is down.
		if not _held_control.is_empty() and game.target.get("input","")=="spin":
			game.jump_requested = false
			_drag = {"controller":game.target.get("drag_target",game.target.controller),"action":game.target.action,"key":KEY_E,"prompt":game.target.duplicate()}
	else:game.interact(shift)
	pressing = false
	game.hud.quiet_errors = false

func dragging() -> bool:
	return not _drag.is_empty()

## What the mouse is dragging, {"controller","action"}, or {}.
func dragged() -> Dictionary:return _drag

func _begin_drag(event: InputEventMouseButton) -> void:
	var target: Dictionary = game.target
	if game.targeting.aim_score(target.point,target.radius)==INF:return
	var error: String = game.targeting.press_error()
	if not error.is_empty():
		game.hud.toast(error)
		return
	if not game.targeting.refusal.is_empty():game.hud.toast(game.targeting.refusal)
	if event.double_click:
		_release_interact()
		target.controller.drag(target.action,Vector2.ZERO,true)
		return
	_capture_drag(target.controller,target.action,event.button_index)

## Takes the work under the crosshair in hand, even when a slot preview owns the left click.
func _grab_work() -> void:
	var stands: Node = game.equipment.get_equipment("work_stands")
	var station: String = stands.aimed(true) if stands != null else ""
	if station.is_empty() or stands.freedom(station) == null:return
	_release_interact()
	stands.take(station)
	_turn = station

## The hold whose work is in the hand, or "".
func turning() -> String:return _turn

func _keep_turning() -> void:
	var stands: Node = game.equipment.get_equipment("work_stands")
	# GUI controls may consume the release before handle() sees it.
	var down := bool(game.automated_test) or Input.is_physical_key_pressed(KEY_R)
	if not down or not stands.holds(_turn):_end_turn()
	else:stands.snap(_turn,game.player_controller.movement_pressed(KEY_SHIFT))

func _end_turn() -> void:
	if _turn.is_empty():return
	game.equipment.get_equipment("work_stands").let_go(_turn)
	_turn = ""

func _capture_drag(controller: Node, action: String, button: int) -> void:
	_release_interact()
	game.jump_requested = false
	_drag = {"controller":controller,"action":action,"button":button,"prompt":game.target.duplicate()}

func _end_drag() -> void:
	_drag = {}

## A spin that is over with E still down (a throw handle past its centre): the
## mouse looks and the feet walk at once; only a fresh E takes hold again. What
## is left of the pull, `way` down (1) or up (-1), doesn't move the view.
func end_spin(way: int) -> void:
	if not _drag.has("key"):return
	_end_drag()
	_pull_left = PULL_SETTLE;_pull_way = way

func _without_pull(motion: Vector2) -> Vector2:
	return Vector2(motion.x,0.0) if _pull_left > 0 and motion.y*_pull_way > 0 else motion
