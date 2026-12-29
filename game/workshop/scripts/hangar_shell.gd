extends RefCounted
## The hall's steel: profiled sheet cladding on girts, laced columns under the crane
## runways, wind posts, bracing, roof trusses with gussets, purlins and rooflights,
## the roller shutter, duct, pipes and conduit. What stands out from a wall is solid too
## (HangarSteel, one body of plain boxes), so no player, rig or crane load passes through it. Everything stays within .75 m of a
## wall, above 23.8 m, or inside the outline of the piece it dresses.
## Repeated bars are unit boxes and cylinders in a few MultiMeshes, one set a wall:
## the whole frame is some twenty draw calls.
## The shell sits on its own layer, so the key casts no shadow of it, the windows' light
## passes it by, and the reflection probe sees it without the equipment.
const Masks = preload("res://scripts/render_masks.gd")
const LAYER := 1 << 18
const RIB := .4 # One rib to the next, along the sheet.
const RIB_DEPTH := .08
const KERB := .5 # The wall's foot, below the sheet.
const WINDOW := [-8.0,38.0,17.4,21.2] # Along the long walls, and up.
const FRAMES := [-7.0,1.0,10.0,19.0,28.3,37.0]
const CRANE_FRAMES := [-7.0,1.0,19.0,37.0] # Where the layout's crane columns stand.
const TRUSSES := [-6.0,2.0,10.0,18.0,26.0,34.0]
const PURLIN := 2.2
const LANDING_HEAD := 6.8 # Clear of a head, rails and lamps on the orientation stair's landing.
## Bolt heads are drawn within this many metres, where one is some four pixels wide or more.
## They come in blocks of this size, so what is out of view or far off costs nothing.
const BOLT_SEEN := 16.0
const BOLT_BLOCK := Vector3(13.5,12.5,16.2)
var hall: RefCounted # hangar_dressing.gd
var boxes: Dictionary = {}
var rods: Dictionary = {}

func _init(dressing: RefCounted) -> void:
	hall = dressing

func build() -> void:
	for wall in hall.WALLS:_cladding(wall)
	for wall in ["W","E"]:
		_girts(wall,[8.0,12.0,16.6])
		_window(wall)
		_bracing(wall)
	for wall in ["N","S"]:_girts(wall,[8.0,12.0,16.6,20.6])
	_columns()
	_posts()
	_aisle_posts()
	_crane_steel()
	_roof()
	_door()
	_services()
	for key in boxes:_publish(boxes[key],BoxMesh.new(),key)
	var cylinder := CylinderMesh.new();cylinder.top_radius = .5;cylinder.bottom_radius = .5;cylinder.height = 1;cylinder.radial_segments = 12;cylinder.rings = 0
	var head: CylinderMesh = cylinder.duplicate();head.radial_segments = 6;head.cap_top = false # The end against the steel.
	for key in rods:
		var small: bool = key.begins_with("bolt") or key in ["seal:Chain","conduit:Door"]
		var node := _publish(rods[key],head if small else cylinder,key)
		if not key.begins_with("bolt"):continue
		# The range is measured from the middle of the block.
		var block := AABB(rods[key][0].origin,Vector3.ZERO)
		for place in rods[key]:block = block.expand(place.origin)
		node.visibility_range_end = BOLT_SEEN+block.size.length()/2

func _publish(transforms: Array, mesh: Mesh, key: String) -> MultiMeshInstance3D:
	hall._multi(mesh,transforms,hall.mats[key.get_slice(":",0)],LAYER)
	var node: MultiMeshInstance3D = hall.root.get_child(-1)
	node.name = "Shell"+key.replace(":","")
	# The dummy renderer discards MultiMesh transforms. Keep the submitted
	# poses for headless bounds and coverage checks.
	if DisplayServer.get_name()=="headless":node.set_meta("poses",transforms)
	return node

func box(key: String, at: Vector3, size: Vector3, basis: Basis = Basis.IDENTITY) -> void:
	if not boxes.has(key):boxes[key] = []
	boxes[key].append(hall._scaled(at,size,basis))

