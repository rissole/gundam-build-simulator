extends RefCounted
## Save shape of the service crane: capture() and the validation of a saved
## crane against a candidate model and the other machines' saved state. Reads
## the crane passed in and never changes it; the crane keeps all state.
const Codec = preload("res://scripts/pose_codec.gd")

const SAVED_KEYS = ["version","station","raised","motion","progress","moving","blocked_reason","endpoints","task","reacquire","release_pending","travel_from","ride"]

static func capture(crane) -> Dictionary:
	var result = {"version":crane.VERSION,"station":crane.station,"raised":crane.raised,"motion":crane.motion,"progress":crane.progress,"moving":crane.moving,"blocked_reason":crane.blocked_reason,"endpoints":crane.endpoints.duplicate(true)}
	result["task"] = crane.task
	result["reacquire"] = "" # Reserved for older snapshots.
	result["release_pending"] = crane.release_pending
	result["travel_from"] = Codec.pose(crane.travel_from) if crane.travel_from != null else []
	# A hook held in free flight by its rider: its pose, or the carried load's.
	result["ride"] = crane.ride.capture() if crane.get("ride") != null else {}
	return result

static func validate(crane, data: Variant, candidate: AssemblyModel = null, _world: Dictionary = {}) -> Array[String]:
	if not Codec.same_keys(data,SAVED_KEYS):
		return ["Incomplete crane state."]
	if not data.get("task") is String or data.task not in crane.tasks:
		return ["Unknown saved crane task."]
	if data.task != crane.task:
		return validate_other_task(crane,data,candidate,_world)
	if not (data.get("version") is int or data.get("version") is float) or data.version!=crane.VERSION:
		return ["Unsupported crane version."]
	for field in ["station","motion","blocked_reason"]:
		if not data.get(field) is String:
			return ["Invalid crane text field."]
	if data.station not in crane.STATIONS or data.motion not in ["","up","down","go:source","go:receiver","go:park"]:
		return ["Unknown crane route."]
	if not data.get("raised") is bool or not data.get("moving") is bool:
		return ["Invalid crane flags."]
	var ride_error: String = ride_shape_error(data.get("ride"))
	if not ride_error.is_empty():
		return [ride_error]
	var riding: bool = not data.ride.is_empty()
	if riding and (not data.motion.is_empty() or not data.raised or data.moving):
		return ["A ridden hook is held still and up."]
	if not (data.get("progress") is float or data.get("progress") is int) or not is_finite(data.progress) or data.progress<0 or data.progress>1:
		return ["Invalid crane progress."]
	if data.motion.is_empty() and (data.moving or data.progress!=0):
		return ["Idle crane has motion progress."]
	if data.motion=="up" and data.raised or data.motion=="down" and not data.raised:
		return ["Invalid crane elevation transition."]
	if data.motion.begins_with("go:") and (not data.raised or data.motion.get_slice(":",1)==data.station):
		return ["Crane travel requires Up and a different location."]
	if data.station=="park" and (not data.raised or data.motion in ["up","down"]):
		return ["Crane must remain raised at parking."]
	if not data.get("endpoints") is Dictionary or data.endpoints.size()!=crane.required_ends:
		return ["Invalid magnetic connectors."]
	var count = 0
	var held = 0
	var occupied: Array = []
	for id in crane.END_IDS:
		var end = data.endpoints.get(id)
		if not end is Dictionary or end.size()!=2 or not end.get("state") is String or not end.get("point") is String:
			return ["Invalid magnetic connector fields."]
		if end.state not in ["stowed","held","attached"]:
			return ["Invalid magnetic connector state."]
		if end.state == "attached":
			if end.point not in crane.POINT_IDS or end.point in occupied:
				return ["Invalid or occupied magnetic point."]
			if crane.config.spec.get("point_ends",{}).has(end.point) and crane.config.spec.point_ends[end.point]!=id:
				return ["Crane endpoint has the wrong lifting adapter."]
			count += 1
			occupied.append(end.point)
		elif not end.point.is_empty():
			return ["Detached magnet retains a point."]
		if end.state == "held":
			held += 1
	var model: AssemblyModel = crane.game.model if candidate==null else candidate
	if held>1 or held>0 and model.hands_occupied():
		return ["Conflicting hand payloads."]
	var spec: Dictionary=crane.config.spec
	var guide=crane._guide()
	if guide!=null:
		var guide_state: Dictionary=_world.get("equipment",{}).get(spec.guided_receiver,guide.capture())
		if guide_state.get("active",guide.active) and data.station=="receiver" and not data.raised and data.motion.is_empty():
			var guide_errors: Array[String]=guide.validate_crane(data,model,guide_state)
			return guide_errors if not guide_errors.is_empty() else inactive_errors(crane,model,crane.uid)

	if (data.raised or not data.motion.is_empty()) and (held>0 or count>0 and count!=crane.required_ends):
		return ["Crane moved with incomplete magnetic connectors."]
	var item: Dictionary = crane._record(model)
	var rack = item.location in ["support:"+crane.source_support,"station:"+crane.source_support]
	var carried = crane._crane_owned(model)
	var installed = crane._installed(model)
	var delivered: bool=crane.assembly_payload and item.parent==spec.get("follow_owner","__none__")
	if not rack and not carried and not installed and not delivered and not (crane.assembly_payload and count==0 and declared_assembly_support(crane,crane.uid,model)):
		return ["Unsupported crane load owner."]
	if delivered and count>0:
		return ["Transferred assembly is no longer at the crane receiver."]
	if crane.hardware_count(model)>0 and not installed:
		return ["Hardware has no installed beam."]
	var secure=crane.secured(model)
	var receiver=crane._receiver_station()
	if guide!=null:
		secure=installed and guide.retained(_world.get("equipment",{}).get(spec.guided_receiver,guide.capture()),model)
	# A station judges the assemblies it supports; a fitted item's slot milestone secures it.
	elif _world.has("equipment") and crane.assembly_payload and receiver!=null:
		secure=receiver.support_secured(crane.uid,model,_world.equipment.get(spec.receiver_equipment,{}))
	if installed and count<crane.required_ends and not secure and not crane._seat_holds(model):
		return ["Unsecured connection lost its magnets."]
	if count>0 and data.station=="park" or data.motion=="go:park" and count>0:
		return ["Loaded crane cannot park."]
	if count>0 and rack and (data.station!="source" or data.raised or data.motion not in ["","up"] or data.progress>=.1):
		return ["Rack ownership contradicts crane movement."]
	if count>0 and installed and (data.station!="receiver" or data.raised or not data.motion.is_empty()) and not (spec.get("receiver_contact",false) and data.station=="receiver" and not data.raised and data.motion=="up" and data.progress<.1):
		return ["Installed beam cannot travel with crane."]
	if data.ride.has("load") and not carried:
		return ["Ridden load is not on the crane."]
	if data.ride.has("hook") and (count>0 or carried):
		return ["Empty ridden hook holds a load."]
	if carried:
		if count!=crane.required_ends or data.station=="park":
			return ["Suspended load lacks magnetic connectors."]
		if not data.raised and data.motion!="up":
			return ["Suspended beam has no lifting motion."]
		if data.station=="source" and data.motion=="up" and data.progress<.1:
			return ["Crane took source ownership before taking weight."]
	var inactive=inactive_errors(crane,model,crane.uid)
	if not inactive.is_empty():
		return inactive
	# A receiving station holds still while the crane is attached to the load seated on it.
	if count > 0 and installed and _world.has("equipment") and guide==null and receiver!=null:
		var station_errors: Array[String]=receiver.validate_crane(data,model,_world.equipment.get(spec.receiver_equipment,{}))
		if not station_errors.is_empty():
			return station_errors
	if crane.assembly_payload and carried and _world.has("fixtures"):
		var hung: Transform3D=Codec.to_pose(data.ride.load) if data.ride.has("load") else crane.load_pose(crane._path(data.station,data.raised,data.motion,data.progress))
		if not Codec.to_pose(_world.fixtures[crane.uid]).is_equal_approx(hung):
			return ["Suspended assembly pose disagrees with its crane route."]
	return []

