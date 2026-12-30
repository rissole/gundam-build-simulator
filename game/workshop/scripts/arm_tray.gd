extends "res://scripts/arm_oil.gd"
const BED = Vector3(19.35,1.62,-1.51)
const CENTRE = Vector3(0,-4,-.303)
const END = 32
var jaws := []
var flags := []
var guides := []
var harness: MeshInstance3D
var manifold: MeshInstance3D
var forks: MeshInstance3D

func book() -> String:return "arm_tray"

func setup(owner_mast: Node) -> void:
	super.setup(owner_mast)
	parts("valve-tray.json")
	run_of(0,"Lower")
	run_of(1,"Wind",4)
	run_of(5,"Slide")
	run_of(6,"Tighten",2)
	action("tray.4",0,"Roll")
	run_of(8,"Tap")
	run_of(9,"Clip")
	run_of(10,"Torque",4)
	run_of(14,"Press",11)
	for i in 3:run_of(25+i,"Lower")
	run_of(28,"Tighten",12)
	arrange([0,3,1,2,4,7,5,6,8,11,9,10])
	run_of(40,"Slide",3)
	action("tray.9",40,"Check")
	for i in 6:run_of(43+i*6,["Thread","Feed","Centre","Wind","Slide","Tighten"][i],6)
	for i in 6:action("tray.16",67+i,"Pulse")
	run_of(79,"Thread",4)
	run_of(83,"Clamp",2)
	run_of(85,"Torque",8)
	action("tray.20",83,"Pull")
	run_of(93,"Tighten",4)
	assert(ops.size()==END)
	for side in [-1,1]:
		var jaw := Shape.new()
		jaw.box(Transform3D.IDENTITY,Vector3(.19,.076,.032),"ochre")
		jaw.box(Transform3D(Basis.IDENTITY,Vector3(0,-.16,.035*side)),Vector3(.105,.26,.038),"slate")
		jaws.append(jaw.commit(self,"Jaw"))
		var flag := Shape.new()
		flag.box(Transform3D.IDENTITY,Vector3(.054,.042,.023),"yellow" if side==1 else "steel")
		flag.rod(Vector3.ZERO,Vector3.DOWN*.164,.006,"slate")
		var sleeve := Shape.new()
		sleeve.rod(Vector3(.173*side,0,0),Vector3(.212*side,0,0),.009,"steel")
		var foot := Vector3(.212*side,0,0)
		if side==1:
			sleeve.rod(foot,foot+Vector3.BACK*.112,.009,"steel")
			foot.z += .112
		sleeve.rod(foot,foot+Vector3.UP*.13,.011,"gunmetal")
		guides.append(sleeve.commit(self,"FlagSleeve"))
		flags.append(flag.commit(self,"OilFlag"))
	var coupler := Shape.new()
	# The two ram blocks have front ports. The twist block feeds through
	# the rear tails. Connect the flags only for the unloaded test.
	coupler.box(Transform3D(Basis.IDENTITY,Vector3(.409,-4,-.30)),Vector3(.09,.32,.054),"slate")
	for i in range(1,6):
		var p: Vector3 = rows[i].at
		p.z = -.206 if i<5 else -.246
		coupler.rod(p,Vector3(p.x,p.y,-.168),.008,"rubber")
		coupler.rod(Vector3(p.x,p.y,-.168),Vector3(.409,p.y,-.168),.007,"rubber")
		coupler.rod(Vector3(.409,p.y,-.168),Vector3(.409,p.y,-.273),.007,"rubber")
	for y in [-3.87,-4.13]:
		for x in [-.028,.028]:
			var a := Vector3(x,y,-.54)
			var b := Vector3(x,y,-.59)
			coupler.rod(a,b,.007,"steel")
			coupler.rod(b,Vector3(.409,y,-.59),.006,"rubber")
		coupler.rod(Vector3(.409,y,-.59),Vector3(.409,y,-.327),.007,"rubber")
	manifold = coupler.commit(self,"TestCoupler")
	var holder := Shape.new()
	for i in range(55,61):
		var p: Vector3 = rows[i].at
		for side in [-1,1]:
			var tip := p+Vector3(signf(p.x)*.034,.006*side,0)
			holder.rod(tip,p+Vector3(0,.006*side,0),.002,"ochre")
			holder.rod(tip,tip+Vector3.BACK*.12,.002,"steel")
	forks = holder.commit(self,"SpringForks")
	var rig := Shape.new()
	for i in range(79,83):
		# A spreader keeps each leg vertical past the winding collars.
		var eye: Vector3 = rows[i].at+Vector3.FORWARD*.042
		var corner := Vector3(eye.x,eye.y,-.59)
		var hub := CENTRE+Vector3.FORWARD*.287
		rig.rod(eye,corner,.009,"rubber")
		rig.rod(corner,hub,.012,"steel")
		rig.rod(corner,CENTRE+Vector3.FORWARD*.49,.009,"rubber")
	harness = rig.commit(self,"EyeSlings")