## A bar from one point to another, `size` across it.
func bar(key: String, from: Vector3, to: Vector3, size: Vector2, up: Vector3 = Vector3.UP) -> void:
	box(key,(from+to)/2,Vector3(size.x,size.y,from.distance_to(to)),_along(from,to,up))

static func _along(from: Vector3, to: Vector3, up: Vector3) -> Basis:
	return Basis.looking_at(to-from,up if absf((to-from).normalized().dot(up)) < .99 else Vector3.RIGHT)

func rod(key: String, from: Vector3, to: Vector3, radius: float) -> void:
	if not rods.has(key):rods[key] = []
	rods[key].append(hall._scaled((from+to)/2,Vector3(radius*2,from.distance_to(to),radius*2),_along(from,to,Vector3.UP)*Basis(Vector3.RIGHT,PI/2)))

## An I-section: two flanges across `up`, joined by a web.
func beam(key: String, from: Vector3, to: Vector3, up: Vector3, depth: float, width: float, flange: float = .035, web: float = .03) -> void:
	for side in [-.5,.5]:
		var off: Vector3 = up*(depth-flange)*side
		bar(key,from+off,to+off,Vector2(width,flange),up)
	bar(key,from,to,Vector2(web,depth-flange*2),up)

## A six-sided bolt head on a face looking along `normal`.
func bolt(at: Vector3, normal: Vector3, radius: float = .035) -> void:
	var block := Vector3i(((at-Vector3(-14.5,0,-9.2))/BOLT_BLOCK).floor())
	rod("bolt:%d%d%d"%[block.x,block.y,block.z],at,at+normal*radius*.9,radius)

func wall_box(key: String, wall: String, along: float, y: float, depth: float, size: Vector3) -> void:
	box(key+":"+wall,hall._wall_at(wall,along,y,depth),hall._wall_size(wall,size.x,size.y,size.z))

func _inward(wall: String) -> Vector3:
	return hall._wall_at(wall,0,0,1)-hall._wall_at(wall,0,0,0)

## Trapezoidal sheet: its crowns lie in the old wall face and its pans behind, so
## what hangs on the wall still touches it. Cut round openings and windows. Every face
## looks straight into the hall; red is how proud it stands, and hangar_wall.gdshader
## rounds the ribs from that.
func _cladding(wall: String) -> void:
	var long: bool = wall in ["W","E"]
	var a0: float = -9.0 if long else -13.85;var a1: float = 39.0 if long else 25.85
	var count := 6 if long else 5
	for i in count:
		var p0 := a0+(a1-a0)*i/count
		var surface := SurfaceTool.new();surface.begin(Mesh.PRIMITIVE_TRIANGLES)
		for piece in hall._cladding(wall,p0,p0+(a1-a0)/count):
			if long and piece[3] > WINDOW[3]:
				_sheet(surface,wall,piece[0],piece[1],piece[2],WINDOW[2])
				_sheet(surface,wall,piece[0],piece[1],WINDOW[3],piece[3])
			else:_sheet(surface,wall,piece[0],piece[1],piece[2],piece[3])
		var node := MeshInstance3D.new();node.name = "Cladding%s%d" % [wall,i];node.mesh = surface.commit()
		node.material_override = hall.mats.wall;node.layers = LAYER
		node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		hall.root.add_child(node)

