extends RefCounted
## Transforms from the design's stand seat, in metres. Each stroke is absolute
## so a restored grip can redraw directly without replaying earlier motions.
const BENCH := Vector3(1.64,0,0)
const LOWER_EYE := Vector3(.701,.092,.452)
const UPPER_EYE := Vector3(.701,1.030,-.268)
static var ROD := (UPPER_EYE - LOWER_EYE).normalized()
const FAN_AXIS := Vector3(0,.879,0)
# Volume centroids of the exported meshes, weighted by the stock masses.
const BASE_CENTRE := Vector3(-.000175,.048025,.040909)
const RIGHT_CENTRE := Vector3(.673736,.78099,.04632)

static func about(pivot: Vector3, axis: Vector3, angle: float) -> Transform3D:
	var turn := Basis(axis,angle)
	return Transform3D(turn,pivot-turn*pivot)

## An inverted hub on the deck, the plate lowered onto it. Lift first, roll
## about the joined load's centre above the deck, then cross to the pilot.
static func base(t: float) -> Transform3D:
	var roll := inverse_lerp(.2,.5,clampf(t,.2,.5))
	var over := inverse_lerp(.5,.8,clampf(t,.5,.8))
	var down := inverse_lerp(.8,1.0,clampf(t,.8,1))
	var rise := lerpf(.220-BASE_CENTRE.y,.82,minf(t*5,1))
	rise = lerpf(rise,.30+BASE_CENTRE.y,over)
	rise -= down*.30
	var centre := BENCH*(1-over)+Vector3(BASE_CENTRE.x,rise,BASE_CENTRE.z)
	var rotation := Basis(Vector3.RIGHT,PI*(1-roll))
	return Transform3D(rotation,centre-rotation*BASE_CENTRE)

## The left side crosses first. Both locating pins stay above the baseplate
## throughout the traverse. The final 300 mm is straight down.
static func gate(t: float) -> Transform3D:
	var across := inverse_lerp(.25,.75,clampf(t,.25,.75))
	var height := .30*clampf(minf(t,1-t)*4,0,1)
	return Transform3D(Basis.IDENTITY,BENCH*(1-across)+Vector3.UP*height)

## The lower pin is fixed. First take the 12 degrees out of the lean, then
## turn four times. Opposite threads advance the upper rod by twice the pitch.
static func brace(number: String, side: float, swing: float, wind: float) -> Transform3D:
	var pivot := LOWER_EYE*Vector3(side,1,1)
	var lean := about(pivot,Vector3.RIGHT,deg_to_rad(12)*(1-swing))
	match number:
		"HD-519","N-24019":
			var spin := about(pivot,ROD,TAU*4*wind) if number=="HD-519" else Transform3D.IDENTITY
			return lean*spin.translated(ROD*(-.012*(1-wind)))
		"HD-521":return lean*Transform3D(Basis.IDENTITY,ROD*(-.024*(1-wind)))
		"HD-520":return lean
	return Transform3D.IDENTITY

## Six coils and the housing remain still. The cup turns on the shaft.
static func fan(rotor: bool, turns: float, insertion: float) -> Transform3D:
	var rotation := about(FAN_AXIS,Vector3.FORWARD,TAU*turns) if rotor else Transform3D.IDENTITY
	return rotation.translated(Vector3.BACK*.10*(1-minf(insertion/.8,1)))

# Feed the free end through the opening ahead of the flange. Fold the
# last 32 mm at the elbow without scaling the plug or moving the solder.
static func fan_lead(p: Vector3, insertion: float) -> Vector3:
	if p.y>=.79:return p
	var angle := PI*.5*(1-smoothstep(.80,1.0,insertion))
	return p+Vector3(0,.032*(1-cos(angle)),.032*sin(angle))

## With the shelf between the gates, come in from the open front. Keep
## the box clear of the rails until straight above all four feet.
static func box(t: float) -> Transform3D:
	var down := clampf((t-.75)*4,0,1)
	var over := clampf((t-.35)/.30,0,1)
	var lift := minf(t*4,1)
	var front := minf(clampf((t-.20)/.15,0,1),clampf((.75-t)/.1,0,1))
	var path := Vector3(BENCH.x*(1-over),lerpf(-.737,.25,lift)-.25*down,-1.45*front)
	return Transform3D(Basis.IDENTITY,path)

