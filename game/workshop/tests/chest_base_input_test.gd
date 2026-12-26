extends "res://tests/kit/crane_ride_check.gd"
## The chest's base on its lift, by real input: both beams (CH-101) lie on the chest's rack,
## say how they are moved, and ride onto the raised chest lift. On the first trip the
## rider gets off and on beside the rack and beside the lift, a save with the beam on
## the magnets comes back the same, the beam comes down as it lay, and Z and the lift's
## Down are tried on it; the second is flown end to end.
const RoundTrip = preload("res://tests/kit/save_roundtrip.gd")
const BEAMS := ["side_beam_1","side_beam_2"]
const SECOND := "CH-101__002"
## West of the left lift, in front of the closed gantry.
const ROUND_Z := 20.0
const FULL := "Finish the chest base before you lower the lift."
var hoist: Node3D

func run() -> void:
	if not await start("chest_base"):finish_as("CHEST_BASE_INPUT");return
	bind();hoist=game.equipment.get_equipment("chest_lift");driver=PlayerDriver.new(game)
	expect(base().location=="support:chest_beam_rack_1" and place(SECOND)=="support:chest_beam_rack_2","both beams lie on their rack")
	await racked()
	expect(page()==["chest_base",0],"in order, the manual comes to the first beam: "+str(page()))
	ends_clear(BEAMS,"chest_base")
	ways_clear(BEAMS,"chest_base")
	if not await first_beam():finish_as("CHEST_BASE_INPUT");return
	await stays_put()
	expect(page()==["chest_base",1],"then to the second: "+str(page()))
	await racked()
	if await ride_route("side_beam_2",ROUND_Z,Vector3.ZERO,0.0,[],[],second_ghost):
		var off: Vector3=game.components.slot_point("chest_base",SECOND)-game.runtime.node("chest_base").global_position
		expect(place(SECOND)=="installed" and hoist.action_error("down")==FULL,"the second beam is on, and Down waits for the rest: "+place(SECOND))
		expect(absf(off.x+1.66)<.2 and absf(off.y)<.1 and absf(off.z)<.8,"across the frame from the first: "+str(off))
		expect(crane.busy_reason("rail").is_empty(),"on the lift's keys it holds up no other machine: "+crane.busy_reason("rail"))
		await saves("both beams on the lift")
		expect(page()==["power_core",0],"the base done as far as it goes, the manual goes on to the core: "+str(page()))
	finish_as("CHEST_BASE_INPUT")

## Every beam still on the rack lies on its bearers there, once, and aimed at says how it
## goes; E does nothing.
func racked() -> void:
	ride.controls_ui.shut();await frames(2)
	var racks: Node3D=game.storage.racks
	var row: Dictionary=racks.data.places.filter(func(place):return place.number=="CH-101")[0]
	var lying: Array=racks.loads("ch-101")
	expect(lying.size()==(2 if base().location=="support:chest_beam_rack_1" else 1) and racks.stocked["ch-101"].props.all(func(prop):return not prop.visible),"the rack holds the beams that wait, once each: %d"%lying.size())
	for body in lying:
		var at: Array=row.stock[row.stock.size()-lying.size()+lying.find(body)]
		var mesh: MeshInstance3D=body.find_children("*","MeshInstance3D",true,false)[0]
		var box: AABB=mesh.global_transform*mesh.mesh.get_aabb()
		var place:=Vector3(-at[2],at[1],at[0])
		expect((box.get_center()*Vector3(1,0,1)+Vector3.UP*box.position.y).distance_to(place)<.003 and body.is_visible_in_tree(),"a beam lies on its bearers: %s, its place is %s"%[box,place])
		var stands: Transform3D=body.global_transform
		await driver.stage_aim("in the walkway before the rack",box.get_center()+Vector3.UP*.04,Vector3(-9.3,.05,place.z+.3))
		var said: String=game.hud.target_label.text if game.hud.target_panel.visible else ""
		expect(game.target.get("load")==body and said.contains("Lift the side beam with the crane."),"aimed at, it says how it goes: "+said.replace("\n"," / "))
		driver.tap(KEY_E);await frames(3)
		expect(body.global_transform.is_equal_approx(stands) and not game.model.hands_occupied(),"and hands leave it there")