func _sheet(surface: SurfaceTool, wall: String, a0: float, a1: float, y0: float, y1: float) -> void:
	var inward := _inward(wall)
	# One rib: along the pitch, how proud (0 pan, 1 crown).
	var profile := [[0.0,0.0],[.19,0.0],[.24,1.0],[.35,1.0],[.4,0.0]]
	for n in range(floori(a0/RIB),ceili(a1/RIB)):
		for s in 4:
			var u0: float = n*RIB+profile[s][0];var u1: float = n*RIB+profile[s+1][0]
			var c0 := maxf(u0,a0);var c1 := minf(u1,a1)
			if c1-c0 < .001:continue
			var h0: float = lerpf(profile[s][1],profile[s+1][1],(c0-u0)/(u1-u0));var h1: float = lerpf(profile[s][1],profile[s+1][1],(c1-u0)/(u1-u0))
			var foot0: Vector3 = hall._wall_at(wall,c0,y0,(h0-1)*RIB_DEPTH);var foot1: Vector3 = hall._wall_at(wall,c1,y0,(h1-1)*RIB_DEPTH)
			var rise := Vector3.UP*(y1-y0)
			var normal := (foot1-foot0).cross(Vector3.UP).normalized()
			if normal.dot(inward) < 0:normal = -normal
			# Godot's front faces wind clockwise.
			var corners := [[foot0,h0],[foot0+rise,h0],[foot1+rise,h1],[foot1,h1]]
			if (foot0+rise-foot0).cross(foot1-foot0).dot(normal) > 0:corners.reverse()
			surface.set_normal(inward)
			for index in [0,1,2,0,2,3]:
				surface.set_color(Color(corners[index][1],0,0));surface.add_vertex(corners[index][0])

## Z-shaped rails carry the sheet, painted with it.
func _girts(wall: String, rows: Array) -> void:
	for run in hall._runs(wall,.0):
		var middle: float = (run[0]+run[1])/2;var length: float = run[1]-run[0]
		for y in rows:
			wall_box("girt",wall,middle,y,.1,Vector3(length,.02,.2))
			wall_box("girt",wall,middle,y+.06,.19,Vector3(length,.13,.02))
	# A steel angle caps the kerb, where the sheet comes down to it.
	for run in hall._kerb_runs(wall):wall_box("frame",wall,(run[0]+run[1])/2,KERB+.02,.05,Vector3(run[1]-run[0],.05,.1))

func _window(wall: String) -> void:
	var middle: float = (WINDOW[0]+WINDOW[1])/2;var length: float = WINDOW[1]-WINDOW[0]
	# Fold flat flashing over the exposed ends of the corrugations.
	for side in [-1,1]:
		var rim: float=19.3+side*2.03
		wall_box("girt",wall,middle,rim,.014,Vector3(length,.018,.198))
		wall_box("girt",wall,middle,rim+side*.06,.009,Vector3(length,.12,.018))
		var jamb: float=middle+side*(length/2+.105)
		wall_box("girt",wall,jamb,19.3,.012,Vector3(.018,4.08,.194))
		wall_box("girt",wall,jamb+side*.055,19.3,.009,Vector3(.11,4.08,.018))
	# The glass stands behind the sheet and casts nothing: the sun comes through.
	var glass: MeshInstance3D = hall._wall_box(wall,WINDOW[0],WINDOW[1],WINDOW[2],WINDOW[3],-.2,.02,hall.mats.glazing)
	Masks.set_layers(glass,LAYER);glass.name = "Glazing"+wall
	for i in 24:wall_box("mullion",wall,WINDOW[0]+i*2,19.3,-.02,Vector3(.2 if i%2 == 0 else .08,3.8,.34 if i%2 == 0 else .2))
	for y in [WINDOW[2],19.9,WINDOW[3]]:
		var edge: bool = y in [WINDOW[2],WINDOW[3]]
		wall_box("mullion",wall,middle,y,.02 if edge else -.03,Vector3(length,.26 if edge else .07,.42 if edge else .16))

## Two braced bays a wall: crossed angles to plates bolted at their ends and middle.
func _bracing(wall: String) -> void:
	for bay in [[10.0,19.0],[28.3,37.0]] if wall == "W" else [[-7.0,1.0],[19.0,28.3]]:
		var low := LANDING_HEAD+.4 if wall == "W" and bay[0] == 10.0 else 3.7
		var high := 14.0;var depth := .3
		var a0: float = bay[0]+.3;var a1: float = bay[1]-.3
		_solid(wall,a0,a1,low-.4,high+.4,0,depth+.05)
		for pair in [[a0,low,a1,high],[a0,high,a1,low]]:
			var from: Vector3 = hall._wall_at(wall,pair[0],pair[1],depth);var to: Vector3 = hall._wall_at(wall,pair[2],pair[3],depth)
			bar("frame:"+wall,from,to,Vector2(.32,.03),_inward(wall))
			bar("frame:"+wall,from,to,Vector2(.03,.16),_inward(wall))
			for end in [from,to]:_gusset(wall,end,1.2)
		_gusset(wall,hall._wall_at(wall,(a0+a1)/2,(low+high)/2,depth),1.3)

