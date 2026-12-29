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
const SOURCES=["thigh-armour-left","knee-left","spar-left","shin-left","calf-armour-left","cradle-left","knee-drive-left","service-block","thigh-channel","knee-crossover"]
## Plate -> the path back out from its seat, as straight legs. The stays come
## in level from their side by hand; the plate lands beside the leg (task
## inner_cheek's approach) after coming down from above. The rear stays go on
## from behind the hanging leg (leg_armour_gantry_test has their surroundings).
const PATHS={"outer_stay":[Vector3(-.6,0,0)],"inner_stay":[Vector3(.6,0,0)],"inner_cheek":[Vector3(.35,0,0),Vector3(0,0,-2.0)],
	"outer_front_bracket":[Vector3(0,0,-.57)],"inner_front_bracket":[Vector3(0,0,-.57)],
	# The rear stays pass over the upper knee bracket's ears.
	"rear_outer_stay":[Vector3(0,.12,.12),Vector3(0,0,.5)],"rear_inner_stay":[Vector3(0,.12,.12),Vector3(0,0,.5)],
	"outer_cover":[Vector3(-.5,0,0)],"inner_cover":[Vector3(.5,0,0)],"outer_guard":[Vector3(-.5,0,0)],"inner_guard":[Vector3(.5,0,0)],"kneecap_bracket":[Vector3(0,0,-.6)],
	"collar_1":[Vector3(.5,0,0)],"collar_2":[Vector3(-.5,0,0)],"outer_lug":[Vector3(-.5,0,0)],"inner_lug":[Vector3(.5,0,0)],"rear_lug":[Vector3(0,0,.8)],
	"shroud":[Vector3(0,0,1.5)],"bridge":[Vector3(0,0,.5)],"outer_grab":[Vector3(-.5,0,0)],"inner_grab":[Vector3(.5,0,0)],
	"outer_stop":[Vector3(-.5,0,0)],"inner_stop":[Vector3(.5,0,0)],
	# The shell comes down beside the leg like the thigh plate; the hinge pin slides in along the leg from the knee.
	# Straight down onto the leg's rear, turned up; the front stays straight up from under it.
	"engine_cradle":[Vector3(0,0,2.6)],
	# Up from the floor under the beam; the lower ones in at 45 degrees, past the knee fork.
	"outer_upper_bracket":[Vector3(0,0,.6)],"inner_upper_bracket":[Vector3(0,0,.6)],"outer_lower_bracket":[Vector3(-.4,0,.4)],"inner_lower_bracket":[Vector3(.4,0,.4)],
	# The services: the block and its clips down onto the leg's front. The service loop's tail goes in behind the
	# block's pipes: off the port, 0.33 m along the leg to clear them, then up (design/legs/build-steps.csv H05).
	"service_block":[Vector3(0,0,-.8)],"upper_clip":[Vector3(0,0,-.5)],"lower_clip":[Vector3(0,0,-.5)],
	"service_loop":[Vector3(0,0,-.025),Vector3(0,.33,0),Vector3(0,0,-.6)],
	# Along the leg out of the open knee, then up; the other straight up out of the beam's channel.
	"feed_manifold":[Vector3(0,.12,0),Vector3(0,0,.8)],"knee_manifold":[Vector3(0,0,.8)],
	# The runs, off the way their models come off (design/legs/model-briefs/06a-thigh-services.md, check 2).
	"hydraulic_pipes":[Vector3(.566,0,.566)],"propellant_pipes":[Vector3(0,0,.8)],"thigh_harness":[Vector3(0,0,.8)],"outer_hoses":[Vector3(0,0,.3)],"inner_hoses":[Vector3(0,0,.3)],
	"crossover_feed":[Vector3(0,0,.8)],"crossover_harness":[Vector3(0,0,.8)],"cable_guard":[Vector3(0,0,.8)],
	"upper_pipe_clamp":[Vector3(.5,0,0)],"lower_pipe_clamp":[Vector3(.5,0,0)],"rear_pipe_clamp":[Vector3(0,0,.5)],
	"outer_front_stay":[Vector3(0,0,-1.0)],"inner_front_stay":[Vector3(0,0,-1.0)],
	"outer_calf_stay":[Vector3(-.5,0,0)],"inner_calf_stay":[Vector3(.5,0,0)],"inner_shell":[Vector3(.6,0,0),Vector3(0,0,-2.0)],
	"inner_hatch":[Vector3(.4,0,0)],"inner_hatch_pin":[Vector3(0,1.1,0)],
	"outer_shell":[Vector3(-.6,0,0),Vector3(0,0,-2.0)],"outer_hatch":[Vector3(-.4,0,0)],"outer_hatch_pin":[Vector3(0,1.1,0)],
	"outer_cheek":[Vector3(-.5,0,0),Vector3(0,3.0,0)],"rear_inner_plate":[Vector3(0,0,.5),Vector3(0,3.0,0)],"rear_outer_plate":[Vector3(0,0,.5),Vector3(.5,0,0),Vector3(0,3.0,0)],
	"front_plate":[Vector3(0,0,-1.1),Vector3(0,3.0,0)]}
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
	# A run whose model comes in pieces, whole.
	for uid in ["LG-502-A__001","LG-502-B__001","LG-510__001"]:nodes[uid]=Models.model_node(registry,"thigh-channel",uid)
	slots=definition.slots
	var added: Dictionary=armour.assembly_patches[OWNER].add_slots
	order(loaded,definition,added)
	models(added)
	for sid in PATHS:path(sid)
	for side in ["outer","inner"]:drops_in(side)
	for sid in PATHS:covers(sid,added)
	noses()
	# The check sees a clash: pushed on past its seat, the plate meets its stay.
	expect(crosses(plate("inner_cheek"),plate("inner_stay"),Vector3.ZERO,Vector3(-.3,0,0))>0,"a plate pushed through its stay is caught")
	var failed: int=checks.filter(func(check):return not check.passed).size()
	print("LEG_ARMOUR ","PASS " if failed==0 else "FAIL ",checks.size()," checks, %.1f s"%[(Time.get_ticks_msec()-started)/1000.0])
	quit(1 if failed else 0)