## The second beam's own place on the lift shows as the first's did.
func second_ghost() -> bool:
	await frames(3)
	expect(ride.load_ghost.visible and ride.load_ghost.global_position.distance_to(ride.landing().origin)<.01 and ride.load_ghost.bounds().size.z>1.4,"the second beam's place on the lift shows: "+str(ride.load_ghost.bounds()))
	return true

func base() -> Dictionary:return game.model.assemblies.chest_base
func place(uid: String) -> String:return str(game.model.items[uid].location)
func page() -> Array:
	var step: Dictionary=game.manual_progress.tracked()
	return [str(step.get("owner","")),int(step.get("page",-1))]

func quarter(frame: Transform3D) -> float:return rad_to_deg(frame.basis.get_euler().y)

func first_beam() -> bool:
	var error: String=await teleport_to_crane()
	expect(error.is_empty() and ride.rider()!=null and crane.task=="side_beam_1","the teleporter puts the rider aboard for the first beam: "+error)
	await board();ride.controls_ui.shut();await frames(2);driver.look(ride.operate_cap.global_position);driver.tap(KEY_E);await frames(2)
	expect(ride.controls_ui.is_open,"E at the platform's controls opens them")
	var pickup: Vector3=ride._pickup_beam().origin
	if not await fly_legs([[Vector3(ride.hook.x,CRUISE,ride.hook.z),"the rise"],[Vector3(ride.hook.x,CRUISE,ROUND_Z),"the turn before the gantry"],[Vector3(pickup.x,CRUISE,ROUND_Z),"the way round the left lift"],
			[Vector3(pickup.x,CRUISE,pickup.z),"the way to the rack"],[Vector3(pickup.x,pickup.y+.5,pickup.z),"the descent to the rack"]],""):return false
	await board()
	expect(ride.ghost.visible and ride.ghost_ready,"the platform's place at the rack shows and is green")
	await hold_key(KEY_C,func():return ride.docked())
	expect(ride.docked(),"held C sets the magnets down on the first beam: "+ride.blocked_reason)
	await off_and_on("beside the rack",true)
	if not ride.docked() or not await engage(""):return false
	await hold_key(KEY_SPACE,func():return ride.phase=="fly",1500)
	expect(ride.carrying() and absf(quarter(ride.load_frame))<1,"held Space lifts it out of the rack as it lay: "+ride.blocked_reason)
	if not ride.carrying():return false
	hangs_on_magnets("over the rack")
	expect(ride.load_ghost.visible and not ride.ghost_ready,"its place on the lift shows")
	await saves("the beam in the air")
	var land: Vector3=ride.landing().origin
	var at: Vector3=ride.load_frame.origin;var high: float=maxf(at.y,land.y)
	if not await fly_legs([[Vector3(at.x,high,at.z),"the rise with the beam"],[Vector3(land.x,high,land.z),"the way to the lift"],[land,"the descent to the landing"]],""):return false
	await board()
	expect(ride.in_landing_zone() and ride.ghost_ready,"over the lift its place turns green: "+ride.lamp_state)
	hangs_on_magnets("over the lift")
	# Held C sets it down as it lay, on its magnets.
	var seen: Array[float]=[];var loose:=0.0
	game.scripted_controls[KEY_C]=true
	for i in 1500:
		await frames(1)
		if crane._installed() and crane.motion.is_empty():break
		seen.append(quarter(crane.load_body.global_transform));loose=maxf(loose,off_magnets())
	game.scripted_controls[KEY_C]=false;await frames(2)
	expect(crane._installed(),"held C lands the first beam: "+ride.blocked_reason+" "+crane.blocked_reason)
	expect(seen.all(func(turn):return absf(turn)<1) and loose<.01,"it comes down as it lay, %.3f m off its magnets at most, in %d steps"%[loose,seen.size()])
	if not crane._installed():return false
	var goal: Vector3=AssemblyRuntime.vec(crane.config.spec.receiver_pose.position)
	expect(crane.load_body.global_position.distance_to(goal)<.002 and absf(quarter(crane.load_body.global_transform))<.1 and base().location=="support:chest_lift_bed","it lies square on the frame: "+str(crane.load_body.global_position))
	driver.look(ride.magnets_cap.global_position);driver.tap(KEY_E);await frames(2)
	expect(crane.attached_count()==0,"E at the magnet switch lets the beam go: "+str(game.target.get("label","")))
	await off_and_on("beside the lift",false)
	return true

