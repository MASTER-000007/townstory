# Town Story Engine: how-to handoff (updated 2026-12-16)

Read this first. It replaces the chat history, which a new chat does not have. It holds NO video content: every
earlier video is finished and is not recorded here. Everything below is how to make the next one.

## 1. What we are doing
Running an AI YouTube Shorts channel ("In this town..." Roblox-style story videos) on the FREE Claude plan.
- Repo: https://github.com/CocajolaOffical/town-story-engine (public, Python + Blender). Claude attaches it read-only
  (add_repo, shallow clone). It cannot push.
- Free plan = Claude CANNOT touch the user's laptop, run live browsers, or schedule tasks. So the split is:
  - **Claude (cloud workspace):** ideas, script, `plan.json`, runs `python make_video.py check`, fixes problems,
    titles/descriptions, hands over files.
  - **User (Windows laptop):** voice, real `check`, `preview`, `final`, upload. Claude cannot hear audio or run Blender;
    it CAN look at images the user uploads (contact sheets `sheet_*.jpg`). The user is Claude's eyes. The user reads the
    sheets carefully and catches story-logic mistakes (wrong character for a role, a line the picture does not show):
    check every line against the picture BEFORE handing over.
- User's folder: `C:\Users\btshe\Downloads\town-story-engine-main (1)\town-story-engine-main`. Python 3.13, FFmpeg OK,
  Blender 5.3.1, runs commands in the Windows black window (cmd). User is a beginner: give copy-paste commands, send WHOLE
  replacement files (preferred over find/replace), say which folder each file goes in.