var needed: Dictionary={}
func needs(sid: String) -> Dictionary:
	if needed.has(sid):return needed[sid]
	var found: Dictionary={}
	for id in slots[sid].get("requires",[]):
		found[id]=true
		found.merge(needs(id))
	needed[sid]=found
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
	expect(needs("inner_cheek").has("service_loop") and range(1,5).all(func(n):return needs("service_loop").has("service_block/bolt_%d"%n)),"and for the service loop behind it, which waits for the bolted service block")
	expect(needs("inner_cheek").has("knee_manifold/bolt_3") and needs("inner_cheek").has("knee_manifold/bolt_4"),"and for the knee manifold's inner bolts, which it hides")
	expect([1,2].all(func(n):return needs("service_loop").has("upper_clip/bolt_%d"%n) and needs("service_loop").has("lower_clip/bolt_%d"%n)),"the service loop covers its clips' bolts, so it waits for them")
	expect(range(1,5).all(func(n):return needs("feed_manifold").has("engine_cradle/bolt_%d"%n)),"the feed manifold waits for the bolted engine cradle")
	expect(needs("crossover_feed").has("propellant_pipes") and range(1,5).all(func(n):return needs("crossover_feed").has("feed_manifold/bolt_%d"%n)),"both feed connections before the crossover")
	expect(needs("upper_engine").has("crossover_feed") and needs("lower_engine").has("crossover_feed"),"neither engine precedes the feed hoses")
	expect(needs("crossover_harness").has("harness") and needs("crossover_harness").has("thigh_harness") and needs("crossover_harness").has("crossover_feed") and added.crossover_harness.requires_state.all[0].state.feed_nuts==4,"both harnesses and all feed nuts before the crossover harness")
	for sid in ["rear_inner_stay","rear_outer_stay","rear_inner_plate","rear_outer_plate","upper_engine","lower_engine"]:
		expect(range(1,7).all(func(n):return needs(sid).has("cable_guard/bolt_%d"%n)) and needs(sid).has("crossover_harness"),sid+" waits for both crossovers and the bolted guard")
	expect(added.cable_guard.requires_state.all[0].state.crossover_collars==2 and added.inner_cheek.requires_state.state.crossover_collars==2,"the guard and inner plate wait for both collars")
	expect(added.inner_cheek.requires_state.state.feed_nuts==4,"the inner plate waits for both nuts at each end")
	expect(range(1,5).all(func(n):return needs("inner_calf_stay").has("clamp_%d/bolt_1"%n)),"the inner calf stay waits for the harness clamps it covers")
	expect(needs("inner_shell").has("inner_calf_stay/bolt_1") and needs("inner_shell").has("inner_calf_stay/bolt_2") and added.inner_shell.requires_state=={"machine":"shin_latches","state":{"shut":4.0}},"the inner calf shell waits for its stay's bolts and the latches behind it")
	expect(needs("outer_shell").has("outer_calf_stay/bolt_1") and needs("outer_shell").has("outer_calf_stay/bolt_2") and not needs("outer_shell").has("inner_shell"),"the outer calf shell waits for its own stay's bolts, not for the inner side")
	for shell in ["inner_shell","outer_shell"]:expect(range(1,5).all(func(n):return needs(shell).has("engine_cradle/bolt_%d"%n)),"the %s covers the engine cradle's bolts, so it waits for them"%shell)
	for shell in ["inner_shell","outer_shell"]:
		expect(range(1,5).all(func(n):return needs("shroud").has(shell+"/bolt_%d"%n)),"shroud waits for "+shell+" screws")
	for hanger in ["hanger_rail_1","hanger_rail_2"]:
		expect(range(1,3).all(func(n):return needs("shroud").has(hanger+"/bolt_%d"%n)),"shroud waits for "+hanger+" bolts")
	for sid in ["bridge","outer_grab","inner_grab"]:
		expect(range(1,5).all(func(n):return needs(sid).has("shroud/bolt_%d"%n)),sid+" waits for all four shroud screws")
	var rear: Array=added.keys().filter(func(sid):return added[sid].get("fitting_only",false))
	for prefix in ["upper_pipe_clamp", "lower_pipe_clamp", "rear_pipe_clamp"]:
		for n in [1,2]:
			var bolt: String=prefix+"/bolt_"+str(n)
			expect(needs("inner_cheek").has(bolt) and (prefix!="upper_pipe_clamp" or needs("inner_stay").has(bolt)),bolt+" before the inner armour")
	const RUNS:=["hydraulic_pipes","propellant_pipes","thigh_harness","outer_hoses","inner_hoses","crossover_feed","crossover_harness"]
	const REAR_UP:={"machine":"leg_rail","state":{"lifted":true,"roll":180.0}}
	expect(rear.size()==121 and rear.all(func(sid):
		var gate: Dictionary=added[sid].requires_state
		return (sid.get_slice("/",0) in ["shroud","bridge","outer_grab","inner_grab"] or sid.begins_with("rear_lug") or sid.begins_with("engine_cradle/") or sid.contains("_front_stay") or sid.contains("_lower_bracket") or sid.contains("_manifold") or sid.contains("_pipe_clamp") or sid.begins_with("cable_guard") or sid in RUNS) and (gate==REAR_UP or REAR_UP in gate.get("all",[]))),"rear up for the cradle hardware, lower brackets, manifolds, lines, clamps, guard and front stays: "+str(rear))
	expect(range(1,5).all(func(n):return needs("outer_hatch").has("outer_shell/bolt_%d"%n)) and needs("outer_hatch_pin").has("outer_hatch"),"and its hatch for its screws")
	expect(range(1,5).all(func(n):return needs("inner_hatch").has("inner_shell/bolt_%d"%n)) and needs("inner_hatch_pin").has("inner_hatch"),"the hatch hangs on the fastened shell, then takes its pin")
	for n in [1,2]:
		expect(needs("collar_%d/washer_1"%n).has("collar_1") and needs("collar_%d/washer_1"%n).has("collar_2"),"the collar's bolts wait for both halves")
		expect(needs("rear_inner_plate").has("rear_lug/bolt_%d"%n),"the rear plate waits for the lug bolts it covers")
		expect(needs("outer_stay").has("outer_lug/bolt_%d"%n) and needs("inner_stay").has("inner_lug/bolt_%d"%n),"a stay waits for the lug bolts it covers")
	for side in ["outer","inner"]:
		var bracket: String=side+"_front_bracket"
		var gate: Array=added[bracket].requires_state.all
		for pin in ["cylinder_1/lower_pin","cylinder_2/lower_pin","cylinder_3/lower_pin"]:
			expect({"owner":"pelvis","slot":pin} in gate,bracket+" waits for "+pin)
		expect([1,2].all(func(n):return needs(bracket).has(side+"_lug/bolt_"+str(n))),bracket+" waits for the lug it covers")
	expect(range(1,5).all(func(n):return needs("inner_front_bracket").has("service_block/bolt_"+str(n))),"the inner bracket waits for the service block")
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
	right+=registry.instances["R-LG-120__001"].with;left+=registry.instances["LG-120__001"].get("with",[])
	for sid in added:
		var shown: Dictionary=registry.instances.get(added[sid].pose_source,{})
		expect(shown.get("source","") in SOURCES and not shown.get("node","") in left,sid+" is drawn by its own part, not the left leg's attachment")
		expect(shown.get("node","") in right,sid+"'s model still shows on the right leg, not built yet")
	for source in ["shin-left","calf-armour-left","cradle-left","knee-drive-left","knee-cylinder","service-block"]:
		for side in [OWNER,"right_leg"]:whole(source,side)
	expect(registry.instances["LG-513__001"].source=="shin-socket","the left leg's shin socket is drawn as its own part")

