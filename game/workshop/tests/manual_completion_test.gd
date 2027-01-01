extends "res://tests/kit/harness.gd"
## Isolated saved-state fixtures against production manual and equipment logic.
## These check progression, not physical assembly, reach or presentation.
const Objectives = preload("res://scripts/manual_objectives.gd")
const Progress = preload("res://scripts/manual_progress.gd")
var game
var crane
var rail
var foot
var pins
var latches
var braces

func _initialize() -> void:call_deferred("run")

func machine(script, id: String):
	var value = script.new();game.add_child(value);value.game=game;value.equipment_id=id;game.equipment.register(value)
	return value

func page(owner: String, index: int) -> Dictionary:
	return game.model.definitions.assemblies[game.model.assemblies[owner].definition].manual[index]

func fill(owner: String, slots: Array) -> void:
	for sid in slots:
		var spec: Dictionary = game.model.slot_definition(owner,str(sid))
		game.model.assemblies[owner].slots[sid] = str(spec.get("assembly",spec.get("pose_source","fixture")))

func evaluate(owner: String, index: int) -> Dictionary:return Objectives.evaluate(game,owner,page(owner,index))
func _page_index(owner: String, title: String) -> int:
	var pages: Array=game.model.definitions.assemblies[game.model.assemblies[owner].definition].manual
	for index in pages.size():
		if str(pages[index].title)==title:return index
	return -1

## The built chest carries what is fitted to it: the core, the backpack, the arms and the pauldrons.
func on_chest(title: String) -> Dictionary:return evaluate("chest_base",_page_index("chest_base",title))

