extends "res://tests/kit/harness.gd"
## Every rig piece is carried to the floor (design language B3; the 2026-12-23
## visual audit found 64 floating pieces on the rigs). In the foot stage, where
## every rig stands at home:
## 1. Platform kit pieces: each names what carries it (`carried_by`), that
##    carrier exists and touches it (within 6 mm), and every chain ends on the
##    floor or on its host's structure (the leg rig's table). Checked again with
##    both leg rig walkways at HIGH, so the rams stay joined at every height,
##    with the leg rig at LEG_RIG_POSES (its carriage, fork, table and cart),
##    with the foot rig at ten poses of its three mechanisms (FOOT_RIG_POSES),
##    where its visible meshes are checked for floating again too, and with
##    the Foot cradle at both ends of its travels (rolled, toe carriage at STOW
##    and JOINED, prop up, jaws open and closed, clamp beams half way and all
##    the way up). A rig named in REQUIRED must
##    declare those pieces: its structure cannot go back to undeclared meshes
##    that this check would skip.
## 2. Every visible mesh of the rigs: a group of touching pieces (within 2 cm)
##    with no piece on the floor or on other world structure floats. Today's
##    offenders are listed in tests/support_chain_known.json, per rig; the
##    counts only go down. WRITE_SUPPORT_CHAIN=1 rewrites the list (refused if a
##    count would rise). Robot parts touch but never support.
const KNOWN_PATH := "res://tests/support_chain_known.json"
const TOUCH := .02
const KIT_TOUCH := .006
## Rig -> equipment ids whose nodes make it up.
const RIGS := {"foot_jig":["foot_jig"],"foot_rig":["foot_carrier"],"sole_pallets":["sole_pallets"],"leg_rig":["leg_rail"],"knee_rams":["knee_ram"],
	"hip_rig":["hip_rig"],"module_supports":["module_supports"],"lifts":["left_lift","right_lift"],"work_stands":["work_stands"]}
