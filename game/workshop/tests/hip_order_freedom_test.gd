extends "res://tests/kit/harness.gd"
## The hip may enter the gantry before or after the first leg is built (user
## decision). Real authored crane routes and order with a real model; receivers
## are controlled stubs. The leg rig's rise+ hip lamp uses the real heavy module
## rig logic, as does the built chest's trip, which waits for both legs at the hip.
## Mechanical evidence only; the order freedom is the user's playtest.
const Interlocks=preload("res://scripts/leg_rig_interlocks.gd")
const Layout=preload("res://scripts/hangar_layout.gd")
const HIP_TRIPS=["socket_l","socket_r","hip_bearing","hip_yaw","hip_lean"]
class Hands extends RefCounted:
	func error(_id: String) -> String:return ""
class Workshop extends "res://tests/kit/model_workshop.gd":
	var hands=Hands.new()
## Hip lock pins per leg (captive_controls group <leg>_neutral).
class Locks extends WorkshopEquipment:
	var pinned={}
	func group_ready(group: String, _data: Dictionary = {}) -> bool:return pinned.get(group,false)
class Crane extends "res://scripts/service_crane.gd":
	var choices := 0
	func _refresh() -> void:pass # visual projection only
	func _choose_route() -> String:
		choices += 1
		return super()
## Accepts only its named load; every other route it serves stays refused.
class Gate extends CraneParticipant:
	var load_uid=""
	var receiving=""
	var source=""
	## Later loads this receiver also accepts at once (the order must hold them back).
	var also: Array=[]
	func receiving_error(uid: String = "", _support: String = "") -> String:
		if uid in also:return ""
		return receiving if uid==load_uid else "Not this test's load."
	func source_error(_uid: String = "") -> String:return source
## Only the facts LegRigInterlocks.conditions reads; the hip lamp ignores them.
class Rail extends RefCounted:
	var game: Node
	var spec={"station_x":0.0,"bay_z":0.0}
	var active_assembly="left_leg"
	var roll_deg=0.0;var roll_height_m=0.0;var index_x=0.0;var lane="left"
	var tilt_deg=0.0;var rise_m=0.0;var release=0;var travel_z=0.0;var engaged=false
	var gallery_l=0.0;var gallery_r=1.0
	const EPS=.001
	func _carrying() -> bool:return true
	func _loaded() -> bool:return true
	func _leg_at_station() -> bool:return false
	func _heads_gripping() -> bool:return false
	func _heads_parked() -> bool:return true
	func gripping_refusal() -> String:return "Close the hip clamp"
	func parked_refusal() -> String:return ""
	func tower_next() -> String:return "Lower the tower"
	func lower_next() -> String:return ""
	func walkways_down() -> String:return "Lower the walkways"
	func stow(side: String) -> String:return "Stow the "+side+" walkway"
	func ask(_way: Variant,words: String) -> String:return words
	func _carrier_clear() -> bool:return true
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
	# The frame-up hip's rig trips (sockets, bearing, yoke, cradle) open the same
	# group; this test starts once they have left their sources, with the built
	# hip waiting for its delivery (hip_build_drive_test runs the rig trips).
	for trip in HIP_TRIPS:place_load(game.model,crane.tasks[trip].load_uid,"held")
	crane.task="pelvis";crane.uid="pelvis";crane.config={"spec":crane.tasks.pelvis}
	crane.station="park";crane.raised=true
	crane.END_IDS=["a","b"];crane.endpoints={"a":{"state":"stowed","point":""},"b":{"state":"stowed","point":""}}
	expect(game.model.assemblies.pelvis.location=="support:bulky_fixture" and game.model.items["FA-103__001"].location=="support:foot_cradle_pad","fresh hip waits on the heavy module rig and the ankle cradle on its bay pad")
	# The foot frame is built up to the cradle step (stand-in identities).
	for sid in game.model.slot_definition("foot","FA-103__001").get("requires",[]):game.model.assemblies.foot.slots[sid]="frame"
	# The hip is not ready (pins out): the leg's first load (the foot's ankle cradle) is offered, not held up.
	hip.source="Waist lock pins first"
	expect(crane.next_route()=="foot_cradle" and crane._ready_error(crane.next_route()).is_empty(),"leg first: the cradle is offered while the hip waits on its rig, got "+crane.next_route())
	expect(crane.action_error("pickup").is_empty(),"the crane can go to the cradle: "+crane.action_error("pickup"))
	# Nothing ready: the first waiting load is named and says why.
	foot.receiving="Close the rear clamps"
	expect(crane.next_route()=="pelvis" and crane._ready_error(crane.next_route())==hip.source,"with no load ready the first waiting load explains itself: "+crane.next_route()+" "+crane._ready_error(crane.next_route()))
	# Both ready: the authored order decides.
	foot.receiving="";hip.source=""
	expect(crane.next_route()=="pelvis","both ready: the authored order offers the hip first")
	# The crane keeps the load it went to collect.
	crane.task="foot_cradle";crane.config={"spec":crane.tasks.foot_cradle};crane.uid="FA-103__001";crane.station="source"
	expect(crane.next_route()=="foot_cradle","over the cradle, the crane keeps the cradle although the hip became ready")
	# Travelling to it (the console pickup parks the station while it moves) and
	# flying a ridden hook to it keep it too.
	crane.station="park";crane.motion="go:source"
	expect(crane.next_route()=="foot_cradle","travelling to the cradle, the crane keeps the cradle")
	var ride=preload("res://scripts/crane_ride.gd").new();ride.crane=crane
	var layout: Dictionary=Layout.layout();ride.spec=ride.resolve(layout.crane,layout.workshop)
	expect(ride.route()==ride.spec.routes.foot_cradle,"while the crane travels, the platform keeps the cradle's ride data")
	crane.motion="";ride.phase="fly"
	ride._match_rig()
	expect(crane.task=="foot_cradle" and ride.route()==ride.spec.routes.foot_cradle,"a ridden flight keeps the cradle although the hip became ready")
	ride.phase=""
	expect(crane.next_route()=="pelvis" and ride.route()==ride.spec.routes.pelvis,"parked again, the order offers the hip")
	ride.free()
	memo(crane)
	# The leg proceeds past the cradle while the hip still waits.
	hip.source="Waist lock pins first"
	expect(game.model.transfer_supported_item("FA-103__001","foot_cradle_pad","crane_rigging").is_empty() and game.model.install_supported("foot","FA-103__001","FA-103__001","crane_rigging").ok,"the cradle is delivered into the foot frame")
	expect(crane._ready_error("shin").containsn("foot") and crane.next_route()=="pelvis" and crane._ready_error(crane.next_route())==hip.source,"the shin waits for the fitted foot; with nothing ready the hip is named: "+crane.next_route()+" "+crane._ready_error(crane.next_route()))
	game.model.assemblies.left_leg.slots.foot="foot"
	expect(crane.next_route()=="shin" and crane._ready_error(crane.next_route()).is_empty(),"with the foot fitted the shin is offered before the hip is delivered")
	game.model.assemblies.left_leg.slots.foot=""
	order_gate(game,crane,hip,foot)

