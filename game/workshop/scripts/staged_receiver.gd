extends CraneParticipant
## Seat -> retain -> release. Physical ownership and filled slots are authoritative;
## its only save state is which joint and digit restraints the player released.
## Prerequisites on other machines are data: `requires` lists owner:milestone
## pairs; `clear_zones` lists zones that must be free, each a zone id or
## {zone, error} with its own refusal; `claims` lists {zone, while} that this
## receiver holds while "active" (seated) or "unsecured" (seated, not secured).
var released_operations: Dictionary = {}
var operation_nodes: Dictionary = {}
var captive_nodes: Dictionary = {}
var state: String:
	get:
		if not active:return "idle"
		if not retained():return spec.get("seated_state","seated")
		if spec.get("item",false):return "retained"
		return "retained" if _attached() else "released"

func setup(workshop: Node, id: String, definition: Dictionary) -> void:
	game=workshop;equipment_id=id;spec=definition
	game.model.changed.connect(_sync)
	for sid in spec.get("captive_slots",[]):
		var uid: String=game.model.slot_definition(spec.owner,sid).pose_source
		var visual=game._mesh(uid);game.runtime.node(spec.owner).add_child(visual)
		# Unfastened captive visuals are projected by this receiver, not fitted
		# source geometry for the owner's collision compound.
		visual.remove_meta("source_uid")
		visual.global_transform=game.slot_pose(spec.owner,sid);captive_nodes[sid]=visual
	for operation in spec.get("operations",[]):
		var body=game.runtime.node(operation.owner)
		var visual: MeshInstance3D
		var collision: CollisionShape3D
		for node in body.get_node("PreparedStructure").get_children():
			if node.get_meta("source_uid","")==operation.source:visual=node
		for node in body.get_children():
			if node is CollisionShape3D and node.get_meta("source_uid","")==operation.source:collision=node
		var handle=game.box(body,AssemblyRuntime.vec(operation.point),Vector3(.10,.08,.08),game.material(Color("e8b46b"),.3))
		operation_nodes[operation.id]={"visual":visual,"collision":collision,"handle":handle,"owner":body}
		released_operations[operation.id]=false
	_sync()

func controls() -> Array[Dictionary]:
	var result: Array[Dictionary]=[]
	if active:
		for sid in captive_nodes:
			if _has([sid]):continue
			var visual: MeshInstance3D=captive_nodes[sid]
			var fasten := "fasten:"+str(sid)
			result.append(control_entry(visual,fasten,manual_subject({"command":fasten})+": "+command_label(fasten),.07,{"point":visual.global_position,"allowed":[game.runtime.node(spec.owner)],"allow_body_hit":true}))
	for operation in spec.get("operations",[]):
		var nodes: Dictionary=operation_nodes[operation.id]
		var action := ("engage:" if released_operations[operation.id] else "release:")+str(operation.id)
		result.append(control_entry(nodes.handle,action,manual_subject({"command":action})+": "+command_label(action),.12,{"point":nodes.handle.global_position,"allowed":[nodes.owner],"allow_body_hit":true}))
	return result

func manual_control_actions(objective: Dictionary) -> Array:
	if str(objective.get("command",""))=="fasten":
		var result: Array = []
		for sid in spec.get("captive_slots",[]):
			if not _has([sid]):result.append("fasten:"+str(sid))
		return result
	return super.manual_control_actions(objective)

func manual_commands() -> Array:
	var result: Array=[]
	if not spec.get("captive_slots",[]).is_empty():result.append("fasten")
	for operation in spec.get("operations",[]):result.append("release:"+str(operation.id))
	return result
func command_label(action: String, _task: String="") -> String:
	if action=="fasten" or action.begins_with("fasten:"):return "Fasten captive bolts"
	var verb := "Re-engage " if action.begins_with("engage:") else "Release " if action.begins_with("release:") else ""
	if verb.is_empty():return ""
	var id := action.get_slice(":",1)
	for operation in spec.get("operations",[]):
		if str(operation.id)==id:return verb+str(operation.label)
	return verb+"restraint"
func manual_subject(_objective: Dictionary) -> String:
	if str(equipment_id).ends_with("_pauldron_receiver"):return "Left pauldron" if str(equipment_id).begins_with("left") else "Right pauldron"
	return _title()
## Captive bolts count filled slots. A restraint counts only after its release
## request, which is immediate. Nothing here moves through a later arrival.
func manual_state() -> Dictionary:
	var state := {"fastened":_fastened_count()}
	for operation in released_operations:state["released:"+str(operation)]=bool(released_operations[operation])
	return state
func manual_effect(objective: Dictionary) -> Dictionary:
	var command := str(objective.get("command",""))
	if command=="fasten" or command.begins_with("fasten:"):return {"fastened":spec.get("captive_slots",[]).size()}
	if command.begins_with("release:"):return {"released:"+command.get_slice(":",1):true}
	return {}
