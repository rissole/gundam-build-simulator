extends "res://tests/kit/harness.gd"
## Expensive audit of the frame-up hip's reach: before each hip connection is
## fitted and each hip rig control used (in the state the stage runners reach),
## is its aim point within reach (2.35 m) and in sight from a place a person can
## stand: the floor, the side galleries and their stair, or the mobile
## platform's deck (base fitted on the floor, deck 0.45-2.4 m), standing or
## crouching? Geometric only: it does not walk or drive there. Washers are
## covered by their bolts. Crane rides and other machines' controls are out of scope.
const Stages=preload("res://scripts/build_stages.gd")
var game: Node
var stages: RefCounted
var stage:=""
var capsule:=PhysicsShapeQueryParameters3D.new()
var bad: Array=[]
var platform_only: Array=[]
var total:=0
var surfaces:=[0.0,1.2,1.03,.86,.69,.52,.35,.18]
func _initialize() -> void:call_deferred("run")
func run() -> void:
	game=await boot_workshop()
	stages=Stages.new(game)
	var error: String=await stages.run_to("hip_frame")
	expect(error.is_empty(),"shared sequence reaches hip_frame: "+error)
	var c:=CapsuleShape3D.new();c.radius=.26;c.height=1.7;capsule.shape=c;capsule.collision_mask=game.WORLD_MASK;capsule.exclude=[game.player.get_rid()]
	stages.observer=self
	for st in ["hip_frame","hip_waist","hip_armour"]:
		stage=st;platform_cells()
		var done: String=stages.complete(st)
		expect(done.is_empty(),st+" completes: "+done)
	stages.observer=null
	for st in ["pelvis","left_leg_build"]:expect(stages.complete(st).is_empty(),st+" completes")
	stages.observer=self
	stage="hip_cylinders_a"
	expect(stages._hip_cylinders("left").is_empty(),"batch A builds on the jig")
	for b in bad:expect(false,"reachable: "+b)
	for p in platform_only:print("HIP_REACH PLATFORM ",p)
	expect(total>250,"the audit saw the hip's work ("+str(total)+" aim points)")
	var passed=checks.all(func(check):return check.passed)
	print("HIP_REACH_AUDIT ","PASS " if passed else "FAIL ",checks.size()," checks; ",total," aim points, ",platform_only.size()," from the mobile platform only")
	game.free();quit(0 if passed else 1)
## Mobile platform deck spots (x,z,h) where its 1.6 x 3.6 base fits on the
## floor with the spot on the deck edge (either orientation), and a person fits above.
var cells: Array=[]
func platform_cells() -> void:
	cells.clear()
	var space: PhysicsDirectSpaceState3D=game.get_world_3d().direct_space_state
	var box:=BoxShape3D.new()
	var q:=PhysicsShapeQueryParameters3D.new();q.collision_mask=game.WORLD_MASK;q.exclude=[game.player.get_rid()]
	var n:=0
	for ix in range(0,27):
		for iz in range(0,32):
			var x:=-.6+ix*.3;var z:=8.6+iz*.3
			for h in [.45,.9,1.4,1.9,2.4]:
				var ok:=false
				for placement in [[Vector3(1.6,0,3.6),Vector3(.5,0,0)],[Vector3(1.6,0,3.6),Vector3(-.5,0,0)],[Vector3(3.6,0,1.6),Vector3(0,0,.5)],[Vector3(3.6,0,1.6),Vector3(0,0,-.5)]]:
					box.size=Vector3(placement[0].x,h,placement[0].z);q.shape=box
					q.transform=Transform3D(Basis.IDENTITY,Vector3(x,h/2+.03,z)+placement[1])
					if space.intersect_shape(q,1).is_empty():ok=true;break
				if not ok:continue
				capsule.transform=Transform3D(Basis.IDENTITY,Vector3(x,h+.9,z))
				if space.intersect_shape(capsule,1).is_empty():cells.append(Vector3(x,h,z));n+=1

func before_control(controller: Node, action: String) -> void:
	if controller.equipment_id!="hip_rig":return
	for entry in controller.controls().filter(func(e):return e.action==action):
		check("control "+action,entry.get("point",entry.node.global_position),entry.get("allowed",[]),entry.get("allow_body_hit",false),.065)
