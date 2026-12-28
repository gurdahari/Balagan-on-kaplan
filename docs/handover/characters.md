# Characters: state of the work and how to go on

Contract: `docs/ASSET_FORMATS.md` ("Conventions", "Characters"). Scripts: `tools/characters/`. Results: `game/assets/chars/`. Source: Microsoft Rocketbox (MIT, github.com/microsoft/Microsoft-Rocketbox), adults only, 33 avatars (not 34).

## In the game folder
* `clips.pack.json`: see "Pack state" at the end of this file.
* 33 x `av_<id>.pack.json/.webp`: FIRST build. A better build (closed hair shells at LOD2, relaxed eyelids, cleaner labels, less stretched faces) is finished in `tools/characters/next_avatars/` but was NOT looked at yet. Look at LOD0/1/2 (spots: female_adult_05 seat, male_adult_17 cap, female_adult_06 knee through the dress, female_adult_15 skirt, police_female_01 thigh pouch), then copy over the files in `game/assets/chars/`, run `write_index.py`, delete `next_avatars/`.
* `hero.pack.json`, `hero_c.webp`, `hero_n.webp`: Male_Adult_17, stand-in until the user delivers the main character. To rebuild (relaxed lids, about 0.4 MB smaller normal map).
* `chars.json`: written by `write_index.py`.

## Rebuild
Work folder W (all caches lived in the session scratchpad `chars/`, they are gone with the machine). Python A = with Blender's `bpy` 5.3.1; Python B = numpy, scipy, pillow, shapely, opencv-python-headless.
```
# 1. sources: Assets/Avatars and Assets/Animations of the Rocketbox repository (textures and FBX), outside this repo
A tools/characters/extract_clips.py   <Assets/Animations> W/rawclips      # 37 MB npz, about 95 clips
A tools/characters/extract_avatars.py <Assets/Avatars>    W/rawav         # 8 MB npz + paths of the textures (see its docstring)
mkdir W/mo && cd W/mo && npm i meshoptimizer@1.3.0                        # for the LODs
# 2. clips (about 1 minute), then test with the documented maths
B tools/characters/build_clips.py W/rawclips W/rawav <out dir> --quiet
B tools/characters/check_clips.py W/rawav <out dir>                       # wants "problems: 0"
# 3. avatars (30-60 s each, two processes at most; cache W/surf grows to 1.4 GB, may be deleted) and the hero
B tools/characters/build_avatars.py W/rawav <out>/clips.pack.json <out dir> <ids...> --meshopt W/mo
B tools/characters/build_avatars.py W/rawav <out>/clips.pack.json <out dir> --hero male_adult_17 --meshopt W/mo
B tools/characters/write_index.py game/assets/chars
```
Order matters: clips first, the avatar builder reads the pack. A new main character needs a raw npz, one line in `avatar_labels.LABEL` and `--hero <id>`.

Preview tools are in `tools/characters/preview/` (copied as they were; `pv_common.py` holds the paths of the old scratchpad, set `W` there first): `au.py <names|*> <sheet> [n] [angles] [m|f] ["w=..,h=..,fov=..,at=(x,y,z)"]` draws authored clips in 1-3 s without building the pack (env COLS); `tw.py <m|f> names` prints forearm twist and wrist bend; `phase.py` stride phases; `pks.py` clips from the pack on an avatar; `avs.py` LOD sheets; `herov.py`, `spot2.py` close-ups.

## Clip sources
`pose.py` = authoring kit (docstring lists all channels). New: `path`, `lf2/rf2`, `lhs/rhs` (elbow freedom, `relax`: smooth search over elbow and turn around the pole), `gait` (`clips_gait.py`: mocap walk turned sideways/backwards or put on another tempo), `extra` (more held things -> meta `props`), `points` (mean bone places -> meta `points`).
| file | content | state |
|---|---|---|
| `clips_mocap.py` | 91 mocap clips | delivered |
| `clips_author.py`, `clips_more.py` | 69 clips x 2 sexes | delivered |
| `clips_fight.py` | combat groups B and C (32 clips) + strafe_l, strafe_r, walk_back | in the pack; viewed on the man, on the woman only swing2_1, swing2_2, strafe_l, walk_back |
| `clips_protest.py` | protest items 1-19 and 29 (21 names, `drum_march_walk` included) | in the pack; viewed on the man, on the woman in small pictures (speech_* only on the man) |
| `clips_street.py` | protest items 20-28, 30: link_arms_stand/sit, walk_flag, walk_sign, torch_up, ears, crouch_wet, carried_by_4, carry_limb, carry_limb_r, look_up | written, NEVER run or viewed, not imported by the build |

New clip meta: `hit:[t0,t1]`, `part` (handL/R, elbowR, kneeR, footR, both, head), `cancel`, `path` [[t,x,z]..] (root way, piecewise linear, for dodges and roll), `grip2`, `beats`, `hits` (drum and pot, seconds), `sound` (horn, whistle), `strike:[left,right]` (share of the loop), `dir` (degrees), `lectern` (sizes for speech_*), `hop`, `props` (list, when more than one thing is held: drum + drumsticks, pot + spoon). Beat clips run at 25 fps, 0.96 s or 1.92 s, strong moment at t = 0.

