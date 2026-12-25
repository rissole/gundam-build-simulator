extends "res://tests/kit/crane_ride_check.gd"
## The left leg's armour on the live game: with the upper-leg beam bolted, the
## inner stay is fitted from the walkway with real aim and clicks, washer before
## bolt (its pickup from the shelf is supplied; parts_hall_test aims at shelves); the inner plate is
## refused until then, ridden in from its stand, and its screws clicked in.
## The part-built armour saves and loads, and nothing of it is on the leg
## before the player fits it. Travel between the hall and the leg is placed.
const LEG="left_leg"
## Plate -> [part kind, washer kind, bolt kind, bolts], in the manual's order.
const KNEE={"outer_cover":["lg-330","w-12","h-12040",4],"inner_cover":["lg-330","w-12","h-12040",4],
	"outer_guard":["lg-320-l","washer","s-24090",2],"inner_guard":["lg-325-l","washer","s-24090",2],
	"kneecap_bracket":["lg-310","washer","h-24090",4]}
## Fitted earlier, on the knee axle's page, with the crane still on the fork.
const STOPS={"outer_stop":["lg-155","washer","h-24070",2],"inner_stop":["lg-155","washer","h-24070",2]}
## The hip end, a page each, once the beam is bolted.
const HIP={"collar_1":["lg-125","washer","h-24070",2],"collar_2":["lg-125","washer","h-24070",2],
	"outer_lug":["lg-240-l","washer","lg-m24-100",2],"inner_lug":["lg-242-l","washer","lg-m24-100",2]}
## What a page's refusals say while its joint is open.
const LUG_FIRST={"outer_stay":"Fit the outer hip lug first.","inner_stay":"Fit the inner hip lug first."}
## Mesh -> its triangle tree and its corners, kept between looks.
var trees: Dictionary={}
var faces: Dictionary={}
const STAND:=1.59
const CROUCH:=.89
## Connections fitted crouched, for want of a standing place that sees them.
var crouched: Array[String]=[]

func filled(sid: String) -> bool:return not str(game.model.assemblies[LEG].slots[sid]).is_empty()

## The armour connections filled on the leg.
func shown() -> Array:
	return game.model.definitions.assemblies[LEG].slots.keys().filter(func(sid):return sid.get_slice("/",0) in ["outer_stay","inner_stay","inner_cheek"]+KNEE.keys()+HIP.keys() and filled(sid))

## What is drawn round the knee, or in `near`, for a real line of sight: aiming at a
## connection forgives the leg's own body. The manual's ghosts and marker aren't things in the way.
func drawn(near: AABB = AABB(Vector3(-2.6,3.5,-1.8),Vector3(5.2,3.2,4.2))) -> Array:
	var out: Array=[]
	var region: AABB=game.runtime.node(LEG).global_transform*near
	for m in game.find_children("*","MeshInstance3D",true,false):
		if m.mesh==null or not m.is_visible_in_tree() or m.layers==0 or (m.mesh is ArrayMesh and m.mesh.get_surface_count()==0) or game.player.is_ancestor_of(m) or game.manual_placement_guidance.is_ancestor_of(m) or game.manual_cue_marker.is_ancestor_of(m):continue
		var box: AABB=m.global_transform*m.mesh.get_aabb()
		if not box.intersects(region):continue
		if not trees.has(m.mesh):trees[m.mesh]=m.mesh.generate_triangle_mesh()
		var tree: TriangleMesh=trees[m.mesh]
		if tree!=null:out.append({"tree":tree,"into":m.global_transform.affine_inverse(),"box":box.grow(.01)})
	return out

## The same from off the leg, so the last part's green ghost isn't in the way.
func looked(near: AABB = AABB(Vector3(-2.6,3.5,-1.8),Vector3(5.2,3.2,4.2))) -> Array:
	driver.stage_pose("floor",Vector3(8,.1,6));await frames(4)
	return drawn(near)