func _gusset(wall: String, at: Vector3, side: float) -> void:
	var inward := _inward(wall)
	box("frame:"+wall,at+inward*.02,hall._wall_size(wall,side,side*.8,.03))
	for a in [-.36,-.12,.12,.36]:
		for y in [-.27,.27]:bolt(at+inward*.035+hall._wall_size(wall,a*side,0,0)+Vector3.UP*y*side,inward,.04)

## A column at every frame line. Where a crane column stands, a second leg against
## the wall is laced to it; between those, one deep section.
func _columns() -> void:
	for wall in ["W","E"]:
		var inward := _inward(wall);var key: String = "frame:"+wall
		for z in FRAMES:
			# The orientation room's balcony and stair stand under two west legs.
			var foot: float = {1.0:9.2,10.0:LANDING_HEAD}.get(z,0.0) if wall == "W" else 0.0
			var paired: bool = z in CRANE_FRAMES
			var depth := .35 if paired else (.7 if wall == "W" else .6)
			beam(key,hall._wall_at(wall,z,foot,depth/2),hall._wall_at(wall,z,24.5,depth/2),inward,depth,.7,.05,.04)
			if foot == 0.0:
				_base(wall,z,depth)
			# A laced pair is one obstacle, wall to runway column: nobody walks between.
			_solid(wall,z-.35,z+.35,foot,24.5,0,depth)
			# The lacing is no wider than the runway column: the crane ride's deck passes beside both.
			if paired and wall == "W":_solid(wall,z-.2,z+.2,maxf(foot,.3),24.5,depth,depth+.57)
			# Splices, stiffeners, and the shelf the runway sits on.
			for y in [8.6,16.9]:
				if y < foot:continue
				wall_box("frame",wall,z,y,depth+.012,Vector3(.62,1.4,.024))
				for a in [-.24,.24]:
					for row in 5:bolt(hall._wall_at(wall,z+a,y-.56+row*.28,depth+.024),inward)
			if paired:
				var gap: float = .8 if wall == "W" else 0.0
				var y := maxf(foot,3.6)
				var up := true
				while gap > 0 and y < 22.4:
					if y < 14.3 or y > 15.3:
						for side in [-.17,.17]:
							bar(key,hall._wall_at(wall,z+side,y if up else y+.9,depth),hall._wall_at(wall,z+side,y+.9 if up else y,depth+gap),Vector2(.09,.02),Vector3.BACK)
					up = not up;y += .9
				for level in [3.5,9.2,16.4,22.5]:
					if level >= foot:wall_box("frame",wall,z,level,(depth+gap+.02)/2,Vector3(.4,.6,depth+gap+.02))
			else:
				wall_box("frame",wall,z,22.85,.55,Vector3(.6,.9,1.1 if wall == "W" else .7))
				for y in [4.0,12.0,20.0]:wall_box("frame",wall,z,y,depth/2,Vector3(.66,.03,depth-.04))
		# Eaves girder: the trusses land on it, whatever column stands below.
		beam(key,hall._wall_at(wall,-8.8,24.2,.3),hall._wall_at(wall,38.8,24.2,.3),Vector3.UP,.6,.45)

