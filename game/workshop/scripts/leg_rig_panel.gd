extends RefCounted
## The leg rig's hand controls (rig redesign, leg.md; language Part A): one
## kit handle per mechanism, each on or beside the part it moves. No boxes and
## no taps: hold E and move the handle, or haul the lift's chain with S and W.
##   clamp        ① Foot clamp: grab handle on the left fork arm (heavy)
##   lift         ② Foot clamp lift: hand chain off the portal's left leg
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
## Each tower's lever: outward from its lane, its height, and in from the base
## plate's edge. TOWER_POST is its post's axis in from that edge, behind the
## raked lever (leg_holder_look.gd leads the conduit down it).
const TOWER_LEVER = Vector3(3.5,.7,.42)
const TOWER_POST = .4928
## Where the valve blocks sit on what carries them, which leg_station_look.gd
## draws: the height of the clamp levers' arms; per walkway side the block's x
## and z from the lever, and its height off the deck.
const CLAMP_SEAT = .4528
const WALKWAY_SEAT = {-1:[-.033,0.0,.548],1:[.033,0.0,.548]}
## The lift's line shaft over the crosshead's top, and its chain's drop: the
## loop turns back 0.55 m over the floor.
const LINE_SHAFT = .14
const LIFT_DROP = 5.85

static func build(rail) -> void:
	var game=rail.game
	var kit=RigControls.new();rail.add_child(kit);kit.setup(game,rail)
	rail.kit=kit
	var spec: Dictionary=rail.spec
	# ① On the left arm: its handle stands on the slide's follower, in the
	# sleeve's open outer side.
	var clamp_mount=_mount(rail,"FootClampMount")
	var t: Dictionary=spec.tailstock
	var back: float=-float(t.arm_length)+.05
	# Its frame: +x along the arm (the path), +y out of the sleeve's outer face,
	# so the D-handle stands out from the slot. Its bar stands square to the
	# arm, fitted to the sleeve's height: along the arm its home end would be
	# inside the carriage.
	var arm_x: float=-float(t.arm[1])-.04
	kit.add({"id":"clamp","type":"grab","label":"Foot clamp","mount":clamp_mount,"at":Vector3(arm_x,back+.05,0),"basis":Basis(Vector3(0,1,0),Vector3(-1,0,0),Vector3(0,0,1)),
		"weight":"heavy","radius":.13,"guide":false,"path":[Vector3.ZERO,Vector3(float(t.quill.engaged),0,0)],"lock":1.0,"across":true,"span":float(t.arm_half)*2-.02,
		"stand":Vector3(float(spec.station_x)-1.85,.05,8.1),"lamp":Vector3(-float(t.arm[1])+.05,back+.075,-float(t.arm_half)),"lamp_normal":Vector3(0,0,-1)})
	# ② A hand chain down the left leg's hip side: its wheel, level with the
	# line shaft on the crosshead, turns both lead screws. One metre of chain is
	# one metre of lift. S hauls the outer strand down and the clamp with it.
	# The lamp is on the leg's face, seen past the chain.
	var wheel: Vector3=lift_wheel(spec)
	kit.add({"id":"lift","type":"chain","label":"Foot clamp lift","mount":rail,"at":wheel,
		"side":-1.0,"drop":LIFT_DROP,"hands":[wheel.y-1.72,wheel.y-.82],"per_unit":kit.OWN.chain.FASTEST/float(rail.CARRIAGE_SPEED)*(float(t.parked_axis)-float(spec.lying_y)),"hauls":-1,
		"lamp":Vector3(float(spec.station_x)-float(t.legs[1])+.07,1.5,float(t.z[1])),"lamp_normal":Vector3.BACK,"stand":Vector3(wheel.x-.79,.05,wheel.z+.23)})
	# ③ The table's selector on a post by the sole: PARK on your left, a long
	# gap, BUILD, a short gap, LEFT HIP on your right (|____|__|).
	var table_root=TABLE_POST+Vector3(0,.58,0)
	kit.add({"id":"table","type":"selector","label":"Table lever","mount":rail,"at":table_root,"basis":Basis(Vector3(-1,0,0),Vector3.UP,Vector3(0,0,-1)),
		"post":true,"gate":"table","notches":[{"angle":-25.0},{"angle":8.33},{"angle":25.0}],"stand":Vector3(TABLE_POST.x,.05,TABLE_POST.z-.85),
		"lamp":true,"hoses":true})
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
			"lamp":true})
	# ⑤ The leg cart's jog lever on a post at the table's hip-end edge: push the
	# knob toward the bay. You stand beside it, off the table's edge.
	var cart_mount=_mount(rail,"LegCartLeverMount")
	kit.add({"id":"cart","type":"jog","label":"Leg cart","mount":cart_mount,"at":Vector3(0,.6,0),"basis":Basis(Vector3(0,0,1),Vector3.UP,Vector3(-1,0,0)),
		"post":true,"stand_offset":Vector3(.8,0,0),"lamp":true})
	# ⑥ A jog lever on a post on each tower's base plate, in front of the column:
	# up stands the leg up and seats it; down lowers it.
	var towers: Dictionary=spec.towers
	for lane in ["left","right"]:
		var side: float=LANE_SIDE[lane]
		var x: float=float(spec.lanes[lane])+side*TOWER_LEVER.x
		var root=Vector3(x,TOWER_LEVER.y,float(towers.base_z[0])+TOWER_LEVER.z)
		kit.add({"id":"tower_"+lane,"type":"jog","label":"Tower","mount":rail,"at":root,"basis":_raked(Vector3(0,0,-1)),"post":true,
			"stand":Vector3(x,.05,float(towers.base_z[0])-.4),"lamp":true})
	# ⑦ One jog lever per strongback, raked toward you at the cart's foot end
	# (it rides the cart): up grabs, down releases and folds.
	for lane in ["left","right"]:
		var clamp_post=_mount(rail,"LegClampsMount_"+lane)
		rail.set_meta("clamps_"+lane,clamp_post)
		var root=Vector3(0,.66,0)
		kit.add({"id":"clamps_"+lane,"type":"jog","label":lane.capitalize()+" leg clamps","mount":clamp_post,"at":root,"basis":_raked(Vector3(0,0,-1)),"length":.42,
			"stand_offset":Vector3(0,0,-.85),"lamp":true})
	# LEG CART (approved name) stencilled on the cart's right side member,
	# facing the table lever's side of the hangar; it rides the cart.
	var cart_side: Node3D=rail.get_meta("clamps_right")
	var stencil=Label3D.new();stencil.name="LegCartStencil";cart_side.add_child(stencil)
	stencil.text="LEG CART";stencil.font_size=40;stencil.pixel_size=.004;stencil.outline_size=0
	stencil.modulate=Color("c8cec4");stencil.position=Vector3(.156,.22,3.15);stencil.rotation.y=PI/2
	sync(rail)

## The lift's chain wheel, on the end of a shaft square to the line shaft
## (leg_station_look.gd draws its bevel box against the left screw's).
static func lift_wheel(spec: Dictionary) -> Vector3:
	var t: Dictionary=spec.tailstock
	return Vector3(float(spec.station_x)-float(t.legs[1])-.02,float(t.top)+LINE_SHAFT,float(t.z[1])+.12)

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
