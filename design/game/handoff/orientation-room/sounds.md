# Orientation room sounds — shortlist for the user

Source: Pixabay (user decision, 2026-12-19). Pixabay's licence allows use in the game
with no attribution, but not redistributing the files on their own. Many
`freesound_community` uploads are Freesound re-uploads; check each clip's page.

How this works: listen, download the MP3s you like into one folder
(e.g. `~/Downloads/orientation-sounds/`), and name each file after its role below
(`room-tone.mp3`, `door-open.mp3`, …). The build agent converts them to short OGG
files, wires them to the two audio buses and records each source page in
`game/workshop/assets/sounds/SOURCES.md`. Automated downloads from Pixabay are
unreliable, so this step is yours.

| Role | Plays when | Candidates (open, listen, pick one) |
| --- | --- | --- |
| `room-tone` (loop) | Always in the annex | [The Ambience Room Tone — SoundsForYou](https://pixabay.com/sound-effects/household-the-ambience-room-tone-139064/), [Ambience RoomTone-19 — StereogenicStudio](https://pixabay.com/sound-effects/film-special-effects-ambience-roomtone-19-404110/), [more room tone](https://pixabay.com/sound-effects/search/roomtone/) |
| `fluorescent` (loop) | Near the flickering strip | [Buzzing Sound — JeremayJimenez](https://pixabay.com/sound-effects/film-special-effects-buzzing-sound-light_bulb-271564/), [fluorescent search](https://pixabay.com/sound-effects/search/fluorescent/) ("Fluorescent Light Hum", "fluorescent lamp flickering") |
| `hangar` (loop) | In the hangar, swells as the door opens | [hangar search](https://pixabay.com/sound-effects/search/hangar/) ("Futuristic Atmo - Hangar Control Room"), [room tone search](https://pixabay.com/sound-effects/search/roomtone/) ("Roomtone Warehouse Fans Vents Large", "Factory") |
| `door-open` | Bulkhead rises, about 4 s | [sci-fi door search](https://pixabay.com/sound-effects/search/sci%20fi%20door/) ("Sci-Fi Heavy Hydraulic Door - Metallic Slide and Pneumatic Seal", "Sci-Fi Door Unlock and Hydraulic Open #1") |
| `door-lock` | Door drops shut behind the player | [mechanical door search](https://pixabay.com/sound-effects/search/mechanical%20door/) ("Heavy Door Space"), [airlock search](https://pixabay.com/sound-effects/search/luftschleuse/) ("Airlock Close Hydraulic") |
| `lever` | Door lever pulled | [lever pull search](https://pixabay.com/sound-effects/search/lever%20pull/) ("Large Lever Pushed & Pulled", "Clank1") |
| `pin` | Lock pin pushed in | [metal clunk search](https://pixabay.com/sound-effects/search/metal%20clunk/) |
| `cog-seat` | Cog seats on the shaft | [metal clunk search](https://pixabay.com/sound-effects/search/metal%20clunk/) |
| `ratchet` | A bolt is fastened | [ratchet search](https://pixabay.com/sound-effects/search/tools%20ratchet/) ("Ratcheted Socket Wrench on a Bolt" — long, will be trimmed) |
| `cell-on` | Power cell fitted / lights | [power up search](https://pixabay.com/sound-effects/search/sci-fi%20power%20up/) |
| `drawer` | Drawer opened | [metal drawer search](https://pixabay.com/sound-effects/search/metal%20drawer/) |
| `book` | A manual picked up | [book search](https://pixabay.com/sound-effects/search/book%20pick%20up/) |

Left out on purpose: footsteps. The game has none anywhere, so stair-only footsteps
would sound odd. Add them game-wide later if wanted. Also left out: the reveal sting
(no staged reveal, user decision).
