extends "res://tests/arm_ring_post_test.gd"

func run() -> void:
	await prepare_ring(74)
	while mast.ring.step<120:
		if not await fit():break
		var m = mast.ring
		if m.step==77:
			expect(m.rows[66].mesh.transform==m.rows[120].mesh.transform,"drift seated")
		if m.step in [81,84,87,90,93,96]:
			var j: int = (m.step-81)/3
			expect(m.rows[68+j].mesh.transform==m.rows[74+j].mesh.transform and m.rows[68+j].mesh.transform==m.rows[67].mesh.transform,"pair in sleeve")
		if m.step==97:expect(m.rows[120].mesh.transform==m.rows[120].stock,"plug home")
		if m.step==109:
			for i in range(80,91):expect(m.rows[i].mesh.transform==m.rows[67].mesh.transform,"rotor down")
	expect(mast.ring.step==120,"drive ready to mesh")
	game.save.delete(game.save.path)
	finish("ARM_RING_DRIVE")
