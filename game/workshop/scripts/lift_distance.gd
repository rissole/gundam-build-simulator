extends "res://scripts/rig_builder.gd"
## Beyond 12 m, keep the openings, palette and silhouette. Flatten the
## diamond wire into two-sided strips. The rack becomes a steel track.
static func attach(mesh: ArrayMesh, part: String, lift: Node3D, guide := -1) -> void:
	if mesh.has_meta("far_profile"):return
	var b = new()
	match part:
		"side","rear":b._gate(part=="side")
		"car":b._car(lift.layout_options)
		"fixed":b._fixed(lift.layout_options)
		"shoe":b._shoe(lift.layout_options.guide_positions[guide])
	var plain: ArrayMesh = b.baked_mesh()
	mesh.set_meta("far_profile",plain)
	mesh.set_meta("detail_range",12.0)

func _wire(xf: Transform3D, half: float, low: float, high: float) -> void:
	var surface := SurfaceTool.new()
	surface.begin(Mesh.PRIMITIVE_TRIANGLES)
	for s in [-1,1]:
		for i in ceili((2*half+high-low)/.103):
			var start := -half+i*.103
			var a := maxf(-half,start-high+low)
			var b := minf(half,start)
			if b-a<=.01:continue
			var p := Vector3(s*a,low+start-a,s*.003)
			var q := Vector3(s*b,low+start-b,s*.003)
			var w := Vector3(.002,s*.002,0)
			for n in [Vector3.BACK,Vector3.FORWARD]:
				_tri(surface,[p-w,p+w,q+w],n)
				_tri(surface,[q+w,q-w,p-w],n)
	surface.index()
	surface.generate_tangents()
	_add("graphite",surface.commit(),xf)

func _gate(side: bool) -> void:
	var r := (.7375 if side else 1.2275)-.046
	var basis := Basis(Vector3.UP,-PI/2 if side else 0)
	_wire(Transform3D(basis,Vector3.ZERO),r-.011,-.397,.506)
	for sign_x in [-1,1]:
		block("stile",basis*Vector3(sign_x*r,.016,0),Vector3(.046,1.016,.046),"moving","toe",basis)
	block("crown",Vector3.UP*.524,Vector3(2*r,.048,.048),"moving","stile",basis)
	block("toe",Vector3.DOWN*.478,Vector3(2*r+.042,.156,.033),"frame","stile",basis)
	block("band",Vector3.DOWN*.410,Vector3(2*r,.035,.042),"moving","toe",basis)
	block("rail",Vector3.UP*.055,Vector3(2*r,.028,.028),"rail","stile",basis)
	for y in [-.285,.36]:
		block("pin",basis*Vector3(-r-.026,y,0),Vector3(.038,.14,.038),"metal","hinge",basis)
		block("hinge",basis*Vector3(-r-.009,y,0),Vector3(.054,.116,.054),"foundation","stile",basis)
	block("latch",basis*Vector3(r-.024,.337,0),Vector3(.102,.106,.059),"foundation","stile",basis)
	block("hook",basis*Vector3(r-.038,.344,0),Vector3(.164,.028,.034),"metal","latch",basis)

func _car(d: Dictionary) -> void:
	block("sill",Vector3.DOWN*.065,Vector3(2.594,.110,2.6),"frame","shoe")
	block("pan",Vector3.DOWN*.012,Vector3(2.528,.024,2.528),"deck","sill")
	_wire(Transform3D(Basis.IDENTITY,Vector3.FORWARD*1.26),1.248,.105,1.032)
	block("toe",Vector3(0,.060,-1.26),Vector3(2.52,.116,.018),"rail","sill")
	block("bar",Vector3(0,1.05,-1.26),Vector3(2.52,.054,.054),"moving","post")
	for s in [-1,1]:
		block("nose",Vector3(s*1.282,-.029,0),Vector3(.036,.058,1.5),"moving","sill")
		for t in [-1,1]:
			var at := Vector3(s*1.26,0,t*1.0195)
			_wire(Transform3D(Basis(Vector3.UP,PI/2),at),.2285,.101,1.03)
			block("toe",at+Vector3.UP*.059,Vector3(.021,.114,.481),"rail","sill")
			block("bar",at+Vector3.UP*1.05,Vector3(.048,.048,.481),"moving","post")
			for z in [.779,1.26]:
				block("post",Vector3(at.x,.53,t*z),Vector3(.048,1.06,.048),"moving","sill")
	var at := AssemblyRuntime.vec(d.panel_position)
	block("post",Vector3(at.x,.416,at.z),Vector3(.084,.832,.064),"frame","sill")
	block("support",Vector3(at.x,.831,at.z),Vector3(.27,.018,.111),"foundation","post")
	for guide in d.guide_positions:
		var x: float = guide[0]
		var z: float = guide[1]
		var dx := -signf(x)
		block("sleeve",Vector3(x+dx*.092,.4,z-.08),Vector3(.03,.8,.182),"frame","shoe")
		block("liner",Vector3(x+dx*.073,.4,z-.109),Vector3(.008,.787,.052),"bronze","sleeve")
		for h in [.042,.748]:
			block("band",Vector3(x+dx*.091,h,z-.08),Vector3(.036,.08,.196),"moving","sleeve")
		block("link",Vector3(x+dx*(absf(x)-1.17)/2,.125,z*.92-.002),Vector3(absf(x)-1.374,.214,.11),"foundation","sill")
		block("web",Vector3(x+dx*.122,.125,z*.96),Vector3(.044,.194,absf(z)*.08+.042),"frame","link")

