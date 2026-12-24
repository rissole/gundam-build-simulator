extends "res://tests/hip_rig_look_test.gd"
## The hip rig's supports (saddle posts, columns, jaws) stay out of the way of
## the whole hip build, from its first stage through its armour, worked by the
## shared stage runner:
## 1. the bearing, yoke and cradle travel their whole crane routes through no
##    drawn or solid piece of the rig (the crane's own sweep leaves the rig's
##    hardware out; the sockets are in hip_rig_look_test, the finished hip
##    lifted off in hip_rig_look_built_test);
## 2. just before each connection or rig control is worked, its aim point is seen
##    by the game's own rule from where a person fits: the floor or a gallery,
##    else the mobile platform. Judged again with the supports taken away: only
##    PLATFORM may need the mobile platform because of them;
## 3. the rear centre skirt, which goes in between the two columns, is accepted
##    from the floor behind the rig;
## 4. the crane lifts the finished hip off with the mobile platform left where the
##    pedestal's back washers are worked from. Jammed in on the slant, with a
##    corner between the sills, it is refused before anything moves; caught as the
##    jaws draw back, the lift stops and carries on once the platform is away.
const Aim := preload("res://tests/kit/aim_visibility.gd")
const LOADS := ["hip_bearing","hip_yaw","hip_lean"]
## The pedestal's outer back washers, worked from the mobile platform.
const PLATFORM := ["pelvis pedestal/washer_5","pelvis pedestal/washer_8"]
## The mobile platform behind the rig, pushed in until it touches: degrees, x and
## deck height. Broadside is where most of its deck reaches both back washers.
const LEFT_THERE := [90.0,3.25,.95]
const NOSE_IN := [0.0,2.75,.95]
## Its rail at the jaw bars' height.
const JAMMED := [115.0,3.25,1.395]
const IN_WAY := "Move the mobile platform away from the hip rig."
## The least the open jaws may stop short of the platform left there.
const SHORT_OF := .015
const Sweep := preload("res://scripts/motion_sweep.gd")
const SKIRT_STANDS := [Vector3(2.875,0,15.875),Vector3(3.625,0,15.875)]

