extends "res://tests/kit/harness.gd"
## The hip may enter the gantry before or after the first leg is built (user
## decision). Real authored crane routes and order with a real model; receivers
## are controlled stubs. The leg rig's rise+ hip lamp uses the real heavy module
## rig logic, as do the chest trips, which wait for both legs at the hip.
## Mechanical evidence only; the order freedom is the user's playtest.
const Interlocks=preload("res://scripts/leg_rig_interlocks.gd")
const Layout=preload("res://scripts/hangar_layout.gd")
class Hands extends RefCounted:
	func error(_id: String) -> String:return ""
class Workshop extends "res://tests/kit/model_workshop.gd":
	var hands=Hands.new()
## Hip lock pins per leg (captive_controls group <leg>_neutral).
class Locks extends WorkshopEquipment:
	var pinned={}
	func group_ready(group: String, _data: Dictionary = {}) -> bool:return pinned.get(group,false)
class Crane extends "res://scripts/service_crane.gd":
	func _refresh() -> void:pass # visual projection only
## Accepts only its named load; every other route it serves stays refused.
class Gate extends CraneParticipant:
	var load_uid=""
	var receiving=""
	var source=""
	func receiving_error(uid: String = "", _support: String = "") -> String:return receiving if uid==load_uid else "Not this test's load."
	func source_error(_uid: String = "") -> String:return source
## Only the facts LegRigInterlocks.conditions reads; the hip lamp ignores them.
class Rail extends RefCounted:
	var game: Node
	var spec={"station_x":0.0,"bay_z":0.0}
	var active_assembly="left_leg"
	var foot_support=0.0;var roll_deg=0.0;var roll_height_m=0.0;var index_x=0.0
	var tilt_deg=0.0;var rise_m=0.0;var release=0;var travel_z=0.0;var engaged=false
	const EPS=.001
	func _carrying() -> bool:return true
	func at_station() -> bool:return true
	func on_table() -> bool:return true
	func _lane_x() -> float:return 0.0
	func _lift_max() -> float:return 1.0
	func _detent_label(_x: float) -> String:return "left hip"

func _initialize() -> void:call_deferred("run")

func gate(game: Node, id: String, uid: String) -> Gate:
	var result:=Gate.new();result.equipment_id=id;result.load_uid=uid;game.add_child(result);game.equipment.register(result)
	return result

func routes(game: Node, hip: Gate, foot: Gate) -> void:
	var crane:=Crane.new();game.add_child(crane);crane.game=game
	crane.tasks=Layout.layout().crane.tasks
	crane.task="pelvis";crane.uid="pelvis";crane.config={"spec":crane.tasks.pelvis}
	crane.station="park";crane.raised=true
	crane.END_IDS=["a","b"];crane.endpoints={"a":{"state":"stowed","point":""},"b":{"state":"stowed","point":""}}
	expect(game.model.assemblies.pelvis.location=="support:bulky_fixture" and game.model.assemblies.foot.location=="support:foot_store","fresh hip waits on the heavy module rig and the foot in its bay")
	# The hip is not ready (pins out): the leg's first load is offered, not held up.
	hip.source="Insert both waist lock pins first."
	expect(crane.next_route()=="foot" and crane.next_hint().is_empty(),"leg first: the foot is offered while the hip waits on its rig, got "+crane.next_route())
	expect(crane.menu_options().map(func(o):return o.action)==["pickup"] and crane.action_error("pickup").is_empty(),"the console offers the foot pickup: "+crane.action_error("pickup"))
	# Nothing ready: the first waiting load is named and says why.
	foot.receiving="Return the empty foot rig to dispatch first."
	expect(crane.next_route()=="pelvis" and crane.next_hint()==hip.source,"with no load ready the first waiting load explains itself: "+crane.next_route()+" "+crane.next_hint())
	# Both ready: the authored order decides.
	foot.receiving="";hip.source=""
	expect(crane.next_route()=="pelvis","both ready: the authored order offers the hip first")
	# The crane keeps the load it went to collect.
	crane.task="foot";crane.config={"spec":crane.tasks.foot};crane.uid="foot";crane.station="source"
	expect(crane.next_route()=="foot","over the foot, the crane keeps the foot although the hip became ready")
	crane.station="park"
	expect(crane.next_route()=="pelvis","parked again, the order offers the hip")
	# The leg proceeds past the foot while the hip still waits.
	hip.source="Insert both waist lock pins first."
	expect(game.model.transfer_supported_assembly("foot","foot_store","crane_rigging").is_empty() and game.model.transfer_supported_assembly("foot","crane_rigging","foot_carrier").is_empty(),"the foot is delivered to its carrier")
	expect(crane._ready_error("shin").contains("foot") and crane.next_route()=="pelvis" and crane.next_hint()==hip.source,"the shin waits for the fitted foot; with nothing ready the hip is named: "+crane.next_route()+" "+crane.next_hint())
	game.model.assemblies.left_leg.slots.foot="foot"
	expect(crane.next_route()=="shin" and crane.next_hint().is_empty(),"with the foot fitted the shin is offered before the hip is delivered")
	game.model.assemblies.left_leg.slots.foot=""
	deadlock(game,crane)

