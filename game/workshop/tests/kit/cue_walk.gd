extends RefCounted
## Direction check, the stage runner's observer (manual_cue_*_test): walks every
## manual page a stage works, in the state it opens in, and asks the live
## guidance what is lit and the placement code whether the step can be done
## (playtest 2026-12-25: foot STEP 3 shipped with nothing lit, and STEP 16 was
## refused from every stand). For each objective it checks:
##   fetch    with empty hands, a source that is really there glows;
##   place    holding each thing the objective takes, its place glows and would
##            take it;
##   green    from some floor the player fits on, within reach and in sight, the
##            place turns ready with the part in hand, or asks for the stand's turn;
##   control  machine work glows a visible control the machine accepts now;
##   arrow    follow a lead to the work until its grip lights, then check the
##            arrow on the control and, with it in hand, on the
##            machine's ghost where it shows one (playtest 2026-12-29).
## It looks again after the first and the middle piece, and after the
## machines are saved and loaded. Supplied progress between looks, never player
## evidence: nobody walks here and no press is made.
const Staging=preload("res://scripts/supplied_progress.gd")
const EYE:=1.62
const RADII:=[1.2,1.7,.8,2.1]
const BEARINGS:=12
var game: Node
var guide: Node
var place: Node
var progress: RefCounted
## "owner page objective" -> its row; and every failure as text.
var rows: Dictionary={}
var faults: Array[String]=[]
var _body:=PhysicsShapeQueryParameters3D.new()
var _busy:=false
## Every hole of a page, or only the first and last of each part in an objective.
var every:=OS.has_environment("GUNDAM_CUE_EVERY")
var clock: Dictionary={}
## Parts tried out of the manual's order (_other_order()).
var others:=0
## False while pages outside a split case are only worked (manual_walk.gd).
var looking:=true
func _t(name: String, from: int) -> void:clock[name]=int(clock.get(name,0))+Time.get_ticks_usec()-from

func _init(workshop: Node) -> void:
	game=workshop;guide=game.manual_control_guidance;place=game.manual_placement_guidance;progress=game.manual_progress
	var capsule:=CapsuleShape3D.new();capsule.radius=.27;capsule.height=1.7
	_body.shape=capsule;_body.collision_mask=game.WORLD_MASK

## Every objective of the pages whose build the walk worked, or that it opened on,
## that it never looked at.
func missed() -> Array[String]:
	var result: Array[String]=[]
	var met:={}
	for key in rows:met[key.get_slice(" ",0)+" "+key.get_slice(" ",1)]=true
	for step in progress._order:
		if not met.has("%s %d"%[step.owner,step.page]):continue
		var objectives: Variant=step.definition.get("objectives")
		for index in (objectives.size() if objectives is Array else 1):
			if not rows.has("%s %d %d"%[step.owner,step.page,index if objectives is Array else -1]):result.append("%s p%d.%d %s"%[step.owner,step.page,index+1,step.definition.get("step",step.title)])
	return result

## Pages done between `from` and now that the walk never opened.
func skipped(from: Dictionary) -> Array[String]:
	var result: Array[String]=[]
	for step in progress._order:
		var key:="%s %d"%[step.owner,step.page]
		if progress.status(step.owner,step.page)=="done" and from.get(key,"")!="done" and not rows.keys().any(func(row):return row.begins_with(key+" ")):result.append("%s p%d %s"%[step.owner,step.page,step.definition.get("step",step.title)])
	return result

func states() -> Dictionary:
	sync()
	var result:={}
	for step in progress._order:result["%s %d"%[step.owner,step.page]]=progress.status(step.owner,step.page)
	return result

# ------------------------------------------------------------- the observer
func before_control(_controller: Node, _action: String) -> void:look()

func fill(owner: String, permitted: Array) -> void:
	var allowed: Array=permitted if not permitted.is_empty() else game.runtime.definition(owner).slots.keys()
	look()
	var manual: Array=game.runtime.definition(owner).get("manual",[])
	for page in manual.size():
		if not manual[page].get("slots",[]).any(func(sid):return sid in allowed and _open(owner,sid)):continue
		progress.pinned={"owner":owner,"page":page};sync()
		var step: Dictionary=progress.tracked()
		if step.get("owner","")==owner and int(step.get("page",-1))==page and progress.status(owner,page)!="locked":work_page(owner,page,allowed)
		progress.pinned={};sync()
	Staging.fill(game,owner,permitted)
	look()

## The open page's current objective, looked at as it stands.
func look() -> void:
	if _busy:return
	_busy=true
	sync();probe("opens")
	_busy=false

## One page's hand work. Look before the first piece, after it and halfway.
## Try the first and last place per kind, or every place with GUNDAM_CUE_EVERY.
func work_page(owner: String, page: int, allowed: Array) -> void:
	_busy=true
	var tried_first:=false
	var guard:=0
	while guard<400:
		guard+=1
		var step: Dictionary=progress.tracked()
		if step.get("owner","")!=owner or int(step.get("page",-1))!=page:break
		var open: Array=place.objective_slots(step).filter(func(sid):return sid in allowed and _open(owner,sid) and game.model.slot_definition(owner,sid).has("accepts"))
		if open.is_empty():break
		if not looking:
			# Another case's page: its work without the looks, all its pieces at once.
			var bare: Array=open.duplicate()
			if Staging.fill(game,owner,open)==0:break
			for sid in bare:
				if not _open(owner,sid):placed(owner,sid)
			sync()
			continue
		var before: int=open.size()
		if guard==1:probe("opens")
		var moved:=false
		var sampled:={}
		for sid in open:sampled.get_or_add(game.model.slot_definition(owner,sid).accepts,[]).append(sid)
		for batch in _fills(owner,open,sampled):
			var sid: String=batch.front()
			if not _ready(owner,sid):continue
			if every or sid in [sampled[game.model.slot_definition(owner,sid).accepts][0],sampled[game.model.slot_definition(owner,sid).accepts][-1]]:hold(owner,sid,"piece")
			var t:=Time.get_ticks_usec()
			var put: int=Staging.fill(game,owner,batch,batch.size())
			_t("fill",t)
			if batch.size()>1 and put!=batch.size():fault(current(),"supplied","only %d of %d repeats fitted"%[put,batch.size()])
			if put==0:continue
			for piece in batch:
				if not _open(owner,piece):placed(owner,piece)
			moved=true;sync()
			if not tried_first and before>1:
				tried_first=true
				if _hand_work():probe("one in")
			elif batch.back()==open[before/2] and _hand_work():probe("half in")
		if not moved:break
	_busy=false

