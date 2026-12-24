extends "res://tests/kit/harness.gd"
## The left leg's armour parts as data and geometry, without a workshop:
## - every plate goes on only once what holds it is fastened, its washers wait
##   for it and its bolts for their washers, and docking waits for all of it;
## - a plate never covers a bolt that is still to be fitted;
## - each plate's own path, from its approach to its seat, clears the beam, the
##   fork and the armour already on (triangles against triangles, both ways);
## - every armour part shows its accepted model on the left leg, and the left
##   leg's attachment no longer draws it, while the right leg's still does.
const Content=preload("res://scripts/workshop_content.gd")
const Models=preload("res://scripts/visual_models.gd")
const OWNER="left_leg"
const SOURCES=["thigh-armour-left","knee-left","spar-left"]
## Plate -> the path back out from its seat, as straight legs. The stays come
## in level from their side by hand; the plate lands beside the leg (task
## inner_cheek's approach) after coming down from above. The rear stays go on
## from behind the hanging leg (leg_armour_gantry_test has their surroundings).
const PATHS={"outer_stay":[Vector3(-.6,0,0)],"inner_stay":[Vector3(.6,0,0)],"inner_cheek":[Vector3(.35,0,0),Vector3(0,0,-2.0)],
	"rear_outer_stay":[Vector3(0,0,.5)],"rear_inner_stay":[Vector3(0,0,.5)],
	"outer_cover":[Vector3(-.5,0,0)],"inner_cover":[Vector3(.5,0,0)],"outer_guard":[Vector3(-.5,0,0)],"inner_guard":[Vector3(.5,0,0)],"kneecap_bracket":[Vector3(0,0,-.6)],
	"collar_1":[Vector3(.5,0,0)],"collar_2":[Vector3(-.5,0,0)],"outer_lug":[Vector3(-.5,0,0)],"inner_lug":[Vector3(.5,0,0)],
	"outer_stop":[Vector3(-.5,0,0)],"inner_stop":[Vector3(.5,0,0)],
	"outer_cheek":[Vector3(-.5,0,0),Vector3(0,3.0,0)],"rear_inner_plate":[Vector3(0,0,.5),Vector3(0,3.0,0)],"rear_outer_plate":[Vector3(0,0,.5),Vector3(.5,0,0),Vector3(0,3.0,0)]}
## A plate rests on its stay: its last few millimetres are contact.
const REST=.006
## How far a driver needs in front of a bolt head.
const DRIVER=.5
var slots: Dictionary
var nodes: Dictionary
var registry: Dictionary
var trees: Dictionary={}

func _initialize() -> void:
	var started:=Time.get_ticks_msec()
	var loaded: Dictionary=Content.load_workshop()
	var definition: Dictionary=loaded.data.assemblies[OWNER]
	var armour: Dictionary=JSON.parse_string(FileAccess.get_file_as_string(Content.LEG_ARMOUR))
	registry=JSON.parse_string(FileAccess.get_file_as_string("res://assets/robot-look/visual-models.json"))
	for source in SOURCES:nodes.merge(Models.source_nodes(registry,source))
	slots=definition.slots
	var added: Dictionary=armour.assembly_patches[OWNER].add_slots
	order(loaded,definition,added)
	models(added)
	for sid in PATHS:path(sid)
	for sid in PATHS:covers(sid,added)
	# The check sees a clash: pushed on past its seat, the plate meets its stay.
	expect(crosses(plate("inner_cheek"),plate("inner_stay"),Vector3.ZERO,Vector3(-.3,0,0))>0,"a plate pushed through its stay is caught")
	var failed: int=checks.filter(func(check):return not check.passed).size()
	print("LEG_ARMOUR ","PASS " if failed==0 else "FAIL ",checks.size()," checks, %.1f s"%[(Time.get_ticks_msec()-started)/1000.0])
	quit(1 if failed else 0)

func needs(sid: String) -> Dictionary:
	var found: Dictionary={}
	for id in slots[sid].get("requires",[]):
		found[id]=true
		found.merge(needs(id))
	return found

