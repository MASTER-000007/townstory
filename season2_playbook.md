# Season 2 playbook (added 2026-12-17)

What Season 2 added to the Town Story Engine, and how to use it. Everything here is ADDITIVE: voice, music, mix and
settings were not touched. Tested with real Blender renders (see section 6).

## 1. New places (sets) - use the name in plan.json "set"
| set | look | use for |
|---|---|---|
| `rooftop` | dusk (or `"look":"neon"`) | city skyline, secret meetings, heroes, chases, confessions |
| `crystal_cave` | cave | treasure, magic, hidden world, dragon lair, power source |
| `arena` | dusk | duels, tournaments, boss fights, talent shows, the big final (full crowd in the stands) |
| `alien_planet` | alien | space trips, UFOs, portal destinations, aliens, moon base |
Vocabulary words force sets: rooftop/roof -> rooftop, arena -> arena, cave -> crystal_cave, planet/alien -> alien_planet.

**Town hall (added later 2026-12-17; install with `claude/townhall_code.b64`, see notes step 2c):**
| set | look | use for |
|---|---|---|
| `town_hall` | day (dusk/golden work) | mayor speeches, town meetings, ceremonies, protests: grand white building, 6 columns, pediment, clock tower, wide steps, fountain on the right, flags, lamps. Actors stand on the plaza (y -6..9); the steps/portico are 13+ studs behind them. |
| `town_hall_inside` | room | council meeting, trial, vote, press conference: marble floor, red carpet aisle, raised stage with long mayor's desk + podium, seal, banners, windows, columns, benches left/right, balconies, chandeliers. Actors stand in the aisle (x -10..10). |
Checker words that now accept them: "hall", "steps", "room", plaza, fountain, columns, council, podium, chamber, courtroom, senate.
Audited 2026-12-18 with real renders (4 actors, day/dusk/golden, aisle, podium, high shot): columns now stand on the portico, steps
rise evenly, benches face the stage and leave the aisle clear (x -10..10), stage chairs sit on the stage, ground and carpet are flush.
Not seen with a crowd of actors on the steps; actors cannot climb (the steps are scenery 8+ studs behind them). The fountain is at the
right (x 27): put actors at x 18-30 for a fountain shot.

## 2. New looks (beat key `"look": "<name>"`)
`storm` (dark thunder sky), `neon` (night city, magenta/cyan glow), `alien`, `golden` (golden hour, victory/treasure),
`cave`. Older: day night dusk hall hall_night room interior aerial.

## 3. New props (`"props": [{"prop": "portal", "pos": [x, y, 0], "yaw": 0, "name": "portal"}]`)
Big: `portal` (7.4 wide, glowing swirl: great hook shot, shoot it behind the runner), `treasure_chest` (open, glowing gold),
`crystal`, `rocket` (nose up; lift it with a `path` for take-off, flame is under its base), `ufo` (lift with `path`),
`campfire`, `meteor` (fire trail points up; drop it with a `path` from z 30 to 0), `bolt`, `ice_shards`.
Hand items (`{"who":..,"do":"hold","item":"sword"}`): `sword` `wand` `crown` `trophy` `magic_book` `gift_box`.
Moving props use `"path": [[t, x, y, yaw, z, pitch], ...]` (t = seconds or "wN").

## 4. New powers (verbs in a beat's "do" list; `"at"` as usual)
- `freeze` {who, until}: flash, sparkles, ice spikes rise behind and beside the person, they stay stuck.
- `teleport` {who, to:[x,y], yaw}: sparkle-poof out, sparkle-poof in 0.4 s later at the new spot.
- `charge` {who, until, color}: trembling power build-up, sparkles climbing, then a burst + flash.
- `throw` {who, to: actor|[x,y], item:"soccer_ball", dur:0.6, hit:true|false, arc}: the item flies in an arc; hit:true
  knocks the target flat, hit:false just shocks them. Any prop name works as `item` (a tray, a pizza_box, a trophy...).
