extends RefCounted
## Desktop key and mouse dispatch. While a modal handler is open it receives
## every event, and movement, look, targeting and world actions are suppressed.
var game: Node
var _modals: Array[Object] = []
const EquipmentButton = preload("res://scripts/equipment_button.gd")
var _held_control: Dictionary = {}
var _interact_held = false
var _drag := {}

func _init(workshop: Node) -> void:
	game = workshop

## A modal handler implements `handle_modal_input(event: InputEvent)`.
func push_modal(handler: Object) -> void:
	release_control()
	if not _modals.has(handler):_modals.append(handler)

func pop_modal(handler: Object) -> void:
	_modals.erase(handler)

func modal_active() -> bool:
	for handler in _modals.duplicate():
		if not is_instance_valid(handler):_modals.erase(handler)
	return not _modals.is_empty()

## Called before equipment physics so releasing never leaves one extra jog tick.
func physics(delta: float) -> void:
	# GUI controls may consume key-up before _unhandled_input sees it.
	if not game.automated_test and _interact_held and not Input.is_physical_key_pressed(KEY_E):
		_interact_held = false
		_release_interact()
	if not game.started or game.paused or modal_active():
		release_control()
		return
	if dragging():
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

func release_control() -> void:
	_end_drag()
	_release_interact()

func _release_interact() -> void:
	var previous = _held_control
	_held_control = {}
	if not previous.is_empty() and previous.handler.is_valid():previous.handler.call(false,0.0)

func handle(event: InputEvent) -> void:
	# Track E before any menu consumes it. Closing a menu while E is still down
	# must not reacquire a control; only release followed by a fresh press can.
	var fresh_interact = false
	if event is InputEventKey and event.physical_keycode == KEY_E:
		fresh_interact = event.pressed and not event.echo and not _interact_held
		_interact_held = event.pressed
		if not event.pressed:_release_interact()
	if event is InputEventMouseButton and not event.pressed and dragging() and event.button_index==_drag.button:
		_end_drag()
		return
	if game.started and modal_active():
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
			KEY_E:
				if fresh_interact and game.target.get("input","")!="drag":
					# Refusals answer only an action the prompt offered; pressing
					# E at anything else is silent.
					game.hud.quiet_errors = game.targeting.offered_key.is_empty()
					if EquipmentButton.hold_handler(game.target).is_valid():
						_held_control = game.targeting.latch_control()
					else:game.interact(event.shift_pressed)
					game.hud.quiet_errors = false
			KEY_Q:
				var rope = game.equipment.get_equipment("rope_access")
				# Hanging, Q is the hand's drop; unclipping needs a floor anyway.
				var hanging_full: bool=rope!=null and rope.hanging and game.hands.occupied()
				if rope!=null and rope.attached() and not hanging_full:
					var error: String=rope.unclip()
					if not error.is_empty():game.hud.toast(error)
				else:game.drop_selected()
			KEY_B: game.deposit()
			KEY_Z: game.undo_build()
			KEY_TAB: game.hud.manual.visible = not game.hud.manual.visible
			KEY_PAGEUP: game.hud.body_scroll.scroll_vertical -= 140
			KEY_PAGEDOWN: game.hud.body_scroll.scroll_vertical += 140

		game.hud.refresh()
		# Pocket changes can switch between pickup and placement intent. Resolve
		# that immediately so selecting a part and clicking in one frame works.
		game._update_target()
	if game.paused: return
	if event is InputEventMouseMotion:
		if dragging():
			if event.relative.is_zero_approx():return
			_drag.controller.drag(_drag.action,event.relative)
		else:game.player_controller.look(event.relative)
	if event is InputEventMouseButton and event.pressed and not dragging():
		# macOS reports Control + left click as right + Control while crouching.
		var control_click = (OS.has_feature("macos") or OS.has_feature("web_macos")) and event.button_index == MOUSE_BUTTON_RIGHT and event.ctrl_pressed
		if event.button_index == MOUSE_BUTTON_LEFT or control_click:
			if event.double_click:game._update_target()
			if game.target.get("input","")=="drag":_begin_drag(event)
			else:game.attach()
		elif event.button_index == MOUSE_BUTTON_RIGHT:_grab_work()
		elif event.button_index == MOUSE_BUTTON_WHEEL_UP: game.camera.fov = maxf(42,game.camera.fov-5)
		elif event.button_index == MOUSE_BUTTON_WHEEL_DOWN: game.camera.fov = minf(85,game.camera.fov+5)

func dragging() -> bool:
	return not _drag.is_empty()

func _begin_drag(event: InputEventMouseButton) -> void:
	var target: Dictionary = game.target
	if game.targeting.aim_score(target.point,target.radius)==INF:return
	var error: String = game.targeting.access(game.targeting.target_receivers())
	if not error.is_empty():
		game.hud.toast(error)
		return
	if event.double_click:
		_release_interact()
		target.controller.drag(target.action,Vector2.ZERO,true)
		return
	_capture_drag(target.controller,target.action,event.button_index)

func _grab_work() -> void:
	# Use the visible workpiece even when a slot preview owns the left click.
	var nearest: float = game.REACH
	var station := ""
	for id in game.builds:
		var location: String = game.model.assemblies[id].location
		if not location.begins_with("station:"):continue
		var hit = game.targeting.assembly_discovery_hit(id)
		if hit == null:continue
		var distance: float = game.camera.global_position.distance_to(hit)
		if distance <= nearest:
			nearest = distance
			station = location.get_slice(":",1)
	if not station.is_empty():
		_capture_drag(game.equipment.get_equipment("work_stands"),"both:"+station,MOUSE_BUTTON_RIGHT)

func _capture_drag(controller: Node, action: String, button: int) -> void:
	_release_interact()
	game.jump_requested = false
	_drag = {"controller":controller,"action":action,"button":button}

func _end_drag() -> void:
	_drag = {}