## Fits the armour in every order the model allows, refusing each part until
## its own prerequisites are in.
func order(loaded: Dictionary, definition: Dictionary, added: Dictionary) -> void:
	var model:=AssemblyModel.new()
	var errors: Array=model.configure(loaded.data,loaded.scenario)
	expect(errors.is_empty(),"the armoured workshop configures: "+str(errors))
	expect(PATHS.keys().all(func(sid):return added.has(sid)) and added.keys().all(func(sid):return sid.get_slice("/",0) in PATHS),"every armour plate has a path here: "+str(added.keys()))
	for sid in PATHS:
		if sid.ends_with("_stop"):expect(needs(sid).has("cap/screw_1") and needs(sid).has("cap/screw_2") and not needs(sid).has("spar"),sid+" waits for the axle's cap, not for the beam")
		else:expect(needs(sid).has("spar") and needs(sid).has("fork/bolt_4"),sid+" waits for the bolted upper-leg beam")
		for other in added:
			if not other.begins_with(sid+"/"):continue
			expect(needs(other).has(sid) and (not other.contains("/bolt_") or needs(other).has(other.replace("bolt_","washer_"))),other+" goes in after its plate, and a washer before its bolt")
	expect(needs("inner_cheek").has("inner_stay/bolt_1") and needs("inner_cheek").has("inner_stay/bolt_2"),"the inner plate waits for its stay's bolts")
	for n in [1,2]:
		expect(needs("collar_%d/washer_1"%n).has("collar_1") and needs("collar_%d/washer_1"%n).has("collar_2"),"the collar's bolts wait for both halves")
		expect(needs("outer_stay").has("outer_lug/bolt_%d"%n) and needs("inner_stay").has("inner_lug/bolt_%d"%n),"a stay waits for the lug bolts it covers")
	var docked: Array=added.keys().filter(func(sid):return added[sid].get("access_policy","")=="mounted")
	expect(added.keys().all(func(sid):return sid in definition.milestones.structural_ready or sid in docked),"the leg isn't ready to dock without its armour")
	expect(docked.size()==definition.milestones.gantry_armour.size() and docked.all(func(sid):return sid in definition.milestones.gantry_armour and not sid in definition.milestones.structural_ready and added[sid].has("requires_state")),"and docks without the plates that wait for the gantry: "+str(docked))
	var uids: Dictionary={}
	for sid in added:uids[sid]=added[sid].pose_source
	for sid in added:
		var refused: String=model.placement_error(OWNER,sid,uids[sid])
		expect(not refused.is_empty(),sid+" is refused on a bare leg")

func models(added: Dictionary) -> void:
	var left: Array=[];var right: Array=[]
	for entry in registry.attachments:
		if not entry.source in SOURCES:continue
		var names: Array=entry.get("nodes",nodes.keys())
		if entry.assembly==OWNER:left+=names
		else:right+=names
	# The right beam still draws its own hip end (DRAWN_WITH, author_visual_models.py).
	right+=registry.instances["R-LG-120__001"].with;left+=registry.instances["LG-120__001"].with
	for sid in added:
		var shown: Dictionary=registry.instances.get(added[sid].pose_source,{})
		expect(shown.get("source","") in SOURCES and not shown.get("node","") in left,sid+" is drawn by its own part, not the left leg's attachment")
		expect(shown.get("node","") in right,sid+"'s model still shows on the right leg, not built yet")

## A mesh as {vertices in leg space, triangle tree, pose}.
func shape(id: String, mesh: Mesh, pose: Transform3D) -> Dictionary:
	if not trees.has(id):
		var seen: Dictionary={}
		for vertex in mesh.get_faces():seen[pose*vertex]=true
		trees[id]={"points":seen.keys(),"tree":mesh.generate_triangle_mesh(),"into":pose.affine_inverse()}
	return trees[id]

func plate(sid: String) -> Dictionary:
	var node: Dictionary=nodes[registry.instances[slots[sid].pose_source].node]
	return shape(sid,node.mesh,node.transform)

## Whether `moving`, carried from offset `a` to offset `b`, passes through
## `still`: every corner of each against the other's triangles.
func crosses(moving: Dictionary, still: Dictionary, a: Vector3, b: Vector3) -> int:
	var hits:=0
	for point in moving.points:
		if not still.tree.intersect_segment(still.into*(point+a),still.into*(point+b)).is_empty():hits+=1
	for point in still.points:
		if not moving.tree.intersect_segment(moving.into*(point-a),moving.into*(point-b)).is_empty():hits+=1
	return hits

func path(sid: String) -> void:
	var moving:=plate(sid)
	var still: Dictionary={}
	for uid in ["LG-110__001","LG-120__001"]:
		var entry: Dictionary=registry.instances[uid]
		var model:=Models.model_node(registry,entry.source,entry.node,entry.get("with",[]))
		still[uid]=shape(uid,model.mesh,model.transform)
	for other in PATHS:
		if other!=sid and (needs(sid).has(other) or not needs(other).has(sid)):still[other]=plate(other)
	var at:=Vector3.ZERO;var first:=true
	for leg in PATHS[sid]:
		var from: Vector3=at+(leg.normalized()*REST if first else Vector3.ZERO)
		for name in still:
			var hits:=crosses(moving,still[name],from,at+leg)
			expect(hits==0,"%s's path %s clears %s (%d corners cross)"%[sid,str(leg),name,hits])
		at+=leg;first=false

## No armour bolt that may still be missing when this plate goes on ends up
## behind it: the driver's line out from the head stays open.
func covers(sid: String, added: Dictionary) -> void:
	var cover:=plate(sid)
	for bolt in added:
		if not bolt.contains("/bolt_"):continue
		var node: Dictionary=nodes[registry.instances[added[bolt].pose_source].node]
		var head: Vector3=node.transform*node.mesh.get_aabb().get_center()
		var offset: Array=added[bolt].target_offset
		var out:=Vector3(offset[0],offset[1],offset[2]).normalized()
		var hit: bool=not cover.tree.intersect_segment(cover.into*(head+out*.1),cover.into*(head+out*DRIVER)).is_empty()
		if needs(sid).has(bolt):continue
		expect(not hit,sid+" leaves "+bolt+" open to a driver")