## Share a stock scan, collision rebuild and manual refresh between observations.
## Staging still installs every identity and checks every gate in definition order.
## Keep each sampled place on its own, including the last approach after all
## intervening pieces are in. A dependent or mixed row keeps single-piece fills.
func _fills(owner: String, open: Array, sampled: Dictionary) -> Array:
	if not every and owner.begins_with("booster_") and open.size()>4 and sampled.size()==1:
		var ordered: Array=game.runtime.definition(owner).slots.keys().filter(func(sid):return sid in open)
		if ordered==open and open.all(func(sid):
			var spec: Dictionary=game.model.slot_definition(owner,sid)
			return place._carry(spec.accepts) in ["hand","pocket"] and not spec.has("hold") and not spec.get("support_required",false) and _ready(owner,sid)):
			var split:=open.size()/2+1
			return [[open.front()],open.slice(1,split),open.slice(split,-1),[open.back()]]
	return open.map(func(sid):return [sid])

## A supplied piece leaves its machine work undone: what only its screws hold still hangs on the floor hoist.
func placed(owner: String, sid: String) -> void:
	if game.model.slot_definition(owner,sid).has("hold"):hang_fitted(game,owner,sid)

## Whether pieces are still what the page asks for: machine work is looked at once its machine
## has come to it (manual_walk.gd _settled()).
func _hand_work() -> bool:return place.machine_load(current().step).is_empty() and not place.objective_slots(current().step).is_empty() if not current().is_empty() else false

# --------------------------------------------------------------- the looks
func sync() -> void:
	var t:=Time.get_ticks_usec()
	# No frame goes by here: the racks and what the hoist sees on them follow the stock at once.
	var hoist: Node3D=game.equipment.get_equipment("floor_hoist")
	if hoist!=null and hoist._dirty:
		if game.storage!=null:game.storage.refresh()
		hoist._reconcile()
	progress._queued=false;progress.refresh()
	_t("refresh",t);t=Time.get_ticks_usec()
	progress.updated.emit()
	_t("updated",t)

func current() -> Dictionary:
	var step: Dictionary=progress.tracked()
	if step.is_empty():return {}
	return {"step":step,"index":int(progress.evaluation(str(step.owner),int(step.page)).get("current",-1)),"objective":place.current_objective(step)}

func label(at: Dictionary) -> String:
	return "%s p%d.%d %s"%[at.step.owner,at.step.page,at.index+1,at.step.definition.get("step",at.step.get("title",""))]

func row(at: Dictionary) -> Dictionary:
	return rows.get_or_add("%s %d %d"%[at.step.owner,at.step.page,at.index],{"page":label(at),"step":"%s STEP %d OF %d"%[at.step.chapter.title,at.step.index,at.step.count],"title":at.step.get("title",""),"fetch":"","place":"","green":"","control":"","tries":0,"greens":0})

func fault(at: Dictionary, state: String, what: String) -> void:
	var text:="%s (%s): %s"%[label(at),state,what]
	if text not in faults:faults.append(text)

## What is lit now with the hands as they are, and whether the objective's own
## things can be held and placed.
func probe(state: String) -> void:
	var at:=current()
	if at.is_empty():return
	var seen:=row(at)
	if not looking:return
	var step: Dictionary=at.step
	var slots: Array=place.objective_slots(step)
	var load: Dictionary=place.machine_load(step) if place.has_method("machine_load") else {}
	if at.objective.get("command")=="shelve":
		var id: String = step.owner
		if not place.placements().any(func(p):return p.get("pickup")==id) or not game.equipment.busy_reason("build:"+id).is_empty():
			fault(at,state,"The completed build cannot be taken off the stand")
		seen.fetch = id
		carry_build(id,func():
			var pose: Variant = game.components.set_down_pose(id)
			if pose == null or not place.placements().any(func(p):return p.get("home")==id):
				fault(at,state,"No shelf destination")
				return
			_green(at,state,func(target):return target.get("action")=="put:"+id,pose*SolidHandling.bounds(game.bodies[id]).get_center())
		,at,state)
		return
	if at.objective.get("op","")!="" and slots.is_empty() and load.is_empty():
		# The parts come first (a walkway's page): their shelves are what is lit.
		if place.fetching_first():
			_shelves(at,state,place.pickup_sources())
			return
		seen.control=_control(at,state)
		_load_first(at)
		return
	# Hand work: empty hands first.
	var owner: String=str(step.owner)
	var sources: Array=place.pickup_sources()
	_shelves(at,state,sources)
	var places: Array=place.placements() if sources.is_empty() else []
	var asked: Array=guide.asked_entries().filter(func(entry):return is_instance_valid(entry.get("node")) and entry.node.is_visible_in_tree())
	if sources.is_empty() and places.any(func(p):return p.has("pickup")):seen.fetch="build to hang up"
	if sources.is_empty() and places.is_empty() and asked.is_empty():
		fault(at,state,"nothing is lit with empty hands"+_why(owner,slots))
		return
	if not load.is_empty():
		if not asked.is_empty():_arrow(at,state,asked)
		if game.station_error(load.station,load.build).is_empty():carry_build(load.build,func():return _green(at,state,func(target):return target.get("station","")==load.station,game.stations[load.station].global_position),at,state)
		return
	if state=="opens":_other_order(at,slots)
	for sid in slots:
		var spec: Dictionary=game.model.slot_definition(owner,sid)
		if not spec.has("assembly") or not _open(owner,sid) or not _ready(owner,sid):continue
		for found in place._build_sources({spec.assembly:str(spec.get("milestone",""))}).slice(0,1):
			carry_build(found.build,func():return _green(at,state,func(target):return target.get("mount","")==sid and target.get("owner","")==owner,game.mount_point(sid,owner,found.build)),at,state)