class SupportAudit extends "res://tests/kit/aim_visibility.gd":
	## The geometry review's walk grid.
	const STEP := .25
	const GALLERY := 1.2
	var eyes: Array=[]
	var decks: Array=[]
	var supports: Array=[]
	var reach: float
	var capsule:=PhysicsShapeQueryParameters3D.new()
	var lift: float
	var space: PhysicsDirectSpaceState3D
	var platform_spec: Dictionary
	var box:=PhysicsShapeQueryParameters3D.new()
	var before: Dictionary={}
	var found: Dictionary={}
	var synced:=0

	func start(insert: Node) -> void:
		for body in insert.find_children("*","CollisionObject3D",true,false):supports.append([body,body.collision_layer])
		reach=game.REACH;eyes=[game.camera.position.y,.93]
		capsule.shape=game.player_collision.shape;capsule.collision_mask=game.WORLD_MASK;capsule.exclude=[game.player.get_rid()]
		lift=game.player_collision.position.y+.01
		space=game.get_world_3d().direct_space_state
		platform_spec=game.equipment.get_equipment("mobile_platform").spec
		box.shape=BoxShape3D.new();box.collision_mask=game.WORLD_MASK;box.exclude=capsule.exclude
		var heights: Array=platform_spec.heights
		for k in 5:decks.append(lerpf(heights[0],heights[1],k/4.0))

	func before_control(controller: Node, action: String) -> void:
		if not str(controller.get("equipment_id")) in ["hip_rig","module_supports"]:return
		if controller.has_method("control_action"):action=str(controller.control_action(action))
		for entry in controller.controls():
			if str(entry.get("action",""))==action:audit("control "+action,entry.get("point",entry.node.global_position),entry.get("allowed",[]),entry.get("allow_body_hit",false),.065)

	func audit_slot(owner: String, sid: String) -> void:
		if before.has(sid) and game.model.assemblies[owner].slots[sid].is_empty():before[sid].call(sid)
		super(owner,sid)

	func audit(key: String, point: Vector3, allowed: Array, body_hit: bool, depth: float) -> void:
		if found.has(key) or Vector2(point.x-3.25,point.z-13.0).length()>1.6:return
		# The stage runner moves machines and fills seats within one frame.
		var state: int=[game.model.assemblies,key if key.begins_with("control") else ""].hash()
		if state!=synced:
			synced=state
			for body in game.find_children("*","CollisionObject3D",true,false):body.force_update_transform()
		var record:={"with":places(point,allowed,body_hit,depth),"inside":inside(space,point)}
		for entry in supports:entry[0].collision_layer=0
		record.without=places(point,allowed,body_hit,depth)
		for entry in supports:entry[0].collision_layer=entry[1]
		found[key]=record

	## How many places see `point`: standing or crouched on the floor or a
	## gallery's deck, and, where none of those do, on the mobile platform's deck
	## with its base and rails clear.
	func places(point: Vector3, allowed: Array, body_hit: bool, depth: float) -> Array:
		var seen:=[0,0];var span:=ceili(reach/STEP)
		for platform in [false,true]:
			if platform and seen[0]:break
			for ix in range(-span,span+1):
				for iz in range(-span,span+1):
					var at:=Vector3((floorf(point.x/STEP)+ix+.5)*STEP,0,(floorf(point.z/STEP)+iz+.5)*STEP)
					if Vector2(at.x-point.x,at.z-point.z).length()>reach:continue
					var down:=PhysicsRayQueryParameters3D.create(at+Vector3(0,2.2,0),at-Vector3(0,.2,0),game.WORLD_MASK);down.exclude=capsule.exclude
					var ground: Dictionary=space.intersect_ray(down)
					if ground.is_empty() or not (ground.position.y<.05 or absf(ground.position.y-GALLERY)<.03) or platform and ground.position.y>.05:continue
					for deck in (decks if platform else [ground.position.y]):
						capsule.transform=Transform3D(Basis.IDENTITY,Vector3(at.x,deck+lift,at.z))
						if not space.intersect_shape(capsule,1).is_empty():continue
						for eye in eyes:
							var from:=Vector3(at.x,deck+eye,at.z)
							if from.distance_to(point)<=reach and game.targeting.can_see(point,allowed,body_hit,depth,from) and (not platform or parks(at,deck)):seen[int(platform)]+=1
		return seen

	## Whether the mobile platform fits with its deck's edge at `at`, `deck` high.
	func parks(at: Vector3, deck: float) -> bool:
		var base:=Vector2(platform_spec.size[0],platform_spec.size[1]);var top:=Vector2(platform_spec.deck_size[0],platform_spec.deck_size[1]);var shift:=(base.y-top.y)/2
		for turned in [false,true]:
			for way in [shift,-shift]:
				var clear:=true
				for part in [[base,deck,deck/2+.03],[top,1.1,deck+.6]]:
					box.shape.size=Vector3(part[0].y,part[1],part[0].x) if turned else Vector3(part[0].x,part[1],part[0].y)
					box.transform=Transform3D(Basis.IDENTITY,at+Vector3(way if turned else 0.0,part[2],0.0 if turned else way))
					if not space.intersect_shape(box,1).is_empty():clear=false;break
				if clear:return true
		return false

var platform: Node3D

func run() -> void:
	var started:=Time.get_ticks_msec()
	game=await boot_workshop("hip_frame")
	await _ready_rig()
	var audit:=SupportAudit.new(game);audit.start(supports.blockout.groups.bulky_insert_pelvis)
	expect(audit.supports.size()>10,"the supports are read (%d solids)"%audit.supports.size())
	platform=game.equipment.get_equipment("mobile_platform")
	audit.before={"rear_skirt":by_hand,"pedestal/washer_5":from_platform,"pedestal/washer_8":from_platform}
	var stages=Stages.new(game);stages.observer=audit
	for stage in ["hip_frame","hip_waist","hip_armour"]:
		if stage=="hip_waist":
			for task in LOADS:arrives(task)
		var error: String=stages.complete(stage)
		expect(error.is_empty(),stage+" completes: "+error)
		await frames(2)
	aims(audit.found)
	stages.observer=null
	platform_left(stages)
	print("HIP_RIG_CLEAR %.1f s"%((Time.get_ticks_msec()-started)/1000.0))
	_end("HIP_RIG_CLEAR")

func arrives(task: String) -> void:
	var contract: Dictionary=game.leg_layout.crane_contract(task);var uid: String=contract.uid
	var body: Node3D=game.runtime.node(uid) if game.model.assemblies.has(uid) else null
	if body==null:
		for node in game.find_children("*","CollisionObject3D",true,false):
			if str(node.get_meta("equipment_item_uid",""))==uid:body=node;break
	var robot:=triangles([body],body.global_transform,AABB(Vector3.ONE*-2,Vector3.ONE*4)) if body!=null else {"count":0}
	expect(robot.count>20,"%s: its load is read (%d triangles)"%[task,robot.count])
	if robot.count==0:return
	var groups:=drawn_groups()+solid_groups();var hits: Dictionary={};var route: Array=contract.route
	for leg in range(1,route.size()):
		var steps:=maxi(1,ceili(route[leg-1].origin.distance_to(route[leg].origin)/.02))
		for k in range(steps+1):into(groups,robot,route[leg-1].interpolate_with(route[leg],float(k)/steps),"leg %d at %.2f"%[leg,float(k)/steps],hits)
	expect(hits.is_empty(),"%s travels its whole route through nothing on the rig"%task+brief(hits))