func _fixed(d: Dictionary) -> void:
	for guide in d.guide_positions:
		var at := Vector3(guide[0],0,guide[1])
		block("mast",at+Vector3(0,10.1,.024),Vector3(.088,20.2,.048),"foundation","sole")
		for s in [-1,1]:
			var end := .046 if s==signf(at.x) else .070
			block("flange",at+Vector3(s*.0415,10.12,(end-.075)/2),Vector3(.014,20.15,end+.075),"frame","mast")
			block("rail",at+Vector3(s*.0415,10.125,-.048),Vector3(.018,20.15,.032),"metal","mast")
		block("rack",at+Vector3(0,10.1,-.038),Vector3(.040,20,.080),"graphite","mast")
		block("teeth",at+Vector3(0,10.1,-.089),Vector3(.038,19.984,.022),"metal","rack")
		block("sole",at+Vector3.UP*.025,Vector3(.14,.05,.55),"foundation","floor")
		block("buffer",at+Vector3(0,.145,-.20),Vector3(.074,.19,.074),"pad","sole")
		if d.name=="right":
			block("tie",at+Vector3(-.1,20.156,.025),Vector3(.10,.086,.107),"foundation","mast")
	for i in d.call_posts.size():
		var post = d.call_posts[i]
		if post==null:continue
		var y: float=d.levels[i]
		var floor_y := 0.0 if i==0 else y
		block("post",Vector3(post[0],(y+.842+floor_y)/2,post[1]),Vector3(.064,y+.842-floor_y,.064),"frame","floor")
		for cap in [floor_y+.035,y+.818]:
			block("cap",Vector3(post[0],cap,post[1]),Vector3(.080,.064,.080),"foundation","post")
	prism("ramp",[Vector2(1.3,.146),Vector2(2.499,0),Vector2(2.364,0),Vector2(1.3,.133)],
		Transform3D.IDENTITY,1.5,"deck","floor")
	for s in [-1,1]:
		gusset("flank",Vector3(1.3,0,s*.715),Vector3.RIGHT,Vector3.UP,1.064,.133,.028,"frame","floor")

func _shoe(guide: Array) -> void:
	var at := Vector3(guide[0],0,guide[1])
	block("blade",at+Vector3(0,.35,-.124),Vector3(.112,.70,.028),"frame","shoe")
	for s in [-1,1]:
		block("shoe",at+Vector3(.062*s,.006,-.098),Vector3(.014,.386,.055),"foundation","motor")
		block("edge",at+Vector3(.061*s,.35,-.109),Vector3(.014,.70,.054),"metal","shoe")
	var hub := at+Vector3.FORWARD*.20
	tube("gear",hub+Vector3.LEFT*.049,hub+Vector3.RIGHT*.049,.097,"moving","shoe")
	tube("shaft",hub+Vector3.LEFT*.067,hub+Vector3.RIGHT*.067,.075,"foundation","gear")
	tube("bolt",hub+Vector3.LEFT*.072,hub+Vector3.RIGHT*.072,.021,"metal","shaft",6)
	block("motor",at+Vector3(0,.13,-.214),Vector3(.094,.134,.098),"graphite","gear")
	for s in [-1,1]:
		for h in [-.139,.14]:
			block("wheel",at+Vector3(s*.063,h,-.05),Vector3(.026,.026,.042),"metal","shoe")
	var x := -1 if at.x<0 else 1
	block("lead",at+Vector3(x*.087,.063,-.05),Vector3(.016,.016,.218),"pad","motor")
	block("plug",at+Vector3(x*.076,.063,.059),Vector3(.041,.03,.020),"graphite","lead")