func open_view(feet: Vector3, sid: String, scene: Array, height: float = STAND) -> bool:
	var offset: Vector3=AssemblyRuntime.vec(game.model.slot_definition(LEG,sid).get("target_offset",[0,0,0])).normalized()*.02
	var eye:=feet+Vector3.UP*height;var point: Vector3=game.components.slot_point(LEG,sid)+game.runtime.node(LEG).global_transform.basis*offset
	return not scene.any(func(s):return s.box.intersects_segment(eye,point) and not s.tree.intersect_segment(s.into*eye,s.into*point).is_empty())

## Clear places to stand round a connection, on the leg rig's table or walkways.
func places(sid: String, turns: int = 16) -> Array[Vector3]:
	var found: Array[Vector3]=[]
	var point: Vector3=game.components.slot_point(LEG,sid)
	var space: PhysicsDirectSpaceState3D=game.get_world_3d().direct_space_state
	var body:=PhysicsShapeQueryParameters3D.new();var capsule:=CapsuleShape3D.new();capsule.radius=.3;capsule.height=1.7;body.shape=capsule
	body.collision_mask=game.WORLD_MASK;body.exclude=[game.player.get_rid()]
	for radius in ([1.2,1.5,1.8,2.1] if turns==16 else [.2,.4,.6,.8,1.0,1.2,1.4,1.5,1.6,1.7,1.8,1.9,2.0,2.1]):
		for i in turns:
			var over:=Vector3(point.x+cos(TAU*i/turns)*radius,point.y+.6,point.z+sin(TAU*i/turns)*radius)
			var ray:=PhysicsRayQueryParameters3D.create(over,over+Vector3.DOWN*4,game.WORLD_MASK,[game.player.get_rid()])
			var floor_hit:=space.intersect_ray(ray)
			if floor_hit.is_empty() or floor_hit.normal.y<.9:continue
			if not (str(floor_hit.collider.name).begins_with("Gallery") or str(floor_hit.collider.name).begins_with("TransferTable")):continue
			var feet: Vector3=floor_hit.position+Vector3.UP*.04
			if (feet+Vector3.UP*1.63).distance_to(point)>float(game.REACH)-.1:continue
			body.transform=Transform3D(Basis.IDENTITY,feet+Vector3(0,.95,0))
			if space.intersect_shape(body,1).is_empty():found.append(feet)
	return found

## Frames with nothing to aim at yet, the aim and cues resting: working them out beside the
## leg costs more than the rest of the frame.
func rest(ticks: int) -> void:
	game.set_process(false);await frames(ticks);game.set_process(true)

## Aims at the connection from each place and clicks until it is filled; with
## `scene` only from places that really see it, crouched (C) where none does
## standing.
func fit(sid: String, settle_ticks: int, scene: Array = []) -> bool:
	var said:={};var tried:=0
	var stands:=places(sid,16 if scene.is_empty() else 48)
	for height in ([STAND] if scene.is_empty() else [STAND,CROUCH]):
		var low: bool=height==CROUCH
		if low:driver.tap(KEY_C);await frames(14)
		for feet in stands:
			if not scene.is_empty() and not open_view(feet,sid,scene,height):continue
			tried+=1
			driver.stage_pose(sid,feet);await rest(1)
			driver.look(game.components.slot_point(LEG,sid))
			# The first frame still shows the aim before the look; a part in the hands settles.
			for tick in settle_ticks:
				await frames(1)
				if tick>=(1 if settle_ticks<=3 else 2) and (game.target.get("sid","")==sid or tick>=9):break
			if game.crouched!=low:said["crouched %s"%game.crouched]=true;continue
			if game.target.get("sid","")!=sid:said["aim: "+str(game.target.get("sid","none"))]=true;continue
			said[str(game.hud.target_label.text)]=true
			driver.click();await rest(1)
			if filled(sid):break
		if low:driver.tap(KEY_C);await frames(2)
		if filled(sid):
			if low:crouched.append(sid)
			return true
	expect(false,"%s fits from a place beside it (%d tried): %s"%[sid,tried,str(said.keys())])
	return false

