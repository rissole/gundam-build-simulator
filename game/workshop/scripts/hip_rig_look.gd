extends "res://scripts/rig_builder.gd"
## The look of the hip rig (design/game/rig-redesign/hip.md §3; language Part
## B): the heavy module rig as it holds the hip (sills, jacks, crossbeam, saddle
## posts, top jaws), the keel drawer, both socket stands and the heavy-part
## rack. Drawn with rig_builder.gd, one mesh per group that moves as one; both
## socket stands draw the same two meshes. Nothing here collides or moves
## anything: hip_rig.gd and module_supports.gd own the solids, strokes and
## handles, and this only draws them. Every piece names what carries it
## (rig_support_chain_test), and hip_rig_look_test reads every piece against the
## others, the hip and the handles in every state.
##
## Heavy rig and drawer coordinates are the rig's own: x across, y up, z toward
## the back, from the middle of the hip's crossbeam line (3.25, 0, 13).
const HolderLook = preload("res://scripts/leg_holder_look.gd")
const ORIGIN := Vector3(3.25,0,13)
const HOSE := .011
const SIDES := [[-1.0,"_l"],[1.0,"_r"]]

# The heavy rig ---------------------------------------------------------------
## Its solids that the look draws in their place (workshop_blockout.gd pieces).
const UNDRAWN := ["bulky_foot_","bulky_screw_","bulky_inner_","bulky_crossbeam","bulky_insert_","bulky_pelvis_","bulky_jaw_pelvis_"]
## The crossbeam's top: the hip's lower lugs hang to 0.545 over it.
const BEAM_TOP := .54
## The hip lifts straight up off the rig, so nothing here may stand over a part
## of it (hip_rig_clear_test). A saddle post (x outward from the rig's middle) is
## inboard of the socket lugs, which start at 0.57 and hang to 0.55.
const SADDLE := Vector2(.35,.53)
## A side's jaw head and its bar: they pass between the rear centre skirt (out to
## 0.594) and the slanted edge of the cover beside it (y 1.41 to 1.98 here).
const JAW := Vector2(.62,.75)
const JAW_BAR := Rect2(.69,1.885,.05,.08)
## Closed: the head's front, the bar's nose, the bar's tail behind its slide. In
## front of the nose the jaw stays low (to JAW_LOW), under a person's line of
## sight from the gallery to the pedestal's front bolts. The tail ends with the slide,
## so that open it stops short of a mobile platform pushed up to the sills' backs.
const JAW_REACH := Vector3(.47,.70,1.23)
const JAW_LOW := 1.905
## The column behind the skirts, low enough for the head to draw back over it and
## far enough out that a person can bring the centre skirt in between the two, and
## the plate up its outer face that carries the bar's slide.
const COLUMN := Vector2(.695,.815)
const COLUMN_TOP := 1.80
const SLIDE_PLATE := Vector2(.815,.835)
const SLIDE := Vector2(1.045,1.235)
const MOTOR_Y := 2.035
## A screw jack's axis (x outward, z).
const JACK := Vector2(.925,.665)
# The socket stand, from its pivot ----------------------------------------------
const PIVOT_Y := 1.1
## Cradle pads, degrees about the socket's axis: between its lugs on either hand.
const PADS := [30.0,90.0,150.0,270.0]
## The cradle's ring: under the lugs, which hang to -0.70, and clear of the floor
## as it swings past (its corner reaches 1.07 of the pivot's 1.1 m).
const RING := Vector2(.63,.71)
const RING_Y := Vector2(-.80,-.70)
## The housing's bolt flange: its underside.
const FLANGE_Y := -.35

var jaws: Node3D

# Heavy module rig ------------------------------------------------------------
## Draws the rig in place of its boxes; `blockout` keeps the solids.
func heavy_rig(blockout: Node3D) -> void:
	for id: String in blockout.pieces:
		if UNDRAWN.any(func(prefix):return id.begins_with(prefix)) and (not id.begins_with("bulky_insert_") or blockout.pieces[id].spec.parent=="bulky_insert_pelvis"):blockout.pieces[id].visual.visible = false
	begin(_node(blockout.groups.bulky_fixture,"HeavyBase"))
	for side in SIDES:_foot(side[0],side[1])
	_jack_shaft()
	finish()
	begin(_node(blockout.groups.bulky_frame,"HeavyBeam"));_crossbeam();finish()
	var insert: Node3D = blockout.groups.bulky_insert_pelvis
	begin(_node(insert,"HipColumns"))
	for side in SIDES:
		_saddle(side[0],side[1])
		_column(side[0],side[1])
	_jaw_hoses()
	finish()
	_insert_seats(blockout.groups)
	jaws = _node(insert,"HipJaws")
	begin(jaws)
	for side in SIDES:_jaw(side[0],side[1])
	finish()

## The jaws stand `travel` from closed.
func pose_jaws(travel: Vector3) -> void:
	if jaws!=null:jaws.position = travel

static func _node(parent: Node3D, title: String, at: Vector3 = Vector3.ZERO) -> Node3D:
	var node := Node3D.new();node.name = title;node.position = at;parent.add_child(node)
	return node

## A span on one side: x outward from the rig's centre line.
func _s(id: String, side: float, x: Vector2, y: Vector2, z: Vector2, role: String, carried_by: String) -> void:
	span(id,Vector3(side*x.x,y.x,z.x),Vector3(side*x.y,y.y,z.y),role,carried_by)

func _b(id: String, side: float, x: Vector2, y: Vector2, z: Vector2, role: String, carried_by: String) -> void:
	block_span(id,Vector3(side*x.x,y.x,z.x),Vector3(side*x.y,y.y,z.y),role,carried_by)

func _turned(id: String, xf: Transform3D, profile: Array, role: String, carried_by: String, sides: int = 20) -> void:
	_add(role,HolderLook._lathe(profile,sides),xf)
	var lo := INF;var hi := -INF;var r := 0.0
	for p: Vector2 in profile:lo = minf(lo,p.y);hi = maxf(hi,p.y);r = maxf(r,p.x)
	_piece(id,xf*Transform3D(Basis.IDENTITY,Vector3(0,(lo+hi)/2,0)),Vector3(r*2,hi-lo,r*2),carried_by,role)

## An I-section along z between `z` ends: flanges `x` wide, `t` thick, on a web.
func _beam_z(id: String, side: float, x: Vector2, y: Vector2, z: Vector2, t: float, role: String, carried_by: String) -> void:
	var mid := (x.x+x.y)/2
	_s(id,side,x,Vector2(y.x,y.x+t),z,role,carried_by)
	_b(id+"_web",side,Vector2(mid-t*.6,mid+t*.6),Vector2(y.x+t,y.y-t),z,role,id)
	_s(id+"_top",side,x,Vector2(y.y-t,y.y),z,role,id+"_web")

