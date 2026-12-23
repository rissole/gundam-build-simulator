extends RefCounted
## The leg rig's hand controls (rig redesign, leg.md; language Part A): one
## kit handle per mechanism, each on or beside the part it moves. No boxes, no
## keys and no taps: hold E and move the handle.
##   clamp        ① Foot clamp: grab handle on the left fork arm (heavy)
##   lift         ② Foot clamp lift: jog lever on the portal's left leg
##   table        ③ Table lever: selector on a post by the sole
##   walkway_l/r  ④ Walkway lever: selector on each deck, past the stair head
##   cart         ⑤ Leg cart: jog lever on a post at the table's hip end
##   tower_left/right ⑥ Tower: jog lever on a post on each tower's base plate
##   clamps_left/right ⑦ Left / Right leg clamps: jog lever per strongback,
##                on a bracket at the cart's foot end
## The turnover and the hip clamp are parked (decision B4-B7): their code and
## commands stay, with no control. Mounts that ride a mechanism (the fork's
## carriage, a walkway deck, the table, the cart) are posed in sync().
const LANE_SIDE = {"left":-1.0,"right":1.0}
const RAKE = 30.0
## Positions relative to the table (index_x) or the cart (travel_z).
const CART_POST = Vector3(2.82,0,18.42)
const CLAMP_POST = Vector3(2.1,0,-4.15)
const WALKWAY_LEVER = Vector3(2.27,0,12.32)
const TABLE_POST = Vector3(16.95,0,7.0)