func run() -> void:
	if not await start("left_leg_build"):finish_as("LEG_ARMOUR_INPUT");return
	bind();driver=PlayerDriver.new(game);pace=4
	if not await beam():finish_as("LEG_ARMOUR_INPUT");return
	expect(shown().is_empty() and crane.next_route()=="engine_cradle" and not crane._ready_error("inner_cheek").is_empty(),"with the beam bolted no armour is on, and the inner plate waits: "+crane._ready_error("inner_cheek"))

	if not await hip_end():finish_as("LEG_ARMOUR_INPUT");return
	if not await cradle_trip():finish_as("LEG_ARMOUR_INPUT");return

	# One stay by hand, fitted from the walkway.
	var uid: String="LG-266-L__001"
	expect(game.model.items[uid].location=="bin","the inner stay waits in the parts hall")
	game.components.collect("lg-266-l");await frames(4)
	expect(game.model.held_item()==uid,"the inner stay is in the player's hands: "+game.model.held_item())
	expect(await fit("inner_stay",30),"the inner stay goes on the beam by hand")
	for kind in ["washer","h-24090"]:game.model.stock_pocket(kind)
	await frames(2)
	driver.select_kind("h-24090");await frames(2)
	var stands: Array[Vector3]=places("inner_stay/washer_1")
	expect(not stands.is_empty(),"the stay's bolts can be reached from the walkway")
	for n in [1,2]:
		for step in [["washer","washer_"],["h-24090","bolt_"]]:
			driver.select_kind(step[0]);await rest(1)
			if not await fit("inner_stay/"+step[1]+str(n),3):finish_as("LEG_ARMOUR_INPUT");return
	expect(filled("inner_stay/bolt_1") and filled("inner_stay/bolt_2") and not filled("outer_stay"),"both inner stay bolts are in, each after its washer; the outer stay is still off")
	expect(crane._ready_error("inner_cheek").is_empty(),"its stay bolted, the inner plate may come: "+crane._ready_error("inner_cheek"))
	expect(rail_refuses("Fit the outer thigh stay first."),"the foot clamp keeps hold of the leg while armour is missing")

	# Half-fitted armour survives a save, and nothing more appears with it.
	var before: Array=shown()
	var saved: Dictionary=game.model.capture()
	var loaded: Dictionary=preload("res://scripts/workshop_content.gd").load_workshop()
	var copy:=AssemblyModel.new();copy.configure(loaded.data,loaded.scenario)
	var error: Array=copy.restore(JSON.parse_string(JSON.stringify(saved)))
	expect(error.is_empty(),"the part-built armour loads again: "+str(error))
	expect(before.all(func(sid):return copy.assemblies[LEG].slots[sid]==game.model.assemblies[LEG].slots[sid]) and str(copy.assemblies[LEG].slots.inner_cheek).is_empty(),"with the same armour on, and no more")

	if not await ride_route("inner_cheek",13.0):finish_as("LEG_ARMOUR_INPUT");return
	expect(filled("inner_cheek") and not crane.secured(),"the seat holds the plate before its screws")
	for kind in ["lg-w36","s-36140"]:game.model.stock_pocket(kind)
	await frames(2)
	for n in [1,2,3,4]:
		for step in [["lg-w36","washer_"],["s-36140","bolt_"]]:
			driver.select_kind(step[0]);await rest(1)
			if not await fit("inner_cheek/"+step[1]+str(n),3):finish_as("LEG_ARMOUR_INPUT");return
	expect(crane.secured(),"four washers and four screws secure the inner plate")
	expect(not game.model.milestone(LEG,"structural_ready"),"the leg still waits for its outer stay")
	# The outer stay, on the leg holder's side.
	game.components.collect("lg-265-l");await frames(4)
	if not await fit("outer_stay",30):finish_as("LEG_ARMOUR_INPUT");return
	for kind in ["washer","h-24090"]:game.model.stock_pocket(kind)
	for n in [1,2]:
		for step in [["washer","washer_"],["h-24090","bolt_"]]:
			driver.select_kind(step[0]);await rest(1)
			if not await fit("outer_stay/"+step[1]+str(n),3):finish_as("LEG_ARMOUR_INPUT");return
	expect(not game.model.milestone(LEG,"structural_ready"),"the leg still waits for its knee armour")
	if not await knee():finish_as("LEG_ARMOUR_INPUT");return
	expect(not game.model.milestone(LEG,"structural_ready") and rail_refuses("Fit the outer calf stay first."),"with the knee armour on, the calf is next (calf_armour_input_test)")
	driver.stage_pose("floor",Vector3(8,.1,6));await frames(2)
	for side in ["gallery_l","gallery_r"]:expect(stages.gallery_to(game.equipment.get_equipment("leg_rail"),side,0).is_empty(),"the walkways go down past the knee armour")
	# Finished, the nineteen pieces draw as four meshes: each merge group's
	# plates, and its small hardware, which casts no shadow.
	var frame: Node=game.assembly_node(LEG)
	var pieces: Array=frame.find_children("*","MeshInstance3D",true,false).filter(func(mesh):return str(mesh.get_meta("slot_id","")).get_slice("/",0) in ["outer_stay","inner_stay","inner_cheek"])
	var groups: Dictionary=frame.get_meta("assembly_render_group").groups
	var merged:=func() -> int:return groups.keys().filter(func(key):return key.begins_with("merge=thigh_armour") and is_instance_valid(groups[key].proxy)).size()
	for tick in 300:
		if merged.call()==3:break
		await frames(1)
	var single: Array=pieces.filter(func(mesh):return mesh.layers!=0).map(func(mesh):return mesh.get_meta("slot_id"))
	expect(pieces.size()==19 and merged.call()==3 and single==["inner_cheek"],"the finished armour draws as three merged meshes and the inner plate: %d merged, single %s"%[merged.call(),str(single)])
	finish_as("LEG_ARMOUR_INPUT")

