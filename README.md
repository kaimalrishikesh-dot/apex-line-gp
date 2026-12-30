# Apex Line GP

A free 3D open-wheel racing game that runs in your browser. No install, no account.

**Play online:** https://kaimalrishikesh-dot.github.io/apex-line-gp/

**Download (plays offline):** [apex-line-gp.html](https://github.com/kaimalrishikesh-dot/apex-line-gp/raw/main/download/apex-line-gp.html). Save the file, then open it in any modern browser. It works without internet.

**Install as an app:** open the online version in Chrome or Edge and click **Install as app** in the menu. On iPhone or iPad, tap Share, then Add to Home Screen.

## What's in it

- Three invented circuits with hills, crests and banking: Valle Verde, Porto Azzurro and Montclair Ring
- Clear, golden hour, overcast and rain weather
- Tyre, aero, weight-transfer and slipstream physics, with tyre temperature and wear
- Garage setup: tyre compound, wing level, brake bias, steering response and driving assists
- Race control: yellow, double yellow, blue, red, black-and-white and chequered flags, Safety Car, Virtual Safety Car, DRS rules and time penalties
- Nine camera views, including cockpit, helicopter, trackside and a cinematic mode
- Optional stereoscopic 3D (red-cyan glasses or side by side)
- Keyboard, gamepad and touch controls

## Controls

| Key | Action |
| --- | --- |
| ↑ / W | Throttle |
| ↓ / S / Space | Brake, reverse when stopped |
| ← → / A D | Steer |
| C | Change camera |
| F | Open DRS in a DRS zone |
| L | Racing line |
| V | 3D view |
| [ / ] | Brake bias |
| Z / X | Shift down / up (auto gears off) |
| P | Pause |
| R | Restart |

## Notes

Everything is one self-contained HTML file. It loads three.js (r128) and its example add-ons from public CDNs, and fonts from Google Fonts, so it needs an internet connection.

## Leaderboards and accounts

The **Leaderboards** tab shows your own best laps on every circuit (dry and wet) and your career stats, kept on your device. Players can create an account (username and password) to save their progress across devices and put their best laps on the world leaderboard. Accounts and the world board use a free [Supabase](https://supabase.com) database; `supabase/setup.sql` creates everything it needs, and the game talks to it only through those functions.

## Car classes

Pick a class on the **Car** tab; the whole grid races in it, and each class has its own leaderboards.

| Class | Power | Weight | Top speed | Character |
|---|---|---|---|---|
| Single-seater | 1020 hp | 798 kg | 349 km/h | Open wheels, huge downforce, DRS |
| Le Mans prototype | 700 hp | 1040 kg | 331 km/h | Closed cockpit, 7 gears, hybrid V8 sound |
| GT | 550 hp | 1300 kg | 288 km/h | Road-car shape, 6 gears, little downforce, V8 rumble; best with the driver aids on |
| Touring car | 350 hp | 1265 kg | 250 km/h | Tall saloon, turbo four-cylinder, front-heavy |
| Stock car | 670 hp | 1550 kg | 290 km/h | Big, heavy V8 saloon, 5 gears |
| Classic single-seater | 410 hp | 500 kg | 270 km/h | 1960s cigar shape: no wings, skinny tyres, V8 |

**Live commentary and race-engineer radio** (Race control tab): two TV commentators call your race and your engineer talks you through it. Nothing is pre-scripted: every line is put together the moment something happens, from the live race (who passed whom and at which corner, closing speeds, real gaps and whether they're growing or shrinking, lap times, penalties and what they mean for the result, Safety Cars, spins, tyre temperatures and wear, damage). In time trial the engineer reports each lap against your best. It's spoken by your device's own installed voices (online voices are never used), so it works offline and uses no data. Each can be set to voice and captions, captions only, or off.

**Suspension** (Car tab → Suspension): each corner of every car has its own spring and damper, and each wheel follows the road on its own: fine ripples in the asphalt, ridged kerbs and rough grass. The body dives under braking, squats under power, rolls in corners, sinks with downforce and settles with a little bounce, and every class rides differently, from the stiff single-seater to the softly sprung classic. Grip follows the load on each tyre, so kerbs and bumps really cost grip. *Soft* rides the kerbs; *Stiff* is sharper on smooth track.

**Cars modelled in Blender**: the Le Mans prototype, GT, touring car, stock car and classic single-seater bodies were modelled in Blender. Each is lofted, subdivided, has its wheel arches cut and its glass and lights inset, and is exported at two levels of detail (see `blender/`). The game unpacks them once at start, and every car gets its own livery, number decals that follow the curve of the body, brake lights and the game's own wheels and suspension. Cars far from the camera use the lighter version.

**Single-seater cockpit view**: the camera sits at the driver's eyes. The halo frames the top of the view, and the steering wheel faces the driver with a live display (rev lights, gear, speed, position, lap, DRS and tyre life), buttons, rotaries and shift paddles. Gloved hands turn the wheel, and the head pitches, rolls and heaves with the chassis on its springs. The HUD speed panel steps aside in this view, because the wheel shows the same information.

**Motion blur** (Display tab → Motion blur, on High and Ultra): each pixel is smeared along the path it moved across the screen since the last frame, worked out from its depth and the camera's movement. Cars near the camera are tracked by their own movement, so your car stays sharp while the road, kerbs and scenery streak past. The blur stands for a fixed shutter time, so it looks the same at any frame rate, and it switches off for a frame on camera cuts. Choose *Light*, *Strong* or *Off*.

**Planar reflections** (Display tab → Reflections, on High and Ultra): a mirrored camera under the road draws the scene into a smaller image each frame, which the track and run-off blend in by viewing angle: a faint sheen in the dry and a rippled mirror in the wet, showing the cars, kerbs, grandstands and floodlights. The mirror sits at the road height under your car and fades with distance and where the road rises or falls away.

**Volumetric fog**: every surface works out how much fog lies between it and the camera, by height as well as distance, so mist pools in the dips and hugs the ground, thinning as it rises and drifting slowly in patches. Looking toward a low sun the fog glows warm, and light shafts stream through gaps in the trees and buildings. At night the floodlights glow in the air. The new *Mist* weather (Race tab → Weather) makes the fog the star; the other weathers get a lighter touch, and in *Day to night* an evening mist rolls in as the sun sets.

**Dynamic lighting** (Race tab → Weather): *Night* is a floodlit night race, and *Day to night* starts in afternoon sun that sets as you race (in a time trial it cycles day to night and back every eight minutes). The sun moves across the sky, so shadows lengthen and swing round; the sky, fog, exposure and the reflections on the cars follow the light; floodlight towers switch on at dusk and throw pools of light on the track; stars come out; and your car's brake and rain lights glow on the track behind you, with headlights on closed cars.

**Time trial** (Race tab → Session): just you and the clock. You start with a flying lap, already up to speed on the main straight, then lap as long as you like. A live delta shows whether you're up (green) or down (red) on your best lap, and every clean lap goes to your leaderboards. Leaving the track deletes the lap rather than adding a penalty, and after a big crash you're put back on track.

In a Grand Prix, time penalties decide the final result: cars still on track when you finish are placed by when they'll cross the line, and the results table keeps updating until everyone is in. Your wins and podiums are counted from that final order.

Open the **3D garage** from the Car tab to walk round every car: drag to turn it, scroll or pinch to zoom, try liveries, then pick one to race.

The class and livery cards in the Car tab are real 3D renders of the game's own car models, shot in a small studio renderer. The menu leans gently toward your pointer, the cards tilt as you hover over them, and on big screens the race HUD is angled like cockpit screens. All of this switches off if your device asks for reduced motion. The circuit itself has real depth too: pit garages with lit bays and glass offices that follow the bend, short 3D grass on the verges that sways in the wind and fades out with distance (High and Ultra graphics), soft contact shadows under every car, shaded ground along the foot of the walls, and a lower sun on clear days for longer, crisper shadows. For true stereo 3D, try the anaglyph or side-by-side modes on the Display tab.

In online races everyone uses the host's class.

## AI test driver

An AI that drives the player's own car (the same physics, no shortcuts) learned Valle Verde by trial and error: it tests a change to its braking or cornering in one part of the lap, keeps the change only if the whole lap gets quicker without breaking track limits, and repeats, about 40,000 test laps in all. Its record, 0:53.058 (soft tyres, high-downforce wing), is on the Valle Verde leaderboard. **Watch it drive** shows it lapping live; **Race its ghost** puts a see-through car on track that replays its record lap, with a live gap to it.

## Your own music

Open the **Music** tab and press **Open Spotify**. On a phone (or in the Android app) this opens the Spotify app; on a computer it opens Spotify in a new tab, or the desktop app. Start your music, come back, and race: it keeps playing. The **Game sound** slider turns the engine down so you can hear it. You can also paste a Spotify link to show Spotify's player inside the game.

## Race with friends

Open the **Online** tab, choose **Create a room**, and share the 5-letter code or the invite link. Friends open the game (the website or the Android app), type the code and join. Up to 6 players, plus AI cars to fill the grid. The host picks the circuit, weather and race settings and starts the race; each player drives their own car, and the host's game runs the AI cars and shares them with everyone.

Players connect directly to each other through [PeerJS](https://peerjs.com/) (WebRTC), so no game server is needed. Some strict networks (certain mobile carriers, school or office Wi-Fi) block direct connections; if joining fails, try a different network.

On phones and tablets, slide your thumb on the steering pad (left) and use the GAS and BRAKE pedals (right). Turn the phone sideways to race.

The `android/` folder holds the Android app, which shows this same live site full-screen, so it updates whenever the site does. Privacy policy: [privacy.html](https://kaimalrishikesh-dot.github.io/apex-line-gp/privacy.html) (the game collects no data).

## License

Released under the [MIT License](LICENSE).

The offline download bundles [three.js](https://github.com/mrdoob/three.js) r128 and its example add-ons, Copyright © 2010-2021 three.js authors, also under the MIT License.

## Credits

Steering assist and chase camera behaviour were inspired by [LibreCorsa](https://librecorsa.org). Apex Line GP is a separate game, not made or endorsed by LibreCorsa, and contains none of its code or assets. All team names, sponsors and circuits are fictional.


## Third-party code and fonts

- [three.js](https://threejs.org) r128 and its example add-ons (MIT licence), bundled in `lib/apex-libs-r128.js` so the game loads from this site; licence in `lib/three-LICENSE.txt`.
- Barlow Condensed and Inter fonts (SIL Open Font License 1.1), in `fonts/`; licence in `fonts/OFL.txt`.
