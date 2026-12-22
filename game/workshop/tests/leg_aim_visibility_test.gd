extends "res://tests/kit/harness.gd"
## The leg pages' foot-side connections can be seen and lie in free space: the
## ankle flange's washers and bolts and the shin disconnect's plug. From the
## leg build's boundary (staged save) the shared stage sequence runs that build,
## and the audit (tests/kit/aim_visibility.gd) checks each of those connections
## just before it is filled. An aim point inside any foot solid (FA- or the
## right foot's mirrored R-FA-) fails even when the sight check sees through
## it, so a foot-side change can't bury a leg aim unseen: the 08a FA-201's
## bounds box held the right leg's W-36 seats and parked plug (FA-02 Phase 2
## review, 2026-12-22). This is the left leg; leg_aim_visibility_right_test
## the right.
##
## The same run checks the leg's two ankle braces against the foot they hold:
## each brace handle's aim (the same sample) just before the stage engages it,
## then every brace piece and handle, stowed and engaged, against every foot
## mesh's triangles clipped to the piece's box grown by BRACE_MARGIN. Sized for
## FA-01, the engaged braces had sat inside the FA-02 rails and shells (phase 3
## review, 2026-12-22). The slide between those stops is not checked: it passes
## the shells' side walls (playtest checklist).
const Stages=preload("res://scripts/build_stages.gd")
const Audit=preload("res://tests/kit/aim_visibility.gd")
## The ankle flange's four washers and four bolts, and the plug.
const PER_LEG=9
const BRACE_MARGIN=.002
## A brace handle seen from under this fraction of clear viewpoints fails.
const HANDLE_SEEN=.5
const PROXY_META="assembly_render_proxy"
var game: Node
var audit: RefCounted

## The aim audit that also samples each ankle brace handle before it is engaged.
class BraceAudit extends "res://tests/kit/aim_visibility.gd":
	var handles: Dictionary={}
	func before_control(controller: Node, action: String) -> void:
		if str(controller.get("equipment_id"))!="joint_restraints" or not action.begins_with("engage:") or action.get_slice(":",2)!="ankle":return
		for entry in controller.controls():
			if entry.control_id!=action.trim_prefix("engage:"):continue
			var key: String="handle "+entry.control_id
			audit(key,entry.point,entry.allowed,entry.allow_body_hit,.065)
			handles[key]=audited[key];audited.erase(key);buried.erase(key)

func side() -> String:return "left"

func _initialize() -> void:call_deferred("run")

func run() -> void:
	var started:=Time.get_ticks_msec()
	var stage:=side()+"_leg_build";var leg:=side()+"_leg"
	game=await boot_workshop(stage)
	audit=BraceAudit.new(game,wanted)
	audit.forbidden_inside=["FA-","R-FA-"]
	var stages=Stages.new(game);stages.observer=audit
	var error: String=stages.complete(stage)
	expect(error.is_empty(),stage+" completes: "+error)
	var keys: Array=audit.audited.keys()
	expect(keys.size()==PER_LEG,"%s: its %d ankle and plug connections are audited (%d)"%[leg,PER_LEG,keys.size()])
	print(leg," ",", ".join(keys.map(func(key):return "%s %.2f"%[key.get_slice(" ",1),audit.audited[key]])))
	expect(audit.buried.is_empty(),"no %s ankle or plug aim point is buried (seen from under %d%% of clear viewpoints) or inside a foot solid: %s"%[leg,int(Audit.BURIED*100),"; ".join(audit.buried.keys().map(func(key):return key+" "+audit.buried[key]))])
	if not audit.narrow.is_empty():print("NARROW (under 15%, not failing): ",", ".join(audit.narrow))
	braces_clear(leg)
	var failed=checks.filter(func(check):return not check.passed).size()
	print("LEG_AIM_VISIBILITY_"+side().to_upper()," ","PASS " if failed==0 else "FAIL ",checks.size()," checks, %d aim points, %.1f s"%[audit.audited.size(),(Time.get_ticks_msec()-started)/1000.0])
	game.free()
	quit(1 if failed else 0)

## This leg's ankle flange or plug connection, once the structure it goes on is
## in place (hardware carries no collision, so its own prerequisites don't count).
func wanted(owner: String, sid: String) -> bool:
	if owner!=side()+"_leg" or not (sid.begins_with("ankle/") or sid=="main_input"):return false
	return game.model.slot_definition(owner,sid).get("requires",[]).all(func(id):return audit.pocket(owner,id) or not game.model.assemblies[owner].slots[id].is_empty())