## Feed the socket forward under the shelf from behind the frame. Keep the
## plug back from the inlet until the bracket rests on the baseplate.
static func cable(t: float) -> Vector3:
	var rear := clampf(minf(t/.24,(.86-t)/.26),0,1)
	var across := clampf((t-.24)/.36,0,1)
	return Vector3((BENCH.x+.42)*(1-across),.041*clampf(minf(t/.08,(.92-t)/.06),0,1),1.1*rear)

# The first pair of spring lips spreads as the 24 mm jacket passes.
static func clip_lip(p: Vector3, t: float) -> Vector3:
	var opening := smoothstep(.872,.892,t)*(1-smoothstep(.91,.92,t))
	var bend := clampf((p.y-.0345)/.026,0,1)
	return p+Vector3.RIGHT*signf(p.x+.48)*.005*opening*bend

static func slack(t: float) -> float:
	return .060*clampf(minf(t,1-t)/.06,0,1)

static func flex(p: Vector3, pull: float) -> Vector3:
	if p.y>.70:p.x -= pull*clampf((p.x+.49)/.135,0,1)
	return p

const HUB_CENTRE := Vector3(-.000003,.138416,.005968)
const PLATE_CENTRE := Vector3(-.000239,.014953,.053707)
const DROP := 1.14
const GATE_DROP := .205

# Two packing strips support the tubes at cap shoulder height. Clear the
# spigots over both post mouths before translating across the bench.
const RAIL_CENTRE := Vector3(.67977,1.419233,.096024)
static func lintel(left: bool, t: float) -> Transform3D:
	var across := smoothstep(.64,.84,t)
	var rise := lerpf(-1.308,.17,smoothstep(0,.64,t))-.17*smoothstep(.84,1,t)
	var inward := (.46 if left else -.46)*(1-across)
	return Transform3D(Basis.IDENTITY,Vector3(inward,rise,0))

static func rail_pick(left: bool, t: float) -> Vector3:
	var point := RAIL_CENTRE*Vector3(-1 if left else 1,1,1)
	point.y = 1.46+GATE_DROP
	return Transform3D(Basis.IDENTITY,BENCH)*lintel(left,t)*point

static func gate_centre(left: bool) -> Vector3:
	return RIGHT_CENTRE*Vector3(-1 if left else 1,1,1)

# A cross slide trims the pick point above the trunnions. The inner
# fall carries the hub through the plate bore until it touches the deck.
static func pick(roll: float, plate: float, hub_down: bool) -> Vector3:
	var load := base(roll)
	var axis := load*BASE_CENTRE + Vector3.UP*.43*(1-plate)
	var point := axis + Vector3.UP*DROP
	if plate<1:
		var centre := PLATE_CENTRE if hub_down else (PLATE_CENTRE*331+HUB_CENTRE*121)/452
		var trim := load.basis*(centre-BASE_CENTRE)
		point += Vector3(trim.x,0,trim.z)
	return point

static func gate_pick(left: bool, t: float) -> Vector3:
	var p := gate_centre(left)
	p.y = 1.46+GATE_DROP
	return gate(t)*p

# The entire stroke, including both cheeks of the turning clamp. The
# guard is checked again on every motion event, even on reversal.
const TRAVERSE := Rect2(-.82,-.62,3.33,1.34)
const AT_BENCH := Rect2(.82,-.62,1.69,1.34)

static func blocked(cmd: String, feet: Vector3) -> bool:
	if cmd.begins_with("brow_"):
		return feet.y<1.65 and Rect2(-1.16,-1.82,3.24,2.35).has_point(Vector2(feet.x,feet.z))
	if cmd.begins_with("hang_right_") or cmd.begins_with("hang_left_"):
		var rear := int(cmd.right(1))>=2
		var route := Rect2(-1.23,-.12,3.56,1.82) if rear else Rect2(-1.22,-1,3.55,.85)
		return feet.y<2.2 and route.grow(.27).has_point(Vector2(feet.x,feet.z))
	var area := TRAVERSE
	match cmd:
		"push_left","push_right","take_501","take_502","tip","lift_left","lift_right":area = AT_BENCH
		"raise_top","cross_top","lower_top":area = Rect2(-.80,-.65,3.39,1.31)
		"turn_base","lower_left","lower_right":pass
		"slide_upper","slide_lower":area = Rect2(-.82,-1.01,2.95,.81)
		"seat_upper","seat_lower":area = Rect2(-.82,-1.02,2.82,1.23)
		"hang_upper","hang_lower":area = Rect2(.66,-1.02,1.31,1.23)
		"draw":area = Rect2(-.56,-.30,2.4,2.0)
		"shelf":area = Rect2(-.31,-1.5,2.26,2.2)
		_:return false
	return feet.y<2.9 and area.grow(.26).has_point(Vector2(feet.x,feet.z))

