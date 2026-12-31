extends CraneReceiver
## Complementary crane/guide support: no unowned or remotely fastened core.
const Codec=preload("res://scripts/pose_codec.gd")
const Sweep=preload("res://scripts/motion_sweep.gd")
var rig_goal: float=0.0
var travel: float=0.0
var goal: float=0.0
var moving=false
var bolts: Array[bool]=[false,false,false,false]
var connected=false
var buttons: Array[Dictionary]=[]
## The buttons' box behind the chest, there only while they can move the core: it hangs on nothing.
var panel: Node3D
# In the same order as the guide commands. The repeated quarters
# share the near quarter's local slot ids.
const QUARTERS := ["core_hinge_quarter","core_quarter_near","core_quarter_bottom","core_quarter_top"]

var connection_nodes: Dictionary={}
var bridge: Node3D
var bridge_shapes: Array[Dictionary]=[]
## The rear end's yoke: it comes down behind the flange, then slides forward into
## the two upper notches, and leaves the same way. `hook` is how far on it is.
const HOOK_TIME=.9
const RigKit=preload("res://scripts/rig_kit.gd")
var yoke: Node3D
## Chest parts whose boxes fill the way in though their models leave it open (tools/core_passage.py).
var passes: Dictionary={}
var yoke_shapes: Array[Dictionary]=[]
var hook: float=-1.0

func setup(workshop: Node3D, definition: Dictionary) -> void:
	game=workshop;spec=definition;equipment_id="core_guide"
	for uid in spec.passes:passes[uid]=true
	panel=Node3D.new();game.runtime.node(spec.owner).add_child(panel);panel.position=AssemblyRuntime.vec(spec.panel)
	game.box(panel,Vector3.ZERO,Vector3(.26,.34,.12),game.material(Color("263a43")))
	for i in range(3):
		var node=game.box(panel,Vector3(0,.11-i*.11,.08),Vector3(.16,.08,.06),game.material(Color("e8b46b")))
		buttons.append(control_entry(node,["advance","stop","return"][i],["Core guide: Next","Core guide: Stop","Core guide: Back"][i],.09))
	for key in ["connection","isolation"]:
		connection_nodes[key]=game.box(game.runtime.node(spec.owner),AssemblyRuntime.vec(spec[key]),Vector3(.10,.10,.06),game.material(Color("e8b46b")))
	bridge=Node3D.new();bridge.name="CraneBridge";add_child(bridge);RigKit.add(bridge,"core_bridge","Bridge")
	yoke=Node3D.new();yoke.name="CraneYoke";add_child(yoke);RigKit.add(yoke,"core_yoke","Yoke")
	bridge_shapes=_solids(spec.bridge.shapes);yoke_shapes=_solids(spec.yoke.shapes)
	_watch_claims()
	_pose()

func _solids(pieces: Array) -> Array[Dictionary]:
	var result: Array[Dictionary]=[]
	for piece in pieces:
		var shape=BoxShape3D.new();shape.size=AssemblyRuntime.vec(piece.size)
		result.append({"shape":shape,"transform":Transform3D(Basis(Vector3.BACK,deg_to_rad(float(piece.get("turn",0)))),AssemblyRuntime.vec(piece.at))})
	return result

func _record(model: AssemblyModel=null) -> Dictionary:return (game.model if model==null else model).assemblies[spec.uid]
## A ridden core is driven into its dock by the crane: held C on the platform
## carries it along the guide (user decision, 2026-12-19). The guide only guides;
## once seated the dock holds it and the rider releases the aft magnet.
func _ridden() -> bool:
	var crane=_crane()
	return crane!=null and crane.ride!=null and crane.ride.seat_holds(_crane_task())
