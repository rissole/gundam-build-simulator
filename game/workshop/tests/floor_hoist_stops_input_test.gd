extends "res://tests/kit/floor_hoist_section.gd"
## What stops the floor hoist, by real input: the player under its arm, the open pit of the
## chest lift, a crate before a hanging part. A part stood on the lift's plate keeps the lift
## up, and the lift says so by its name. Supplied: the lift lowered, the crate, the block on
## the hook, and the walks between.
var chest: Node3D
var said: Array[String]=[]
var deepest:=0.0

func run() -> void:
	if not await begin("foot"):finish("FLOOR_HOIST_STOPS");return
	hoist=game.equipment.get_equipment("floor_hoist");chest=game.equipment.get_equipment("chest_lift");uid="CH-222__001"
	await frames(5)
	# The east services project past the wall steel. Test a load corner
	# and the much smaller lamp separately on the ordinary hoist path.
	for p in [Vector3(25.49,1.6,12),Vector3(25.455,2.35,11.6)]:
		var at := Transform3D(Basis.IDENTITY,p)
		expect(hoist._deep([[Vector3.ONE*.016,at]])>0 and hoist._met is MeshInstance3D,"wall fitting stops hoist")
	await under_the_arm();await open_pit();await on_the_plate();await crate()
	expect(game.model.integrity_errors().is_empty(),"the model holds")
	finish("FLOOR_HOIST_STOPS")

func watch() -> void:
	if not hoist.blocked_reason.is_empty() and not said.has(hoist.blocked_reason):said.append(hoist.blocked_reason)
	if not hoist.load_uid.is_empty() and not hoist.seated:deepest=maxf(deepest,hoist._load_depth(hoist._hang()))

func stand(at: Vector3, yaw := 0.0) -> void:
	hoist._stand(Transform3D(Basis(Vector3.UP,yaw),at));said.clear();await frames(4)
	expect(hoist._depth(hoist.global_transform)==0.0,"it stands clear: "+str(hoist._met))

## The knob reached from in front of the mast: the arm comes down no further than the player's head.
func under_the_arm() -> void:
	await stand(Vector3(-4.2,0,13.6));hoist.height=2.3;hoist._pose();await frames(3)
	var before:=hoist.to_global(Vector3(0,0,-1.15))
	await aim("lower",knob,before)
	driver.key(KEY_E);await frames(3);await mouse_by(Vector2(-20,0),12,1);await ticks(360)
	var arm: float=hoist.height+.16
	expect(arm>1.65 and arm<2.0 and hoist.lowering,"the arm stops over the player's head, at %.2f m"%arm)
	expect(said==["Step back"] and told(said[0]),"and says what to do: "+str(said))
	driver.key(KEY_E,false);await frames(5)
	expect(game.player.is_on_floor() and Vector2(game.player.global_position.x-before.x,game.player.global_position.z-before.z).length()<.05,"the player wasn't pushed")
	said.clear();await let_down(func():return hoist.height<arm-.6)
	expect(hoist.height<arm-.5 and said.is_empty(),"from behind the bar it goes on down: %.2f %s"%[hoist.height,said])

func open_pit() -> void:
	chest.height=.2;chest._pose();await frames(3)
	await stand(Vector3(chest.global_position.x,0,13.6));hoist.height=1.2;hoist._pose()
	await push(KEY_W,func():return not said.is_empty(),400)
	var edge: float=chest.global_position.z+1.57
	var wheels: float=hoist.global_position.z+hoist.AXLE
	expect(wheels>edge-.13 and wheels<edge+.06,"the front wheels stop at the pit's edge: %.2f, %.2f"%[wheels,edge])
	expect(said==["Raise the chest lift"] and told(said[0]),"and it says what to do: "+str(said))
	expect(game.manual_control_guidance._lit_entries({}).any(func(entry):return entry.controller==chest and entry.action=="up"),"the lift's Up button glows")
	var stood: float=hoist.global_position.z;said.clear()
	await push(KEY_S,func():return hoist.global_position.z>stood+.5)
	expect(hoist.global_position.z>stood+.4 and said.is_empty(),"and backs away")
	chest.height=1.0;chest._pose();await frames(3)