## One foot: two W200 sills on base plates, end channels, cross ties and a
## chequer deck, with the jack that carries the crossbeam standing on it.
func _foot(side: float, tag: String) -> void:
	for plate in [["_f",-.27,-.01],["_m",.52,.78],["_b",1.33,1.57]]:
		var id: String = "sill_plate"+plate[0]+tag
		_s(id,side,Vector2(.262,1.10),Vector2(0,.02),Vector2(plate[1],plate[2]),"foundation","floor")
		for z: float in [plate[1]+.05,plate[2]-.05]:tube(id+"_anchor",Vector3(side*1.065,.02,z),Vector3(side*1.065,.05,z),.014,"metal",id,6)
	var under := "sill_plate_m"+tag
	for sill in [["sill_in",Vector2(.275,.395)],["sill_out",Vector2(.905,1.025)]]:
		var id: String = sill[0]+tag;var x: Vector2 = sill[1]
		_beam_z(id,side,x,Vector2(.02,.222),Vector2(-.25,1.55),.018,"frame",under)
		var out: float = x.y if sill[0]=="sill_out" else x.x
		for z: float in [-.10,.30,.65,1.0,1.40]:_b(id+"_stiffener",side,Vector2(minf(out,(x.x+x.y)/2),maxf(out,(x.x+x.y)/2)) if out==x.x else Vector2((x.x+x.y)/2,out-.004),Vector2(.038,.204),Vector2(z-.007,z+.007),"frame",id+"_web")
	for z in [Vector2(-.25,-.232),Vector2(.40,.42),Vector2(.88,.90),Vector2(1.532,1.55)]:_b("sill_tie"+tag,side,Vector2(.395,.905),Vector2(.04,.222),z,"frame","sill_in"+tag)
	_s("sill_deck"+tag,side,Vector2(.285,1.015),Vector2(.222,.24),Vector2(-.24,1.54),"deck","sill_in%s_top"%tag)
	_jack(side,tag)

## A screw jack outside the crossbeam's end: a gearbox bolted to the deck, a
## thick steel screw standing in it with a black cap. The crossbeam's nut rides
## the screw. Its cap stays under the hip's lower lugs, which hang to 0.65 here.
func _jack(side: float, tag: String) -> void:
	var at := JACK
	_s("jack_foot"+tag,side,Vector2(at.x-.105,1.012),Vector2(.24,.262),Vector2(at.y-.125,at.y+.125),"foundation","sill_deck"+tag)
	for x: float in [at.x-.088,1.0]:
		for z: float in [at.y-.110,at.y+.110]:bolt(Vector3(side*x,.262,z),Vector3.UP,1.2)
	box("jack_body"+tag,Vector3(side*at.x,.308,at.y),Vector3(.176,.092,.196),"frame","jack_foot"+tag,Basis.IDENTITY,.014)
	for z: float in [-1.0,1.0]:
		_turned("jack_cover"+tag,Transform3D(Basis(Vector3.RIGHT,z*PI/2),Vector3(side*at.x,.306,at.y+z*.098)),[Vector2(0,0),Vector2(.038,0),Vector2(.038,.006),Vector2(.018,.011),Vector2(0,.011)],"grip","jack_body"+tag,16)
	var up := Transform3D(Basis.IDENTITY,Vector3(side*at.x,0,at.y))
	_turned("jack_collar"+tag,up,[Vector2(0,.354),Vector2(.080,.354),Vector2(.080,.366),Vector2(.068,.378),Vector2(0,.378)],"grip","jack_body"+tag,24)
	var lo := .37;var hi := .602
	_add("chrome",screw_mesh(hi-lo,.050,.028,16),Transform3D(screw_turn(0.0,.028),Vector3(side*at.x,(lo+hi)/2,at.y)))
	_piece("jack_screw"+tag,up*Transform3D(Basis.IDENTITY,Vector3(0,(lo+hi)/2,0)),Vector3(.125,hi-lo,.125),"jack_collar"+tag,"chrome")
	_turned("jack_cap"+tag,up,[Vector2(0,.602),Vector2(.063,.602),Vector2(.063,.614),Vector2(.052,.624),Vector2(0,.624)],"pad","jack_screw"+tag,20)

## The cross shaft that turns both jacks together, with its couplings and the
## gearmotor on the left deck.
func _jack_shaft() -> void:
	var y := .306;var z := JACK.y;var inner := JACK.x-.088
	tube("jack_shaft",Vector3(-inner,y,z),Vector3(inner,y,z),.017,"chrome","jack_body_l",12)
	for side in SIDES:tube("jack_coupling"+side[1],Vector3(side[0]*(inner-.02),y,z),Vector3(side[0]*(inner-.085),y,z),.032,"grip","jack_shaft",14)
	block_span("jack_gear_foot",Vector3(-.50,.24,z-.075),Vector3(-.36,.262,z+.075),"foundation","sill_deck_l")
	box("jack_gear",Vector3(-.43,y+.001,z),Vector3(.10,.088,.12),"frame","jack_gear_foot",Basis.IDENTITY,.012)
	tube("jack_motor",Vector3(-.43,y,z+.06),Vector3(-.43,y,z+.215),.038,"moving","jack_gear",16)
	tube("jack_motor_end",Vector3(-.43,y,z+.215),Vector3(-.43,y,z+.24),.033,"grip","jack_motor",16)

## The crossbeam between the jacks: a flanged box beam, yellow since it is what
## the jacks lift, its bolted end plates on the bronze-lined nuts that ride the
## screws. Under the hip's lower lugs, which hang to 0.545.
func _crossbeam() -> void:
	var z := Vector2(.54,.76)
	block_span("crossbeam",Vector3(-.81,.38,z.x),Vector3(.81,.398,z.y),"moving","crossbeam_end_l")
	for k in 2:
		var at: float = [.575,.71][k]
		block_span("crossbeam_web%d"%k,Vector3(-.81,.398,at),Vector3(.81,BEAM_TOP-.018,at+.015),"moving","crossbeam")
	block_span("crossbeam_top",Vector3(-.81,BEAM_TOP-.018,z.x),Vector3(.81,BEAM_TOP,z.y),"moving","crossbeam_web0")
	for side in SIDES:
		var s: float = side[0];var tag: String = side[1]
		_s("crossbeam_end"+tag,s,Vector2(.81,.834),Vector2(.38,BEAM_TOP),Vector2(.535,.765),"moving","jack_nut"+tag)
		box("jack_nut"+tag,Vector3(s*JACK.x,.478,JACK.y),Vector3(.182,.092,.196),"moving","jack_screw"+tag,Basis.IDENTITY,.016)
		var up := Transform3D(Basis.IDENTITY,Vector3(s*JACK.x,0,JACK.y))
		for ring: Vector2 in [Vector2(.420,.432),Vector2(.524,.536)]:
			_turned("jack_nut_flange"+tag,up,[Vector2(.064,ring.x),Vector2(.080,ring.x),Vector2(.080,ring.y),Vector2(.064,ring.y)],"bronze","jack_nut"+tag,24)
		for dz: float in [-.080,.080]:
			for x: float in [.850,1.0]:bolt(Vector3(s*x,.524,JACK.y+dz),Vector3.UP,1.0)
			for y: float in [.41,.51]:bolt(Vector3(s*.81,y,JACK.y+dz*1.32),Vector3(-s,0,0),1.1)
		for x: float in [.20,.50,.74]:
			for edge: Vector2 in [Vector2(.544,.575),Vector2(.725,.756)]:_b("crossbeam_stiffener",s,Vector2(x-.007,x+.007),Vector2(.398,BEAM_TOP-.018),edge,"moving","crossbeam")