func _seated() -> bool:return active and is_equal_approx(travel,spec.travel) and _record().parent==spec.owner
## Whether held C from the crane platform still has guide travel to drive.
func ride_drives() -> bool:return active and _ridden() and not _seated()
## Held C (`way` below 0) drives it in, held Space brings it back as far as the crane
## set it down, and letting go stops it. At the captured stop the forward magnet lets go
## and the rig folds aft, as the guide's own sequence did; on the way back it unfolds and takes hold.
func ride_drive(way: float) -> String:
	var still := way==0 or way>0 and is_zero_approx(travel)
	if moving and (still or (goal>travel)!=(way<0)):moving=false;_pose()
	if still or moving:return hold_reason()
	if way<0 and travel>=spec.capture-.0001:_hold_front(false)
	elif way>0 and travel<=spec.capture+.0001 and rig==0:_hold_front(true)
	# A blocked core tries again each tick: what stopped it stays said until it moves.
	var stopped := hold_reason()
	var error := request("advance" if way<0 else "return")
	return error if not error.is_empty() else stopped
func _hold_front(on: bool) -> void:
	if has_point(spec.front_point)==on:return
	var crane=_crane()
	crane.endpoints[crane.config.spec.point_ends[spec.front_point]]={"state":"attached" if on else "stowed","point":spec.front_point if on else ""}
	crane._refresh()
## The seat the crane is driving the core toward, for the ride's ghost.
func ride_target() -> Variant:return load_pose(spec.travel) if active and not _seated() else null
func load_pose(value: float=-1) -> Transform3D:
	return game.runtime.node(spec.owner).global_transform*Transform3D(Basis.IDENTITY,AssemblyRuntime.vec(spec.seat)+Vector3.BACK*(spec.travel-(travel if value<0 else value)))
func has_point(point: String, state: Dictionary={}) -> bool:
	var crane=_crane()
	if state.is_empty():
		if crane==null or crane.uid!=spec.uid:return false
		state=crane.capture()
	return state.endpoints.values().any(func(end):return end.state=="attached" and end.point==point)
func retained(state: Dictionary={},_model: AssemblyModel=null) -> bool:return (bolts if state.is_empty() else state.bolts).all(func(value):return value)
func secured(state: Dictionary={},_model: AssemblyModel=null) -> bool:return retained(state) and (connected if state.is_empty() else state.connected)
func _local_receiving_error() -> String:
	return "" if not moving else "Stop the core guide"
func accept() -> String:
	var error=receiving_error()
	if not error.is_empty():return error
	if active:return _back()
	active=true;travel=0;goal=0;_pose();return ""
func departure_error() -> String:
	if moving:return "Stop the core guide"
	if is_zero_approx(travel) and has_point(spec.front_point) and has_point(spec.aft_point):return ""
	if is_equal_approx(travel,spec.travel) and retained() and _crane().attached_count()==0:return ""
	if is_equal_approx(travel,spec.travel):
		if not retained():return "Fasten the core bolts"
		return "Release the rear magnet" if connected or _ridden() else "Connect the power core"
	return "Attach both magnets" if is_zero_approx(travel) else _back()
## Back takes the core out again: what stands in its way, or its own button.
func _back() -> String:
	if connected:return "Unplug the core"
	if bolts.any(func(value):return value):return "Undo the core bolts"
	return ask("return","Press Back")
func depart() -> void:
	if is_zero_approx(travel):
		active=false
		_sync_claims()

func _bolt(i: int) -> MeshInstance3D:
	var owner: String = QUARTERS[i]
	var sid := "PC-H16-CAPTIVE__C003" if i==0 else "PC-H16-CAPTIVE__C001"
	return game.equipment.get_equipment("core_controls")._part(owner,sid) as MeshInstance3D

func controls() -> Array[Dictionary]:
	var result: Array[Dictionary]=[]
	for entry in buttons:
		if not panel.visible:break
		var control=entry.duplicate();control.point=control.node.global_position;result.append(control)
	if _record().parent==spec.owner:
		for i in 4:
			var bolt := _bolt(i)
			if bolt:
				result.append(control_entry(bolt,"bolt:"+str(i),"Core bolt",.065,{"verb":"Loosen" if bolts[i] else "Fasten","point":bolt.to_global(Vector3(0,.045,0)),"allowed":[game.runtime.node(QUARTERS[i])],"allow_body_hit":true}))
	if not _seated():return result
	for key in connection_nodes:result.append(control_entry(connection_nodes[key],key,"Rear plug",.08,{"verb":"Connect" if key=="connection" else "Disconnect","point":connection_nodes[key].global_position}))
	return result