func aims(found: Dictionary) -> void:
	var hidden: Dictionary={};var climbed: Dictionary={};var tightest: Array=[]
	for key in found:
		var r: Dictionary=found[key]
		if r.with[0]+r.with[1]==0 or r.inside.any(func(id):return str(id).begins_with("bulky_")):hidden[key]="%s of %s, inside %s"%[r.with,r.without,r.inside]
		if r.with[0]==0 and r.without[0]>0 and not key in PLATFORM:climbed[key]="%d places without the supports"%r.without[0]
		if r.without[0]>0:tightest.append([snappedf(float(r.with[0])/r.without[0],.01),key,r.with[0]])
	tightest.sort();print("HIP_RIG_CLEAR places left by the supports: ",tightest.slice(0,10))
	expect(found.size()>350,"the hip's connections and rig controls are judged (%d)"%found.size())
	expect(hidden.is_empty(),"every one is seen from where a person can stand"+brief(hidden))
	expect(climbed.is_empty(),"the supports take the floor and the galleries from none"+brief(climbed))

## `sid` in the player's hands at each of SKIRT_STANDS, walked up and aimed at
## its seat, through the game's own target and approach checks.
func by_hand(sid: String) -> void:
	var kind: String=game.model.slot_definition("pelvis",sid).accepts;var uid:=""
	for id in game.model.items:
		if game.model.items[id].kind==kind and game.model.items[id].location=="bin":uid=id;break
	var error: String="none in its bin" if uid.is_empty() else game.model.carry_item(uid)
	expect(error.is_empty(),sid+" is taken in hand: "+error)
	if not error.is_empty():return
	game.components.hold_at(uid,game.camera.global_transform)
	var body: WorkshopPart=game.components.held_body;var point: Vector3=game.components.slot_point("pelvis",sid)
	var home: Transform3D=game.player.global_transform;var pitch: Vector3=game.camera.rotation
	for stand in SKIRT_STANDS:
		game.player.global_position=stand;game.player.velocity=Vector3.ZERO
		_look(Vector3(point.x,stand.y+game.camera.position.y,point.z));game.apply_carry_intent(body,0.0)
		var held:=Transform3D(body.carry_basis,body.carry_target)
		body.freeze_mode=RigidBody3D.FREEZE_MODE_STATIC;body.global_transform=held;body.force_update_transform()
		PhysicsServer3D.body_set_state(body.get_rid(),PhysicsServer3D.BODY_STATE_TRANSFORM,held);body.freeze_mode=RigidBody3D.FREEZE_MODE_KINEMATIC
		_look(point)
		for tick in 30:game.apply_carry_intent(body,1.0/60.0)
		SolidHandling.clear_approach_cache();game.automation.refresh_target()
		var refusal: String=game.components.access(true) if str(game.target.get("sid",""))==sid else "its seat is not the target"
		expect(refusal.is_empty(),"%s goes in from the floor at (%.2f, %.2f): %s"%[sid,stand.x,stand.z,refusal])
	game.components.drop(true)
	if is_instance_valid(body):body.get_parent().remove_child(body);body.free()
	game.target={};game.player.global_transform=home;game.camera.rotation=pitch

func _look(at: Vector3) -> void:
	var direction: Vector3=at-game.camera.global_position
	game.player.rotation=Vector3(0,atan2(-direction.x,-direction.z),0)
	game.camera.rotation=Vector3(atan2(direction.y,Vector2(direction.x,direction.z).length()),0,0)

# The mobile platform -----------------------------------------------------------
## Stands the platform behind the rig at `place`, pushed in from behind until it
## touches, its deck raised; the queries that follow see it at once.
func park(place: Array) -> void:
	var turn:=Basis(Vector3.UP,deg_to_rad(place[0]));var near:=13.0;var far:=17.4
	platform.height=platform.spec.heights[0]
	_stand(Transform3D(turn,Vector3(place[1],0,far)))
	while far-near>.0005:
		var step:=maxf((near+far)/2,far-.1)
		_stand(Transform3D(turn,Vector3(place[1],0,step)))
		if _free():far=step
		else:near=step
	platform.height=place[2];_stand(Transform3D(turn,Vector3(place[1],0,far)))