## A box of the walls' one solid: along the wall, up, and out from it.
func _solid(wall: String, a0: float, a1: float, y0: float, y1: float, d0: float, d1: float) -> void:
	var body: StaticBody3D = hall.root.get_node_or_null("HangarSteel")
	if body == null:
		body = StaticBody3D.new();body.name = "HangarSteel";hall.root.add_child(body)
	var shape := CollisionShape3D.new();shape.shape = BoxShape3D.new()
	shape.shape.size = hall._wall_size(wall,a1-a0,y1-y0,d1-d0)
	shape.position = hall._wall_at(wall,(a0+a1)/2,(y0+y1)/2,(d0+d1)/2);body.add_child(shape)

func _base(wall: String, along: float, depth: float) -> void:
	var inward := _inward(wall)
	wall_box("frame",wall,along,.03,depth/2,Vector3(1.05,.06,depth+.1))
	for side in [-1,1]:
		wall_box("frame",wall,along+side*.42,.24,depth/2,Vector3(.16,.36,.03))
		for d in [.1,depth-.06]:bolt(hall._wall_at(wall,along+side*.45,.06,d),Vector3.UP,.045)

## A standalone aisle has no adjoining cabinet runs. The sides and the
## rear rack butt against the roof posts in its two blind corners.
func _aisle_posts() -> void:
	for room in hall._deep_aisles():
		if not room.has("corner_posts"):continue
		var width: float = room.corner_posts
		var z: float = room.z0+width/2
		for x in [room.x0+width/2,room.x1-width/2]:
			beam("frame:S",Vector3(x,.04,z),Vector3(x,room.roof,z),Vector3.BACK,width,width)
			box("frame:S",Vector3(x,.02,z),Vector3(width,.04,width))
			var depth: float = room.z0-hall.WALLS.S[1]
			_solid("S",x-width/2,x+width/2,0,room.roof,depth,depth+width)

## Wind posts carry the end walls between the long ones.
func _posts() -> void:
	for post in [["N",-10.2,0.0],["N",-1.6,0.0],["S",-8.2,3.9],["S",4.1,3.9],["S",12.4,3.9],["S",17.6,3.9]]:
		var wall: String = post[0];var inward := _inward(wall)
		beam("frame:"+wall,hall._wall_at(wall,post[1],post[2],.25),hall._wall_at(wall,post[1],24.9,.25),inward,.5,.6,.05,.04)
		_solid(wall,post[1]-.3,post[1]+.3,post[2],24.9,0,.5)
		if post[2] == 0.0:_base(wall,post[1],.5)
		for y in [8.6,16.9]:
			wall_box("frame",wall,post[1],y,.512,Vector3(.54,1.4,.024))
			for a in [-.2,.2]:
				for row in 5:bolt(hall._wall_at(wall,post[1]+a,y-.56+row*.28,.524),inward)
	# The high tie across each end wall, and one braced bay beside the door.
	beam("frame:N",hall._wall_at("N",-13.8,22.9,.3),hall._wall_at("N",25.8,22.9,.3),Vector3.UP,.5,.35)
	beam("frame:S",hall._wall_at("S",-13.8,16.0,.3),hall._wall_at("S",25.8,16.0,.3),Vector3.UP,.5,.35)
	_solid("N",-9.9,-1.9,7.6,16.0,0,.35)
	for pair in [[-9.9,8.0,-1.9,15.6],[-9.9,15.6,-1.9,8.0]]:
		var from: Vector3 = hall._wall_at("N",pair[0],pair[1],.3);var to: Vector3 = hall._wall_at("N",pair[2],pair[3],.3)
		bar("frame:N",from,to,Vector2(.32,.03),_inward("N"));bar("frame:N",from,to,Vector2(.03,.16),_inward("N"))
		for end in [from,to]:_gusset("N",end,1.1)
	_gusset("N",hall._wall_at("N",-5.9,11.8,.3),1.2)