# The backs rest on the deck. Roll each hinge clear of its neighbour
# and carry it in front of the post before seating the foot flat.
static func hinge(upper: bool, stroke: float, catch_seat := false) -> Transform3D:
	var t := minf(stroke/.90,1)
	var foot := Vector3(.7375,.866 if upper else .56,-.41)
	if catch_seat:foot = Vector3(-.745,.842 if upper else .635,-.41)
	var start := Vector3(1.39 if upper else 1.89,.03 if catch_seat else .003,0)
	var away := Vector3(start.x,foot.y,-.86)
	var raised := start.lerp(Vector3(start.x,foot.y,0),minf(t*5,1))
	var front := raised.lerp(away,clampf((t-.2)/.3,0,1))
	var across := front.lerp(Vector3(foot.x,foot.y,away.z),clampf((t-.5)/.3,0,1))
	var at := across.lerp(foot,clampf((t-.8)*5,0,1))
	var turn := Basis(Vector3.RIGHT,PI*.5*(1-clampf((t-.2)/.3,0,1)))
	return Transform3D(turn,at-turn*foot)

# The tip stays just inside the back face during transfer. The final
# tenth of the same stroke winds the screw into the threaded strip.
static func first_screw(stroke: float) -> Transform3D:
	var out := 1-smoothstep(.9,1,stroke)
	return Transform3D(Basis(Vector3.BACK,TAU*3*out),Vector3.FORWARD*.033*out)

# latch.py HOLD. The horn and the yellow tab rock about the same pivot.
const HOOK_PIVOT := Vector3(.738944,.530,-.44479)
const TAB := Vector3(.697,.537,-.540)
const HORN := Vector3(.711,.571,-.48)

static func hold_hook(t: float) -> Transform3D:
	var a := deg_to_rad(39.07)
	return about(HOOK_PIVOT,Vector3(-sin(a),0,-cos(a)),deg_to_rad(13)*t)

# latch.py A, B and PEGS in the neck frame. The faceplate catch stands
# sideways at the front edge so the bottom of HD-303 clears the deck.
const JAW := Vector3(-.728,0,-.470)
const PAWL := Vector3(-.6855,0,-.4585)
const JAW_PEG := Vector3(-.75628427,0,-.49828427)
const HOOK_PEG := Vector3(-.701,0,-.4825)
const PIN_HOME := Vector3(-.770,.837,-.470)
const LOAN := "HD-303__HD_face_1_002"

static func catch_frame(upper: bool, t: float) -> Transform3D:
	var pivot := JAW+Vector3.UP*(.807 if upper else .6175)
	# Exported plate centres round down by one micron. Keep the deck face clear.
	var start := Vector3(1.36 if upper else 2.02,.000005,-.58 if upper else -.32)
	var angle := -PI*.5*(1-smoothstep(.18,.4,t))
	var rot := Basis(Vector3.UP,angle)
	var p := start.lerp(Vector3(start.x,pivot.y,-.90),minf(t/.25,1))
	p = p.lerp(Vector3(pivot.x+.13,pivot.y,-.90),clampf((t-.25)/.35,0,1))
	p = p.lerp(pivot+Vector3.RIGHT*.13,clampf((t-.6)/.2,0,1))
	p = p.lerp(pivot,clampf((t-.8)/.2,0,1))
	return Transform3D(rot,p-rot*pivot)

# The trial pin follows the last 60 mm of the faceplate arc, on release
# following the jaw back out. The hook falls in the last millimetre.
static func pin_distance(push: float, trip: float) -> float:
	return .060*(1-push+smoothstep(.35,.85,trip))

static func trial_pin(push: float, trip: float, put_back: float) -> Transform3D:
	var d := pin_distance(clampf((push-.55)/.45,0,1),trip)
	var pin := PIN_HOME+Vector3(1.54-sqrt(1.54*1.54-d*d),0,-d)
	var on_edge := catch_frame(true,0)*Transform3D(Basis.IDENTITY,pin)
	var rest := Vector3(1.71,.0851,-.39)
	var t := minf(push/.55,1)*(1-put_back)
	var pos := rest.lerp(Vector3(rest.x,.13,-.68),minf(t*2.5,1))
	pos = pos.lerp(Vector3(1.50,.030,-.68),clampf((t-.4)/.35,0,1))
	on_edge.origin = pos.lerp(on_edge.origin,clampf((t-.75)*4,0,1))
	return on_edge