## Only the hip and the first leg's trips go in any order; every later trip
## still waits its turn in crane.order, even when its receiver would accept.
func order_gate(game: Node, crane: Node, hip: Gate, foot: Gate) -> void:
	var order: Array=Layout.layout().crane.order
	expect(order[0] is Array and order[0]==HIP_TRIPS+["pelvis","foot_cradle","shin","fork","spar","engine_cradle","upper_engine","lower_engine","inner_cheek","inner_shell","outer_shell","shroud","outer_cheek","rear_inner_plate","rear_outer_plate","front_plate"] and order.slice(1).all(func(step):return step is String),"one group (hip rig trips, hip and first leg), then single steps")
	expect(game.model.transfer_supported_assembly("pelvis","bulky_fixture","crane_rigging").is_empty() and game.model.transfer_supported_assembly("pelvis","crane_rigging","pelvis_gantry").is_empty(),"the hip is on the gantry")
	hip.source=""
	hip.also=["head_baseplate"]
	gate(game,"core_guide","power_core");var carrier:=gate(game,"foot_carrier","");carrier.also=["right_foot"]
	var cassette:=gate(game,"arm_cassette","arm_cassette")
	expect(crane._ready_error("core").is_empty() and crane._ready_error("head_baseplate_to_fixture").is_empty() and crane._ready_error("cassette").is_empty() and crane._ready_error("right_foot").is_empty(),"later trips whose receivers accept are ready")
	expect(crane.next_route()=="shin" and crane._ready_error(crane.next_route()).containsn("foot"),"the shin, waiting for its fitted foot, still holds them back: "+crane.next_route()+" "+crane._ready_error(crane.next_route()))
	hip.also=[];carrier.also=[]

