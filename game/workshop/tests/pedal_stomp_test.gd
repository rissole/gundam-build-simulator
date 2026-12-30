extends "res://tests/kit/pedal_input.gd"

func run() -> void:
	await begin()
	await supplied_to(9)
	if await pages(10,10):
		await frames(20)
		expect(tray.down == [1.0,1.0],"both pedals fall onto the buffers")
		if await pages(11,11):
			await frames(30)
			expect(tray.down == [0.0,0.0],"both pedals spring up")
			expect(await pages(12,12),"stomp both pedals")
			expect(tray.down[0] > .5,"right pedal rises slowly")
			await frames(64)
			expect(tray.down == [0.0,0.0],"both pedals return")
	finish("PEDAL_STOMP")
