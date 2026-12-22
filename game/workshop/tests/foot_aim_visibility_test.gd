extends "res://tests/kit/harness.gd"
## Every connection on the left foot's pages can be seen from somewhere. From
## the start of the frame stage (staged save), the shared stage sequence runs
## the four foot stages, and before each connection is filled this samples clear
## viewpoints around its aim point through the real sight check: the method of
## aim_point_audit_test (which leaves the foot out) on a coarser sample. An aim
## point buried in a neighbour's collision is seen from almost nowhere: FA-02
## Phase 1 put the F10 and F15 fasteners inside FA-104's bounds box (review,
## 2026-12-22). Geometric sight from free space only, not standing places.
const Stages=preload("res://scripts/build_stages.gd")
const FOOT_STAGES=["foot","actuator","foot_drives","foot_sole"]
## Below this fraction of clear viewpoints, the aim point fails as buried.
const BURIED=.05
const DIRECTIONS=48
const RADII=[.6,1.4]
## A viewpoint needs this much clearance, roughly a head's.
const EYE_CLEARANCE=.15
## Buried before the FA-02 switch too, and fixed by a later phase: owner slot -> reason.
const KNOWN={
	"ring FA-204__001":"FA-01 placeholder pitch-pin cap inside FA-103-L's collision; its 08a model arrives in Phase 2",
	"ring FA-204__002":"FA-01 placeholder pitch-pin cap inside FA-103-L's collision; its 08a model arrives in Phase 2",
}
var game: Node
var directions: Array[Vector3]=[]
var eye_probe:=PhysicsShapeQueryParameters3D.new()
var audited: Dictionary={}
var buried: Dictionary={}
var narrow: Array=[]

func _initialize() -> void:call_deferred("run")

func run() -> void:
	var started:=Time.get_ticks_msec()
	for i in DIRECTIONS:
		# Fibonacci sphere: even, deterministic coverage.
		var y:=1.0-2.0*(i+.5)/DIRECTIONS;var r:=sqrt(1.0-y*y);var a:=PI*(3.0-sqrt(5.0))*i
		directions.append(Vector3(cos(a)*r,y,sin(a)*r))
	var sphere:=SphereShape3D.new();sphere.radius=EYE_CLEARANCE
	eye_probe.shape=sphere
	game=await boot_workshop("foot")
	eye_probe.collision_mask=game.WORLD_MASK;eye_probe.exclude=[game.player.get_rid()]
	var stages=Stages.new(game);stages.observer=self
	for stage in FOOT_STAGES:
		var error: String=stages.complete(stage)
		expect(error.is_empty(),stage+" completes with every connection audited: "+error)
		if not error.is_empty():break
		await process_frame
	expect(audited.size()>600,"the foot pages' connections are audited (%d)"%audited.size())
	var unexpected: Array=buried.keys().filter(func(key):return not KNOWN.has(key))
	expect(unexpected.is_empty(),"no foot aim point is buried (seen from under %d%% of clear viewpoints): %s"%[int(BURIED*100),"; ".join(unexpected.map(func(key):return key+" "+buried[key]))])
	var cleared: Array=KNOWN.keys().filter(func(key):return not buried.has(key))
	expect(cleared.is_empty(),"known buried aim points that are now visible (or gone) leave KNOWN: "+str(cleared))
	if not narrow.is_empty():print("NARROW (under 15%, not failing): ",", ".join(narrow))
	var failed=checks.filter(func(check):return not check.passed).size()
	print("FOOT_AIM_VISIBILITY ","PASS " if failed==0 else "FAIL ",checks.size()," checks, %d aim points, %.1f s"%[audited.size(),(Time.get_ticks_msec()-started)/1000.0])
	game.free()
	quit(1 if failed else 0)

func before_control(_controller: Node, _action: String) -> void:pass