static func latch_piece(part: String, opening: float, push: float, trip: float) -> Transform3D:
	var d := pin_distance(clampf((push-.55)/.45,0,1),trip)
	var angle := minf(deg_to_rad(50),atan2(d,sqrt(1.54*1.54-d*d)-1.498))
	var jaw := about(JAW,Vector3.UP,-angle*opening)
	var lift := 14.5 if d>.001 else 0.0
	if trip>0:
		lift = 22*smoothstep(0,.35,trip)-7.5*smoothstep(.85,1,trip)
	var hook := about(PAWL,Vector3.UP,-deg_to_rad(lift))
	match part:
		"HD-554","HD-555","jaw_peg":return jaw
		"HD-556","hook_peg":return hook
		"HD-557":
			var a := jaw*JAW_PEG
			var b := hook*HOOK_PEG
			var from := HOOK_PEG-JAW_PEG
			var to := b-a
			var axes := Basis(from.normalized(),Vector3.UP,from.normalized().cross(Vector3.UP))
			var basis := Basis(to/from.length(),Vector3.UP,to.normalized().cross(Vector3.UP))*axes.transposed()
			return Transform3D(basis,a-basis*JAW_PEG)
	return Transform3D.IDENTITY

# Four separate castings per side. The lower pair takes one tier of
# seats, the double pair takes two. Each rear arm wraps round a corner.
static func hoop_arm(p: Vector3) -> int:
	return (2 if p.z>0 else 0)+(1 if p.y>1 else 0)

static func hoop(index: int, side: float, t: float) -> Transform3D:
	var rear := index>=2
	var high := index%2==1
	var home := Vector3(.6294*side if rear else .822*side,1.2115 if high else .739,.72 if rear else -.32)
	var height := .1275 if high else .055 if rear else .06
	var start := Vector3(1.96 if high else 1.24,height+.000005,.10 if rear else -.37)
	var clear_z := 1.31 if rear else -.88
	var entry := home+(Vector3(side,0,1)*.09 if rear else Vector3.RIGHT*side*.10)
	var at := start.lerp(Vector3(start.x,home.y,start.z),minf(t*5,1))
	at = at.lerp(Vector3(start.x,home.y,clear_z),clampf((t-.2)*5,0,1))
	at = at.lerp(Vector3(entry.x,home.y,clear_z),clampf((t-.4)*4,0,1))
	at = at.lerp(entry,clampf((t-.65)/.20,0,1))
	at = at.lerp(home,clampf((t-.85)/.15,0,1))
	return Transform3D(Basis.IDENTITY,at-home)

# The undersides of the sills are 1.46 m above the stand datum.
static func top(rise: float, across := 0.0, down := 0.0) -> Transform3D:
	# Step away from the stand after clearing the trestles, before
	# the left sill reaches the three projecting hoop seats.
	var offset := .14*smoothstep(.265,.365,rise)
	return Transform3D(Basis.IDENTITY,(BENCH+Vector3.RIGHT*offset)*(1-across)+Vector3.UP*lerpf(-1.44,.074,rise)-Vector3.UP*.074*down)


# Clear the front of the longest arm before crossing to the next post.
static func brow(arm: Vector3, height: float, t: float) -> Transform3D:
	var start := BENCH+Vector3(0,.10+height,-.22)
	var outside := Vector3(1.64,arm.y,-1.26)
	var approach := Vector3(arm.x,arm.y,-1.26)
	var centre := start.lerp(outside,minf(1,t/.4))
	centre = centre.lerp(approach,clampf((t-.4)/.4,0,1))
	centre = centre.lerp(arm,maxf(0,(t-.8)/.2))
	return Transform3D(Basis.IDENTITY,centre-arm)

# The stand magazine turns broad pieces upright. Keep the brow on its
# bottom edge so the lip remains available to the vertical clamp.
const MAGAZINE := Vector3(1.94,.054,.045)
const TAKE := .26
static func magazine(cmd: String, box: AABB) -> Transform3D:
	var turn := Basis(Vector3.UP,PI/2) if cmd=="shell_221" else Basis(Vector3.BACK,-PI/2 if cmd.ends_with("_l") else PI/2)
	var bounds := Transform3D(turn,Vector3.ZERO)*box
	return Transform3D(turn,MAGAZINE+Vector3.UP*bounds.size.y*.5-bounds.get_center())