const PlatformKit = preload("res://scripts/platform_kit.gd")
## Rig -> piece ids it must declare (the Foot cradle: every row of its
## structure table, design/game/rig-redesign/foot.md; the leg rig: its holding
## equipment, leg.md, which leg_holder_look_test walks in its other states; the
## hip rig, hip.md, which hip_rig_look_test walks in its other states).
const REQUIRED := {"foot_jig":["head_grout","head_base","head_column","head_gusset_w","head_rail_w","head_rail_e",
	"head_block_w0","head_plate","ring_stator","ring_rotor","yoke_hub","yoke_web","yoke_wing_w","hinge_tube","horn_w","horn_e","horn_gusset_w","horn_pin_e","tail_stop_w","tail_pad_e","beams_union","beams_line0_0","beams_line1_2",
	"yoke_cross","hinge_lug_w0","hinge_lug_e1","ram_web_w","ram_shelf_e","ram_base_w","ram_swivel_e","ram_hose_w_0","strut_eye_w","strut_body_w","strut_gland_e","strut_seat_e","strut_coil_w","strut_coil_e","strut_cap_w","strut_rod_e","strut_rod_eye_e","rear_toggle_gusset","yoke_gusset_w","beam_w","beam_e",
	"beam_haunch_w","beam_haunch_e","beam_rail_w","beam_rail_e","stow_stop_w","stow_stop_e","jaw_slide_w0","jaw_slide_e1","jaw_bar_w","jaw_bar_e",
	"rear_jaw_w0","rear_jaw_e1","jaw_plunger","clamp_hanger_w0","clamp_shaft_w","clamp_shaft_e","clamp_arm_jaw_w","clamp_arm_yoke_e","clamp_rod_w","clamp_rod_e","clamp_crank",
	"carriage_gearbox","lead_screw","screw_bearing","toe_block_w0","toe_block_e1","toe_upstand_w","toe_tube_n","toe_tube_s","toe_nut",
	"prop_collar_n","prop_jack","prop_screw","prop_crosshead","prop_plate","prop_shaft_box","prop_shaft","prop_shaft_cover","pit_plate_0","pit_nosing_w","table_leg_00","table_shelf","table_top","table_mat"],
	"leg_rig":["beam","beam_end_foot","trunnion_flange","trunnion_housing","trunnion_end","lug_outer","lug_inner","root_pin","cylinder_base","valve_block","beam_hose_0",
	"strut","strut_tongue","crank_pin","head_roof","head_collar_a","pin_housing","nose_stage_0","nose_stage_4","nose_pad","nose_pin","fold_barrel","fold_rod",
	"tower_grout","tower_base","tower_column","tower_gusset","guide_rail_0","lift_screw","lift_gearbox","lift_motor","tower_conduit_0","guide_block","carriage_plate","carriage_band","slew_ring","slew_rotor","lock_sleeve_y0","lift_nut",
	"track_plinth","track_rail_0","track_buffer_0","clamp_wheel","clamp_chassis","clamp_mast","clamp_inner_mast","ram_guide_foot","clamp_ram","clamp_rack","cup_bearing","cup_shell","cup_liner",
	"leg_base_w","leg_base_e","leg_web_w","leg_flange_s_e","leg_gusset_w","leg_rail_e","leg_stop_w","screw_foot_w","lead_screw_w","lead_screw_e","head_cap_w","head_beam",
	"head_haunch_e","chain_box","line_shaft_w","bevel_box_e","shaft_block_w","chain_anchor","chain_loop","carriage_beam","carriage_nut_w","carriage_shoe_e",
	"spindle_ring","face_plate","sleeve_web_w","slide_w","slide_cheek_e","latch_bolt_w","slot0","slot1_stop","lane_left_w","lane_right_e_stop","table_duct",
	"table_base","table_edge_s","table_rail_w","cart_wheel_s_w","cart_axle_n_e","cart_member_w","cart_cross","cart_motor_e","cart_seat0_w","cart_seat1_e_liner",
	"GalleryL_girder","GalleryR_ram_head0","GalleryL_ram0_sleeve","GalleryR_ram1_stage1","GalleryL_ram1_stage2","GalleryR_leaf0","GalleryL_edge0_rail","GalleryL_lever_block","GalleryR_stair_stringer1","GalleryL_endbar","GalleryR_headbar"],
	"hip_rig":["bed_plate_l","bed_leg_f_l","bed_brace_r","bed_channel_l","bed_bracket_r","slide_rail_l","slide_middle_r","carriage_rail_l","carriage_beam_r","carriage_plate","keel_saddle_l","pull_arm","drawer_stop_l","drawer_buffer_r","drawer_band_l",
	"well_floor","well_rim","stand_plate_l","stand_sill_r","stand_leg_l","stand_cap_r","bearing_l","gearbox","wheel_plate","stop_plate","stop_buffer","trunnion_l","cradle_arm_r","cradle_ring_3","cradle_post_90","cradle_pad_270","cradle_horn_30","stop_dog",
	"rack_plate_bearing","rack_leg_yoke","rack_post_cradle","rack_pad_bearing","rack_pad_yoke","rack_pad_cradle","hip_gallery_w_plate","hip_gallery_e_plate","hip_gallery_w_stair0_stringer1","hip_gallery_e_stair0_stringer1"],
	"module_supports":["sill_plate_f_l","sill_in_l","sill_out_r","sill_deck_l","jack_body_r","jack_screw_l","jack_nut_r","jack_shaft","crossbeam","crossbeam_end_r","saddle_foot_l","saddle_post_r","saddle_gusset_l","saddle_head_r","saddle_pad_l","column_foot_l","column_r","column_gusset_l",
	"column_cap_l","jaw_plate_r","jaw_block_l","jaw_rail_r","jaw_gear_r","jaw_motor_l","jaw_valves","hose_duct","jaw_hose_l0_0","jaw_hose_r1_7","hose_clip_up_r","jaw_bar_l","jaw_rack_r","jaw_head_l","jaw_pad_r"]}
var game: Node

func _initialize() -> void:call_deferred("run")

