extends "res://scripts/beam_sling.gd"
## The two bands stay on the hatch until the bolts hold. The lifting bar
## picks them up from above and the bands run through the loops as it rolls.
const BAND_AT := .43
const HALF_LENGTH := .86
const FACE := -.081
const BACK := .091
const SLOPE := .0706

# Leave room for the long edge under the chain ends when upright.
func _bar_at(frame: Transform3D) -> Vector3:
	if stands._crane().task=="mount_hatch_frame":
		return frame*Vector3(0,.6641,-.0845)+Vector3.UP*2.10
	return frame.origin+Vector3.UP*2.10

func _round(end: Vector3, frame: Transform3D) -> PackedVector3Array:
	if stands._crane().task=="mount_hatch_frame":
		var x := .145*signf(end.x-frame.origin.x)
		var bar := Vector3(x,.6641,-.0845)
		var amount: float = stands.game.equipment.get_equipment("armour_drive")._amount("slack")
		var middle := end.lerp(frame*bar,.5)+Vector3.RIGHT*signf(x)*.20*amount
		var path := PackedVector3Array([end,middle])
		for i in 5:
			var a := TAU*i/4.0
			path.append(frame*(bar+Vector3(0,.016*cos(a),.016*sin(a))))
		path.append(middle)
		path.append(end)
		return path
	# Intersect the vertical through the centre with the upper run of
	# the band in hatch coordinates, including the four-degree rake.
	var up := frame.basis.inverse()*Vector3.UP
	var normal := up.z+SLOPE*up.y
	var edge := HALF_LENGTH/maxf(absf(up.y),.00001)
	var face := (BACK if normal>0 else -FACE)/maxf(absf(normal),.00001)
	var side := signf(end.x-frame.origin.x)
	var contact := frame*(Vector3.RIGHT*side*BAND_AT+up*minf(edge,face))
	return PackedVector3Array([end,contact])
