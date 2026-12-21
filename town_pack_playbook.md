# Town Pack playbook (added 2026-12-18, for "Nobody Says Goodbye")

Everything here is ADDITIVE (new files + 2 tiny hooks appended to `proplib.py` / `propinfo.py` + extra entries in
`picture_words.json`). Voice, music, mix, settings and Season 2 / Town Hall files are untouched. Verified with real EEVEE
renders in Claude's workspace (bpy 5.3.1) and `check` = 0 problems on the clip `nobye`.

## Install
- Laptop: unzip `town_gate_pack.zip` over the project folder (`tar -xf town_gate_pack.zip`), then `python install_town_pack.py`
  (safe to run twice). The zip also holds `assets/sfx/amb_sea.wav`.
- Claude's workspace: `project_read claude/town_pack_code.b64`, save it, `base64 -d <file> | tar xz` in the repo folder, then
  `python3 install_town_pack.py`. The sea sound is NOT in the b64: run `claude/make_sea_sound.py` from the repo folder (needs numpy).
  Do this AFTER Season 2 + Town Hall (the installer edits picture_words.json in place, so it works on top of either).

## New places (use in plan.json "set")
| set | look | what |
|---|---|---|
| `town_gate` | day | stone town wall running away both sides, big gatehouse with two red-roofed towers, "NO GOODBYES" banner over the arch, closed wooden doors with iron bands, a double chain and a gold padlock; cobbled square, lamps, flower beds, houses along the wall. Actors stand on the square (y -4..10); the gate is 24 studs behind them. |
| `town_gate_open` | dusk | the same gate, doors swung back, and through the arch: a road, the beach, the sea, a big sunset disc, a lighthouse and a sailboat. |
| `mayor_office` | room | the mayor's study: arched sunset window, red curtains, portrait, bookshelf, rug, big desk (centre back, y about -4), drawer CLOSED. Tall walls, no ceiling (a ceiling filled the vertical frame). |
| `mayor_office_cards` | room | same room, middle drawer pulled out and full of postcards, postcards spilled over the desk and the rug. Switch to it on the beat where the drawer opens (a set cannot change mid-beat). |
| `seaside` | dusk | golden-hour beach: sand, wet sand, sea with foam, sun disc, rocks, pier on the right, palms, umbrella + towel, lighthouse, sailboat, gulls. Plays `amb_sea` waves. |
Picture words added: sea/ocean/beach/shore/sunset, postcard(s), office/study, drawer, lighthouse, chain/chains/padlock/locked;
gate/wall/desk/sand now also accept the new sets. "sea" is also satisfied by a held postcard (it shows the sea).

## New props (`{"prop": "postcard", ...}` or `hold`)
`postcard` (hand item: cream card, blue sea + orange sun, red stamp), `gate_key` (hand item: big gold key; lying flat uses
pitch 90 in a `path`), `postcard_stack` (floor/desk prop).

## Lessons from this build (add to the check lessons in the notes)
- A shot can't show the back of a walker: walk people TOWARD the camera (diagonally is fine), never along x in profile.
- A `hug` turns both people sideways (BACK flags): stand them close and face them to the camera instead.
- A person who walks away or leaves in a beat gets BACK/EDGE: drop them from that beat (the line can say "He left").
- A set cannot change mid-beat: cut to the "_cards" set on the beat where the drawer opens.
- Dusk look over `park` gives a good "evening" beat without a new set.

## Town Pack v2 (2026-12-19, "The Untouchable") - same install, adds power effects
- Set `kaiju_street` (dusk): city street, shops/flats both sides, lit windows, lamps, crosswalk, cars, skyline. Actors on the road.
- Props: `force_field` (glowing geodesic bubble; scale 0.85 fits one person, 1.6 two; size is flat so the shot checker never counts it as a blocker),
  `impact_flash` (starburst), `shock_ring`, `crack_decal`, `rubble`, and the giant monster `kaiju` (poses `kaiju_raise`, `kaiju_slam`, `kaiju_stomp`; ~19 tall x scale).
- Animate with prop `path` keys [t,x,y,yaw,z,pitch,scale] (7th value = scale): pop a flash = scale 0.001 -> 1 -> 1.5 -> 0.001; pulse the bubble 1.0 -> 1.09 -> 1.
  Swap monster poses with separate props using show/hide. Falling backwards = positive pitch (85 = lying flat).
- Run speed measured: about 19.5 studs/s after 0.17 s; use it to make a prop follow a runner.
- Generator: claude/gen_untouchable.py (helpers dome/flash/ring/mon/pulses).
- Lesson: a project_read of a big .b64 comes back INLINE and floods the context. Never read season2_code.b64 / townhall_code.b64 unless it can be written to disk.