func manual_count(objective: Dictionary) -> Vector2i:
	var command := str(objective.get("command",""))
	if command!="fasten" and not command.begins_with("fasten:"):return Vector2i(-1,-1)
	return Vector2i(_fastened_count(),spec.get("captive_slots",[]).size())
func _fastened_count() -> int:
	var done := 0
	for sid in spec.get("captive_slots",[]):
		if _has([sid]):done+=1
	return done

func action_error(action: String) -> String:
	if game.paused:return "Resume before operating the local restraint."
	if action.begins_with("fasten:"):
		var sid=action.trim_prefix("fasten:")
		if sid not in captive_nodes:return "Unknown captive fastener."
		if not active or _has([sid]):return "Seat the component before tightening an unfinished captive fastener."
		var error=placement_error(spec.owner,sid)
		return game.hands.error(equipment_id) if error.is_empty() else error
	var operation=action.get_slice(":",1)
	if action.get_slice(":",0) not in ["release","engage"] or not released_operations.has(operation):return "Unknown receiver operation."
	if action.begins_with("release:") and (not retained() or not _has(spec.closure_slots) or _attached()):return "Retain "+_title()+", release its rig and fit all closures before releasing "+spec.operations.filter(func(op):return op.id==operation)[0].label+"."
	return game.hands.error(equipment_id)

func request(action: String) -> String:
	var error=action_error(action)
	if not error.is_empty():return error
	if action.begins_with("fasten:"):
		var sid=action.trim_prefix("fasten:");var slot=game.model.slot_definition(spec.owner,sid)
		var result: Dictionary=game.model.install_supported(spec.owner,sid,slot.pose_source,slot.source_supports[0])
		if result.ok:game.components.sync(spec.owner);game.hud.refresh()
		return "" if result.ok else result.error
	var operation=action.get_slice(":",1);var released=action.begins_with("release:")
	released_operations[operation]=released
	operation_nodes[operation].visual.visible=not released
	operation_nodes[operation].collision.disabled=released
	return ""

func operations_released() -> bool:return released_operations.values().all(func(value):return value)

func capture() -> Dictionary:return {"released_operations":released_operations.duplicate()}

func apply(data: Dictionary) -> void:
	for operation in released_operations:
		var released: bool = data.get("released_operations",{}).get(operation,false) == true
		released_operations[operation] = released
		operation_nodes[operation].visual.visible = not released
		operation_nodes[operation].collision.disabled = released
	_sync()

func _sync() -> void:
	active=game.model.assemblies[spec.owner].slots[spec.slot]==spec.uid
	for sid in captive_nodes:captive_nodes[sid].visible=active and not _has([sid])
	_sync_claims()

## Hold each claimed zone while its condition lasts; release it otherwise.
func _sync_claims() -> void:
	for claim in spec.get("claims",[]):
		var holding: bool=active and (claim.get("while","active")=="active" or not secured())
		if holding:game.zones.claim(claim.zone,equipment_id)
		else:game.zones.release(claim.zone,equipment_id)

func _title() -> String:return spec.get("title",spec.uid.replace("_"," "))

func rig_changed() -> void:
	_sync_claims()
	if not spec.has("rig_zone"):return
	var crane=_crane()
	if crane.task==spec.crane_task and crane.endpoints.values().any(func(end):return end.state!="stowed"):
		game.zones.claim(spec.rig_zone,equipment_id)
	else:game.zones.release(spec.rig_zone,equipment_id)

func _attached() -> bool:
	if spec.get("item",false):return false
	var crane=_crane()
	return crane!=null and crane.task==spec.crane_task and crane.attached_count()>0

func rigged() -> bool:
	if spec.get("item",false):return active
	var crane=_crane()
	return crane!=null and crane.task==spec.crane_task and crane.station=="receiver" and not crane.raised and crane.motion.is_empty() and crane.attached_count()==crane.required_ends

func _has(slots: Array, model: AssemblyModel = null) -> bool:
	var candidate=game.model if model==null else model
	return slots.all(func(sid):return not candidate.assemblies[spec.owner].slots[sid].is_empty())

func retained(_state: Dictionary = {}, model: AssemblyModel = null) -> bool:
	var candidate=game.model if model==null else model
	return candidate.assemblies[spec.owner].slots[spec.slot]==spec.uid and _has(spec.retention_slots,candidate)

func secured(data: Dictionary = {}, model: AssemblyModel = null) -> bool:return retained(data,model)