## One Sutherland-Hodgman pass: the polygon's part on one side of a plane.
static func clip(polygon: Array, axis: int, limit: float, below: bool) -> Array:
	var out: Array=[]
	for i in polygon.size():
		var p: Vector3=polygon[i];var q: Vector3=polygon[i-1]
		var p_in: bool=p[axis]<=limit if below else p[axis]>=limit
		var q_in: bool=q[axis]<=limit if below else q[axis]>=limit
		if p_in!=q_in:out.append(q.lerp(p,(limit-q[axis])/(p[axis]-q[axis])))
		if p_in:out.append(p)
	return out

## The leg's ankle braces against its foot: handles seen before engaging, and
## every piece and handle clear of every foot mesh, stowed (0) and engaged (1).
## Boxes and triangles are in the brace's own frame (the leg's).
func braces_clear(leg: String) -> void:
	var braces=game.equipment.get_equipment("joint_restraints")
	var fixtures: Array=braces.fixtures.filter(func(fixture):return fixture.owner==leg and fixture.spec.key=="ankle")
	var seen: Array=audit.handles.keys().filter(func(key):return key.begins_with("handle "+leg+":"))
	print(leg," brace handles ",", ".join(seen.map(func(key):return "%s %.2f"%[key.get_slice(":",2),audit.handles[key]])))
	expect(seen.size()==2 and seen.all(func(key):return audit.handles[key]>=HANDLE_SEEN),"%s: both ankle brace handles are seen from at least %d%% of clear viewpoints before engaging"%[leg,int(HANDLE_SEEN*100)])
	var foot: String=game.model.assemblies[leg].slots.get("foot","")
	var meshes: Array=[]
	if not foot.is_empty():
		for owner in game.runtime.descendants(foot):
			if game.runtime.node(owner)==null:continue
			for mesh in game.runtime.node(owner).find_children("*","MeshInstance3D",true,false):
				if mesh.mesh!=null and not mesh.has_meta(PROXY_META) and not meshes.has(mesh):meshes.append(mesh)
	var intrusions: Array=[]
	for fixture in fixtures:
		var frame: Transform3D=fixture.node.global_transform.affine_inverse()
		var boxes: Array=[]
		for progress in [0.0,1.0]:
			var state: String="stowed" if progress==0.0 else "engaged"
			for piece in fixture.pieces:
				var at: Dictionary=braces._piece_pose(fixture,piece.spec,progress)
				boxes.append({"label":piece.spec.id+" "+state,"box":AABB(at.point-at.size/2,at.size).grow(BRACE_MARGIN)})
			var mount: Node3D=fixture.handle.get_parent()
			var turn:=Transform3D(Basis(Vector3.RIGHT,lerpf(0,PI/2,progress)),fixture.handle.position)
			boxes.append({"label":"handle "+state,"box":(mount.transform*turn*fixture.handle.mesh.get_aabb()).grow(BRACE_MARGIN)})
		var region: AABB=boxes[0].box
		for entry in boxes:region=region.merge(entry.box)
		for mesh in meshes:
			var pose: Transform3D=frame*mesh.global_transform
			if not (pose*mesh.mesh.get_aabb()).intersects(region):continue
			var hit: Dictionary={}
			for surface in mesh.mesh.get_surface_count():
				var arrays: Array=mesh.mesh.surface_get_arrays(surface)
				var vertices: PackedVector3Array=arrays[Mesh.ARRAY_VERTEX]
				var indices: PackedInt32Array=arrays[Mesh.ARRAY_INDEX]
				for t in range(0,indices.size(),3):
					var triangle: Array=[pose*vertices[indices[t]],pose*vertices[indices[t+1]],pose*vertices[indices[t+2]]]
					var bounds:=AABB(triangle[0],Vector3.ZERO).expand(triangle[1]).expand(triangle[2])
					if not bounds.intersects(region):continue
					for entry in boxes:
						if hit.has(entry.label) or not bounds.intersects(entry.box):continue
						var polygon: Array=triangle
						for axis in 3:
							if polygon.is_empty():break
							polygon=clip(clip(polygon,axis,entry.box.position[axis],false),axis,entry.box.end[axis],true)
						if not polygon.is_empty():hit[entry.label]=true
			for label in hit:intrusions.append("%s %s in %s"%[fixture.side,label,str(mesh.get_meta("component_uid",mesh.get_meta("source_uid",mesh.name)))])
	expect(fixtures.size()==2 and not meshes.is_empty() and intrusions.is_empty(),"%s: both ankle braces, stowed and engaged, clear its foot's %d meshes by %d mm: %s"%[leg,meshes.size(),int(BRACE_MARGIN*1000),"; ".join(intrusions.slice(0,8))])