## The page's other hand parts, each taken before the lit one: its place glows if it can go
## in now; if it cannot, something still does.
func _other_order(at: Dictionary, slots: Array) -> void:
	var owner: String=str(at.step.owner)
	var seen: Dictionary={}
	for sid in slots:seen[str(game.model.slot_definition(owner,str(sid)).get("accepts",""))]=true
	for entry in place.batch_slots(at.step):
		var spec: Dictionary=game.model.slot_definition(owner,entry.sid)
		var kind: String=str(spec.get("accepts",""))
		if spec.has("assembly") or seen.has(kind) or place._carry(kind)!="hand" or not _open(owner,entry.sid) or game.model.count_at(kind,"bin")<1:continue
		seen[kind]=true
		others+=1
		game.model.set_block_signals(true);game.components.collect(kind);game.model.set_block_signals(false)
		var shelves: Array=place.pickup_sources().filter(func(found):return found.has("build") or not found.has("bin") or place._carry(found.bin)=="hand")
		var places: Array=place.placements()
		var goes: bool=_ready(owner,entry.sid) and game.components.placement_error(owner,entry.sid,game.model.held_item()).is_empty()
		if goes and not (shelves.is_empty() and places.any(func(goal):return goal.get("sid","")==entry.sid)):fault(at,"taken first","holding %s, its place %s is not lit"%[kind,entry.sid])
		elif not goes and not (shelves.is_empty() and places.any(func(goal):return goal.get("home","")==game.model.held_item())):fault(at,"taken first","holding %s, which cannot go in yet, its own shelf is not lit"%kind)
		put_back()

## The build a later row of the page has the player set on a machine, taken before this
## row's machine work: the work is still lit, and works with it in the hands (review
## 2026-12-26: with the core's narrow rail taken before INSERT nothing was lit).
func _load_first(at: Dictionary) -> void:
	for objective in at.step.definition.objectives.slice(at.index+1):
		var machine=game.equipment.get_equipment(str(objective.get("machine",""))) if objective.get("op","")=="operate" else null
		var build: String=machine.manual_load(objective).get("build","") if machine!=null else ""
		if build.is_empty() or game.model.assemblies[build].location!="loose":continue
		if not game.model.move_assembly(build,"held").is_empty():continue
		others+=1;sync()
		_control(at,"holding the "+build)
		game.model.move_assembly(build,"loose");sync()

## Everything lit now: shelves and things to fetch, places, and visible controls.
func lit() -> Array:
	var names: Array=[]
	for found in place.pickup_sources()+place.placements():
		for key in ["bin","loose","trolley","pickup","sid","station","home","mount","slot"]:
			if found.has(key):names.append("%s %s"%[key,found[key]])
	for entry in guide.asked_entries():
		if is_instance_valid(entry.get("node")) and entry.node.is_visible_in_tree():names.append("%s %s"%[entry.controller.equipment_id,entry.action])
	names.sort()
	return names

## The places lit to fetch from, each with something there.
func _shelves(at: Dictionary, state: String, sources: Array) -> void:
	for found in sources:
		if found.has("bin") and game.model.count_at(found.bin,"bin")<1:fault(at,state,"the cue sends the player to the empty shelf of "+str(found.bin))
	if not sources.is_empty():row(at).fetch=", ".join(sources.map(func(found):return str(found.get("bin",found.get("loose",found.get("trolley",found.get("pickup","parts trolley" if found.has("push") else "?")))))))

func _why(owner: String, slots: Array) -> String:
	var reasons:={}
	for sid in slots:
		if not _open(owner,sid):continue
		var spec: Dictionary=game.model.slot_definition(owner,sid)
		var kind:=str(spec.get("accepts",spec.get("assembly","")))
		if not _ready(owner,sid):reasons[kind+" waits for "+", ".join(spec.get("requires",[]).filter(func(id):return _open(owner,id)))]=true
		elif spec.has("accepts") and place._carry(kind)=="equipment":reasons[kind+" needs a machine"]=true
		elif spec.has("accepts") and game.model.count_at(kind,"bin")<1:reasons[kind+" is out of stock"]=true
		else:reasons[kind]=true
	return " ("+"; ".join(reasons.keys().slice(0,3))+")" if not reasons.is_empty() else ""

## The machine objective's cue: a control that is drawn and works, or one that
## clears the machine's refusal.
func _control(at: Dictionary, state: String) -> String:
	var asked: Array=guide.asked_entries()
	var rope=game.equipment.get_equipment("rope_access")
	if rope!=null:asked=asked+rope.access_control_entries(guide.objective,guide.objective_owner,guide.machine)
	var reason: String=guide.machine.manual_refusal(guide.objective) if is_instance_valid(guide.machine) else "no machine"
	if asked.is_empty():
		fault(at,state,"no control is lit for %s %s: '%s'"%[at.objective.get("machine",at.objective.get("via",{}).get("machine","")),at.objective.get("command",at.objective.get("via",{}).get("command",at.objective.get("op",""))),reason])
		return ""
	var shown: Array=[]
	for entry in asked:
		var node=entry.get("node")
		var error: String=_refusal_there(entry)
		if not error.is_empty():fault(at,state,"the lit control %s %s refuses: '%s'"%[entry.controller.equipment_id,entry.action,error])
		elif not is_instance_valid(node) or not node.is_visible_in_tree() or not _draws(entry):fault(at,state,"the lit control %s %s draws nothing"%[entry.controller.equipment_id,entry.action])
		else:shown.append(str(entry.controller.equipment_id)+" "+str(entry.action))
	_arrow(at,state,asked)
	return ", ".join(shown)