## Off the open side of the platform and back up on foot; where the deck is too high for
## that, the crane teleporter brings the player back.
func off_and_on(where: String, back_on_foot: bool) -> void:
	ride.controls_ui.shut();await frames(2)
	var deck: Vector3=ride._deck_world();var out: Vector3=deck+AssemblyRuntime.vec(ride.route().side)*1.7
	await driver.walk(Vector3(out.x,0,out.z),200,.15)
	expect(ride.rider()==null and game.player.is_on_floor() and game.player.global_position.y<.3,where+" the player steps off a deck at %.2f onto the floor: %s"%[deck.y,game.player.global_position])
	await driver.walk(deck,200,.15)
	if back_on_foot:expect(ride.rider()!=null,where+" the player steps back on: "+str(game.player.global_position))
	else:
		var error: String=await teleport_to_crane()
		expect(error.is_empty() and ride.rider()!=null,where+" the teleporter brings the player back aboard: "+error)
	await board()

## The farthest a magnet stands from over its place on the beam.
func off_magnets() -> float:
	var worst:=0.0
	for i in crane.required_ends:
		var way: Vector3=(crane.end_nodes[crane.END_IDS[i]] as Node3D).global_position-crane.load_body.global_transform*(crane.points[i] as Vector3)
		worst=maxf(worst,maxf(Vector2(way.x,way.z).length(),absf(way.y)-.1))
	return worst
func hangs_on_magnets(where: String) -> void:
	expect(off_magnets()<.01,where+" the beam hangs on its magnets: %.3f m"%off_magnets())

## A save loads the same; with the beam on the magnets it flies on.
func saves(what: String) -> void:
	var path:="user://chest-base-%d.json"%OS.get_process_id()
	var error: String=RoundTrip.Save.new(game,path).write(game.save.snapshot())
	expect(error.is_empty(),what+" saves: "+error)
	if not error.is_empty():return
	var twin: Node=await RoundTrip.boot_isolated(self,path)
	var differs: Array[String]=RoundTrip.differences(RoundTrip.state(game),RoundTrip.state(twin))
	var other: Node=twin.equipment.get_equipment("service_crane")
	expect(differs.is_empty() and other.ride.carrying()==ride.carrying() and (not ride.carrying() or other.ride.load_frame.is_equal_approx(ride.load_frame) and other.ride._move(Vector3(0,.1,0)).is_empty()),"and loads the same, a beam on the magnets free to fly on: "+"; ".join(differs).left(300))
	twin.get_parent().free();DirAccess.remove_absolute(path)

## On the frame the first beam stays: Z does nothing to it, and Down on the pendant
## says what the lift waits for.
func stays_put() -> void:
	ride.controls_ui.shut()
	var stood: Transform3D=game.runtime.node("chest_base").global_transform
	driver.tap(KEY_Z);await frames(5)
	expect(base().location=="support:chest_lift_bed" and game.runtime.node("chest_base").global_transform.is_equal_approx(stood),"Z leaves the first beam where the crane set it: "+game.hud.toast_label.text)
	var post: Vector3=hoist.to_global(hoist.boom.position)*Vector3(1,0,1)
	var button: Vector3=hoist.pendant.global_transform*hoist.RigKit.at("lift_pendant","Down").origin
	await driver.stage_aim("in front of the lift's pendant",button,post+(hoist._rest.origin-hoist.boom.position)*Vector3(1,0,1)*2.0)
	driver.look(button);await frames(3)
	var said: String=game.hud.target_label.text+" / "+game.hud.target_action_label.text if game.hud.target_panel.visible else ""
	expect(str(game.target.get("action",""))=="down" and said.contains(FULL),"Down says what it waits for: "+said)
	driver.key(KEY_E);await frames(20);driver.key(KEY_E,false);await frames(2)
	expect(hoist.height==float(hoist.data.head[1]) and not hoist.moving,"and moves nothing")