## The neck collar and the two hip lugs, page by page: each page's parts go on
## together, then its bolts, from places that really see them standing.
func hip_end() -> bool:
	for sid in LUG_FIRST:
		var refused: String=game.model.placement_error(LEG,sid,game.model.definitions.assemblies[LEG].slots[sid].pose_source)
		expect(refused==LUG_FIRST[sid],"the stay that covers a lug's bolts waits for it: "+refused)
	expect(rail_refuses("Fit the neck collar half first."),"the leg can't leave the rig without its hip end")
	for page in [["collar_1","collar_2"],["outer_lug"],["inner_lug"]]:
		expect(asks(page[0])=="fit","the manual asks for "+str(page)+": "+asks(page[0]))
		if page==["inner_lug"]:expect(rail_refuses("Fit the inner hip lug first."),"the foot clamp names the part the inner lug's page asks for")
		for sid in page:
			game.components.collect(HIP[sid][0]);await frames(4)
			if not await fit(sid,30):return false
		var scene: Array=await looked(AABB(Vector3(-2.6,5.5,-2.6),Vector3(5.2,3.6,5.2)))
		for sid in page:expect(way_in(sid).is_empty(),"%s comes in from its side past the rig as drawn: %s"%[sid,str(way_in(sid))])
		for sid in page:
			for n in [1,2]:
				var bolt: String="%s/bolt_%d"%[sid,n]
				var stands:=places(bolt,48)
				var up: int=stands.filter(func(feet):return open_view(feet,bolt,scene)).size()
				var low: int=stands.filter(func(feet):return open_view(feet,bolt,scene,CROUCH)).size()
				expect(up>=10,"%s shows from the table and walkways: %d of %d places standing, %d crouched"%[bolt,up,stands.size(),low])
		for sid in page:
			if not await bolt_on(sid,scene):return false
		expect(asks(page[0])=="done","and "+str(page)+"'s page is done: "+asks(page[0]))
	expect(crouched.is_empty(),"every hip-end bolt goes in standing: "+str(crouched))
	# Undo takes the inner lug off, fastener by fastener, into the hands.
	var uid: String=game.model.assemblies[LEG].slots.inner_lug
	for step in 5:
		if not await undo(game.model.assemblies[LEG].history.back().slot):return false
	expect(not filled("inner_lug") and game.model.held_item()==uid,"the inner lug comes off into the hands: "+game.model.held_item())
	return await fit("inner_lug",30) and await bolt_on("inner_lug")

