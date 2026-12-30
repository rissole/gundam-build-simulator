extends RefCounted
## Rigid part travel from bridge.py, in the stand frame. The bench holds the
## runners beneath the suspended plate until all four lower rubbers are in.
const M = preload("res://scripts/head_motion.gd")
const OUT := .28
const FAR := .75
const THROW := .0095
const ARM := .0135
# The near post sits beside the guard arm. Set the jig at the outside
# of the existing 1.78 m bench, leaving its last 60 mm clear.
const BED := Vector3(1.83,0,0)
const PRESS := BED+Vector3(0,-.55,.32)

static func travel(drive: Node) -> Vector3:
	var carry: float = drive._stroke("bring_bridge")
	# Clear the front edge before crossing, keeping the finder folded.
	var start := PRESS+Vector3.UP*.06*smoothstep(0,.1,carry)
	var from := start.lerp(Vector3(start.x,start.y,-FAR),smoothstep(.1,.45,carry))
	from.x *= 1-smoothstep(.45,1,carry)
	from.y *= 1-drive._stroke("raise_bridge")
	# The last 27 mm load both latch springs. Spend the last third of the
	# hand stroke here, so the wings visibly tip before the half-mm snap.
	var push: float = drive._stroke("bridge_home")
	var home := .253*minf(push/.66,1)+.027*maxf((push-.66)/.34,0)
	from.z += (FAR-OUT)*drive._stroke("enter_rails")+home
	return from

static func latch(d: float) -> float:
	if d<=.0005 or d>.027:return 0
	return clampf((.027-d)/.0085,0,1)

static func pose(drive: Node, sid: String, spec: Dictionary, seat: Transform3D, number: String) -> Transform3D:
	var shift := travel(drive)
	var side := signf(seat.origin.x)
	var hand := "right" if side>0 else "left"
	if spec.has("stroke"):
		var rise := .10 if number in ["HD-701","HD-705"] else -.09
		seat.origin.y += rise*(1-drive._stroke(spec.stroke))
	if spec.get("plate",false):seat.origin.y += .13*(1-drive._stroke("seat_plate"))
	if number.begins_with("HD-707") or number=="HD-708":
		seat.origin.y += (.012 if number=="HD-708" else -.012)*(1-drive._stroke("press_shoes"))
	if number=="HD-722":seat.origin.z -= .04*(1-drive._stroke("snap_cap"))
	if number in ["HD-725","HD-726"]:
		seat.origin.y -= .06*(1-drive._stroke("connect_"+str(int(sid.right(3))-1)))
	if number=="HD-601":
		seat.origin.y += .08*(1-drive._stroke("drop_"+hand))
		seat.basis = Basis(Vector3.UP,PI/6*(1-drive._stroke("lock_"+hand)))*seat.basis
	if number=="HD-661":seat.origin.y += .10*(1-drive._stroke("seat_finder"))
	var t := latch(-shift.z) if drive.made.has("enter_rails") else 0.0
	if drive.amount>0 and drive.pending()=="test_"+hand:t = drive.amount
	if number=="HD-710":seat.origin.x -= side*THROW*t
	if number.begins_with("HD-712") or number in ["HD-714","P-3016"]:
		var angle := asin((THROW*.5-THROW*t)/ARM)-asin(THROW*.5/ARM)
		seat = M.about(Vector3(side*.572,.766,0),Vector3.BACK,side*angle)*seat
	return seat.translated(shift)

static func bend(point: Vector3, drop: float) -> Vector3:
	# Keep the cable fixed through the clip, bend its last free span.
	point.y -= .06*drop*smoothstep(.26,.39,-point.z)
	return point
