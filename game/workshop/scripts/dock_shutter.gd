extends RefCounted
## The cam in dock.py, in the contact block's frame. The sleeve stays
## still while three followers turn with the plate. The last 20 mm press
## the four copper contacts into the block.
static func pose(game: Node, sid: String, t: float) -> Transform3D:
	var rest: Transform3D=game.runtime.local_slot_pose("dock_nose",sid,false)
	var travel:=.065*t
	if sid.begins_with("CH-177") or sid.begins_with("R-12"):
		rest.origin.z-=maxf(0,travel-.045)
	elif sid.begins_with("CH-178"):
		var push:=maxf(0,travel-.045)
		rest.origin.z-=push*.5
		rest.basis=rest.basis.scaled(Vector3(1,1,1-push/.041))
	elif sid.begins_with("CH-175"):
		rest.origin.z-=travel*.5
		rest.basis=rest.basis.scaled(Vector3(1,1,1-travel/.079))
	else:
		var turn:=Basis(Vector3.BACK,deg_to_rad(22.5)*minf(1,t/.55))
		rest.origin=turn*rest.origin+Vector3.FORWARD*travel
		rest.basis=turn*rest.basis
	return rest

static func press(game: Node,t: float) -> void:
	var socket: Node3D=game.runtime.node("dock_nose")
	for piece in socket.get_children():
		var sid: String=piece.get_meta("slot_id","")
		if piece is MeshInstance3D and sid.get_slice("__",0) in ["CH-174","CH-175","CH-177","D-08020","CH-178","R-12"]:
			piece.transform=pose(game,sid,t)
	socket.set_meta("visual_revision",int(socket.get_meta("visual_revision",0))+1)