## What of the drawn rig, clamps and braces a fitted hip-end part would pass
## through on its last half metre in, level from its side.
func way_in(sid: String) -> Array:
	var leg: Node3D=game.runtime.node(LEG);var met: Array=[]
	var part: MeshInstance3D=leg.find_children("*","MeshInstance3D",true,false).filter(func(m):return str(m.get_meta("slot_id",""))==sid and m.mesh!=null)[0]
	var out:=leg.global_transform.basis*Vector3(.5 if sid in ["collar_1","inner_lug"] else -.5,0,0)
	var moved:=MeshInstance3D.new();moved.mesh=part.mesh;moved.visible=false;game.add_child(moved)
	var near: AABB=(part.global_transform*part.mesh.get_aabb()).merge(Transform3D(Basis.IDENTITY,out)*(part.global_transform*part.mesh.get_aabb())).grow(.02)
	var still: Array=game.find_children("*","MeshInstance3D",true,false).filter(func(m):return m.mesh!=null and m.is_visible_in_tree() and m.layers!=0 and m.mesh.get_surface_count()>0 and not leg.is_ancestor_of(m) and not game.player.is_ancestor_of(m) and near.intersects(m.global_transform*m.mesh.get_aabb()))
	for step in 11:
		moved.global_transform=Transform3D(part.global_transform.basis,part.global_transform.origin+out*step/10.0)
		for m in still:
			if crosses(moved,m) or crosses(m,moved):met.append("%s/%s at %.2f m"%[m.get_parent().name,m.name,step*.05])
	moved.free()
	return met

