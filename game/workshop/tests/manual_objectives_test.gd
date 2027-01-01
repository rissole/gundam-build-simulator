extends "res://tests/kit/harness.gd"
## Objective text, crane-sequence ticking and manual load checks.
class Crane extends "res://scripts/service_crane.gd":
	func _refresh() -> void:pass
const Objectives = preload("res://scripts/manual_objectives.gd")
func _initialize() -> void:call_deferred("run")

func same_ticks(state: Dictionary, want: Array) -> bool:
	var got: Array = state.ticked
	if got.size() != want.size():return false
	for i in want.size():
		if bool(got[i]) != bool(want[i]):return false
	return true

func part_kind(parts: Dictionary, family: String) -> String:
	for kind in parts:
		if str(parts[kind].get("family","")) == family:return str(kind)
	return ""

func manual_of(page: Dictionary) -> Dictionary:
	return {"parts":{},"assemblies":{"leg":{"slots":{"a":{"requires":[]},"b":{"requires":["a"]}},"manual":[page]}}}

func page_named(manual: Array, title: String) -> Dictionary:
	for step in manual:
		if str(step.title) == title:return step
	return {}

func joined(lines: Array) -> String:
	var text := ""
	for line in lines:text += str(line)+" | "
	return text

func run() -> void:
	var presentation = {"objectives":[
		{"op":"operate","machine":"leg_rail","command":"table:hip"},
		{"op":"seat","slot":"left_leg","via":{"machine":"leg_rail","command":"rise"}},
		{"op":"fit","slots":["bolt"]},
		{"op":"operate","machine":"captive_controls","command":"lock"}]}
	var original = presentation.duplicate(true)
	expect(Objectives.display_indices(presentation,{})==[0,1,2,3],"first use displays all typed objectives")
	expect(Objectives.display_indices(presentation,{"repeat":true,"machines":["leg_rail"]})==[2,3],"repeat hides only procedure machine objectives, including seating")
	expect(presentation==original,"procedure presentation leaves physical evidence and supplies intact")
	var game = preload("res://tests/kit/model_workshop.gd").new();root.add_child(game)
	expect(game.setup().is_empty(),"authored stock configures")
	var fixture_table = preload("res://scripts/bell_table.gd").new()
	game.add_child(fixture_table)
	fixture_table.equipment_id = "bell_table"
	game.equipment.register(fixture_table)
	var test_page := {"objectives":[{"op":"fit","slots":["BP-271__001"]},
		{"op":"operate","machine":"bell_table","command":"lock_outer",
		"prioritize_when":{"machine":"bell_table","state":{"stud":true}}}]}
	var machine_states := {"bell_table":{"lock_outer":false,"stud":true}}
	var check := func():return Objectives.evaluate(game,"booster_bell_1",test_page,machine_states)
	expect(check.call().current==1,"The occupied grip comes before another fetch")
	machine_states.bell_table.stud = false
	expect(check.call().current==0,"Release returns to the first unfinished row")
	machine_states.bell_table.merge({"lock_outer":true,"stud":true},true)
	expect(check.call().current==0 and check.call().ticked[1],"Never cue a completed control")
	machine_states.bell_table.lock_outer = false
	test_page.objectives[1].erase("prioritize_when")
	expect(check.call().current==0,"Unrelated rows keep their original order")
	var front = preload("res://tests/kit/manual_fronts.gd").new();game.add_child(front);front.equipment_id="workshop_access";game.equipment.register(front)
	var crane = Crane.new();game.add_child(crane);crane.game = game
	crane.equipment_id = "service_crane";game.equipment.register(crane)
	crane.tasks = preload("res://scripts/hangar_layout.gd").layout().crane.tasks
	crane.task = "shin";crane.uid = "LG-100__001";crane.config = {"spec":crane.tasks.shin}
	crane.END_IDS = ["a","b"]
	crane.endpoints = {"a":{"state":"stowed","point":""},"b":{"state":"stowed","point":""}}
	crane.station = "park";crane.raised = true;crane.motion = "";crane.moving = false
	expect(crane.command_label("down") == "Lower crane","down label")
	expect(crane.command_label("up") == "Raise crane","up label")
	expect(crane.command_label("pickup","shin") == "Move to Left shin rig","pickup label")
	expect(crane.command_label("go:receiver","shin") == "Move to Limb Bay","receiver label")
	expect(crane.command_label("connect") == "Attach magnetic connectors","connect label")
	var page = {"goal":"g","slots":["shin"],"objectives":[
		{"op":"operate","machine":"service_crane","command":"pickup","task":"shin"},
		{"op":"operate","machine":"service_crane","command":"down"},
		{"op":"connect","machine":"service_crane"},
		{"op":"operate","machine":"service_crane","command":"up"},
		{"op":"operate","machine":"service_crane","command":"go:receiver","task":"shin"},
		{"op":"seat","slot":"shin","via":{"machine":"service_crane","command":"down"}}]}
	var parked = Objectives.evaluate(game,"left_leg",page)
	expect(same_ticks(parked,[false,false,false,false,false,false]) and parked.current == 0,"parked crane ticks nothing, got "+str(parked.ticked)+" current "+str(parked.current))
	crane.station = "source"
	var at_source = Objectives.evaluate(game,"left_leg",page)
	expect(same_ticks(at_source,[true,false,false,false,false,false]),"raised at source ticks pickup, got "+str(at_source.ticked))
	crane.motion = "down";crane.moving = true
	var lowering = Objectives.evaluate(game,"left_leg",page)
	expect(same_ticks(lowering,[true,false,false,false,false,false]),"lowering does not flicker the checklist, got "+str(lowering.ticked))
	crane.raised = false;crane.motion = "";crane.moving = false
	var lowered = Objectives.evaluate(game,"left_leg",page)
	expect(same_ticks(lowered,[true,true,false,false,false,false]),"lowered at source ticks pickup and down, got "+str(lowered.ticked))
	crane.endpoints.a.state = "attached"
	var one = Objectives.evaluate(game,"left_leg",page)
	expect(one.counts[2] == "1/2" and not one.ticked[2],"one connector is 1/2 and connect stays open, got "+str(one.counts)+" "+str(one.ticked))
	crane.endpoints.b.state = "attached"
	var both = Objectives.evaluate(game,"left_leg",page)
	expect(both.ticked[2],"both connectors tick connect, got "+str(both.ticked))
	crane.raised = true
	var lifted = Objectives.evaluate(game,"left_leg",page)
	expect(same_ticks(lifted,[true,true,true,true,false,false]),"raised with the load ticks four, got "+str(lifted.ticked))
	crane.station = "receiver"
	var delivered = Objectives.evaluate(game,"left_leg",page)
	expect(same_ticks(delivered,[true,true,true,true,true,false]),"delivery ticks five, got "+str(delivered.ticked))
	crane.raised = false
	var seated = Objectives.evaluate(game,"left_leg",page)
	expect(not seated.ticked[5],"lowered crane alone does not install the shin")
	game.model.assemblies.left_leg.slots.shin = "LG-100__001"
	seated = Objectives.evaluate(game,"left_leg",page)
	expect(same_ticks(seated,[true,true,true,true,true,true]) and seated.machine_complete,"lowered at delivery completes the machine sequence, got "+str(seated.ticked)+" complete "+str(seated.machine_complete))
	crane.raised = true
	game.model.assemblies.left_leg.slots.shin = ""
	var lifted_off = Objectives.evaluate(game,"left_leg",page)
	expect(same_ticks(lifted_off,[true,true,true,true,true,false]),"lifting off the seat steps the checklist back, got "+str(lifted_off.ticked))
	var texts: Array[String] = []
	for objective in page.objectives:texts.append(Objectives.text(game,"left_leg",objective))
	expect(texts == ["Crane teleporter: Move to Left shin rig","Crane teleporter: Lower crane","Crane: Attach magnetic connectors","Crane teleporter: Raise crane","Crane teleporter: Move to Limb Bay","Crane teleporter: Lower crane to seat the left structural shin"],"shin objective text, got "+str(texts))
	expect(Objectives.text(game,"foot",{"op":"seat","slot":"pitch"}) == "Seat the prepared FA-500-P","pitch seat names the prepared actuator, got "+Objectives.text(game,"foot",{"op":"seat","slot":"pitch"}))
	var parts: Dictionary = game.model.definitions.parts
	var washer := part_kind(parts,"W-12")
	var screw := part_kind(parts,"H-12040")
	expect(not washer.is_empty() and not screw.is_empty(),"part families W-12 and H-12040 exist")
	var pairs: Array = []
	for _i in 4:pairs.append(washer)
	for _i in 4:pairs.append(screw)
	var fastened := Objectives.fit_text(parts,pairs)
	expect(fastened == "Fasten 4 × W-12 + H-12040","equal pairs fasten by family, got "+fastened)
	var single := Objectives.fit_text(parts,[washer])
	expect(single == "Fit "+str(parts[washer].title),"single fit uses the part title, got "+single)
	var located := Objectives.fit_text(parts,[washer],"upper holes")
	expect(located == "Fit "+str(parts[washer].title)+" · upper holes","where suffix, got "+located)
	var pin := part_kind(parts,"FA-221-A")
	var keeper := part_kind(parts,"FA-222-A")
	var screw30 := part_kind(parts,"H-12030")
	expect(not pin.is_empty() and not keeper.is_empty() and not screw30.is_empty(),"part families FA-221-A, FA-222-A and H-12030 exist")
	var mixed := Objectives.fit_text(parts,[pin,keeper,washer,screw30],"base end")
	expect(mixed == "Fit FA-221-A, FA-222-A, W-12, H-12030 · base end","count 1 omits the multiplier, got "+mixed)
	var repeated := Objectives.fit_text(parts,[washer,washer,screw])
	expect(repeated == "Fit 2 × W-12, H-12040","counts above 1 keep the multiplier, got "+repeated)
	var content = JSON.parse_string(FileAccess.get_file_as_string("res://assets/robot-content.json"))
	var lock_ids: Array = content.equipment.captive_controls.keys()
	var layout = JSON.parse_string(FileAccess.get_file_as_string("res://assets/workshop-layout.json"))
	var supports_script = preload("res://scripts/module_supports.gd")
	var rig_commands: Array = supports_script.MANUAL_COMMANDS.duplicate()
	rig_commands.append_array(supports_script.template_commands(layout.workshop.bulky_fixture.templates.keys()))
	var commands = {"service_crane":preload("res://scripts/service_crane.gd").MANUAL_COMMANDS,"foot_carrier":preload("res://scripts/foot_carrier.gd").MANUAL_COMMANDS,"module_supports":rig_commands,"leg_rail":preload("res://scripts/indexed_leg_rail.gd").MANUAL_COMMANDS,"captive_controls":preload("res://scripts/captive_controls.gd").lock_commands(lock_ids),"core_guide":preload("res://scripts/core_guide.gd").MANUAL_COMMANDS,"backpack_hinge":preload("res://scripts/backpack_hinge.gd").MANUAL_COMMANDS}
	commands["workshop_access"] = preload("res://tests/kit/manual_fronts.gd").MANUAL_COMMANDS
	commands["dock_gauge"] = preload("res://scripts/dock_gauge.gd").commands()
	commands["thread_wind"] = preload("res://scripts/thread_wind.gd").MANUAL_COMMANDS
	commands["hip_rig"] = preload("res://scripts/hip_rig.gd").command_ids(JSON.parse_string(FileAccess.get_file_as_string("res://assets/hip-workshop.json")).equipment)
	commands["orientation"] = preload("res://scripts/orientation_room.gd").MANUAL_COMMANDS
	commands["foot_jig"] = preload("res://scripts/foot_jig.gd").MANUAL_COMMANDS
	commands["joint_restraints"] = preload("res://scripts/passive_joint_restraints.gd").command_ids(layout.restraints)
	commands["shin_latches"] = preload("res://scripts/shin_latches.gd").MANUAL_COMMANDS
	commands["core_controls"] = preload("res://scripts/core_controls.gd").LABELS.keys()
	commands["chamber_build"] = preload("res://scripts/chamber_build.gd").LABELS.keys()
	commands["chamber_valve"] = preload("res://scripts/chamber_valve.gd").LABELS.keys()
	commands["chamber_frames"] = preload("res://scripts/chamber_frames.gd").LABELS.keys()
	commands["engine_head"] = preload("res://scripts/engine_head.gd").LABELS.keys()
	commands["axle_nut"] = preload("res://scripts/axle_nut.gd").LABELS.keys()
	commands["fuel_plug"] = preload("res://scripts/fuel_plug.gd").LABELS.keys()
	commands["engine_frame"] = preload("res://scripts/engine_frame.gd").LABELS.keys()
	commands["bell_bed"] = ["rise","pin","lock","lap"]
	commands["bell_turnover"] = ["grip","roll","slew","rake","clear"]
	commands["bell_table"] = ["home","fill","lock_outer","lock_inner"]
	commands["bell_bed_2"] = ["lock","lap"]
	commands["bell_turnover_2"] = commands.bell_turnover
	commands["bell_table_2"] = commands.bell_table+["swap"]
	commands["engine_bed"] = preload("res://scripts/engine_bed.gd").LABELS.keys()
	commands["ring_catch"] = preload("res://scripts/ring_catch.gd").LABELS.keys()
	commands["pump_drive"] = preload("res://scripts/pump_drive.gd").LABELS.keys()
	commands["mount_latch"] = preload("res://scripts/mount_latch.gd").LABELS.keys()
	commands["head_hoist"] = JSON.parse_string(FileAccess.get_file_as_string("res://assets/head/eye-build.json")).assemblies.head_frame.strokes.keys()
	commands["cockpit_bench"] = []
	for id in game.model.assemblies:commands["cockpit_bench"].append_array(game.runtime.definition(id).get("cockpit",{}).get("trials",{}).keys())
	commands["intake_drive"] = []
	for owner in game.model.assemblies:commands["intake_drive"].append_array(game.runtime.definition(owner).get("intake",{}).get("trials",{}).keys())
	commands["hub_drive"] = preload("res://scripts/hub_drive.gd").BASE_LABELS.keys()
	commands["left_hub_drive"] = preload("res://scripts/finished_copy.gd").commands(game.runtime.definition("left_chest_hub_motor"),"left_hub_drive",preload("res://scripts/hub_drive.gd").BASE_LABELS).keys()
	commands["socket_fork"] = preload("res://scripts/socket_fork.gd").BASE_LABELS.keys()
	commands["left_socket_fork"] = preload("res://scripts/finished_copy.gd").commands(game.runtime.definition("left_chest_turn"),"left_socket_fork",preload("res://scripts/socket_fork.gd").BASE_LABELS).keys()
	for recipe in ["armour","hatch"]:
		commands[recipe+"_drive"] = []
		for owner in game.model.assemblies:commands[recipe+"_drive"].append_array(game.runtime.definition(owner).get(recipe,{}).get("trials",{}).keys())
	commands["armour_drive"].append_array(game.runtime.definition("chest_base").facing.trials.keys())
	commands["seat_work"] = []
	for owner in game.model.assemblies:commands["seat_work"].append_array(game.runtime.definition(owner).get("hand_moves",{}).keys())
	commands["cockpit_work"] = []
	for owner in game.model.assemblies:commands["cockpit_work"].append_array(game.runtime.definition(owner).get("cockpit_actions",{}).keys())
	commands["pedal_bench"] = preload("res://scripts/pedal_bench.gd").LABELS.keys()
	commands["second_drive"] = ["run","shelve"]
	commands["eye_drive"] = preload("res://scripts/eye_drive.gd").LABELS.keys()
	commands["range_drive"] = preload("res://scripts/range_drive.gd").LABELS.keys()
	commands["finger_drive"] = preload("res://scripts/finger_drive.gd").LABELS.keys()
	commands["band_handle"] = preload("res://scripts/band_handle.gd").LABELS.keys()
	commands["engine_crank"] = preload("res://scripts/engine_crank.gd").LABELS.keys()
	commands["knee_ram"] = preload("res://scripts/knee_ram.gd").command_ids()
	# The workshop combines the leg and engine fittings before registering their controls.
	var couplings: Dictionary = game.leg_content.equipment.line_couplings
	commands["line_couplings"] = couplings.values().map(func(spec):return spec.group)
	var shoulder_commands = preload("res://scripts/shoulder_support.gd").MANUAL_COMMANDS
	commands["left_shoulder"] = shoulder_commands
	commands["right_shoulder"] = shoulder_commands
	for receiver_id in content.equipment.receivers:
		var receiver_spec: Dictionary = content.equipment.receivers[receiver_id]
		var receiver_commands: Array = []
		var captive = receiver_spec.get("captive_slots", [])
		if captive is Array and not captive.is_empty():receiver_commands.append("fasten")
		for operation in receiver_spec.get("operations", []):
			receiver_commands.append("release:"+str(operation.id))
		if not receiver_commands.is_empty():commands[receiver_id] = receiver_commands
	# Any other machine names its commands in its script (equipment_factory.gd has them all).
	for row in preload("res://scripts/equipment_factory.gd").new(null)._rows:
		var named: Variant = row.script.get_script_constant_map().get("MANUAL_COMMANDS")
		if named is Array and not commands.has(row.id):commands[row.id] = named
	var good = {"title":"Bolt the flange","goal":"Fasten the flange","view":"components","slots":["a","b"],"objectives":[{"op":"fit","slots":["a"]},{"op":"fit","slots":["b"]}]}
	var good_errors = Objectives.errors(manual_of(good),commands)
	expect(good_errors.is_empty(),"valid page has no objective errors: "+joined(good_errors))
	for gate in [{"tighten":true},{"landed":"yes"},{"closed":true,"landed":true}]:
		var bad_gate: Array[String]=[]
		Objectives._check_proof({"machine":"cup_tools","state":gate},{},commands,"",bad_gate)
		expect("invalid cup gate" in bad_gate,"reject invalid cup gate "+str(gate))
	var duplicate = {"title":"Twice","goal":"g","view":"components","slots":["a"],"objectives":[{"op":"fit","slots":["a","a"]}]}
	expect(not Objectives.errors(manual_of(duplicate),commands).is_empty(),"duplicate slot is rejected")
	var mismatch = {"title":"Miss","goal":"g","view":"components","slots":["a","b"],"objectives":[{"op":"fit","slots":["a"]}]}
	expect(not Objectives.errors(manual_of(mismatch),commands).is_empty(),"slot mismatch is rejected")
	# A definition two builds share is proved on the build itself; one of them by name would never tick.
	for case in [["@self",["one","two"],true],["leg",["one","two"],false],["one",["one","two"],false],["leg",["leg"],true]]:
		var moved := manual_of({"title":"Turn","goal":"g","view":"components","slots":[],"objectives":[{"op":"operate","machine":"engine_crank","command":"index","completed_by":{"machine":"engine_crank","owner":case[0],"turned":"index"}}]})
		moved.builds = {}
		for id in case[1]:moved.builds[id] = "leg"
		var said: Array = Objectives.errors(moved,commands).filter(func(line):return line.contains("bench motion"))
		expect(said.is_empty() == case[2],"a proof on %s, built as %s: %s"%[case[0],case[1],joined(said)])
	var unknown = {"title":"Move","goal":"g","view":"components","slots":[],"objectives":[{"op":"operate","machine":"service_crane","command":"fly"}]}
	expect(not Objectives.errors(manual_of(unknown),commands).is_empty(),"unknown command is rejected")
	var unknown_end = {"title":"Connect","goal":"g","view":"components","slots":[],"objectives":[{"op":"operate","machine":"line_couplings","command":"missing_end"}]}
	expect(joined(Objectives.errors(manual_of(unknown_end),commands)).contains("unknown command missing_end on line_couplings"),"an unknown coupling is rejected")
	var untasked = {"title":"Deliver","goal":"g","view":"components","slots":[],"objectives":[{"op":"operate","machine":"service_crane","command":"go:receiver"}]}
	var untasked_errors = Objectives.errors(manual_of(untasked),commands)
	expect(not untasked_errors.is_empty() and joined(untasked_errors).contains("go:receiver needs a task"),"go:receiver without a task is rejected: "+joined(untasked_errors))
	var foreign_guard = {"title":"Park","goal":"g","view":"components","slots":[],"machine_scope":{"service_crane":{"task":"chest_store"}},"objectives":[{"op":"detach","machine":"service_crane","requires_state":{"machine":"service_crane","task":"core","phase":"arrived"}}]}
	var foreign_errors = Objectives.errors(manual_of(foreign_guard),commands)
	expect(joined(foreign_errors).contains("outside the page's crane scope"),"a crane guard on another trip is rejected: "+joined(foreign_errors))
	var goalless = {"title":"Bolt","view":"components","slots":["a"],"objectives":[{"op":"fit","slots":["a"]}]}
	expect(not Objectives.errors(manual_of(goalless),commands).is_empty(),"missing goal is rejected")
	var prepared = {"title":"Done","goal":"g","view":"prepared","slots":["a"],"objectives":[{"op":"fit","slots":["a"]}]}
	expect(not Objectives.errors(manual_of(prepared),commands).is_empty(),"objectives on a prepared page are rejected")
	var reversed = {"title":"Order","goal":"g","view":"components","slots":["a","b"],"objectives":[{"op":"fit","slots":["b"]},{"op":"fit","slots":["a"]}]}
	var order_errors = Objectives.errors(manual_of(reversed),commands)
	expect(not order_errors.is_empty() and joined(order_errors).contains("before its prerequisite"),"dependant before its prerequisite is rejected: "+joined(order_errors))
	var workshop: Dictionary = preload("res://scripts/workshop_content.gd").load_workshop().data
	workshop.builds = {}
	for id in game.model.assemblies:workshop.builds[id] = str(game.model.assemblies[id].definition)
	var authored = Objectives.errors(workshop,commands)
	expect(authored.is_empty(),"authored manuals have no objective errors: "+joined(authored))
	var definitions: Dictionary = game.model.definitions.assemblies
	var left_definition := str(game.model.assemblies["left_leg"].definition)
	for def_id in ["pitch_actuator","right_pitch_actuator","foot","right_foot","heel_pad","right_heel_pad",left_definition,"right_leg"]:
		var found := false
		for step in definitions[def_id].manual:
			if step.has("objectives"):found = true
		expect(found,def_id+" has an objective page")
	for def_id in ["pitch_actuator","foot","ring","forefoot","roll_actuator","forefoot_actuator","junction_box","ankle_adapter"]:
		for step in definitions[def_id].manual:
			var view := str(step.get("view",""))
			if view != "components" and view != "prepare":continue
			expect(step.has("objectives"),def_id+" page "+str(step.title)+" has objectives")
	var shin_page := page_named(definitions[left_definition].manual,"Deliver the structural shin")
	var shin_text: Array[String] = []
	for objective in shin_page.objectives:shin_text.append(Objectives.text(game,"left_leg",objective))
	# Every crane trip is ridden (user, 2026-12-19): teleport, ride on, engage, carry
	# into position, land (engage and carry: user, 2026-12-22). A leg member
	# hangs on the crane until its joint is fastened and braced, so its release
	# ends the bracing page (review 2026-12-23) and the delivery page is done at
	# the seat.
	expect(shin_text == ["Crane teleporter: Teleport to crane","Crane: Ride the hook onto the structural shin","Crane: Engage the magnets","Crane: Carry the load into position","Crane: Hold C to seat the left structural shin"],"shin delivery text, got "+str(shin_text))
	expect(shin_page.objectives.all(func(o):return str(o.get("completed_by",{}).get("phase","delivered"))=="delivered"),"the shin delivery page completes once the shin is delivered")
	var right_shin := page_named(definitions.right_leg.manual,"Deliver the structural shin")
	expect(str(right_shin.objectives[0].task) == "right_shin","right shin pickup task, got "+str(right_shin.objectives[0].task))
	var cartridge := page_named(definitions.pitch_actuator.manual,"Drive cartridge")
	var cartridge_text := Objectives.text(game,"pitch",cartridge.objectives[1])
	expect(cartridge_text == "Fasten 4 × W-12 + H-12040 · upper holes","drive cartridge fasteners, got "+cartridge_text)
	var ankle := page_named(definitions[left_definition].manual,"Secure the ankle flange")
	# The crane holds the shin through the bolts and both braces; its magnets
	# are released last, on this page.
	var ankle_last: Dictionary=ankle.objectives.back()
	expect(ankle_last.get("command","")=="ride_release" and ankle.objectives.filter(func(o):return o.get("machine","")=="service_crane").size()==1,"the ankle flange page ends with the magnets' release, got "+str(ankle.objectives.map(func(o):return o.get("command",o.get("op","")))))
	crane.task = "pelvis";crane.uid = "pelvis";crane.config = {"spec":crane.tasks.pelvis}
	crane.station = "park";crane.raised = true;crane.motion = "";crane.moving = false
	crane.endpoints.a.state = "stowed";crane.endpoints.b.state = "stowed"
	# The hip's rig trips (sockets, bearing, yoke, cradle) are delivered first:
	# their loads have left their sources.
	var hip_trips: Array = ["socket_l","socket_r","hip_bearing","hip_yaw","hip_lean"]
	var hip_sources: Dictionary = {}
	for trip in hip_trips:
		hip_sources[trip] = crane._record(game.model,crane.tasks[trip].load_uid).location
		place_load(game.model,crane.tasks[trip].load_uid,"held")
	# The hip and the foot's ankle cradle share the first group; with the frame unbuilt the hip is offered.
	expect(crane.next_route() == "pelvis" and crane.command_label("pickup") == "Move to Heavy Module Bay","pelvis pickup label, got "+crane.command_label("pickup")+" route "+crane.next_route())
	for trip in hip_trips:place_load(game.model,crane.tasks[trip].load_uid,hip_sources[trip])
	crane.station = "source";crane.raised = true
	crane.endpoints.a.state = "attached";crane.endpoints.b.state = "attached"
	expect(crane.command_label("go:receiver") == "Move to Final Assembly Bay" and crane.command_label("go:source") == "Move to Heavy Module Bay","crane places, got "+crane.command_label("go:receiver")+" / "+crane.command_label("go:source"))
	var pelvis_page := page_named(definitions.pelvis.manual,"Deliver the hip assembly")
	var supports = preload("res://scripts/module_supports.gd").new();game.add_child(supports);supports.equipment_id = "module_supports";game.equipment.register(supports)
	var fly := page_named(definitions.pelvis.manual,"Fly the chest to the waist")
	var fly_call := Objectives.text(game,"pelvis",fly.objectives[0])
	expect(fly_call == "Crane teleporter: Teleport to crane","chest pickup objective, got "+fly_call)
	var guided := page_named(definitions.chest_base.manual,"Deliver and guide the core")
	# The rider drives the core into its dock with held C; nobody unhooks by hand.
	var drive_in := ""
	for objective in guided.objectives:
		if str(objective.get("op","")) == "seat":drive_in = Objectives.text(game,"chest_base",objective)
	expect(drive_in.begins_with("Crane: Hold C to seat") and not guided.objectives.any(func(o):return str(o.get("op","")) == "detach" or str(o.get("machine","")) == "core_guide"),"core is driven in by the crane, got "+drive_in)
	var guide = preload("res://scripts/core_guide.gd").new();game.add_child(guide);guide.equipment_id = "core_guide";game.equipment.register(guide)
	guide.spec = {"capture":0.85,"travel":2.2}
	var bolts: Array[bool] = [false,false,false,false]
	guide.bolts = bolts
	var bolt_page := {"objectives":[{"op":"operate","machine":"core_guide","command":"secure_bolts"}]}
	var bolt_text := Objectives.text(game,"chest_base",bolt_page.objectives[0])
	var bolt_state := Objectives.evaluate(game,"chest_base",bolt_page)
	expect(bolt_text == "Core: Fasten the four bolts" and bolt_state.counts[0] == "0/4","core bolts, got "+bolt_text+" "+str(bolt_state.counts))
	var closed := page_named(definitions.chest_base.manual,"Close and latch the backpack")
	# The hinge drives itself once the ridden pack is landed (user, 2026-12-19).
	expect(closed.objectives.size() == 4 and str(closed.objectives[1].get("command","")) == "close" and not closed.objectives.any(func(o):return str(o.get("machine","")) == "service_crane"),"backpack closes on its own hinge drive, got "+str(closed.objectives.size()))
	var struts := page_named(definitions.chest_base.manual,"Attach the backpack struts")
	expect(str(struts.objectives.back().get("command","")) == "lock_struts" and struts.objectives.size() == 3,"struts page leaves the crane lowered at the backpack; its connectors release themselves")
	# The waist locks went in on the rig (frame-up hip): the delivery starts at the console.
	var pelvis_call := Objectives.text(game,"pelvis",pelvis_page.objectives[0])
	var pelvis_pickup := Objectives.text(game,"pelvis",pelvis_page.objectives[1])
	var pelvis_engage := Objectives.text(game,"pelvis",pelvis_page.objectives[2])
	var pelvis_carry := Objectives.text(game,"pelvis",pelvis_page.objectives[4])
	var pelvis_receiver := Objectives.text(game,"pelvis",pelvis_page.objectives[5])
	var pelvis_release := Objectives.text(game,"pelvis",pelvis_page.objectives[6])
	var pelvis_jaws := Objectives.text(game,"pelvis",pelvis_page.objectives[7])
	expect(pelvis_call == "Crane teleporter: Teleport to crane","first ridden objective teleports to the crane at the console, got "+pelvis_call)
	expect(pelvis_page.objectives.size() == 8 and not pelvis_page.objectives.any(func(o):return o.get("command","") == "insert_pins"),"the hip delivery carries no lock-pin objective, got "+str(pelvis_page.objectives.size()))
	expect(pelvis_pickup == "Crane: Ride the hook onto the hip assembly","ridden pelvis pickup objective, got "+pelvis_pickup)
	expect(pelvis_engage == "Crane: Engage the magnets","ridden pelvis engage objective, got "+pelvis_engage)
	expect(pelvis_carry == "Crane: Carry the load into position","ridden pelvis carry objective, got "+pelvis_carry)
	expect(pelvis_receiver == "Crane: Hold C to land it","ridden pelvis landing objective, got "+pelvis_receiver)
	expect(pelvis_release == "Crane: Release the magnets","ridden pelvis release objective, got "+pelvis_release)
	expect(pelvis_jaws == "Gantry: Close the hold-down hooks" and pelvis_jaws == "Gantry: "+supports.command_label("close_jaws"),"pelvis jaw objective, got "+pelvis_jaws)
	# The left foot is built on the foot rig; its only crane trip is the ankle cradle.
	expect(page_named(definitions[left_definition].manual,"Deliver the foot").is_empty(),"the left leg no longer cranes in a prepared foot")
	var cradle := page_named(definitions.foot.manual,"Crane in the ankle cradle")
	expect(str(cradle.objectives[0].task) == "foot_cradle","the cradle page rides the cradle trip, got "+str(cradle.objectives[0].get("task","")))
	var right_deliver: Dictionary = definitions.right_leg.manual[1]
	expect(str(right_deliver.objectives[0].task) == "right_foot","right foot pickup task, got "+str(right_deliver.objectives[0].get("task","")))
	var dock := page_named(definitions[left_definition].manual,"Dock the prepared foot")
	var rig = preload("res://scripts/foot_carrier.gd").new();game.add_child(rig);rig.equipment_id = "foot_carrier";rig.game = game;game.equipment.register(rig)
	rig.park = 0.0
	# The foot rig's controls dock the foot, one mechanism a row: lift to TRAVEL,
	# drive to the leg rig, turn to seat.
	expect(same_ticks(Objectives.evaluate(game,"left_leg",dock),[false,false,false]),"the foot rig at HANDOVER ticks nothing")
	rig.path = 1.0
	expect(same_ticks(Objectives.evaluate(game,"left_leg",dock),[true,false,false]),"lifted to TRAVEL ticks the lift")
	rig.path = 1.5
	expect(same_ticks(Objectives.evaluate(game,"left_leg",dock),[true,false,false]),"driving part way keeps the lift only")
	rig.path = 2.0
	expect(same_ticks(Objectives.evaluate(game,"left_leg",dock),[true,true,false]),"at the leg rig ticks the drive")
	rig.path = 3.0
	var at_seat = Objectives.evaluate(game,"left_leg",dock)
	expect(not at_seat.ticked[2],"the turned cradle alone does not mount the foot")
	game.model.assemblies.left_leg.slots.foot = "foot"
	at_seat = Objectives.evaluate(game,"left_leg",dock)
	expect(same_ticks(at_seat,[true,true,true]) and at_seat.machine_complete,"turned with the foot seated completes docking, got "+str(at_seat.ticked)+" complete "+str(at_seat.machine_complete))
	var dock_text: Array[String] = []
	for objective in dock.objectives:dock_text.append(Objectives.text(game,"left_leg",objective))
	expect(dock_text == ["Foot rig: raise it","Foot rig: drive it to the leg rig","Foot rig: tip it to seat the prepared foot"],"dock text, got "+str(dock_text))
	var pins = preload("res://scripts/captive_controls.gd").new();game.add_child(pins);pins.equipment_id="captive_controls";game.equipment.register(pins)
	pins.specs=content.equipment.captive_controls
	for id in pins.specs:pins.locked[id]=false
	var rail = preload("res://scripts/indexed_leg_rail.gd").new();game.add_child(rail);rail.game=game;rail.equipment_id="leg_rail";game.equipment.register(rail)
	rail.spec=layout.workshop.rail
	# The leg at the build station after the turnover: heads gripping
	# (headstock on the ball, tailstock ENGAGED on the pallet), galleries LOW.
	rail.lane="left";rail.active_assembly="left_leg";rail.engaged=true;rail.release=0.0;rail.index_x=rail.spec.station_x;rail.travel_z=rail.spec.home_z;rail.tilt_deg=0.0;rail.rise_m=0.0
	rail.headstock=1.0;rail.tail_latched=true;rail.tail_carriage=0.0;rail.tail_quill=float(rail.spec.tailstock.quill.engaged)
	crane.task="spar"
	for owner in ["left_leg","right_leg","pelvis","chest_base","arm_cassette"]:
		var parking_pages=0
		for parking_page in definitions[owner].manual:
			var prose: String=parking_page.get("body","")+parking_page.get("note",{}).get("text","")
			if not prose.contains("(PARK)"):continue
			parking_pages+=1
			expect(prose.contains("far left (PARK)") and not prose.contains("far right (PARK)"),owner+" parking guidance preserves the physical gate direction across mirrored manuals")
		# The hip manual hands parking to the leg manual's own pages.
		if owner!="pelvis":expect(parking_pages>0,owner+" has authored parking guidance")
	# Leg S03 / foot T05: the tailstock takes the pallet, then the foot rig
	# withdraws and goes home.
	var handoff := page_named(definitions[left_definition].manual,"Clamp the foot")
	var handoff_text: Array[String] = []
	for objective in handoff.objectives:handoff_text.append(Objectives.text(game,"left_leg",objective))
	# The foot rig's controls back it off, lower it under the clamp and
	# send it home, one mechanism a row.
	expect(handoff_text==["Foot clamp lift: haul it down with S","Foot clamp: push it in","Foot rig: back it off","Foot rig: lower it under the clamp","Foot rig: tip it upright","Foot rig: drive it home","Foot rig: lower it"],"hand-off text names each physical control, got "+str(handoff_text))
	var seat := page_named(definitions.pelvis.manual,"Seat the leg in the hip assembly")
	var seat_text: Array[String] = []
	for objective in seat.objectives:seat_text.append(Objectives.text(game,"pelvis",objective))
	expect(seat_text==["Foot clamp: pull it back","Table lever: move it to the right end (LEFT HIP)","Left walkway lever: set it to STOW","Right walkway lever: set it to STOW","Leg cart: ride it to the bay","Lower gantry: Open — 8.4 m, left lift","Tower: raise it to seat the structural left leg","Lower gantry: Close — 8.4 m, left lift"],"seat text names each physical control, got "+str(seat_text))
	# The hip clamp is parked with no control (rig redesign B4-B7): no row.
	var at_home = Objectives.evaluate(game,"pelvis",seat)
	expect(same_ticks(at_home,[false,false,false,false,false,false,false,false]),"leg rig gripping at the station ticks nothing, got "+str(at_home.ticked))
	rail.headstock=0.0
	var parked_heads = Objectives.evaluate(game,"pelvis",seat)
	expect(same_ticks(parked_heads,[false,false,false,false,false,false,false,false]) and parked_heads.current==0,"the foot clamp is current with the hip clamp parked, got "+str(parked_heads.ticked))
	rail.tail_quill=float(rail.spec.tailstock.quill.hold)
	var held_away = Objectives.evaluate(game,"pelvis",seat)
	expect(same_ticks(held_away,[true,false,false,false,false,false,false,false]),"tailstock AWAY (HOLD) ticks one, got "+str(held_away.ticked))
	rail.index_x=rail.spec.lanes.left
	var indexed = Objectives.evaluate(game,"pelvis",seat)
	# The walkway rests at STOW (B7): its row is met with the hip notch, and
	# hides (hide_when_met); moved to LOW, it unticks and shows again.
	expect(same_ticks(indexed,[true,true,true,true,false,false,false,false]),"hip notch ticks four with the walkways resting at STOW, got "+str(indexed.ticked))
	expect(bool(seat.objectives[2].get("hide_when_met",false)) and bool(seat.objectives[3].get("hide_when_met",false)),"the stow rows hide while met")
	rail.gallery_l=1.0
	var raised = Objectives.evaluate(game,"pelvis",seat)
	expect(same_ticks(raised,[true,true,false,false,false,false,false,false]),"the walkway at LOW leaves its stow row to do, got "+str(raised.ticked))
	rail.gallery_l=0.0;rail.gallery_r=1.0
	var under = Objectives.evaluate(game,"pelvis",seat)
	expect(same_ticks(under,[true,true,true,false,false,false,false,false]),"the right walkway at LOW, over the leg cart's rider, leaves its own row to do, got "+str(under.ticked))
	rail.gallery_r=0.0
	var stowed = Objectives.evaluate(game,"pelvis",seat)
	expect(same_ticks(stowed,[true,true,true,true,false,false,false,false]),"stowed gallery ticks four, got "+str(stowed.ticked))
	rail.travel_z=(rail.spec.home_z+rail.spec.bay_z)/2.0
	var traveling = Objectives.evaluate(game,"pelvis",seat)
	expect(same_ticks(traveling,[true,true,true,true,false,false,false,false]),"travel part way keeps the hip notch, got "+str(traveling.ticked))
	rail.travel_z=rail.spec.bay_z
	var at_bay = Objectives.evaluate(game,"pelvis",seat)
	expect(same_ticks(at_bay,[true,true,true,true,true,false,false,false]),"bay end stop ticks travel, got "+str(at_bay.ticked))
	front.set_front("lower",0.0,1.0,true)
	var held = Objectives.evaluate(game,"pelvis",seat)
	expect(same_ticks(held,[true,true,true,true,true,false,false,false]),"an Open still held at its start does not tick, got "+str(held.ticked))
	front.set_front("lower",0.5,1.0,true)
	var opening = Objectives.evaluate(game,"pelvis",seat)
	expect(same_ticks(opening,[true,true,true,true,true,true,false,false]),"a gantry front ticks open as its leaves start to move, got "+str(opening.ticked))
	front.set_front("lower",1.0)
	rail.tilt_deg=50.0
	var turning = Objectives.evaluate(game,"pelvis",seat)
	expect(same_ticks(turning,[true,true,true,true,true,true,false,false]),"partial rise keeps front open without seating, got "+str(turning.ticked))
	rail.tilt_deg=90.0;rail.rise_m=rail.spec.dock_rise
	var docked = Objectives.evaluate(game,"pelvis",seat)
	expect(not docked.ticked[6],"dock pose alone does not mount the leg")
	game.model.assemblies.pelvis.slots.left_leg = "left_leg"
	game.model.assemblies.left_leg.parent = "pelvis";game.model.assemblies.left_leg.parent_slot = "left_leg"
	docked = Objectives.evaluate(game,"pelvis",seat)
	expect(same_ticks(docked,[true,true,true,true,true,true,true,false]) and not docked.machine_complete,"actual mounting ticks seating but still requires closing the front, got "+str(docked.ticked))
	front.set_front("lower",0.5,0.0,true)
	var closing = Objectives.evaluate(game,"pelvis",seat)
	expect(same_ticks(closing,[true,true,true,true,true,true,true,true]) and closing.machine_complete,"a gantry front ticks closed as its leaves start to move, got "+str(closing.ticked))
	front.set_front("lower",0.0)
	var closed_front = Objectives.evaluate(game,"pelvis",seat)
	expect(same_ticks(closed_front,[true,true,true,true,true,true,true,true]) and closed_front.machine_complete,"closed gantry front completes delivery, got "+str(closed_front.ticked))
	var cylinders: Array = []
	var releases: Array = []
	for step in definitions.pelvis.manual:
		if str(step.title)=="Mount hip cylinder 1":cylinders.append(step)
		if str(step.title)=="Release the leg rig":releases.append(step)
	var fitted := Objectives.text(game,"pelvis",cylinders[0].objectives[0])
	expect(fitted=="Fit the hip cylinder","a build's fit row names it, got "+fitted)
	var cylinder_text := Objectives.text(game,"pelvis",cylinders[0].objectives[2])
	expect(cylinder_text=="Hip cylinder 1: Insert lock pin","cylinder lock text, got "+cylinder_text)
	expect(str(cylinders[1].objectives[2].command)=="lock:right_hip_1","right cylinder lock, got "+str(cylinders[1].objectives[2].command))
	var release_text: Array[String] = []
	for objective in releases[0].objectives:release_text.append(Objectives.text(game,"pelvis",objective))
	expect(release_text==["Left leg clamps: pull the handle down — after hip retention and both lock pins","Tower: lower it","Leg cart: ride it to the table","Table lever: move it to the middle detent (RIGHT HIP · BUILD)","Right leg clamps: pull the handle down"],"release text names every physical control, got "+str(release_text))
	# Foot T06 has its own page on the left leg, after the release.
	var recovery: Dictionary = {}
	for step in definitions.left_leg.manual:
		if str(step.title)=="Recover the sole pallet":recovery=step
	expect(not recovery.is_empty() and not definitions.right_leg.manual.any(func(step):return str(step.title)=="Recover the sole pallet"),"the left leg alone has the pallet recovery page")
	var recovery_text: Array[String] = []
	for objective in recovery.get("objectives",[]):recovery_text.append(Objectives.text(game,"left_leg",objective))
	expect(recovery_text==["Foot clamp: push it in","Foot rig: raise it","Foot rig: drive it to the leg rig","Foot rig: tip it under the pallet","Foot rig: raise it to the pallet","Foot rig: drive it onto the pallet","Foot clamp: open it","Foot clamp lift: run it up with W","Foot rig: tip it upright","Foot rig: drive it home","Foot rig: lower it"],"recovery text names every physical control, got "+str(recovery_text))
	var has_next_leg := false
	for objective in releases[1].objectives:
		if str(objective.get("command","")) in ["next_leg","clamps:grab_right"]:has_next_leg=true
	expect(not has_next_leg and releases[1].objectives.size()==4 and not releases[1].objectives.any(func(o):return o.get("machine","")=="foot_carrier"),"right release has four objectives: no pallet recovery or next leg")
	var none: Array=[false,false,false,false,false]
	rail.engaged=false;rail.release=5.0;rail.rise_m=0.0
	var let_go = Objectives.evaluate(game,"pelvis",releases[0])
	var want: Array=none.duplicate();want[0]=true
	expect(same_ticks(let_go,want),"release arrival ticks only the let-go, got "+str(let_go.ticked))
	rail.tilt_deg=30.0
	expect(same_ticks(Objectives.evaluate(game,"pelvis",releases[0]),want),"part tilt keeps the let-go")
	rail.tilt_deg=0.0;rail.travel_z=(rail.spec.home_z+rail.spec.bay_z)/2.0
	var returning = Objectives.evaluate(game,"pelvis",releases[0]);want[1]=true
	expect(same_ticks(returning,want),"flat empty holder ticks LOWER while travel is part way, got "+str(returning.ticked))
	rail.travel_z=rail.spec.home_z
	var table = Objectives.evaluate(game,"pelvis",releases[0]);want[2]=true
	expect(same_ticks(table,want),"table arrival ticks travel, got "+str(table.ticked))
	rail.index_x=rail.spec.station_x
	var station = Objectives.evaluate(game,"pelvis",releases[0]);want[3]=true
	expect(same_ticks(station,want),"build notch ticks table return, got "+str(station.ticked))
	rail.active_assembly="right_leg";rail.receiver_slot="right_leg";rail.lane="right"
	var selected = Objectives.evaluate(game,"pelvis",releases[0])
	expect(same_ticks(selected,want),"the right leg selected but still released does not tick the grab, got "+str(selected.ticked))
	rail.engaged=true;rail.release=0.0
	var gripped = Objectives.evaluate(game,"pelvis",releases[0])
	expect(gripped.current==-1 and gripped.machine_complete,"GRAB with the right hand completes the release, got "+str(gripped.ticked))
	# Foot T06: the empty foot rig came home low (T05), leaving the pallet on
	# the tailstock; each lever's stop ticks its row in turn.
	rig.path=0.0;rig.withdrawal=1.0
	want=[false,false,false,false,false,false,false,false,false,false,false]
	expect(same_ticks(Objectives.evaluate(game,"left_leg",recovery),want),"a foot rig home without its pallet ticks no recovery")
	rail.tail_quill=float(rail.spec.tailstock.quill.engaged)
	var tail_in = Objectives.evaluate(game,"left_leg",recovery);want[0]=true
	expect(same_ticks(tail_in,want),"tailstock IN ticks the pallet's return to the seat, got "+str(tail_in.ticked))
	var row := 1
	for pose in [[1.0,1.0],[2.0,1.0],[3.0,1.0],[3.0,.5],[3.0,0.0]]:
		rig.path=pose[0];rig.withdrawal=pose[1];want[row]=true;row+=1
		var step = Objectives.evaluate(game,"left_leg",recovery)
		expect(same_ticks(step,want),"T06 row %d ticks at path %.1f, withdrawal %.1f, got %s"%[row-1,pose[0],pose[1],str(step.ticked)])
	rail.tail_latched=false;rail.tail_quill=0.0;rail.tail_carriage=0.0
	var opened_tail = Objectives.evaluate(game,"left_leg",recovery);want[6]=true
	expect(same_ticks(opened_tail,want),"the fork pulled open (the carriage still down) ticks OPEN, got "+str(opened_tail.ticked))
	rail.tail_carriage=1.0
	var raised_tail = Objectives.evaluate(game,"left_leg",recovery);want[7]=true
	expect(same_ticks(raised_tail,want),"the foot clamp lift raised ticks its row, got "+str(raised_tail.ticked))
	rig.path=2.0
	expect(same_ticks(Objectives.evaluate(game,"left_leg",recovery),[true,true,true,true,true,true,true,true,true,false,false]),"turned back ticks the turn")
	rig.path=1.0
	expect(same_ticks(Objectives.evaluate(game,"left_leg",recovery),[true,true,true,true,true,true,true,true,true,true,false]),"driven home ticks the drive")
	rig.path=0.0
	var foot_home = Objectives.evaluate(game,"left_leg",recovery)
	expect(foot_home.current==-1 and foot_home.machine_complete,"the foot rig home with the pallet completes the recovery, got "+str(foot_home.ticked))
	var shoulder = preload("res://scripts/shoulder_support.gd").new();game.add_child(shoulder);shoulder.equipment_id="left_shoulder";game.equipment.register(shoulder)
	var pauldron = preload("res://scripts/staged_receiver.gd").new();game.add_child(pauldron);pauldron.equipment_id="left_pauldron_receiver"
	pauldron.spec={"title":"Prepared left pauldron carrier","operations":[{"id":"joint_restraints","label":"elbow / wrist restraints"},{"id":"digit_cradle","label":"digit cradle"}]}
	game.equipment.register(pauldron)
	var arm_rig := page_named(definitions.chest_base.manual,"Bring the arm rig to the Limb Bay")
	var arm_park := Objectives.text(game,"chest_base",arm_rig.objectives[0])
	expect(arm_park=="Table lever: push it to the far left (PARK)","left arm rig starts by parking the leg rig, got "+arm_park)
	var brakes := page_named(definitions.chest_base.manual,"Left shoulder: connect services")
	# Releasing the ridden arm hands its weight to the shoulder (user, 2026-12-19).
	expect(not brakes.objectives.any(func(o):return str(o.get("command","")) in ["check_brakes","transfer_weight","up"]),"shoulder services follow the release, got "+str(brakes.objectives))
	var rear := page_named(definitions.chest_base.manual,"Left pauldron: rear closure")
	var release_line := ""
	for objective in rear.objectives:
		if str(objective.get("command",""))=="release:joint_restraints":release_line=Objectives.text(game,"chest_base",objective)
	expect(release_line=="Left pauldron: Release elbow / wrist restraints","pauldron release, got "+release_line)
	var pack_rig := page_named(definitions.chest_base.manual,"Bring the backpack to the heavy module rig")
	var insert_line := Objectives.text(game,"chest_base",pack_rig.objectives[0])
	expect(insert_line=="Heavy module rig: Press INSERT to fit the backpack supports","backpack inserts, got "+insert_line)
	var retained := page_named(definitions.chest_base.manual,"Right pauldron: retain carrier")
	expect(not retained.objectives.any(func(o):return o.get("machine","")=="service_crane"),"pauldron retention follows the released crane, got "+str(retained.objectives))
	var prose: Array[String] = []
	# The chapters as the game reads them: the later loads' pages belong to the built chest.
	for chapter in preload("res://scripts/manual_progress.gd").new(game)._data.chapters:
		for step in chapter.get("steps",[]):
			var owner := str(step[0])
			var index := int(step[1])
			var recipe: Dictionary = definitions[str(game.model.assemblies[owner].definition)]
			var step_page: Dictionary = recipe.manual[index]
			var view := str(step_page.get("view",""))
			if step_page.has("body") and view != "overview" and view != "prepared" and view != "summary":
				prose.append(str(step_page.get("title", owner+":"+str(index))))
	expect(prose.is_empty(),"action pages still have body: "+joined(prose))
	var progress = preload("res://scripts/manual_progress.gd").new(game)
	var page_evidence: Array = []
	for owner in ["left_leg","right_leg","pelvis","chest_base","arm_cassette"]:
		var manual: Array=definitions[game.model.assemblies[owner].definition].manual
		for index in manual.size():
			var step: Dictionary=manual[index]
			if step.title not in ["Structural leg ready","Supported construction recovery","Seat the leg in the hip assembly","Release the leg rig","Reacquire support and recover","Bring the arm rig to the Limb Bay","Arm rig"]:continue
			var right: bool=owner=="right_leg" or (owner=="pelvis" and index>=13)
			rail.active_assembly="right_leg" if right else "left_leg"
			var procedure: Dictionary=progress.procedure(owner,index)
			var text_lines: Array=[]
			var displayed: Array=[]
			for objective in step.get("objectives",[]):text_lines.append(Objectives.text(game,owner,objective))
			for objective_index in Objectives.display_indices(step,procedure):displayed.append(text_lines[objective_index])
			if step.has("procedure"):
				expect(procedure.get("repeat",false)==right,"procedure keeps first-use and mirrored roles: "+owner+":"+str(index))
				if right:expect(displayed.is_empty() and not step.has("note"),"right procedure shows the goal and link without repeated controls: "+str(step.title))
				else:expect(displayed==text_lines,"first-use procedure shows every control: "+str(step.title))
			if step.title=="Seat the leg in the hip assembly":
				expect(step.slots==["right_leg" if right else "left_leg"],"delivery supplies only the prepared leg")
			else:expect(step.get("slots",[]).is_empty(),"status, recovery and rig-only page has no new components: "+str(step.title))
			page_evidence.append({"owner":owner,"page_index":index,"title":step.title,"goal":step.get("goal",""),"body":step.get("body",""),"note":Objectives.note(step,int(step.get("note",{}).get("at",-1))),"slots":step.get("slots",[]),"objectives":step.get("objectives",[]),"rendered_objective_text":text_lines,"displayed_objective_text":displayed,"procedure":procedure.get("label","") if right else ""})
	write_evidence("res://verification/r3-manual-pages.json",{"rendered_visual_review":false,"text_source":"Production ManualObjectives and ManualProgress functions used by the HUD","pages":page_evidence})
	preload("res://tests/kit/manual_gantry_audit.gd").run(self)
	var passed = checks.all(func(check):return check.passed)
	print("MANUAL_OBJECTIVES ","PASS " if passed else "FAIL ",checks.size()," checks")
	game.free();quit(0 if passed else 1)
