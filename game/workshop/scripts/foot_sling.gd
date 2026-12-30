extends "res://scripts/beam_sling.gd"
## The neck's foot in its two straps, one a side: through the pin holes of both lugs there and up outside the plate's end to the
## lifting bar. Nothing lies under the foot whichever way up it hangs, so it goes down flat onto the beam and the straps come out
## after it. The bar lies along the foot, wherever the crane turns it. chest_trestles.gd is the crane's rig adapter for the trip.
## A lug's hole on the outside, from the foot's middle (design/torso/chest/parts/neck.py PY, PZ), and how far out the strap runs.
const HOLES := [.105,-.115]
const HOLE := .0325
const LUG := [.405,.460]
const OUT := .489

func _heading(frame: Transform3D) -> Basis:
	var along := (frame.basis.x*Vector3(1,0,1)).normalized()
	return Basis(along,Vector3.UP,along.cross(Vector3.UP)) if along.length() > .5 else Basis.IDENTITY

func strands() -> int:return 4
func _end_of(top: Transform3D, strand: int) -> Vector3:return _strap_end(top,-1 if strand < 2 else 1)
func across(top: Transform3D) -> Vector3:return top.basis.z

## Which end of the bar is which end of the foot: the crane never turns it end for end.
func ways(top: Transform3D, frame: Transform3D) -> Array[PackedVector3Array]:
	var result: Array[PackedVector3Array] = []
	for strand in strands():
		var side := -1.0 if strand < 2 else 1.0;var z: float = HOLES[strand%2]
		result.append(PackedVector3Array([_end_of(top,strand),frame*Vector3(side*OUT,HOLE,z),frame*Vector3(side*LUG[1],HOLE,z),frame*Vector3(side*LUG[0],HOLE,z)]))
	return result
