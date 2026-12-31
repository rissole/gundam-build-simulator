extends RefCounted
## Convex chamfers and real shallow pockets INSIDE an existing box envelope.
## Surfaces are clockwise with explicit outward normals and metric face UVs.
## No CSG nodes, collision generation or runtime mesh updates.

static func box(size: Vector3, bevel: float, recesses: Dictionary = {}) -> ArrayMesh:
	var surface = SurfaceTool.new();surface.begin(Mesh.PRIMITIVE_TRIANGLES)
	var h = size/2
	var b = minf(bevel,minf(h.x,minf(h.y,h.z))*.25)
	for axis in 3:
		var u = (axis+1)%3;var v = (axis+2)%3
		for sign_value in [-1.0,1.0]:
			var normal = Vector3.ZERO;normal[axis] = sign_value
			var key = str(axis)+("-" if sign_value<0 else "+")
			var pockets: Array = recesses.get(key,[])
			_face(surface,h,b,axis,u,v,normal,pockets)
	# Twelve edge strips connect the six inset face rectangles.
	for axis in 3:
		var u = (axis+1)%3;var v = (axis+2)%3
		for su in [-1.0,1.0]:
			for sv in [-1.0,1.0]:
				var corners: Array[Vector3] = []
				for end in [-1.0,1.0]:
					for outer_u in [true,false]:
						var p = Vector3.ZERO;p[axis] = end*(h[axis]-b)
						p[u] = su*(h[u] if outer_u else h[u]-b)
						p[v] = sv*(h[v]-b if outer_u else h[v])
						corners.append(p)
				var normal = Vector3.ZERO;normal[u]=su;normal[v]=sv
				_polygon(surface,[corners[0],corners[1],corners[3],corners[2]],normal.normalized(),h,Color(1,1,1,1))
	# Eight three-way corner facets close the box without overlapping faces.
	for sx in [-1.0,1.0]:
		for sy in [-1.0,1.0]:
			for sz in [-1.0,1.0]:
				var signs = Vector3(sx,sy,sz)
				var points: Array[Vector3] = []
				for axis in 3:
					var p = (h-Vector3.ONE*b)*signs;p[axis]=h[axis]*signs[axis];points.append(p)
				_polygon(surface,points,signs.normalized(),h,Color(1,1,1,1))
	surface.index();surface.generate_tangents()
	return surface.commit()

static func _face(surface: SurfaceTool, h: Vector3, bevel: float, axis: int, u: int, v: int, normal: Vector3, pockets: Array) -> void:
	var xs: Array[float] = [-h[u]+bevel,h[u]-bevel]
	var ys: Array[float] = [-h[v]+bevel,h[v]-bevel]
	for pocket in pockets:
		var rect: Rect2 = pocket.rect
		xs.append(rect.position.x);xs.append(rect.end.x)
		ys.append(rect.position.y);ys.append(rect.end.y)
	xs.sort();ys.sort()
	for ix in range(xs.size()-1):
		for iy in range(ys.size()-1):
			if xs[ix+1]-xs[ix]<.000001 or ys[iy+1]-ys[iy]<.000001:continue
			var middle = Vector2((xs[ix]+xs[ix+1])/2,(ys[iy]+ys[iy+1])/2)
			var depth = 0.0
			for pocket in pockets:
				if pocket.rect.has_point(middle):depth = pocket.depth
			var points: Array[Vector3] = []
			for uv in [Vector2(xs[ix],ys[iy]),Vector2(xs[ix+1],ys[iy]),Vector2(xs[ix+1],ys[iy+1]),Vector2(xs[ix],ys[iy+1])]:
				points.append(_point(axis,u,v,normal[axis]*(h[axis]-depth),uv))
			_polygon(surface,points,normal,h,Color(.50,.50,.50,0) if depth>0 else Color(1,1,1,0))
	for pocket in pockets:
		var rect: Rect2 = pocket.rect
		var ring = [rect.position,Vector2(rect.end.x,rect.position.y),rect.end,Vector2(rect.position.x,rect.end.y)]
		for i in 4:
			var a: Vector2=ring[i];var c: Vector2=ring[(i+1)%4]
			var inward = (rect.get_center()-(a+c)/2).normalized()
			var n = Vector3.ZERO;n[u]=inward.x;n[v]=inward.y
			_polygon(surface,[_point(axis,u,v,normal[axis]*h[axis],a),_point(axis,u,v,normal[axis]*h[axis],c),_point(axis,u,v,normal[axis]*(h[axis]-pocket.depth),c),_point(axis,u,v,normal[axis]*(h[axis]-pocket.depth),a)],n,h,Color(.65,.65,.65,0))

