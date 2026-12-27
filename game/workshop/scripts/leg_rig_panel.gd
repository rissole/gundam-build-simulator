extends RefCounted
## The leg rig's hand controls (rig redesign, leg.md; language Part A): one
## kit handle per mechanism, each on or beside the part it moves. No boxes and
## no taps: hold E and move the handle, or haul the lift's chain with S and W.
##   clamp        ① Foot clamp: grab handle on the left fork arm (heavy)
##   lift         ② Foot clamp lift: hand chain off the portal's left leg
##   table        ③ Table lever: selector on a post by the sole
##   walkway_l/r  ④ Walkway lever: selector on each deck, past the stair head
##   cart         ⑤ Leg cart: the drive bar over the step at the cart's foot
##                end; you ride the step (W and S)
##   tower_left/right ⑥ Tower: one dock button on a post on each tower's base
##                plate, held; it knows the only way left
##   clamps_left/right ⑦ Left / Right leg clamps: a two-handed sprung handle
##                under the foot end of each strongback's beam, at its back
##   hip          ⑧ Hip clamp: a hand wheel on a post behind its track
##   roll         ⑨ Leg roll: the roll ring on the back of the hip clamp's
##                column (design/legs/turnover.md)
## With the hip and foot clamps both holding the leg, ② lifts the leg. Mounts that ride a mechanism (the fork's
## carriage, a walkway deck, the cart, a strongback) are posed in sync().
const RigKit = preload("res://scripts/rig_kit.gd")
const LANE_SIDE = {"left":-1.0,"right":1.0}
## Positions relative to the table (index_x) or the cart (travel_z).
## The ride step at the cart's foot-end east corner, about the lane's centre
## and the trunnion (leg_cradle.gd's solids, leg_station_look.gd's drawing):
## the deck, its crosshead under the drive bar and the arm that carries both
## off the cart's side. Its underside clears every duct and rail on the floor;
## hidden ramps (`ramp`: their runs, foot end and outboard) make it a walked
## step, not a jump. The side toward the leg has none: it would crowd the
## standing foot.
const RIDE = {"x":[1.23,1.83],"z":[-5.44,-4.49],"y":[.08,.10],"ramp":{"s":.143,"e":.25},"toe":.025,"head":{"x":[1.50,1.95],"y":[.10,.30],"z":[-4.49,-4.35]},
	"arm":{"x":[1.83,1.95],"y":[.24,.36],"z":[-4.49,-2.6]},"post":Vector3(1.535,.30,-4.42),"stand":-5.05}