`hit` / `part` / `cancel` (s): jab_l .10-.19 handL .28; cross_r .15-.26 handR .40; hook_l .17-.28 handL .44; hook_r .19-.31 handR .48; uppercut_r .22-.34 handR .52; elbow_r .15-.26 elbowR .40; knee_r .24-.38 kneeR .56; kick_front .30-.42 footR .62; kick_low .23-.34 footR .58; kick_round .31-.43 footR .72; stomp .35-.46 footR .64; headbutt .22-.32 head .46; shove .22-.38 both .56; counter_r .28-.39 handR .54; swing_1 .18-.32 handR .38; swing_2 .12-.28 handR .38; swing_down .25-.39 handR .54; stab .13-.24 handR .32; swing_heavy .46-.61 handR .82; swing2_1 .27-.41 both .50; swing2_2 .13-.30 both .44; swing2_down .35-.50 both .66; swing2_heavy .52-.68 both .94. swing_2 / swing2_2 start where swing_1 / swing2_1 are at their cancel time.

## Open, in this order
1. **Protest drop**: preview `clips_street.py` (man and woman), correct, import it in `build_clips.py` (`collect()`); host_hype: the listening hand is 15 cm away from the ear (use the second hand track `lh2` in frame `head` with `lhm`).
2. **Combat, first drop**: C) throw_low (release about .36, `hit` = [release, release]), throw_2h (starts like `carry`, release about .66). A) jog_strafe_l/r, jog_back (3.2 m/s, source run_neutral_01), crouch_walk, crouch_strafe_l/r, crouch_back (1.3 m/s, source walk_neutral, `drop` .25-.30): one line each with `moving(...)`; meta `hipYaw` still missing. F) aim_pistol, aim_rifle, aim_hip, ready_pistol, ready_rifle, draw .45 s, holster .5, reload_pistol 1.5, reload_rifle 2.1, reload_shell .55 loop, pump .45, throw_grenade 1.0, take_cover, cover_low, peek_l, peek_r (pelvis yaw must stay 0, they are upper body layers).
3. **Combat, second drop**: D) hit_head_l/r/f, hit_gut, hit_back, hit_leg_l/r, stagger_back 1 s, stagger_side, knees_down 1.3, crawl .35 m/s, sit_hurt, hold_arm, dizzy. E) cower, hands_up_walk, kneel_surrender, run_scared 4.6 m/s. G) cpr, bandage, help_up 1.6, drag_body .8 m/s, check_pulse. H) ladder_up .9 m/s, land_roll 1.0 (reuse `_roll`), slide_stop .7, turn_l180, turn_r180 .6.
4. Avatars and hero as described above. Budget of the folder: 16 MB, it now holds 16.15 MB; the new hero normal map saves about 0.4 MB.

## Known faults
* Merged fingers: pointing and flat hands always show the relaxed curled hand. Wrists bend 75-90 degrees for a few frames in swings, shout, escort, cycle, bang_pot.
* dodge_l/r/back: the pushing leg is stretched to its limit (1.00-1.05). Foot sliding along `path` was not measured.
* Loops repeat the first frame at the end (duration = (frames-1)/fps). Every authored clip exists twice: sex 'a' (solved for the man) and 'f'.
* Rendering rules: front faces only, alpha test .35, `uvFlip` true means v runs upwards (use 1-v), hero normal map has a constant blue channel (rebuild z).

## Pack state
`clips.pack.json` was rebuilt on the last day: 339 clips = 229 old ones (numerically unchanged) + 55 new names x 2 sexes: combat groups B and C without the two throws, strafe_l, strafe_r, walk_back, protest items 1-19 and 29. Loops close exactly.
* `check_clips.py` marks 3 clips, not looked into yet: a_drum_march floor -1.5.. -0.0 mm (median -1.1) close 0.00mm seam 2.52 (inner 2.24) <<< LOOP vmax 2.2 ; a_bang_pot floor -2.4.. -0.9 mm (median -1.7) close 0.00mm seam 2.24 (inner 2.04) <<< LOOP vmax 2.7 ; f_bang_pot floor -1.4.. -0.7 mm (median -0.9) close 0.00mm seam 1.48 (inner 1.30) <<< LOOP vmax 1.7 
* It also prints 2.1 m/s of foot sliding for the strafes and 3.0 for walk_back. That is the test, not the clip: it assumes travel along +Z. Move the person with `speed` in the direction `dir` (degrees, + = own left, 180 = back); then 2.1 = 1.5 x 1.41 and 3.0 = 2 x 1.5 cancel out. Teach the test to use `dir`.
* `crowd/moves.js` picks the new beat clips by name; this was not checked in the running game.