## What the other modules' inserts stand on, drawn with each insert: the hip's
## lugs hang where these are. The heads' posts stand on the floor.
func _insert_seats(groups: Dictionary) -> void:
	if groups.has("bulky_insert_chest"):
		begin(_node(groups.bulky_insert_chest,"ChestSeats"))
		for side in SIDES:
			var s: float = side[0];var tag: String = side[1]
			# A corbel on the crossbeam's front, out under the rail's back end.
			_s("chest_corbel"+tag,s,Vector2(.62,.80),Vector2(.38,BEAM_TOP),Vector2(.516,.54),"frame","crossbeam")
			_s("chest_seat"+tag,s,Vector2(.66,.92),Vector2(.575,.60),Vector2(.30,.575),"foundation","chest_web"+tag)
			for x: float in [.68,.775]:_b("chest_web"+tag,s,Vector2(x-.009,x+.009),Vector2(BEAM_TOP,.575),Vector2(.42,.575),"frame","chest_knee"+tag)
			for x: float in [.68,.775]:gusset("chest_knee"+tag,Vector3(s*x,BEAM_TOP,.516),Vector3.FORWARD,Vector3.DOWN,.20,.15,.018,"frame","chest_corbel"+tag)
		finish()
	if groups.has("bulky_insert_core"):
		begin(_node(groups.bulky_insert_core,"CoreSeats"))
		for side in SIDES:_s("core_seat"+side[1],side[0],Vector2(.28,.42),Vector2(BEAM_TOP,.59),Vector2(.56,.74),"foundation","crossbeam_top")
		finish()
	if groups.has("bulky_insert_backpack"):
		begin(_node(groups.bulky_insert_backpack,"BackpackSeats"))
		for side in SIDES:_s("backpack_seat"+side[1],side[0],Vector2(.57,.73),Vector2(BEAM_TOP,.58),Vector2(.56,.74),"foundation","crossbeam_top")
		finish()

## One saddle post, straight up from the crossbeam to the hip's own: a box post on
## a bolted foot, gusseted inward, its head plate ribbed, and black rubber on top.
func _saddle(side: float, tag: String) -> void:
	var foot := "saddle_foot"+tag;var post := "saddle_post"+tag;var head := "saddle_head"+tag
	var mid := (SADDLE.x+SADDLE.y)/2;var z := Vector2(.575,.725)
	_s(foot,side,Vector2(.27,SADDLE.y),Vector2(BEAM_TOP,BEAM_TOP+.022),Vector2(.545,.755),"foundation","crossbeam_top")
	for x: float in [.295,.39,.49]:
		for at: float in [.56,.74]:bolt(Vector3(side*x,BEAM_TOP+.022,at),Vector3.UP,1.0)
	box(post,Vector3(side*mid,(BEAM_TOP+.022+1.50)/2,(z.x+z.y)/2),Vector3(.14,1.50-BEAM_TOP-.022,z.y-z.x),"frame",foot,Basis.IDENTITY,.014)
	for at: float in [.605,.695]:gusset("saddle_gusset"+tag,Vector3(side*(mid-.07),BEAM_TOP+.022,at),Vector3(-side,0,0),Vector3.UP,.09,.26,.014,"frame",post)
	_s(head,side,SADDLE,Vector2(1.50,1.53),Vector2(.52,.78),"frame",post)
	for x: float in [mid-.045,mid+.045]:
		gusset("saddle_rib_f"+tag,Vector3(side*x,1.50,z.x),Vector3.FORWARD,Vector3.DOWN,.05,.11,.014,"frame",head)
		gusset("saddle_rib_b"+tag,Vector3(side*x,1.50,z.y),Vector3.BACK,Vector3.DOWN,.05,.11,.014,"frame",head)
	_s("saddle_pad"+tag,side,SADDLE+Vector2(.007,-.007),Vector2(1.53,1.57),Vector2(.527,.773),"pad",head)

## One jaw's column behind the hip, bolted and gusseted to the foot, and the plate
## up its outer face: the two slide blocks that carry the jaw's bar by its side,
## and over it the gearbox and motor that drive the bar by its rack.
func _column(side: float, tag: String) -> void:
	var post := "column"+tag;var foot := "column_foot"+tag
	_s(foot,side,Vector2(.63,.985),Vector2(.24,.262),Vector2(1.02,1.50),"foundation","sill_deck"+tag)
	for spot: Vector2 in [Vector2(.945,1.06),Vector2(.945,1.44),Vector2(.665,1.46)]:bolt(Vector3(side*spot.x,.262,spot.y),Vector3.UP,1.6)
	var lo := Vector3(COLUMN.x,.262,1.06);var hi := Vector3(COLUMN.y,COLUMN_TOP-.015,1.22)
	box(post,Vector3(side*(lo.x+hi.x)/2,(lo.y+hi.y)/2,(lo.z+hi.z)/2),hi-lo,"frame",foot,Basis.IDENTITY,.014)
	_s("column_cap"+tag,side,COLUMN+Vector2(-.004,0),Vector2(COLUMN_TOP-.015,COLUMN_TOP),Vector2(1.054,1.226),"frame",post)
	for x: float in [.712,.746]:gusset("column_gusset"+tag,Vector3(side*x,.262,1.22),Vector3.BACK,Vector3.UP,.25,.34,.016,"frame",post)
	gusset("column_gusset_out"+tag,Vector3(side*COLUMN.y,.262,1.14),Vector3(side,0,0),Vector3.UP,.15,.38,.018,"frame",post)
	var plate := "jaw_plate"+tag;var out := SLIDE_PLATE.y
	_s(plate,side,SLIDE_PLATE,Vector2(1.42,MOTOR_Y+.045),SLIDE,"frame",post)
	for y: float in [1.48,1.60,1.72]:
		for z: float in [1.085,1.195]:bolt(Vector3(side*out,y,z),Vector3(side,0,0),1.3)
	var y := (JAW_BAR.position.y+JAW_LOW)/2
	for z: float in [1.09,1.19]:_s("jaw_block"+tag,side,Vector2(JAW_BAR.end.x+.0125,SLIDE_PLATE.x),Vector2(y-.03,y+.03),Vector2(z-.035,z+.035),"grip",plate)
	var gear := (JAW_BAR.position.x+SLIDE_PLATE.x)/2
	box("jaw_gear"+tag,Vector3(side*gear,MOTOR_Y,1.17),Vector3(SLIDE_PLATE.x-JAW_BAR.position.x,.088,.12),"frame",plate,Basis.IDENTITY,.010)
	tube("jaw_motor"+tag,Vector3(side*gear,MOTOR_Y,1.23),Vector3(side*gear,MOTOR_Y,1.312),.034,"foundation","jaw_gear"+tag,16)
	tube("jaw_motor_end"+tag,Vector3(side*gear,MOTOR_Y,1.312),Vector3(side*gear,MOTOR_Y,1.322),.028,"grip","jaw_motor"+tag,16)