## During a guided lift the load also carries its progress along the route.
## A ridden hook saves `{}`, `{"hook": point}` (empty) or `{"load": pose}`.
static func ride_shape_error(data: Variant) -> String:
	if not data is Dictionary:return "Invalid crane ride."
	if data.is_empty():return ""
	if data.size()==1 and data.has("hook") and Codec.valid_vector(data.hook):return ""
	if data.has("load") and Codec.valid_pose(data.load):
		if data.size()==1:return ""
		if data.size()==2 and data.has("lift"):return ""
	return "Invalid crane ride."

## Every crane load besides the active one must sit on a declared support or
## be secured where it was installed.
static func inactive_errors(crane, model: AssemblyModel, active_uid: String) -> Array[String]:
	for key in crane.tasks:
		var spec: Dictionary = crane.tasks[key]
		if spec.load_uid == active_uid or not model.kept_out(spec.owner).is_empty():
			continue
		var other: Dictionary = crane._record(model,spec.load_uid)
		if spec.get("payload","")=="assembly":
			if declared_assembly_support(crane,spec.load_uid,model):
				continue
			return ["Inactive crane assembly has no declared support."]
		if other.location == "installed":
			if other.owner != spec.owner or other.slot != spec.slot or not model.milestone(spec.owner,spec.secured.milestone):
				return ["Inactive crane task has unsecured work."]
		elif other.location != "support:"+spec.source_support:
			return ["Inactive crane load is off its rig."]
	return []