## A block let down and let go on the closed plate, beside the frame.
func on_the_plate() -> void:
	var place:=chest.global_position+Vector3(0,0,1.2)
	hang(place+Vector3(0,0,1.6));await stand(place+Vector3(0,0,3.15));hoist._bob=hoist.hook()+Vector3.DOWN*hoist._reach(uid);await frames(3)
	expect(hoist.load_uid==uid and not hoist.seated,"the block hangs from the hook")
	await push(KEY_W,func():return hoist.hook().z<place.z+.18)
	expect(absf(hoist._bob.z-place.z)<.12,"rolled over the plate: %.2f"%(hoist._bob.z-place.z))
	await ticks(200);await let_down(func():return hoist.seated)
	expect(hoist.seated and absf(hoist.laid[uid].origin.y-.38)<.01,"it stands on the plate")
	var out:=Vector3(1.15,0,.2)
	var spare: String=game.model.uids_at("bin").filter(func(id):return game.model.definitions.parts[game.model.items[id].kind].carry_class=="hand")[0]
	game.model.set_item_location(spare,"held")
	expect(hoist.action_error("unhook:"+uid)=="Hands full" and hoist.load_uid==uid,"with hands full it stays hooked: "+hoist.action_error("unhook:"+uid))
	game.model.set_item_location(spare,"bin")
	await unhook(hoist.laid[uid].origin*Vector3(1,0,1)+out)
	await down_refused("Use the floor hoist")
	var block: Transform3D=hoist.laid[uid];hoist.laid[uid].origin.z+=6;hoist._reconcile()
	hoist._stand(Transform3D(Basis.IDENTITY,place+Vector3(0,0,.8)));await frames(4)
	await down_refused("Move the floor hoist")
	expect(game.equipment.refusal_controls("Move the floor hoist").any(func(entry):return entry.controller==hoist and entry.action=="push"),"the push bar glows")
	hoist.laid[uid]=block;hoist._reconcile()

func down_refused(why: String) -> void:
	var button: Callable=func():return chest.pendant.global_transform*chest.RigKit.at("lift_pendant","Down").origin
	var post: Vector3=chest.to_global(chest.boom.position)*Vector3(1,0,1);var out: Vector3=(chest._rest.origin-chest.boom.position)*Vector3(1,0,1)
	await aim("down",button,post+out*2.0)
	driver.key(KEY_E);await frames(20)
	expect(told(why),"the lift's Down, pressed, says: "+game.hud.toast_label.text)
	driver.key(KEY_E,false)
	expect(chest.height==1.0 and hoist.laid[uid].origin.y>.37,"and stays up")

func hang(at: Vector3) -> void:
	hoist.height=.9;stand_part(at);hoist.load_uid=uid;hoist.seated=false;hoist._yaw=0.0;hoist._yaw_from=0.0;hoist._bob=at+Vector3.UP*.5
	game.model.set_item_location(uid,"support:floor_hoist");game.model.changed.emit();hoist._pose()

## A hanging part run at a crate: the hoist stops, the part swings up to it and never into it.
func crate() -> void:
	hoist.load_uid="";game.model.set_item_location(uid,"floor")
	var body:=StaticBody3D.new();var shape:=CollisionShape3D.new();shape.shape=BoxShape3D.new();shape.shape.size=Vector3(1.2,1.5,.6);body.add_child(shape)
	body.set_meta("player_name","crate");game.add_child(body);body.global_position=Vector3(-4.2,.75,9.6)
	hang(Vector3(-4.2,0,12.2));await stand(Vector3(-4.2,0,13.9));hoist._bob=hoist.hook()+Vector3.DOWN*hoist._reach(uid);deepest=0.0
	await push(KEY_W,func():return not said.is_empty(),500)
	await ticks(200)
	expect(said==["Blocked by the crate"] and told(said[0]),"it stops at the crate and says why: "+str(said))
	var room: float=hoist._bob.z+hoist._box(uid).position.z-9.9
	expect(room>-.01 and room<.12,"the block hangs %.3f m before it"%room)
	expect(deepest==0.0,"and never swung into it: %.4f"%deepest)