func run() -> void:
	game=await boot_workshop("foot")
	await frames(3)
	var t0:=Time.get_ticks_msec()
	var roots: Dictionary=_roots()
	for rig in roots:kit_chains(rig,roots[rig],"at home")
	var rail=game.equipment.get_equipment("leg_rail")
	rail.gallery_l=2.0;rail.gallery_r=2.0;rail._pose()
	await frames(2)
	kit_chains("leg_rig",roots.leg_rig,"walkways HIGH")
	rail.gallery_l=1.0;rail.gallery_r=1.0;rail._pose()
	await frames(2)
	await leg_rig_poses(rail,roots.leg_rig)
	var jig=game.equipment.get_equipment("foot_jig")
	var was: Array=[jig.roll_deg,jig.carriage,jig.prop_y,jig.beams_deg]
	var stops: Dictionary=jig.spec.prop.stops
	for pose in [["rolled 90, toe carriage at STOW, prop up, jaws closed",90.0,float(jig.spec.carriage.offsets.stow),float(stops.values().max()),1.0,0.0],
			["toe carriage JOINED, jaws open",0.0,0.0,0.0,0.0,0.0],
			["clamp beams half way up",0.0,float(jig.spec.carriage.offsets.stow),0.0,0.0,45.0],["clamp beams up",0.0,float(jig.spec.carriage.offsets.stow),0.0,0.0,90.0]]:
		jig.roll_deg=pose[1];jig.carriage=pose[2];jig.prop_y=pose[3];jig.beams_deg=pose[5];jig._pose()
		for id in ["clamps","toe"]:jig.kit_pose(id,pose[4])
		await frames(1)
		kit_chains("foot_jig",roots.foot_jig,pose[0])
	jig.roll_deg=was[0];jig.carriage=was[1];jig.prop_y=was[2];jig.beams_deg=was[3];jig._pose()
	await frames(2)
	var floating: Dictionary={}
	for rig in roots:floating[rig]=float_check(rig,roots[rig])
	ratchet(floating)
	await foot_rig_poses(roots.foot_rig)
	print("SUPPORT_CHAIN %d ms"%(Time.get_ticks_msec()-t0))
	var passed=checks.all(func(check):return check.passed)
	print("RIG_SUPPORT_CHAIN ","PASS " if passed else "FAIL ",checks.size()," checks")
	game.free();quit(0 if passed else 1)

## The foot rig parks in its pit, where anything below the floor counts as
## standing on it: its pieces are walked again out of the pit, at every stop
## of its three mechanisms and half way between (the mast's stages telescope, the
## cradle turns on its trunnion, the bogie leaves the pit lift's deck).
const FOOT_RIG_POSES := [["half way out of the pit",0.0,0.0,.5],["at handover",0.0,0.0,0.0],["half raised",.5,0.0,0.0],["raised at dispatch",1.0,0.0,0.0],
	["travelling",1.5,0.0,0.0],["at the leg rig",2.0,0.0,0.0],["half turned",2.5,0.0,0.0],["turned at the leg rig",3.0,0.0,0.0],
	["backed off the pallet",3.0,.5,0.0],["low at the leg rig",3.0,1.0,0.0]]
func foot_rig_poses(roots: Array) -> void:
	var carrier=game.equipment.get_equipment("foot_carrier")
	var home: Array=[carrier.path,carrier.withdrawal,carrier.park]
	for pose in FOOT_RIG_POSES:
		carrier.path=pose[1];carrier.withdrawal=pose[2];carrier.park=pose[3];carrier._pose()
		await frames(1)
		kit_chains("foot_rig",roots,pose[0])
		var loose: Array=float_check("foot_rig",roots)
		expect(loose.is_empty(),"foot_rig (%s): no piece floats%s"%[pose[0],"" if loose.is_empty() else ": "+"; ".join(loose.slice(0,6))])
	carrier.path=home[0];carrier.withdrawal=home[1];carrier.park=home[2];carrier._pose()
	await frames(1)

## The leg rig's machines at and between their stops.
const LEG_RIG_POSES := [["foot clamp down and open",{"tail_carriage":0.0}],["fork at HOLD, carriage half way",{"tail_carriage":.5,"tail_quill":.25}],["fork engaged",{"tail_carriage":0.0,"tail_quill":.85}],
	["table at the left hip, walkways between stops",{"tail_carriage":1.0,"tail_quill":0.0,"index_x":11.9,"gallery_l":.5,"gallery_r":1.5}],["cart half way down its lane",{"gallery_l":0.0,"gallery_r":0.0,"travel_z":21.0}],["cart at the bay",{"travel_z":27.65}]]