## One side's pair of top jaws, closed: a yellow bar, its steel rail in the slide
## blocks and its rack under the gearbox, reaching between the hip's skirts to a
## head over the crossbeam, with two black pads on the crossbeam's top. The pair
## always moves together, straight back.
func _jaw(side: float, tag: String) -> void:
	var bar := "jaw_bar"+tag;var at := JAW_BAR.get_center();var size := JAW_BAR.size;var low := JAW_BAR.position.y
	_s("jaw_rail"+tag,side,Vector2(JAW_BAR.end.x,JAW_BAR.end.x+.012),Vector2(low+.001,JAW_LOW-.002),Vector2(.54,JAW_REACH.z-.005),"metal","jaw_block"+tag)
	box(bar,Vector3(side*at.x,at.y,(JAW_REACH.y+JAW_REACH.z)/2),Vector3(size.x,size.y,JAW_REACH.z-JAW_REACH.y),"moving","jaw_rail"+tag,Basis.IDENTITY,.008)
	_rack("jaw_rack"+tag,Vector3(side*at.x,JAW_BAR.end.y,JAW_REACH.y+.01),JAW_REACH.z-JAW_REACH.y-.02,bar)
	_s("jaw_head"+tag,side,JAW,Vector2(1.86,low),Vector2(JAW_REACH.x,.832),"moving",bar)
	_s("jaw_tongue"+tag,side,Vector2(JAW_BAR.position.x,JAW_BAR.end.x),Vector2(low,JAW_LOW),Vector2(JAW_REACH.x+.012,JAW_REACH.y),"moving","jaw_head"+tag)
	gusset("jaw_head_rib"+tag,Vector3(side*JAW_BAR.position.x,low,.80),Vector3(-side,0,0),Vector3.UP,.06,.055,.016,"moving",bar)
	for z: float in [.55,.75]:_s("jaw_pad"+tag,side,JAW+Vector2(.007,-.007),Vector2(1.83,1.86),Vector2(z-.077,z+.077),"pad","jaw_head"+tag)

## A steel rack `length` long toward +z from `at` on a bar's top: one piece, its
## teeth drawn on it.
func _rack(id: String, at: Vector3, length: float, carried_by: String) -> void:
	var pitch := .024;var foot := .005;var tooth := .008
	_add("metal",plain_box(Vector3(.03,foot,length)),Transform3D(Basis.IDENTITY,at+Vector3(0,foot/2,length/2)))
	for k in int(length/pitch):_add("metal",plain_box(Vector3(.028,tooth,pitch*.5)),Transform3D(Basis.IDENTITY,at+Vector3(0,foot+tooth/2,pitch*(k+.5))))
	_piece(id,Transform3D(Basis.IDENTITY,at+Vector3(0,(foot+tooth)/2,length/2)),Vector3(.03,foot+tooth,length),carried_by,"metal")

## The jaw motors' valve block on the left foot, a hose pair to each, clipped
## along the deck and up the column's back. The right pair crosses the gap
## between the feet in a low duct, ahead of where a person stands at the back.
func _jaw_hoses() -> void:
	fitting("jaw_valves","valve_block",Transform3D(Basis.IDENTITY,Vector3(-.46,.24,1.36)),"sill_deck_l",[],["lamp"])
	block_span("hose_duct",Vector3(-.236,0,1.065),Vector3(.236,.045,1.155),"foundation","floor")
	var y := .24+.045
	for k in 2:
		var lane: float = [1.516,1.488][k];var up: float = [.808,.780][k];var port: float = MOTOR_Y+[.014,-.014][k]
		var rise := func(side: float) -> Array:return [Vector3(side*up,y,lane),Vector3(side*up,y,1.2475),Vector3(side*up,port,1.2475),Vector3(side*.78,port,1.2475)]
		var x := -.51-.03*k
		_hose("jaw_hose_l%d"%k,[Vector3(x,.31,1.43),Vector3(x,.31,lane),Vector3(x,y,lane)]+rise.call(-1.0),"jaw_valves")
		x = -.41+.03*k
		var inner: float = [-.315,-.343][k];var gap: float = [1.125,1.095][k];var turn_: float = [.42,.448][k]
		_hose("jaw_hose_r%d"%k,[Vector3(x,.31,1.43),Vector3(x,.31,lane),Vector3(inner,.31,lane),Vector3(inner,y,lane-.10),Vector3(inner,y,gap),Vector3(-.249,y,gap),Vector3(-.249,.026,gap),Vector3(.249,.026,gap),Vector3(.249,y,gap),Vector3(turn_,y,gap),Vector3(turn_,y,lane)]+rise.call(1.0),"jaw_valves")
	for side in SIDES:
		var s: float = side[0];var tag: String = side[1]
		_hose_clip("hose_clip"+tag,Vector3(s*(.61 if s<0 else .56),.24,1.502),Vector3(.018,.066,.074),"sill_deck"+tag)
		_hose_clip("hose_clip_foot"+tag,Vector3(s*.794,.262,1.36),Vector3(.064,.044,.018),"column_foot"+tag)
		for at: float in [.70,1.10,1.50]:block_span("hose_clip_up"+tag,Vector3(s*.762,at,1.22),Vector3(s*.826,at+.018,1.262),"metal","column"+tag)
		block_span("hose_clip_top"+tag,Vector3(s*.762,1.86,1.222),Vector3(s*(SLIDE_PLATE.y-.006),1.878,1.262),"metal","jaw_plate"+tag)
	_hose_clip("hose_clip_edge_l",Vector3(-.329,.24,1.27),Vector3(.074,.066,.018),"sill_deck_l")
	_hose_clip("hose_clip_edge_r",Vector3(.434,.24,1.30),Vector3(.074,.066,.018),"sill_deck_r")

## A clip standing on the deck, over a pair of hoses.
func _hose_clip(id: String, at: Vector3, size: Vector3, carried_by: String) -> void:
	block(id,at+Vector3(0,size.y/2,0),size,"metal",carried_by)

## A hose through `points`, its corners bent round `bend` or as far as the runs allow.
func _hose(id: String, points: Array, carried_by: String, bend: float = .045) -> void:
	var path: Array = [points[0]]
	for i in range(1,points.size()-1):
		var p: Vector3 = points[i];var a: Vector3 = points[i-1]-p;var b: Vector3 = points[i+1]-p
		var r := minf(bend,minf(a.length(),b.length())*.48)
		for t: float in [0.0,.25,.5,.75,1.0]:path.append(p+a.normalized()*r*(1-t)*(1-t)+b.normalized()*r*t*t)
	path.append(points.back())
	polyline(id,path,HOSE,"pad",carried_by)