## The clamp handles' pivot in the holder's frame (x outward): under the beam's
## foot end, over the couplings of its valve block and a little to its leg
## side, so the bar clears the ride step's arm and passes between the cart's
## cradle walls as the beam tilts. Lying, the pivot is 0.80 m up; docked, 2.25.
const CLAMP_HANDLE = Vector3(2.13,.85,1.55)
## Where a person works it, from the pivot: outward, and out from the foot end
## of a lying beam or from the back of a standing one. Docked, that is far
## enough in to see both clamps past the beam.
const CLAMP_STAND = {"lying":Vector2(.1,.85),"docked":Vector2(-.6,1.35)}
const WALKWAY_LEVER = Vector3(2.27,0,12.32)
const TABLE_POST = Vector3(16.95,0,7.0)
## Each tower's dock button: its post outward from its lane and in from the
## base plate's edge (leg_holder_look.gd leads the conduit down it), the height
## of its housing's top and the rake of that top toward the operator (radians).
const TOWER_X = 3.5
const TOWER_POST = .4928
const TOWER_TOP = 1.04
const TOWER_RAKE = .5
## The underside of the seat its housing stands on: the conduit's upper end.
const TOWER_SEAT = .86
## Where the valve blocks sit on what carries them, which leg_station_look.gd
## draws: per walkway side the block's x and z from the lever, and its height
## off the deck.
const WALKWAY_SEAT = {-1:[-.033,0.0,.548],1:[.033,0.0,.548]}
## The lift's line shaft over the crosshead's top, and its chain's drop: the
## loop turns back 0.55 m over the floor.
const LINE_SHAFT = .14
const LIFT_DROP = 5.85
## The roll ring on the hip clamp's column: its axis's height, and the back of
## the ring from the column's middle (leg_holder_look.gd draws the bearing
## behind it and the fixed spindle through it, whose arm carries the detent).
## Its top passes under the clamp's ram, drawn back when the clamp is parked,
## and its rim behind the carriage.
const ROLL_HUB = Vector3(0,1.30,.505)
const ROLL_DETENT = Vector3(-.43,.47,.13)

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
	# Above the cradle stop the stair no longer sees the lever over the lip.
	# The same selector has a linked grip under the inner beam for the descent.
	for side in ["walkway_l","walkway_r"]:
		var s: float=-1.0 if side=="walkway_l" else 1.0
		var deck_mount=_mount(rail,"WalkwayLeverMount_"+side.right(1))
		rail.set_meta(side,deck_mount)
		var root=Vector3(0,.55,0)
		kit.add({"id":side,"type":"selector","label":"Walkway lever","mount":deck_mount,"at":root,"basis":Basis(Vector3(0,0,1),Vector3.UP,Vector3(-1,0,0)),
			"under_grip":Vector3(0,-.82,-s*.17),"under_above":float(spec.galleries.heights[2]),
			"notches":[{"angle":-25.0},{"angle":0.0},{"angle":25.0}],"stand_offset":Vector3(s*.35,0,0),"stand_on_mount":true,
			"lamp":true})
	# ⑤ The leg cart's drive bar over its step: you ride facing the bay, so the
	# bar's +z looks back at you. The mount is the step's deck at the bar's post.
	var ride_mount=_mount(rail,"LegCartRideMount")
	var axle: float=RIDE.post.y-float(RIDE.y[1])+RigKit.at("ride_bar","Bar").origin.y
	kit.add({"id":"cart","type":"ride","label":"Leg cart","mount":ride_mount,"at":Vector3(0,axle,0),"basis":Basis(Vector3.UP,PI),
		"stand_offset":Vector3(0,0,float(RIDE.stand)-RIDE.post.z),"stand_on_mount":true,"radius":.16,"lamp":true})
	# ⑥ One dock button on a post on each tower's base plate, in front of the
	# column, raked at your hand while you look up at the hip.
	var towers: Dictionary=spec.towers
	var down: Vector3=Vector3(0,-sin(TOWER_RAKE),-cos(TOWER_RAKE));var cap: Vector3=Vector3(0,cos(TOWER_RAKE),-sin(TOWER_RAKE))
	for lane in ["left","right"]:
		var x: float=float(spec.lanes[lane])+LANE_SIDE[lane]*TOWER_X
		var housing: float=RigKit.at("palm_button","Cap").origin.y
		kit.add({"id":"tower_"+lane,"type":"press","label":"Tower","mount":rail,"at":Vector3(x,TOWER_TOP,float(towers.base_z[0])+TOWER_POST+cap.z*housing),
			"basis":Basis(cap.cross(down),cap,down),"post":true,"radius":.16,"stand":Vector3(x,.05,float(towers.base_z[0])-.4),"lamp":true})
	# ⑦ One sprung handle per strongback, hung from its beam. Open it points
	# along the beam, away from it; closed it stands out behind. So releasing a
	# docked leg and closing on one lying at the table are both a pull down.
	for lane in ["left","right"]:
		var beam=_mount(rail,"LegClampsMount_"+lane)
		rail.set_meta("clamps_"+lane,beam)
		kit.add({"id":"clamps_"+lane,"type":"throw","label":lane.capitalize()+" leg clamps","mount":beam,
			"at":Vector3(LANE_SIDE[lane]*CLAMP_HANDLE.x,CLAMP_HANDLE.y,CLAMP_HANDLE.z),"basis":Basis(Vector3(0,0,1),Vector3(0,-1,0),Vector3(1,0,0)),
			"radius":.16,"stand_fn":clamp_stand.bind(rail,lane),"lamp":true})
	# ⑧ The hip clamp's wheel, turned toward the leg's ball so the clamp is seen
	# crossing from the right and closing. Four turns take it all the way. Its
	# drive housing (leg_cradle.gd's HeadstockDrive) stands beside the track.
	var wheel_at: Vector3=AssemblyRuntime.vec(spec.headstock.wheel.at)
	var facing:=Basis(Vector3.UP,deg_to_rad(float(spec.headstock.wheel.yaw)))
	kit.add({"id":"hip","type":"wheel","label":"Hip clamp","mount":rail,"at":wheel_at,"basis":facing,"radius":.2,
		"units_per_turn":.25,"clockwise":1.0,"range":[0.0,1.0],"settle":[0.0,1.0],"lamp":true,"stand":Vector3(wheel_at.x,.05,wheel_at.z)+facing.z*.85})
	# ⑨ The ring turns with the leg on the clamp's column, facing the bay: the
	# axis is the leg's, so hand and leg go round the same way. Worked from its
	# left, where the near pins come down as the leg goes rear up, and far enough
	# back to see the leg past them. It goes all the way round, so there is always
	# a pin at hand height.
	var column:=_mount(rail,"HipClampMount");var ring:=_mount(rail,"LegRollMount")
	kit.add({"id":"roll","type":"ring","label":"Leg roll","mount":ring,"at":Vector3.ZERO,"radius":.1,"speed":float(rail.ROLL_SPEED),"range":[0.0,180.0],"model":"full_ring",
		"detent":{"mount":column,"at":ROLL_HUB+ROLL_DETENT},"keep":leg_marks.bind(rail),"lamp":true,"stand_offset":Vector3(-.75,0,1.15)})
	# LEG CART (approved name) stencilled on the cart's right side member,
	# facing the table lever's side of the hangar; it rides the cart.
	var side := Vector3(float(rail.spec.holder.bogie.member[1])+.001,.22,-1.0)-Vector3(RIDE.post.x,RIDE.y[1],RIDE.post.z)
	preload("res://scripts/primitives.gd").stencil(ride_mount,"LEG CART",side,.60,PI/2)
	sync(rail)

