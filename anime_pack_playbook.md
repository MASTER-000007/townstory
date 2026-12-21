# Anime Powers pack (added 2026-12-20): reusable assets only (no story content)

## User-made character: gojo (added 2026-12-21)
The user made this model themselves (Roblox-style R6, white spiky hair, black uniform with purple lightning texture). Do NOT redesign or repaint its look; use the files unchanged. The texture is `body.png` inside each avatar folder (`assets\avatars_classic\gojo\body.png`); a replacement body.png with the same layout swaps the look. Casting: set `"hero": "gojo"` in plan.json cast. Face verbs do not swap this model's face (painted into the texture). gojo = blindfold, gojo_eyes = no blindfold. The files live in the user's own zips (gojo_hero.zip); they were removed from the project because they were too big.

Code is stored in the project as `claude/anime_pack_code.b64` = base64 of `anime_pack.zip` (do NOT project_read it for nothing; about 20 KB).
Decode on a workspace: `base64 -d anime_pack_code.b64 > anime_pack.zip && unzip anime_pack.zip`.
User install (Windows, from the engine folder): `tar -xf anime_pack.zip` then `python anime_pack\install_anime_pack.py` (additive, safe to re-run).

## What it adds
- Props (appended to proplib.py): power_machine / _red / _dark (dais, column, glass core, rings, pylons, control panel), inf_dome, inf_bubble, blue_orb, rubber_arm, smoke_puff, town_car, burger_stand, burger (hand item), space_rift, void_slash, alarm_light, lamp_panel, fx_flash_{white,cyan,red,violet}, fx_ring_{cyan,red,violet,gold}, orb_{orange,pink,yellow,green,cyan,violet}, beam_{cyan,red,violet}.
- Sets: power_plaza (bright square, round dais at (0,-17), shops, trees, bunting), prison_block (cell at the back, sparse bars, cold fill lights, look hall_night), void_stage (black box for end cards / big text).
- Characters: hero (indigo hair, cyan streak and scarf), stranger (black hoodie, violet trim), stranger_max (purple, crown and mantle). Faces: glow, void, redglow, goldglow.
- picture_words entries: machine, barrier/shield, clone(s), rubber/stretches, car(s), burger(s), blue, prison/jail; give/gave also satisfied by prop:blue_orb.

## Lessons (planning tool `check`)
- Overlap: arms-up poses need >= 6.4 studs between bodies in the same row. Easiest fix: a post-process that spreads all actors on a set (pairwise, not only neighbours) before writing plan.json.
- Camera az: negative az puts the camera on the +x side, positive on the -x side. Machine at (0,-17): hero shots near it must use az 0 with the hero at about (-3.5,-10.5) facing toward the lens, otherwise the camera lands inside the machine or behind it.
- `check` puts the camera in front of the focused actor's face, so a walker facing away from the lens puts the camera on the far side. Shoot walkers with a `frames` box (`on: "prop:<framename>"`), and shoot big props with a frame box instead of `prop:<name>`.
- Wide frame boxes are tiny in portrait video; keep boxes about 11 wide for one walker.
- A long prop that sticks out of a character (rubber arm) must sit slightly BEHIND the character (smaller y), or the lens is blocked.
- A prop with a `path` ignores `pos`: move the path points too.
- Named props in the line need a shot on them; use abstract prop names (pm, gv).
- Picture check: "give/run/clones" lines need verb:give / verb:run / smoke_puff evidence; stage something real.
- End-card (void_stage) text: split shots into <= 3 s pieces.
- Real voice timing differs from the placeholder: expect 1-5 extra BLOCK flags in the user's own `check`; paste them and fix.
- Test renders in the workspace: ANIME_TEST=1 style substitution (dusk for storm/golden); real Season 2 looks are only on the laptop.
- Prison: very dark; three cold point lights were added; bars sparse (2.4) with a gap for the face; keep rails away from neck height.
