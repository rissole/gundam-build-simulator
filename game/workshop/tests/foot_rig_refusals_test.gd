extends "res://tests/kit/stage_section.gd"
## No refusal of the foot rig sends the player to a control that is refused
## itself (playtest 2026-12-24: the lever named the core prop, the core prop the
## ankle pins). The stage runner works both feet through the whole cycle, from
## the core prop still up to the empty right-foot rig home, the left leg built
## here, its dock and the right leg in foot_rig_refusals_dock_test, the right
## leg's turnover and dock in foot_rig_refusals_right_dock_test; before each of its
## controls, and half way through each foot rig move, every foot rig control
## that says no must name one that would move now, or work done by hand or by
## the crane. The cradle's rear clamps and the crane's own lines about the foot
## rig are held to the same; so are both leg clamp handles, whatever sends the
## player to them, and the crane's lines about the leg rig, there and half way
## through each leg rig move, and the foot cradle's own controls and the holes
## that wait on them. Model states only, no physics or input.
## Each leg built and still on its rig is also turned over (design/legs/turnover.md,
## `turnover`), and there every refusal is followed until its control goes.
const Refusal=preload("res://scripts/refusal.gd")
## What each refusal's words mean, written here on its own: [words, machine, controls, way].
## The controls a refusal lights (refusal.gd) must be these. LANE is the leg on the rig; BRACE
## the brace the words name.
const NAMED=[["Raise the foot rig","foot_carrier",["up"],1],["Lower the foot rig","foot_carrier",["down"],-1],
	["Drive the foot rig forward","foot_carrier",["drive"],1],["Drive the foot rig back","foot_carrier",["drive"],-1],
	["Tip the foot rig over","foot_carrier",["turn"],1],["Tip the foot rig upright","foot_carrier",["turn"],-1],
	["Raise the foot clamp","leg_rail",["lift"],1],["Lower the foot clamp","leg_rail",["lift"],-1],
	["Raise the leg","leg_rail",["lift"],1],["Lower the leg","leg_rail",["lift"],-1],
	["Push the foot clamp in","leg_rail",["clamp"],1],["Pull the foot clamp back","leg_rail",["clamp"],-1],["Open the foot clamp","leg_rail",["clamp"],-1],
	["Raise the core prop","foot_jig",["prop"],1],["Lower the core prop","foot_jig",["prop"],-1],
	["Roll the foot upright","foot_jig",["roll"],-1],["Roll the foot sideways","foot_jig",["roll"],1],
	["Wind the toe carriage in","foot_jig",["carriage"],-1],["Wind the toe carriage out","foot_jig",["carriage"],1],
	["Open the rear clamps","foot_jig",["clamps"],-1],["Close the rear clamps","foot_jig",["clamps"],1],
	["Open the toe clamp","foot_jig",["toe"],-1],["Close the toe clamp","foot_jig",["toe"],1],
	["Use the left leg clamps","leg_rail",["clamps_left"],0],["Use the right leg clamps","leg_rail",["clamps_right"],0],
	["Close the left leg clamps","leg_rail",["clamps_left"],1],["Close the right leg clamps","leg_rail",["clamps_right"],1],
	["Close the leg clamps","leg_rail",["clamps_LANE"],1],["Open the leg clamps","leg_rail",["clamps_LANE"],-1],
	["Raise the tower","leg_rail",["tower_LANE"],1],["Lower the tower","leg_rail",["tower_LANE"],-1],["Dock the leg","leg_rail",["tower_LANE"],1],
	["Move the table to BUILD","leg_rail",["table"],2],["Move the table to LEFT HIP","leg_rail",["table"],3],
	["Drive the leg cart forward","leg_rail",["cart"],1],["Drive the leg cart back","leg_rail",["cart"],-1],
	["Lower the walkways","leg_rail",["walkway_l","walkway_r"],2],["Stow the left walkway","leg_rail",["walkway_l"],1],["Stow the right walkway","leg_rail",["walkway_r"],1],
	["Close the hip clamp","leg_rail",["hip"],1],["Open the hip clamp","leg_rail",["hip"],-1],
	["Roll the leg rear up","leg_rail",["roll"],1],["Roll the leg front up","leg_rail",["roll"],-1],
	["Lock the ","joint_restraints",["BRACE"],1]]
