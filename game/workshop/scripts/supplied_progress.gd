extends RefCounted
## Disclosed scenario setup. Fills authored recipes with their real physical
## identities through the model APIs; it is never construction evidence.
## Every model call runs unconditionally; failures are reported, not asserted.

## Returns the number of installed identities. A negative limit fills everything.
static func fill(game: Node, owner: String, permitted: Array = [], limit: int = -1) -> int:
	var installed = 0
	var mirrors: Dictionary = game.leg_content.get("mirror_sources",{})
	var definition: Dictionary = game.runtime.definition(owner)
	# One change notice for the whole fill: every listener re-reads the model,
	# and a fill can install hundreds of pieces (the frame-up hip).
	var quiet: bool = not game.model.is_blocking_signals()
	if quiet:game.model.set_block_signals(true)
	# Kind -> its pieces, in stock order: a leg asks for hundreds.
	var stock: Dictionary = {}
	for uid in game.model.items:stock.get_or_add(game.model.items[uid].kind,[]).append(uid)
	for pass_index in range(definition.slots.size()):
		var changed = false
		for sid in definition.slots:
			if limit >= 0 and installed >= limit:break
			if not permitted.is_empty() and not sid in permitted:continue
			if not game.model.assemblies[owner].slots[sid].is_empty():continue
			var spec: Dictionary = game.model.slot_definition(owner,sid)
			if spec.has("assembly") or not spec.get("requires",[]).all(func(id):return not game.model.assemblies[owner].slots[id].is_empty()):continue
			# Runners operate the gate's controls first; a closed gate stays unfilled.
			if not EquipmentRegistry.gate_error(game,owner,sid).is_empty():continue
			# Prefer the slot's own source identity, so a supplied branch never
			# consumes stock the player still needs; any free copy otherwise.
			var uid = ""
			var own: Dictionary = game.model.items.get(spec.get("pose_source",""),{})
			if own.get("kind","") == spec.accepts and own.owner.is_empty() and own.location != "installed":uid = spec.pose_source
			# A second copy of a build takes the stock made for it, not another leg's.
			for candidate in stock.get(spec.accepts,[]):
				if not uid.is_empty():break
				var twin: Dictionary = game.model.items[candidate]
				if twin.get("source_id","") == spec.get("pose_source","") and twin.owner.is_empty() and twin.location != "installed":uid = candidate
			for candidate in stock.get(spec.accepts,[]):
				if not uid.is_empty():break
				var item: Dictionary = game.model.items[candidate]
				# Shared mirrored recipes (both right pads) exhaust the preferred
				# copy. Keep their fallback within authored mirrored stock as well.
				if mirrors.has(spec.get("pose_source","")) and not mirrors.has(item.source_id):continue
				if item.owner.is_empty() and item.location != "installed":uid = candidate;break
			if uid.is_empty():continue
			var item: Dictionary = game.model.items[uid]
			var result: Dictionary
			if spec.get("support_required",false) or item.location.begins_with("support:"):
				var from: String = item.location.trim_prefix("support:")
				var support: String = spec.get("source_supports",[from])[0]
				# From its shelf straight onto what brings it (component_interaction.gd MOVERS).
				if not item.location.begins_with("support:"):game.model.set_item_location(uid,game.model.place_of(support))
				elif from != support:_check(game.model.transfer_supported_item(uid,from,support),"transfer "+uid)
				result = game.model.install_supported(owner,sid,uid,support)
			else:
				if game.model.definitions.parts[item.kind].carry_class == "pocket":
					# A full pocket takes no more: one of its own goes in instead.
					if item.location != "pocket" and game.model.transfer(item.kind,"bin","pocket",uid).is_empty():uid = game.model.find_item(item.kind,"pocket")
				else:_check(game.model.carry_item(uid),"carry "+uid)
				result = game.model.install(owner,sid,uid)
			if not result.ok:
				push_error("Scenario staging: "+str(result))
				continue
			installed += 1
			changed = true
			for machine in game.equipment.all():machine.supplied(owner,sid)
		if not changed or (limit >= 0 and installed >= limit):break
	if quiet:
		game.model.set_block_signals(false)
		if installed > 0:game.model.changed.emit()
	game.components.sync(owner)
	return installed

## Supplies the prepared branches the player does not build (the right foot).
static func prepare(game: Node) -> void:
	for owner in game.leg_content.get("prepared_branches",{}):
		var children: Array=game.leg_content.prepared_branches[owner]
		for index in range(children.size()):
			_check(game.automation.suspend_at_station(children[index],["prep","prep2","prep3"][index]),"suspend "+children[index])
			fill(game,children[index])
		for index in range(children.size()):
			if index==2:fill(game,owner)
			_check(game.model.move_assembly(children[index],"held"),"carry "+children[index])
			var sid: String=["heel_1","heel_2","pitch"][index]
			_check_result(game.model.install(owner,sid,children[index]),"mount "+children[index])
			game.runtime.mount(owner,sid,children[index])
		fill(game,owner)
		game.refresh_assembly_collision(owner)

static func _check(error: String, label: String) -> void:
	if not error.is_empty():push_error("Scenario staging could not "+label+": "+error)

static func _check_result(result: Dictionary, label: String) -> void:
	if not result.get("ok",false):push_error("Scenario staging could not "+label+": "+str(result))