# Keel drawer -----------------------------------------------------------------
## The slide bed between the rig's feet (fixed), the middle rails, and the
## carriage with its pull arm to `handle` (rig coordinates).
func drawer(bed: Node3D, middle: Node3D, carriage: Node3D, handle: Vector3) -> void:
	# Short of the backpack insert's crossbeam (0.42) and the crown's posts (-0.48).
	var z := Vector2(-.45,.395)
	begin(_node(bed,"SlideBedLook",ORIGIN));_bed(z,handle);finish()
	begin(_node(middle,"SlideMiddleLook",ORIGIN))
	for side in SIDES:_s("slide_middle"+side[1],side[0],Vector2(.172,.228),Vector2(.75,.80),Vector2(z.x,z.y-.01),"metal","slide_rail"+side[1])
	block_span("slide_middle_tie",Vector3(-.172,.752,z.x+.01),Vector3(.172,.774,z.x+.05),"foundation","slide_middle_l")
	finish()
	begin(_node(carriage,"CarriageLook",ORIGIN));_carriage(z,handle);finish()

func _bed(z: Vector2, handle: Vector3) -> void:
	for side in SIDES:
		var s: float = side[0];var tag: String = side[1]
		_s("bed_plate"+tag,s,Vector2(.13,.258),Vector2(0,.02),z,"foundation","floor")
		for at: float in [z.x+.06,z.y-.06,.02]:tube("bed_anchor",Vector3(s*.148,.02,at),Vector3(s*.148,.045,at),.012,"metal","bed_plate"+tag,6)
		for at in [["f",z.x+.045],["b",z.y-.045]]:
			_s("bed_leg_%s%s"%[at[0],tag],s,Vector2(.172,.248),Vector2(.02,.55),Vector2(at[1]-.038,at[1]+.038),"frame","bed_plate"+tag)
		tube("bed_brace"+tag,Vector3(s*.21,.06,z.x+.09),Vector3(s*.21,.53,z.y-.09),.02,"frame","bed_leg_f"+tag)
		tube("bed_brace_x"+tag,Vector3(s*.21,.53,z.x+.09),Vector3(s*.21,.06,z.y-.09),.02,"frame","bed_leg_f"+tag)
		# A C150 channel, open outward, under each rail.
		var beam := "bed_channel"+tag
		_s(beam,s,Vector2(.168,.25),Vector2(.55,.565),z,"frame","bed_leg_f"+tag)
		_b(beam+"_web",s,Vector2(.168,.186),Vector2(.565,.685),z,"frame",beam)
		_s(beam+"_top",s,Vector2(.168,.25),Vector2(.685,.70),z,"frame",beam+"_web")
		for at: float in [z.x+.01,-.13,.18,z.y-.01]:_b("bed_stiffener",s,Vector2(.186,.244),Vector2(.565,.685),Vector2(at-.007,at+.007),"frame",beam+"_web")
		_s("slide_rail"+tag,s,Vector2(.165,.235),Vector2(.70,.75),z,"metal",beam+"_top")
		# Bolted to the rig's sill.
		_s("bed_bracket"+tag,s,Vector2(.248,.2745),Vector2(.07,.20),Vector2(z.y-.12,z.y-.02),"foundation","bed_leg_b"+tag)
	for tie in [["f",z.x+.02],["m",.23],["b",z.y-.02]]:block_span("bed_tie_"+tie[0],Vector3(-.168,.60,tie[1]-.02),Vector3(.168,.68,tie[1]+.02),"frame","bed_channel_l_web")
	block_span("bed_tie_low",Vector3(-.172,.10,z.x+.02),Vector3(.172,.17,z.x+.05),"frame","bed_leg_f_l")
	# The stop the carriage runs in against, seen with the drawer out.
	# The rails run in against a buffered stop on the end of each channel, under
	# the modules that sit low here (the core hangs to 0.83).
	for side in SIDES:
		_s("drawer_stop"+side[1],side[0],Vector2(.16,.25),Vector2(.56,.82),Vector2(z.y,z.y+.014),"frame","bed_channel%s_web"%side[1])
		_b("drawer_buffer"+side[1],side[0],Vector2(.176,.224),Vector2(.757,.815),Vector2(z.y-.01,z.y),"pad","drawer_stop"+side[1])
		for y: float in [.60,.65]:bolt(Vector3(side[0]*.22,y,z.y+.014),Vector3.BACK,1.0)
	# Floor bands where the drawer comes out: the hip's front to its full reach.
	var out := Vector2(-2.40,-1.10)
	for side in SIDES:
		var strip: String = "drawer_strip"+side[1]
		_b(strip,side[0],Vector2(.40,.48),Vector2(0,.0135),out,"foundation","floor")
		stripes("drawer_band"+side[1],Vector3(side[0]*.44,.0148,(out.x+out.y)/2),Vector3(0,0,(out.y-out.x)/2),Vector3(.04,0,0),.09,strip,"marking")

func _carriage(z: Vector2, handle: Vector3) -> void:
	for side in SIDES:
		var s: float = side[0];var tag: String = side[1]
		_s("carriage_rail"+tag,s,Vector2(.179,.221),Vector2(.80,.85),Vector2(z.x,z.y-.01),"metal","slide_middle"+tag)
		_s("carriage_beam"+tag,s,Vector2(.16,.24),Vector2(.85,.91),Vector2(-.385,.185),"moving","carriage_rail"+tag)
		_s("carriage_edge"+tag,s,Vector2(.275,.30),Vector2(.865,.91),Vector2(-.40,.20),"moving","carriage_plate")
		for at: float in [-.30,-.10,.10]:_b("carriage_rib",s,Vector2(.24,.275),Vector2(.87,.91),Vector2(at-.008,at+.008),"moving","carriage_plate")
		# The keel stands on its two skirts.
		_s("keel_saddle"+tag,s,Vector2(.185,.298),Vector2(.93,.95),Vector2(-.38,.18),"pad","carriage_plate")
	for at: float in [-.40,.18]:_b("carriage_end_"+("f" if at<0 else "b"),1.0,Vector2(-.275,.275),Vector2(.865,.91),Vector2(at,at+.02),"moving","carriage_plate")
	# Between the saddles: a bolted tread panel with a slot at either end.
	span("carriage_panel",Vector3(-.155,.93,-.34),Vector3(.155,.938,.14),"deck","carriage_plate")
	for z_: float in [-.31,-.10,.11]:
		for s: float in [-1.0,1.0]:bolt(Vector3(s*.135,.938,z_),Vector3.UP,.8)
	for z_: float in [-.375,.172]:block_span("carriage_slot",Vector3(-.13,.93,z_-.011),Vector3(.13,.9315,z_+.011),"grip","carriage_plate")
	span("carriage_plate",Vector3(-.30,.91,-.40),Vector3(.30,.93,.20),"moving","carriage_beam_l")
	# The pull arm to the T-bar, haunched where it leaves the carriage.
	span("pull_arm",Vector3(handle.x-.025,handle.y-.025,handle.z),Vector3(handle.x+.025,handle.y+.025,-.40),"moving","carriage_end_f")
	for s: float in [-1.0,1.0]:gusset("pull_arm_haunch",Vector3(handle.x+s*.025,handle.y-.005,-.40),Vector3(s,0,0),Vector3.FORWARD,.15,.26,.03,"moving","carriage_end_f")