## The hip clamp wheel's upright on the floor, its face the wheel's 0.155 m flange depth
## behind the rim.
static func drive_post(wheel: Dictionary) -> Transform3D:
	var facing := Basis(Vector3.UP,deg_to_rad(float(wheel.yaw)))
	return Transform3D(facing,Vector3(wheel.at[0],0,wheel.at[2])-facing.z*.215)

## The leg on its axis, from the hip clamp's cup to the knee: what the roll
## ring keeps in view.
static func leg_marks(rail) -> Array:
	var frame: Transform3D=rail.snapshot_pose(rail._state()).frame
	return [frame*Vector3(0,8.2,0),frame*Vector3(0,4.8,0)]

## The lift's chain wheel, on the end of a shaft square to the line shaft
## (leg_station_look.gd draws its bevel box against the left screw's).
static func lift_wheel(spec: Dictionary) -> Vector3:
	var t: Dictionary=spec.tailstock
	return Vector3(float(spec.station_x)-float(t.legs[1])-.02,float(t.top)+LINE_SHAFT,float(t.z[1])+.12)

## A strongback's frame (the holder's axes: y along the beam from the sole, z
## toward its back), read from its beam's solid.
static func strongback(rail, lane: String) -> Transform3D:
	var beam: Array=rail.spec.holder.beam
	var middle:=Vector3(LANE_SIDE[lane]*(float(beam[0][0])+float(beam[0][1])),float(beam[1][0])+float(beam[1][1]),float(beam[2][0])+float(beam[2][1]))/2
	return rail.layout.cradle.pieces["CradleBeam_"+("L" if lane=="left" else "R")].body.global_transform*Transform3D(Basis.IDENTITY,-middle)

static func clamp_stand(rail, lane: String) -> Vector3:
	var frame:=strongback(rail,lane);var docked: bool=frame.basis.y.y>.7
	var from: Vector2=CLAMP_STAND.docked if docked else CLAMP_STAND.lying
	var pivot: Vector3=frame*Vector3(LANE_SIDE[lane]*(CLAMP_HANDLE.x+from.x),CLAMP_HANDLE.y,CLAMP_HANDLE.z)
	return Vector3(pivot.x,.05,pivot.z+(from.y if docked else -from.y))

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
	var column: Node3D=rail.get_node_or_null("HipClampMount")
	if column!=null:
		var hs: Dictionary=spec.headstock
		column.global_position=Vector3(lerpf(hs.parked_x,spec.station_x,clampf(rail.headstock/.7,0,1)),0,(float(hs.track_z[0])+float(hs.track_z[1]))/2)
		(rail.get_node("LegRollMount") as Node3D).global_transform=column.global_transform*Transform3D(Basis(Vector3.BACK,deg_to_rad(rail.roll_deg)),ROLL_HUB)
	var ride: Node3D=rail.get_node_or_null("LegCartRideMount")
	if ride!=null:ride.global_position=Vector3(rail.index_x+RIDE.post.x,RIDE.y[1],rail.travel_z+RIDE.post.z)
	var g: Dictionary=spec.galleries
	for side in ["walkway_l","walkway_r"]:
		if not rail.has_meta(side):continue
		var value: float=rail.gallery_l if side=="walkway_l" else rail.gallery_r
		var deck: float=lerpf(g.heights[1],rail.gallery_high(),clampf(value-1,0,1))
		var s: float=-1.0 if side=="walkway_l" else 1.0
		(rail.get_meta(side) as Node3D).global_position=Vector3(rail.index_x+s*WALKWAY_LEVER.x,deck,WALKWAY_LEVER.z)
	for lane in ["left","right"]:
		if not rail.has_meta("clamps_"+lane):continue
		(rail.get_meta("clamps_"+lane) as Node3D).global_transform=strongback(rail,lane)