func bench() -> Transform3D:
	var b := dock.basis*Basis(Vector3.UP,(1-progress(places.Roll))*PI)
	return Transform3D(b,BED-b*CENTRE)

func seated(r: Dictionary) -> Transform3D:
	if step>places.Pull or r.index>=93:return dock
	return bench()

func landing(r: Dictionary) -> Transform3D:
	if verb()=="Pull":return dock
	if verb()=="Roll":return Transform3D(dock.basis,BED-dock.basis*CENTRE)
	return seated(r)

func label() -> String:
	if verb()=="Pull":return "Tray grab bar"
	return super.label()

func jack_pose() -> void:
	super.jack_pose()
	manifold.visible = verb()=="Pulse"
	manifold.global_transform = bench()
	forks.visible = step>=rows[49].order and step<=rows[61].order
	forks.global_transform = bench().translated(Vector3.DOWN*.12*progress(rows[61].order))
	for i in 2:
		jaws[i].position = BED+Vector3(0,0,-.004+(2*i-1)*(.222+.095*(1-progress(0)+smoothstep(0,.06,progress(places.Pull)))))
		flags[i].visible = verb()=="Pulse"
		guides[i].visible = flags[i].visible
		if verb()=="Pulse":
			var coil: int = current().index-67
			var axis: Vector3 = bench()*rows[40+floori(coil*.5)].at
			guides[i].position = axis
			flags[i].position = axis+Vector3((2*i-1)*.212,.222,.112*i)
	harness.visible = (held and verb()=="Pull") or step==places.Pull+1
	if harness.visible:
		harness.global_transform = dock
		jog(dock*(CENTRE+Vector3.FORWARD*.49))

func follow() -> void:
	super.follow()
	if not held:return
	match verb():
		"Roll","Pull":
			var t := bench()
			if verb()=="Pull":
				var a := t*CENTRE
				var b := dock*CENTRE
				var p := a.lerp(Vector3(a.x,2.12,a.z),smoothstep(.06,.24,stroke))
				p = p.lerp(Vector3(b.x,2.12,b.z),smoothstep(.24,.75,stroke)).lerp(b,smoothstep(.75,1,stroke))
				t.origin = p-t.basis*CENTRE
				harness.global_transform = t
				jog(t*(CENTRE+Vector3.FORWARD*.49))
			for r in rows:
				if r.order<step:r.mesh.global_transform = t
		"Check":
			for i in range(40,43):rows[i].mesh.global_transform = bench().translated_local(Vector3.RIGHT*.011*sin(TAU*stroke))
		"Pulse":
			var coil: int = current().index-67
			var push := (1-2*(coil%2))*smoothstep(.04,.23,stroke)
			rows[40+floori(coil*.5)].mesh.global_transform = bench().translated_local(Vector3.RIGHT*.011*push)
			for i in 2:
				flags[i].position.y = guides[i].position.y+.222+(2*i-1)*push*.055

func direction() -> Vector2:
	if verb()=="Check":return Vector2.LEFT if .25<=stroke and stroke<.75 else Vector2.RIGHT
	return super.direction()

func stop() -> float:
	if verb()=="Pulse":return .5
	if verb()=="Check" and stroke<.75:return .25 if stroke<.25 else .75
	return super.stop()

# Release the switch at the detent. The springs centre the spool before
# another winding can be energised. An incomplete pulse retries on the same coil.
func _hold(down: bool, delta: float) -> void:
	var release := dragging and not down and verb()=="Pulse"
	super(down,delta)
	if release:
		if stroke==.5:
			step += 1
			held = false
		stroke = 0
		refresh()

func capture() -> Dictionary:
	var data := super.capture()
	if verb()=="Pulse":data.stroke = 0.0
	return data

func restore(data: Dictionary) -> void:
	var saved := data.duplicate()
	if ops.size()>saved.step and ops[int(saved.step)].verb=="Pulse":saved.stroke = 0.0
	super.restore(saved)

func refresh() -> void:
	super.refresh()
	if verb()=="Pulse" and held:guide._colour(current().mesh)
	if verb()=="Pull" and not held:guide._colour(rows[84].mesh)

func controls() -> Array[Dictionary]:
	var result := super.controls()
	if verb()=="Pull" and not held:
		var other := entry()
		other.node = rows[84].mesh
		other.point = other.node.global_transform*rows[84].at
		other.control_id = "fit:bar"
		result.append(other)
	return result

func point(marker: Node) -> void:
	if verb()=="Pull" and held and not dragging and stroke==0 and mast.game.target.get("action")!="fit":
		var feet: Vector3 = mast.game.player.global_position
		if feet.x<21.94:
			marker.mark(Vector3(19.6 if feet.z<-.85 and feet.x<20 else 22.12,1,-.48))
			return
	super.point(marker)