# Socket stands -----------------------------------------------------------------
## Draws one stand per centre in `centers`, its cradle under that stand's pivot
## node. Returns the cradles, for turn().
func socket_stands(parent: Node3D, centers: Dictionary, pivots: Dictionary) -> Dictionary:
	var stand := _shared(_stand);var cradle := _shared(_cradle);var cradles: Dictionary = {}
	for id in centers:
		var at: Vector3 = centers[id]
		_place(stand,"Stand_"+id,parent).position = Vector3(at.x,0,at.z)
		cradles[id] = _place(cradle,"Cradle_"+id,pivots[id])
	return cradles

## A cradle turned with its socket: 0 bowl-up .. 1 upright.
static func turn(cradle: Node3D, turned: float) -> void:
	cradle.basis = Basis(Vector3.RIGHT,PI*(1.0-turned))

func _shared(build: Callable) -> Dictionary:
	var holder := Node3D.new()
	begin(holder,"shared");build.call();finish()
	var out: Dictionary = {"mesh":(holder.get_child(0) as MeshInstance3D).mesh,"pieces":holder.get_meta("platform_kit_pieces")}
	holder.free()
	return out

static func _place(shared: Dictionary, title: String, parent: Node3D) -> MeshInstance3D:
	var node := MeshInstance3D.new();node.name = "Rig_"+title;node.mesh = shared.mesh
	node.set_meta("platform_kit_mesh",true);node.set_meta("platform_kit_pieces",shared.pieces)
	parent.add_child(node)
	return node

## Two A-frame pedestals on their own footings, with the bearings the cradle
## turns in; the +x one carries the gearbox the hand wheel is bolted to. Between
## them a shallow dark well with a rim: the socket's lugs turn down into it.
## The rim of the well under a socket stand, and the top of the stand's slab.
const WELL_RIM := .052

## The rim's section, from the well outward.
static func _rim() -> PackedVector2Array:
	return PackedVector2Array([Vector2(0,0),Vector2(.07,0),Vector2(.07,.006),Vector2(.030,WELL_RIM),Vector2(0,WELL_RIM)])

func _stand() -> void:
	block_span("well_floor",Vector3(-.75,0,-.90),Vector3(.75,.0135,.90),"pad","floor")
	for s: float in [-1.0,1.0]:
		# The rim: a black inner wall, a steel angle and a slope down to the floor.
		block_span("well_wall",Vector3(s*.715,.0135,-.86),Vector3(s*.722,WELL_RIM-.001,.86),"pad","well_floor")
		block_span("well_wall",Vector3(-.715,.0135,s*.853),Vector3(.715,WELL_RIM-.001,s*.86),"pad","well_floor")
		prism("well_rim",_rim(),Transform3D(Basis(Vector3(s,0,0),Vector3.UP,Vector3(0,0,s)),Vector3(s*.722,0,0)),1.86,"frame","floor")
		prism("well_rim",_rim(),Transform3D(Basis(Vector3(0,0,s),Vector3.UP,Vector3(-s,0,0)),Vector3(0,0,s*.86)),1.444,"frame","floor")
	for side in SIDES:
		var s: float = side[0];var tag: String = side[1]
		_s("stand_plate"+tag,s,Vector2(.93,1.17),Vector2(0,.02),Vector2(-.33,.33),"foundation","floor")
		for z: float in [-.29,.29]:
			for x: float in [.955,1.145]:tube("stand_anchor",Vector3(s*x,.02,z),Vector3(s*x,.05,z),.013,"metal","stand_plate"+tag,6)
		_s("stand_sill"+tag,s,Vector2(.985,1.115),Vector2(.02,.08),Vector2(-.29,.29),"frame","stand_plate"+tag)
		var foot := Vector2(.215,.07);var top := Vector2(.085,.935)
		var lean := atan2(foot.x-top.x,top.y-foot.y);var length := foot.distance_to(top)
		for way: float in [-1.0,1.0]:
			box("stand_leg"+tag,Vector3(s*1.05,(foot.y+top.y)/2,way*(foot.x+top.x)/2),Vector3(.10,length,.10),"frame","stand_sill"+tag,Basis(Vector3.RIGHT,-way*lean),.012)
			gusset("stand_gusset"+tag,Vector3(s*1.05,.08,way*.262),Vector3(0,0,-way),Vector3.UP,.18,.20,.112,"frame","stand_sill"+tag)
		_s("stand_tie"+tag,s,Vector2(1.012,1.088),Vector2(.40,.47),Vector2(-.12,.12),"frame","stand_leg"+tag)
		prism("stand_web"+tag,PackedVector2Array([Vector2(-.12,.66),Vector2(.12,.66),Vector2(.09,.93),Vector2(-.09,.93)]),Transform3D(Basis(Vector3.BACK,Vector3.UP,Vector3.LEFT),Vector3(s*1.05,0,0)),.03,"frame","stand_leg"+tag)
		_s("stand_cap"+tag,s,Vector2(.968,1.128),Vector2(.93,.955),Vector2(-.15,.15),"frame","stand_leg"+tag)
		_s("bearing_foot"+tag,s,Vector2(.985,1.112),Vector2(.955,.985),Vector2(-.145,.145),"grip","stand_cap"+tag)
		for z: float in [-.12,.12]:bolt(Vector3(s*1.05,.985,z),Vector3.UP,1.8)
		_s("bearing_block"+tag,s,Vector2(.988,1.108),Vector2(.985,1.10),Vector2(-.095,.095),"grip","bearing_foot"+tag)
		var axis := Transform3D(Basis(Vector3(0,s,0),Vector3(s,0,0),Vector3(0,0,-1)),Vector3(0,PIVOT_Y,0))
		_turned("bearing"+tag,axis,[Vector2(0,.978),Vector2(.095,.978),Vector2(.105,.988),Vector2(.105,1.108),Vector2(.095,1.118),Vector2(0,1.118)],"grip","bearing_block"+tag,24)
	# The wheel's gearbox: a round housing with the plate its bracket bolts to.
	var out := Transform3D(Basis(Vector3.UP,Vector3.RIGHT,Vector3.FORWARD),Vector3(0,PIVOT_Y,0))
	_turned("gearbox",out,[Vector2(0,1.108),Vector2(.125,1.108),Vector2(.125,1.114),Vector2(0,1.114)],"foundation","bearing_r",24)
	block_span("wheel_plate",Vector3(1.114,.97,-.09),Vector3(1.13,1.37,.09),"frame","gearbox")
	_s("wheel_plate_stay",1.0,Vector2(1.02,1.114),Vector2(1.205,1.35),Vector2(-.012,.012),"frame","bearing_r")
	# The stops on the other pedestal's outer face, one for each end of the turn:
	# the dog swings between them through the back.
	block_span("stop_plate",Vector3(-1.142,.88,-.13),Vector3(-1.128,1.32,.02),"frame","stand_cap_l")
	for y: Vector2 in [Vector2(1.235,1.305),Vector2(.895,.965)]:
		block_span("stop_block",Vector3(-1.185,y.x,-.085),Vector3(-1.142,y.y,-.037),"frame","stop_plate")
		block_span("stop_buffer",Vector3(-1.181,y.x+.005,-.037),Vector3(-1.146,y.y-.005,-.0255),"pad","stop_block")