static func _point(axis: int, u: int, v: int, plane: float, uv: Vector2) -> Vector3:
	var p = Vector3.ZERO;p[axis]=plane;p[u]=uv.x;p[v]=uv.y;return p

static func _polygon(surface: SurfaceTool, points: Array, normal: Vector3, half: Vector3, tint: Color) -> void:
	# Godot's front winding is clockwise, opposite the outward cross product.
	if (points[1]-points[0]).cross(points[2]-points[0]).dot(normal)>0:points.reverse()
	var axis = normal.abs().max_axis_index()
	var u = (axis+1)%3;var v = (axis+2)%3
	for i in range(1,points.size()-1):
		for p: Vector3 in [points[0],points[i],points[i+1]]:
			surface.set_normal(normal);surface.set_color(tint)
			surface.set_uv(Vector2(p[u],p[v]));surface.set_uv2(Vector2(half[u],half[v]))
			surface.add_vertex(p)

const AXES := [Vector3.RIGHT,Vector3.UP,Vector3.BACK]

const NOSE_FRACTION := .40
const LOWER_FLANGE := .022

static func web_depth(size: Vector3) -> float:
	return minf(.032,minf(size.x,size.z)*.25)*.45

## A folded perimeter section. The rim, recessed web and lower return are
## mitred at the corners. All folds go IN from the slab, including on fingers.
static func deck(size: Vector3, drive := "") -> ArrayMesh:
	var surface := SurfaceTool.new()
	surface.begin(Mesh.PRIMITIVE_TRIANGLES)
	var h := size/2
	var lip := minf(.032,minf(h.x,h.z)*.5)
	var nose := size.y*NOSE_FRACTION
	var web := web_depth(size)
	var top := Color.WHITE
	var yellow := Color(1,1,1,.25)
	var slate := Color(1,1,1,.5)
	var shade := Color(.48,.48,.48,.5)
	var profile := [
		[0.0,h.y,top],[0.0,h.y-nose,yellow],[web,h.y-nose,shade],
		[web,-h.y+LOWER_FLANGE,slate],[0.0,-h.y+LOWER_FLANGE,slate],[0.0,-h.y,slate],
		[lip,-h.y,slate],[lip,-h.y+.036,shade]]
	var prev := []
	for row in profile:
		var ring := []
		for corner in [Vector2(-1,-1),Vector2(1,-1),Vector2(1,1),Vector2(-1,1)]:
			ring.append(Vector3((h.x-row[0])*corner.x,row[1],(h.z-row[0])*corner.y))
		if prev.is_empty():
			_polygon(surface,ring,Vector3.UP,h,top)
		else:
			for i in 4:
				var j := (i+1)%4
				var normal: Vector3 = (prev[j]-prev[i]).cross(ring[i]-prev[i])
				_polygon(surface,[prev[i],prev[j],ring[j],ring[i]],normal.normalized(),h,row[2])
		prev = ring
	_polygon(surface,prev,Vector3.DOWN,h,Color(.65,.65,.65,1))
	# The strip housings sit against these lower flanges and transverse ribs.
	var along := 0 if h.x>=h.z else 2
	var across := 2-along
	var bays := ceili(size[along]/1.25)
	for k in range(1,bays):
		var at := Vector3(0,-h.y+.018,0)
		at[along] = size[along]*k/bays-h[along]
		var half := Vector3(.026,.018,.026)
		half[across] = h[across]-lip
		_shell(surface,at,half,slate,[Vector3.DOWN,AXES[along],-AXES[along]])
	if not drive.is_empty():
		_drive(surface,h,web,drive)
	return _finish(surface)

