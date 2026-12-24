extends "res://tests/kit/stage_section.gd"
## No refusal of the foot rig sends the player to a control that is refused
## itself (playtest 2026-12-24: the lever named the core prop, the core prop the
## ankle pins). The stage runner works both feet through the whole cycle, from
## the core prop still up to the empty right-foot rig home; before each of its
## controls, and half way through each foot rig move, every foot rig control
## that says no must name one that would move now, or work done by hand or by
## the crane. The cradle's rear clamps and the crane's own lines about the foot
## rig are held to the same; so are both leg clamp handles, whatever sends the
## player to them, and the crane's lines about the leg rig, there and half way
## through each leg rig move, and the foot cradle's own controls and the holes
## that wait on them. Model states only, no physics or input.
## What a refusal opens with -> the control it sends the player to, and which way.
const NAMED=[["Raise the foot rig","foot_carrier","up",1],["Lower the foot rig","foot_carrier","down",-1],
	["Drive the foot rig home","foot_carrier","drive",-1],["Drive the foot rig","foot_carrier","drive",1],["Back the foot rig off","foot_carrier","drive",-1],
	["Tip the foot rig onto","foot_carrier","turn",1],["Tip the foot","foot_carrier","turn",-1],
	["Lower the foot clamp lift","leg_rail","lift",-1],["Raise the foot clamp lift","leg_rail","lift",1],
	["Push the foot clamp in","leg_rail","clamp",1],["Open the foot clamp","leg_rail","clamp",-1],
	["Retract the core prop","foot_jig","prop",-1],["Roll the foot upright","foot_jig","roll",-1],
	["Open the rear clamps","foot_jig","clamps",-1],["Close the rear clamps","foot_jig","clamps",1],["Open the toe clamp","foot_jig","toe",-1],["Close the toe clamp","foot_jig","toe",1],
	["Roll the foot onto its side","foot_jig","roll",1],["Raise the core prop","foot_jig","prop",1],
	["Use the left leg clamps","leg_rail","clamps_left",0],["Use the right leg clamps","leg_rail","clamps_right",0],
	["Close the left leg clamps","leg_rail","clamps_left",1],["Close the right leg clamps","leg_rail","clamps_right",1],
	["Close the leg clamps","leg_rail","clamps_LANE",1],["Release the leg clamps","leg_rail","clamps_LANE",-1],["Release the empty leg clamps","leg_rail","clamps_LANE",-1],
	["Raise the tower","leg_rail","tower_LANE",1],["Lower the tower","leg_rail","tower_LANE",-1],
	["Move the table to the build station","leg_rail","table",2],["Move the table to the left-hip","leg_rail","table",1],["Move the table to the right-hip","leg_rail","table",3],
	["Drive the leg cart back","leg_rail","cart",-1],["Drive the leg cart to the bay","leg_rail","cart",1],
	["Pull back the foot clamp","leg_rail","clamp",-1]]
## Refusals that name the work itself, by hand or by the crane.
const WORK=["Pin both ankle drives first.","Fit all six sole pads first.","Finish the foot first.","Bolt the shin flange first.","Remove the leg's later parts first.",
	"Set the load down and stow the connectors first.","Detach the crane first.","Stow the empty pallet first.","Crane the prepared foot onto the foot rig first.",
	"Seat the foot on the leg rig first.","Dock the leg in the hip first.","Open the lower gantry first.","Fit the hip retention and lock pins first.",
	"Return the leg to the build station first.","Take the leg off the station first.","Leave the pallet on the foot clamp."]
## The crane's lines about the foot rig, and the cradle's: judged only where they name a control.
const CRANE=["pallet off","right foot on","left leg part on","right leg part on"]
const CRADLE="cradle "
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
	for way in [["up",1],["down",-1],["drive",1],["drive",-1],["turn",1],["turn",-1]]:said["%s %+d"%way]=carrier.kit_error(way[0],way[1])
	var jig=game.equipment.get_equipment("foot_jig")
	if jig.rear_clamps_closed and jig.roll_stop()=="0":said["rear clamps"]=jig.kit_error("clamps",-1)
	if jig.foot_on_jig():
		for id in ["prop","roll","carriage","toe","clamps"]:
			for way in [1,-1]:
				if not jig.kit_at_end(id,way):said["%s%s %+d"%[CRADLE,id,way]]=jig.kit_error(id,way)
		said[CRADLE+"sole hole"]=jig.placement_error("foot","FA-300__001")
		said[CRADLE+"upright hole"]=jig.placement_error("foot","FA-402__001")
		said[CRADLE+"heel cover"]=game.equipment.slot_state_error("foot","FA-402__001")
	said["pallet off"]=carrier.source_error(carrier.PALLET)
	said["right foot on"]=carrier.receiving_error("right_foot")
	for id in ["clamps_left","clamps_right"]:
		for way in [1,-1]:
			if not rail.kit_at_end(id,way):said["%s %+d"%[id,way]]=rail.kit_error(id,way)
	for control in [["cart",1],["cart",-1],["table",1],["table",2],["table",3],["tower_left",0],["tower_right",0]]:
		var reason: String=rail.kit_error(control[0],control[1])
		if "leg clamps" in reason:said["%s %d"%control]=reason
	said["left leg part on"]=rail.receiving_error("LG-100__001");said["right leg part on"]=rail.receiving_error("R-LG-100__001")
	for who in said:
		var reason: String=said[who]
		if reason.is_empty():continue
		var heard: Array=[who,reason,carrier.path,carrier.park,carrier.withdrawal]
		if not seen.has(heard):print("SAYS %-14s %-58s path %.2f park %.2f off %.2f  %s"%[who,reason,carrier.path,carrier.park,carrier.withdrawal,at])
		seen[heard]=true
		var named: Array=NAMED.filter(func(n):return reason.begins_with(n[0]))
		if named.is_empty():
			# The leg rig names the part an unfinished leg waits for.
			if reason in ["left_leg","right_leg"].map(func(leg):return game.model.finish_first(leg,"structural_ready")):continue
			if reason not in WORK and who not in CRANE and not who.begins_with(CRADLE):_fault("%s says \"%s\", which this test does not know"%[who,reason],at)
			continue
		var machine: Node=game.equipment.get_equipment(named[0][1])
		var own: String=machine.kit_error(str(named[0][2]).replace("LANE",rail.lane),named[0][3])
		if not own.is_empty():_fault("%s says \"%s\", and that says \"%s\""%[who,reason,own],at)

func _fault(text: String, at: String) -> void:
	if not bad.has(text):bad[text]=at

func run() -> void:
	if not await start("foot_drives"):finish("FOOT_RIG_REFUSALS");return
	stages.observer=self
	for each in Stages.ALL.slice(Stages.ALL.find("foot_drives"),Stages.ALL.find("right_leg_dock")+1):
		stage=each
		var error: String=stages.complete(each)
		expect(error.is_empty(),"supplied: "+each+": "+error)
		if not error.is_empty():break
		judge(each+" done")
	expect(seen.size()>40,"%d refusals heard"%seen.size())
	expect(bad.is_empty(),"every refusal names something to do now:\n  "+"\n  ".join(bad.keys().map(func(text):return text+" ("+bad[text]+")")))
	finish("FOOT_RIG_REFUSALS")

func finish(tag: String) -> void:
	var passed: bool=checks.all(func(c):return c.passed)
	print(tag," ","PASS " if passed else "FAIL ",checks.size()," checks")
	if is_instance_valid(game):game.free()
	quit(0 if passed else 1)