const MANUAL_COMMANDS=["next:capture","next:seat","secure_bolts","connection"]
func manual_control_actions(objective: Dictionary) -> Array:
	var command := str(objective.get("command",""))
	# Rig panel buttons get no cue.
	if command.begins_with("next:"):return []
	if command=="secure_bolts":
		var result: Array = []
		for i in bolts.size():
			if not bolts[i]:result.append("bolt:"+str(i))
		return result
	return [command]

func manual_commands() -> Array:return MANUAL_COMMANDS
func command_label(action: String, _task: String="") -> String:
	if action.begins_with("next:"):return "Next"
	match action:
		"secure_bolts":return "Fasten the four bolts"
		"connection":return "Connect the rear plug"
	return ""
func manual_subject(objective: Dictionary) -> String:
	var command := str(objective.get("command",""))
	return "Core guide" if command.begins_with("next:") else "Core" if command in ["secure_bolts","connection"] else ""
## Travel keeps the stop already reached while the guide is still moving.
func manual_state() -> Dictionary:
	var state := {"stop":_arrived_stop(),"connected":connected}
	for i in bolts.size():state["bolt:"+str(i)]=bolts[i]
	return state
func manual_effect(objective: Dictionary) -> Dictionary:
	match str(objective.get("command","")):
		"next:capture":return {"stop":"capture"}
		"next:seat":return {"stop":"seat"}
		"secure_bolts":
			var effect: Dictionary = {}
			for i in 4:effect["bolt:"+str(i)]=true
			return effect
		"connection":return {"connected":true}
	return {}
func manual_count(objective: Dictionary) -> Vector2i:
	if str(objective.get("command",""))!="secure_bolts":return Vector2i(-1,-1)
	var done := 0
	for value in bolts:
		if value:done+=1
	return Vector2i(done,4)
func _arrived_stop() -> String:
	if spec.is_empty():return "approach"
	var capture := float(spec.capture)
	var seated := float(spec.travel)
	if moving:
		if travel<capture-.0001:return "approach"
		if travel<seated-.0001:return "capture"
		return "seat"
	if is_equal_approx(travel,seated):return "seat"
	if is_equal_approx(travel,capture):return "capture"
	return "approach"

func rig_error(action: String, point: String) -> String:
	if moving:return "Stop the core guide"
	if action=="detach":
		if point==spec.front_point:
			return "" if is_equal_approx(travel,spec.capture) and has_point(spec.aft_point) else "Keep the front magnet on"
		return "" if (secured() or _ridden() and _seated()) and is_equal_approx(travel,spec.travel) else "Keep the rear magnet on"
	# Back at the capture stop, it reaches forward again.
	if point==spec.front_point and (rig>0 or travel>spec.capture+.0001):return _back()
	return ""

func action_error(action: String) -> String:
	if game.paused:return Refusal.PAUSED
	if action=="stop":return ""  # a stop with nothing moving does nothing
	if not active:return "Bring the core over"
	var receiving=receiving_error()
	if not receiving.is_empty():return receiving
	if moving:return "Stop the core guide"
	var error=game.hands.error(equipment_id)
	if not error.is_empty():return error
	if action.begins_with("bolt:"):
		var index=action.get_slice(":",1).to_int()
		if index<0 or index>=4:return "Unknown captive bolt."
		if _record().parent!=spec.owner:return "Core goes in first"
		if bolts[index] and connected:return "Unplug the core"
		if not has_point(spec.aft_point) and not _ridden():return "Attach the rear magnet"
		return ""
	if action in ["connection","isolation"]:
		if _record().parent!=spec.owner or not bolts.all(func(value):return value):return "Fasten the core bolts"
		if action=="connection" and not has_point(spec.aft_point) and not _ridden():return "Keep the rear magnet on"
		return ""
	if action not in ["advance","return"]:return "Unknown core guide command."
	if connected or bolts.any(func(value):return value):return _back()
	var crane=_crane()
	if crane.uid!=spec.uid or crane.task!=_crane_task() or crane.station!="receiver" or crane.raised or not crane.motion.is_empty():return Refusal.LOWER_CRANE
	if not has_point(spec.aft_point):return "Keep the rear magnet on"
	if action=="advance":
		if is_equal_approx(travel,spec.travel):return "Fasten the core bolts"
		if travel<spec.capture-.0001 and not has_point(spec.front_point):return "Attach both magnets"
		if travel>=spec.capture-.0001 and (has_point(spec.front_point) or not crane.hand_payload().is_empty()):return "Remove the front magnet"
	else:
		if is_zero_approx(travel):return ask("advance","Press Next") if action_error("advance").is_empty() else action_error("advance")
		if travel<=spec.capture+.0001 and rig==0 and not has_point(spec.front_point):return "Attach the front magnet"
	return receiving_error()