- Claude's workspace has no Blender app, BUT real test renders ARE possible (found 2026-12-17): `pip install --break-system-packages bpy==5.3.1`
  (same version as the user's Blender 5.3.1; ~430 MB, 1 min). Then make an executable wrapper `blender` that runs
  `exec python3 "$script" "$@"` after skipping to `--python <script>` and set settings.json "blender" to it, `render_jobs` 1. Renders
  work (CPU, EEVEE, slow: ~8 s/frame at 270x480): use `SEG=<beat> python3 bounce/run.py bounce/clips/NAME/story.py --fps 24 --res 270x480
  --samples 4 --sheet-only --frames a-b --out /tmp/x` for a few frames only, ONE render at a time (8 GB RAM: parallel renders get killed),
  and LOOK at the frames before handing over new effects. Microsoft/Fish voice services are still blocked there. `check` still works there with
  placeholder word timing (slower than the real voice, which runs about 0.3 s per word with the Fish settings).

## 2. Status
- Laptop setup is DONE and working (setup_check passed, Fish voice, music, word timing all worked). Nothing is pending.
- Three videos are finished. Each new chat starts a fresh video from step 1 of section 6.
- **Season 2 (2026-12-17):** new props, places, looks, powers and 10 characters were added (all additive, voice/music untouched).
  The user has `season2_pack.zip` (unzipped over the project folder; demo clip `s2demo`). Read `claude/season2_playbook.md` for the
  cheat sheet and story formats. In Claude's workspace they are NOT in the GitHub repo: install them at setup (section 5, step 2b).
- **Town Pack (2026-12-18):** gate/wall, mayor's office (+cards), seaside, 3 props, sea ambience, made for the story "Nobody Says Goodbye"
  (clip `nobye`, 27 beats, `check` 0 problems in Claude's workspace). Install over Season 2 / Town Hall NOT yet tested on the laptop.
  See `claude/town_pack_playbook.md`.
- **Town Pack v2 (2026-12-19):** same install, now also holds the story "The Untouchable" (clip `untouch`, 24 beats, 194 words, real `check` 0 problems
  after one fix): set `kaiju_street`, props `force_field` (bubble), `kaiju` (+ `_raise`/`_slam`/`_stomp`), `impact_flash`, `shock_ring`,
  `crack_decal`, `rubble`; generator `claude/gen_untouchable.py`. Props can animate scale through the 7th `path` value.
  NEVER `project_read` the big `.b64` docs (season2_code, townhall_code) unless the tool writes them to a file: they come back inline and flood the context
  (`town_pack_code.b64` is small, about 24 KB, and is fine).
- **Power pack (2026-12-19), reusable assets only:** set `blind_city`, the Behemoth kaiju (`behemoth`, `_roar`, `_raise`, `_slam`, `_stomp`, `_ice`),
  ice/flash props, hand items `cane` + `blindfold_cloth`, characters `ren` / `ren_open` / `mo`, face `glow`. Laptop install: `tar -xf blindfold_pack.zip`,
  `python install_blindfold_pack.py`. Workspace: project_read returns files inline, so rebuild from `claude/bf_props.py`, `claude/blind_city.py`,
  `claude/make_ren.py`, `claude/install_blindfold_pack.py`. How-tos (new prop / character / face / set), techniques and lessons: `claude/blindfold_playbook.md`
  (NOTE: that playbook was deleted from the project on 2026-12-21).
- **Anime Powers pack (2026-12-20):** see `claude/anime_pack_playbook.md` (power machine, power_plaza, prison_block, void_stage, hero/stranger/stranger_max).
  User-made `gojo` / `gojo_eyes` characters (2026-12-21): see the same playbook.
- Files in this project: PROJECT_INSTRUCTIONS.txt (rules), this file, and the five engine files of section 3
  (`make_voice.py`, `vo_prep.py`, `story_render.py` at the project root; `claude/plan_story.py`, `claude/picture_check.py`).
- Still unverified (repeat honestly, section 8): Roblox terms for bundled avatar items, YouTube rules on mass-produced
  or synthetic content, Fish free-plan limits, copyright of the music track.

## 3. What differs from the original repo
Files in this package (already on the user's laptop; copy over the repo copy in Claude's workspace so it matches):
| File | Goes in | What it adds |
|---|---|---|
| `make_voice.py` | `audio_tools\` | Fish Audio voice (provider `fish`), `fish_pitch`/`fish_speed` (CapCut-style pitch via ffmpeg asetrate), `pitch_shift` for the edge voice, writes `audio/vo_post.json` |
| `vo_prep.py` | `bounce\tools\` | Undoes the pitch/speed on a COPY to find word times, then maps them back (without this most words were unaligned) |
| `story_render.py` | `bounce\tools\` | Redraws a scene up to 3 times if Blender itself crashes (only real crashes are retried) |
| `plan_story.py` | `bounce\tools\` | New verb `blast` (visible power beam, section 7) and a liftable bus prop `{"bus": true, ...}` |
| `picture_check.py` | `bounce\tools\` | Knows a `blast` that hits counts as a fall (`verb:fall_back`) and that a `"bus": true` prop is not a placeholder |

Edits made by hand on the laptop only (NOT in Claude's workspace copy):
1. `make_video.py`: `"--jobs", "4"` became `"--jobs", a.jobs` (demo/preview obey `--jobs`).
2. `audio_tools\mix.py`: shared background music. `mfile = next(...)` line extended with
   `or next(iter(glob.glob(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'my-music', 'music.*'))), None)`.
   Music file: `my-music\music.mp3` (TEMPOREX "Numbers" instrumental). A music file inside a clip's `audio\` folder wins.
   Default music level is 21 dB under the voice (`MUSIC_DB`, `--music-db`); smaller number = louder. Warn once about
   copyright / Content ID on that track for a monetized channel.
3. `settings.json`: `"render_jobs": 1` (the laptop crashes at 3-4 parallel scenes) and the voice block:
```
"voice": {"provider": "fish", "fish_voice": "daee5f57846a41b09706e5d6d2adbb35", "fish_pitch": 1.55, "fish_speed": 1.4}
```
   (plus the original keys such as `edge_voice`, `speed`). Fish model header default `s3-pro-free` (`fish_model` to change).
4. `keys.env`: `FISH_API_KEY=...` (no quotes/spaces). **NEVER ask for or accept an API key in chat.** If one ever appears,
   tell the user to regenerate it in the Fish dashboard.
5. `assets\avatars_classic\shade\`: character "shade", a solid-black copy of the `dad` avatar (a living shadow). If a future
   story needs it again, ask the user to upload `avatar.json` from that folder.
If Fish fails, the engine silently falls back to the edge voice and prints `the fish voice did not work: ...`. Tell the
user to watch for that line.

Target voice: CapCut's "Adam" with a pitch raise (Roblox-story style). The Fish voice is what the user chose. Do not rip
audio from other creators' videos.

## 4. Commands (Windows, from the project folder)
```
python make_video.py new NAME                         make an EMPTY clip folder (bounce\clips\NAME\); then copy plan.json + script.txt into it.
                                 Do not add --script: it fails with "No such file" unless script.txt is already in the
                                 folder you run from.
python make_video.py voice NAME --target 60           make the voice (add --redo to remake; uses Fish quota!)  [--target = length in seconds]
python make_video.py check NAME                       staging check (0 problem(s) is the goal)
python make_video.py preview NAME                     small 540x960 render -> bounce\clips\NAME\out.mp4 + sheet_*.jpg
python make_video.py final NAME                       full 1080x1920 render
python make_video.py post NAME                        redo only the sound mix
python make_video.py cast                             list characters
python bounce\tools\story_render.py bounce\clips\NAME --res 540x960 --samples 8 --jobs 1 --segs 3,4   redraw only some scenes
```
`--segs` numbers are beat numbers, counting from 0. After a fix, redraw only the changed scenes, check their sheets, then run
the full `preview`, then `final`. A finished clip is handed over as `plan.json` (+ `script.txt`) for `bounce\clips\NAME\`.
`preview` also prints frame checks from the real picture (e.g. `FRAME 0.2-0.5s: almost a single flat colour`): the user
pastes that output; fix each one.

## 5. Claude's workspace setup (start of every chat that needs the engine)
1. `add_repo` (owner `CocajolaOffical`, repo `town-story-engine`), then clone as the tool says:
   `GIT_LFS_SKIP_SMUDGE=1 git clone --depth 1 https://github.com/CocajolaOffical/town-story-engine <path>`
   (the path it gives is `/home/claude/cocajolaoffical/town-story-engine`). The tool asks you to run
   `find . -maxdepth 1 -name '*:*'` first.
2. Copy the project files: `make_voice.py` -> `audio_tools/`; `vo_prep.py`, `story_render.py`, `plan_story.py`,
   `picture_check.py` -> `bounce/tools/`. (Read them from the project docs with `project_read`: `make_voice.py`, `vo_prep.py` and
   `story_render.py` are at the project root, `plan_story.py` and `picture_check.py` are under `claude/`.)
2b. SEASON 2 install (needed for `check` to know the new sets/props/verbs): `project_read claude/season2_code.b64` (a base64 tar.gz; the tool
   writes it to a local file), then from the repo folder: `base64 -d <that file> | tar xz` (this overwrites proplib.py, sets.py, propinfo.py,
   picture_words.json, plan_story.py, picture_check.py, adds 4 setlib sets + the s2demo clip), then
   `python3 /path/to/claude/make_cast2.py` run from the repo folder (project_read `claude/make_cast2.py` first; it recreates the 10 new
   characters). `claude/plan_story.py` and `claude/picture_check.py` in the project are already the Season 2 versions (step 2 copies them).
2c. TOWN HALL install (2 big sets + updated picture words): `project_read claude/townhall_code.b64`, then from the repo folder
   `base64 -d <that file> | tar xz` (adds `town_hall` and `town_hall_inside` to `bounce/render/setlib/` and replaces `picture_words.json`).
   Do this AFTER step 2b. The user installs it with `town_hall_pack.zip` (`tar -xf town_hall_pack.zip` in the project folder).
2d. TOWN PACK install (gate + wall, mayor_office, mayor_office_cards, seaside, props postcard/postcard_stack/gate_key, sea sound): `project_read claude/town_pack_code.b64`,
   `base64 -d <file> | tar xz` in the repo folder, then `python3 install_town_pack.py` (appends hooks to proplib.py/propinfo.py and patches picture_words.json; safe to re-run).
   Do this LAST, after 2b and 2c. Sea sound: `claude/make_sea_sound.py` (needs numpy). The user installs with `town_gate_pack.zip`
   (`tar -xf town_gate_pack.zip`, then `python install_town_pack.py`). Details: `claude/town_pack_playbook.md`.
3. `cp settings.example.json settings.json` (`check` needs a settings.json).
4. `python3 make_video.py new NAME` (no --script), write `plan.json` and `script.txt` into `bounce/clips/NAME/`, then
   `python3 make_video.py check NAME`. Goal: `0 problem(s)`.
5. Hand the user the COMPLETE `plan.json` + `script.txt` with SendUserFile and the commands to run. Always send whole
   files, never fragments. Claude's copy is the master: when the user reports problems, edit it and send the whole file again.
   If an engine file under `bounce/tools/` was changed, send that whole file too and say which folder it goes in.

## 6. Per-video loop
1. Pitch 5 premises (user picks) or take theirs. Write the script in the narrator's voice the user wants (about 240 words
   = 55-60 s; the user likes 55-100 s).
