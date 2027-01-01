extends "res://tests/kit/harness.gd"
## Real resolver mappings, retained contours and a real physics obstruction in a
## tiny fixture. No workshop construction, walked acceptance or rendered review.
const Guidance = preload("res://scripts/manual_control_guidance.gd")
const Objectives = preload("res://scripts/manual_objectives.gd")
const Refusal = preload("res://scripts/refusal.gd")
class Progress extends RefCounted:
	signal updated
	var _queued=false
	var current=0
	var locked=false
	var definition={"objectives":[{"op":"operate","machine":"fixture","command":"engage:left_leg:ankle:outboard"}]}
	func tracked() -> Dictionary:return {"owner":"pelvis","page":0,"definition":definition}
	func status(_owner: String,_page: int) -> String:return "locked" if locked else "ready"
	func evaluation(_owner: String,_page: int) -> Dictionary:return {"current":current}
class Components extends RefCounted:
	var held_body: Node3D
class Fixture extends "res://scripts/equipment.gd":
	var entries: Array[Dictionary]=[]
	var unavailable: Array=[]
	var ghost_box: Variant=null
	func controls() -> Array[Dictionary]:return entries
	func action_error(action: String) -> String:return "Unavailable" if action in unavailable else ""
	func manual_target(_objective: Dictionary) -> Variant:return ghost_box
class Supports extends "res://scripts/module_supports.gd":
	var entries: Array[Dictionary]=[]
	func controls() -> Array[Dictionary]:return entries
	func action_error(_action: String) -> String:return ""
class Core extends "res://scripts/core_guide.gd":
	var entries: Array[Dictionary]=[]
	func controls() -> Array[Dictionary]:return entries
	func action_error(_action: String) -> String:return ""
class Backpack extends "res://scripts/backpack_hinge.gd":
	var entries: Array[Dictionary]=[]
	func controls() -> Array[Dictionary]:return entries
	func action_error(_action: String) -> String:return ""
class Receiver extends "res://scripts/staged_receiver.gd":
	var entries: Array[Dictionary]=[]
	func controls() -> Array[Dictionary]:return entries
	func action_error(_action: String) -> String:return ""
class Crane extends "res://scripts/service_crane.gd":
	var entries: Array[Dictionary]=[]
	var guided_node: CraneParticipant
	var unavailable: Array=[]
	func controls() -> Array[Dictionary]:return entries
	func _guide() -> CraneParticipant:return guided_node
	func action_error(action: String) -> String:return "Unavailable" if action in unavailable else ""
class HeldInput extends RefCounted:
	var held: Dictionary={}
	func held_control() -> Dictionary:return held
class World extends Node3D:
	const WORLD_MASK=15
	const SNAP_DISTANT_COLOR=Color(1.0,0.78,0.12,0.55)
	const REACH=2.35
	var target: Dictionary={}
	var camera: Camera3D
	var player: CharacterBody3D
	var bodies={}
	var model=AssemblyModel.new()
	var components=Components.new()
	var equipment=EquipmentRegistry.new()
	var manual_progress=Progress.new()
	var targeting: RefCounted
	var interaction_outline: Node3D
	var paused=false
	var desktop_input=HeldInput.new()
	var manual_placement_guidance: Node
var game: World
func _initialize() -> void:run.call_deferred()

func mesh() -> MeshInstance3D:
	var node=MeshInstance3D.new();node.mesh=BoxMesh.new();node.mesh.size=Vector3(.10,.10,.10)
	game.add_child(node);node.position=Vector3(0,0,-2)
	return node
func entry(machine: Node, action: String, node: Node3D) -> Dictionary:
	return machine.control_entry(node,action,action,.1,{"point":node.global_position})
func selected(machine: Node, command: String, op: String="operate") -> Array:
	return machine.manual_control_entries({"op":op,"command":command}).map(func(item):return item.action)