## The arrow from across the way: on one of the lit controls, and with that one in hand on
## the machine's ghost, if it has one.
func _arrow(at: Dictionary, state: String, asked: Array) -> void:
	var on: Array=asked.filter(func(entry):return is_instance_valid(entry.get("node")) and entry.node.is_visible_in_tree())
	if on.is_empty():return
	var marker: Node3D=game.manual_cue_marker
	var was: Transform3D=game.camera.global_transform
	var held: Dictionary=game.desktop_input._held_control
	var from: Vector3=on[0].get("point",on[0].node.global_position)
	_eye(from+Vector3(3.5,1.0,3.5),from)
	game.target={};game.desktop_input._held_control={}
	marker.clear();guide.update()
	# Read again: some points face the player (a pump's inducer).
	on=guide.asked_entries().filter(func(entry):return is_instance_valid(entry.get("node")))
	var marks: Array=[]
	# Following the arrow can move it to another grip of the same action.
	var distant: Node=guide.marked
	for entry in on:
		if entry.node!=distant:continue
		if _leads_to_work(entry):
			if not _work_marked(entry):
				fault(at,state,"expected the arrow on the work for "+str(entry.action))
			elif not _follow_work(entry):
				fault(at,state,"no step or offered turn lights "+str(entry.action)+" with its arrow")
			else:marks.append(entry)
		elif _pointed(entry.get("point",entry.node.global_position)) or _led_down(entry):
			marks.append(entry)
	var seen:=row(at)
	if marks.is_empty():fault(at,state,"no verified control arrow: at %s, %s requested"%[marker.pointed,", ".join(on.map(func(entry):return str(entry.action)))])
	else:
		# A ridden crane's lever is in hand while its platform's controls are open.
		var ride: Node3D=marks[0].controller.ride if marks[0].action=="ride:operate" else null
		if ride!=null:ride.controls_ui.is_open=true
		else:game.desktop_input._held_control=marks[0]
		marker.clear();guide.update()
		var ghost: Variant=guide.machine.manual_target(guide.objective)
		if ghost is AABB:
			if marker.pointed is Vector3 and ghost.has_point(marker.pointed):seen.arrow="%s %s, in hand its ghost"%[marks[0].controller.equipment_id,marks[0].action]
			else:fault(at,state,"with %s in hand the arrow is not on the ghost: %s"%[marks[0].action,marker.pointed])
		if ride!=null:ride.controls_ui.is_open=false
	game.desktop_input._held_control=held
	marker.clear();_camera(was)

func _pointed(point: Vector3) -> bool:
	var marker: Node=game.manual_cue_marker
	return (marker.marker.visible or marker.edge_arrow.visible) and marker.pointed is Vector3 and marker.pointed.is_equal_approx(point)

## Still on the crane's platform, a control that can't be worked from there is dark: the arrow stands on a floor it can be
## worked from.
func _led_down(entry: Dictionary) -> bool:
	if guide._comes!="down" or guide.marked!=entry.node or guide._down.get("spot")==null or not _pointed(guide._down.spot):return false
	var point: Vector3=entry.get("point",entry.node.global_position)
	return [guide.Controller.EYE,guide.Controller.CROUCHED_EYE].any(func(up):
		var from: Vector3=guide._down.spot+Vector3.UP*up
		return from.distance_to(point)<=game.REACH and (entry.seen_from.call(from) if entry.has("seen_from") else game.targeting.can_see(point,entry.get("allowed",[]),entry.get("allow_body_hit",false),.065,from)))

func _leads_to_work(entry: Dictionary) -> bool:
	if entry.get("guide_grip",false):return not game.targeting.control_accessible(entry)
	var stands: Node=game.equipment.get_equipment("work_stands")
	return stands!=null and entry.has("on_build") and stands.arrow_on(entry.on_build,entry.action,entry.get("point",entry.node.global_position))=="work"

func _work_marked(entry: Dictionary) -> bool:
	var stands: Node=game.equipment.get_equipment("work_stands")
	var id: String=stands.hold_of(entry.on_build)
	if id.is_empty() or guide.marked!=entry.node:return false
	if entry.get("guide_grip",false) and entry.node in guide.visible_controls:return false
	var work: CollisionObject3D=game.bodies[stands.work_on(id)]
	return _pointed(work.global_transform*SolidHandling.bounds(work).get_center())

## Approach the marked work on a floor that fits. If the stand offers a turn,
## apply it and read the moved control again. A predicted turn alone proves nothing.
func _follow_work(entry: Dictionary) -> bool:
	var stands: Node=game.equipment.get_equipment("work_stands")
	var id: String=stands.hold_of(entry.on_build)
	var hand: Basis=stands.stands[id].hand
	var was: Transform3D=game.camera.global_transform
	var shown:=false
	var work: Vector3=game.manual_cue_marker.pointed
	var eyes:=_stands(work)
	eyes.sort_custom(func(a,b):return a.distance_squared_to(was.origin)<b.distance_squared_to(was.origin))
	for eye in eyes:
		_eye(eye,work)
		game.manual_cue_marker.clear();guide.update()
		var way: Dictionary={}
		if _leads_to_work(entry):
			if not _work_marked(entry):break
			# Each camera jump is a fresh look. Require the arc the stand
			# actually draws and use the axis and angle it chose for it.
			stands._ways_age=INF
			stands._point_way()
			way=stands._ways.get(id,{})
			if way.is_empty() or way.sid!=entry.action or stands.aimed(true)!=id:continue
			if not game.manual_cue_marker.arc.visible:break
			var bench: Basis=stands._bench(id)
			stands.set_pose(id,bench.inverse()*Basis(way.axis,way.angle)*bench*stands.stands[id].pose)
		for moved in guide.asked_entries():
			if moved.controller!=entry.controller or moved.action!=entry.action:continue
			_eye(eye,moved.point)
			game.manual_cue_marker.clear();guide.update()
			shown=game.targeting.control_accessible(moved) and _glows(moved.node) and guide.marked==moved.node and _pointed(moved.point)
			# Two handles do the same: the arrow is on one of them.
			if shown:break
		if not way.is_empty():stands.set_pose(id,hand)
		break
	stands._ways_age=INF
	_camera(was)
	return shown

func _turns_up(stands: Node, entry: Dictionary, point: Vector3) -> bool:
	var id: String=stands.hold_of(entry.on_build)
	var found: Array=stands.controls_on(id).filter(func(control):return control.owner==entry.on_build and control.sid==str(entry.action))
	var was: Transform3D=game.camera.global_transform
	var shown:=false
	for eye in _stands(point):
		_eye(eye,point)
		if not stands.way_round(id,found).is_empty():shown=true;break
	game.camera.global_transform=was
	return shown

## Why a lit control refuses a player who has gone to it: some only answer from their own
## deck or step, or with the player beside them.
func _refusal_there(entry: Dictionary) -> String:
	var refusal:=func() -> String:return EquipmentRegistry.control_refusal(game,entry.controller,entry.action,entry.get("performs",{}))
	var error: String=refusal.call()
	if error.is_empty() or not is_instance_valid(entry.get("node")):return error
	var was: Vector3=game.player.global_position
	for eye in _stands(entry.get("point",entry.node.global_position)):
		game.player.global_position=eye-Vector3.UP*(EYE-.02)
		if refusal.call().is_empty():error="";break
	game.player.global_position=was
	return error