## The layout's plain crane columns and runways, drawn as rolled sections in the same outline.
func _crane_steel() -> void:
	var pieces: Dictionary = hall.game.leg_layout.blockout.pieces
	for id in pieces:
		if not (id.begins_with("crane_column") or id.begins_with("crane_runway")):continue
		var visual: MeshInstance3D = pieces[id].visual
		var size: Vector3 = visual.mesh.size;var at := visual.global_position
		visual.visible = false
		if id.begins_with("crane_column"):
			beam("frame:C",at-Vector3.UP*size.y/2,at+Vector3.UP*size.y/2,Vector3.RIGHT,size.x,size.z,.04,.035)
		else:
			beam("frame:C",at-Vector3.BACK*size.z/2,at+Vector3.BACK*size.z/2,Vector3.UP,size.y,size.x,.05,.03)
			for z in range(-7,38,3):box("frame:C",Vector3(at.x,at.y,z),Vector3(size.x-.04,size.y-.1,.02))

## Trusses with double chords, webs and bolted gussets; purlins; rooflights in the
## gaps between the lamp rows.
func _roof() -> void:
	var low := 23.98;var high := 24.62;var bay := 1.98
	var cheeks := []
	var plate := preload("res://scripts/rig_kit_shape.gd").new()
	plate.prism([Vector3(-.45,.14,-.01),Vector3(.45,.14,-.01),
		Vector3(.29,-.19,-.01),Vector3(-.29,-.19,-.01)],Vector3.BACK*.02,"frame")
	for z in TRUSSES:
		var key: String = "frame:R%d" % (int(z)/16)
		beam(key,Vector3(-13.8,low,z),Vector3(25.8,low,z),Vector3.UP,.36,.42,.05)
		# Close the top chord beneath the purlins. Rivet each diagonal
		# at both ends, with a pair of tapered cheek plates at the apex.
		box(key,Vector3(6,high+.10,z),Vector3(39.6,.06,.26))
		for i in 20:
			var x := -13.8+i*bay;var up := i%2 == 0
			bar(key,Vector3(x,low if up else high,z),Vector3(x+bay,high if up else low,z),Vector2(.2,.16))
			if up:
				for side in [-.22,.22]:
					box(key,Vector3(x,low+.14,z+side),Vector3(.95,.55,.02))
					for a in [-.30,.30]:bolt(Vector3(x+a,low+.05,z+side*1.05),Vector3(0,0,signf(side)))
				rod(key,Vector3(x,low,z),Vector3(x,high,z),.05)
			else:
				for side in [-1,1]:
					cheeks.append(Transform3D(Basis.IDENTITY,Vector3(x,high-.07,z+side*.09)))
					for a in [-.25,.25]:bolt(Vector3(x+a,high-.08,z+side*.1),Vector3.BACK*side)
	_publish(cheeks,plate.tool.commit(),"frame:Cheeks")
	var x := -13.0
	while x < 25.8:
		box("purlin",Vector3(x,24.86,15),Vector3(.09,.22,47.7));box("purlin",Vector3(x+.06,24.76,15),Vector3(.12,.02,47.7))
		x += PURLIN
	# Wind bracing in the roof's plane: the end bays and the middle one.
	for i in [0,2,4]:
		for k in 4:
			var x0 := -13.8+k*9.9
			for pair in [[x0,x0+9.9],[x0+9.9,x0]]:bar("frame:R2",Vector3(pair[0],24.2,TRUSSES[i]),Vector3(pair[1],24.2,TRUSSES[i+1]),Vector2(.09,.05))
	for i in 5:
		for at in [-.8,12.4]:
			var z: float = TRUSSES[i]+4
			box("rooflight",Vector3(at,24.985,z),Vector3(1.9,.02,6.6))
			for side in [-1,1]:box("mullion:R",Vector3(at+side*1.0,24.93,z),Vector3(.1,.14,6.8))
			for k in 5:box("mullion:R",Vector3(at,24.95,z-3.3+k*1.65),Vector3(2.0,.08,.07))