# Last turn of each folded guard. Offsets from the offered pose in mm,
# rotations about the hoop in milliradians (pitch, yaw, roll). Sweep the
# rear return past the hoop end before squaring the front with the studs.
const UPPER := [
	[Vector3(38,74,2),Vector3(0,20,-1)],
	[Vector3(6,40,1),Vector3(7,16,-12)],
	[Vector3(-2,31,5),Vector3(5,0,-11)],
]
const MIDDLE := [
	[Vector3(16,-1.4,3.1),Vector3(3.7,23.7,-5.8)],
	[Vector3(-5.8,.7,7.5),Vector3(6.5,9,2)],
]

static func guard_entry(upper: bool, side: int, start: Transform3D, target: Transform3D, t: float) -> Transform3D:
	var path := UPPER if upper else MIDDLE
	var pivot := Vector3(.482*side,1.324 if upper else 1.175,-.006)
	var delta := start*target.affine_inverse()
	var offset := delta*pivot-pivot
	var angles := delta.basis.get_euler()
	var progress := t*(path.size()+1)
	for i in path.size()+1:
		var next := Vector3.ZERO
		var turn := Vector3.ZERO
		if i<path.size():
			next = path[i][0]*Vector3(side,1,1)*.001
			turn = path[i][1]*Vector3(1,side,side)*.001
		if progress<=i+1:
			var f := smoothstep(i,i+1,progress)
			var basis := Basis.from_euler(angles.lerp(turn,f))
			return Transform3D(basis,pivot+offset.lerp(next,f)-basis*pivot)*target
		offset = next
		angles = turn
	return target

# Rotate about the load centre in the clear space in front of the stand.
# Bring each half around its own side, leaving the final stroke to the player.
static func supply(cmd: String, box: AABB, target: Transform3D, t: float) -> Transform3D:
	var upper := cmd.begins_with("shell_101")
	var finish := upper or cmd.begins_with("shell_102")
	# Reserve the last tenth for threading the returns at the same feed duration.
	var entry := smoothstep(.90,1.0,t) if finish else 0.0
	if finish and t>.79:t = remap(minf(t,.90),.79,.90,.79,.944)
	var source := magazine(cmd,box)
	var centre := box.get_center()
	var start := source*centre
	var end := target*centre
	var side := -1 if cmd.ends_with("_l") else 1
	var front := cmd in ["shell_205","shell_221"]
	var lane := end.x if front else side*1.77
	var lift := Vector3(start.x,1.25,start.z)
	var clear := Vector3(start.x,lift.y,-2.06)
	var cross := Vector3(lane,lift.y,clear.z)
	var guard := cmd.begins_with("shell_10")
	var rise := 0.0 if cmd.begins_with("shell_212") else .025
	if guard:rise = .14 if cmd.begins_with("shell_103") else .0 if cmd.begins_with("shell_102") else .12
	var approach := Vector3(lane,end.y+rise,end.z if not front else clear.z)
	var high := end+Vector3.UP*rise
	var yaw := 0.0
	if guard:
		# The return round the back must clear the hoop while the front
		# comes in from the side. Swing about the space between the ends.
		var swing := smoothstep(.80,.87,t)*(1-smoothstep(.90,.96,t))
		yaw = side*.22*swing
		high.x += side*.22*swing
	var points := [start,lift,clear,cross,approach,high,end]
	var stops := [TAKE,.36,.49,.64,.79,.96 if guard else .94,1.0]
	var at := start
	for i in stops.size()-1:
		at = points[i].lerp(points[i+1],smoothstep(stops[i],stops[i+1],t))
		if t<=stops[i+1]:break
	var turn := source.basis.slerp(target.basis,smoothstep(.49,.64,t))
	var result := Transform3D(turn,at-turn*centre)
	if cmd.begins_with("shell_103"):
		result.origin.z -= .018*smoothstep(.82,.91,t)*(1-smoothstep(.96,1,t))
	if yaw!=0:result = about(at+Vector3(.48*side-end.x,0,-end.z),Vector3.UP,yaw)*result
	if entry>0:return guard_entry(upper,side,result,target,entry)
	return result

static func empty_hook(start: Vector3, end: Vector3, t: float) -> Vector3:
	var up := Vector3(start.x,2.18,start.z)
	var over := Vector3(end.x,2.18,end.z)
	if t<.08:return start.lerp(up,smoothstep(0,.08,t))
	if t<.19:return up.lerp(over,smoothstep(.08,.19,t))
	return over.lerp(end,smoothstep(.19,TAKE,t))