## Slide tracks and folding bridge bearing covers live entirely in
## the rolled web recess, including when a finger parks inside its leaf.
static func _drive(surface: SurfaceTool,h: Vector3,web: float,kind: String) -> void:
	var dark := Color(.38,.38,.38,.5)
	var steel := Color(1.7,1.7,1.7,.5)
	for side in [-1,1]:
		var axis: Vector3 = Vector3.BACK*side
		var center := axis*(h.z-web)+Vector3.DOWN*.028
		if kind=="slide":
			var faces := [axis,Vector3.UP,Vector3.DOWN,Vector3.LEFT,Vector3.RIGHT]
			_shell(surface,center+axis*.003,Vector3(h.x-.046,.036,.003),dark,faces)
			_shell(surface,center+axis*.008,Vector3(h.x-.07,.012,.002),steel,faces)
			for s in [-1,1]:
				_shell(surface,center+Vector3.RIGHT*s*(h.x-.129)+axis*.011,Vector3(.049,.029,.002),Color(1,1,1,.25),faces)
		else:
			for s in [-1,1]:
				var hub: Vector3 = center+Vector3.RIGHT*s*(h.x-.064)
				var cap := []
				for i in 10:
					var a := Vector3(cos(i*TAU/10),sin(i*TAU/10),0)*.043
					var b := Vector3(cos((i+1)*TAU/10),sin((i+1)*TAU/10),0)*.043
					_polygon(surface,[hub+a,hub+b,hub+b+axis*.008,hub+a+axis*.008],(a+b).normalized(),h,dark)
					_polygon(surface,[hub+a+axis*.008,hub+b+axis*.008,hub+b*.55+axis*.013,hub+a*.55+axis*.013],axis,h,steel)
					cap.append(hub+a*.55+axis*.013)
				_polygon(surface,cap,axis,h,dark)

## Only the exposed faces of a folded channel or collar.
static func _shell(surface: SurfaceTool, at: Vector3, half: Vector3, color: Color, faces: Array) -> void:
	for n: Vector3 in faces:
		var u: Vector3 = AXES[(n.abs().max_axis_index()+1)%3]
		var v := n.cross(u)
		var points := []
		for d in [u+v,u-v,-u-v,-u+v]:points.append(at+(n+d)*half)
		_polygon(surface,points,n,half,color)

static func _finish(surface: SurfaceTool) -> ArrayMesh:
	surface.index()
	surface.generate_tangents()
	return surface.commit()

## Smooth drawn tube. Caps are fans from a rim vertex. Uprights terminate
## inside their sockets and the hand tube, so need no hidden end faces.
static func _tube(surface: SurfaceTool, axis: int, at: Vector3, length: float, radius: float, sides: int, caps := true) -> void:
	var along: Vector3 = AXES[axis]
	var u: Vector3 = AXES[(axis+1)%3]
	var v := along.cross(u)
	var end := along*length*.5
	var ring := []
	for i in sides:
		var angle := TAU*i/sides
		ring.append(u*cos(angle)+v*sin(angle))
	for i in sides:
		var j := (i+1)%sides
		var lo := Vector2(TAU*radius*i/sides,0)
		var hi := Vector2(TAU*radius*(i+1)/sides,length)
		for p in [0,2,1,0,3,2]:
			var n: Vector3 = ring[i if p==0 or p==3 else j]
			surface.set_color(Color(1,1,1,0))
			surface.set_normal(n)
			surface.set_uv(Vector2(lo.x if p==0 or p==3 else hi.x,lo.y if p<2 else hi.y))
			surface.set_uv2(Vector2(PI*radius,length*.5))
			surface.add_vertex(at+n*radius+(-end if p<2 else end))
	if caps:
		for side in [-1,1]:
			var cap := []
			for n in ring:cap.append(at+end*side+n*radius)
			_polygon(surface,cap,along*side,Vector3.ONE*radius,Color(.84,.84,.84,0))