## The yellow cradle, from the pivot, as it stands with its socket upright: an
## arm down from each trunnion to a ring below the socket, and four posts up
## between its lugs to black pads under the bolt flange. Bowl-up it stands over
## the bowl, open for the liner.
func _cradle() -> void:
	for side in SIDES:
		var s: float = side[0];var tag: String = side[1]
		var axis := Transform3D(Basis(Vector3(0,s,0),Vector3(s,0,0),Vector3(0,0,-1)),Vector3.ZERO)
		tube("trunnion"+tag,Vector3(s*.93,0,0),Vector3(s*(1.18 if s<0 else 1.06),0,0),.045,"metal","bearing"+tag,16)
		_turned("trunnion_hub"+tag,axis,[Vector2(0,.90),Vector2(.095,.90),Vector2(.095,.952),Vector2(.075,.962),Vector2(0,.962)],"moving","trunnion"+tag,20)
		prism("cradle_arm"+tag,PackedVector2Array([Vector2(-.085,.06),Vector2(.085,.06),Vector2(.15,RING_Y.y),Vector2(.15,RING_Y.x),Vector2(-.15,RING_Y.x),Vector2(-.15,RING_Y.y)]),Transform3D(Basis(Vector3.BACK,Vector3.UP,Vector3.LEFT),Vector3(s*.925,0,0)),.036,"moving","trunnion_hub"+tag)
		_s("cradle_foot"+tag,s,Vector2(.69,.907),Vector2(RING_Y.x-.003,RING_Y.y+.003),Vector2(-.145,.145),"moving","cradle_arm"+tag)
		for z: float in [-.10,.10]:gusset("cradle_gusset"+tag,Vector3(s*.907,RING_Y.x-.003,z),Vector3(-s,0,0),Vector3.DOWN,.20,.09,.02,"moving","cradle_foot"+tag)
		_s("cradle_rib"+tag,s,Vector2(.943,.957),Vector2(-.66,-.08),Vector2(-.022,.022),"moving","cradle_arm"+tag)
	_ring()
	for angle: float in PADS:
		var a := deg_to_rad(angle);var out := Vector3(cos(a),0,sin(a));var along := Vector3(-sin(a),0,cos(a))
		var turn_ := Basis(out,Vector3.UP,out.cross(Vector3.UP));var tag := "_%d"%int(angle)
		var at := func(r: float, y: float) -> Vector3:return out*r+Vector3(0,y,0)
		box("cradle_post"+tag,at.call(.695,(RING_Y.y+FLANGE_Y-.055)/2),Vector3(.10,FLANGE_Y-.055-RING_Y.y,.09),"moving","cradle_ring_%d"%roundi(angle/30.0),turn_)
		for way: float in [-1.0,1.0]:gusset("post_gusset"+tag,at.call(.68,RING_Y.y)+along*way*.045,along*way,Vector3.UP,.10,.21,.02,"moving","cradle_post"+tag)
		box("pad_seat"+tag,at.call(.700,FLANGE_Y-.0425),Vector3(.135,.025,.12),"moving","cradle_post"+tag,turn_)
		box("cradle_pad"+tag,at.call(.670,FLANGE_Y-.0155),Vector3(.026,.029,.09),"pad","pad_seat"+tag,turn_)
		# The horn that locates the flange's rim.
		box("cradle_horn"+tag,at.call(.7125,FLANGE_Y-.0025),Vector3(.045,.055,.05),"metal","pad_seat"+tag,turn_)
	# The stop dog, on the trunnion's end outside the far pedestal.
	var axis := Transform3D(Basis(Vector3(0,-1,0),Vector3(-1,0,0),Vector3(0,0,-1)),Vector3.ZERO)
	_turned("dog_hub",axis,[Vector2(0,1.146),Vector2(.07,1.146),Vector2(.07,1.182),Vector2(0,1.182)],"moving","trunnion_l",16)
	block_span("stop_dog",Vector3(-1.180,.05,-.025),Vector3(-1.148,.205,.025),"moving","dog_hub")

## The ring: a rolled channel, open outward, recorded as twelve chords.
func _ring() -> void:
	var y := RING_Y;var web := RING.y-.018;var lip := .018
	_add("moving",HolderLook._lathe([Vector2(RING.x,y.x),Vector2(RING.y,y.x),Vector2(RING.y,y.x+lip),Vector2(web,y.x+lip),Vector2(web,y.y-lip),Vector2(RING.y,y.y-lip),Vector2(RING.y,y.y),Vector2(RING.x,y.y),Vector2(RING.x,y.x)],72),Transform3D.IDENTITY)
	for k in 12:
		var a := TAU*k/12;var out := Vector3(cos(a),0,sin(a));var inner := RING.x*cos(PI/12)
		var by: String = "cradle_foot_r" if k==0 else "cradle_foot_l" if k==6 else "cradle_ring_%d"%(k-1 if k<6 else (k+1)%12)
		_piece("cradle_ring_%d"%k,Transform3D(Basis(out,Vector3.UP,out.cross(Vector3.UP)),out*(inner+RING.y)/2+Vector3(0,(y.x+y.y)/2,0)),Vector3(RING.y-inner,y.y-y.x,2*RING.y*tan(PI/12)),by,"moving")

# Heavy-part rack ---------------------------------------------------------------
## Three welded stands on one bed, each with the pads its part rests on. `stands`:
## id -> {"at": floor centre, "size": plan, "top": height}; `lo` to `hi`: the bed.
func rack(parent: Node3D, stands: Dictionary, lo: Vector3, hi: Vector3) -> void:
	begin(_node(parent,"HeavyRackLook"))
	_rack_bed(stands.values(),lo,hi)
	for id: String in stands:
		var tag := "_"+id.trim_prefix("heavy_rack_")
		var stand: Dictionary = stands[id]
		_rack_stand(tag,stand.at,stand.size,stand.top,lo,hi)
		if id == "heavy_rack_bearing":
			# North rail, between the pad and the bottom of the rail.
			var face: Vector3 = stand.at+Vector3(0,stand.top-.075,.015-stand.size.y/2)
			preload("res://scripts/primitives.gd").plate(parent,"WAIST BEARING",face,.30,PI)
	finish()