## An order that lists a load before the one it needs must not stall the crane.
func deadlock(game: Node, crane: Node) -> void:
	var order: Array=Layout.layout().crane.order
	var authored: Array=order.duplicate()
	order.clear();order.append_array(["shin","foot"]+authored.filter(func(key):return key not in ["shin","foot"]))
	expect(game.model.transfer_supported_assembly("foot","foot_carrier","crane_rigging").is_empty() and game.model.transfer_supported_assembly("foot","crane_rigging","foot_store").is_empty(),"the foot back in its bay")
	expect(crane._waiting("shin") and not crane._ready_error("shin").is_empty(),"the earlier-ordered shin is blocked by the unfitted foot")
	expect(crane.next_route()=="foot","the later-ordered ready foot is offered instead of stalling on the shin, got "+crane.next_route())
	order.clear();order.append_array(authored)

func hip_lamp(game: Node) -> void:
	var gantry=preload("res://scripts/module_supports.gd").new()
	gantry.game=game;gantry.spec=Layout.layout().workshop.bulky_fixture;gantry.equipment_id="module_supports"
	game.add_child(gantry);game.equipment.register(gantry)
	var rail:=Rail.new();rail.game=game
	var hip=func() -> Dictionary:return Interlocks.conditions(rail).hip
	expect(Interlocks.needs(rail,"rise+").any(func(item):return item.label=="HIP GANTRY SECURED"),"rise+ with a leg needs the hip lamp")
	# Hip mid-build, clamped on the heavy module rig with its pins in.
	gantry.locks={"yaw":true,"lean":true};gantry.source_release=0.0
	expect(game.model.assemblies.pelvis.location=="support:bulky_fixture" and gantry.support_secured(),"the hip is clamped on the heavy module rig")
	expect(not hip.call().ok,"HIP GANTRY SECURED stays off while the hip is on the heavy module rig")
	expect(hip.call().refusal=="Secure the hip assembly on the gantry first.","the refusal stays one short reason")
	expect(game.model.transfer_supported_assembly("pelvis","bulky_fixture","crane_rigging").is_empty() and game.model.transfer_supported_assembly("pelvis","crane_rigging","pelvis_gantry").is_empty(),"the hip lands on the gantry bearings")
	expect(not hip.call().ok,"seated with open jaws the hip is not secured")
	for i in gantry.jaws.size():gantry.jaws[i]=0.0
	gantry.locks={"yaw":true,"lean":false}
	expect(not hip.call().ok,"one waist pin out keeps the lamp off")
	gantry.locks={"yaw":true,"lean":true}
	expect(hip.call().ok,"seated, jaws closed and both pins in: HIP GANTRY SECURED")
	legs_first(game,gantry)

## The chest trips and the chest inserts wait until both legs are mounted and
## secured at the hip: hip retention milestone and hip lock pins per leg.
func legs_first(game: Node, gantry: Node) -> void:
	var locks:=Locks.new();locks.equipment_id="captive_controls";game.add_child(locks);game.equipment.register(locks)
	var crane:=Crane.new();crane.equipment_id="service_crane";game.add_child(crane);crane.game=game
	crane.tasks=Layout.layout().crane.tasks;crane.task="pelvis";crane.uid="pelvis";crane.config={"spec":crane.tasks.pelvis}
	crane.END_IDS=["a","b"];crane.endpoints={"a":{"state":"stowed","point":""},"b":{"state":"stowed","point":""}}
	game.equipment.register(crane)
	var refusal: String=gantry.LEGS_FIRST
	var refused=func(label: String) -> void:
		expect(gantry.receiving_error("chest","bulky_fixture")==refusal and gantry.receiving_error("chest","")==refusal,label+": both chest trips refused")
		expect(gantry.action_error("template:chest")==refusal,label+": chest inserts refused")
		expect(crane._ready_error("chest_store")==refusal and crane._ready_error("chest")==refusal,label+": the crane does not offer the chest")
	refused.call("no legs")
	var pelvis: Dictionary=game.model.assemblies.pelvis
	var milestones: Dictionary=game.runtime.definition("pelvis").milestones
	for sid in milestones.left_leg_secured:pelvis.slots[sid]="supplied"
	locks.pinned["left_leg_neutral"]=true
	refused.call("left leg secured only")
	for sid in milestones.right_leg_secured:pelvis.slots[sid]="supplied"
	refused.call("both legs retained, right hip lock pins out")
	locks.pinned["right_leg_neutral"]=true
	expect(gantry.legs_secured(),"both legs mounted, retained and pinned at the hip")
	expect(gantry.action_error("template:chest").is_empty(),"chest inserts can be fitted once both legs are secured: "+gantry.action_error("template:chest"))
	expect(gantry.receiving_error("chest","bulky_fixture")!=refusal and gantry.receiving_error("chest","").is_empty(),"the chest trips follow their own rules once both legs are secured")
	for sid in milestones.right_leg_secured:pelvis.slots[sid]=""
	locks.pinned["right_leg_neutral"]=false

func run() -> void:
	var game=Workshop.new();root.add_child(game)
	expect(game.setup().is_empty(),"authored stock configures")
	var hip:=gate(game,"module_supports","pelvis");var foot:=gate(game,"foot_carrier","foot");gate(game,"leg_rail","LG-100__001")
	routes(game,hip,foot)
	game.free()
	game=Workshop.new();root.add_child(game)
	expect(game.setup().is_empty(),"fresh stock for the hip lamp")
	hip_lamp(game)
	var passed=checks.all(func(c):return c.passed)
	print("HIP_ORDER_FREEDOM ","PASS " if passed else "FAIL ",checks.size()," checks")
	game.free();quit(0 if passed else 1)