func leg_rig_poses(rail: Node, roots: Array) -> void:
	var home: Dictionary={}
	for pose in LEG_RIG_POSES:
		for key in pose[1]:
			if not home.has(key):home[key]=rail.get(key)
			rail.set(key,pose[1][key])
		rail._pose();await frames(1)
		kit_chains("leg_rig",roots,pose[0])
	for key in home:rail.set(key,home[key])
	rail._pose();await frames(1)

func _roots() -> Dictionary:
	var out: Dictionary={}
	for rig in RIGS:
		var nodes: Array=[]
		for id in RIGS[rig]:
			var eq=game.equipment.get_equipment(id)
			if eq!=null:nodes.append(eq)
		if rig=="leg_rig":nodes.append(game.equipment.get_equipment("leg_rail").layout.cradle)
		if rig=="module_supports":
			var fixture=game.find_child("bulky_fixture",true,false)
			if fixture!=null:nodes.append(fixture)
		out[rig]=nodes
	return out

# Pieces -------------------------------------------------------------------
## An oriented box: {c: centre, a: [3 axes, unit], h: half extents, lo: min y}.
static func obb(xf: Transform3D, size: Vector3) -> Dictionary:
	var axes: Array=[];var half:=Vector3.ZERO
	for i in 3:
		var column: Vector3=xf.basis[i]
		var length: float=column.length()
		axes.append(column/length if length>1e-9 else Vector3.ZERO)
		half[i]=size[i]*length/2
	var lo:=xf.origin.y
	for i in 3:lo-=absf(axes[i].y)*half[i]
	var box:=AABB(xf.origin,Vector3.ZERO)
	for sx in [-1,1]:
		for sy in [-1,1]:
			for sz in [-1,1]:box=box.expand(xf.origin+axes[0]*half.x*sx+axes[1]*half.y*sy+axes[2]*half.z*sz)
	return {"c":xf.origin,"a":axes,"h":half,"lo":lo,"aabb":box}

## Separating-axis test with a tolerance: true when no axis separates the two
## boxes by more than `tol`.
static func touching(p: Dictionary, q: Dictionary, tol: float) -> bool:
	if not p.aabb.grow(tol).intersects(q.aabb):return false
	var axes: Array=p.a.duplicate();axes.append_array(q.a)
	for i in 3:
		for j in 3:
			var cross: Vector3=p.a[i].cross(q.a[j])
			if cross.length_squared()>1e-8:axes.append(cross.normalized())
	var d: Vector3=q.c-p.c
	for axis in axes:
		if axis==Vector3.ZERO:continue
		var rp: float=0.0;var rq: float=0.0
		for i in 3:
			rp+=absf(p.a[i].dot(axis))*p.h[i]
			rq+=absf(q.a[i].dot(axis))*q.h[i]
		if absf(d.dot(axis))>rp+rq+tol:return false
	return true

## Kit pieces under `roots`, in world space: id -> [obb...] and a flat list.
func _kit_pieces(roots: Array) -> Array:
	var out: Array=[]
	for root in roots:
		for node in [root]+root.find_children("*","Node3D",true,false):
			if not node.has_meta("platform_kit_pieces"):continue
			for piece in PlatformKit.pieces_of(node):
				var box:=obb(node.global_transform*piece.xf,piece.size)
				box.id=piece.id;box.carried_by=piece.carried_by;box.node=node
				out.append(box)
	return out