func receiving_error(_uid: String = "", _destination: String = "") -> String:
	for requirement in spec.get("requires",[]):
		if not game.model.milestone(requirement.get_slice(":",0),requirement.get_slice(":",1)):
			return "Complete "+requirement.replace(":"," · ").replace("_"," ")+" before delivery."
	for entry in spec.get("clear_zones",[]):
		var zone: String=entry if entry is String else entry.zone
		if game.zones.holder(zone).is_empty():continue
		if entry is Dictionary and entry.has("error"):return entry.error
		return "Stow every magnetic connector at "+zone.trim_suffix("_rig").replace("_"," ")+" before delivery."
	return ""

func load_pose() -> Transform3D:
	return game.runtime.node(spec.owner).global_transform*Transform3D(Basis.from_euler(AssemblyRuntime.vec(spec.seat.get("rotation_degrees",[0,0,0]))*PI/180),AssemblyRuntime.vec(spec.seat.position))

func beam_pose() -> Transform3D:return _crane()._load_beam(load_pose())

## Existing rig-adapter contract lets fixture transfers use the same pad normals.
func beam_for_load(frame: Transform3D) -> Transform3D:
	var crane=_crane();var center=Vector3.ZERO;var top=-INF
	for point in crane.points:
		var at: Vector3=frame*point;center+=at;top=maxf(top,at.y)
	center/=crane.points.size();center.y=top+float(crane.config.spec.rig_clearance)
	center+=frame.basis*AssemblyRuntime.vec(crane.config.spec.get("rig_center_offset",[0,0,0]))
	return Transform3D(Basis.IDENTITY,center)
func transport_shapes() -> Array[Dictionary]:return []
func refresh_rig() -> void:pass

func end_transform(frame: Transform3D, index: int) -> Transform3D:
	var normal=AssemblyRuntime.vec(spec.rig.normals[index])
	return Transform3D(Basis(Quaternion(Vector3.UP,normal)),frame*(_crane().points[index]+normal*.045))

func cable_position(frame: Transform3D, index: int) -> Vector3:
	return frame*(_crane().points[index]+AssemblyRuntime.vec(spec.rig.normals[index])*.09)

func accept() -> String:
	var error=receiving_error()
	if not error.is_empty():return error
	if spec.get("keyed",false) and not game.runtime.node(spec.uid).global_basis.is_equal_approx(load_pose().basis):return "Align the keyed front of "+_title()+" before seating."
	var result: Dictionary=game.model.install_supported(spec.owner,spec.slot,spec.uid,_crane().support)
	if not result.ok:return result.error
	game.runtime.mount(spec.owner,spec.slot,spec.uid);game.refresh_assembly_collision(spec.owner)
	_sync();return ""

func rig_error(action: String, _point: String) -> String:
	if action=="detach" and not retained():return "Fit all receiver retention before releasing a magnetic connector."
	if action=="attach" and spec.closure_slots.any(func(sid):return _has([sid])):return "Remove the closures of "+_title()+" before refitting the magnetic connectors."
	return ""

func departure_error() -> String:
	if not _attached() and retained():return ""
	if rigged() and not spec.retention_slots.any(func(sid):return _has([sid])) and not spec.closure_slots.any(func(sid):return _has([sid])):return ""
	return "Release the retained load's magnetic connectors, or remove its closures and retention under full crane support before lifting."

func placement_error(owner: String, sid: String) -> String:
	if owner!=spec.owner:return ""
	if spec.get("item",false) and sid==spec.slot:return receiving_error()
	if sid in spec.closure_slots:
		return "Retain "+_title()+" and release every crane end before fitting its closures." if not retained() or _attached() else ""
	if sid in spec.retention_slots:
		if spec.get("item",false):return "Seat "+_title()+" on its local supports before fastening." if not active else ""
		return "Keep the matching crane down with all magnetic connectors attached while fitting retention." if not active or not rigged() else ""
	return ""

func access_error(owner: String) -> String:
	return "Seat the payload before working on it." if owner==spec.uid and not active else ""

func undo(owner: String) -> Dictionary:
	if owner!=spec.owner or game.model.assemblies[owner].history.is_empty():return {"handled":false,"error":""}
	var sid: String=game.model.assemblies[owner].history.back().slot
	if sid in spec.get("captive_slots",[]):
		if not active or spec.closure_slots.any(func(slot):return _has([slot])):return {"handled":true,"error":"Open the closures before releasing a captive fastener."}
		var result: Dictionary=game.model.undo_supported(owner,game.model.slot_definition(owner,sid).source_supports[0])
		if result.ok:game.components.sync(owner)
		return {"handled":true,"error":"" if result.ok else result.error}
	if sid in spec.closure_slots and released_operations.values().any(func(value):return value):return {"handled":true,"error":"Re-engage the local restraints of "+_title()+" before opening its closures for correction."}
	if sid in spec.retention_slots and not rigged():return {"handled":true,"error":"Lower the matching crane and attach every end before removing retention."}
	return {"handled":false,"error":""}