static func build(rail) -> void:
	var game=rail.game
	var kit=RigControls.new();rail.add_child(kit);kit.setup(game,rail)
	rail.kit=kit
	var spec: Dictionary=rail.spec
	var slate: Material=game.material(RigControls.SLATE,.0)
	# ① On the left arm: its handle runs in a slot along the sleeve's outer face.
	var clamp_mount=_mount(rail,"FootClampMount")
	var t: Dictionary=spec.tailstock
	var back: float=-float(t.arm_length)+.05
	# Its frame: +x along the arm (the path), +y out of the sleeve's outer face,
	# so the D-handle stands out from the slot. Its bar stands square to the
	# arm, fitted to the sleeve's height: along the arm its home end would be
	# inside the carriage.
	var arm_x: float=-float(t.arm[1])-.04
	kit.add({"id":"clamp","type":"grab","label":"Foot clamp","mount":clamp_mount,"at":Vector3(arm_x,back+.05,0),"basis":Basis(Vector3(0,1,0),Vector3(-1,0,0),Vector3(0,0,1)),
		"weight":"heavy","radius":.13,"path":[Vector3.ZERO,Vector3(float(t.quill.engaged),0,0)],"lock":1.0,"across":true,"span":float(t.arm_half)*2-.02,
		"stand":Vector3(float(spec.station_x)-1.85,.05,8.1),"lamp":Vector3(-float(t.arm[1])+.05,back+.03,-float(t.arm_half)),"lamp_normal":Vector3(0,0,-1)})
	# ② On a bracket bolted to the portal's left leg, its west face at 0.88 m;
	# the shaft rakes toward you, so the knob goes up to raise and down to lower.
	var leg_face: float=float(spec.station_x)-float(t.legs[1])
	var lift_at=Vector3(leg_face-.15,.88,(float(t.z[0])+float(t.z[1]))/2)
	kit.add({"id":"lift","type":"jog","label":"Foot clamp lift","mount":rail,"at":lift_at,"basis":_raked(Vector3(-1,0,0)),"length":.42,
		"stand":Vector3(leg_face-.95,.05,lift_at.z),"lamp":Vector3(leg_face-.1,lift_at.y-.01,lift_at.z+.1)})
	# A shelf off the leg under the valve block's seat.
	var lift_seat: AABB=kit.parts.lift.wedge
	_bracket(rail,Vector3(lift_seat.position.x,lift_seat.position.y-.03,lift_at.z),Vector3(leg_face,lift_seat.position.y-.03,lift_at.z),Vector3(.2,.06,.2),slate)
	# ③ The table's selector on a post by the sole: PARK on your left, a long
	# gap, BUILD, a short gap, LEFT HIP on your right (|____|__|).
	var table_root=TABLE_POST+Vector3(0,.58,0)
	kit.add({"id":"table","type":"selector","label":"Table lever","mount":rail,"at":table_root,"basis":Basis(Vector3(-1,0,0),Vector3.UP,Vector3(0,0,-1)),
		"post":true,"gate":"table","notches":[{"angle":-25.0},{"angle":8.33},{"angle":25.0}],"stand":Vector3(TABLE_POST.x,.05,TABLE_POST.z-.85),
		"lamp":Vector3(TABLE_POST.x,.33,TABLE_POST.z-.05),"lamp_normal":Vector3(0,0,-1)})
	# ④ A selector on a block bolted to each deck just past the stair head; you
	# stand on the deck beside it, between the block and the outer rail (0.85 m
	# of deck: the stand clears both). Back STOW, upright LOW, forward HIGH.
	for side in ["walkway_l","walkway_r"]:
		var s: float=-1.0 if side=="walkway_l" else 1.0
		var deck_mount=_mount(rail,"WalkwayLeverMount_"+side.right(1))
		rail.set_meta(side,deck_mount)
		var root=Vector3(0,.55,0)
		kit.add({"id":side,"type":"selector","label":"Walkway lever","mount":deck_mount,"at":root,"basis":Basis(Vector3(0,0,1),Vector3.UP,Vector3(-1,0,0)),
			"notches":[{"angle":-25.0},{"angle":0.0},{"angle":25.0}],"stand_offset":Vector3(s*.35,0,0),"stand_on_mount":true,
			"lamp":Vector3(0,root.y-.13,-.11)})
		# The lever block: deep slate, bolted to the deck under the gate box.
		var under: AABB=kit.parts[side].under
		var foot: Vector3=Vector3(under.get_center().x,0,under.get_center().z)
		_bracket(deck_mount,foot,foot+Vector3(0,under.position.y,0),Vector3(under.size.x,0,under.size.z),game.material(RigControls.DEEP,.0),true)
	# ⑤ The leg cart's jog lever on a post at the table's hip-end edge: push the
	# knob toward the bay. You stand beside it, off the table's edge.
	var cart_mount=_mount(rail,"LegCartLeverMount")
	kit.add({"id":"cart","type":"jog","label":"Leg cart","mount":cart_mount,"at":Vector3(0,.6,0),"basis":Basis(Vector3(0,0,1),Vector3.UP,Vector3(-1,0,0)),
		"post":true,"stand_offset":Vector3(.8,0,0),"lamp":Vector3(.05,.38,0),"lamp_normal":Vector3(1,0,0)})
	# ⑥ A jog lever on a post on each tower's base plate, in front of the column:
	# up stands the leg up and seats it; down lowers it.
	var towers: Dictionary=spec.towers
	for lane in ["left","right"]:
		var side: float=LANE_SIDE[lane]
		var x: float=float(spec.lanes[lane])+side*3.5
		var root=Vector3(x,.7,float(towers.base_z[0])+.42)
		kit.add({"id":"tower_"+lane,"type":"jog","label":"Tower","mount":rail,"at":root,"basis":_raked(Vector3(0,0,-1)),"post":true,"post_gap":.2,
			"stand":Vector3(x,.05,float(towers.base_z[0])-.4),"lamp":Vector3(x,.38,root.z-.05),"lamp_normal":Vector3(0,0,-1)})
	# ⑦ One jog lever per strongback, raked toward you at the cart's foot end
	# (it rides the cart): up grabs, down releases and folds.
	for lane in ["left","right"]:
		var clamp_post=_mount(rail,"LegClampsMount_"+lane)
		rail.set_meta("clamps_"+lane,clamp_post)
		var root=Vector3(0,.66,0)
		kit.add({"id":"clamps_"+lane,"type":"jog","label":lane.capitalize()+" leg clamps","mount":clamp_post,"at":root,"basis":_raked(Vector3(0,0,-1)),"length":.42,
			"stand_offset":Vector3(0,0,-.85),"lamp":Vector3(0,.47,-.05),"lamp_normal":Vector3(0,0,-1)})
		# A cantilever bracket from the cart's side member and a short post.
		_bracket(clamp_post,Vector3(0,.3,1.16),Vector3(0,.4,-.08),Vector3(.14,0,0),slate,true)
		var seat: AABB=kit.parts["clamps_"+lane].wedge
		var seat_z: float=seat.get_center().z
		_bracket(clamp_post,Vector3(0,.4,seat_z),Vector3(0,seat.position.y,seat_z),Vector3(.1,0,.1),slate,true)
	# LEG CART (approved name) stencilled on the cart's right side member,
	# facing the table lever's side of the hangar; it rides the cart.
	var cart_side: Node3D=rail.get_meta("clamps_right")
	var stencil=Label3D.new();stencil.name="LegCartStencil";cart_side.add_child(stencil)
	stencil.text="LEG CART";stencil.font_size=40;stencil.pixel_size=.004;stencil.outline_size=0
	stencil.modulate=Color("c8cec4");stencil.position=Vector3(.156,.22,3.15);stencil.rotation.y=PI/2
	sync(rail)