- `lightning` {who = the one struck, hit:true|false}: bolt from the sky, white flash, dust; hit:true = thrown flat,
  hit:false = scream-shake pose.
- `dance` {who, until, style:"happy"|"wild"}, `spin` {who, dur, turns}.
- beat key `"quake": [["w6", 1.5]]` = earthquake: camera shakes for 1.5 s, rumble sound, dust at everyone's feet.
- from before: `blast`, `fly`/`land`, `vanish`, `sink`/`pop`, `fall_back`, liftable `bus`, `signs`.
Picture rule words added (the line must stage them): frozen/freeze/ice, teleport, threw/throw/tossed, lightning/thunder,
dance/danced, spun/spin, portal, crystal, treasure, rocket, ufo/spaceship/saucer, crown, trophy, sword, wand,
spellbook, meteor/asteroid, campfire, gift, earthquake, rooftop, arena, cave, planet/alien. If a word can't be staged,
reword the line (cheap) or waive it with `not_shown`.

## 5. New characters (avatar folder = cast value, e.g. `"cast": {"villain": "devil"}`)
`king` (crown, purple), `robot` (antennae + bolts), `alien` (green, antennae), `ghost` (pale, halo), `ninja` (black,
red headband), `wizard` (purple robe + hat), `devil` (red, horns), `angel` (white, gold halo), `frostie` (ice-blue,
frost crown), `zombie` (green). 43 characters in total. They are recolored copies of existing avatars with new
headgear meshes (made by `claude/make_cast2.py`, pure Python). Use a DIFFERENT character per role as always.
Honest limits: faces are the normal Roblox smiley decal (a face can still be swapped with the `face` verb), no capes,
no wings, no growing/shrinking people (the engine has no actor scale), no see-through ghosts.

## 6. What was verified (and what was not)
Real EEVEE renders in Claude's workspace (bpy 5.3.1 = the user's Blender) of: all 15 props, all 4 sets, all 10
characters, and the beats using lightning, throw+hit, charge, freeze, teleport, quake, dance, portal. `check` = 0
problems on the demo clip `s2demo`. NOT verified: how it looks at 1080x1920 final quality, soccer-ball/portal glow
under the real `final` bloom, frozen/teleport timing against the real voice. Expect the usual fix round on first sheets.

## 7. Story formats that fit the new toolkit (ideas, not promises of views)
Pick ONE rule with a deadly/funny consequence in sentence 1, one loophole, one loved person, reveal at ~75-80 %,
callback ending (the repo's town-story-scripts skill). Season 2 additions:
1. **The portal rule** - "In this town, a portal opens every night, and whoever walks in comes back as the OPPOSITE of what they were." (portal, alien_planet, teleport, a different character skin per side)
2. **Powers that cost something** - "Everyone gets one power at 12, but you lose a memory each time you use it." (charge, blast, lightning, freeze; sad ending with `teary`)
3. **The tournament** - rule-bound duel in the `arena` with a crowd; the weakest kid wins by exploiting the rules (throw, dance, blast).
4. **Treasure with a curse** - `crystal_cave` + `treasure_chest`; the more you take, the more you freeze/sink.
5. **Who is the alien?** - `alien` / `robot` / `ghost` blend in as normal kids; the reveal is the last 5 seconds (ghost/robot/alien characters).
6. **Villain redemption** - `devil` + `angel` swap roles at the twist.
7. **Rooftop confession** - quiet, emotional: `rooftop` at dusk, `golden` look, one big payoff line.
8. **Meteor day** - the whole town has 10 seconds; meteor `path` drop + quake + everyone dances/fails to escape.
9. **Series hook** - end each video on a visible cliffhanger object (a portal, a crown, a glowing crystal) and start the next one on it.
10. **Loop ending** - last line == first image (e.g. the portal opening again) so the Short replays seamlessly.
Retention habits that are cheap with this engine: motion in frame 1 (run/portal/lightning), a cut every ~2 s,
a new set or look every 2-3 beats, one "wow" effect in the first 3 s and one near 75 %.
