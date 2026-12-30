extends "res://tests/leg_armour_input_test.gd"
## The left shin's wiring on the live game, by real aim, clicks and E: the
## socket after the ankle, the foot's plug into it only then, and with the
## upper-leg beam on, the harness, its clamps and their latches. Pickup from the
## shelf and travel are supplied, as in leg_armour_input_test.
const WIRING:=["socket","main_input","harness","clamp_1","clamp_2","clamp_3","clamp_4"]
var latches

func run() -> void:
	await wire()
	finish_as("SHIN_WIRING_INPUT")

func wire() -> void:
	if not await start("left_leg_build"):return
	bind();driver=PlayerDriver.new(game);latches=game.equipment.get_equipment("shin_latches")
	if not dock(carrier) or not bring("shin"):return
	if not (tail_stroke("in") and send_home(carrier)):expect(false,"the foot clamp takes the leg");return
	expect(not filled("socket") and latches.controls().is_empty(),"no socket and no latch is there before the player fits them")
	var plug: String="FA-605__001"
	var refusal: String=game.model.placement_error(LEG,"main_input",plug)
	expect(refusal.to_lower().contains("shin socket"),"the foot's plug asks for the socket: "+refusal)
	if test_part("socket"):
		if not await carry("lg-513","socket"):return
		if not await hardware("socket",4):return
		if not await carry("lg-main-input","main_input"):return

	else:
		stages._fill(LEG,stages._slots(LEG,["socket","main_input"]))
		# The socket leaves both kinds in the pockets. Without the washers,
		# the prompt sends the player to their drawer before judging the screw.
		for kind in ["w-12","h-12030"]:game.model.stock_pocket(kind)
		await frames(2)
	if not test_part("harness"):return
	for task in ["fork","spar"]:
		if not bring(task):return
	if not await carry("lg-512","harness"):return
	for kind in ["lg-521"]:game.model.stock_pocket(kind)
	await frames(2)
	for n in [1,2,3,4]:
		driver.select_kind("lg-521");await frames(2)
		if not await fit("clamp_%d"%n,3):return
	expect(not latches.action_error("clamp_1").is_empty(),"a latch waits for its bolt: "+latches.action_error("clamp_1"))
	await holes_answer()
	for n in [1,2,3,4]:
		if not await hardware("clamp_%d"%n,1):return
		if n==1:
			# Bolts for the other clamps still in the hand don't take the aim off a latch.
			game.model.stock_pocket("h-12030");await frames(2)
			driver.select_kind("h-12030");await frames(2)
			expect(game.model.selected_kind()=="h-12030","bolts for the next clamp are selected")
			if not await latch("clamp_1",true):return
	var body: Array=game.assembly_node(LEG).get_children().filter(func(node):return node is MeshInstance3D and node.get_meta("slot_id","")=="clamp_1")
	expect(body.size()==1 and str(body[0].get_meta("visual_model","")).ends_with(".body"),"the fitted clamp draws its body, and the latch swings apart from it: "+str(body.map(func(node):return node.get_meta("visual_model",""))))
	for n in [1,2,3,4]:
		if not await latch("clamp_%d"%n,true):return
	expect(latches.open_error(LEG).is_empty(),"every latch is shut")

	if not await latch("clamp_4",false):return
	expect(not latches.open_error(LEG).is_empty(),"an open latch keeps the leg at the rig: "+latches.open_error(LEG))

	var saved: Dictionary=JSON.parse_string(JSON.stringify(latches.capture()))
	expect(latches.validate(saved).is_empty(),"the latches save: "+str(latches.validate(saved)))
	saved.shut.clamp_4=true
	var slots: Dictionary=game.model.assemblies[LEG].slots
	var bolt: String=slots["clamp_4/bolt_1"]
	slots["clamp_4/bolt_1"]=""
	expect(not latches.validate(saved).is_empty(),"a save cannot hold a shut latch without the bolt")
	slots["clamp_4/bolt_1"]=bolt

## Clamps on but not bolted and a wrong screw in the hand: a straight aim at a
## bolt hole says that it is the wrong one, though the clamp's latch hangs close by.
func holes_answer() -> void:
	game.model.stock_pocket("s-36140");await frames(2)
	driver.select_kind("s-36140");await frames(2)
	expect(game.model.selected_kind()=="s-36140","a wrong screw is selected")
	for sid in ["clamp_1/washer_1","clamp_2/washer_1"]:
		var stands:=places(sid,24);var told:=0;var said:={}
		for feet in stands:
			driver.stage_pose(sid,feet);await frames(1)
			driver.look(game.components.slot_point(LEG,sid));await frames(2)
			var text: String=game.hud.target_label.text
			if text=="Wrong part" and game.target.get("sid","")==sid:told+=1
			else:said[text]=true
		print("HOLE %s answers from %d of %d places"%[sid,told,stands.size()])
		expect(told*20>=stands.size()*19 and told>0,"%s refuses the wrong screw from %d of %d places, else %s"%[sid,told,stands.size(),str(said.keys())])

## Each connection is also in plain sight from somewhere to stand beside it: the
## game's own targeting lets a click through the leg's body, this doesn't.
func fit(sid: String, settle_ticks: int, scene: Array = []) -> bool:
	var point: Vector3=game.components.slot_point(LEG,sid);var bodies: Array=latches._leg_bodies(LEG)
	var stands: Array[Vector3]=places(sid,48)
	var clear: Array=stands.filter(func(feet):return game.targeting.can_see(point,bodies,false,.065,feet+Vector3.UP*1.6))
	print("LATCH SIGHT %s in plain sight from %d of %d places"%[sid,clear.size(),stands.size()])
	expect(not clear.is_empty(),sid+" can be seen past the leg from somewhere to stand")
	return await super(sid,settle_ticks,scene)

func bring(task: String) -> bool:
	var error: String=stages._transfer(task)
	var braces=game.equipment.get_equipment("joint_restraints")
	if error.is_empty():
		stages._fill(LEG,stages.hand_slots(LEG).filter(func(sid):return sid.get_slice("/",0) not in WIRING and not sid.get_slice("/",0).ends_with("_stay")))
		for fixture in braces.fixtures:
			if error.is_empty() and fixture.owner==LEG and fixture.spec.milestone==task+"_secured":error=stages.command(braces,"engage:"+fixture.id)
	if error.is_empty():error=stages._park()
	expect(error.is_empty(),"supplied "+task+": "+error)
	return error.is_empty()

func carry(kind: String, sid: String) -> bool:
	game.components.collect(kind);await frames(4)
	expect(not game.model.held_item().is_empty(),kind+" is in the player's hands")
	return await fit(sid,30)

func hardware(sid: String, count: int) -> bool:
	for kind in ["w-12","h-12030"]:game.model.stock_pocket(kind)
	await frames(2)
	for n in range(1,count+1):
		for step in [["w-12","washer_"],["h-12030","bolt_"]]:
			driver.select_kind(step[0]);await frames(2)
			if not await fit("%s/%s%d"%[sid,step[1],n],3):return false
	return true
