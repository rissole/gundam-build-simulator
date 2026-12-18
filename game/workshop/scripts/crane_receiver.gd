class_name CraneReceiver
extends CraneParticipant
## A crane participant that receives one load into a slot of its owner.
## Prerequisites on other machines are data in `spec`, so a machine adds only
## _local_receiving_error() for its own motion state:
## - `requires`: owner:milestone pairs, each a string or {milestone, error};
## - `clear_zones`: zones another holder must not occupy, each a zone id or
##   {zone, error} with its own refusal;
## - `claims`: {zone, while} held while "active" (seated) or "unsecured"
##   (seated, not secured);
## - `sweep_ignore`: {equipment, below_y} lets the loaded crane sweep touch that
##   equipment's body while either end of a segment is below `below_y`.
## Magnetic connectors the receiver's own rig carries; rigged() wants them all.
var rig_ends: int = 0

## Keep claims in step when another holder lets a claimed zone go.
func _watch_claims() -> void:
	if spec.get("claims",[]).is_empty() or game.zones==null:return
	if not game.zones.changed.is_connected(_on_zone_changed):game.zones.changed.connect(_on_zone_changed)

func _on_zone_changed(_zone: String) -> void:_sync_claims()

func _model(model: AssemblyModel = null) -> AssemblyModel:return game.model if model==null else model

## Whether every slot in `slots` of the owner is filled.
func _has(slots: Array, model: AssemblyModel = null) -> bool:
	var candidate := _model(model)
	return slots.all(func(sid):return not candidate.assemblies[spec.owner].slots[sid].is_empty())

## Whether any slot in `slots` of the owner is filled.
func _any(slots: Array, model: AssemblyModel = null) -> bool:
	var candidate := _model(model)
	return slots.any(func(sid):return not candidate.assemblies[spec.owner].slots[sid].is_empty())

func _crane_task() -> String:return spec.get("crane_task",spec.uid)

## True when the crane serving this receiver is down here and stopped with all
## `ends` (default rig_ends) magnetic connectors attached. Reads a crane
## capture, or the live crane when `snapshot` is empty.
func rigged(snapshot: Dictionary = {}, ends: int = -1) -> bool:
	var crane: Variant = snapshot
	if snapshot.is_empty():
		crane = _crane()
		if crane==null:return false
	var count := rig_ends if ends<0 else ends
	if crane.task!=_crane_task() or crane.station!="receiver" or crane.raised or not crane.motion.is_empty():return false
	return crane.endpoints.size()==count and crane.endpoints.values().all(func(end):return end.state=="attached")

## Authored prerequisites first, then the machine's own motion state.
func receiving_error(_uid: String = "", _destination: String = "") -> String:
	var error := prerequisite_error()
	return error if not error.is_empty() else _local_receiving_error()

## Why the authored milestones and zones refuse delivery now.
func prerequisite_error() -> String:
	for entry in spec.get("requires",[]):
		var requirement: String = entry if entry is String else entry.milestone
		if game.model.milestone(requirement.get_slice(":",0),requirement.get_slice(":",1)):continue
		if entry is Dictionary and entry.has("error"):return entry.error
		return "Complete "+requirement.replace(":"," · ").replace("_"," ")+" before delivery."
	for entry in spec.get("clear_zones",[]):
		var zone: String = entry if entry is String else entry.zone
		var holder: String = game.zones.holder(zone)
		if holder.is_empty() or holder==equipment_id:continue
		if entry is Dictionary and entry.has("error"):return entry.error
		return "Stow every magnetic connector at "+zone.trim_suffix("_rig").replace("_"," ")+" before delivery."
	return ""

## The machine's own reason to refuse the crane, after the authored prerequisites.
func _local_receiving_error() -> String:return ""

## Hold each claimed zone while its condition lasts; release it otherwise.
func _sync_claims() -> void:
	for claim in spec.get("claims",[]):
		var holding: bool = active and (claim.get("while","active")=="active" or not secured())
		if holding:game.zones.claim(claim.zone,equipment_id)
		else:game.zones.release(claim.zone,equipment_id)

func sweep_exclusions(from: Transform3D, to: Transform3D) -> Array[RID]:
	var result: Array[RID] = []
	var rule: Dictionary = spec.get("sweep_ignore",{})
	if rule.is_empty():return result
	if minf(from.origin.y,to.origin.y)<float(rule.below_y):result.append(game.equipment.get_equipment(rule.equipment).body.get_rid())
	return result
