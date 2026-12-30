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
	return rotation.translated(Vector3.BACK*.10*(1-insertion))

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
	return Vector3((BENCH.x+.42)*(1-across),.009*minf(1,minf(t,1-t)/.08),1.1*rear)

static func slack(t: float) -> float:
	return .060*clampf(minf(t,1-t)/.06,0,1)

static func flex(p: Vector3, pull: float) -> Vector3:
	if p.y>.70:p.x -= pull*clampf((p.x+.49)/.135,0,1)
	return p