func request(action: String) -> String:
	var error=action_error(action)
	if not error.is_empty():return error
	if action=="stop":moving=false
	elif action.begins_with("bolt:"):
		var i=action.get_slice(":",1).to_int();bolts[i]=not bolts[i]
	elif action in ["connection","isolation"]:connected=action=="connection"
	else:
		if _record().parent==spec.owner:
			var previous=game.runtime.node(spec.uid).global_transform
			var result: Dictionary=game.model.undo_supported(spec.owner,spec.support,spec.slot)
			if not result.ok:return result.error
			game.runtime.node(spec.uid).reparent(game);game.runtime.node(spec.uid).global_transform=previous
			game.refresh_assembly_collision(spec.owner)
		if action=="return" and travel<=spec.capture+.0001 and rig==0 and _record().location=="support:"+spec.support:
			error=game.model.transfer_supported_assembly(spec.uid,spec.support,"crane_rigging")
			if not error.is_empty():return error
		goal=(spec.capture if travel<spec.capture-.0001 else spec.travel) if action=="advance" else (spec.capture if travel>spec.capture+.0001 else 0.0)
		if action=="advance" and travel>=spec.capture-.0001:rig_goal=1
		if action=="return" and is_equal_approx(travel,spec.capture) and rig>0:rig_goal=0;goal=travel
		moving=true
	blocked_reason="";_pose();return ""

func beam_pose(frame: Transform3D=Transform3D.IDENTITY, amount: float=-1) -> Transform3D:
	if frame==Transform3D.IDENTITY:frame=load_pose()
	if amount<0:amount=rig
	return Transform3D(Basis.IDENTITY,frame*AssemblyRuntime.vec(spec.rig.full_center).lerp(AssemblyRuntime.vec(spec.rig.aft_center),amount))
func rig_solids(frame: Transform3D, amount: float=0.0) -> Array[Dictionary]:
	var beam_frame=beam_pose(frame,amount)
	var beam_shape=BoxShape3D.new();beam_shape.size=AssemblyRuntime.vec(spec.rig.full_size).lerp(AssemblyRuntime.vec(spec.rig.aft_size),amount)
	var result: Array[Dictionary]=[{"shape":beam_shape,"world":beam_frame}]
	var pairs=[[beam_frame.origin,Vector3(beam_frame.origin.x,spec.rig.overhead_y,beam_frame.origin.z)]]
	for index in range(2):
		var point: String=spec.front_point if index==0 else spec.aft_point
		var anchor=beam_frame.origin+AssemblyRuntime.vec(spec.rig.full_anchors[index]).lerp(AssemblyRuntime.vec(spec.rig.aft_anchors[index]),amount)
		var contact=frame*AssemblyRuntime.vec(spec.rig.contacts[index])
		var endpoint=contact if has_point(point) else anchor-Vector3.UP*spec.rig.stow_drop
		pairs.append([anchor,endpoint])
		if not has_point(point):
			var adapter=Transform3D(Basis.IDENTITY,endpoint-AssemblyRuntime.vec(spec.bridge.position if index==0 else spec.yoke.position))
			for entry in (bridge_shapes if index==0 else yoke_shapes):result.append({"shape":entry.shape,"world":adapter*entry.transform})
	for pair in pairs:
		var direction: Vector3=pair[1]-pair[0]
		var shape=BoxShape3D.new();shape.size=Vector3(.025,maxf(.001,direction.length()),.025)
		result.append({"shape":shape,"world":Transform3D(Basis(Quaternion(Vector3.UP,direction.normalized())),(pair[0]+pair[1])/2)})
	return result

func transport_shapes() -> Array[Dictionary]:
	var result: Array[Dictionary]=[]
	if has_point(spec.front_point):result.append_array(bridge_shapes)
	if has_point(spec.aft_point):result.append_array(yoke_shapes)
	return result