2. Claude writes `script.txt` + `plan.json`, runs `check`, fixes until 0 problems, hands over the files.
3. User: `voice` -> `check` -> `preview`; uploads `sheet_*.jpg` (or pastes `check` output); Claude fixes `plan.json`.
   Repeat, redrawing only changed scenes.
4. User: `final`, uploads. Claude writes 3 title options (2-4 words, at most one CAPS word) and a description
   (hook sentence, a question for comments, subscribe line, hashtags; the first three are the ones shown). Remind the user
   about YouTube's altered/synthetic-content setting and the music copyright check.
Save ideas and results in the user's `my-notes\what-works.md` (Claude can't remember between chats).
Claude does ALL the editing itself (the user does not want another AI, e.g. Gemini, to code). Never hand the user a prompt
for another AI and never ask them to edit files by hand: edit your copy, run `check`, send the whole file.

## 7. plan.json cheat sheet (what worked)
```
{"cast": {"eli": "red", "shadow": "shade", ...},          role -> avatar folder in assets\avatars_classic
 "beats": [{"text": "...exact script words in order...", "set": "park",
            "place": {"eli": [x, y, yaw]},                 yaw 0 faces the camera (+y); keep |yaw| <= ~25 for standing people
            "do": [{"who": "eli", "do": "walk", "to": [x, y], "at": "w0"}],
            "shots": [...optional...], "life": [walkers, idle groups], "look": "dusk", "sfx": [["sparkle","w5",0.5]],
            "props": [...], "signs": [...], "not_shown": {"word": "why it is only described"}}]}
```
A tiny generator keeps this readable (keep it in Claude's scratch folder, not in the repo):
```
def d(who, do, at=0, **kw): x = {"who": who, "do": do, "at": at}; x.update(kw); return x
def B(text, set_, place, do=None, **kw): b = {"text": text, "set": set_, "place": place, "do": do or []}; b.update(kw); return b
def sh(at, on, size="medium", height="chest", **kw): x = {"at": at, "on": on, "size": size, "height": height, "az": 0}; x.update(kw); return x
```
Build the beat list, add auto shots (a straight-on shot, az 0, every ~5 words; alternate "wide" on all actors and "medium"
on one), then `json.dump({"cast":..., "beats":...}, open("plan.json","w"), indent=1)` and write `script.txt` as the beat
texts, one per line. Auto-shots helper (add to every beat after building the list):
```
def auto_shots(b, names, step=5):
    n, shots = len(b["text"].split()), []
    for k, w in enumerate(range(0, n, step)):
        at = 0 if w == 0 else "w%d" % w
        if k % 2 == 0 or len(names) == 1:
            shots.append({"at": at, "on": names if len(names) > 1 else names[0],
                          "size": "wide" if len(names) > 1 else "medium", "height": "chest", "az": 0})
        else:
            shots.append({"at": at, "on": names[(k // 2) % len(names)], "size": "medium", "height": "chest", "az": 0})
    b["shots"] = shots
```
Give a hook beat its own shots with `"follow": true` on the runner.
- `at`: `"wN"` (N-th word of the beat, 0-based), `"wN+0.3"`, or seconds. `script.txt` = beat texts in order, EXACTLY.
- Verbs: walk run carry fall fall_back drop sink pop jump hop pose(pose,face) look nod shock wave point(xy) face(face) turn(yaw)
  hide show vanish(sparkle poof) hold(item,until) sit(on) stand lie sleep(on:"bed") eat ride give fly(h,dur) land
  **blast** (see below).
- **blast** (added by us): `{"who": "jax", "do": "blast", "at": "w7", "to": "leo", "hit": true, "color": "#fb923c"}`.
  Sparkles and a flash fly from the caster's hands to the target. `hit: true` (default) throws the target onto its back
  (`dist` = how far it slides); `hit: false` = the target takes the power (flash, small stagger, `tface` = its face).
  No `to` = just a burst of power around the caster (used for "copy", for taking off, for a power with no target).
  The beam lands about 0.4 s after the cue. The target's fall is the picture for the word "fell/fall".
- **Liftable bus** (added by us): `"props": [{"bus": true, "name": "bus", "pos": [x,y,0.06], "size": [14,4,4], "yaw": 0,
  "path": [["w3",x,y,0,0.06,0], ["w6",x,y,0,6.5,0], ["w8",x,y,0,7.0,3], ["w10",x,y,0,0.06,0]]}]` (keys: time, x, y, yaw,
  z, pitch). Put it behind the person (y -8 on `school_front`) and shoot `"on": ["mia", "prop:bus"]`, wide. The old
  beat key `"bus": "w2"` is a bus that DRIVES past; it cannot lift or stop.
- **Signs**: `"signs": [{"text": "LABEL", "over": "leo", "show": "w8", "color": "#ef4444", "z": 6.4}]` or `"pos": [x,y,z]`.
  Good for ranks, labels and scoreboards. For something airborne use a higher `z`.
- Laughing: `pose hips` / `hands_on_face` with face `joy`, plus `hop` on the beats. A face alone is not noticed.
- Faces: angry blank blushing cry dizzy evil furious grin happy joy love neutral pain sad scream shock sleep smug sus talk
  teary terror worried. (`love` = HEART EYES: the user dislikes it; use `teary` or `joy`.)
- Poses: arms_crossed both_arms_up carry cover facepalm flex_l flex_r hands_on_face hands_on_head headscrub hips hold_forward
  neutral point rest scrub shrug ta-da think wave.
- Hand props: controller mug knife soda toothbrush ticket remote cookie pizza_slice homework phone camera pizza_box tray marker
  pool_noodle oven_mitt mailbag map_paper pizza_box_open. Plain boxes: `{"name":"box","pos":[x,y,z],"size":[..],"color":"#8b5a2b"}`
  (reported as a placeholder warning, which is fine).
- Sets seen: park (day, grass, benches; stage y -3..8), school_front, school_hall, school_hall_night (dark memory scene),
  bedroom (bed seat), dining_room (chair1..chair5 at y -10), map_room, driveway (`look: "dusk"` works), playground (it is
  NIGHT: do not use it for daytime scenes), cafeteria, classroom, bathroom, maze_* sets. Seats: park bench1-4, school_front
  bench, bedroom bed, map_room chair.
- Cast (33): red (Leo), jax, mia, kai, ivy, dex, nora, theo, zoe, ben, lily, remy, tess, skye, rosa, milo, mom, dad, teacher,
  principal, lunchlady, mayor, grandma, doctor, fogg, gary, pizza_guy, santa, mrsclaus, pip, holly, `shade` (made by us).
  Use a DIFFERENT character for each named role; the narrator is never an example in his own list.
- **Picture rule:** certain words in a line MUST be staged in that beat (sat/sit -> sit; walked -> walk/run; bed -> bedroom;
  home/house -> driveway/bedroom/dining_room; street/road -> school_front/driveway; point -> point; give -> give; falling/fell
  -> fall; sleeping -> sleep; drawing -> draw; map -> map prop/set; camera/phone/pizza/etc. -> that prop; laughed -> face
  joy/grin/happy; bus -> a bus). Full list: `bounce\core\picture_words.json`. If a word can't be staged, reword the line or
  waive it with `not_shown` (printed for the user). Reword when cheap. The reverse also matters: only SIT people when the
  line says sat/sit. For reading or looking at things the user wants them STANDING. A word the picture does not truly
  show (a bus that only drives past when the line says "lifts a bus") counts as a mistake even if `check` passes.
- **Check lessons (cost us a lot of iterations):**
  - Auto cameras flag BACK (subject faces away) and BLOCK (someone in front). Fix: give explicit straight-on shots (`az` 0,
    `on` a name or list of names, a cut every <= ~2.5 s) and keep people facing the camera. EDGE = head cut off or someone
    behind the camera (a jumping or flying person needs a `wide` shot). A shot over 3 s is an error.
  - A shot's camera is FIXED at the subject's start position. If someone walks a long way toward the camera they pass it
    ("behind the camera"): add `"follow": true` and split long walks into shots of <= ~2.5 s.
  - Walkers: make them walk toward the camera (along y), or they show in profile.
  - Extras that walk through the heroes cause CLIP errors: use `"life": [0, 1]` to `[0, 3]` (idle groups only, no walkers).
  - Two people sitting on the floor need about 6 studs between them. A standing person beside a seated one needs about 3.
  - A character near x = +3.4 can be cropped at the frame edge in `dining_room` shots: keep companions within ~2.5-3.0 studs.
  - Lying/sleeping/fallen shots: use `"height": "high"` or the head leaves the frame.
  - **Never start anyone in the sky** (`drop` from height at the very start): the camera aims at empty sky and `preview`
    reports flat-colour frames. A `fall` also starts ~0.7 s BEFORE its word, so a fall cued in the first words has the
    person already on the ground at frame 1: cue falls at least ~1 s into the beat.
  - Positions reset at every beat. If someone must stay on the ground, finish the fall inside the same beat as the line
    that mentions it (merge beats), or the next beat shows him standing again.
  - Wide shots make people tiny on empty lawn: put fighters/pairs only ~7 studs apart (x +-3.5) and prefer `medium`.
  - Hook: motion from frame 1 (first sentence <= ~12 words); a hook needs a person moving 2.5+ studs in the first second
    (`fly` counts, so does a run), and it must be this story's own action. Pace ~4.3 words/s.
  - `school_front`: camera on the +y side; the school and the road are BEHIND the actors (-y). The road is y -22..-5. To show
    someone really crossing it, start them on the far side (y about -24) and walk them toward the camera to y about -3.
  - Real `check` (after the voice exists) can flag things Claude's placeholder-timing `check` did not: always re-run it.
  - Vocabulary words force the set: doctor -> doctor_office, mirror/bed/room -> bedroom, table/kitchen -> dining_room or
    cafeteria, hall -> school_hall. A flashback or a told story must play in the set its words name, so pick sets from the words.
  - Two actors 4.5 studs apart in a small set can still overlap (`bodies overlap`): move them to about +-4.5 x.
- The engine cannot do a flat ground shadow, see-through ghosts, glowing auras or breaking glass (a floating `CRACK!` sign plus the `ui_glitch` sound stands in for a crack; never yet seen drawn); powers are shown with `blast`, sparkles,
  flashes, `fly`, `fall_back` and the lifted bus. Say so to the user when a premise needs more.
- Reference docs inside the repo: `bounce/STORY_PIPELINE.md` (rules), `.claude/skills/town-story-scripts/SKILL.md` (script
  writing: rule + deadly consequence in sentence 1, loophole, loved one, reveal ~75-80 %, callback ending),
  `.claude/skills/make-town-video/SKILL.md`, `my-notes/what-works.md`, `bounce/tools/plan_story.py` docstring (plan format),
  `CLAUDE.md` in the repo (house style).

## 7b. Standing rule: only what the story needs
Use only the sets, props, characters, assets and models that the story actually shows. Do not install every pack or build extras "just in case";
check existing assets first, build a new one only when nothing fits (keep it simple, additive, saved to the project with a note in
`claude/town_pack_playbook.md`). Install only the packs a story needs (the big Season 2 / Town Hall b64 docs must not be read inline, see section 2).
Fewer beats, props and extras = fewer check problems and faster renders.

## 8. Risks to repeat honestly
- Claude stages blind: `check` catches mechanical errors, not whether a scene looks good or is funny. Expect fix rounds on the
  first sheets of every new video (new effects such as `blast` and the lifted bus were added without being seen drawn).
- Unverified: Roblox's terms for the bundled avatar items, YouTube's rules on mass-produced/synthetic content, Fish free-plan
  limits, copyright of the music track.
- Claude cannot hear: ask the user to listen to the voice and music.