## The knee's plates, each carried up and bolted on with real aim and clicks.
func knee() -> bool:
	var braces: Node=game.equipment.get_equipment("joint_restraints")
	for sid in KNEE:
		var kinds: Array=KNEE[sid]
		if sid=="kneecap_bracket":
			# Its place is where the beam braces' shoes slide back to.
			var error: String=stages.command(braces,"stow:left_leg:beam:inboard")
			expect(error.is_empty() and game.equipment.slot_state_error(LEG,sid)=="Slide both beam flange braces home.","the bracket waits for the beam braces: "+error+game.equipment.slot_state_error(LEG,sid))
			error=stages.command(braces,"engage:left_leg:beam:inboard")
			expect(error.is_empty(),"the brace goes home again: "+error)
			driver.stage_pose("floor",Vector3(8,.1,6));await frames(2)
			for side in ["gallery_l","gallery_r"]:error+=stages.gallery_to(game.equipment.get_equipment("leg_rail"),side,1)
			expect(error.is_empty(),"both walkways come up: "+error)
			expect(asks(sid)=="fit" and braces.fixtures.all(func(f):return f.owner!=LEG or f.locked),"with the walkways up and every brace home the manual asks for the bracket: "+asks(sid))
		game.components.collect(kinds[0]);await frames(4)
		if not await fit(sid,30):return false
		var scene: Array=await looked()
		if sid=="kneecap_bracket":
			var held: String=game.equipment.control_error(braces,"stow:left_leg:beam:inboard")
			expect(held=="Remove the kneecap bracket first.","the bracket keeps the beam braces home: "+held)
		if not await bolt_on(sid,scene):return false
	var low:={};for sid in crouched:low[sid.right(1)]=true
	expect(low.keys()==["2","4"],"the bracket's bolts 1 and 3 go in standing, 2 and 4 crouched: "+str(crouched))
	expect(asks("kneecap_bracket")=="done","and the bracket's page is done: "+asks("kneecap_bracket"))
	var on: Array=shown();var saved: Dictionary=game.model.capture()
	var loaded: Dictionary=preload("res://scripts/workshop_content.gd").load_workshop()
	var copy:=AssemblyModel.new();copy.configure(loaded.data,loaded.scenario)
	var trouble: Array=copy.restore(JSON.parse_string(JSON.stringify(saved)))
	expect(trouble.is_empty() and on.all(func(sid):return copy.assemblies[LEG].slots[sid]==game.model.assemblies[LEG].slots[sid]),"the finished knee armour loads again: "+str(trouble))
	# The player's undo takes the bracket off, fastener by fastener, into the hands.
	var uid: String=game.model.assemblies[LEG].slots.kneecap_bracket
	for step in 9:
		var sid: String=game.model.assemblies[LEG].history.back().slot
		if not await undo(sid):return false
	expect(game.model.held_item()==uid and game.equipment.control_error(braces,"stow:left_leg:beam:inboard")!="Remove the kneecap bracket first.","the bracket comes off into the hands and lets the beam braces go")
	if not await fit("kneecap_bracket",30):return false
	# Its bolts went in by hand above, so they go back in supplied.
	stages._fill(LEG,game.model.definitions.assemblies[LEG].slots.keys().filter(func(sid):return sid.begins_with("kneecap_bracket/")))
	await frames(2)
	expect(asks("kneecap_bracket")=="done","and goes back on: "+asks("kneecap_bracket"))
	return asks("kneecap_bracket")=="done"

## The knee stops, the crane still holding the fork: after the axle's cap,
## before the knee braces, which clear them. Fitted, taken off and put back by hand.
func stops() -> bool:
	var braces: Node=game.equipment.get_equipment("joint_restraints")
	var brace: String="left_leg:knee:outboard"
	expect(asks("outer_stop")=="fit" and braces.action_error("engage:"+brace)=="Bolt on both knee stops first.","the knee braces wait for the stops: "+asks("outer_stop")+braces.action_error("engage:"+brace))
	for sid in STOPS:
		game.components.collect("lg-155");await frames(4)
		if not await fit(sid,30):return false
	expect(not crane.secured(),"the crane keeps hold of the fork until the stops are bolted")
	var scene:=drawn()
	for sid in STOPS:
		if not await bolt_on(sid,scene):return false
	expect(crouched.is_empty(),"all four stop bolts go in standing: "+str(crouched))
	expect(asks("outer_stop")=="engage:"+brace,"then the manual asks for the knee braces: "+asks("outer_stop"))
	var met: Array=braces_meet_stops(braces)
	expect(met.is_empty(),"every knee and beam brace, as drawn, slides past the stops: "+str(met))
	var error: String=stages.command(braces,"engage:"+brace)
	var held: Dictionary=game.equipment.undo(LEG)
	expect(error.is_empty() and held.error=="Pull back the knee braces first.","home past the stop, the knee brace holds it on: "+error+str(held))
	expect(not await undo("inner_stop/bolt_2",false),"Z leaves the bolt in")
	error=stages.command(braces,"stow:"+brace)
	expect(error.is_empty(),"the brace comes back again: "+error)
	return await undo("inner_stop/bolt_2") and await undo("inner_stop/washer_2") and await bolt_on("inner_stop",scene,2)

