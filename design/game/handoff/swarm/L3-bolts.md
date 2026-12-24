# L3: how the engine cradle is bolted on

Measured 2026-12-25 on a8d8f3f9, headless, stage `left_leg_dock`, braces on, calf shells off. Answers decision 1 of [the plan](L3-plan.md). Nothing built or played.

**Best: walkways stay LOW, the ring stops on its way down at roll 78, and the player bolts from the right walkway.** Against the plan's pages: four fewer walkway
lever moves, no extra hauls, one extra visit to the ring.

**Moves:** ring to 180 → front stays from the floor → crane the cradle on → **ring, three full hauls (180 to 78)** → right walkway: eight M36, shield, four M12 →
**ring, three hauls (78 to 0)** → chain. Stays left until after the bolts would cost six more hauls.

| Roll, right walkway | Places that see each bolt | Average off straight-on | All eight from one place |
| --- | --- | --- | --- |
| 180 HIGH | 0 to 103 | 66° at best | no, three |
| 150 / 135 HIGH | 0 to 84 / 1 to 128 | 41–60° / 13–37° | no, four / five |
| 120 / 105 HIGH | 33 to 189 / 43 to 186 | 11–27° / 15–23° | yes |
| 150 to 105 LOW | some never seen | | no |
| **78 LOW** | **68 to 276** | **14–26°** | **yes** |

- **Left walkway:** no use at any of these angles; the back of the leg always turns right. **Band, LOW:** 85 to 60, at least 41 places a bolt; at 90 one drops to 12.
- **Shield:** edge-on (83°) at 180. At 78: 425 to 459 places a bolt, 25–32° off on average, all four from one place.
- **Clearance, 180 to 60 and back:** LOW, over 600 mm. HIGH on either side or both also clears: 300–350 mm at least, cradle side column to the right walkway's low rail,
  roll 125 to 105. The rig's own motion check passes for the leg without the cradle in every state.
- **The ring today:** a haul is 34° at most. Three full hauls stopped at 78.1 in its own code; it held, the save was valid and hand work was allowed. Nothing says "stop here":
  its lamp is green only at 0 and 180. Cure: the page shows the leg's ghost at 78 and passes from 85 to 60, a new `roll` command in `indexed_leg_rail.gd`. The ring stays as accepted.
- **120 instead:** the walkway rule and the save rule must change (HIGH only at 180 today), and it takes two lever moves. Rolling with a walkway HIGH also needs the ring's rule changed.
- **Holding the cradle:** at 78 its seat faces 12° below level, so it hangs; at 120 it would slide. Both need a catch that locks on landing; then no bolts go in first.
  In the game that is data: the trip's `secured` milestone names the seat, as the core's and hip yaw's do. The shells' gate must then insist on the bolts (the plan's item 3).
  Modelling adds a visible catch and keeps all eight bolts.
- **Bolts from the outer side:** nothing to bolt to. The shin's side (0.33 m out) ends at its rear face, exactly where the cradle's feet begin, 0.48 to 0.57 m out. It would need new lugs
  on the cradle and on the accepted shin.

**Not proven:** aiming with a wrench, real mouse hauls with the cradle aboard, the catch's shape, carrying the shield up, minutes. The cradle blocked sight but was not solid in the world.