const RIGS=["foot_carrier","foot_jig","leg_rail","joint_restraints"]
## The leg's way from its station to its hip.
const LEAVES=["Move the table to","Drive the leg cart forward","Dock the leg"]
## Refusals that name the work itself, by hand or by the crane.
const WORK=["Fasten the front thigh plate","Pin both ankle drives","Sole pads first","Finish the foot","Bolt the shin flange","Already fitted",
	"Finish the crane lift","Release the magnets","Load is bolted","Put the pallet away","Foot goes on first",
	"Dock the foot","Open the lower gantry","Hip pins first","Move the leg away","Pallet stays on","No leg here"]
## The crane's lines about the foot rig, and the cradle's: judged only where they name a control.
const CRANE=["pallet off","right foot on","left leg part on","right leg part on","outer calf shell on","inner calf shell on","engine cradle on"]
const CRADLE="cradle "
const REAR_LOADS={"engine_cradle":"engine cradle","shroud":"calf shroud"}
var lifted: Dictionary={}
var fasten: Dictionary={}
var seen: Dictionary={}
## What each fault says -> where it was first heard.
var bad: Dictionary={}
var stage: String

func fill(owner: String, permitted: Array) -> void:Staging.fill(game,owner,permitted)

func before_control(controller: Node, action: String) -> void:
	var at: String="%s, before %s %s"%[stage,controller.equipment_id,action]
	judge(at)
	if controller==carrier and action in carrier.JOGS:
		var plan: Array=carrier._jog_plan(action)
		if not plan.is_empty():_judge_at(plan[0],lerpf(float(carrier.get(plan[0])),plan[1],.5),at+", half way")
	if controller==rail:_judge_leg_rig_half_way(action,at+", half way")
	# A second press of Down takes the empty support into the pit.
	if carrier.at_handover() and not carrier.carrying():_judge_at("park",1.0,at+", parked")

func _judge_at(field: String, value: float, at: String) -> void:
	var before: float=carrier.get(field)
	carrier.set(field,value);judge(at);carrier.set(field,before)

## The leg rig stopped in the middle of the move `action` starts.
func _judge_leg_rig_half_way(action: String, at: String) -> void:
	var half: Dictionary={}
	match action.left(-1):
		"travel":half={"travel_z":(float(rail.spec.home_z)+float(rail.spec.bay_z))/2}
		"rise":half={"tilt_deg":45.0,"rise_m":0.0}
	if action=="lever":half={"index_x":(float(rail.spec.station_x)+rail._lane_x())/2}
	if half.is_empty():return
	var before: Dictionary={}
	for field in half:before[field]=rail.get(field);rail.set(field,half[field])
	judge(at)
	for field in before:rail.set(field,before[field])

func judge(at: String) -> void:
	var said: Dictionary={}
	for way in [["up",1],["down",-1],["drive",1],["drive",-1],["turn",1],["turn",-1]]:said["%s %+d"%way]=_told(carrier.kit_error(way[0],way[1]))
	var jig=game.equipment.get_equipment("foot_jig")
	if jig.rear_clamps_closed and jig.roll_stop()=="0":said["rear clamps"]=_told(jig.kit_error("clamps",-1))
	if jig.foot_on_jig():
		for id in ["prop","roll","carriage","toe","clamps"]:
			for way in [1,-1]:
				if not jig.kit_at_end(id,way):said["%s%s %+d"%[CRADLE,id,way]]=_told(jig.kit_error(id,way))
		said[CRADLE+"sole hole"]=_told(jig.placement_error("foot","FA-300__001"))
		said[CRADLE+"upright hole"]=_told(jig.placement_error("foot","FA-402__001"))
		said[CRADLE+"heel cover"]=_told(game.equipment.slot_state_error("foot","FA-402__001"))
	said["pallet off"]=_told(carrier.source_error(carrier.PALLET))
	said["right foot on"]=_told(carrier.receiving_error("right_foot"))
	for id in ["clamps_left","clamps_right"]:
		for way in [1,-1]:
			if not rail.kit_at_end(id,way):said["%s %+d"%[id,way]]=_told(rail.kit_error(id,way))
	for control in [["cart",1],["cart",-1],["table",1],["table",2],["table",3],["tower_left",0],["tower_right",0]]:
		var told:=_told(rail.kit_error(control[0],control[1]))
		if "leg clamps" in told.reason or rail.roll_height_m>0 and control[0]=="cart":said["%s %d"%control]=told
	# The leg rig's turnover controls, from the first part to the dock: never an end stop's line.
	for control in [["lift",1],["lift",-1],["walkway_l",3],["walkway_r",3]]+([["roll",1],["hip",1]] if rail._leg_at_station() else []):
		if rail.kit_at_end(control[0],control[1]):continue
		var name: String="rig %s %+d"%control
		said[name]=_told(rail.kit_error(control[0],control[1]))
		if said[name].reason==Refusal.OTHER_WAY:_fault("%s says \"%s\", another control's end stop"%[name,said[name].reason],at)
	# With a load on the hook only that load's own line is asked for.
	if game.equipment.get_equipment("service_crane").attached_count()==0:_crane_lines(said)
	_heard(said,at)