## Where a knee or beam brace's drawing passes through a drawn stop or its
## bolts, along the brace's whole stroke.
func braces_meet_stops(braces: Node) -> Array:
	var on: Array=game.runtime.node(LEG).find_children("*","MeshInstance3D",true,false).filter(func(m):return str(m.get_meta("slot_id","")).get_slice("/",0) in STOPS and m.mesh!=null)
	expect(on.size()>=2,"the stops are drawn: %d meshes"%on.size())
	var met: Array=[]
	for f in braces.fixtures:
		if f.owner!=LEG or not f.spec.key in ["knee","beam"]:continue
		var was: Array=[f.progress,f.locked]
		for at in ([0.0,.8,.87,.94,.97,.98,.985,.99,.995,1.0] if f.spec.key=="knee" else [0.0,.5,1.0]):
			f.progress=at;f.locked=at==1.0;braces._pose(f)
			for m in f.node.find_children("*","MeshInstance3D",true,false):
				# The slate half never moves.
				if m.mesh==null or not m.is_visible_in_tree() or m.mesh.get_surface_count()==0 or at>0.0 and m.name.contains("Half"):continue
				for stop in on:
					if crosses(m,stop) or crosses(stop,m):met.append("%s %s at %.3f"%[f.id,m.name,at])
		f.progress=was[0];f.locked=was[1];braces._pose(f)
	return met

## Whether an edge of `a`'s triangles passes through `b`'s.
func crosses(a: MeshInstance3D, b: MeshInstance3D) -> bool:
	var to: Transform3D=b.global_transform.affine_inverse()*a.global_transform
	var box: AABB=b.mesh.get_aabb().grow(.0005)
	if not (to*a.mesh.get_aabb()).intersects(box):return false
	if not trees.has(b.mesh):trees[b.mesh]=b.mesh.generate_triangle_mesh()
	if not faces.has(a.mesh):faces[a.mesh]=a.mesh.get_faces()
	var points: PackedVector3Array=faces[a.mesh];var near: AABB=to.affine_inverse()*box
	for i in range(0,points.size(),3):
		if not AABB(points[i],Vector3.ZERO).expand(points[i+1]).expand(points[i+2]).grow(.0001).intersects(near):continue
		for k in 3:
			if not trees[b.mesh].intersect_segment(to*points[i+k],to*points[i+(k+1)%3]).is_empty():return true
	return false

func bolt_on(sid: String, scene: Array = [], first: int = 1) -> bool:
	var kinds: Array=KNEE.get(sid,STOPS.get(sid,HIP.get(sid)))
	for kind in kinds.slice(1,3):game.model.stock_pocket(kind)
	for n in range(first,int(kinds[3])+1):
		for step in [[kinds[1],"/washer_"],[kinds[2],"/bolt_"]]:
			driver.select_kind(step[0]);await rest(1)
			if not await fit(sid+step[1]+str(n),3,scene):return false
	return true

func undo(sid: String, works: bool = true) -> bool:
	for feet in places(sid):
		driver.stage_pose("undo "+sid,feet);await rest(1)
		driver.look(game.components.slot_point(LEG,sid));await frames(3)
		driver.tap(KEY_Z);await rest(2)
		if not filled(sid):return true
		if not works:return false
	expect(false,sid+" comes off again: "+str(game.hud.target_label.text))
	return false