func motion_error(from: float,to: float) -> String:
	var body=game.runtime.node(spec.uid)
	var shapes: Array[Dictionary] = []
	Sweep.collect_shapes(body,body.global_transform.affine_inverse(),shapes)
	shapes.append_array(transport_shapes())
	var ignored: Array[RID]=game.leg_layout.blockout.rids_for_groups(["crane_bridge"]);Sweep.collect_rids(body,ignored)
	var groups: Array=[{"shapes":shapes,"margin":0.0001,"error":Refusal.IN_THE_WAY,"past":passes},{"shapes_at":func(frame: Transform3D,_p: float)->Array:return rig_solids(frame,rig),"margin":.001,"error":Refusal.IN_THE_WAY}]
	_with_platform(groups,ignored,func(frame: Transform3D,_p: float)->Transform3D:return beam_pose(frame,rig))
	return Sweep.sweep(get_world_3d().direct_space_state,groups,maxi(1,ceili(absf(to-from)/.01)),func(p: float)->Transform3D:return load_pose(lerpf(from,to,p)),PhysicsLayers.ALL,ignored,equipment_id).get("error","")

## A ridden core carries the crane platform and its rider with the hook: they
## move with the guide's beam, so they are swept, not obstacles.
func _with_platform(groups: Array, ignored: Array[RID], beam_at: Callable) -> void:
	var crane=_crane()
	if crane==null or crane.ride==null or not crane.ride.visible:return
	ignored.append_array(crane.ride.platform_rids())
	var ride=crane.ride
	groups.append({"shapes_at":func(frame: Transform3D,p: float)->Array:return ride.platform_shapes_at(beam_at.call(frame,p)),"margin":.001,"error":Refusal.IN_THE_WAY})

func physics(delta: float) -> void:
	if game.paused:return
	if moving:
		if not is_equal_approx(rig,rig_goal):
			var next_rig=move_toward(rig,rig_goal,delta*.5)
			var ignored: Array[RID]=game.leg_layout.blockout.rids_for_groups(["crane_bridge"]);Sweep.collect_rids(game.runtime.node(spec.uid),ignored)
			var groups: Array=[{"shapes_at":func(frame: Transform3D,p: float)->Array:return rig_solids(frame,lerpf(rig,next_rig,p)),"margin":.001,"error":Refusal.IN_THE_WAY}]
			_with_platform(groups,ignored,func(frame: Transform3D,p: float)->Transform3D:return beam_pose(frame,lerpf(rig,next_rig,p)))
			blocked_reason=Sweep.sweep(get_world_3d().direct_space_state,groups,maxi(1,ceili(absf(next_rig-rig)*30)),func(_p: float)->Transform3D:return load_pose(),PhysicsLayers.ALL,ignored,equipment_id).get("error","")
			if not blocked_reason.is_empty():moving=false;_pose();return
			rig=next_rig;moving=not is_equal_approx(rig,rig_goal) or not is_equal_approx(travel,goal);_pose();return
		var next=move_toward(travel,goal,delta*.30)
		blocked_reason=motion_error(travel,next)
		if not blocked_reason.is_empty():moving=false;_pose();return
		travel=next
		if is_equal_approx(travel,spec.capture) and _record().location=="support:crane_rigging":
			blocked_reason=game.model.transfer_supported_assembly(spec.uid,"crane_rigging",spec.support)
		if is_equal_approx(travel,spec.travel) and _record().parent.is_empty():
			game.runtime.node(spec.uid).global_transform=load_pose()
			var result: Dictionary=game.model.install_supported(spec.owner,spec.slot,spec.uid,spec.support)
			if result.ok:game.runtime.mount(spec.owner,spec.slot,spec.uid);game.refresh_assembly_collision(spec.owner)
			else:blocked_reason=result.error
		moving=not is_equal_approx(travel,goal) and blocked_reason.is_empty()
		_pose()
	var on: float=1.0 if has_point(spec.aft_point) else 0.0
	var sliding: bool=hook>=0 and hook!=on
	hook=on if hook<0 else move_toward(hook,on,delta/HOOK_TIME)
	if sliding and hook==on:_crane()._refresh()
	else:refresh_rig()