## At the close angle a reachable grip must already glow. For a hidden one
## check the dark grip and follow its lead, just as from across the room.
func _draws(entry: Dictionary) -> bool:
	var point: Vector3=entry.get("point",entry.node.global_position)
	var was: Transform3D=game.camera.global_transform
	_eye(point+Vector3(1.2,.6,1.2),point)
	game.target={}
	game.manual_cue_marker.clear();guide.update()
	# From here the nearest of a row of screws may be the one beside it: that one is asked for then.
	var row_of:=func(one):return one.action.get_slice(":",0)
	var asked: Array=guide.asked_entries().filter(func(one):return one.controller==entry.controller and row_of.call(one)==row_of.call(entry))
	var node: Node3D=entry.node
	if asked.size()==1:node=asked[0].node
	var drawn:=_glows(node) or _led_down(entry)
	if entry.get("guide_grip",false):
		if game.targeting.control_accessible(entry):
			drawn=drawn and guide.marked==entry.node and _pointed(point)
		else:
			drawn=_work_marked(entry) and _follow_work(entry)
	elif guide._stroke(entry) and not game.targeting.control_accessible(entry):
		drawn=_stroke_from_floor(entry,point)
	_camera(was)
	return drawn

## A hidden stroke may identify an offered turn, but its stop must wait.
## Require the actual outline from reachable floor as well.
func _stroke_from_floor(entry: Dictionary, point: Vector3) -> bool:
	if guide.visible_controls.has(entry.node):
		var stands: Node=game.equipment.get_equipment("work_stands")
		var turn: Dictionary=stands.offer() if stands!=null else {}
		if turn.get("owner")!=entry.on_build or turn.get("sid")!=entry.action or turn.connection:return false
		if not _turns_up(stands,entry,point):return false
		if entry.controller.get_children().any(func(child):return child.has_method("stroke_access") and child.visible):return false
	for eye in _stands(point):
		_eye(eye,point)
		if not game.targeting.control_accessible(entry):continue
		game.manual_cue_marker.clear();guide.update()
		return _glows(entry.node)
	return false

func _glows(node: Node3D) -> bool:
	var i: int=guide.visible_controls.find(node)
	if i<0 or guide.outlines[i].focused!=node or not place.Marker.bounds_of(node) is AABB:return false
	var edge: Line2D=guide.outlines[i].grip_edge
	if edge!=null and edge.is_visible_in_tree():return edge.width>=1.0 and edge.points.size()>=4
	return guide.outlines[i].copies.values().any(func(copy):return copy.outline.is_visible_in_tree() and copy.outline.material_override!=null)

## The part for connection `sid` in hand: its place glows and some stand takes it.
func hold(owner: String, sid: String, state: String) -> void:
	var at:=current()
	if not looking or at.is_empty() or str(at.step.owner)!=owner:return
	var kind:=str(game.model.slot_definition(owner,sid).accepts)
	var brings: Node=game.components.mover(owner,sid)
	if brings!=null:
		if brings.equipment_id=="parts_trolley":_hold_on_trolley(at,owner,sid,kind,state)
		elif brings.equipment_id=="floor_hoist":_hold_on_hoist(at,owner,sid,kind,state)
		return
	if place._carry(kind)=="equipment" or game.model.slot_definition(owner,sid).get("support_required",false):return
	if game.model.count_at(kind,"bin")<1 and game.model.count_at(kind,"pocket")<1:fault(at,state,kind+" is out of stock");return
	var t:=Time.get_ticks_usec()
	game.model.set_block_signals(true)
	if game.model.count_at(kind,"pocket")<1:game.components.collect(kind)
	game.model.set_block_signals(false)
	game.selected_kind=kind if game.model.pockets.has(kind) else game.selected_kind
	if game.model.pockets.has(kind):game.model.selected_pocket=game.model.pockets.find(kind)
	_t("collect",t);t=Time.get_ticks_usec()
	var goals: Array=place.placements()
	var seen:=row(at)
	# With the hands full its place is drawn, whatever the trip still fetches for the pockets.
	var ends: Array=game.model.slot_definition(owner,sid).get("cable_ends",[])
	var lit: bool=goals.any(func(goal):return goal.get("sid","")==sid)
	if not ends.is_empty():
		for socket in ends:
			var plug: MeshInstance3D=game.components.cable.plug(socket)
			if not goals.any(func(goal):return goal.get("socket")==socket) or not _place_drawn(plug.global_position):lit=false
	elif game.model.hands_occupied():lit=lit and _place_drawn(game.slot_pose(owner,sid).origin)
	if lit:seen.place="lit"
	else:fault(at,state,"holding %s, its place %s is not lit: '%s'"%[kind,sid,game.components.placement_error(owner,sid,game.components.selected_uid(game.selected_kind))])
	_deck_return(at,state,owner,sid)
	_t("placements",t);t=Time.get_ticks_usec()
	if ends.is_empty():
		_green(at,state,func(target):return target.get("type","")=="component" and target.get("owner","")==owner and target.get("sid","")==sid,game.components.slot_point(owner,sid),kind+" at "+sid,{"owner":owner,"sid":sid})
	for socket in ends:
		_green(at,state,func(target):return target.get("socket")==socket and target.get("owner")==owner and target.get("sid")==sid,game.components.cable.point(socket),kind+" at "+socket,{"owner":owner,"sid":sid})
	_t("green",t);t=Time.get_ticks_usec()
	put_back()
	_t("put_back",t)

## A high slot can still take a pocket fastener from the hall floor. Require
## the exact target and normal access, without a stand turn or simulated lift.
func _fits_from_floor(owner: String, sid: String, point: Vector3) -> bool:
	if game.model.hands_occupied() or point.y > EYE + game.REACH:return false
	var was: Transform3D = game.camera.global_transform
	for eye in _stands(point):
		if absf(eye.y-EYE) > .05:continue
		_eye(eye,point)
		SolidHandling.clear_approach_cache()
		game._update_target()
		if game.target.get("type") != "component" or game.target.owner != owner or game.target.sid != sid:continue
		if game.components.access().is_empty():
			_camera(was)
			game.target = {}
			return true
	_camera(was)
	game.target = {}
	return false