## E on a latch, from the first place beside the clamp that can aim at it; the
## lever swings rather than jumping.
func latch(id: String, shut: bool, turns: int = 16) -> bool:
	var latches=game.equipment.get_equipment("shin_latches")
	var said:={};var stood:=0;var tried:=0
	for feet in places(id,turns):
		tried+=1
		driver.stage_pose(id,feet);await frames(1)
		driver.look(latches.latch_point(id));await frames(4)
		if game.target.get("controller")!=latches or game.target.get("action","")!=id:said[str(game.target.get("type","none"))+" "+str(game.target.get("sid",game.target.get("action","")))]=true;continue
		if not game.targeting.access(game.targeting.target_receivers()).is_empty():said["blocked"]=true;continue
		stood+=1
		said[str(game.hud.target_label.text)]=true
		if latches.shut[id]!=shut:
			driver.tap(KEY_E);await frames(3)
			if latches.shut[id]==shut:
				expect(latches.drawn[id]>0 and latches.drawn[id]<1,"%s's latch swings: %.2f"%[id,latches.drawn[id]])
				await frames(20)
	print("LATCH %s aimed from %d of %d places"%[id,stood,tried])
	expect(latches.shut[id]==shut and latches.drawn[id]==(1.0 if shut else 0.0),"E %s %s's latch: %s"%["shuts" if shut else "opens",id,str(said.keys())])
	return latches.shut[id]==shut

## What a connection's page asks for now.
func asks(sid: String) -> String:
	var page: Dictionary=game.model.definitions.assemblies[LEG].manual.filter(func(each):return sid in each.get("slots",[]))[0]
	var now: int=preload("res://scripts/manual_objectives.gd").evaluate(game,LEG,page).current
	return "done" if now<0 else str(page.objectives[now].get("command",page.objectives[now].op))

func rail_refuses(reason: String) -> bool:
	var said: String=str(game.equipment.get_equipment("leg_rail").action_error("kit:clamp"))
	if said!=reason:print("the foot clamp says ",said)
	return said==reason

## Supplied: the engine cradle, the knee brackets and the front stays, and the leg as the manual
## leaves it: front up again, held by its ends, its own clamps open, both walkways LOW. The trip
## itself is worked by hand in rear_up_ride_test and rear_up_return_test, so the leg is set in
## each pose rather than moved there.
func cradle_trip() -> bool:
	var rail=game.equipment.get_equipment("leg_rail")
	var error: String=stages.hold_by_ends(rail)
	await supply(rail,{"roll_height_m":rail._lift_max(),"roll_deg":180.0})
	var on: Array=game.model.definitions.assemblies[LEG].slots.keys().filter(func(sid):return sid.begins_with("engine_cradle") or sid.contains("_front_stay") or sid.contains("er_bracket") or sid.contains("_manifold"))
	stages._fill(LEG,on)
	if error.is_empty():error=stages._knee_cylinders()
	await supply(rail,{"roll_height_m":0.0,"roll_deg":0.0,"gallery_l":"low","gallery_r":"low"})
	driver.stage_pose("floor",Vector3(8,.1,6));await frames(4)
	var off: Array=on.filter(func(sid):return not filled(sid))
	expect(error.is_empty() and off.is_empty() and rail.roll_deg==0,"supplied: the engine cradle's trip: "+error+str(off))
	return error.is_empty() and off.is_empty()

## Supplied: foot, shin, fork, and the upper-leg beam with its flange bolts and
## braces, and none of the armour.
func beam() -> bool:
	if not dock(carrier):return false
	var braces=game.equipment.get_equipment("joint_restraints")
	for task in ["shin","fork","spar"]:
		var error: String=stages._transfer(task)
		if error.is_empty():
			stages._fill(LEG,stages.hand_slots(LEG).filter(func(sid):return not sid.get_slice("/",0).ends_with("_stay") and not sid.contains("er_bracket") and not sid.get_slice("/",0) in ["inner_cheek"]+KNEE.keys()+STOPS.keys()+HIP.keys()))
			if task=="fork" and not await stops():return false
			for fixture in braces.fixtures:
				if error.is_empty() and fixture.owner==LEG and fixture.spec.milestone==task+"_secured":error=stages.command(braces,"engage:"+fixture.id)
		if error.is_empty():error=stages._park()
		expect(error.is_empty(),"supplied "+task+": "+error)
		if not error.is_empty():return false
		if task=="shin" and not (tail_stroke("in") and send_home(carrier)):return false
	return true