func fill(owner: String, permitted: Array) -> void:
	var skipped: Dictionary={}
	while true:
		var next:=""
		for sid in game.runtime.definition(owner).slots:
			if skipped.has(sid) or (not permitted.is_empty() and sid not in permitted):continue
			if not game.model.assemblies[owner].slots[sid].is_empty():continue
			var spec: Dictionary=game.model.slot_definition(owner,sid)
			if spec.has("assembly") or not spec.get("requires",[]).all(func(id):return not game.model.assemblies[owner].slots[id].is_empty()):continue
			if not game.equipment.slot_state_error(owner,sid).is_empty():continue
			next=sid;break
		if next.is_empty():return
		if not next.contains("washer"):check(owner+" "+next,game.components.slot_point(owner,next),game.components.receiving_bodies(owner,next),game.components.service_access(owner,next),game.components.sight_depth(owner,next))
		if Staging.fill(game,owner,[next],1)==0:skipped[next]=true
func check(label: String, point: Vector3, allowed: Array, body_hit: bool, depth: float) -> void:
	total+=1
	var space: PhysicsDirectSpaceState3D=game.get_world_3d().direct_space_state
	var seen:=0;var best:=99.0;var stands_n:=0;var decks_n:=0;var why:={}
	for ix in range(-8,9):
		for iz in range(-8,9):
			var x:=point.x+ix*.3;var z:=point.z+iz*.3
			var ray:=PhysicsRayQueryParameters3D.create(Vector3(x,point.y+2.5,z),Vector3(x,-.2,z),game.WORLD_MASK)
			ray.exclude=[game.player.get_rid()]
			var from_y:=point.y+2.5
			for k in 4:
				var hit: Dictionary=space.intersect_ray(ray)
				if hit.is_empty():break
				var y: float=hit.position.y
				var ok: bool=surfaces.any(func(s):return absf(s-y)<.012) and hit.normal.y>.9
				if ok:
					var stand:=Vector3(x,y,z)
					capsule.transform=Transform3D(Basis.IDENTITY,stand+Vector3(0,.88,0))
					if space.intersect_shape(capsule,1).is_empty():
						stands_n+=1
						if y>.5:decks_n+=1
						for eyeh in [1.63,.93]:
							var eye:=stand+Vector3(0,eyeh,0)
							var d:=eye.distance_to(point)
							best=minf(best,d)
							if d<=2.35:
								if game.targeting.can_see(point,allowed,body_hit,depth,eye):seen+=1
								else:
									var q:=PhysicsRayQueryParameters3D.create(eye,point,game.WORLD_MASK);q.exclude=[game.player.get_rid()]
									var h: Dictionary=space.intersect_ray(q)
									var nm:="none" if h.is_empty() else str(h.collider.get_meta("assembly_id",h.collider.name))+("/"+str(h.collider.shape_owner_get_owner(h.collider.shape_find_owner(h.shape)).get_meta("physical_uid","")) if h.collider is CollisionObject3D and not h.is_empty() else "")
									why[nm]=why.get(nm,0)+1
				ray.from=hit.position+Vector3(0,-.02,0)
	if seen==0:
		for cell in cells:
			if Vector2(cell.x-point.x,cell.z-point.z).length()>2.4:continue
			for eyeh in [1.63,.93]:
				var eye: Vector3=cell+Vector3(0,eyeh,0)
				if eye.distance_to(point)<=2.35 and game.targeting.can_see(point,allowed,body_hit,depth,eye):seen+=1
		if seen>0:platform_only.append(stage+" "+label)
	if seen==0:
		var top=why.keys();top.sort_custom(func(a,b):return why[a]>why[b])
		bad.append(stage+" "+label+" @"+str(point.snapped(Vector3.ONE*.01))+" nearest "+str(snappedf(best,.01))+" stands "+str(stands_n)+" decks "+str(decks_n)+" blockers "+str(top.slice(0,3).map(func(k):return k+"x"+str(why[k]))))