## Otherwise the player must be able to find the way back from stock.
func _deck_return(at: Dictionary, state: String, owner: String, sid: String) -> void:
	var crane: Node=game.equipment.get_equipment("service_crane")
	if crane==null or crane.ride==null or crane.attached_count()==0 or crane.load_owner!=owner or not crane._installed():return
	var point: Vector3=game.components.slot_point(owner,sid)
	if point.y<=EYE or crane.ride._deck_world().y<=.3 or game.model.slot_definition(owner,sid).get("target_offset",[0,0,0])[1]<=0:return
	if _fits_from_floor(owner,sid,point):return
	var feet: Vector3=game.player.global_position
	var was: Transform3D=game.camera.global_transform
	game.player.global_position=preload("res://tests/kit/player_driver.gd").on_pad(crane)
	_eye(game.player.global_position+Vector3.UP*EYE,crane.console_hand.global_position)
	# The simulated pickup and the look happen in one tick. Flush the deferred
	# manual update just as the end of the pickup frame would.
	if progress._queued:sync()
	game.target={};game.manual_cue_marker.clear();guide.update();place.update()
	var back: bool=guide.leading and guide.marked==crane.console_node and _glows(crane.console_node) and _pointed(crane.console_hand.global_position)
	# Work the ropes serve is led to a rope instead. The game judges one rope a frame.
	var rope: Node=game.equipment.get_equipment("rope_access")
	if not back and rope!=null and _hangs(point,{"owner":owner,"sid":sid}):
		for k in rope.stations.size():guide.update()
		for entry in rope.access_control_entries(guide.objective,guide.objective_owner,guide.machine):
			if guide.marked==entry.node and _pointed(entry.get("point",entry.node.global_position)):back=true
	if not back:
		fault(at,state,sid+": no lit way back to the crane deck from the floor (lead %s, mark %s, glow %s, arrow %s, asked %s)"%[guide.leading,guide.marked,_glows(crane.console_node),game.manual_cue_marker.pointed,guide.asked_entries().map(func(entry):return entry.action)])
	game.player.global_position=feet;_camera(was)

## A part too heavy for the hands, on the parts trolley beside the work: its place glows and some
## stand takes it.
func _hold_on_trolley(at: Dictionary, owner: String, sid: String, kind: String, state: String) -> void:
	var cart: Node3D=game.equipment.get_equipment("parts_trolley")
	var was: Transform3D=cart.global_transform
	var uid: String=game.model.find_item(kind,"bin")
	if uid.is_empty():fault(at,state,kind+" is out of stock");return
	var error: String=game.model.slide_part(uid,"bin","trolley");cart._reconcile()
	if not error.is_empty() or cart.heavy_piece(kind).is_empty():fault(at,state,"the trolley has no room for %s: '%s'"%[kind,error]);game.model.set_item_location(uid,"bin");return
	if park_beside(game,owner,sid):
		if place.placements().any(func(goal):return goal.get("sid","")==sid):row(at).place="lit"
		else:fault(at,state,"with %s on the trolley its place %s is not lit: '%s'"%[kind,sid,game.components.placement_error(owner,sid,uid)])
		_green(at,state,func(target):return target.get("type","")=="component" and target.get("owner","")==owner and target.get("sid","")==sid,game.components.slot_point(owner,sid),kind+" at "+sid,{"owner":owner,"sid":sid})
	else:fault(at,state,"the trolley has no room beside the place of %s"%kind)
	game.model.slide_part(uid,"trolley","bin");cart._reconcile();cart._stand(was)

## Stands the parts trolley on the free floor nearest a connection. False when there is none.
static func park_beside(workshop: Node, owner: String, sid: String) -> bool:
	var cart: Node3D=workshop.equipment.get_equipment("parts_trolley")
	var point: Vector3=workshop.components.slot_point(owner,sid)*Vector3(1,0,1)
	var own: Array[RID]=cart._ignored()+([workshop.player.get_rid()] as Array[RID])
	for out in 14:
		for turn in 16:
			var toward:=Vector3.BACK.rotated(Vector3.UP,turn*TAU/16)
			var pose:=Transform3D(Basis(Vector3.UP,atan2(-toward.x,-toward.z)),point+toward*(.7+out*.1))
			if cart._depth(pose,own)>0.0 or not cart._floored(pose.origin,0.0):continue
			cart._stand(pose)
			if cart.away_error(owner,sid).is_empty():return true
	return false

## A part on the floor hoist's hook, in line with its place: the place glows, and some stand sees it.
func _hold_on_hoist(at: Dictionary, owner: String, sid: String, kind: String, state: String) -> void:
	var hoist: Node3D=game.equipment.get_equipment("floor_hoist")
	var copies: Array=hoist._copies()[kind].filter(func(one):return game.model.items[one].location=="bin" and hoist._home_in(owner,sid,one)!=null)
	if copies.is_empty():fault(at,state,kind+" is out of stock the right way up for "+sid);return
	var uid: String=copies[0];var was: Dictionary=hoist.capture()
	game.model.set_item_location(uid,"support:floor_hoist")
	if hang_beside(game,owner,sid,uid):
		if place.placements().any(func(goal):return goal.get("sid","")==sid):row(at).place="lit"
		else:fault(at,state,"with %s on the hook its place %s is not lit: '%s'"%[kind,sid,game.components.placement_error(owner,sid,uid)])
		_green(at,state,func(target):return target.get("type","")=="component" and target.get("owner","")==owner and target.get("sid","")==sid,game.components.slot_point(owner,sid),kind+" at "+sid,{"owner":owner,"sid":sid})
		_across(at,owner,sid,uid,state)
	else:fault(at,state,"the floor hoist has no room beside the place of %s: %s"%[kind,hoist._met])
	game.model.set_item_location(uid,"bin");hoist.apply(was)

## The same part hanging across: whatever the place asks for then is lit from beside the hoist.
func _across(at: Dictionary, owner: String, sid: String, uid: String, state: String) -> void:
	var hoist: Node3D=game.equipment.get_equipment("floor_hoist");var hung: Dictionary=hoist.capture()
	hung.laid[0].at[3]+=PI/2;hung.turned=wrapf(hung.turned+PI/2,-PI,PI);hoist.apply(hung);hoist._find_place()
	var eye: Transform3D=game.camera.global_transform
	for beside in [Vector3(0,1.6,1.1),Vector3(-.85,1.6,-.2),Vector3(.85,1.6,-.2)]:
		game.camera.global_position=hoist.to_global(beside)
		var words: String=hoist.away_error(owner,sid)
		if hoist.next_controls().is_empty():fault(at,state,"with %s hanging across, nothing lights for '%s' from %s: place %s, home %s, offered %s"%[game.model.items[uid].kind,words,beside,hoist._place.get("sid",""),hoist.home_in(),hoist.controls().map(func(entry):return entry.action)])
	game.camera.global_transform=eye