## An answer, with the control it sends the player to: read straight after the ask, as a prompt does.
func _told(reason: String) -> Dictionary:
	var told:={"reason":reason,"sent":Refusal.way(reason)}
	Refusal.fresh()
	return told

func _crane_lines(said: Dictionary) -> void:
	said["outer calf shell on"]=_told(rail.receiving_error("LG-410-L__001"));said["inner calf shell on"]=_told(rail.receiving_error("LG-415-L__001"))
	said["engine cradle on"]=_told(rail.receiving_error(CRADLE_LOAD))
	said["left leg part on"]=_told(rail.receiving_error("LG-100__001"));said["right leg part on"]=_told(rail.receiving_error("R-LG-100__001"))

func _heard(said: Dictionary, at: String) -> void:
	for who in said:
		var reason: String=said[who].reason
		if reason.is_empty():continue
		var heard: Array=[who,reason,carrier.path,carrier.park,carrier.withdrawal]
		if not seen.has(heard):print("SAYS %-14s %-58s path %.2f park %.2f off %.2f  %s"%[who,reason,carrier.path,carrier.park,carrier.withdrawal,at])
		seen[heard]=true
		if _rear_work(reason,at):continue
		var named: Array=_named(who,said[who],at)
		if named.is_empty():
			# The leg rig names the part an unfinished leg waits for.
			if reason==game.model.finish_first(rail.active_assembly,"structural_ready") or reason==rail._beam_first():continue
			if reason not in WORK and who not in CRANE and not who.begins_with(CRADLE):_fault("%s says \"%s\", which this test does not know"%[who,reason],at)
			continue
		for control in named:_goes(who,reason,control,at)

## After magnet release, first the empty hook must lift, then the walkway must
## reach the loose load's open holes. The stage runner performs that lift.
func _rear_work(reason: String, at: String) -> bool:
	var crane=game.equipment.get_equipment("service_crane")
	if not REAR_LOADS.has(crane.task):return false
	if reason=="Raise the crane":
		var error: String=crane.action_error("up")
		if crane.attached_count()!=0 or not crane._installed() or not error.is_empty():_fault(reason+" but "+error,at)
		lifted[crane.task]=true
		return true
	if reason!="Fasten the "+REAR_LOADS[crane.task]:return false
	if not crane.raised or not crane._installed() or crane.secured():_fault(reason+" without an unbolted load and a raised hook",at)
	var hole: String=crane.task+"/washer_3"
	var error: String=game.equipment.slot_state_error(crane.load_owner,hole)
	if not error.is_empty() or game.model.next_connection(crane.load_owner,hole)!=hole:_fault(reason+" but "+hole+" is blocked: "+error,at)
	_goes("fastening",reason,[rail,"walkway_l",3],at)
	fasten[crane.task]=true
	return true

## The controls a refusal's words mean, as [machine, control, way]: the ones it must light.
func _named(who: String, told: Dictionary, at: String) -> Array:
	var rows: Array=NAMED.filter(func(row):return told.reason.begins_with(row[0])).slice(0,1)
	var sent: Dictionary=told.sent
	if rows.is_empty() or told.reason in WORK:
		if sent.get("machine","") in RIGS:_fault("%s says \"%s\" and lights %s %s, which this list does not know"%[who,told.reason,sent.machine,sent.way],at)
		return []
	var row: Array=rows[0];var braces=game.equipment.get_equipment("joint_restraints")
	var meant: Array=row[2].map(func(id):return "kit:"+str(id).replace("LANE",rail.lane)) if row[2]!=["BRACE"] else \
		braces.fixtures.filter(func(f):return told.reason=="Lock the "+braces._subject(f).to_lower()).map(func(f):return "kit:"+f.kit_id)
	if sent.get("machine","")!=row[1] or sent.way.is_empty() or not sent.way.all(func(id):return id in meant):
		_fault("%s says \"%s\" and lights %s, not %s %s"%[who,told.reason,sent,row[1],meant],at)
		return []
	return sent.way.map(func(id):return [game.equipment.get_equipment(row[1]),str(id).trim_prefix("kit:"),row[3]])

func _goes(who: String, reason: String, control: Array, at: String) -> bool:
	var own: String=control[0].kit_error(control[1],control[2])
	if not own.is_empty():_fault("%s says \"%s\", and that says \"%s\""%[who,reason,own],at)
	return own.is_empty()