func mappings(node: Node3D) -> void:
	var supports=Supports.new();game.add_child(supports)
	for action in ["jaw:0","jaw:1","jaw:2","jaw:3","lock:yaw","lock:lean","advance","template:core"]:supports.entries.append(entry(supports,action,node))
	supports.jaws.assign([0.0,1.0,1.0,0.0]);supports.jaw_goals.assign([0.0,1.0,0.0,0.0]);supports.locks={"yaw":true,"lean":false}
	expect(selected(supports,"close_jaws")==["jaw:2"],"A stopped gantry hook is cued alone: it is resumed before another moves")
	supports.jaws[2]=.5;supports.moving=true
	expect(selected(supports,"close_jaws")==["jaw:1"],"A jaw already closing is no longer cued")
	supports.moving=false;supports.jaws[2]=1.0
	expect(selected(supports,"insert_pins")==["lock:lean"],"Grouped waist pins exclude the inserted pin")
	supports.entries.back()["cycle_templates"]=true
	expect(selected(supports,"template:backpack")==["template:core"] and selected(supports,"advance").is_empty(),"INSERT is cued for any inserts, whichever it offers next")
	supports.template="backpack"
	expect(selected(supports,"template:backpack").is_empty(),"with the backpack's inserts on, INSERT is not cued")
	supports.template="pelvis"
	var core=Core.new();game.add_child(core)
	for action in ["bolt:0","bolt:1","bolt:2","bolt:3","advance","connection"]:core.entries.append(entry(core,action,node))
	core.bolts.assign([true,false,true,false])
	expect(selected(core,"secure_bolts")==["bolt:1","bolt:3"],"Core objective resolves every remaining captive bolt")
	expect(selected(core,"next:capture").is_empty() and selected(core,"next:seat").is_empty(),"Core guide panel buttons have no cue")
	expect(selected(core,"connection")==["connection"],"Core rear interlock resolves its local control")
	var backpack=Backpack.new();game.add_child(backpack);backpack.game=game
	for action in ["strut:0","strut:1","lock:0","lock:1","latch:0","latch:1","cover:0","cover:1"]:backpack.entries.append(entry(backpack,action,node))
	backpack.struts.assign([1.0,0.0]);backpack.strut_goals.assign([1.0,0.0]);backpack.locks.assign([true,false]);backpack.latches.assign([false,true]);backpack.covers.assign([true,false])
	expect(selected(backpack,"extend_struts")==["strut:1"],"Backpack resolves its remaining extension handle")
	expect(selected(backpack,"lock_struts")==["lock:1"] and selected(backpack,"release_struts")==["lock:0"],"Positive and reverse grouped lock objectives cue opposite remaining handles")
	expect(selected(backpack,"engage_latches")==["latch:0"] and selected(backpack,"close_covers")==["cover:1"],"Backpack latch and service cover cues exclude completed controls")
	var receiver=Receiver.new();game.add_child(receiver);receiver.game=game
	game.model.assemblies={"fixture":{"slots":{"bolt_a":"","bolt_b":"installed"}}}
	receiver.spec={"owner":"fixture","captive_slots":["bolt_a","bolt_b"]}
	for action in ["fasten:bolt_a","fasten:bolt_b","release:shipping"]:receiver.entries.append(entry(receiver,action,node))
	expect(selected(receiver,"fasten")==["fasten:bolt_a"],"Shared guided receiver cues only unfastened captive bolts")
	expect(selected(receiver,"release:shipping")==["release:shipping"],"Shared guided receiver resolves its local shipping-restraint handle")
	var foot=preload("res://scripts/foot_carrier.gd").new();game.add_child(foot)
	var rail=preload("res://scripts/indexed_leg_rail.gd").new();game.add_child(rail)
	# Every handle glows when cued (rig redesign A6): the foot rig's lift button
	# for the row's way, its drive lever or its cradle's ring.
	expect(foot.manual_control_actions({"command":"drive:in"})==["kit:drive"] and foot.manual_control_actions({"command":"lift:travel"})==["kit:up"] and foot.manual_control_actions({"command":"lift:low"})==["kit:down"] and foot.manual_control_actions({"command":"turn:seat"})==["kit:turn"],"each foot rig row cues the control that does it")
	expect(foot.MANUAL_COMMANDS.all(func(c):return foot.COMMAND_DIRECTION.has(c)),"every foot rig row names the way it goes")
	# Every leg rig row cues the hand control that does it (A6 replaces the
	# 2026-10-28 rule that left the stick, walkway levers and box keys dark);
	# NEXT LEG cues nothing.
	var rail_controls={"headstock:grip":"hip","headstock:park":"hip","support:under":"clamp","support:away":"clamp","support:open":"clamp",
		"lift:up":"lift","lift:down":"lift","roll:180":"roll","roll:0":"roll","gallery_l:stow":"walkway_l","gallery_l:low":"walkway_l","gallery_l:high":"walkway_l","gallery_r:stow":"walkway_r","gallery_r:low":"walkway_r","gallery_r:high":"walkway_r",
		"table:hip":"table","travel:bay":"cart","rise":"tower_left","clamps:release":"clamps_left","lower":"tower_left","travel:home":"cart","table:build":"table","clamps:grab":"clamps_left","next_leg":"","table:park":"table",
		"carriage:lower":"lift","carriage:raise":"lift","clamps:grab_right":"clamps_right"}
	expect(rail_controls.size()==rail.MANUAL_COMMANDS.size(),"all leg rig manual commands have a cue expectation")
	for command in rail_controls:
		var want: Array=[] if rail_controls[command].is_empty() else ["kit:"+rail_controls[command]]
		expect(rail.manual_control_actions({"command":command})==want,"Leg rig "+command+" cues "+(want[0] if not want.is_empty() else "nothing"))
	var front=preload("res://tests/kit/manual_fronts.gd").new();game.add_child(front)
	for command in front.MANUAL_COMMANDS:front.entries.append(entry(front,command,node))
	for command in front.MANUAL_COMMANDS:
		expect(selected(front,command)==[command],"Front contract "+command+" cues its matching panel key (R1 stub)")
	var captive=preload("res://scripts/captive_controls.gd").new();game.add_child(captive)
	captive.specs={"left_hip_1":{},"right_hip_1":{}};captive.locked={"left_hip_1":false,"right_hip_1":true}
	expect(captive.manual_control_actions({"command":"lock:left_hip_1"})==["left_hip_1"] and captive.manual_control_actions({"command":"lock:right_hip_1"}).is_empty(),"Cylinder mapping respects individual and mirrored lock state")
	var crane=Crane.new();game.add_child(crane);crane.game=game;crane.equipment_id="service_crane";crane.console_node=node;crane.console_hand=node
	game.equipment.register(crane)
	expect(selected(crane,"ride_call")==["ride:teleport"] and selected(crane,"up").is_empty(),"The console is cued to go to the crane; movement commands have no cue")
	for action in ["pick:a","pick:b","attach:front","detach:c","detach:d"]:crane.entries.append(entry(crane,action,node))
	crane.endpoints={"c":{"point":"front"},"d":{"point":"aft"}}
	crane.unavailable=["pick:b","detach:d"]
	expect(selected(crane,"","connect")==["pick:a","attach:front"],"Connector objective follows eligible pickup and attachment controls")
	expect(selected(crane,"","detach")==["detach:c"],"Detach objective excludes unavailable connectors")
	expect(crane.manual_control_entries({"op":"detach","point":"aft"}).is_empty(),"Point-specific detach never cues another connector")
	crane.guided_node=backpack
	expect(selected(backpack,"take_weight").is_empty(),"Backpack crane operation has no cue")
	var shoulder=preload("res://scripts/shoulder_support.gd").new();game.add_child(shoulder);shoulder.game=game
	crane.guided_node=shoulder
	expect(selected(shoulder,"transfer_weight").is_empty(),"Shoulder crane operation has no cue")