## Stands the floor hoist where the part on its hook hangs in line with a connection. False when it can't.
static func hang_beside(workshop: Node, owner: String, sid: String, uid: String, direction := Vector3.ZERO) -> bool:
	var hoist: Node3D=workshop.equipment.get_equipment("floor_hoist")
	var home: Transform3D=hoist._home_in(owner,sid,uid);var way: Vector3=hoist._out_of(owner,sid)
	var at: Vector3=home.origin+way.normalized()*minf(.15,way.length()/2);var level:=absf(way.normalized().y)<.5
	# From where the hoist stands for it, which for some isn't the end of their way in.
	var stood: Vector3=hoist._placed(owner,sid,home).stood*Vector3(1,0,1)
	for turn in (16 if direction==Vector3.ZERO else 1):
		var back:=stood.normalized() if level else Vector3.BACK.rotated(Vector3.UP,turn*TAU/16)
		if direction!=Vector3.ZERO:back=direction
		var yaw:=atan2(back.x,back.z);var foot: Vector3=at*Vector3(1,0,1)+back*float(hoist.data.reach)
		hoist.apply({"version":1,"at":[foot.x,foot.z,yaw],"height":clampf(at.y+hoist._reach(uid),hoist.data.hook[0],hoist.data.hook[1]),"load":uid,"seated":false,
			"turned":wrapf(home.basis.get_euler().y-yaw,-PI,PI),"laid":[{"uid":uid,"at":[at.x,at.y,at.z,home.basis.get_euler().y]}],"holds":[]})
		hoist._find_place()
		if hoist._depth(hoist.global_transform)<=0.0 and hoist.lets_in(owner,sid):return true
		if level and turn==0:return false
	return false

## A part fitted by a supply, back on the hook that lets it go only once its screws hold it. False with no room there.
static func hang_fitted(workshop: Node, owner: String, sid: String) -> bool:
	var hoist: Node3D=workshop.equipment.get_equipment("floor_hoist");var slots: Dictionary=workshop.model.assemblies[owner].slots
	var uid: String=slots[sid];var was: Dictionary=hoist.capture()
	workshop.model.set_block_signals(true)
	slots[sid]="";workshop.model._set_location(uid,"support:floor_hoist")
	var fits:=hang_beside(workshop,owner,sid,uid)
	workshop.model._set_location(uid,"installed");slots[sid]=uid
	workshop.model.set_block_signals(false)
	if not fits:hoist.apply(was);return false
	var hung: Dictionary=hoist.capture();var short: Vector3=hoist._home_in(owner,sid,uid).origin-hoist._hang().origin
	hung.at[0]+=short.x;hung.at[1]+=short.z;hung.load="";hung.seated=false;hung.holds=[owner,sid]
	hoist.apply(hung);hoist._find_place();hoist._pose()
	return true

## Whether the guide's glow is on a place in the world now: the held build's, or a part's at `at`.
func _place_drawn(at: Vector3=Vector3.INF) -> bool:
	game.target={}
	place.update()
	if at==Vector3.INF:return place.assembly_ghost.is_visible_in_tree() and place.assembly_ghost.get_children().any(func(piece):return piece.visible and piece.mesh!=null)
	return place.component_ghosts.any(func(ghost):return ghost.is_visible_in_tree() and ghost.mesh!=null and ghost.global_position.distance_to(at)<.001)

func carry_build(id: String, check: Callable, at: Dictionary, state: String) -> void:
	var was: String=game.model.assemblies[id].location
	var body: Node3D=game.bodies[id]
	var pose: Transform3D=body.global_transform
	var parent: Node=body.get_parent()
	if not game.model.move_assembly(id,"held").is_empty():fault(at,state,id+" cannot be picked up");return
	body.reparent(game);body.held=true;sync()
	if _place_drawn():row(at).place="lit"
	else:fault(at,state,"holding the "+id+", no place is lit")
	check.call()
	body.held=false;body.reparent(parent);body.global_transform=pose
	game.model.move_assembly(id,was);sync()

## Tries stands round `point` until one shows the ready ghost with what is in hand.
func _green(at: Dictionary, _state: String, aimed: Callable, point: Vector3, named: String = "", slot: Dictionary = {}) -> bool:
	var seen:=row(at)
	seen.tries+=1
	var was: Transform3D=game.camera.global_transform
	var reasons:={}
	var held: Node3D=game.components.held_body if is_instance_valid(game.components.held_body) else (game.bodies[game.held_build()] if not game.held_build().is_empty() else null)
	var ready:=false
	var t:=Time.get_ticks_usec()
	var eyes:=_stands(point)
	_t("stands",t)
	var low: int=eyes.size()
	# Crouched on the same floors, then on the mobile platform's deck.
	eyes.append_array(eyes.map(func(eye):
		var feet: Vector3=eye-Vector3.UP*EYE
		return feet+Vector3.UP*guide.Controller.crouch_eye(game,feet)))
	var lifted: int=eyes.size()
	eyes.append_array(_decks(point))
	var n:=-1
	for eye in eyes:
		n+=1
		clock.eyes=int(clock.get("eyes",0))+1
		_eye(eye,point)
		if held!=null:held.global_position=eye+(point-eye).normalized()*.9
		SolidHandling.clear_approach_cache()
		game._update_target()
		var why:=""
		if not aimed.call(game.target):why="aims at "+str(game.target.get("type","nothing"))+" "+str(game.target.get("sid",game.target.get("action","")))
		else:
			why=game.components.access() if game.target.type=="component" else game.targeting.access(game.targeting.target_receivers())
			# Hidden by its own work on a workbench, a turn has to bring it round.
			if why in ["Wrong side","Aim at the glow"] and game.target.type in ["component","mount"]:
				var brought: Node=game.equipment.get_equipment("work_stands")
				var id: String=brought.hold_of(game.target.owner)
				if not id.is_empty() and not brought.way_round(id,[brought.place(game.target.owner,game.target.get("sid",game.target.get("mount","")),game.target.get("build",""))]).is_empty():why=""
			# In line on the floor hoist's hook, the place is green and says how it goes on in.
			var brings: Node=game.components.mover(game.target.owner,game.target.sid) if game.target.type=="component" else null
			if brings!=null and brings.lets_in(game.target.owner,game.target.sid) and why==brings.away_error(game.target.owner,game.target.sid):why=""
		if why.is_empty():ready=true;break
		reasons[why]=int(reasons.get(why,0))+1
	_camera(was)
	game.target={}
	var roped:=not ready and _hangs(point,slot)
	if roped:ready=true;seen.roped=int(seen.get("roped",0))+1
	if ready:
		seen.greens+=1
		if roped:pass
		elif n>=lifted:seen.lifted=int(seen.get("lifted",0))+1
		elif n>=low:seen.low=int(seen.get("low",0))+1
	else:
		var keys: Array=reasons.keys();keys.sort_custom(func(a,b):return reasons[a]>reasons[b])
		fault(at,"in hand","%s: no stand takes it (%s)"%[named if not named.is_empty() else str(at.objective.get("slot",at.objective.get("command",""))),"; ".join(keys.slice(0,3).map(func(key):return "%d× %s"%[reasons[key],key])) if not keys.is_empty() else "no floor within reach"])
	return ready

