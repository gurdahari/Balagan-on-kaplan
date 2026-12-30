# Handover: audio

State of 2026-12-28, about 20:35 UTC. Nobody has listened to any of this: every judgement below comes from measurements
and from a sound classifier. Nothing here is committed to git by the audio work itself.

## Done

- `game/assets/audio/`: 162 mp3 + `audio.json`, 15 MB. 134 sounds of the first order, plus the 28 gun sounds:
  `shot_pistol_1-2 shot_smg_1-2 shot_rifle_1-2 shot_shotgun_1 shot_marksman_1 shot_far_1-2 shot_muffled_1 taser_zap_loop
  gas_launch_1 dry_click mag_out mag_in slide_rack bolt_rack shell_in pump casing_1-3 whiz_1-3 ricochet_1-2`.
- `tools/audio/`: all generators (own synthesis, fixed seeds, no samples). `build.py` lists the modules.
  `sfx_fight.py` was renamed to `sfx_guns.py` on purpose; it does not need restoring.
- `tools/audio/tests/`: checking and tuning helpers. `tests/es_results.txt`: tuned recipes.

Playing hints: `gain` in `audio.json` is already the right mix level. All shots start at 0 ms; `shot_smg_*` is 0.34 s long,
made for 13 shots a second. `taser_zap_loop` must start at its beginning, so play it with `offset: 0.13` (= `loopStart`);
without an offset the player starts loops at a random place. The same will hold for `heartbeat_loop` and `car_alarm_loop_*`.

## Commands

    pip install -r tools/audio/requirements.txt      # plus the programs ffmpeg (libmp3lame) and espeak-ng 1.51
    cd tools/audio
    python build.py sfx_guns sfx_melee sfx_voice     # render whole modules, index is merged
    python build.py hit_ glass_ explosion            # only names that start like this
    python build.py --check                          # measure what is there, list problems
    PY=<python> tests/run1.sh sfx_melee kick_1 ...   # one low-priority process, then merge the index
    YAMNET_DIR=<dir> python tests/ctx.py sfx_melee punch_heavy kick   # what a classifier hears: dry, street, room

`tests/tag.py` needs `yamnet.tflite` and `yamnet_class_map.csv` (Google YAMNet, only for checking) and the package
`ai-edge-litert`. Work files go to `$BALAGAN_AUDIO_WORK`. `build.py` was extended with the three new modules and its size
limit raised to 30 MB; it has not been run since that change.

## Open 1: rest of the combat list (91 sounds, code exists, not rendered)

- `sfx_guns.py` (22): `hit_concrete_1-2 hit_metal_1-3 hit_glass_1-2 glass_shatter_1-2 hit_wood_1-2 hit_dirt_1 hit_body_1-3
  tyre_burst explosion_1-2 explosion_far fire_loop smoke_hiss_loop extinguisher_loop`
- `sfx_melee.py` (44): `punch_heavy kick block body_slam cloth_grab whoosh_heavy bottle_clonk bat_hit pipe_hit plastic_hit
  metal_drop plastic_drop` (each `_1-2`), `bottle_break_1-3 pan_hit_1 wood_break_1 glass_roll_1 cardboard_1 heartbeat_loop
  ear_ring wheel_open wheel_tick pickup_1-2 equip_1-2 car_alarm_loop_1-2 police_radio_1-3`
- `sfx_voice.py` (25, voices without words): `effort_m_1-4 effort_f_1-4 pain_m_1-5 pain_f_1-5 scream_m_1-2 scream_f_1-2
  gasp_crowd_1-2 crowd_panic_loop`

If time is short, render all three modules as they are: they work. To improve first, take the lines from `tests/es_results.txt`
into `P[...]`, with these changes by hand: hit_wood `att=.0004`; bat_hit `f1=74 tt=.06`; body_slam `ns=.7`; kick `f1=58 tt=.10
ns=1.6 nt=.13 hi=3.4`; punch_heavy `f1=62 tt=.09 hi=2.2 nt=.10 th=1.1`; block `nt=.05 tt=.07`; plastic_hit unchanged. Ignore
hit_dirt, cardboard and hit_body (hardly better). After rendering, test the loop joins of the new loops in a browser.

Known weak ones (classifier hears something else): shot_far, gas_launch_1, dry_click (rings too long), whiz_1-3, ricochet_2,
hit_concrete_1 (try another seed through `CAST`), pan_hit_1 (too musical), cloth_grab, whoosh_heavy, cardboard_1, glass_roll_1,
plastic_hit, plastic_drop, bottle_clonk_1, wood_break_1, taser_zap_loop. The first six of these are gun sounds or hits, and
shot_far, gas_launch_1, dry_click, whiz, ricochet_2 and taser_zap_loop are already in the game folder.
Never judged at all: tyre_burst, explosions, fire, smoke, extinguisher, gasp_crowd, crowd_panic_loop, interface sounds, car
alarms, police_radio; scream_m_2 and pain_f_3 were changed after their last check (they had sounded like a baby).
Weak ones of the first order: crash_heavy (like a telephone bell), crowd_cheer_1, crowd_clap_loop, crowd_murmur_loop,
dog_bark_1, cat_purr_loop, camera_shutter, train_loop, pigeons, tyre_screech_loop, stun_boom.

## Hebrew voices

Done with ElevenLabs, see `docs/handover/voices.md`. The plan with ZONOS3 is dropped.

## Open 3: songs with singing (nothing started)

- Model: ACE-Step 1.5, MIT. Weights: https://huggingface.co/Serveurperso/ACE-Step-1.5-GGUF, for example
  `acestep-v15-turbo-Q8_0.gguf` (2.5 GB) or `-Q6_K` (2.0 GB) and `acestep-5Hz-lm-1.7B-Q8_0.gguf` (2.0 GB), plus the text encoder
  and decoder files of the same page. The C++ program for them was not looked up yet; start from that page.
- Wanted: 3 Mediterranean pop songs in Hebrew (party, heartbreak ballad, wedding), 2 Hebrew hip-hop, 2 English rap, 1 psytrance
  with a vocal hook, 1 protest song for each camp with equal quality and warmth; 90-150 s, 2-3 seeds each, best one chosen by
  recognised lyrics and `tools/audio/musicqa.py`. Words come from `game/data/dialogue/songs.js`. No real singer's name, voice or
  tune, also not in the prompt. Deliver like the other radio tracks in `audio.json` (station, title, invented artist, bpm).

## Limits to keep

At most 2 threads, `nice -n 19`, own Python environment, models outside the repo. Everything original, no samples, no real
people or stations. All audio together well below 100 MB.
