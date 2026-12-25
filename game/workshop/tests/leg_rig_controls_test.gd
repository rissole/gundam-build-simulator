extends "res://tests/kit/harness.gd"
## The leg holder (design/game/leg-holder-and-gantry-grip.md, Revision 3.3) with
## its real geometry and a small supplied model: physical controls, the
## tailstock, headstock and gallery strokes, the empty-holder rule, the turnover
## cycle on the heads, riders who are in a stroke's way, travel and the tower's
## tilt and rise, the empty return, NEXT LEG, ghosts and at-rest saves. The
## foot rig is a stub here (its pallet hand-off with the real rig is in
## foot_rig_test). Mechanical evidence only; control feel and readability need
## a player.
const Rail = preload("res://scripts/indexed_leg_rail.gd")
const Layout = preload("res://scripts/hangar_layout.gd")
const RigTarget = preload("res://scripts/rig_target.gd")
const EquipmentButton = preload("res://scripts/equipment_button.gd")
class Guide extends RefCounted:
	var machine: Variant
	var objective: Dictionary
	func _init(at: Variant, asked: Dictionary) -> void:
		machine=at;objective=asked
	func fetching() -> bool:return false

class Game extends "res://tests/kit/model_workshop.gd":
	var camera: Camera3D
	var player: CharacterBody3D
	var manual_control_guidance := Guide.new(null,{})
	var primitives = preload("res://scripts/primitives.gd").new()
	func material(color: Color, metal: float = 0.0, _emissive: bool = false) -> Material:return primitives.material(color,metal)
	func box(parent: Node3D, at: Vector3, size: Vector3, mat: Material, solid: bool = false) -> MeshInstance3D:return primitives.box(parent,at,size,mat,solid)
	func sign_panel(parent: Node3D, text: String, at: Vector3, size: Vector2, font: int, pixel: float, yaw: float = 0.0) -> Label3D:return primitives.sign_panel(parent,text,at,size,font,pixel,yaw)
class Holder extends Node3D:
	var cradle: Node3D
class Access extends WorkshopEquipment:
	var opened := false
	var upper_opened := true
	func front_open(front: String) -> bool:return opened if front=="lower" else upper_opened
	func front_closed(front: String) -> bool:return not front_open(front)
	func front_opened(front: String) -> bool:return front_open(front)
class Braces extends WorkshopEquipment:
	var missing := ""
	func required_error(_owner: String, _milestone: String = "") -> String:return missing
	func sync_pose() -> void:pass
class Gantry extends WorkshopEquipment:
	var secured := true
	func support_secured(_assembly: String = "pelvis", _model: AssemblyModel = null, _state: Dictionary = {}) -> bool:return secured
	func gantry_secured() -> bool:return secured
class Pins extends WorkshopEquipment:
	var locked := false
	func group_ready(_group: String, _data: Dictionary = {}) -> bool:return locked
## The foot rig's pallet facts the rail reads (foot T04–T06). `pallet`: the
## support carries a pallet (3.3: bare between the empty pallet's trip and the
## right foot's landing on pallet #2).
class Carrier extends WorkshopEquipment:
	var bolted := false
	var home := true
	var pallet := true
	var frame := Transform3D.IDENTITY
	var hardware: Array[RID] = []
	func bolted_at_seat() -> bool:return bolted
	func clear_of_leg() -> bool:return home
	func holds_pallet() -> bool:return pallet
	func pallet_frame() -> Transform3D:return frame
## The crane's trips, as the rail looks up the leg each one builds.
class Trips extends WorkshopEquipment:
	var tasks := {"shin":{"load_uid":"shin","owner":"left_leg"}}
var game: Game
var rail
var access: Access
var carrier: Carrier

func _initialize() -> void:run.call_deferred()

func tick(count: int = 1, delta: float = .1) -> void:
	for step in range(count):
		rail.physics(delta)
		game.equipment._remember_rest([rail])

## Holds one arrow as Hold E does, until the jog reaches its stop.
func hold(action: String, limit: int = 600) -> void:
	rail.set_jog(action)
	for step in range(limit):
		tick()
		if rail.jog_settled():break

func jog(action: String) -> void:
	var error: String=rail.action_error(action)
	expect(error.is_empty(),action+" is available: "+error)
	hold(action)
	expect(rail.jog_settled(),action+" reaches its stop: "+rail.blocked_reason)
	rail.set_jog("")

func refusal(action: String, contains: String, label: String) -> void:
	var error: String=rail.action_error(action)
	expect(error.contains(contains),label+", got "+error)

## What Undo says with the upper-leg beam fitted last.
func beam_undo() -> String:
	var history: Array=game.model.assemblies.left_leg.history
	history.append({"slot":"spar"})
	var error: String=rail.undo("left_leg").error
	history.pop_back()
	return error

func settle() -> void:
	for step in range(600):
		if not rail.moving:break
		tick()
	expect(not rail.moving,"programmatic motion finishes: "+rail.blocked_reason)

## One E tap on the tailstock grip, which must run `kind` now.
func stroke(kind: String) -> void:
	expect(rail.tap_stroke()==kind,"the tailstock tap runs "+kind+", got "+rail.tap_stroke())
	var error: String=rail.request("tailstock");expect(error.is_empty(),"tailstock "+kind+" accepted: "+error)
	settle()