## Whether a player hanging on one of the gantry's ropes reaches and sees `point`, by the
## game's own prediction (rope_access.gd serves()). A slot brings the sight rule the game uses for it.
func _hangs(point: Vector3, slot: Dictionary) -> bool:
	var rope: Node=game.equipment.get_equipment("rope_access")
	if rope==null:return false
	for id in rope.stations:
		rope._prediction_budget=1
		var target: Dictionary={"point":point} if not slot.is_empty() else {"point":point,"allowed":[],"body_hit":true,"depth":.065}
		if rope.serves(id,target.merged(slot)):return true
	return false

func _eye(eye: Vector3, point: Vector3) -> void:
	var forward:=(point-eye).normalized()
	_camera(Transform3D(Basis.looking_at(forward,Vector3.UP if absf(forward.y)<.99 else Vector3.FORWARD),eye))

## The camera jumps faster than the stands look again (work_stands.gd _faces_away): no answer outlives its spot.
func _camera(frame: Transform3D) -> void:
	game.camera.global_transform=frame
	var stands: Node=game.equipment.get_equipment("work_stands")
	if stands!=null:stands._away={}

## Eyes of people standing round `point` within reach, on whatever floor is there now.
func _stands(point: Vector3) -> Array[Vector3]:
	var found: Array[Vector3]=[]
	var space: PhysicsDirectSpaceState3D=game.get_world_3d().direct_space_state
	_body.exclude=[game.player.get_rid()]+([game.components.held_body.get_rid()] if is_instance_valid(game.components.held_body) else [])
	for radius in RADII:
		for k in BEARINGS:
			var turn: float=TAU*k/BEARINGS
			var top:=point+Vector3(cos(turn)*radius,1.0,sin(turn)*radius)
			for tier in 3:
				var ray:=PhysicsRayQueryParameters3D.create(top,Vector3(top.x,maxf(-.5,point.y-EYE-2.35),top.z),game.WORLD_MASK,_body.exclude)
				var hit: Dictionary=space.intersect_ray(ray)
				if hit.is_empty():break
				top=hit.position-Vector3.UP*.3
				if hit.normal.y<.9:continue
				var eye: Vector3=hit.position+Vector3.UP*EYE
				if eye.distance_to(point)>game.REACH-.05:continue
				_body.transform=Transform3D(Basis.IDENTITY,hit.position+Vector3.UP*(.06+.85))
				if space.intersect_shape(_body,1).is_empty():found.append(eye)
	return found

## Eyes on the mobile platform's deck, raised beside the work wherever it has room.
func _decks(point: Vector3) -> Array[Vector3]:
	var found: Array[Vector3]=[]
	var space: PhysicsDirectSpaceState3D=game.get_world_3d().direct_space_state
	for height in [.5,1.0,1.6,2.4]:
		for radius in [1.2,1.7]:
			for k in BEARINGS:
				var turn: float=TAU*k/BEARINGS
				var eye:=Vector3(point.x+cos(turn)*radius,height+EYE,point.z+sin(turn)*radius)
				if eye.distance_to(point)>game.REACH-.05:continue
				_body.transform=Transform3D(Basis.IDENTITY,eye-Vector3.UP*(EYE-.91))
				if space.intersect_shape(_body,1).is_empty():found.append(eye)
	return found

# ------------------------------------------------------------- supplied hands
## Everything in the hands, the pockets and at the feet back on its shelf, with no
## change notice: the build is as it was.
func put_back() -> void:
	game.model.set_block_signals(true)
	if not game.model.held_item().is_empty():game.components.drop(true)
	for uid in game.loose.keys():
		if game.model.items[uid].location=="loose" and game.part_defs.get(uid,{}).get("location","bin")=="bin":
			game.model.set_item_location(uid,"bin");game.loose[uid].queue_free();game.loose.erase(uid)
	for kind in game.model.pockets.duplicate():
		while not kind.is_empty() and not game.model.find_item(kind,"pocket").is_empty():game.model.transfer(kind,"pocket","bin")
	game.model.set_block_signals(false)
	place._stocked.clear()

func _open(owner: String, sid: String) -> bool:return str(game.model.assemblies[owner].slots.get(sid,"-")).is_empty()
func _ready(owner: String, sid: String) -> bool:
	return game.model.slot_definition(owner,sid).get("requires",[]).all(func(id):return not _open(owner,id)) and EquipmentRegistry.gate_error(game,owner,sid).is_empty()

# ------------------------------------------------------------------ results
## One line an objective: page | fetch | place or control | stands that take it.
func table() -> Array[String]:
	var lines: Array[String]=[]
	for key in rows:
		var r: Dictionary=rows[key]
		lines.append("CUE | %s | %s | %s | %s | %s"%[r.page,r.title,r.fetch if not r.fetch.is_empty() else "-",r.control if not r.control.is_empty() else (r.place if not r.place.is_empty() else "-"),"%d of %d%s"%[r.greens,r.tries,"".join([" crouched %d"%r.low if r.has("low") else "",", platform %d"%r.lifted if r.has("lifted") else "",", rope %d"%r.roped if r.has("roped") else ""])] if r.tries>0 else "-"])
	for key in rows:
		if rows[key].has("arrow"):lines.append("ARROW | %s | %s | %s | %s"%[rows[key].step,rows[key].page,rows[key].title,rows[key].arrow])
	return lines