static func _post(surface: SurfaceTool, base: Vector3, half: Vector3, radius: float) -> void:
	# The deck closes the socket from below.
	var socket := Vector3(half.x,.066,half.z)
	_shell(surface,base+Vector3.UP*socket.y,socket,Color(.19,.24,.32,0),
		[Vector3.LEFT,Vector3.RIGHT,Vector3.UP,Vector3.FORWARD,Vector3.BACK])
	var height := half.y*2-socket.y*2
	_tube(surface,1,base+Vector3.UP*(half.y+socket.y),height,minf(radius,minf(half.x,half.z)),6,false)

static func upright(size: Vector3, radius: float) -> ArrayMesh:
	var surface := SurfaceTool.new()
	surface.begin(Mesh.PRIMITIVE_TRIANGLES)
	_post(surface,Vector3.DOWN*size.y*.5,size*.5,radius)
	return _finish(surface)

## Only the lower members can start inboard of the original hand tube.
## 'floor' is local to that visual, including when a rear guard telescopes.
static func guard(size: Vector3, floor_y: float, stations: Array, tube: float, middle: float, toe: float, setback: float) -> ArrayMesh:
	var surface := SurfaceTool.new()
	surface.begin(Mesh.PRIMITIVE_TRIANGLES)
	var axis := 0 if size.x>size.z else 2
	var cross_axis := 2-axis
	var width := size[cross_axis]
	var length := size[axis]
	var top := size.y/2-width/2
	_tube(surface,axis,Vector3.UP*top,length,width/2,8)
	var centre: Vector3 = AXES[axis]*(setback/2)
	var lower := length-setback
	_tube(surface,axis,centre+Vector3.UP*(floor_y+middle),lower,tube,6)
	var half := Vector3(.009,toe/2,.009)
	half[axis] = lower/2-.006
	_shell(surface,centre+Vector3.UP*(floor_y+toe/2+.002),half,Color(.88,.83,.66,0),
		[Vector3.LEFT,Vector3.RIGHT,Vector3.UP,Vector3.DOWN,Vector3.FORWARD,Vector3.BACK])
	for s in stations:
		var base: Vector3 = Vector3.UP*floor_y+AXES[axis]*s
		_post(surface,base,Vector3(width/2,(top-floor_y)/2,width/2),tube)
	return _finish(surface)

## A rolled section only needs the four long chamfers. Its cut ends
## remain flat where they seat against the neighbouring beam.
static func section(size: Vector3, bevel: float) -> ArrayMesh:
	var surface := SurfaceTool.new()
	surface.begin(Mesh.PRIMITIVE_TRIANGLES)
	var h := size/2
	var axis := size.max_axis_index()
	var u := (axis+1)%3
	var v := (axis+2)%3
	var b := minf(bevel,minf(h[u],h[v])*.25)
	var end: Vector3 = AXES[axis]*h[axis]
	var ring := []
	for corner in [Vector2(1,1),Vector2(-1,1),Vector2(-1,-1),Vector2(1,-1)]:
		var a := Vector3.ZERO
		a[u] = corner.x*h[u]
		a[v] = corner.y*h[v]
		for i in [v,u] if corner.x==corner.y else [u,v]:
			var p := a
			p[i] -= signf(p[i])*b
			ring.append(p)
	for k in ring.size():
		var a: Vector3 = ring[k]
		var c: Vector3 = ring[(k+1)%ring.size()]
		var normal := (c-a).cross(end).normalized()
		_polygon(surface,[a-end,c-end,c+end,a+end],normal,h,Color(1,1,1,1 if k%2==0 else 0))
	for side in [-1,1]:
		var face := []
		for p in ring:face.append(p+end*side)
		_polygon(surface,face,AXES[axis]*side,h,Color(1,1,1,0))
	return _finish(surface)