## The bed: two I-beams under the stands' legs from end to end, a cross beam at
## every pair of legs and in the middle of each bay, clips bolted to the floor. Web
## plates stand under every leg. The two bays between the stands have a deck.
const RACK_BEAM := .07
const RACK_FLANGE := .014
func _rack_bed(stands: Array, lo: Vector3, hi: Vector3) -> void:
	var legs: Array[float] = []
	for stand in stands:
		for x: float in [-1.0,1.0]:legs.append(stand.at.x+x*(stand.size.x/2-.07))
	legs.sort()
	var bays: Array = [Vector2(legs[1],legs[2]),Vector2(legs[3],legs[4])]
	var under := hi.y-RACK_FLANGE
	for side in 2:
		var z: float = [lo.z+RACK_BEAM,hi.z-RACK_BEAM][side];var out: float = [-1.0,1.0][side];var tag := "_%d"%side
		span("rack_bed_foot"+tag,Vector3(lo.x,0,z-RACK_BEAM),Vector3(hi.x,RACK_FLANGE,z+RACK_BEAM),"foundation","floor")
		span("rack_bed_web"+tag,Vector3(lo.x+.012,RACK_FLANGE,z-.007),Vector3(hi.x-.012,under,z+.007),"foundation","rack_bed_foot"+tag)
		span("rack_bed_beam"+tag,Vector3(lo.x,under,z-RACK_BEAM),Vector3(hi.x,hi.y,z+RACK_BEAM),"foundation","rack_bed_web"+tag)
		for x: float in legs+bays.map(func(bay):return (bay.x+bay.y)/2):
			for at: float in ([x-.045,x+.045] if x in legs else [x]):
				block_span("rack_bed_rib"+tag,Vector3(at-.006,RACK_FLANGE,z+out*.007),Vector3(at+.006,under,z+out*(RACK_BEAM-.008)),"foundation","rack_bed_foot"+tag)
		for x: float in [legs[0]+.22,(legs[1]+legs[2])/2,(legs[3]+legs[4])/2-.33,(legs[3]+legs[4])/2+.33,legs[5]-.22]:
			var clip := Vector3(x,0,z+out*RACK_BEAM)
			block_span("rack_bed_clip"+tag,clip+Vector3(-.06,0,0),clip+Vector3(.06,RACK_FLANGE,out*.06),"foundation","floor")
			bolt(clip+Vector3(0,RACK_FLANGE,out*.032),Vector3.UP,1.8)
	var inner := Vector2(lo.z+2*RACK_BEAM,hi.z-2*RACK_BEAM)
	for x: float in legs+bays.map(func(bay):return (bay.x+bay.y)/2):
		# From web to web, under the beams' flanges.
		span("rack_bed_cross",Vector3(x-.04,.02,lo.z+RACK_BEAM+.007),Vector3(x+.04,under,hi.z-RACK_BEAM-.007),"foundation","rack_bed_web_0")
	for bay: Vector2 in bays:
		var middle := (bay.x+bay.y)/2
		for half: Vector2 in [Vector2(bay.x-.04,middle-.004),Vector2(middle+.004,bay.y+.04)]:
			span("rack_bed_deck",Vector3(half.x,under,inner.x+.004),Vector3(half.y,hi.y-.004,inner.y-.004),"deck","rack_bed_cross")
			for x: float in [half.x+.03,half.y-.03]:
				for z: float in [inner.x+.05,inner.y-.05]:bolt(Vector3(x,hi.y-.004,z),Vector3.UP)

func _rack_stand(tag: String, at: Vector3, plan: Vector2, top: float, lo: Vector3, hi: Vector3) -> void:
	var h := plan/2;var pad := .025;var frame := top-pad;var deep := .10
	for x: float in [-1.0,1.0]:
		for z: float in [-1.0,1.0]:
			var leg := at+Vector3(x*(h.x-.07),hi.y,z*(h.y-.07));var foot := leg+Vector3.UP*.014
			# Bolted down on the bed's beam, a gusset each way as far as the beam goes.
			block_span("rack_plate"+tag,Vector3(maxf(leg.x-.15,lo.x+.006),leg.y,leg.z-.062),Vector3(minf(leg.x+.15,hi.x-.006),foot.y,leg.z+.062),"foundation","rack_bed_beam_%d"%int(z>0))
			box("rack_leg"+tag,Vector3(leg.x,(foot.y+frame-deep)/2,leg.z),Vector3(.10,frame-deep-foot.y,.10),"frame","rack_plate"+tag,Basis.IDENTITY,.008)
			for along: float in [-1.0,1.0]:
				if leg.x+along*.15<lo.x or leg.x+along*.15>hi.x:continue
				gusset("rack_foot_gusset"+tag,foot+Vector3(along*.05,0,0),Vector3(along,0,0),Vector3.UP,.09,minf(.12,frame-deep-foot.y-.004),.014,"frame","rack_plate"+tag)
				for across: float in [-.042,.042]:bolt(foot+Vector3(along*.115,0,across),Vector3.UP,1.3)
	for z: float in [-1.0,1.0]:
		span("rack_rail"+tag,at+Vector3(-h.x+.01,frame-deep,z*(h.y-.07)-.055),at+Vector3(h.x-.01,frame,z*(h.y-.07)+.055),"frame","rack_leg"+tag)
	for x: float in [-(h.x-.07),0.0,h.x-.07]:
		span("rack_cross"+tag,at+Vector3(x-.05,frame-deep+.006,-h.y+.125),at+Vector3(x+.05,frame-.006,h.y-.125),"frame","rack_rail"+tag)
	if tag=="_cradle":
		# The lean cradle's frame stands on four padded posts, its trunnion lugs clear.
		for x: float in [-1.0,1.0]:
			for z: float in [-1.0,1.0]:
				var foot := at+Vector3(x*.34,frame,z*(h.y-.07))
				span("rack_post"+tag,foot+Vector3(-.045,0,-.04),foot+Vector3(.045,.745-frame,.04),"frame","rack_rail"+tag)
				gusset("rack_gusset"+tag,foot+Vector3(-x*.045,0,0),Vector3(-x,0,0),Vector3.UP,.16,.24,.016,"frame","rack_post"+tag)
				span("rack_pad"+tag,foot+Vector3(-.07,.745-frame,-.055),foot+Vector3(.07,.77-frame,.055),"pad","rack_post"+tag)
		return
	for x: float in [-1.0,1.0]:
		for z: float in [-1.0,1.0]:
			var spot := at+Vector3(x*.36,frame,z*(h.y-.07))
			span("rack_pad"+tag,spot+Vector3(-.10,0,-.05),spot+Vector3(.10,pad,.05),"pad","rack_rail"+tag)