func _stand(at: Transform3D) -> void:
	platform.global_transform=at;platform._pose();platform.deck.force_update_transform()
	# A kinematic body reaches the queries only after the next frame.
	var deck: RID=platform.deck.get_rid()
	PhysicsServer3D.body_set_mode(deck,PhysicsServer3D.BODY_MODE_STATIC)
	PhysicsServer3D.body_set_state(deck,PhysicsServer3D.BODY_STATE_TRANSFORM,platform.deck.global_transform)

func _free() -> bool:
	var shapes: Array[Dictionary]=[];Sweep.collect_shapes(platform,Transform3D.IDENTITY,shapes)
	var query:=PhysicsShapeQueryParameters3D.new();query.collision_mask=game.WORLD_MASK;query.exclude=platform.hardware()
	for entry in shapes:
		query.shape=entry.shape;query.transform=entry.transform
		if game.get_world_3d().direct_space_state.intersect_shape(query,4).any(func(hit):return hit.collider.name!="floorSolid"):return false
	return true

func _go_home(home: Array) -> void:
	platform.height=home[1];_stand(home[0]);PhysicsServer3D.body_set_mode(platform.deck.get_rid(),PhysicsServer3D.BODY_MODE_KINEMATIC)

## The back washer `sid` is worked from the platform at LEFT_THERE.
func from_platform(sid: String) -> void:
	var home:=[platform.global_transform,platform.height];park(LEFT_THERE)
	var point: Vector3=game.components.slot_point("pelvis",sid);var seen:=0
	for along in [-.75,-.4,0.0,.4,.75]:
		for across in [-.25,0.0,.25]:
			var eye: Vector3=platform.deck.global_transform*Vector3(across,game.camera.position.y,along)
			if eye.distance_to(point)<=game.REACH and game.targeting.can_see(point,game.components.receiving_bodies("pelvis",sid),game.components.service_access("pelvis",sid),game.components.sight_depth("pelvis",sid),eye):seen+=1
	expect(seen>=3,"%s is worked from the mobile platform behind the rig (%d of 15 places on its deck)"%[sid,seen])
	_go_home(home)

func platform_left(stages: RefCounted) -> void:
	var crane: Node=game.equipment.get_equipment("service_crane");var hip_body: Node3D=game.runtime.node("pelvis")
	var home:=[platform.global_transform,platform.height];var travel: Array=supports.spec.hip_jaw_travel
	for place in [LEFT_THERE,NOSE_IN]:
		park([place[0],place[1],JAMMED[2]])
		var gap:=0.0
		while gap<.8:
			supports.spec.hip_jaw_travel=[0,0,travel[2]+gap+.005]
			if not supports.motion_error(0.0,0.0,0.0,1.0,supports.jaws,supports.jaws).is_empty():break
			gap+=.005
		supports.spec.hip_jaw_travel=travel
		print("HIP_RIG_CLEAR platform turned %d, against the sills at z %.3f: the open jaws stop %.3f m short"%[place[0],platform.position.z,gap])
		expect(gap>=SHORT_OF and gap<.8,"the open jaws stop short of the mobile platform, turned %d (%.3f m)"%[place[0],gap])
	for key in ["yaw","lean"]:
		if not supports.locks[key]:expect(stages.command(supports,"lock:"+key).is_empty(),"the %s pin goes in"%key)
	var error: String=stages._commands(crane,["pickup","down"])
	expect(error.is_empty() and crane.task=="pelvis","the crane comes down to the finished hip: %s %s"%[crane.task,error])
	stages.supply_rig(crane,true)
	var at:=hip_body.global_position
	park(JAMMED)
	expect(crane.request("up")==IN_WAY and crane.motion.is_empty() and supports.source_release==0,"a platform jammed against the rig is refused before anything moves: "+crane.action_error("up"))
	expect(crane.ride._pickup_error()==IN_WAY,"and refused as the ridden hook comes in: "+crane.ride._pickup_error())
	expect(crane._ready_error("pelvis").is_empty(),"the hip is still the crane's next load: "+crane._ready_error("pelvis"))
	park(LEFT_THERE)
	error=crane.request("up")
	for tick in 4:crane.physics(.05)
	expect(error.is_empty() and supports.source_release>.2 and supports.source_release<.8,"left where it was used, it lets the lift start: "+error)
	park(JAMMED)
	for tick in 12:crane.physics(.05)
	expect(not crane.moving and crane.blocked_reason==IN_WAY and supports.source_release<1 and hip_body.global_position==at,"caught as the jaws draw back, the lift stops with the hip still down: "+crane.blocked_reason)
	park(LEFT_THERE)
	error=crane.request("resume")
	if error.is_empty():error=stages.settle(crane)
	expect(error.is_empty() and crane.raised and supports.source_release==1 and hip_body.global_position.y>at.y+10,"with the platform back where it was used, the lift carries on to the top: %s %.1f"%[error,hip_body.global_position.y])
	_go_home(home)
