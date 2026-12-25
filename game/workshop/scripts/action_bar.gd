extends RefCounted
## Pocket bar: ten pocket cards along the bottom edge, the carried-item strip above
## it and the rope-access status line. Built into the HUD's root; the HUD forwards
## action_bar and action_slots here.
const Marker = preload("res://scripts/manual_cue_marker.gd")
const PULSE_SECONDS = .6
var hud: CanvasLayer
var action_bar: HBoxContainer
## One {card, model, count, id, variant, pointer, kind} per pocket, in key order 1–0.
var action_slots: Array[Dictionary] = []
## The kind whose card the manual marks: the part that goes in next while
## another pocket is selected (manual_placement_guidance.gd next_pocket()).
var marked := ""
var rope_label: Label
var carry_label: Label
var carry_panel: PanelContainer
var connector_hints: HBoxContainer
var set_down_hint: HBoxContainer

func _init(owner_hud: CanvasLayer) -> void:
	hud = owner_hud

func build(root: Control) -> void:
	action_bar = HBoxContainer.new()
	root.add_child(action_bar)
	action_bar.anchor_left = 0.5
	action_bar.anchor_right = 0.5
	action_bar.anchor_top = 1
	action_bar.anchor_bottom = 1
	action_bar.offset_left = -373.5
	action_bar.offset_right = 373.5
	action_bar.offset_top = -90
	action_bar.offset_bottom = -18
	action_bar.add_theme_constant_override("separation",3)
	action_bar.mouse_filter = Control.MOUSE_FILTER_IGNORE
	for i in range(10):
		var card = PanelContainer.new()
		card.custom_minimum_size = Vector2(72,72)
		card.mouse_filter = Control.MOUSE_FILTER_IGNORE
		action_bar.add_child(card)
		var content = Control.new()
		content.mouse_filter = Control.MOUSE_FILTER_IGNORE
		card.add_child(content)
		var texture = TextureRect.new()
		texture.position = Vector2(0,0)
		texture.size = Vector2(66,49)
		texture.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
		texture.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
		texture.mouse_filter = Control.MOUSE_FILTER_IGNORE
		content.add_child(texture)
		var key_icon = hud.keycap(str((i+1)%10),12)
		key_icon.position = Vector2(-1,-1)
		content.add_child(key_icon)
		var count = hud.label("",12)
		count.position = Vector2(33,-1)
		count.size = Vector2(33,19)
		count.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
		content.add_child(count)
		var id_label = hud.label("Empty",12,hud.muted)
		id_label.position = Vector2(0,49)
		id_label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		content.add_child(id_label)
		id_label.size = Vector2(66,0)
		var variant_label = hud.label("",12,hud.tone)
		variant_label.position = Vector2(0,50)
		variant_label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		content.add_child(variant_label)
		variant_label.size = Vector2(66,0)
		var pointer = Polygon2D.new()
		pointer.polygon = PackedVector2Array([Vector2(25,-14),Vector2(47,-14),Vector2(36,-3)])
		pointer.color = Marker.AMBER
		pointer.hide()
		card.add_child(pointer)
		action_slots.append({"card":card,"model":texture,"count":count,"id":id_label,"variant":variant_label,"pointer":pointer,"kind":""})
	rope_label = hud.label("",15,hud.tone)
	root.add_child(rope_label)
	rope_label.set_anchors_and_offsets_preset(Control.PRESET_CENTER_BOTTOM)
	rope_label.offset_left = -260
	rope_label.offset_right = 260
	rope_label.offset_top = -190
	rope_label.offset_bottom = -140
	rope_label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	rope_label.draw.connect(hud.Icons.draw_height_keys.bind(rope_label))
	carry_panel = hud.panel_at(root,Vector2(0.5,1),Rect2(-240,-125,480,0))
	carry_panel.add_theme_stylebox_override("panel",hud.style(Color("202d35f7"),Color("a6bac318"),6))
	var carry_row = HBoxContainer.new()
	carry_row.add_theme_constant_override("separation",10)
	carry_panel.add_child(carry_row)
	carry_label = hud.label("",12)
	carry_label.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	carry_label.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
	carry_label.clip_text = true
	carry_row.add_child(carry_label)
	set_down_hint = hud.hint_row(["Q"],"Set down",12)
	carry_row.add_child(set_down_hint)
	# A held magnetic connector has two actions: attach at a marked point, or stow.
	connector_hints = HBoxContainer.new()
	connector_hints.add_theme_constant_override("separation",10)
	connector_hints.add_child(hud.hint_row(["LMB"],"Attach",12))
	connector_hints.add_child(hud.hint_row(["Q"],"Stow",12))
	connector_hints.hide()
	carry_row.add_child(connector_hints)
	carry_panel.hide()