## A console refresh or ride tick asks several times and gets one answer; a
## command in between asks again.
func memo(crane: Node) -> void:
	crane.choices=0
	for i in 5:crane.next_route()
	expect(crane.choices==5,"outside a shared scope every call chooses afresh")
	crane.choices=0
	var answers: Array=crane.with_route_memo(func():
		var seen: Array=[]
		for i in 5:seen.append(crane.next_route())
		crane.request("stop")
		seen.append(crane.next_route())
		return seen)
	expect(crane.choices==2 and answers.all(func(a):return a==answers[0]),"one choice per scope, and again after a command: "+str(crane.choices))
	crane.choices=0;crane.next_route()
	expect(crane.choices==1,"the scope closes with its answer")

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
	expect(hip.call().refusal=="Secure the hip","the refusal stays one short reason")
	expect(game.model.transfer_supported_assembly("pelvis","bulky_fixture","crane_rigging").is_empty() and game.model.transfer_supported_assembly("pelvis","crane_rigging","pelvis_gantry").is_empty(),"the hip lands on the gantry bearings")
	expect(not hip.call().ok,"seated with open jaws the hip is not secured")
	for i in gantry.jaws.size():gantry.jaws[i]=0.0
	gantry.locks={"yaw":true,"lean":false}
	expect(not hip.call().ok,"one waist pin out keeps the lamp off")
	gantry.locks={"yaw":true,"lean":true}
	expect(hip.call().ok,"seated, jaws closed and both pins in: HIP GANTRY SECURED")
	legs_first(game,gantry)

## The built chest flies from its lift straight to the waist. That trip waits until
## both legs are mounted and secured at the hip: hip retention milestone and hip
## lock pins per leg. The core's inserts wait for the chest in turn.
func legs_first(game: Node, gantry: Node) -> void:
	var locks:=Locks.new();locks.equipment_id="captive_controls";game.add_child(locks);game.equipment.register(locks)
	var crane:=Crane.new();crane.equipment_id="service_crane";game.add_child(crane);crane.game=game
	crane.tasks=Layout.layout().crane.tasks;crane.task="pelvis";crane.uid="pelvis";crane.config={"spec":crane.tasks.pelvis}
	crane.END_IDS=["a","b"];crane.endpoints={"a":{"state":"stowed","point":""},"b":{"state":"stowed","point":""}}
	game.equipment.register(crane)
	gate(game,"chest_lift","chest_base")
	var chest: String=crane.tasks.chest.load_uid
	expect(chest=="chest_base" and crane.tasks.chest.source_equipment=="chest_lift" and crane.tasks.chest.receiver_equipment=="module_supports","the chest's one trip goes from its lift to the waist")
	var refusal: String=gantry.LEGS_FIRST
	var refused=func(label: String) -> void:
		expect(gantry.start_error(chest)==refusal,label+": starting the chest trip is refused")
		expect(gantry.receiving_error(chest,"")!=refusal,label+": a chest already lifted can still be set down")
		expect(crane._ready_error("chest")==refusal,label+": the crane does not offer the chest")
		expect(gantry.action_error("template:core")==gantry.CHEST_FIRST,label+": the core's inserts wait for the chest")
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
	expect(gantry.start_error(chest).is_empty(),"the chest trip may start once both legs are secured: "+gantry.start_error(chest))
	expect(crane._ready_error("chest").is_empty(),"the crane offers the chest once both legs are secured: "+crane._ready_error("chest"))
	expect(gantry.action_error("template:core")==gantry.CHEST_FIRST,"the core's inserts still wait for the chest")
	for sid in milestones.chest_secured:pelvis.slots[sid]="supplied"
	expect(gantry.order_error("core").is_empty(),"the core's inserts may go in once the chest is bolted down")
	for sid in milestones.chest_secured:pelvis.slots[sid]=""
	for sid in milestones.right_leg_secured:pelvis.slots[sid]=""
	locks.pinned["right_leg_neutral"]=false

func run() -> void:
	var game=Workshop.new();root.add_child(game)
	expect(game.setup().is_empty(),"authored stock configures")
	var hip:=gate(game,"module_supports","pelvis");var foot:=gate(game,"foot_jig","FA-103__001");gate(game,"leg_rail","LG-100__001")
	routes(game,hip,foot)
	game.free()
	game=Workshop.new();root.add_child(game)
	expect(game.setup().is_empty(),"fresh stock for the hip lamp")
	hip_lamp(game)
	var passed=checks.all(func(c):return c.passed)
	print("HIP_ORDER_FREEDOM ","PASS " if passed else "FAIL ",checks.size()," checks")
	game.free();quit(0 if passed else 1)
