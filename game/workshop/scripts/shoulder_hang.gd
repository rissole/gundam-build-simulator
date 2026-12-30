extends RefCounted
## Each delivery keeps the same captive hardware and the same 112 instances.
## The restraint catches the fixed eye while the lower fork is still pinned.
const Shape = preload("res://scripts/rig_kit_shape.gd")
const Hold = preload("res://scripts/equipment_button.gd")
const FASTENERS = [0,80,83,77,0,77,83,80]
var m: Node
var mast: Node
var mounts: Array
var sets := []
var stays := []

func setup(motor: Node, places: Array) -> void:
	m = motor
	mast = m.mast
	mounts = places
	for k in 3:
		var set_nodes := []
		for r in m.rows:
			var mesh: MeshInstance3D = r.mesh
			if k>0:
				mesh = r.mesh.duplicate()
				mesh.name = r.ids[k]
				m.add_child(mesh)
				mesh.hide()
			set_nodes.append(mesh)
		sets.append(set_nodes)
		var at: Vector3 = m.vec(mounts[k].at)
		var ray := at-Vector3.UP*at.y
		var axis: Vector3 = m.vec(mounts[k].pins[0])
		var stay := Shape.new()
		var foot := at-ray+ray*(.15/maxf(absf(ray.x),absf(ray.z)))
		var crown := at+Vector3.UP*.084
		stay.rod(foot,crown,.016,"ochre")
		for side in [-1,1]:
			var end: Vector3 = at+axis*side*.05
			stay.rod(crown,end,.012,"ochre")
		stay.rod(at-axis*.062,at+axis*.062,.019,"steel")
		var restraint := stay.commit(mast.cart.bone,"Stay"+str(k))
		restraint.hide()
		stays.append(restraint)

func frame(k: int, swing: float) -> Transform3D:
	var mount: Dictionary = mounts[k]
	var axes: Array = mount.axes
	var basis := Basis(m.vec(axes[0]),m.vec(axes[1]),m.vec(axes[2]))
	var pin: Vector3 = m.vec(mount.pins[1])
	var outward := Basis(pin,-.21*swing)
	return mast.cart.bone.global_transform*Transform3D(outward*basis,m.vec(mount.at))

func pose(k: int, i: int, swing: float) -> Transform3D:
	var mount: Dictionary = mounts[k]
	var t := frame(k,swing)
	if m.rows[i].moving:t = t.translated_local(Vector3.UP*float(mount.out))
	if i in [71,111]:
		var p: Vector3 = m.rows[i].at
		var axis: Vector3 = mast.cart.bone.global_basis*m.vec(mount.pins[int(i==111)])
		var b := Basis(axis,Vector3.UP,axis.cross(Vector3.UP))
		t = Transform3D(b,t*p-b*p)
	return t

func select() -> void:
	for k in 3:
		stays[k].visible = k<m.copy
		for i in m.rows.size():
			var mesh: MeshInstance3D = sets[k][i]
			mesh.visible = k<m.copy or (k==m.copy and m.done())
			if mesh.visible:mesh.transform = pose(k,i,0)
			if k==m.copy:m.rows[i].mesh = mesh

func hardware(step: int) -> Dictionary:
	return mast.build.rows[FASTENERS[step]+m.copy]

func slide(r: Dictionary, amount: float) -> Transform3D:
	return mast.cart.bone.global_transform.translated_local(m.vec(r.way[0])*amount)*r.seat

func refresh() -> void:
	var g = mast.guide
	var k: int = m.copy
	var step: int = m.step
	stays[k].visible = step>0
	for j in [1,2,3]:
		var r := hardware(j)
		r.mesh.visible = step<=j or step>8-j
		r.mesh.global_transform = slide(r,0)
	var targets := []
	for i in m.rows.size():
		var mesh: MeshInstance3D = sets[k][i]
		mesh.visible = true
		mesh.transform = m.frame_at() if step==0 else pose(k,i,float(step<4))
		if step==0 and m.held or step==4:
			targets.append({"node":mesh,"pose":pose(k,i,float(step==0))})
	if step in [0,4]:
		g.active = m.rows[81].mesh
		if not targets.is_empty():g.goal.show_parts(targets,g.cue+str(step))
	else:
		var r := hardware(step)
		g.active = r.mesh
		r.mesh.visible = true
		if step>4:g.goal.show_node(r.mesh,g.cue+str(step),slide(r,0))
	g._colour(g.active)
	if step!=0 or m.held:Hold.set_hold_handler(entry().node,m._hold)
	follow()

func follow() -> void:
	var step: int = m.step
	if step==0:
		if not m.held:return
		var eye: Transform3D = mast.game.camera.global_transform
		var basis: Basis = mast.game.player.global_basis*Basis(Vector3.RIGHT,PI)
		var carried := Transform3D(basis,eye*Vector3(.32,.18,-.84))
		for i in m.rows.size():
			var end := pose(m.copy,i,1)
			m.rows[i].mesh.transform = carried if m.stroke==0 else end.translated(Vector3.UP*.12*(1-m.stroke))
	elif step==4:
		for i in m.rows.size():m.rows[i].mesh.transform = pose(m.copy,i,1-m.stroke)
	else:
		var r := hardware(step)
		r.mesh.global_transform = slide(r,m.stroke if step<4 else 1-m.stroke)

func entry() -> Dictionary:
	var step: int = m.step
	var g = mast.guide
	var take: bool = step==0 and not m.held
	var node: Node3D = g.goal if g.goal.visible else g.active
	var label := "Shoulder motor"
	var p: Vector3
	if take:p = m.frame_at()*m.rows[81].at
	elif step==0:p = frame(m.copy,1).origin
	elif step==4:p = pose(m.copy,111,0)*m.rows[111].at
	else:
		var r := hardware(step)
		p = mast.cart.bone.global_transform*r.at
		label = r.name
	var action: String = ["Hang","Unclip","Unclip","Pull","Swing","Press","Clip","Clip"][step]
	var extra := {"point":p,"verb":"Take" if take else action,"outline":true,
		"allowed":[mast.build.rack,mast.cart.load_body,mast.rig.mobile],"allow_body_hit":true}
	if not take:extra.merge({"input":"spin","drag_target":m})
	return mast.control_entry(node,"motor",label,.12,extra)

func direction() -> Vector2:
	if m.step==0:return Vector2.DOWN
	if m.step==4:return [Vector2.LEFT,Vector2.DOWN,Vector2.RIGHT][m.copy]
	var r := hardware(m.step)
	var travel: Vector3 = mast.cart.bone.global_basis*m.vec(r.way[0])
	if m.step>4:travel = -travel
	var local: Vector3 = mast.game.camera.global_basis.inverse()*travel
	if Vector2(local.x,local.y).length()<travel.length()*.15:return Vector2.DOWN if m.step>4 else Vector2.UP
	return Vector2(local.x,-local.y).normalized()