## One extruded profile per curtain slat. The rolled return is in shadow
## under the next slat. +Z is into the north wall.
func _roll_profile(width: float, profile: Array) -> ArrayMesh:
	var surface := SurfaceTool.new()
	surface.begin(Mesh.PRIMITIVE_TRIANGLES)
	for i in range(1,profile.size()):
		var a: Vector2 = profile[i-1]
		var b: Vector2 = profile[i]
		var normal := Vector3(0,b.y-a.y,a.x-b.x).normalized()
		surface.set_normal(normal)
		for point in [Vector3(-width/2,a.x,a.y),Vector3(width/2,a.x,a.y),Vector3(width/2,b.x,b.y),
				Vector3(-width/2,a.x,a.y),Vector3(width/2,b.x,b.y),Vector3(-width/2,b.x,b.y)]:
			surface.add_vertex(point)
	surface.index()
	return surface.commit()

func _door() -> void:
	# Keep the existing collision from Z38.27 to 38.85, including the
	# guides, drive and head box. The building still owns the back wall.
	_solid("N",2.25,23.75,0,21.9,0,.58)
	var width: float = hall.DOOR.y-hall.DOOR.x
	var centre: float = (hall.DOOR.x+hall.DOOR.y)/2
	var profiles := [Vector2(0,.028),Vector2(.016,-.012),Vector2(.040,-.016),
		Vector2(.063,.005),Vector2(.118,-.018),Vector2(.192,-.032),
		Vector2(.269,-.026),Vector2(.342,-.009),Vector2(.384,.021),Vector2(.4,.028)]
	var rows := []
	for i in 51:rows.append(Transform3D(Basis.IDENTITY,Vector3(centre,.40+.40*i,38.71)))
	_publish(rows,_roll_profile(width,profiles),"door:Curtain")
	box("seal",Vector3(centre,.048,38.69),Vector3(width,.096,.19))
	beam("frame:D",Vector3(2.25,.248,38.69),Vector3(23.75,.248,38.69),Vector3.UP,.304,.24,.052,.11)
	# Wrap the cut wall edges into the backs of both guide channels.
	for edge in [hall.DOOR.x,hall.DOOR.y]:
		var side := -1 if edge==hall.DOOR.x else 1
		box("girt:N",Vector3(edge+side*.055,10.4,38.84),Vector3(.11,20.8,.02))
		box("girt:N",Vector3(edge+side*.01,10.4,38.74),Vector3(.02,20.8,.18))
	for x in [2.6,23.4]:
		# Lipped channels in front of the curtain, with replaceable
		# striped guards at the two impact points.
		box("frame:D",Vector3(x,10.4,38.55),Vector3(.70,20.8,.20))
		for side in [-1,1]:
			box("purlin:D",Vector3(x+side*.305,10.4,38.417),Vector3(.09,20.8,.066))
		box("hazard",Vector3(x,1.2,38.36),Vector3(.70,2.40,.048))
		for y in [.12,2.28,3.1,6.1,9.1,12.1,15.1]:
			for side in [-1,1]:
				var p := Vector3(x+side*.305,y,38.336 if y<2.4 else 38.384)
				rod("conduit:Door",p,p+Vector3.FORWARD*.032,.042)
	# The drum's rolled hood and two folded hems.
	var hood := [Vector2(0,.47),Vector2(.05,.19),Vector2(.13,.073),Vector2(.26,0),
		Vector2(.84,0),Vector2(.97,.073),Vector2(1.05,.19),Vector2(1.1,.47)]
	_publish([Transform3D(Basis.IDENTITY,Vector3(centre,20.8,38.28))],_roll_profile(width,hood),"frame:Hood")
	for x in [2.32,23.68]:box("purlin:D",Vector3(x,21.35,38.57),Vector3(.14,1.08,.54))
	# Reduction motor on the east guide, duplex roller chain to the drum.
	box("frame:D",Vector3(23.40,18.54,38.50),Vector3(.64,.68,.38))
	rod("purlin:Motor",Vector3(23.4,18.54,38.50),Vector3(22.51,18.54,38.50),.182)
	for i in 7:
		var fin := Vector3(22.55+.068*i,18.54,38.50)
		rod("frame:Drive",fin,fin+Vector3.RIGHT*.024,.208)
	for y in [18.94,20.52]:
		rod("frame:Drive",Vector3(23.4,y,38.33),Vector3(23.4,y,38.45),.236)
		rod("purlin:Motor",Vector3(23.4,y,38.295),Vector3(23.4,y,38.33),.115)
		for i in 12:
			var angle := PI*(i+.5)/12
			var at := Vector3(23.4+.25*cos(angle),y+.25*sin(angle)*signf(y-20),38.316)
			rod("seal:Chain",at,at+Vector3.FORWARD*.042,.032)
	for side in [-1,1]:
		var x: float = 23.4+side*.25
		box("purlin:D",Vector3(x,19.73,38.322),Vector3(.052,1.58,.024))
		for i in 24:
			var at := Vector3(x,18.94+(i+.5)*1.58/24,38.316)
			rod("seal:Chain",at,at+Vector3.FORWARD*.042,.032)