# ------------------------------------------------------------------ the turnover
## Each control's move, run once on each leg -> what it changed in the rig.
var made: Dictionary={}
## Crane loads whose own line is followed from every state of the left leg's turnover: one that
## wants the leg lying on its hip and foot clamps, and the one that wants it rear up.
const CRADLE_LOAD="LG-440__001"
const LOADS=["LG-410-L__001",CRADLE_LOAD]
var followed: int=0

func _rig() -> Dictionary:
	return {"rail":rail.capture(),"part_way":{"headstock":rail.headstock,"tail_quill":rail.tail_quill},"braces":game.equipment.get_equipment("joint_restraints").capture()}

func _put(rig: Dictionary) -> void:
	game.equipment.get_equipment("joint_restraints").apply(rig.braces)
	rail.apply(rig.rail)
	for field in rig.part_way:rail.set(field,rig.part_way[field])
	rail._pose()

## `rig` with one of its rail's fields changed: a control let go part way.
func _part_way(rig: Dictionary, group: String, field: String, value: float) -> Dictionary:
	var result: Dictionary=rig.duplicate(true);result[group][field]=value
	return result

## Works one control to its stop. The first time on this leg the machine runs there,
## through its own checks and sweeps; after that what it changed is supplied.
func _work(control: Array) -> String:
	var machine: Node=control[0];var id: String=control[1];var way: int=control[2]
	var key: String=rail.active_assembly+id+str(way)
	var before: Dictionary=_rig()
	var error: String=machine.kit_error(id,way)
	if not error.is_empty():return error
	if made.has(key):
		var after: Dictionary=before.duplicate(true)
		for change in made[key]:after[change[0]][change[1]]=change[2]
		_put(after)
		return "it moves nothing" if _rig()==before else ""
	if machine!=rail:machine.kit_goal(id,maxf(0,way))
	elif id=="hip":rail.kit_goal(id,maxf(0,way))
	elif id=="clamp":rail.kit_goal(id,1.0 if way>0 else float(rail.spec.tailstock.quill.hold)/float(rail.spec.tailstock.quill.engaged))
	elif id in ["lift","roll"]:error=stages.jog(rail,rail._kit_actions(id)[0 if way>0 else 1])
	elif id.begins_with("clamps_"):error=rail.kit_set(id,way>0)
	else:error=rail.kit_select(id,way-1)
	if error.is_empty():error=stages.settle(machine)
	var now: Dictionary=_rig();var changes: Array=[]
	for group in now:
		for field in now[group]:
			if now[group][field]!=before[group][field]:changes.append([group,field,now[group][field]])
	if error.is_empty() and changes.is_empty():error="it moves nothing"
	if error.is_empty():made[key]=changes
	return error

## Does what `control` says it waits for, then the next, until it goes itself.
## A crane load is a `control` of its own: ["load", its part, 0].
func _follow(rig: Dictionary, control: Array, at: String) -> void:
	_put(rig)
	var load: bool=control[0] is String
	var who: String="%s %+d"%[control[1],control[2]] if not load else str(control[1])+"'s crane trip"
	var path: Array=[]
	while path.size()<12:
		var told:=_told(control[0].kit_error(control[1],control[2]) if not load else rail.receiving_error(control[1]))
		var reason: String=told.reason
		if reason.is_empty():
			var stuck: String=_work(control) if not load else ("" if load_waits(control[1]) else "the leg isn't as it needs it")
			if not stuck.is_empty():_fault("%s goes, but %s"%[who,stuck],at)
			if not path.is_empty():followed+=1
			return
		path.append(reason)
		# The clamps let a carried leg go at the hip: from here it leaves the station.
		if LEAVES.any(func(words):return reason.begins_with(words)):return
		var named: Array=_named(who,told,at)
		if named.is_empty():_fault("%s says \"%s\", which this test does not know"%[who,reason],at);return
		for next in named:
			if not _goes(who,reason,next,at):return
		for next in named:
			var stuck: String=_work(next)
			if not stuck.is_empty():_fault("%s says \"%s\", but %s"%[who,reason,stuck],at);return
	_fault("%s never goes: %s"%[who," > ".join(path)],at)

## Whether the leg stands as a crane load needs it, read from the rig itself.
func load_waits(uid: String) -> bool:
	if not rail._heads_gripping() or rail.release!=5:return false
	if uid==CRADLE_LOAD:return rail.roll_deg==180 and is_equal_approx(rail.roll_height_m,rail._lift_max())
	return rail.roll_deg==0 and rail.roll_height_m==0