## Whether `box` rests on world structure that is not this rig's own body (the
## hangar, other equipment, a host table).
func _on_structure(box: Dictionary, roots: Array, host_ok: bool) -> bool:
	if box.lo<=TOUCH:return true
	var shape:=BoxShape3D.new();shape.size=box.h*2+Vector3.ONE*TOUCH*2
	var q:=PhysicsShapeQueryParameters3D.new();q.shape=shape;q.collision_mask=PhysicsLayers.WORLD
	q.transform=Transform3D(Basis(box.a[0],box.a[1],box.a[2]),box.c)
	for hit in game.get_world_3d().direct_space_state.intersect_shape(q,16):
		var body: Node=hit.collider
		if body==null or body.has_meta("platform_kit_collision"):continue
		var own:=roots.any(func(r):return r==body or r.is_ancestor_of(body))
		if own and not host_ok:continue
		return true
	return false

func kit_chains(rig: String, roots: Array, state: String) -> void:
	var pieces: Array=_kit_pieces(roots)
	if pieces.is_empty() and not REQUIRED.has(rig):return
	var by_id: Dictionary={}
	for box in pieces:
		if not by_id.has(box.id):by_id[box.id]=[]
		by_id[box.id].append(box)
	var bad: Array=[]
	for box in pieces:
		var carrier: String=box.carried_by
		if carrier=="floor":
			if box.lo>KIT_TOUCH:bad.append("%s is %.3f m above the floor"%[box.id,box.lo])
		elif carrier=="host":
			if not _on_structure(box,roots,true):bad.append(box.id+" rests on no structure")
		elif not by_id.has(carrier):bad.append(box.id+" names a missing carrier "+carrier)
		elif not by_id[carrier].any(func(c):return touching(box,c,KIT_TOUCH)):bad.append("%s does not touch its carrier %s"%[box.id,carrier])
	# Every chain ends on the floor or a host, with no loops.
	var ends: Dictionary={}
	for box in pieces:
		var seen: Dictionary={};var id: String=box.id;var ok:=false
		while true:
			if ends.has(id):ok=ends[id];break
			if seen.has(id) or not by_id.has(id):break
			seen[id]=true
			var next: String=by_id[id][0].carried_by
			if next in ["floor","host"]:ok=true;break
			id=next
		for s in seen:ends[s]=ok
		if not ok:bad.append(box.id+"'s chain never reaches the floor")
	if state=="at home":
		for id in REQUIRED.get(rig,[]):
			if not by_id.has(id):bad.append("no piece "+id)
	bad=bad.reduce(func(acc,b):
		if not b in acc:acc.append(b)
		return acc,[])
	expect(bad.is_empty(),"%s kit pieces (%s, %d) are each carried down to the floor%s"%[rig,state,pieces.size(),"" if bad.is_empty() else ": "+"; ".join(bad.slice(0,8))])

# Floating pieces ----------------------------------------------------------
func _visible_meshes(roots: Array) -> Array:
	var out: Array=[]
	for root in roots:
		for node in root.find_children("*","MeshInstance3D",true,false):
			if not node.is_visible_in_tree() or node.mesh==null or node.has_meta("platform_kit_mesh"):continue
			if _overlay(node):continue
			var aabb: AABB=node.mesh.get_aabb()
			var xf: Transform3D=node.global_transform*Transform3D(Basis.IDENTITY,aabb.get_center())
			var box:=obb(xf,aabb.size)
			box.node=node;box.root=root
			out.append(box)
	return out

## Ghosts, cue overlays and outlines are not hardware.
static func _overlay(node: Node) -> bool:
	var at: Node=node
	while at!=null:
		var script: Script=at.get_script()
		if script!=null and (script.resource_path.ends_with("rig_target.gd") or script.resource_path.ends_with("interaction_outline.gd")):return true
		if str(at.name).to_lower().contains("ghost"):return true
		at=at.get_parent()
	return false

## Offender keys: "rig | path from its root (auto names plain) at [x, y, z]".
func _key(rig: String, box: Dictionary) -> String:
	var node: Node=box.node;var root: Node=box.root
	var parts: Array=[]
	var at: Node=node
	while at!=null and at!=root:
		var title: String=str(at.name)
		if title.begins_with("@"):title=title.split("@",false)[0]
		parts.push_front(title)
		at=at.get_parent()
	var p: Vector3=box.c.snapped(Vector3.ONE*.1)
	return "%s | %s/%s at [%.1f, %.1f, %.1f]"%[rig,_root_name(root),"/".join(parts),p.x,p.y,p.z]

