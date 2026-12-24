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
	if not dock(carrier) or not supply("shin"):return
	if not (tail_stroke("in") and send_home(carrier)):expect(false,"the foot clamp takes the leg");return
	expect(not filled("socket") and latches.controls().is_empty(),"no socket and no latch is there before the player fits them")
	var plug: String="FA-605__001"
	var refusal: String=game.model.placement_error(LEG,"main_input",plug)
	expect(refusal.to_lower().contains("shin socket"),"the foot's plug asks for the socket: "+refusal)
	if not await carry("lg-513","socket"):return
	if not await hardware("socket",4):return
	if not await carry("lg-main-input","main_input"):return

	for task in ["fork","spar"]:
		if not supply(task):return
	if not await carry("lg-512","harness"):return
	for kind in ["lg-521"]:game.model.stock_pocket(kind)
	await frames(2)
	for n in [1,2,3,4]:
		driver.select_kind("lg-521");await frames(2)
		if not await fit("clamp_%d"%n,3):return
	expect(not latches.action_error("clamp_1").is_empty(),"a latch waits for its bolt: "+latches.action_error("clamp_1"))
	for n in [1,2,3,4]:
		if not await hardware("clamp_%d"%n,1):return
		if n==1:
			# Bolts for the other clamps still in the hand don't take the aim off a latch.
			game.model.stock_pocket("h-12030");await frames(2)
			driver.select_kind("h-12030");await frames(2)
			expect(game.model.selected_kind()=="h-12030","bolts for the next clamp are selected")
			if not await press("clamp_1",true):return
	var body: Array=game.assembly_node(LEG).get_children().filter(func(node):return node is MeshInstance3D and node.get_meta("slot_id","")=="clamp_1")
	expect(body.size()==1 and str(body[0].get_meta("visual_model","")).ends_with(".body"),"the fitted clamp draws its body, and the latch swings apart from it: "+str(body.map(func(node):return node.get_meta("visual_model",""))))
	for n in [1,2,3,4]:
		if not await press("clamp_%d"%n,true):return
	expect(latches.open_error(LEG).is_empty(),"every latch is shut")

	# Undo runs backwards: the last clamp's latch opens before its bolt comes out.
	var last: Dictionary=game.equipment.undo(LEG)
	expect(last.handled and last.error.contains("latch"),"a shut latch holds its bolt: "+last.error)
	if not await press("clamp_4",false):return
	expect(not latches.open_error(LEG).is_empty(),"an open latch keeps the leg at the rig: "+latches.open_error(LEG))
	expect(not game.equipment.undo(LEG).handled and game.model.undo(LEG).ok and not filled("clamp_4/bolt_1"),"with the latch open the bolt comes out")

	var saved: Dictionary=JSON.parse_string(JSON.stringify(latches.capture()))
	expect(latches.validate(saved).is_empty(),"the latches save: "+str(latches.validate(saved)))
	saved.shut.clamp_4=true
	expect(not latches.validate(saved).is_empty(),"a save can't hold a shut latch without its bolt")

## Each connection is also in plain sight from somewhere to stand beside it: the
## game's own targeting lets a click through the leg's body, this doesn't.
func fit(sid: String, settle_ticks: int, scene: Array = []) -> bool:
	var point: Vector3=game.components.slot_point(LEG,sid);var bodies: Array=latches._leg_bodies(LEG)
	var stands: Array[Vector3]=places(sid,48)
	var clear: Array=stands.filter(func(feet):return game.targeting.can_see(point,bodies,false,.065,feet+Vector3.UP*1.6))
	print("LATCH SIGHT %s in plain sight from %d of %d places"%[sid,clear.size(),stands.size()])
	expect(not clear.is_empty(),sid+" can be seen past the leg from somewhere to stand")
	return await super(sid,settle_ticks,scene)

func supply(task: String) -> bool:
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

## E on a latch, from the first place beside the clamp that can aim at it; the
## lever swings rather than jumping.
func press(id: String, shut: bool) -> bool:
	var said:={};var stood:=0;var tried:=0
	for feet in places(id):
		tried+=1
		driver.stage_pose(id,feet);await frames(1)
		driver.look(latches.latch_point(id));await frames(4)
		if game.target.get("controller")!=latches or game.target.get("action","")!=id:said[str(game.target.get("type","none"))+" "+str(game.target.get("sid",game.target.get("action","")))]=true;continue
		if not game.targeting.access(game.targeting.target_receivers()).is_empty():said["blocked"]=true;continue
		stood+=1
		said[str(game.hud.target_label.text)]=true
		if latches.shut[id]!=shut:
			driver.tap(KEY_E);await frames(3)
			if latches.shut[id]==shut:
				expect(latches.drawn[id]>0 and latches.drawn[id]<1,"%s's latch swings: %.2f"%[id,latches.drawn[id]])
				await frames(20)
	print("LATCH %s aimed from %d of %d places"%[id,stood,tried])
	expect(latches.shut[id]==shut and latches.drawn[id]==(1.0 if shut else 0.0),"E %s %s's latch: %s"%["shuts" if shut else "opens",id,str(said.keys())])
	return latches.shut[id]==shut