## Every state the built leg passes through on its way rear up and back, its
## controls let go part way too. The leg cart and the towers belong to the dock.
func turnover(side: String) -> void:
	var braces=game.equipment.get_equipment("joint_restraints")
	var home: Dictionary=_rig();var states: Dictionary={}
	var clamps: String="clamps_"+side;var quill: Dictionary=rail.spec.tailstock.quill
	var own: Array=braces.fixtures.filter(func(f):return f.owner==side+"_leg")
	stages.observer=null
	var pass_through=func(steps: Array) -> void:
		for step in steps:
			var error: String=_work([braces if str(step[1]).begins_with("brace_") else rail,step[1],step[2]])
			expect(error.is_empty(),"%s leg, %s: %s"%[side,step[0],error])
			states[step[0]]=_rig()
	states["foot clamp in"]=home
	states["hip clamp half closed"]=_part_way(home,"part_way","headstock",.5)
	states["foot clamp half back"]=_part_way(home,"part_way","tail_quill",(float(quill.hold)+float(quill.engaged))/2)
	pass_through.call([["foot clamp back","clamp",-1],["foot clamp back, hip clamp closed","hip",1]])
	_put(home)
	pass_through.call([["both clamps closed","hip",1],["a brace back",own[0].kit_id,-1]])
	_put(states["both clamps closed"])
	pass_through.call([["leg clamps open",clamps,-1],["leg clamps open, a brace back",own[0].kit_id,-1]])
	states["half raised"]=_part_way(states["leg clamps open"],"rail","roll_height_m",.6)
	_put(states["leg clamps open"])
	pass_through.call([["raised","lift",1],["left walkway LOW","walkway_l",2],["both walkways LOW","walkway_r",2]])
	states["half rolled"]=_part_way(states["both walkways LOW"],"rail","roll_deg",90.0)
	pass_through.call([["rear up","roll",1],["left walkway HIGH","walkway_l",3],["both walkways HIGH","walkway_r",3]])
	for state in states:
		var at: String=side+" leg, "+state
		_put(states[state])
		var errors: Array=rail.validate(rail.capture())
		expect(errors.is_empty(),at+" is a state the rig saves: "+str(errors))
		judge(at)
		var controls: Array=[]
		for id in ["hip","clamp","lift","roll",clamps]:
			for way in [1,-1]:
				if not rail.kit_at_end(id,way):controls.append([rail,id,way])
		for id in ["walkway_l","walkway_r","table"]:
			for way in [1,2,3]:
				if not is_equal_approx(rail.kit_value(id),way-1):controls.append([rail,id,way])
		for fixture in own:controls.append([braces,fixture.kit_id,-1 if fixture.locked else 1])
		if side=="left":controls.append_array(LOADS.map(func(uid):return ["load",uid,0]))
		for control in controls:_follow(states[state],control,at)
	_put(home);stages.observer=self

func _fault(text: String, at: String) -> void:
	if not bad.has(text):bad[text]=at

func run() -> void:
	if not await start("foot_drives"):finish("FOOT_RIG_REFUSALS");return
	walk("foot_drives","hip_cylinders_a")
	for load in REAR_LOADS:
		expect(lifted.has(load) and fasten.has(load),load+" names the empty hook and then the fasteners")
	turnover("left")
	verdict("FOOT_RIG_REFUSALS")

## Works the stages from `first` to `last`, judging before each control. A leg
## dock named in `turned` has its leg turned over before it is docked.
func walk(first: String, last: String, turned: Array = []) -> void:
	stages.observer=self
	for each in Stages.ALL.slice(Stages.ALL.find(first),Stages.ALL.find(last)+1):
		stage=each
		if each in turned:turnover(each.trim_suffix("_leg_dock"))
		var error: String=stages.complete(each)
		expect(error.is_empty(),"supplied: "+each+": "+error)
		if not error.is_empty():break
		judge(each+" done")

func verdict(tag: String, turned: bool = true) -> void:
	expect(seen.size()>40,"%d refusals heard"%seen.size())
	if turned:expect(followed>100,"%d refusals of the turnover followed until the control went"%followed)
	expect(bad.is_empty(),"every refusal names something to do now:\n  "+"\n  ".join(bad.keys().map(func(text):return text+" ("+bad[text]+")")))
	finish(tag)

func finish(tag: String) -> void:
	var passed: bool=checks.all(func(c):return c.passed)
	print(tag," ","PASS " if passed else "FAIL ",checks.size()," checks")
	if is_instance_valid(game):game.free()
	quit(0 if passed else 1)