## A machine's ghost never takes the arrow from the control that moves it (playtest
## 2026-12-29, "Raise the core prop"): only once that is in hand, or nothing is left to
## take hold of. Of two controls the arrow keeps to one while they are about as near.
func ghost_after_control(cue, machine: Fixture, control: Dictionary, node: Node3D) -> void:
	var marker=cue.cue_marker
	var ghost:=AABB(Vector3(-1.4,-.2,-4.2),Vector3(.4,.4,.4))
	machine.ghost_box=ghost;cue.update()
	expect(cue.marked==node and marker.pointed==node.global_position,"With a ghost to bring the machine to, the arrow is on the control")
	game.target={"controller":machine,"action":control.action};cue.update()
	expect(marker.pointed==node.global_position,"and still while the control is only aimed at")
	game.target={};game.desktop_input.held={"controller":machine,"action":control.action};cue.update()
	expect(cue.marked==null and marker.marker.visible and marker.pointed==ghost.get_center(),"In hand, the arrow goes to the ghost")
	game.desktop_input.held={};cue.update()
	expect(marker.pointed==node.global_position,"Let go before it is there, the arrow comes back to the control")
	machine.unavailable=[control.action];cue.update()
	expect(marker.pointed==ghost.get_center(),"While the machine runs by itself and takes no hand, the arrow is on the ghost")
	var clear:=mesh();clear.position=Vector3(.3,0,-2)
	machine.entries.append(entry(machine,"clear",clear))
	Refusal.show("Clear it",{"machine":"fixture","way":["clear"]});cue.heed("Clear it");cue.update()
	expect(marker.pointed==ghost.get_center() and cue.visible_controls.has(clear),"A control a refusal named just before glows, the arrow still on the ghost")
	cue.lit_left=0.0;machine.entries.pop_back();clear.free()
	machine.unavailable=[];machine.ghost_box=null
	var second:=mesh();second.position=Vector3(.4,0,-2)
	var twin:=entry(machine,"second",second);twin["manual_command"]=control.manual_command
	machine.entries.append(twin)
	var marks: Array=[]
	for tick in 60:
		game.camera.position.x=.2+.2*sin(tick*.7);cue.update();marks.append(marker.pointed)
	expect(marks.all(func(at):return at==marks[0]),"Between two controls about as near, the arrow keeps to one as the player shifts")
	game.camera.position.x=1.4;cue.update()
	expect(cue.marked==second,"Gone over to the other, it moves there")
	machine.entries.erase(twin);second.free();game.camera.position=Vector3.ZERO