func run() -> void:
	game = preload("res://tests/kit/model_workshop.gd").new();root.add_child(game)
	expect(game.setup().is_empty(),"authored model loads")
	var front=machine(preload("res://tests/kit/manual_fronts.gd"),"workshop_access")
	crane=machine(preload("res://scripts/service_crane.gd"),"service_crane")
	crane.tasks=preload("res://scripts/hangar_layout.gd").layout().crane.tasks
	crane.task="foot_cradle";crane.station="park";crane.raised=true;crane.END_IDS=["a","b"]
	crane.endpoints={"a":{"state":"stowed","point":""},"b":{"state":"stowed","point":""}}
	rail=machine(preload("res://scripts/indexed_leg_rail.gd"),"leg_rail")
	rail.spec=preload("res://scripts/hangar_layout.gd").layout().workshop.rail
	rail.active_assembly="left_leg";rail.lane="left";rail.index_x=rail.spec.station_x;rail.travel_z=rail.spec.home_z;rail.engaged=true
	foot=machine(preload("res://scripts/foot_carrier.gd"),"foot_carrier")
	pins=machine(preload("res://scripts/captive_controls.gd"),"captive_controls")
	pins.specs=game.leg_content.equipment.captive_controls
	for id in pins.specs:pins.locked[id]=false
	latches=machine(preload("res://scripts/shin_latches.gd"),"shin_latches")
	latches.specs=game.leg_content.equipment.shin_latches
	for id in latches.specs:latches.shut[id]=false
	var couplings=machine(preload("res://scripts/line_couplings.gd"),"line_couplings")
	couplings.specs=game.leg_content.equipment.line_couplings
	for id in couplings.specs:couplings.made[id]=true
	var supports=machine(preload("res://scripts/module_supports.gd"),"module_supports")
	supports.locks={"yaw":true,"lean":true};supports.jaws.resize(4);supports.jaws.fill(0.0);supports.jaw_goals.resize(4);supports.jaw_goals.fill(0.0)
	braces=machine(preload("res://scripts/passive_joint_restraints.gd"),"joint_restraints")
	for owner in ["left_leg","right_leg"]:
		for group in ["ankle","knee","beam"]:
			for side in ["outboard","inboard"]:braces.fixtures.append({"id":owner+":"+group+":"+side,"locked":false})
	var progress=Progress.new(game)
	expect(not progress.complete(),"fresh workshop is not complete")
	expect(evaluate("left_leg",2).current == 0,"initial parked crane does not tick a delivery")
	# A released delivery has no final CLOSE: the empty crane stays at the
	# connection and its next pickup leaves through the open upper leaves.
	var hip_location: String=game.model.assemblies.pelvis.location
	game.model.assemblies.pelvis.location="support:pelvis_gantry"
	crane.task="pelvis";crane.station="receiver"
	for value in [1.0,0.0]:
		front.set_front("upper",value)
		expect(evaluate("pelvis",0).current==-1,"released hip delivery is complete with the upper leaves at "+str(value))
	crane.task="shin";crane.station="park"
	expect(evaluate("pelvis",0).current==-1,"the next crane task preserves hip completion")
	game.model.assemblies.pelvis.location=hip_location;front.set_front("upper",0.0)
	# Reproduce leaving a captive pin out and starting the next cylinder.
	fill("pelvis",page("pelvis",8).slots)
	fill("pelvis",["cylinder_2"])
	var steps=[{"owner":"pelvis","page":page("pelvis",8)},{"owner":"pelvis","page":page("pelvis",9)}]
	expect(not Objectives.done_states(game,steps)[0] and evaluate("pelvis",8).current == 2,"next cylinder cannot finish the previous lock pin")
	pins.locked.left_hip_1=true
	expect(Objectives.done_states(game,steps)[0] and evaluate("pelvis",8).current == -1,"inserted pin completes both step and objective")
	pins.locked.left_hip_1=false
	expect(not Objectives.done_states(game,steps)[0],"pulling the pin reopens the step")
	# The same stop must not count as mounting the other foot or leg.
	foot.path=3.0;foot.receiving_assembly="left_leg"
	expect(not evaluate("right_leg",2).started and not evaluate("right_leg",2).fits_complete,"left foot dock pose does not advance the right-foot page")
	# Docked: heads parked (the tailstock AWAY holding the pallet), left gallery stowed.
	rail.tail_latched=true;rail.tail_carriage=0.0;rail.tail_quill=float(rail.spec.tailstock.quill.hold);rail.gallery_l=0.0
	rail.index_x=rail.spec.lanes.left;rail.travel_z=rail.spec.bay_z;rail.tilt_deg=90.0;rail.rise_m=rail.spec.dock_rise
	expect(not evaluate("pelvis",13).started,"left leg dock pose does not advance the right-leg page")
	game.model.assemblies.left_leg.slots.foot="foot"
	game.model.assemblies.foot.parent="left_leg"
	game.model.assemblies.pelvis.slots.left_leg="left_leg"
	# Shared-machine prefixes must all match. A foot rig already home is not
	# evidence of releasing the leg rig; selecting the right leg is not a foot reset.
	foot.path=0.0
	var reset=evaluate("pelvis",11)
	expect(reset.current==0 and not reset.machine_complete,"foot rig home cannot tick leg release")
	rail.engaged=false;rail.release=5.0;rail.rise_m=0.0
	reset=evaluate("pelvis",11)
	expect(reset.ticked == [true,false,false,false,false],"released leg still requires the rail to return, got "+str(reset.ticked))
	rail.tilt_deg=0.0;rail.travel_z=rail.spec.home_z;rail.index_x=rail.spec.station_x
	reset=evaluate("pelvis",11)
	expect(reset.ticked == [true,true,true,true,false],"the empty rig home still requires the right leg clamps' grab, got "+str(reset.ticked))
	rail.active_assembly="right_leg";rail.receiver_slot="right_leg";rail.lane="right"
	expect(evaluate("pelvis",11).current == 4,"the right leg selected but released leaves the grab, got "+str(evaluate("pelvis",11).current))
	rail.engaged=true;rail.release=0.0
	expect(evaluate("pelvis",11).current == -1,"the right leg clamps' grab completes release")
	# Foot T06, its own page: tailstock IN, the foot rig bolts on at the seat,
	# tailstock OPEN, the foot rig home with the pallet.
	var recovery: int=_page_index("left_leg","Recover the sole pallet")
	expect(evaluate("left_leg",recovery).current == 0,"the pallet on the tailstock leaves the recovery to do")
	rail.tail_quill=float(rail.spec.tailstock.quill.engaged);foot.path=3.0;foot.withdrawal=0.0;foot.park=0.0
	rail.tail_latched=false;rail.tail_quill=0.0;rail.tail_carriage=1.0
	reset=evaluate("left_leg",recovery)
	expect(reset.ticked == [true,true,true,true,true,true,true,true,false,false,false] and reset.current != -1,"the pallet back on the foot rig at the seat ticks the recovery but a rig left there keeps it open, got "+str(reset.ticked))
	foot.path=0.0
	expect(evaluate("left_leg",recovery).current == -1,"the foot rig home with the pallet completes the recovery")
	# Revision 3.3: the crane takes empty pallet #1 to its rest and the support
	# is bare (not bolted); the delivered trip keeps the recovery and the left
	# reset done, and completes the right leg's "Empty pallet" page.
	game.model.assemblies.sole_pallet.location="support:pallet_rest"
	expect(not foot.manual_state().bolted,"the support is bare once pallet #1 is on its rest")
	expect(evaluate("left_leg",recovery).current == -1,"pallet #1 on its rest keeps the recovery done")
	expect(evaluate("pelvis",11).current == -1,"pallet #1 on its rest keeps the left reset done")
	expect(evaluate("right_leg",_page_index("right_leg","Empty pallet")).current == -1,"pallet #1 on its rest completes the empty-pallet page")
	game.model.assemblies.sole_pallet.location="support:foot_rig_pallet"
	expect(evaluate("right_leg",_page_index("right_leg","Empty pallet")).current != -1,"pallet #1 still on the foot rig leaves the empty-pallet page to do")
	game.model.assemblies.right_foot.location="support:foot_carrier"
	foot.receiving_assembly="right_leg";foot.path=1.5
	expect(evaluate("pelvis",11).current == -1,"left reset stays complete while the next delivered foot moves")
	# Once the right foot is really installed, reuse of both rigs is durable proof.
	game.model.assemblies.right_leg.slots.foot="right_foot"
	game.model.assemblies.right_foot.parent="right_leg"
	foot.receiving_assembly="right_leg";foot.path=3.0;rail.index_x=rail.spec.lanes.right;rail.travel_z=rail.spec.bay_z;rail.tilt_deg=90.0
	expect(evaluate("pelvis",11).current == -1,"right-foot installation preserves the completed left reset")
	expect(evaluate("left_leg",1).current == -1,"left-foot docking stays complete after rig reuse")
	game.model.assemblies.right_leg.slots.foot="";game.model.assemblies.right_foot.parent=""
	expect(evaluate("right_leg",2).current != -1,"undo mounting reopens the actual right-foot seat")
	game.model.assemblies.right_foot.location="support:right_foot_store"
	expect(evaluate("pelvis",11).current != -1,"returning the right foot to stock removes its reset evidence")
	# A released delivery stays complete after crane reuse, but not after undo.
	fill("left_leg",["shin"]);fill("left_leg",page("left_leg",3).slots)
	# The rider released the seated shin before bolting it (user, 2026-12-19).
	crane.task="shin";crane.station="receiver";crane.raised=false
	expect(evaluate("left_leg",3).current != -1,"retention still requires deliberate ankle brace locks")
	for fixture in braces.fixtures:
		if fixture.id.begins_with("left_leg:ankle:"):fixture.locked=true
	expect(evaluate("left_leg",3).current == -1,"bolts and both ankle braces complete retention wherever the crane is")
	crane.task="fork";crane.station="source"
	var retained=evaluate("left_leg",3)
	expect(retained.current == -1 and retained.ticked.all(func(tick):return tick),"crane reuse preserves consistent Done ticks")
	game.model.assemblies.left_leg.slots.shin=""
	expect(evaluate("left_leg",2).current != -1,"removed load invalidates the delivery evidence")
	# Mixed machine states keep permanent controls mandatory.
	game.model.assemblies.pelvis.location="support:pelvis_gantry"
	crane.task="right_foot";crane.station="park"
	expect(evaluate("pelvis",0).current == -1,"delivered hip stays done after crane reuse")
	# The waist locks are engaged on the rig, on the waist pages (frame-up hip).
	var lock_page := -1
	for index in game.model.definitions.assemblies.pelvis.manual.size():
		if page("pelvis",index).get("objectives",[]).any(func(o):return o.get("command","")=="lock:yaw"):lock_page=index
	fill("pelvis",page("pelvis",lock_page).slots)
	expect(evaluate("pelvis",lock_page).current == -1,"the engaged yaw lock completes its waist page")
	supports.locks.yaw=false
	expect(evaluate("pelvis",lock_page).current != -1,"later crane work cannot hide a removed waist lock")
	supports.locks.yaw=true
	for sid in page("pelvis",lock_page).slots:game.model.assemblies.pelvis.slots[sid]=""
	# No ready row is a blocked manual, not a completed robot.
	progress._data={"chapters":[{"id":"blocked","title":"Blocked","after":["unfinished"],"steps":[["pelvis",8]]}]}
	progress.refresh()
	expect(progress.tracked().is_empty() and not progress.complete(),"all-locked manual is not robot completion")
	pins.locked.left_hip_1=true;progress.refresh()
	expect(progress.complete() and progress.evaluation("pelvis",8).current == -1,"completion uses the same resolved ticks as objectives")
	var note: Dictionary=page("pelvis",8).note
	expect(note.at==2 and note.text=="Keep the leg rig docked and engaged.","PV-200 lock objective keeps only the leg rig warning; the control cue locates the handle")
	expect(page("pelvis",20).note==note,"mirrored cylinder receives the same lock note")
	# Guided receivers have an arrival before the actual mounting operation.
	var guide=machine(preload("res://scripts/core_guide.gd"),"core_guide")
	machine(preload("res://scripts/core_clamps.gd"),"core_clamps").pressed=true
	machine(preload("res://scripts/core_saddles.gd"),"core_saddles")
	front.set_front("upper",1.0)
	guide.spec={"capture":0.85,"travel":2.2};guide.travel=0.85
	crane.task="core";crane.station="receiver";crane.raised=false
	crane.POINT_IDS.assign(["core_front","core_aft"])
	crane.endpoints.a={"state":"attached","point":"core_front"};crane.endpoints.b={"state":"attached","point":"core_aft"}
	# The ridden crane drives the core into its dock (user, 2026-12-19): the seat
	# waits for the physical mounting, then the rider releases the magnets
	# (clamps clear, call, ride on, engage, upper gantry, carry, seat, release).
	expect(on_chest("Deliver and guide the core").current==6 and not on_chest("Deliver and guide the core").fits_complete,"captured core waits for the crane to drive it into its seat")
	crane.endpoints.a={"state":"stowed","point":""}
	game.model.assemblies.chest_base.slots.core="power_core";guide.travel=2.2
	expect(on_chest("Deliver and guide the core").current==7,"seated core waits for the rider to release the magnets")
	crane.endpoints.b={"state":"stowed","point":""}
	expect(on_chest("Deliver and guide the core").current == -1,"released seated core completes its delivery")
	front.set_front("upper",0.0)
	# A whole-robot state fixture exercises every authored chapter after all
	# shared machines have moved on. No stage journey or rendering is involved.
	for owner in game.model.assemblies:fill(str(owner),game.model.assemblies[owner].slots.keys())
	# Fitted, a knee axle still has to be driven home by the ram.
	const KneeRam = preload("res://scripts/knee_ram.gd")
	var ram=machine(KneeRam,"knee_ram")
	for leg in ["left_leg","right_leg"]:ram.rams[leg]={"driven":0.0,"out":false}
	for leg in ram.rams:
		var axle: int=_page_index(leg,"Insert the knee axle")
		expect(evaluate(leg,axle).ticked==[true,false],"a fitted "+leg+" knee axle still wants the ram, got "+str(evaluate(leg,axle).ticked))
		ram.rams[leg].driven=KneeRam.PROUD
		expect(evaluate(leg,axle).current==-1,"the "+leg+" knee axle driven home completes its page")
	for id in pins.locked:pins.locked[id]=true
	for id in latches.shut:latches.shut[id]=true
	# Every coil layer wound and every lead and cap lock shut.
	var winder=machine(preload("res://scripts/coil_winder.gd"),"coil_winder")
	for owner in game.model.assemblies:
		winder._read_definition(str(owner),game.runtime.definition(owner).get("slots",{}))
		for sid in game.model.assemblies[owner].slots:winder.supplied(str(owner),str(sid))
	for plug in winder.locked:game.model.assemblies[plug].parent="power_core"
	# Every nut and post wound home in its thread.
	var gauge=machine(preload("res://scripts/dock_gauge.gd"),"dock_gauge")
	gauge.index=gauge.order.size()
	var threads=machine(preload("res://scripts/thread_wind.gd"),"thread_wind")
	for owner in game.model.assemblies:
		for sid in game.model.assemblies[owner].slots:
			var slot: Dictionary=game.model.slot_definition(owner,sid)
			if not slot.has("wind"):continue
			threads.register_thread(owner,sid,slot)
			if slot.has("mounted_wind"):
				expect(game.model.assemblies.chest_base.slots[owner]==owner,"the clamp is seated before its second stroke")
				game.model.assemblies[owner].parent="chest_base"
	for key in threads.places:threads.home[key]=1.0
	var hands=machine(preload("res://scripts/core_controls.gd"),"core_controls")
	for owner in game.model.assemblies:
		for step in game.runtime.definition(owner).get("manual",[]):
			for objective in step.get("objectives",[]):
				if objective.get("machine","")=="core_controls":hands.made[owner+":"+objective.completed_by.turned]=true
	# The completed bench engine has passed the throttle check and indexed for lifting.
	var rings=machine(preload("res://scripts/ring_catch.gd"),"ring_catch")
	for owner in game.model.assemblies:
		if game.runtime.definition(owner).has("ring_catch"):rings.rings[owner]={"made":{"pull":true,"level":true}}
	var chambers=machine(preload("res://scripts/chamber_build.gd"),"chamber_build")
	for owner in game.model.assemblies:
		if game.runtime.definition(owner).has("chamber"):chambers.chambers[owner]={"made":{"turn":true,"drive":true,"tighten":true},"drawn":{},"spec":game.runtime.definition(owner).chamber}
	machine(preload("res://tests/kit/manual_frames.gd"),"chamber_frames").setup(game,["chamber","clear","rings","level"])
	machine(preload("res://tests/kit/manual_frames.gd"),"engine_head").setup_head(game,preload("res://scripts/engine_head.gd").LABELS.keys())
	var valve=machine(preload("res://scripts/chamber_valve.gd"),"chamber_valve")
	for owner in game.model.assemblies:
		if game.runtime.definition(owner).has("valve"):valve.valves[owner]={"made":{"open":true}}
	var plug=machine(preload("res://scripts/fuel_plug.gd"),"fuel_plug")
	for owner in game.model.assemblies:
		if game.runtime.definition(owner).has("plug"):plug.plugs[owner]={"made":plug.DONE}
	var nut=machine(preload("res://scripts/axle_nut.gd"),"axle_nut")
	for owner in game.model.assemblies:
		if game.runtime.definition(owner).has("axle"):nut.axles[owner]={"made":nut.DONE}
	for unit in ["1","2"]:
		for part in ["booster_chamber_","booster_pump_"]:
			game.model.assemblies[part+unit].parent="booster_engine_"+unit
	var frame=machine(preload("res://scripts/engine_frame.gd"),"engine_frame")
	for owner in game.model.assemblies:
		if game.runtime.definition(owner).has("engine"):
			frame.engines[owner]={"moves":game.runtime.definition(owner).engine.moves,"on":str(game.runtime.definition(owner).engine.get("on","")),"joined":true,"waits":{},"made":{},"home":{},"drawn":{},"clips":{}}
			for command in frame.engines[owner].moves:
				frame.engines[owner].made[command]=true
				for sid in frame.engines[owner].moves[command].pieces:frame.engines[owner].home[sid]=1.0;frame.engines[owner].drawn[sid]=1.0
				if frame.engines[owner].moves[command].how=="snap":
					for sid in frame.engines[owner].moves[command].pieces:
						frame.engines[owner].clips[sid]=frame.LoomClips.new(frame.engines[owner].moves[command].spots)
						frame.engines[owner].clips[sid].put(1.0)
	var pump=machine(preload("res://scripts/pump_drive.gd"),"pump_drive")
	for owner in game.model.assemblies:
		if game.runtime.definition(owner).has("pump"):pump.pumps[owner]={"made":{"spin":true,"lock":true,"invert":true,"last":true}}
	var head=machine(preload("res://scripts/head_hoist.gd"),"head_hoist")
	head.build_id="head_frame"
	for cmd in game.runtime.definition("head_frame").strokes:head.made[cmd]=true
	var seat=machine(preload("res://scripts/seat_work.gd"),"seat_work")
	for owner in game.model.assemblies:
		for command in game.runtime.definition(owner).get("hand_moves",{}):seat.done[command]=true
	var cockpit=machine(preload("res://scripts/cockpit_work.gd"),"cockpit_work")
	for owner in game.model.assemblies:
		for cmd in game.runtime.definition(owner).get("cockpit_actions",{}):cockpit.made[cmd]=true
	var pedal=machine(preload("res://scripts/pedal_bench.gd"),"pedal_bench")
	for command in pedal.LABELS:pedal.made[command]=true
	var bench=machine(preload("res://scripts/cockpit_bench.gd"),"cockpit_bench")
	var armour=machine(preload("res://scripts/armour_drive.gd"),"armour_drive")
	for recipe in ["cockpit","armour"]:
		var drive=bench if recipe=="cockpit" else armour
		for id in game.model.assemblies:
			if not game.runtime.definition(id).has(recipe):continue
			drive.recipes[id]=game.runtime.definition(id)[recipe]
			for command in drive.recipes[id].trials:drive.made[command]=true
	# What goes onto the chest is worked from the chest itself.
	armour.recipes.chest_base=game.runtime.definition("chest_base").facing
	for command in armour.recipes.chest_base.trials:armour.made[command]=true
	for id in game.model.definitions.assemblies.chest_base.slots:
		if game.model.assemblies.has(id):game.model.assemblies[id].parent="chest_base"
	var lift=machine(preload("res://scripts/chest_lift.gd"),"chest_lift")
	lift.data=preload("res://scripts/hangar_layout.gd").layout().workshop.chest_lift
	lift.height=float(lift.data.head[1])
	var intake=machine(preload("res://scripts/intake_drive.gd"),"intake_drive")
	for id in intake.IDS:
		intake.recipes[id]=game.runtime.definition(id).intake
		for command in intake.recipes[id].trials:intake.made[command]=true
	for side in ["","left_"]:
		for name in ["hub_drive","socket_fork"]:
			var machine_id: String = side+name
			var tool = machine(preload("res://scripts/hub_drive.gd") if name=="hub_drive" else preload("res://scripts/socket_fork.gd"),machine_id)
			tool.ID = side+tool.ID
			tool.LABELS = preload("res://scripts/finished_copy.gd").commands(game.model.definitions.assemblies[tool.ID],machine_id,tool.BASE_LABELS)
			tool.made = tool.LABELS.size()
	var hatch=machine(preload("res://scripts/hatch_drive.gd"),"hatch_drive")
	for id in [hatch.CATCH,hatch.OPENER,hatch.FRAME]:
		hatch.recipes[id]=game.runtime.definition(id).hatch
		for command in hatch.recipes[id].trials:hatch.made[command]=true
	expect(game.model.assemblies.socket_ball.location=="support:ball_cradle","ball returned after the trial")
	for id in ["socket_half_1","socket_half_2","left_socket_half_1","left_socket_half_2"]:
		expect(game.model.transfer_supported_assembly(id,id+"_rack",id+"_saddle").is_empty(),"the travelling rack holds "+id)
	var second=machine(preload("res://scripts/second_drive.gd"),"second_drive")
	for cmd in ["run","shelve"]:second.made[cmd]=true
	var eye=machine(preload("res://scripts/eye_drive.gd"),"eye_drive")
	for cmd in eye.LABELS:eye.made[cmd]=true
	var finder=machine(preload("res://scripts/range_drive.gd"),"range_drive")
	var finger=machine(preload("res://scripts/finger_drive.gd"),"finger_drive")
	for cmd in finder.LABELS:finder.made[cmd]=true
	for cmd in finger.LABELS:finger.made[cmd]=true
	var latch=machine(preload("res://scripts/mount_latch.gd"),"mount_latch")
	for owner in game.model.assemblies:
		if game.runtime.definition(owner).has("latch"):latch.mounts[owner]={"made":{"pull":true,"push":true,"test":true,"free":true,"shut":true}}
	var handle=machine(preload("res://scripts/band_handle.gd"),"band_handle")
	for owner in game.model.assemblies:
		if game.runtime.definition(owner).has("band"):handle.bands[owner]={"made":{"open":true,"shut":true}}
	var crank=machine(preload("res://scripts/engine_crank.gd"),"engine_crank")
	for owner in game.model.assemblies:
		if game.runtime.definition(owner).has("crank"):
			crank.engines[owner]={"made":{"open":true,"shut":true,"throttle":true,"let_go":true,"index":true} if owner=="leg_engine_1" else {}}
	game.model.assemblies.arm_cassette.location="support:cassette_station"
	for unit in ["1","2"]:game.model.assemblies["booster_chamber_"+unit].location="support:chamber_bed_over_"+unit
	var bed=machine(preload("res://scripts/engine_bed.gd"),"engine_bed")
	bed.pushed=0.0;bed.pressed=0.0
	game.model.assemblies.booster_engine_1.location="support:engine_cart"
	game.model.assemblies.booster_engine_2.location="support:engine_cart_2"
	game.model.assemblies.booster_bell_1.location="support:bell_bed_1"
	var cradle = machine(preload("res://scripts/bell_bed.gd"),"bell_bed")
	cradle.supply()
	machine(preload("res://scripts/bell_turnover.gd"),"bell_turnover")
	machine(preload("res://scripts/bell_table.gd"),"bell_table").flask.supply()
	game.model.assemblies.booster_bell_2.location="support:bell_bed_2"
	var left = machine(preload("res://scripts/bell_bed.gd"),"bell_bed_2")
	left.configure_second(cradle)
	left.supply()
	machine(preload("res://scripts/bell_turnover.gd"),"bell_turnover_2").configure_second(null)
	var second_table = machine(preload("res://scripts/bell_table.gd"),"bell_table_2")
	second_table.configure_second(null)
	second_table.flask.supply()
	game.model.assemblies.right_foot.parent="right_leg"
	game.model.assemblies.sole_pallet.location="support:pallet_rest"
	rail.active_assembly="right_leg";rail.engaged=false;rail.travel_z=rail.spec.home_z;rail.tilt_deg=0.0;rail.rise_m=0.0;rail.release=0.0;rail.index_x=rail.spec.lanes.parking
	foot.path=0.0
	crane.task="right_pauldron";crane.station="park";crane.raised=true
	guide.connected=true;guide.bolts.fill(true)
	var pack=machine(preload("res://scripts/backpack_hinge.gd"),"backpack_hinge")
	pack.angle=1.0;pack.struts.fill(1.0);pack.latches.fill(true);pack.covers.fill(true)
	for side in ["left","right"]:
		var shoulder=machine(preload("res://scripts/shoulder_support.gd"),side+"_shoulder")
		shoulder.brakes=true
	for id in game.leg_content.equipment.receivers:
		var receiver=machine(preload("res://scripts/staged_receiver.gd"),str(id))
		receiver.spec=game.leg_content.equipment.receivers[id]
		for operation in receiver.spec.get("operations",[]):receiver.released_operations[str(operation.id)]=true
	for fixture in braces.fixtures:fixture.locked=true
	# The hip rig as the built hip left it: stands upright and every
	# coupling made.
	var hip_rig=machine(preload("res://scripts/hip_rig.gd"),"hip_rig")
	hip_rig.spec=game.leg_content.equipment.hip_rig
	for id in hip_rig.stands:hip_rig.stands[id]=1.0
	for id in hip_rig.coupled:hip_rig.coupled[id]=true
	for index in 6:game.model.assemblies["cyl_"+str(index+1)].parent="pelvis"
	for child in ["socket_l","socket_r","keel","yaw"]:game.model.assemblies[child].parent="pelvis"
	game.model.assemblies.lean.parent="yaw"
	game.model.assemblies.chest_base.location="support:chest_lift_bed"
	# The floor hoist empty: what its hook held until its screws were in is let go.
	var hoist=machine(preload("res://scripts/floor_hoist.gd"),"floor_hoist")
	hoist._hold.places=hoist._slots().filter(func(place):return game.model.slot_definition(place[0],place[1]).has("hold"))
	progress=Progress.new(game)
	var unfinished: Array[String]=[]
	for chapter in progress.chapters():
		for step in chapter.steps:
			if progress.status(step.owner,step.page)!="done":unfinished.append(str(chapter.id)+" / "+str(step.title)+" "+str(progress.evaluation(step.owner,step.page).ticked))
	expect(unfinished.is_empty() and progress.complete(),"all chapters complete from retained physical state: "+str(unfinished))
	front.set_front("upper",1.0);progress.refresh()
	expect(progress.complete() and on_chest("Right pauldron: rear closure").current==-1,"the last pauldron page is complete with the upper leaves left open")
	front.set_front("upper",0.0);progress.refresh()
	crane.task="backpack";crane.station="receiver";crane.raised=false
	crane.endpoints.a.state="attached";crane.endpoints.b.state="attached"
	pack.angle=0.0;pack.latches.fill(false);pack.covers.fill(false);pack.locks.fill(true)
	expect(on_chest("Attach the backpack struts").current == -1,"connected services preserve strut work when closing reacquires the crane")
	pack.locks.fill(false)
	expect(on_chest("Attach the backpack struts").current == -1 and on_chest("Close and latch the backpack").current == 1,"the struts unlocked to close it, the connected services keep the strut page done and the closing page open")
	var service: String=game.model.assemblies.chest_base.slots["backpack/service_2"]
	game.model.assemblies.chest_base.slots["backpack/service_2"]=""
	expect(on_chest("Attach the backpack struts").current != -1,"with a service still to connect, unlocked struts reopen their page")
	game.model.assemblies.chest_base.slots["backpack/service_2"]=service
	pack.angle=1.0;pack.latches.fill(true);crane.endpoints.a.state="stowed";crane.endpoints.b.state="stowed"
	crane.station="receiver";crane.raised=true;front.set_front("upper",1.0)
	crane.task="backpack";pack.covers.fill(false)
	expect(on_chest("Close and latch the backpack").current==3,"latched backpack still requires its covers")
	pack.covers.fill(true)
	expect(on_chest("Close and latch the backpack").current == -1,"closed covers complete the latched backpack")
	crane.task="right_pauldron"
	pins.locked.left_hip_2=false;progress.refresh()
	expect(not progress.complete() and progress.status("pelvis",9)!="done" and not progress.evaluation("pelvis",9).ticked[2],"even a late robot state cannot hide an undone cylinder lock")
	# A page's crane trip and then its hand pieces: the trip done, the crane may go on to the next while the hands work here.
	var half:=_page_index("chest_base","First header half")
	for sid in page("chest_base",half).slots.slice(1):game.model.assemblies.chest_base.slots[sid]=""
	fill("chest_base",["CH-202__001"])
	crane.task="header_1";crane.station="receiver";crane.raised=true
	var here: Dictionary=evaluate("chest_base",half)
	crane.task="header_2";crane.station="park"
	var gone: Dictionary=evaluate("chest_base",half)
	expect(here.current==6 and gone.current==6 and gone.ticked.slice(0,6).all(func(tick):return tick),"the crane gone for the second half, the first half's page stays at its washers: %d, %d"%[here.current,gone.current])
	# The spine goes up under the hook: only flown off, or gone for another load, does it leave the page to the hands.
	var foot_page:=_page_index("chest_base","Spine foot")
	for sid in page("chest_base",foot_page).slots.slice(1):game.model.assemblies.chest_base.slots[sid]=""
	fill("chest_base",["CH-211__001"])
	crane.task="spine_foot";crane.station="receiver"
	expect(evaluate("chest_base",foot_page).current==6 and page("chest_base",foot_page).objectives[6].command=="ride_clear","the spine foot let go, the hook is still to be flown off")
	crane.task="header_2";crane.station="park"
	expect(evaluate("chest_base",foot_page).current==7,"gone for another load, it is off")
	var passed=checks.all(func(check):return check.passed)
	print("MANUAL_COMPLETION ","PASS " if passed else "FAIL ",checks.size()," checks")
	game.free();quit(0 if passed else 1)
