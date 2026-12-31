extends "res://scripts/beam_sling.gd"
## Both legs follow the outside of the tied plates as the bar rolls them.
func _round(end: Vector3, frame: Transform3D) -> PackedVector3Array:
	var corners := []
	for y in [-.86,.86]:
		for z in [-.14,.10]:
			corners.append(frame*Vector3(0,y,z-.0706*y))
	return Straps.round_section(end,corners,func(at):return Vector2(at.z,at.y),func(at):return Vector3(end.x,at.y,at.x))