## A jog lever's frame whose shaft rakes `toward` the operator by RAKE above
## level: +x (the positive throw) points up, so the knob rises on a push.
static func _raked(toward: Vector3) -> Basis:
	var r: float=deg_to_rad(RAKE)
	var shaft: Vector3=toward*cos(r)+Vector3.UP*sin(r)
	var up: Vector3=Vector3.UP*cos(r)-toward*sin(r)
	return Basis(up,shaft,up.cross(shaft))

static func _mount(rail, name: String) -> Node3D:
	var node=Node3D.new();node.name=name;rail.add_child(node)
	return node

## A slate block spanning `a` to `b` (its two other sizes from `size`), so the
## handle's valve block is bolted to what carries it.
static func _bracket(parent: Node3D, a: Vector3, b: Vector3, size: Vector3, mat: Material, along_y: bool = false) -> MeshInstance3D:
	var extent: Vector3=(b-a).abs()
	var box: Vector3=Vector3(maxf(extent.x,size.x),maxf(extent.y,size.y),maxf(extent.z,size.z))
	if along_y:box=Vector3(maxf(extent.x,size.x),maxf(extent.y,.02),maxf(extent.z,size.z))
	var mesh=MeshInstance3D.new();var shape=BoxMesh.new();shape.size=box;mesh.mesh=shape
	mesh.material_override=mat;mesh.position=(a+b)/2;mesh.name="Bracket"
	mesh.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	parent.add_child(mesh)
	return mesh

## Moves the mounts that ride a mechanism.
static func sync(rail) -> void:
	var spec: Dictionary=rail.spec
	var clamp_mount: Node3D=rail.get_node_or_null("FootClampMount")
	if clamp_mount!=null:
		var axis: float=float(spec.lying_y)+rail.roll_height_m
		var tail_axis: float=lerpf(axis,float(spec.tailstock.parked_axis),rail.tail_carriage)
		var frame: Transform3D=rail.layout.cradle.spindle_frame(tail_axis,rail.roll_deg)
		clamp_mount.global_transform=frame.orthonormalized()
	var cart: Node3D=rail.get_node_or_null("LegCartLeverMount")
	if cart!=null:cart.global_position=Vector3(rail.index_x+CART_POST.x,0,CART_POST.z)
	var g: Dictionary=spec.galleries
	for side in ["walkway_l","walkway_r"]:
		if not rail.has_meta(side):continue
		var value: float=rail.gallery_l if side=="walkway_l" else rail.gallery_r
		var deck: float=lerpf(g.heights[1],g.heights[2],clampf(value-1,0,1))
		var s: float=-1.0 if side=="walkway_l" else 1.0
		(rail.get_meta(side) as Node3D).global_position=Vector3(rail.index_x+s*WALKWAY_LEVER.x,deck,WALKWAY_LEVER.z)
	for lane in ["left","right"]:
		if not rail.has_meta("clamps_"+lane):continue
		(rail.get_meta("clamps_"+lane) as Node3D).global_position=Vector3(rail.index_x+LANE_SIDE[lane]*CLAMP_POST.x,0,rail.travel_z+CLAMP_POST.z)