## The stage runner's fill, page by page in manual order: each page's
## structural parts, then its hardware, each audited in the state just before
## it goes in. Hardware carries no collision, so a batch of it never hides
## its own members. Whatever a page leaves (prerequisites on a later page) goes
## one connection at a time at the end.
func fill(owner: String, permitted: Array) -> void:
	var definition: Dictionary=game.runtime.definition(owner)
	var wanted: Array=permitted if not permitted.is_empty() else definition.slots.keys()
	var groups: Array=[]
	for page in definition.get("manual",[]):
		var slots: Array=page.get("slots",[]).filter(func(sid):return sid in wanted)
		var parts: Array=slots.filter(func(sid):return not pocket(owner,sid))
		for group in [parts,slots.filter(func(sid):return pocket(owner,sid))]:
			if not group.is_empty():groups.append(group)
	for group in groups:
		for sid in group:audit_slot(owner,sid)
		Staging.fill(game,owner,group)
	var skipped: Dictionary={}
	while true:
		var next:=""
		for sid in wanted:
			if skipped.has(sid) or not game.model.assemblies[owner].slots[sid].is_empty():continue
			var spec: Dictionary=game.model.slot_definition(owner,sid)
			if spec.has("assembly") or not spec.get("requires",[]).all(func(id):return not game.model.assemblies[owner].slots[id].is_empty()):continue
			next=sid;break
		if next.is_empty():return
		audit_slot(owner,next)
		if Staging.fill(game,owner,[next],1)==0:skipped[next]=true

func pocket(owner: String, sid: String) -> bool:
	var kind: String=str(game.model.slot_definition(owner,sid).get("accepts",""))
	return game.model.definitions.parts.has(kind) and game.model.definitions.parts[kind].get("carry_class","")=="pocket"

func audit_slot(owner: String, sid: String) -> void:
	if not game.model.assemblies[owner].slots[sid].is_empty() or game.model.slot_definition(owner,sid).has("assembly"):return
	var child_target: String=game.model.slot_definition(owner,sid).get("target_child",game.components.slot_presentation(owner,sid).get("target_child",""))
	if not child_target.is_empty() and game.model.assemblies[owner].slots.get(child_target,"").is_empty():return
	audit(owner+" "+sid,game.components.slot_point(owner,sid),game.components.receiving_bodies(owner,sid),game.components.service_access(owner,sid),game.components.sight_depth(owner,sid))

func audit(key: String, point: Vector3, allowed: Array, body_hit: bool, depth: float) -> void:
	if audited.has(key):return
	var space: PhysicsDirectSpaceState3D=game.get_world_3d().direct_space_state
	var clear:=0;var seen:=0
	for direction in directions:
		for radius in RADII:
			var eye: Vector3=point+direction*radius
			eye_probe.transform=Transform3D(Basis.IDENTITY,eye)
			if not space.intersect_shape(eye_probe,1).is_empty():continue
			clear+=1
			if game.targeting.can_see(point,allowed,body_hit,depth,eye):seen+=1
	var fraction:=float(seen)/clear if clear>0 else 0.0
	audited[key]=fraction
	if fraction<BURIED:buried[key]="%d/%d%s"%[seen,clear,inside(space,point)]
	elif fraction<.15:narrow.append("%s %d/%d"%[key,seen,clear])

## The solids enclosing the aim point: the direct sign of a buried target.
func inside(space: PhysicsDirectSpaceState3D, point: Vector3) -> String:
	var at:=PhysicsPointQueryParameters3D.new();at.position=point;at.collision_mask=game.WORLD_MASK
	var names: Array=[]
	for hit in space.intersect_point(at,4):
		var collider: Object=hit.collider
		if not collider is CollisionObject3D:continue
		var owner: Node=collider.shape_owner_get_owner(collider.shape_find_owner(hit.shape))
		names.append(str(owner.get_meta("physical_uid",owner.get_meta("source_uid",owner.name))))
	return " inside "+",".join(names) if not names.is_empty() else ""