## Every node of a shin or calf model is drawn exactly once on a docked leg: by a
## part of its own, or by the set that appears at docking.
func whole(source: String, side: String) -> void:
	var times:={}
	var nodes: Dictionary=Models.source_nodes(registry,source)
	# Both of the left knee's cylinders are built from the first one's models.
	for name in nodes:
		# Each engine includes its own retaining ring on both legs.
		if source=="cradle-left" and name in ["LG-441__001","LG-441__002"]:continue
		if source!="knee-cylinder" or side!=OWNER or not str(nodes[name].extras.motion_group).ends_with("_2"):times[name]=0
	var drawn: Array=[]
	for entry in registry.attachments:
		if entry.source==source and entry.assembly==side:drawn+=entry.get("nodes",times.keys())
	for uid in registry.instances:
		var entry: Dictionary=registry.instances[uid]
		if entry.source==source and uid.begins_with("R-")==(side=="right_leg"):drawn+=[entry.node]+entry.get("with",[])
	for name in drawn:times[name]=int(times.get(name,0))+1
	var wrong: Array=times.keys().filter(func(name):return times[name]!=(0 if name=="LG-513__001" and side==OWNER else 1))
	expect(not times.is_empty() and wrong.is_empty(),"%s on the %s: each of %d nodes drawn once: %s"%[source,side,times.size(),str(wrong.map(func(name):return [name,times[name]]))])

