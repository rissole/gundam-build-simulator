extends "res://tests/kit/head_hands.gd"

func run() -> void:
	await section(64,65,"head_bridge_p13")
	var limits = preload("res://tests/kit/layout_limits.gd")
	var plan = limits.measure(limits.obstacles(game))
	expect(plan.islands<=62 and plan.gaps.size()<=10,"Bridge with crown inserts, islands %d gaps %d"%[plan.islands,plan.gaps.size()])
	finish("HEAD_BRIDGE_98")