func run() -> void:
	game=World.new();root.add_child(game)
	game.camera=Camera3D.new();game.add_child(game.camera)
	game.player=CharacterBody3D.new();game.add_child(game.player)
	game.targeting=preload("res://scripts/targeting.gd").new(game)
	game.interaction_outline=preload("res://scripts/interaction_outline.gd").new();game.add_child(game.interaction_outline)
	var node=mesh()
	mappings(node)
	var machine=Fixture.new();game.add_child(machine);machine.game=game;machine.equipment_id="fixture";game.equipment.register(machine)
	var control=entry(machine,"left_leg:ankle:outboard",node)
	control.manual_command="engage:left_leg:ankle:outboard"
	machine.entries.assign([control])
	var cue=Guidance.new();game.add_child(cue);cue.setup(game);cue.update()
	expect(cue.visible_controls==[node],"Brace metadata contract resolves the actual handle without English parsing")
	var material=cue.outlines[0].outline_material
	expect(material.shader.resource_path.ends_with("manual_cue_glow.gdshader") and material.next_pass.shader==game.interaction_outline.outline_material.shader and game.interaction_outline.outline_material.next_pass==null,"Control cues glow over a thin contour while pickup focus keeps its plain contour")
	expect(material.shader.code.contains("depth_test_disabled") and not material.next_pass.shader.code.contains("depth_test_disabled"),"The glow draws through models; only its contour keeps the depth test")
	var contour=cue.outlines[0].copies[node.get_instance_id()].outline
	for i in range(120):cue.update()
	expect(cue.outlines[0].copies[node.get_instance_id()].outline==contour and cue.outlines.all(func(outline):return outline.outline_material==material),"120 stable cue updates reuse contours and one shared material")
	machine.unavailable=[control.action];cue.update()
	expect(cue.visible_controls.is_empty() and not contour.visible,"Unavailable control clears immediately without a manual-state event")
	machine.unavailable=[];cue.update()
	expect(cue.visible_controls==[node],"Restored prerequisites recover the cue")
	game.manual_progress.current=-1;game.manual_progress.updated.emit();cue.update()
	expect(cue.visible_controls.is_empty(),"Completed tracked objective clears its cue")
	game.manual_progress.current=0;game.manual_progress.updated.emit();cue.update()
	expect(cue.visible_controls==[node],"Undo and loaded/restaged manual updates restore the cue")
	game.manual_progress.definition={"objectives":[{"op":"fit","slots":["pin"]}]};game.manual_progress.updated.emit();cue.update()
	expect(cue.visible_controls.is_empty(),"An earlier fitting objective supersedes the machine action")
	game.manual_progress.definition={"objectives":[{"op":"seat","slot":"shin","via":{"machine":"fixture","command":control.manual_command}}]};game.manual_progress.updated.emit();cue.update()
	expect(cue.visible_controls==[node],"Seat-via objective resolves its typed machine action")
	game.manual_progress.locked=true;game.manual_progress.updated.emit();cue.update()
	expect(cue.visible_controls.is_empty(),"Pinning a locked step never advertises future controls")
	game.manual_progress.locked=false;game.manual_progress.updated.emit();cue.update()
	game.paused=true;cue.update()
	expect(cue.visible_controls.is_empty(),"Pausing clears physical guidance")
	game.paused=false;cue.update()
	expect(cue.visible_controls==[node],"Resume retains the tracked objective and restores guidance")
	node.hide();cue.update();expect(cue.visible_controls.is_empty(),"Hidden handles cannot leave a stale cue")
	node.show();game.camera.position=Vector3(0,0,200);cue.update();expect(cue.visible_controls==[node],"A control 200 m away keeps its cue: there is no range limit")
	var marker=cue.cue_marker
	expect(cue.marked==node and marker.marker.visible and marker.pointed==node.global_position and absf(marker.marker.position.x-game.camera.unproject_position(node.global_position).x)<1.0 and marker.marker.covers().end.y<game.camera.unproject_position(node.global_position).y,"From afar, the shared arrow stands over the cued control")
	expect(material.shader==preload("res://scripts/manual_cue_marker.gd").GLOW,"Control cue and part destinations share one glow shader")
	game.camera.position=Vector3.ZERO;game.camera.rotation.y=PI;cue.update();expect(cue.visible_controls.is_empty(),"Offscreen controls have no cue")
	game.camera.position=Vector3(0,0,10);cue.update()
	expect(cue.marked==node and marker.edge_arrow.visible,"Behind the player, the shared edge arrow points to the cued control")
	game.camera.position=Vector3.ZERO;game.camera.rotation.y=0;cue.update()
	expect(cue.visible_controls==[node] and marker.marker.visible and marker.pointed==node.global_position and not marker.edge_arrow.visible,"In reach and in view, the cone stays on the control with its glow")
	game.target={"controller":machine,"action":control.action};cue.update()
	expect(cue.marked==node and marker.marker.visible and marker.pointed==node.global_position,"Aimed at, the control keeps the cone until it is in hand")
	game.target={}
	await ghost_after_control(cue,machine,control,node)
	cue.update()
	game.interaction_outline.focus(node);cue.update();expect(cue.visible_controls.is_empty(),"Meaningful interaction focus takes priority over guidance")
	game.interaction_outline.clear();cue.update()
	var blocker=StaticBody3D.new();game.add_child(blocker);blocker.position=Vector3(0,0,-1)
	var shape=CollisionShape3D.new();shape.shape=BoxShape3D.new();blocker.add_child(shape)
	await frames(2)
	cue.update();expect(cue.visible_controls==[node],"A control behind a real physics obstruction keeps its cue")
	var other:=mesh();other.position=Vector3(1.8,0,-1.45)
	var near:=entry(machine,"push:1",node);near.grip_group="push"
	var far:=entry(machine,"push:-1",other);far.grip_group="push"
	machine.entries.assign([near,far])
	Refusal.show("Move the parts trolley",{"machine":"fixture","way":[near.action,far.action]})
	cue.heed("Move the parts trolley");cue.update()
	expect(cue.marked==other and cue.visible_controls.has(node),"The reachable grip takes the arrow while the nearer hidden grip still glows")
	game.camera.position.z=1;cue.update()
	expect(cue.marked==node,"With neither grip in reach the nearer one takes the arrow")
	game.camera.position.z=0;cue.lit_left=0;machine.entries.assign([control]);other.free()
	control.guide_grip=true
	node.scale=Vector3.ONE*.2
	cue.update()
	expect(cue.visible_controls.is_empty(),"The same obstruction leaves a guided grip dark")
	blocker.queue_free();await frames(2);cue.update()
	var edge: Line2D=cue.outlines[0].grip_edge
	expect(edge!=null and edge.is_visible_in_tree() and edge.width>=1.0 and Geometry2D.is_point_in_polygon(game.camera.unproject_position(control.point),edge.points) and not contour.visible,"A small reachable grip has a screen edge around its centre without a face tint")
	game.camera.position.z=1;cue.update()
	expect(cue.visible_controls.is_empty() and edge!=null and not edge.visible,"Stepping out of reach clears the edge")
	game.camera.position.z=0
	control.erase("guide_grip")
	node.scale=Vector3.ONE
	cue.update()
	expect(contour.visible and edge!=null and not edge.visible,"The same outline returns to its mesh for an ordinary control")
	game.desktop_input.held={"controller":machine,"action":control.action};cue.update()
	expect(cue.visible_controls.is_empty(),"The cue rests while E holds its control")
	game.desktop_input.held={};cue.update()
	expect(cue.visible_controls==[node],"Letting go restores the cue")
	game.manual_progress._queued=true;cue.update();expect(cue.visible_controls.is_empty(),"Queued manual changes clear stale cues before deferred recomputation")
	expect(Objectives.note({"objectives":[{"op":"operate"}],"note":{"at":0,"text":"Fit both end pins first."}},0)=="Fit both end pins first." and Objectives.note({"objectives":[{"op":"connect"}]},0).is_empty(),"Machine notes show only authored details")
	var passed=checks.all(func(check):return check.passed)
	print("MANUAL_CONTROL_GUIDANCE ","PASS" if passed else "FAIL"," ",checks.size()," checks")
	quit(0 if passed else 1)