## A mesh as {vertices in leg space, triangle tree, pose}.
func shape(id: String, mesh: Mesh, pose: Transform3D) -> Dictionary:
	if not trees.has(id):
		var seen: Dictionary={}
		for vertex in mesh.get_faces():seen[pose*vertex]=true
		trees[id]={"points":seen.keys(),"tree":mesh.generate_triangle_mesh(),"into":pose.affine_inverse(),"box":(pose*mesh.get_aabb()).grow(.001)}
	return trees[id]

func plate(sid: String) -> Dictionary:
	var node: Dictionary=nodes[registry.instances[slots[sid].pose_source].node]
	return shape(sid,node.mesh,node.transform)

## Whether `moving`, carried from offset `a` to offset `b`, passes through
## `still`: every corner of each against the other's triangles.
func crosses(moving: Dictionary, still: Dictionary, a: Vector3, b: Vector3) -> int:
	var hits:=0
	var box: AABB=moving.box
	if not AABB(box.position+a,box.size).merge(AABB(box.position+b,box.size)).intersects(still.box):return 0
	for point in moving.points:
		if not still.tree.intersect_segment(still.into*(point+a),still.into*(point+b)).is_empty():hits+=1
	for point in still.points:
		if not moving.tree.intersect_segment(moving.into*(point-a),moving.into*(point-b)).is_empty():hits+=1
	return hits