## Pocket cards and the carried-item strip from the model.
func refresh() -> void:
	var game = hud.game
	for i in range(action_slots.size()):
		var slot = action_slots[i]
		var kind: String = game.model.pockets[i]
		if slot.kind != kind:
			slot.kind = kind
			slot.model.texture = game.storage.picture(kind)
		slot.id.text = "Empty" if kind.is_empty() else game.model.definitions.parts[kind].family
		slot.variant.text = "" if kind.is_empty() else game.model.definitions.parts[kind].get("variant_label","")
		var has_variant: bool = not slot.variant.text.is_empty()
		slot.variant.visible = has_variant
		slot.id.position.y = 33 if has_variant else 49
		slot.model.size = Vector2(66,33 if has_variant else 49)
		var count: int = game.model.pocket_size(i)
		slot.count.text = "×%d"%count if count>0 else ""
		_restyle(i)
	var held: String = game.model.held_item()
	var build: String = game.held_build()
	var carrying: String = ""
	if not held.is_empty():
		carrying = "Carrying "+game.components.title(game.model.items[held].kind)
	elif not build.is_empty():
		carrying = "Carrying "+game.build_label(build)
	var connector: bool = game.hands.payload_holder() != null
	if connector:
		carrying = "Magnetic connector"
	set_down_hint.visible = not connector
	connector_hints.visible = connector
	carry_label.text = carrying
	carry_panel.visible = not carrying.is_empty() and not game.paused

func _card_style(index: int) -> StyleBoxFlat:
	var kind: String = action_slots[index].kind
	var card: StyleBoxFlat
	if hud.game.model.selected_pocket == index:
		card = hud.style(Color("4b4435f7"),Color("ffba32"),3)
		card.set_border_width_all(3)
	elif not kind.is_empty() and kind == marked:card = hud.style(Color("202d35f7"),Marker.AMBER,3)
	else:card = hud.style(Color("202d35f7"),Color("a6bac330"),3)
	return card

## Points at the pocket part the current step needs next ("" clears it): an amber
## line and an arrowhead over the card, a shape the selected card never has.
func mark(kind: String) -> void:
	if kind == marked:return
	marked = kind
	for i in action_slots.size():_restyle(i)

func _restyle(index: int) -> void:
	var slot: Dictionary = action_slots[index]
	slot.card.add_theme_stylebox_override("panel",_card_style(index))
	slot.pointer.visible = not slot.kind.is_empty() and slot.kind == marked and hud.game.model.selected_pocket != index

## Fills a kind's card with the cue amber once, for a click with the wrong part.
func pulse(kind: String) -> void:
	for i in action_slots.size():
		if kind.is_empty() or action_slots[i].kind != kind:continue
		var card: StyleBoxFlat = _card_style(i)
		var rest: Color = card.bg_color
		card.bg_color = Color(Marker.AMBER,.75)
		action_slots[i].card.add_theme_stylebox_override("panel",card)
		action_slots[i].card.create_tween().tween_property(card,"bg_color",rest,PULSE_SECONDS).set_ease(Tween.EASE_IN)

## The bar and carried-item strip step aside for the pause menu.
func on_pause_changed(value: bool) -> void:
	action_bar.visible = not value
	carry_panel.visible = not value and not carry_label.text.is_empty()

## Rope-access status, every frame while playing.
func update_rope() -> void:
	if is_instance_valid(rope_label):
		var rope = hud.game.equipment.get_equipment("rope_access")
		rope_label.text = hud.Icons.height_keys(rope.status_text()) if rope!=null else ""
		rope_label.visible = not hud.game.paused and not rope_label.text.is_empty()