## The yoke where `hook` has it, its connector and cable with it.
func _pose_yoke(crane: Node, amount: float) -> void:
	var aft_end: String=crane.config.spec.point_ends[spec.aft_point]
	var at: Vector3=AssemblyRuntime.vec(spec.yoke.position)
	var core: Transform3D=game.runtime.node(spec.uid).global_transform
	if hook==1 or hook<0 and has_point(spec.aft_point):yoke.global_transform=core;return
	var anchor: Vector3=crane.beam.global_position+AssemblyRuntime.vec(spec.rig.full_anchors[1]).lerp(AssemblyRuntime.vec(spec.rig.aft_anchors[1]),amount)
	var hanging:=Transform3D(Basis.IDENTITY,(crane.end_nodes[aft_end].global_position if hook<=0 else anchor-Vector3.UP*spec.rig.stow_drop)-at)
	if hook<=0:yoke.global_transform=hanging;return
	var behind:=core.translated_local(Vector3.BACK*float(spec.yoke.back))
	yoke.global_transform=hanging.interpolate_with(behind,smoothstep(0.0,.6,hook)) if hook<.6 else behind.interpolate_with(core,smoothstep(.6,1.0,hook))
	crane.end_nodes[aft_end].global_transform=Transform3D(Basis.IDENTITY,yoke.global_transform*at)
	crane._line(crane.cables[aft_end],anchor,yoke.global_transform*at,1)

func refresh_rig() -> void:
	var crane=_crane()
	bridge.visible=crane!=null and crane.uid==spec.uid;yoke.visible=bridge.visible
	if not bridge.visible:hook=-1;return
	var amount=rig if active and crane.task==_crane_task() else 0.0
	crane.size_spreader(AssemblyRuntime.vec(spec.rig.full_size).lerp(AssemblyRuntime.vec(spec.rig.aft_size),amount))
	_pose_yoke(crane,amount)
	var end_id=""
	for id in crane.endpoints:
		if crane.endpoints[id].point==spec.front_point:end_id=id
	if not end_id.is_empty():bridge.global_transform=game.runtime.node(spec.uid).global_transform;return
	var forward_end: String=crane.config.spec.point_ends[spec.front_point]
	var held=crane.endpoints[forward_end].state=="held"
	bridge.global_transform=Transform3D(Basis.IDENTITY,crane.end_nodes[forward_end].global_position-AssemblyRuntime.vec(spec.bridge.handle if held else spec.bridge.position))

func _pose() -> void:
	_sync_claims()
	if active and _record().parent.is_empty():
		var body: CollisionObject3D=game.runtime.node(spec.uid);body.global_transform=load_pose();body.force_update_transform()
		PhysicsServer3D.body_set_state(body.get_rid(),PhysicsServer3D.BODY_STATE_TRANSFORM,body.global_transform)
	if game.equipment!=null and game.equipment.get_equipment("core_controls")!=null:
		game.equipment.get_equipment("core_controls")._queue()
	for node in connection_nodes.values():node.visible=_seated()
	if panel!=null:panel.visible=active and not bolts.any(func(value):return value)
	if _crane()!=null:_crane()._refresh()
	refresh_rig()

func status_text() -> String:
	return "CORE GUIDE / "+("awaiting crane" if not active else "moving" if moving else "seated" if is_equal_approx(travel,spec.travel) else "captured stop" if is_equal_approx(travel,spec.capture) else "rear approach")+"\n"+(blocked_reason if not blocked_reason.is_empty() else "%d / 4 captive bolts · %s"%[bolts.count(true),"connected" if connected else "isolated"])
func capture() -> Dictionary:return {"version":1,"active":active,"rig":rig,"rig_goal":rig_goal,"travel":travel,"goal":goal,"moving":moving,"bolts":bolts.duplicate(),"connected":connected}