## Equipment by its id; the leg rig's solids as "leg_cradle".
static func _root_name(root: Node) -> String:
	if root.get("equipment_id")!=null and not str(root.get("equipment_id")).is_empty():return str(root.get("equipment_id"))
	var script: Script=root.get_script()
	if script!=null and script.resource_path.ends_with("leg_cradle.gd"):return "leg_cradle"
	return str(root.name)

func float_check(rig: String, roots: Array) -> Array:
	var boxes: Array=_visible_meshes(roots)
	boxes.append_array(_kit_pieces(roots).map(func(b):
		b.root=b.node;return b))
	var n: int=boxes.size()
	var parent: Array=range(n)
	var find:=func(i: int) -> int:
		while parent[i]!=i:
			parent[i]=parent[parent[i]];i=parent[i]
		return i
	var order: Array=range(n)
	order.sort_custom(func(a,b):return boxes[a].aabb.position.x<boxes[b].aabb.position.x)
	for oi in n:
		var i: int=order[oi]
		var reach: float=boxes[i].aabb.end.x+TOUCH
		for oj in range(oi+1,n):
			var j: int=order[oj]
			if boxes[j].aabb.position.x>reach:break
			if touching(boxes[i],boxes[j],TOUCH):
				var a: int=find.call(i);var b: int=find.call(j)
				if a!=b:parent[a]=b
	var grounded: Dictionary={}
	for i in n:
		var r: int=find.call(i)
		if grounded.get(r,false):continue
		if _on_structure(boxes[i],roots,false):grounded[r]=true
	var out: Array=[]
	for i in n:
		if grounded.get(find.call(i),false):continue
		if boxes[i].has("id"):out.append("%s | kit %s at [%.1f, %.1f, %.1f]"%[rig,boxes[i].id,boxes[i].c.x,boxes[i].c.y,boxes[i].c.z])
		else:out.append(_key(rig,boxes[i]))
	out.sort()
	return out

func ratchet(floating: Dictionary) -> void:
	var counts: Dictionary={}
	var lines: Array=[]
	for rig in floating:
		counts[rig]=floating[rig].size()
		lines.append_array(floating[rig])
	var known: Dictionary={}
	if FileAccess.file_exists(KNOWN_PATH):known=JSON.parse_string(FileAccess.get_file_as_string(KNOWN_PATH))
	var limits: Dictionary=known.get("counts",{})
	if OS.get_environment("WRITE_SUPPORT_CHAIN")=="1":
		var raised: Array=counts.keys().filter(func(rig):return limits.has(rig) and counts[rig]>int(limits[rig]))
		if not raised.is_empty():
			expect(false,"WRITE_SUPPORT_CHAIN refused: more floating pieces on "+", ".join(raised))
			return
		var file:=FileAccess.open(KNOWN_PATH,FileAccess.WRITE)
		file.store_string(JSON.stringify({"about":"Floating rig pieces at home in the foot stage (tests/rig_support_chain_test.gd); counts only go down.","counts":counts,"floating":lines},"\t")+"\n")
		file.close()
		limits=counts.duplicate()
		known={"floating":lines}
	var listed: Dictionary={}
	for line in known.get("floating",[]):listed[line]=true
	for rig in counts:
		var limit: int=int(limits.get(rig,0))
		print("SUPPORT_CHAIN %s %d floating (limit %d)"%[rig,counts[rig],limit])
		expect(counts[rig]<=limit,"%s: %d floating pieces, limit %d%s"%[rig,counts[rig],limit,"" if counts[rig]<=limit else ": "+"; ".join(floating[rig].filter(func(l):return not listed.has(l)).slice(0,6))])
		if counts[rig]<limit:expect(false,"%s: %d floating pieces, under the limit %d: lower tests/support_chain_known.json (WRITE_SUPPORT_CHAIN=1)"%[rig,counts[rig],limit])
	var new: Array=lines.filter(func(l):return not listed.has(l))
	expect(new.is_empty(),"no new floating pieces"+("" if new.is_empty() else ": "+"; ".join(new.slice(0,8))))
