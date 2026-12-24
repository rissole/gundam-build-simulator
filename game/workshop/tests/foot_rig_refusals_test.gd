extends "res://tests/kit/stage_section.gd"
## No refusal of the foot rig sends the player to a control that is refused
## itself (playtest 2026-12-24: the lever named the core prop, the core prop the
## ankle pins). The stage runner works both feet through the whole cycle, from
## the core prop still up to the empty right-foot rig home; before each of its
## controls, and half way through each foot rig move, every foot rig control
## that says no must name one that would move now, or work done by hand or by
## the crane. The cradle's rear clamps and the crane's own lines about the foot
## rig are held to the same. Model states only, no physics or input.
## What a refusal opens with -> the control it sends the player to, and which way.
const NAMED=[["Raise the foot rig","foot_carrier","up",1],["Lower the foot rig","foot_carrier","down",-1],
	["Drive the foot rig home","foot_carrier","drive",-1],["Drive the foot rig","foot_carrier","drive",1],["Back the foot rig off","foot_carrier","drive",-1],
	["Tip the foot rig onto","foot_carrier","turn",1],["Tip the foot","foot_carrier","turn",-1],
	["Lower the foot clamp lift","leg_rail","lift",-1],["Raise the foot clamp lift","leg_rail","lift",1],
	["Push the foot clamp in","leg_rail","clamp",1],["Open the foot clamp","leg_rail","clamp",-1],
	["Retract the core prop","foot_jig","prop",-1],["Roll the foot upright","foot_jig","roll",-1],
	["Open the rear clamps","foot_jig","clamps",-1]]
## Refusals that name the work itself, by hand or by the crane.
const WORK=["Pin both ankle drives first.","Fit all six sole pads first.","Finish the foot first.","Bolt the shin flange first.","Remove the leg's later parts first.",
	"Set the load down and stow the connectors first.","Detach the crane first.","Stow the empty pallet first.","Crane the prepared foot onto the foot rig first.",
	"Return the leg to the build station first.","Take the leg off the station first.","Leave the pallet on the foot clamp."]
## The crane's lines about the foot rig: judged only where they name a control.
const CRANE=["pallet off","right foot on"]
var seen: Dictionary={}
var bad: Array[String]=[]
var stage: String

func fill(owner: String, permitted: Array) -> void:Staging.fill(game,owner,permitted)

func before_control(controller: Node, action: String) -> void:
	var at: String="%s, before %s %s"%[stage,controller.equipment_id,action]
	judge(at)
	if controller==carrier and action in carrier.JOGS:
		var plan: Array=carrier._jog_plan(action)
		if not plan.is_empty():_judge_at(plan[0],lerpf(float(carrier.get(plan[0])),plan[1],.5),at+", half way")
	# A second press of Down takes the empty support into the pit.
	if carrier.at_handover() and not carrier.carrying():_judge_at("park",1.0,at+", parked")

func _judge_at(field: String, value: float, at: String) -> void:
	var before: float=carrier.get(field)
	carrier.set(field,value);judge(at);carrier.set(field,before)

func judge(at: String) -> void:
	var said: Dictionary={}
	for way in [["up",1],["down",-1],["drive",1],["drive",-1],["turn",1],["turn",-1]]:said["%s %+d"%way]=carrier.kit_error(way[0],way[1])
	var jig=game.equipment.get_equipment("foot_jig")
	if jig.rear_clamps_closed and jig.roll_stop()=="0":said["rear clamps"]=jig.kit_error("clamps",-1)
	said["pallet off"]=carrier.source_error(carrier.PALLET)
	said["right foot on"]=carrier.receiving_error("right_foot")
	for who in said:
		var reason: String=said[who]
		if reason.is_empty() or seen.has([who,reason,carrier.path,carrier.park,carrier.withdrawal]):continue
		seen[[who,reason,carrier.path,carrier.park,carrier.withdrawal]]=true
		print("SAYS %-14s %-58s path %.2f park %.2f off %.2f  %s"%[who,reason,carrier.path,carrier.park,carrier.withdrawal,at])
		var named: Array=NAMED.filter(func(n):return reason.begins_with(n[0]))
		if named.is_empty():
			if reason not in WORK and who not in CRANE:bad.append("%s says \"%s\", which this test does not know (%s)"%[who,reason,at])
			continue
		var machine: Node=game.equipment.get_equipment(named[0][1])
		var own: String=machine.kit_error(named[0][2],named[0][3])
		if not own.is_empty():bad.append("%s says \"%s\", and that says \"%s\" (%s)"%[who,reason,own,at])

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
	expect(bad.is_empty(),"every refusal names something to do now:\n  "+"\n  ".join(bad))
	finish("FOOT_RIG_REFUSALS")

func finish(tag: String) -> void:
	var passed: bool=checks.all(func(c):return c.passed)
	print(tag," ","PASS " if passed else "FAIL ",checks.size()," checks")
	if is_instance_valid(game):game.free()
	quit(0 if passed else 1)