func _plate(wall: String, along: float, y: float, length: float, height: float) -> void:
	wall_box("frame",wall,along,y,.04,Vector3(length,height,.08))

## West, a supply duct through the laced columns with a drop in each bay; east, pipes
## through the webs. Conduit climbs from every board to the tray and on to the roof.
func _services() -> void:
	rod("duct",Vector3(-13.1,14.8,-8.6),Vector3(-13.1,14.8,38.6),.32)
	_solid("W",-8.6,38.6,14.42,15.18,.35,1.13)
	var z := -8.0
	while z < 38:
		rod("duct",Vector3(-13.1,14.8,z),Vector3(-13.1,14.8,z+.05),.36);z += 2.0
	for at in [-3.0,14.5,23.6,32.6]:
		rod("duct",Vector3(-13.1,14.8,at),Vector3(-13.1,10.2,at),.2)
		box("duct",Vector3(-13.05,9.8,at),Vector3(.6,.8,.9))
		_solid("W",at-.45,at+.45,9.4,14.42,.45,1.13)
		for k in 5:box("mullion:W",Vector3(-12.74,9.5+k*.15,at),Vector3(.03,.05,.8))
		rod("duct",Vector3(-13.1,14.3,at),Vector3(-13.1,14.45,at),.27)
	for pipe in [[14.2,.07,"duct"],[14.5,.09,"pipe"],[14.85,.07,"duct"]]:
		rod(pipe[2],hall._wall_at("E",-8.8,pipe[0],.3),hall._wall_at("E",38.8,pipe[0],.3),pipe[1])
	_solid("E",-8.8,38.8,14.1,14.95,.2,.42)
	# What hangs at eye level hangs on flat steel over the ribs: the case at the foot of
	# the orientation stair, the boards, the fire points.
	_plate("W",17.14,1.3,.86,1.06)
	# Paired insulated runs sit on the tray, broken at the shutter and stair.
	for wall in hall.WALLS:
		for run in hall._tray_runs(wall):
			for d in [.105,.231]:
				wall_box("seal",wall,(run[0]+run[1])/2,4.677,d,Vector3(run[1]-run[0],.054,.064))
			var a: float = run[0]+1.0
			while a<run[1]:
				wall_box("tray",wall,a,4.686,.168,Vector3(.058,.072,.24))
				a+=3.5
	for item in hall.BOARDS:
		var feed: float=item[1]-.30
		wall_box("frame",item[0],feed,16.45,.155,Vector3(.39,.32,.24))
		wall_box("tray",item[0],feed,16.45,.286,Vector3(.35,.28,.022))
		for h in [6.1,9.6,13.1]:
			wall_box("tray",item[0],feed,h,.146,Vector3(.096,.059,.078+(h-2.5)*.014))
		_plate(item[0],item[1],1.6,1.4,2.0);_plate(item[0],item[1]+1.6,1.25,.56,.86)
		for k in 4:
			var along: float = item[1]-.3+k*.18
			rod("conduit",hall._wall_at(item[0],along,2.5,.14),hall._wall_at(item[0],along,4.55 if k else 16.3,.14 if k else .24),.03)