## One side's knee cylinder, every piece, with its pins and their hardware.
func cylinder(side: String) -> Dictionary:
	var pieces: Dictionary={}
	var models_of: Dictionary=Models.source_nodes(registry,"knee-cylinder")
	for name in models_of:
		if str(models_of[name].extras.motion_group).ends_with("_1" if side=="outer" else "_2"):pieces["knee cylinder "+name]=shape(name,models_of[name].mesh,models_of[name].transform)
	for sid in slots:
		if sid.begins_with(side+"_cylinder/"):pieces[sid]=plate(sid)
	return pieces

## Each cylinder drops straight into its brackets with the leg rear up, past all that can be on before it.
func drops_in(side: String) -> void:
	var still:=members()
	for other in PATHS:
		if not needs(other).has(side+"_cylinder"):still[other]=plate(other)
	still.merge(cylinder("inner" if side=="outer" else "outer"))
	var pieces:=cylinder(side)
	var way:=Vector3(0,0,.6);var hits:=0;var said: Dictionary={}
	for name in pieces:
		if not name.begins_with("knee cylinder "):continue
		for other in still:
			var count:=crosses(pieces[name],still[other],way.normalized()*REST,way)
			if count>0:hits+=count;said[name+" / "+other]=count
	expect(pieces.size()==57 and hits==0,side+" knee cylinder drops into its brackets clear of the leg: "+str(said))

## The leg's own members and its shin harness.
func members() -> Dictionary:
	var still: Dictionary={}
	for uid in ["LG-110__001","LG-120__001","LG-100__001","LG-513__001","LG-512__001","LG-521__001","LG-521__002","LG-521__003","LG-521__004"]:
		var entry: Dictionary=registry.instances[uid]
		var model:=Models.model_node(registry,entry.source,entry.node,entry.get("with",[]))
		still[uid]=shape(uid,model.mesh,model.transform)
	return still

func path(sid: String) -> void:
	var moving:=plate(sid)
	var still:=members()
	for other in PATHS:
		if other!=sid and (needs(sid).has(other) or not needs(other).has(sid)):still[other]=plate(other)
	for side in ["outer","inner"]:
		if not needs(side+"_cylinder").has(sid):still.merge(cylinder(side))
	var at:=Vector3.ZERO;var first:=true
	for leg in PATHS[sid]:
		var from: Vector3=at+(leg.normalized()*REST if first else Vector3.ZERO)
		for name in still:
			var hits:=crosses(moving,still[name],from,at+leg)
			expect(hits==0,"%s's path %s clears %s (%d corners cross)"%[sid,str(leg),name,hits])
		at+=leg;first=false

## The leg clamps' noses go back in through the outer shell's window.
func noses() -> void:
	var layout: Dictionary=JSON.parse_string(FileAccess.get_file_as_string("res://assets/workshop-layout.json"))
	var holder: Dictionary=layout.workshop.rail.holder
	for n in holder.noses.size():
		var box:=BoxMesh.new();var at: Dictionary=holder.noses[n]
		box.size=Vector3(holder.nose_x[1]-holder.nose_x[0],at.y[1]-at.y[0],at.z[1]-at.z[0])
		var nose:=shape("nose_%d"%n,box,Transform3D(Basis.IDENTITY,Vector3(-(holder.nose_x[0]+holder.nose_x[1])/2,(at.y[0]+at.y[1])/2,(at.z[0]+at.z[1])/2)))
		for sid in ["outer_shell","outer_hatch","outer_hatch_pin","outer_calf_stay"]:
			var hits:=crosses(nose,plate(sid),Vector3(holder.nose_x[0]-holder.retracted_x[0],0,0),Vector3.ZERO)
			expect(hits==0,"leg clamp nose %d closes past %s (%d corners cross)"%[n,sid,hits])
	expect(crosses(trees.nose_0,plate("outer_shell"),Vector3(-.9,0,.3),Vector3(0,0,.3))>0,"and a nose beside the window is caught")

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