func head(kind: String) -> void:
	expect(rail.head_tap()==kind,"the headstock tap runs "+kind+", got "+rail.head_tap())
	var error: String=rail.request("headstock");expect(error.is_empty(),"headstock "+kind+" accepted: "+error)
	settle()
func gallery(side: String, stop: int) -> void:
	var error: String=rail.throw_gallery(side,stop);expect(error.is_empty(),side+" to "+str(stop)+" accepted: "+error)
	settle()
func lever(x: float, wait: bool = true) -> void:
	var error: String=rail.throw_lever(x);expect(error.is_empty(),"lever throw accepted: "+error)
	if wait:settle()
func clamps() -> void:
	var error: String=rail.request("clamps");expect(error.is_empty(),"clamps tap accepted: "+error)
	settle()

func run() -> void:
	game=Game.new();root.add_child(game)
	var data={"version":1,"parts":{"foot":{"family":"foot","carry_class":"hand"},"spar":{"family":"spar","carry_class":"hand"},"ring":{"family":"ring","carry_class":"hand"}},"assemblies":{
		"leg":{"work_locations":["support:leg_holder","support:leg_queue_left","support:leg_queue_right"],"slots":{"foot":{"accepts":"foot"},"spar":{"accepts":"spar"}},"milestones":{"structural_ready":["foot","spar"]}},
		"pelvis":{"work_locations":["fixture"],"slots":{
			"left_leg":{"assembly":"leg","milestone":"structural_ready","support_required":true,"source_supports":["leg_holder"],"snap_position":[0,1,0]},
			"right_leg":{"assembly":"leg","milestone":"structural_ready","support_required":true,"source_supports":["leg_holder"],"snap_position":[2.2,1,0]},
			"ring":{"accepts":"ring","requires":["left_leg"]}},
			"milestones":{"left_leg_secured":["left_leg","ring"],"right_leg_secured":["right_leg"]}}}}
	var scenario={"version":1,"parts":[{"instance_id":"lfoot","kind":"foot"},{"instance_id":"lspar","kind":"spar"},{"instance_id":"ring1","kind":"ring"}],
		"supports":{"leg_holder":{"assemblies":["leg"]},"leg_queue_left":{"assemblies":["leg"]},"leg_queue_right":{"assemblies":["leg"]}},
		"builds":[],
		"parents":[{"id":"pelvis","definition":"pelvis"},{"id":"left_leg","definition":"leg","location":"support:leg_holder"},{"id":"right_leg","definition":"leg","location":"support:leg_queue_right"}]}
	var errors: Array=game.model.configure(data,scenario)
	expect(errors.is_empty(),"isolated legs and hip configure: "+str(errors))
	if not errors.is_empty():game.free();quit(1);return
	game.runtime=AssemblyRuntime.new(game.model,{})
	game.zones=preload("res://scripts/zone_register.gd").new(["limb_station"])
	var spec: Dictionary=Layout.layout().workshop.rail
	var pelvis=Node3D.new();game.add_child(pelvis);game.runtime.register_node("pelvis",pelvis)
	for id in ["left_leg","right_leg"]:
		var body=AnimatableBody3D.new();body.sync_to_physics=false;game.add_child(body);game.runtime.register_node(id,body)
		var shape=CollisionShape3D.new();shape.shape=BoxShape3D.new();shape.shape.size=Vector3(.2,.2,.2);body.add_child(shape)
		var mesh=MeshInstance3D.new();mesh.mesh=BoxMesh.new();body.add_child(mesh)
	game.runtime.node("right_leg").position=Vector3(40,0,40)
	var holder=Holder.new();game.add_child(holder);holder.cradle=preload("res://scripts/leg_cradle.gd").new();holder.add_child(holder.cradle);holder.cradle.setup(game,spec)
	access=Access.new();access.equipment_id="workshop_access";game.add_child(access);game.equipment.register(access)
	var braces=Braces.new();braces.equipment_id="joint_restraints";game.add_child(braces);game.equipment.register(braces)
	var gantry=Gantry.new();gantry.equipment_id="module_supports";game.add_child(gantry);game.equipment.register(gantry)
	var pins=Pins.new();pins.equipment_id="captive_controls";game.add_child(pins);game.equipment.register(pins)
	carrier=Carrier.new();carrier.equipment_id="foot_carrier";game.add_child(carrier);game.equipment.register(carrier)
	var crane=Trips.new();crane.equipment_id="service_crane";game.add_child(crane);game.equipment.register(crane)
	rail=Rail.new();game.add_child(rail);rail.game=game;rail.layout=holder;rail.spec=spec;rail.equipment_id="leg_rail";game.equipment.register(rail)
	rail.index_x=spec.station_x;rail.travel_z=spec.home_z
	rail.build_controls()
	rail.ghost=RigTarget.new(game.runtime);game.add_child(rail.ghost)
	# The hip slot frame sits exactly at the docked joint pose.
	var docked_state=rail._state();docked_state.merge({"index_x":spec.lanes.left,"travel_z":spec.bay_z,"tilt_deg":90.0,"rise_m":spec.dock_rise},true)
	pelvis.global_transform=rail.snapshot_pose(docked_state).frame*Transform3D(Basis.IDENTITY,-Vector3(0,1,0))
	rail._pose()
	await frames(2)

	# Fresh rig: the left strongback deployed at the build station, headstock
	# parked, tailstock parked high and OPEN, both galleries LOW.
	var lying=Transform3D(Basis(Vector3.RIGHT,PI/2),Vector3(spec.station_x,2.35,9.4))
	expect(rail.snapshot_pose(rail._state()).frame.is_equal_approx(lying),"build home root lies on the 2.35 m axis (Revision 3.1)")
	expect(is_equal_approx(rail._lift_max(),1.25),"the turnover lifts the axis to 3.6 m")
	expect(rail.at_home() and rail.can_construct() and rail.tailstock_state()=="open" and rail.headstock==0 and rail.gallery_l==0 and rail.gallery_r==0,"fresh rig awaits the foot, both walkways at STOW (B7)")
	# The empty clamps opened: a crane trip names them, not the rig's place.
	expect(rail.receiving_error("shin").is_empty() and rail.request("clamps").is_empty(),"the fresh rig takes a crane trip, and its empty clamps open");tick(25)
	expect(rail.release==5 and rail.receiving_error("shin")=="Close the leg clamps first.","open, they are the crane trip's reason: "+rail.receiving_error("shin"))
	expect(rail.request("clamps").is_empty(),"they close again");tick(25)
	expect(rail.release==0 and rail.receiving_error("shin").is_empty(),"and the trip is free: "+rail.receiving_error("shin"))
	expect(rail.snapshot_pose(docked_state).frame.is_equal_approx(game.runtime.mount_pose("pelvis","left_leg","left_leg")),"docked joints equal the runtime install pose")
	var at=rail.snapshot_pose(rail._state())
	var geometry: Array=holder.cradle.geometry(at)
	var ids: Array=geometry.map(func(r):return r.id)
	for id in ["CradleBeam_L","CradleBeam_R","CradleNose_L_shin","CradleNose_L_fork","TailstockFace","HeadstockCup","GalleryL_Deck","GalleryR_Deck","BayTowerColumn_left","BayTowerColumn_right","TransferTable"]:
		expect(id in ids,"holder geometry has "+id)
	expect(not ids.any(func(id):return id.begins_with("CradleMast") or id.begins_with("Bolster") or id.begins_with("CradleSide")),"superseded masts, bolster and side yokes are gone")
	var stowed_beam=geometry.filter(func(r):return r.id=="CradleBeam_R")[0]
	expect(stowed_beam.pose.origin.y<1.0,"the stowed right strongback lies low on the bogie")

	# Hand controls (rig redesign, leg.md): one kit handle per mechanism, each
	# a hold-E control; NEXT LEG has none, and no box, key or sign is left.
	var kit_ids: Array=rail.kit.specs.keys()
	kit_ids.sort()
	expect(kit_ids==["cart","clamp","clamps_left","clamps_right","hip","lift","roll","table","tower_left","tower_right","walkway_l","walkway_r"],"one handle per mechanism: "+str(kit_ids))
	for entry in rail.controls():
		expect(str(entry.action).begins_with("kit:") and EquipmentButton.hold_handler(entry).is_valid(),str(entry.action)+" is a hold-E handle")
	expect(rail.buttons.is_empty() and rail.labels.is_empty(),"no control boxes, keys or signs remain")
	expect(rail.manual_control_actions({"command":"lift:up"})==["kit:lift"] and rail.manual_control_actions({"command":"headstock:park"})==["kit:hip"] and rail.manual_control_actions({"command":"next_leg"}).is_empty(),"the turnover's rows cue its chain and wheel; NEXT LEG cues nothing")

	# The empty holder rule: nothing carried, every holder move needs release 5.
	refusal("lever","Release the empty leg clamps","empty holder at release 0 cannot index")
	expect(rail.stroke_tailstock("in")=="Dock the foot first.","an empty station gives the tailstock nothing to take")
	expect(rail.tap_stroke()=="in" and rail.action_error("tailstock")=="Dock the foot first.","the tailstock tap would push in, and its prompt says why it can't")
	var tail_entry: Dictionary=rail.controls().filter(func(c):return c.action=="kit:clamp")[0]
	expect(tail_entry.label=="Foot clamp" and tail_entry.verb=="Push","the fork's handle reads as the foot clamp, pushed in next: "+str([tail_entry.label,tail_entry.get("verb","")]))
	# The empty hand waits for the next part towards the beam (this model's beam waits for nothing).
	expect(rail.stroke_headstock("grip")=="Fit the spar first.","the empty rig's hip clamp waits for the beam: "+rail.stroke_headstock("grip"))
	expect(rail.throw_gallery("gallery_l",2)=="Fit the spar first.","and so does HIGH: "+rail.throw_gallery("gallery_l",2))
	expect(rail.request("next_leg").contains("Release") or not rail.action_error("next_leg").is_empty(),"NEXT LEG needs the empty clamps released")

	# A leg with structure on the holder (the foot seated on the pallet, the
	# beam fitted): the tailstock takes the pallet, the headstock the ball.
	for pair in [["lfoot","foot"],["lspar","spar"]]:
		game.model.items[pair[0]].owner="left_leg";game.model.items[pair[0]].slot=pair[1];game.model.set_item_location(pair[0],"installed");game.model.assemblies.left_leg.slots[pair[1]]=pair[0]
	game.model.changed.emit()
	carrier.home=false
	expect(rail.stroke_tailstock("in").contains("Seat the foot"),"IN waits for the foot rig to seat the pallet")
	carrier.bolted=true
	carrier.frame=holder.cradle.spindle_frame(float(spec.lying_y),0.0)
	expect(rail.manual_state().tailstock=="open","the tailstock starts open")
	stroke("in")
	expect(rail.tailstock_state()=="engaged" and rail.tail_latched and rail.manual_state().tailstock=="engaged","IN runs the carriage down and the quill onto the lug pins")
	var pallet=holder.cradle.pieces.get("Pallet_toe",{})
	expect(pallet.has("visual") and pallet.visual.visible,"the fork holds the pallet")
	refusal("lift+","Close the hip clamp first.","the turnover needs both heads gripping; the refusal names the open hip clamp")
	expect(rail.stroke_tailstock("away")=="Back the foot rig off first.","AWAY waits for the foot rig to back off (T05)")
	expect(rail.tap_stroke()=="away" and rail.action_error("tailstock")=="Back the foot rig off first.","the tap would pull back; its prompt names the foot rig")
	carrier.bolted=false
	# The chain would raise the built leg, which the hip clamp does not hold yet.
	expect(rail.kit_error("lift",1)=="Close the hip clamp first." and rail.control_action("lift+")=="kit:lift","the chain waits for both ends of the leg to be held: "+rail.kit_error("lift",1))
	expect(rail.kit_error("roll",1)=="Close the hip clamp first.","the ring on the parked hip clamp asks for it: "+rail.kit_error("roll",1))
	# The wheel let go half way leaves the clamp there; it goes either way from
	# there, and the table waits for it.
	rail.kit_goal("hip",.4);settle()
	expect(is_equal_approx(rail.headstock,.4) and rail.kit_error("hip",1).is_empty() and rail.kit_error("hip",-1).is_empty() and rail.kit_lamp("hip")==0,"half way, the hip clamp goes on or back")
	refusal("lever","Open the hip clamp","the table waits for a half-closed hip clamp")
	rail.kit_goal("hip",0.0);settle()
	head("grip")
	expect(rail.kit_error("lift",1)=="Release the leg clamps first." and rail.kit_error("clamps_left",-1).is_empty() and rail.kit_error("hip",-1).is_empty(),"held at both ends, the chain lifts the leg once its clamps are open; the hip clamp still opens")
	expect(rail.headstock==1 and rail._heads_gripping(),"the headstock closes its cup on the ball")
	expect(beam_undo()=="Open the hip clamp to take off the upper-leg beam.","the hip clamp keeps the beam on: "+beam_undo())
	refusal("lift+","Release the leg clamps","lift needs the clamps released")
	refusal("lever","Open the hip clamp","the table needs the heads parked")
	refusal("lift+","Release the leg clamps","turnover before release is refused")
	# A player on the left gallery deck, which the fold does not move, rides
	# the rig but is in the struts' way: the fold waits, then resumes.
	var player=CharacterBody3D.new();player.collision_layer=PhysicsLayers.PLAYER;player.collision_mask=0
	var reach=CollisionShape3D.new();reach.shape=BoxShape3D.new();reach.shape.size=Vector3(.3,.3,.3);reach.position=Vector3(.7,.3,0)
	player.add_child(reach);game.add_child(player);game.player=player
	var g: Dictionary=spec.galleries
	player.global_position=Vector3(spec.station_x-(g.deck[0]+g.deck[1])/2.0,float(g.heights[1]),float(spec.home_z)-float(spec.holder.trunnion.y)+float(spec.holder.stations[0])-.8)
	await physics_frame;await physics_frame
	expect(rail.rider()==player,"the player standing on the deck rides the rig")
	expect(rail.request("clamps").is_empty(),"RELEASE at the station with the heads gripping")
	tick(3)
	expect(rail.release>0 and rail.release<5 and rail.moving,"pins, noses and struts move through the linkage")
	for step in range(300):
		if not rail.blocked_reason.is_empty() or rail.release>=5-rail.EPS:break
		tick()
	expect(rail.release<5 and rail.release>=3.0-rail.EPS and rail.blocked_reason=="Step out of the travel area.","the strut fold waits for a rider on a deck it does not move: release %.2f %s"%[rail.release,rail.blocked_reason])
	player.global_position=Vector3(0,-40,0);await physics_frame
	settle();expect(rail.release==5 and rail.engaged,"RELEASE folds the struts once the rider steps away; the heads keep the leg")
	expect(rail.supports_construction("left_leg"),"heads gripping at release 5 still support construction")
	braces.missing="Engage both knee braces first."
	refusal("lift+","knee braces","the turnover needs locked braces");braces.missing=""
	carrier.home=false
	refusal("lift+","foot rig","the turnover waits for the foot rig to go home")
	carrier.home=true
	expect(rail.kit_error("lift",1).is_empty() and rail.kit_error("roll",1)=="Raise the leg fully with the foot clamp lift first.","the chain is ready; the ring waits for the leg to be up: "+rail.kit_error("roll",1))
	expect(rail.kit_error("hip",-1)=="Close the leg clamps first.","the hip clamp holds the leg while its clamps are open: "+rail.kit_error("hip",-1))
	jog("lift+")
	expect(is_equal_approx(rail.kit_value("lift"),1.25*rail.LEG_GEAR/3.25) and rail.kit_lamp("lift")==1,"the chain has run as far as its gear takes it")
	expect(is_equal_approx(rail.roll_height_m,rail._lift_max()),"the heads lift the bare leg to the 3.6 m roll axis")
	jog("roll+")
	refusal("lift-","front up first","lowering needs the roll back at 0")
	expect(["hip","clamps_left","lift"].all(func(id):return rail.kit_error(id,1 if id=="clamps_left" else -1)=="Roll the leg front up first.") and rail.kit_error("roll",-1).is_empty(),"rolled over, every control on the way back sends the player to the ring, and the ring goes")
	expect(beam_undo()=="Roll the leg front up first.","rear up, taking off the beam starts at the ring too: "+beam_undo())
	expect(rail.roll_deg==180,"ROLL runs to its 180 stop")
	var rolled: Transform3D=rail.snapshot_pose(rail._state()).frame
	expect(is_equal_approx(rolled.origin.y,lying.origin.y+1.25) and rolled.basis.is_equal_approx(Basis(Vector3.RIGHT,PI/2)*Basis(Vector3.UP,PI)),"rolled 180 about the leg axis at 3.6 m")
	gallery("gallery_l",2);gallery("gallery_r",2)
	expect(rail.gallery_l==2 and rail.gallery_r==2 and rail.manual_state().gallery_l=="high","galleries go HIGH with the rear open")
	refusal("roll-","walkways from HIGH","HIGH galleries lock the roll")
	gallery("gallery_l",1);gallery("gallery_r",1)
	jog("roll-");jog("lift-")
	expect(rail.roll_deg==0 and rail.roll_height_m==0,"the leg rolls back and lowers onto the holder")
	clamps();expect(rail.release==0,"GRAB unfolds the struts and extends the noses")
	head("park");stroke("away")
	expect(rail.tailstock_state()=="hold" and rail._heads_parked() and rail.manual_state().tailstock=="hold","D01: the cup opens and backs off; AWAY takes the pallet to HOLD")
	refusal("travel+","left-hip notch","travel needs this leg's hip notch")

	# Table lever: three notches; the leg indexes with the galleries on the table.
	var notches: Array=rail.notches()
	expect(notches.map(func(n):return n.x)==[float(spec.lanes.left),float(spec.station_x),float(spec.lanes.parking)],"lever has left, build/right and park notches")
	lever(spec.lanes.left)
	expect(rail.index_x==spec.lanes.left and not rail.can_construct(),"the table indexes to the left hip")
	var deck=holder.cradle.pieces.GalleryL_Deck.visual
	expect(absf(deck.global_position.x-(spec.lanes.left-2.575))<.01,"the left gallery rides the table")
	expect(not holder.cradle.pieces.Pallet_toe.visual.global_position.x==spec.lanes.left and absf(holder.cradle.pieces.Pallet_toe.visual.global_position.x-spec.station_x)<.01,"the pallet stays on the tailstock at the station")
	refusal("travel+","Stow the left walkway","the strongback-side gallery must stow before travel")
	gallery("gallery_l",0)
	refusal("travel+","Stow the right walkway","the gallery over the rider's side must stow too")
	gallery("gallery_r",0)
	braces.missing="Lock the braces.";refusal("travel+","braces","travel requires braces");braces.missing=""
	# Off the table the strongback-side leaf stays stowed (its cuts line up
	# with the struts only at home), and the struts stay obstacles to it.
	rail.travel_z=spec.home_z+1.0;rail._pose();await physics_frame
	expect(rail.throw_gallery("gallery_l",1).contains("Drive the leg cart back onto the table"),"the strongback-side gallery stays stowed with the bogie off the table")
	var mid: Dictionary=rail._state();var deployed: Dictionary=mid.duplicate();deployed.gallery_l=1.0
	expect(not rail.motion_error(mid,deployed).is_empty(),"a leaf deploying into the strongback's struts is obstructed")
	rail.travel_z=spec.home_z;rail._pose();await physics_frame

	# Ghost follows the objective's target, green once it is reached.
	game.manual_control_guidance=Guide.new(rail,{"command":"travel:bay"})
	rail._refresh();var ghost_pose: Transform3D=rail.ghost.global_transform
	expect(rail.ghost.visible and ghost_pose.is_equal_approx(rail.objective_target()),"the travel objective shows its fixed target")
	game.manual_control_guidance.machine=access;rail._refresh()
	expect(not rail.ghost.visible,"another machine's objective hides the leg ghost")
	game.manual_control_guidance=Guide.new(rail,{"command":"headstock:park"});rail._refresh()
	expect(rail.ghost.visible,"the headstock objective shows its target")
	game.manual_control_guidance=Guide.new(rail,{"command":"travel:bay"});rail._refresh()
	rail.set_jog("travel+");tick()
	expect(rail.travel_z>spec.home_z and rail.blocked_reason.is_empty(),"travel starts at once")
	expect(rail.ghost.global_transform.is_equal_approx(ghost_pose),"the ghost stays fixed while travel moves")
	hold("travel+");rail.set_jog("")
	expect(rail.travel_z==spec.bay_z,"TO BAY stops exactly at the tower")
	refusal("lever","onto the table","an off-table bogie locks the lever")
	refusal("rise+_left","lower gantry","the closed lower front refuses RISE")
	expect(rail.action_error("rise+_right")=="Use the left tower.","the other lane's tower refuses: "+rail.action_error("rise+_right"))
	access.opened=true;gantry.secured=false
	refusal("rise+","on the gantry","RISE requires the secured hip");gantry.secured=true
	game.manual_control_guidance.objective={"command":"rise"};rail._refresh()
	expect(rail.ghost.visible and rail.ghost.global_transform.is_equal_approx(game.runtime.mount_pose("pelvis","left_leg","left_leg")),"the RISE ghost equals the runtime mount pose")
	var installs={"count":0,"parent":""}
	game.model.changed.connect(func():
		var parent: String=game.model.assemblies.left_leg.parent
		if parent=="pelvis" and installs.parent!="pelvis":installs.count+=1
		installs.parent=parent)
	expect(rail.kit_way("tower_left")==1 and rail.kit_verb("tower_left")=="Raise" and rail.kit_way("tower_right")==0,"the left dock button raises the leg; the right one waits")
	# The mobile platform over the lane: the button cannot send the leg back.
	var platform=WorkshopEquipment.new();platform.equipment_id="mobile_platform";game.add_child(platform)
	var parked=StaticBody3D.new();parked.collision_layer=PhysicsLayers.WORLD;platform.add_child(parked)
	var parked_shape=CollisionShape3D.new();parked_shape.shape=BoxShape3D.new();parked_shape.shape.size=Vector3(6,.5,3);parked.add_child(parked_shape)
	parked.global_position=Vector3(spec.lanes.left,5,float(spec.bay_z)-1.5);await frames(2)
	hold("rise+_left",300)
	expect(rail.blocked_reason=="Move the mobile platform clear." and rail.tilt_deg<90,"the mobile platform in the tower's way is named, with the step that frees it: %s at %.1f"%[rail.blocked_reason,rail.tilt_deg])
	rail.set_jog("");platform.free();await frames(2);jog("rise-")
	rail.set_jog("rise+_left")
	var tilt_first=true;var samples=0
	for step in range(800):
		tick()
		if rail.tilt_deg>0 and rail.tilt_deg<90:
			samples+=1
			tilt_first=tilt_first and rail.rise_m==0
			var tower=holder.cradle.pieces.BayTowerCarriage_left.visual
			tilt_first=tilt_first and absf(tower.global_position.y-rail.trunnion_y(rail.tilt_deg,0))<.3
		if rail.jog_settled():break
	expect(is_equal_approx(rail.rise_m,spec.dock_rise-rail.SEAT_GAP) and installs.count==0 and rail.kit_verb("tower_left")=="Seat" and rail.kit_lamp("tower_left")==1,"the first hold stops just short of the hip, nothing seated")
	tick(5);expect(installs.count==0,"held on, it waits there")
	rail.set_jog("");hold("rise+")
	expect(samples>20 and tilt_first and rail.tilt_deg==90 and rail.rise_m==spec.dock_rise,"the tower stands the leg up, then lifts it to the exact top stop: samples %d tilt_first %s tilt %.2f rise %.3f %s"%[samples,str(tilt_first),rail.tilt_deg,rail.rise_m,rail.blocked_reason])
	tick(5);rail.set_jog("")
	expect(installs.count==1 and game.model.assemblies.left_leg.parent=="pelvis","the second hold installs exactly once")
	expect(rail.kit_way("tower_left")==0 and rail.kit_error("tower_left",0)=="Fit the hip retention and lock pins first.","seated, the dock button waits for the retention: "+rail.kit_error("tower_left",0))
	refusal("clamps","hip retention","RELEASE needs complete retention")
	var where: String=game.model.items.ring1.location
	var ring=func(on: bool) -> void:
		game.model.items.ring1.owner="pelvis" if on else "";game.model.items.ring1.slot="ring" if on else ""
		game.model.set_item_location("ring1","installed" if on else where);game.model.assemblies.pelvis.slots.ring="ring1" if on else ""
		if on:game.model.assemblies.pelvis.history.append({"slot":"ring"})
		else:game.model.assemblies.pelvis.history.pop_back()
		game.model.changed.emit();rail._model_changed()
	# A retention part fitted and taken back leaves the leg seated: only Z on
	# the leg itself starts it down.
	ring.call(true);ring.call(false)
	expect(rail.retention_state()=="none" and rail.kit_way("tower_left")==0 and rail.kit_verb("tower_left")!="Lower" and rail.kit_error("tower_left",0)=="Fit the hip retention and lock pins first.","a ring fitted and taken back does not offer to lower the leg: %d %s"%[rail.kit_way("tower_left"),rail.kit_error("tower_left",0)])
	expect(rail.undo("pelvis").handled and rail.kit_way("tower_left")==-1 and rail.kit_verb("tower_left")=="Lower","Z on the leg does")
	pins.locked=true;ring.call(true)
	expect(rail.kit_error("tower_left",0)=="Release the leg clamps first." and rail.kit_error("cart",-1)=="Release the leg clamps first.","refitted instead, button and cart both name the clamps: %s / %s"%[rail.kit_error("tower_left",0),rail.kit_error("cart",-1)])
	expect(rail.kit_error("tower_left",0)=="Release the leg clamps first.","retained, it waits for the clamps: "+rail.kit_error("tower_left",0))
	game.manual_control_guidance=Guide.new(rail,{"command":"clamps:release"});rail._refresh()
	var folded=rail.objective_target()
	expect(folded is Dictionary and folded.member=="CradleStrut_L_shin" and rail.ghost.visible,"the release row shows the clamp arm folded away")
	clamps();expect(rail.release==5 and not rail.engaged,"RELEASE at the dock leaves the holder empty")
	expect(holder.cradle.pieces.CradleStrut_L_shin.visual.global_transform.origin.distance_to(folded.pose.origin)<.01,"the clamp arm folds to its ghost")
	game.manual_control_guidance=Guide.new(null,{});rail._refresh()
	expect(rail.kit_way("tower_left")==-1 and rail.kit_verb("tower_left")=="Lower","released, it lowers the empty tower")
	# The empty tower started back up and let go can always go down again.
	jog("rise-");expect(rail.kit_verb("tower_left")=="Raise","lowered, the empty tower can go back up to its leg")
	rail.set_jog("rise+");tick(3)
	expect(rail.tilt_deg>0 and rail.kit_verb("tower_left")=="Raise","in hand, going up, the button still says Raise")
	rail.set_jog("")
	expect(rail.kit_error("cart",-1)=="Lower the tower first." and rail.kit_way("tower_left")==-1 and rail.kit_verb("tower_left")=="Lower","let go part way, the button offers the way down that the cart asks for: %d %s"%[rail.kit_way("tower_left"),rail.kit_error("cart",-1)])
	jog("rise-");jog("rise+")
	access.opened=false
	# The empty holder's moves still show a target: its strongback at the stop.
	for command in ["lower","travel:home","table:build"]:
		game.manual_control_guidance=Guide.new(rail,{"command":command});rail._refresh()
		var empty_target=rail.objective_target()
		expect(empty_target is Dictionary and empty_target.member=="CradleBeam_L" and rail.ghost.visible,"the empty holder's "+command+" shows the strongback at its stop")
	game.manual_control_guidance=Guide.new(rail,{"command":"lower"});rail._refresh()
	var shown: Transform3D=rail.ghost.global_transform;var stood: Transform3D=holder.cradle.drawn("CradleBeam_L").global_transform
	jog("rise-");expect(rail.tilt_deg==0 and rail.rise_m==0,"the empty holder lowers, then lies back on the bogie")
	var lies: Transform3D=holder.cradle.drawn("CradleBeam_L").global_transform
	expect(not lies.is_equal_approx(stood) and lies.origin.distance_to(shown.origin)<.01 and lies.basis.is_equal_approx(shown.basis),"the drawn strongback lies down where its ghost showed it")
	var lowered=rail.objective_target()
	expect(lowered is Dictionary and holder.cradle.pieces.CradleBeam_L.visual.global_transform.origin.distance_to(lowered.pose.origin)<.01,"the lowered strongback meets its ghost")
	game.manual_control_guidance=Guide.new(null,{});rail._refresh()
	jog("travel-");lever(spec.station_x)
	expect(rail.at_home() and rail.release==5,"the folded empty holder returns home (empty-holder rule)")
	# Foot T06 returns the pallet to the foot rig: tailstock IN, rig bolted, OPEN.
	stroke("in");carrier.bolted=true;stroke("open");carrier.bolted=false
	expect(rail.tailstock_state()=="lowered" and not rail.tail_latched,"OPEN leaves the pallet on the foot rig, the fork open and low")
	expect(rail.action_error("next_leg")=="Raise the foot clamp lift first.","open and low, the next leg waits for the foot clamp lift, not another pull: "+rail.action_error("next_leg"))
	expect(rail.kit_error("clamps_right",1)=="Raise the foot clamp lift first.","the right leg clamps handle at the empty station names that step, not \"Use the left leg clamps.\": "+rail.kit_error("clamps_right",1))
	jog("carriage+")
	expect(rail.tailstock_state()=="open","the foot clamp lift raises the open fork")
	# Revision 3.3: the rig draws whichever pallet the foot rig has, lift lugs
	# included, and none while the support is bare (pallet #1 on its rest).
	var pieces: Dictionary=holder.cradle.pieces
	var lugs: Array=pieces.keys().filter(func(id):return str(id).begins_with("PalletLug_"))
	expect(lugs.size()==4 and pieces.Pallet_toe.visual.visible and lugs.all(func(id):return pieces[id].visual.visible),"pallet #1 on the foot rig shows its plate and four lift lugs")
	carrier.pallet=false;rail.sync_pallet()
	expect(not pieces.Pallet_toe.visual.visible and pieces.Pallet_toe.body.collision_layer==0 and lugs.all(func(id):return not pieces[id].visual.visible),"the bare support shows no pallet")
	carrier.frame=Transform3D(Basis.IDENTITY,Vector3(0,0,.5));carrier.pallet=true;rail.sync_pallet()
	expect(pieces.Pallet_toe.visual.visible and pieces.Pallet_toe.body.collision_layer!=0 and holder.cradle.pallet_rids().size()==10,"pallet #2 under the right foot is the same pallet pieces, posed by the foot rig")
	carrier.frame=Transform3D.IDENTITY;rail.sync_pallet()
	expect(rail.request("next_leg").is_empty() and rail.active_assembly=="right_leg" and rail.lane=="right" and rail.release==5,"NEXT LEG switches to the right hand with the struts folded")
	# NEXT LEG moves nothing, so a save during the GRAB after it must still
	# keep the right hand as the rest, and reload as a valid rig.
	expect(rail.request("clamps").is_empty(),"GRAB on the right hand accepted");tick(2)
	var grabbing: Dictionary=game.equipment.save_capture()
	expect(rail.moving and grabbing.leg_rail.assembly=="right_leg" and grabbing.leg_rail.engaged and grabbing.leg_rail.clamps==1.0,"a save during GRAB keeps the switched hand at rest: "+str([grabbing.leg_rail.assembly,grabbing.leg_rail.engaged,grabbing.leg_rail.clamps]))
	game.equipment.apply_saved(grabbing)
	var reloaded: Array[String]=rail.validate(rail.capture())
	expect(reloaded.is_empty() and rail.active_assembly=="right_leg" and rail.engaged and rail.release==5 and not rail.moving,"the reloaded rig validates on the right hand: "+str(reloaded))
	# The stale rest such a save used to keep (the left hand, empty, with the
	# right leg on the holder): NEXT LEG refuses and changes nothing.
	var stale: Dictionary=grabbing.leg_rail.duplicate();stale.assembly="left_leg";stale.slot="left_leg";stale.engaged=false
	rail.apply(stale)
	var refused: String=rail.request("next_leg")
	expect(not refused.is_empty() and rail.active_assembly=="left_leg" and not rail.engaged and game.model.assemblies.right_leg.location=="support:leg_holder","a refused NEXT LEG leaves the hand and the legs as they were: "+refused)
	rail.apply(grabbing.leg_rail)
	clamps();expect(rail.release==0 and rail.hand()==1,"GRAB deploys the right strongback")
	var right=rail.snapshot_pose(rail._state())
	var right_beam=holder.cradle.geometry(right).filter(func(r):return r.id=="CradleBeam_R")[0]
	expect(right_beam.pose.origin.x>spec.station_x+1.5,"the right strongback grips from outboard (+x)")

	# Saves: shape 4, at-rest coordinates, old shapes rejected, validate rules.
	var saved: Dictionary=rail.capture()
	expect(saved.version==4 and saved.has("tailstock") and saved.has("headstock") and saved.has("gallery_l") and not saved.has("foot_support") and not saved.has("moving"),"shape 4 saves the tailstock, headstock and galleries: "+str(saved.keys()))
	expect(rail.validate(saved).is_empty(),"at-rest save validates: "+str(rail.validate(saved)))
	var old=saved.duplicate();old.version=3
	expect(not rail.validate(old).is_empty(),"shape 3 saves are rejected")
	var high=saved.duplicate();high.gallery_l="high"
	expect(not rail.validate(high).is_empty(),"HIGH galleries without the rolled leg are invalid")
	var gripping=saved.duplicate();gripping.headstock="gripping"
	expect(not rail.validate(gripping).is_empty(),"a gripping headstock with no leg at the station is invalid")
	game.equipment._remember_rest([rail]);var rest: Dictionary=rail.capture()
	gallery("gallery_r",0);game.equipment._remember_rest([rail]);rest=rail.capture()
	expect(rail.throw_gallery("gallery_r",1).is_empty(),"gallery lever thrown");tick(2)
	var interrupted: Dictionary=game.equipment.save_capture().leg_rail
	expect(rail.moving and interrupted==rest,"interrupted motion saves its last stop")
	rail.apply(saved)
	expect(rail.capture()==saved and not rail.moving and rail.jog.is_empty() and rail.drag.is_empty(),"at-rest save round-trips and clears transient inputs")
	finish()

func finish() -> void:
	var passed=checks.all(func(c):return c.passed)
	print("LEG_RIG_CONTROLS ","PASS " if passed else "FAIL ",checks.size()," checks")
	game.free();quit(0 if passed else 1)
