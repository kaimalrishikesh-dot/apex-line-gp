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

## Your own music

Open the **Music** tab and paste a Spotify playlist, album or song link (Share → Copy link in Spotify). Spotify's own player appears; log in to Spotify in the same browser for full songs (otherwise Spotify plays 30-second previews). The music keeps playing during races, and the ♫ button on the race screen shows the player. The **Game sound** slider turns the engine down so you can hear your music. In the Android app, the simplest option is to play music from the Spotify app; the game's sound plays alongside it.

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