static func declared_assembly_support(crane, identity: String, model: AssemblyModel) -> bool:
	var record: Dictionary=model.assemblies[identity]
	# After landing, another machine can take over (the trial winch and
	# its pegs, for example). Its own save validates the exact stage.
	# Only a rest explicitly assigned to this load can do that.
	if record.location.begins_with("support:"):
		var rest: String = record.location.trim_prefix("support:")
		if rest != crane.support and identity in model.support_definitions.get(rest,{}).get("assembly_ids",[]) and model.support_error(identity,rest).is_empty():
			return true
	for entry in crane.tasks.values():
		if entry.load_uid!=identity:
			continue
		# The pilot door travels from its own bench to the vertical rack
		# before the crane is allowed to take it. The bench validates Send.
		if identity in ["pilot_door","intake_right","intake_left"]:
			var bench: String = model.definitions.assemblies[record.definition].only_station
			if record.location in ["loose","held","station:"+bench,"station:"+entry.source_support]:return true
		# A bench-built assembly begins as hand stock before the crane takes it.
		if model.definitions.assemblies[record.definition].get("crane_when_ready",false) and record.location in ["loose","held","station:"+entry.source_support]:
			return true
		if record.location=="support:"+entry.source_support or record.location=="support:"+entry.get("receiver_support",""):
			return true
		if record.parent==entry.get("follow_owner","__none__"):
			return true
		if not entry.slot.is_empty() and record.parent==entry.owner and record.parent_slot==entry.slot and model.milestone(entry.owner,entry.secured.milestone):
			return true
	return false

static func validate_other_task(crane, data: Dictionary, candidate: AssemblyModel, world: Dictionary) -> Array[String]:
	# A detached validator uses the candidate task contract; it never changes
	# live meshes/endpoints/selected task while rejecting a save.
	var probe = crane.get_script().new()
	probe.game = crane.game
	probe.layout = crane.layout
	probe.tasks = crane.tasks
	probe.task = data.task
	probe._configure_task(crane.layout.crane_contract(data.task))
	var errors: Array[String] = probe.validate(data,candidate,world)
	probe.free()
	return errors