func validate_crane(crane: Dictionary, model: AssemblyModel, state: Dictionary={}) -> Array[String]:
	var data=capture() if state.is_empty() else state
	var forward=has_point(spec.front_point,crane);var aft=has_point(spec.aft_point,crane)
	if not data.active:return ["No guided core operation is active."]
	if data.travel<spec.capture-.0001 and (not forward or not aft):return ["Uncaptured core needs both magnetic connectors."]
	if data.travel>=spec.capture-.0001 and not aft and not (is_equal_approx(data.travel,spec.travel) and (retained(data) or _ridden())):return ["Core needs aft crane support through retention and connection."]
	if data.travel>spec.capture+.0001 and forward:return ["Forward bridge cannot remain inside the captured guide."]
	if data.rig>0 and forward:return ["Folded core rig cannot carry the forward bridge on the load."]
	if data.travel>spec.capture+.0001 and data.rig!=1:return ["Deep core insertion requires the folded aft rig."]
	if data.moving and crane.endpoints.values().any(func(end):return end.state=="held"):return ["Guided core movement has an unstowed crane end."]
	var expected="support:crane_rigging" if data.travel<spec.capture-.0001 else "support:"+spec.support
	if is_equal_approx(data.travel,spec.capture) and data.goal==0:expected="support:crane_rigging"
	if is_equal_approx(data.travel,spec.travel):expected="parent"
	if model.assemblies[spec.uid].location!=expected:return ["Core guide ownership disagrees with captured travel."]
	return []

func validate(data: Variant,candidate: AssemblyModel=null,world: Dictionary={}) -> Array[String]:
	if not Codec.same_keys(data,capture().keys()) or data.version!=1:return ["Invalid core guide state."]
	for key in ["active","moving","connected"]:
		if not data[key] is bool:return ["Invalid core guide flag."]
	for key in ["rig","rig_goal"]:
		if not Codec.number(data[key],1) or data[key]<0:return ["Invalid core rig progress."]
	if data.rig_goal!=0 and data.rig_goal!=1:return ["Invalid core rig stop."]
	if data.rig!=data.rig_goal and not is_equal_approx(data.travel,spec.capture):return ["Core rig adjustment requires the captured stop."]
	for key in ["travel","goal"]:
		if not Codec.number(data[key],spec.travel) or data[key]<0:return ["Invalid core guide travel."]
	if not data.bolts is Array or data.bolts.size()!=4 or not data.bolts.all(func(value):return value is bool):return ["Invalid captive core bolts."]
	if not [0.0,float(spec.capture),float(spec.travel)].any(func(value):return is_equal_approx(value,data.goal)):return ["Core guide skips its support stop."]
	if not data.active and (data.travel!=0 or data.rig!=0 or data.moving or data.connected or data.bolts.any(func(value):return value)):return ["Inactive core guide contains work."]
	if data.connected and not data.bolts.all(func(value):return value):return ["Core connection requires all four captive bolts."]
	if data.bolts.any(func(value):return value) and not is_equal_approx(data.travel,spec.travel):return ["Core bolts require flange seating."]
	var model: AssemblyModel=game.model if candidate==null else candidate
	if model.assemblies[spec.uid].location in ["parent","support:"+spec.support] and not data.active:return ["Installed or guided core has no active support state."]
	if data.active:
		if not model.milestone("pelvis","chest_secured"):return ["Guided core requires secured chest support."]
		if world.has("equipment"):
			var crane: Dictionary=world.equipment.service_crane
			if crane.task==_crane_task() and crane.station=="receiver" and not crane.raised and crane.motion.is_empty():
				var errors=validate_crane(crane,model,data)
				if not errors.is_empty():return errors
			elif not is_equal_approx(data.travel,spec.travel) or not (retained(data) or _ridden()):return ["Unsecured guide operation lost its crane."]
		if world.has("fixtures") and model.assemblies[spec.uid].parent.is_empty():
			var parent_pose=Codec.to_pose(world.fixtures[spec.owner])
			var expected=parent_pose*Transform3D(Basis.IDENTITY,AssemblyRuntime.vec(spec.seat)+Vector3.BACK*(spec.travel-data.travel))
			if not Codec.to_pose(world.fixtures[spec.uid]).is_equal_approx(expected):return ["Core pose disagrees with its guide travel."]
	return []

func apply(data: Dictionary) -> void:
	active=data.active;rig=data.rig;rig_goal=data.rig_goal;travel=data.travel;goal=data.goal;moving=data.moving;bolts.assign(data.bolts);connected=data.connected;blocked_reason="";_pose()
