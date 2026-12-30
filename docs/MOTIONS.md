# Motions

Written by `tools/characters/motions_doc.py` from the pack, do not edit by hand. State: **pack** = was there, **new** = made after 30 December 13:00, **grown** = made in the game out of another clip (no download), **missing** = not there yet. Every motion exists for men and women. Play: `p.act(name)` whole body, `p.hold(name)` / `p.gesture(name)` arms, `g.way(p, name)` a way of being or a mood (`WAYS`, `MOODS`).

## 1. Ways of walking, running, standing, sitting

Chosen per person by `actors/ways.js` from the table `WAYS` in `game/data/gaits.js` (47 ways of being). They grow in the game out of a clip of the pack and a row of numbers, so they weigh nothing in the download; the first one who needs a motion pays about 3 ms.

| motion | clips | for whom | bodies | seconds | what ends it | state |
|---|---|---|---|---|---|---|
| walking | `walk_aged` `walk_amble` `walk_angry` `walk_arm_lm` `walk_arm_rm` `walk_backache` `walk_balance` `walk_belly` `walk_belly_f` `walk_blind` `walk_boots` `walk_cane` `walk_cold` `walk_creep` `walk_dancer` `walk_flipflop` `walk_folded` `walk_gloomy` `walk_groove` `walk_haul` `walk_haul_l` `walk_heels` `walk_hiker` `walk_hot` `walk_hug_lm` `walk_hug_rm` `walk_hurry` `walk_in_love` `walk_lift_b` `walk_lift_f` `walk_limp` `walk_limp_l` `walk_load` `walk_load_l` `walk_load_r` `walk_model` `walk_pram` `walk_puffed` `walk_rail` `walk_rail_r` `walk_sad` `walk_shy` `walk_support_r` `walk_supported_l` `walk_swagger` `walk_texting` `walk_tipsy` `walk_tired` `walk_tourist` `walk_trolley` `walk_umbrella` `walk_waiter` `walk_wet` | all | 1 |  | loops, until something else begins | grown |
| running | `run_aged` `run_bag` `run_bus` `run_dash` `run_heavy` `run_heels` `run_jogger` `run_panic` `run_scared` | all | 1 | 0.6 | loops, until something else begins | grown, pack |
| standing | `stand_aged` `stand_akimbo` `stand_akimbo_1` `stand_akimbo_1r` `stand_belt` `stand_cane` `stand_cold` `stand_folded` `stand_folded_l` `stand_groove` `stand_haul` `stand_haul_l` `stand_hip` `stand_hip_r` `stand_lift_b` `stand_lift_f` `stand_pram` `stand_proud` `stand_rail` `stand_rail_r` `stand_ready` `stand_shy` `stand_spent` `stand_tap` `stand_tipsy` `stand_trolley` `stand_umbrella` `stand_wide` | all | 1 |  | loops, until something else begins | grown |
| sitting | `sit_ankles` `sit_cane` `sit_chin` `sit_cross` `sit_figure4` `sit_folded` `sit_forward` `sit_jitter` `sit_nap` `sit_prim` `sit_slump` `sit_turned` `sit_wide` | all | 1 |  | loops, until something else begins | grown |
| walks of the pack | `walk_neutral_1` `walk_neutral_2` `walk_neutral_3` `walk_neutral_4` `walk_neutral_5` `walk_fast` `walk_fast_2` `walk_fast_3` `walk_slow` `walk_slow_2` `walk_stroll` `walk_stroll_2` `walk_cool` `walk_cool_2` `walk_proud` `walk_drunk` `walk_old` `walk_injured` `walk_bruised` `walk_back` `walk_bags` `walk_strap` `walk_pockets` `walk_backhands` `walk_phone` `walk_call` `walk_coffee` `walk_leash` `walk_hand_l` `walk_hand_r` | all | 1 | 0.9-2.5 | loops, until something else begins | pack |

## 2. Over and under things

Meta `obstacle` = height and distance of the thing the hands and feet touch, `move`/`path` = way of the root.

| motion | clips | for whom | bodies | seconds | what ends it | state |
|---|---|---|---|---|---|---|
| climb up 1 m | `climb_low` | all | 1 | 1.3 | its own end | new |
| climb up 1.6 m, on to a car roof | `climb_mid` | all | 1 | 1.8 | its own end | new |
| climb up 2 to 2.4 m | `climb_up` | all | 1 | 2.1 | its own end | pack |
| climb down again from 1 m, 2 m | `climb_off` `climb_down` | all | 1 |  | its own end | grown |
| hang | `hang` | all | 1 | 2.8 | loops, until something else begins | new |
| pull up from hanging | `pull_up` | all | 1 | 1.6 | its own end | new |
| hang and shuffle to the left, right | `hang_l` `hang_r` | all | 1 | 1.1 | loops, until something else begins | new, grown |
| drop and roll | `fall_loop` `land_roll` | all | 1 | 1.0 | its own end | pack |
| land | `land` | all | 1 | 0.6 | its own end | pack |
| ladder up, down | `ladder_up` `ladder_down` | all | 1 | 0.7 | loops, until something else begins | pack, grown |
| vault with one hand | `vault` | all | 1 | 1.0 | its own end | pack |
| vault with both hands | `vault_both` | all | 1 | 1.2 | its own end | new |
| slide over a bonnet | `slide_bonnet` | all | 1 | 1.5 | its own end | new |
| step over a chain | `step_over` | all | 1 | 1.5 | its own end | new |
| duck under a barrier | `duck_under` | all | 1 | 2.0 | its own end | new |
| crawl on hands and knees | `crawl_knees` | all | 1 | 1.1 | loops, until something else begins | new |
| crawl, hurt | `crawl` | all | 1 | 1.7 | loops, until something else begins | pack |
| crawl flat | `crawl_flat` | all | 1 | 1.3 | loops, until something else begins | new |
| roll sideways | `roll_side` `roll_side_r` | all | 1 | 1.1 | its own end | new, grown |
| roll forward | `roll` | all | 1 | 0.9 | its own end | pack |
| squeeze through sideways | `squeeze_l` `squeeze_r` | all | 1 | 1.1 | loops, until something else begins | new, grown |
| balance on a wall | `walk_balance` | all | 1 |  | loops, until something else begins | grown |
| swing from a branch | `swing_branch` | all | 1 | 2.1 | loops, until something else begins | new |
| stumble and catch oneself | `stumble` | all | 1 | 1.3 | its own end | pack |
| slip and fall on the back | `slip_fall` | all | 1 | 1.3 | lies: get_up | new |
| trip and fall on the belly | `trip_fall` | all | 1 | 1.2 | lies: get_up_belly | new |
| faint | `faint` | all | 1 | 1.7 | lies: get_up | new |
| get up from the back | `get_up` | all | 1 | 2.4 | its own end | pack |
| get up from the belly | `get_up_belly` | all | 1 | 2.3 | its own end | new |
| get up from the side (from second 0.72 on) | `dive_side` | all | 1 | 2.1 | its own end | pack |
| get up slowly, hurt | `get_up_hurt` | all | 1 | 4.4 | its own end | new |
| lie down on the back, on the belly | `lie_down` `lie_down_belly` | all | 1 |  | lies | grown |
| lie on the back, on the belly | `lie_back` `lie_belly` | all | 1 | 3.6-4.0 | loops, until something else begins | pack, new |

## 3. Blows and holds

Meta `hit` = when it lands, `part` = with what, `cancel` = when the next one may begin. `mate` clips start together with the same `phase`.

| motion | clips | for whom | bodies | seconds | what ends it | state |
|---|---|---|---|---|---|---|
| slap, backhand | `slap` `backhand` `backhand_l` | all | 1 | 0.8 | its own end | pack, new, grown |
| jab, cross | `jab_l` `cross_r` | all | 1 | 0.5 | its own end | pack |
| hook | `hook_l` `hook_r` | all | 1 | 0.6 | its own end | pack |
| uppercut | `uppercut_r` | all | 1 | 0.7 | its own end | pack |
| elbow, knee | `elbow_r` `knee_r` | all | 1 | 0.6-0.8 | its own end | pack |
| low kick, front kick, round kick | `kick_low` `kick_front` `kick_round` | all | 1 | 0.8-1.0 | its own end | pack |
| push with both hands | `shove` | all | 1 | 0.8 | its own end | pack |
| headbutt | `headbutt` | all | 1 | 0.7 | its own end | pack |
| tackle | `tackle` `tackled` | all | 2 | 1.4-2.5 | both lie | new |
| trip somebody | `trip_kick` | all | 1 | 0.9 | its own end | new |
| grab the collar | `collar` `collared` | all | 2 | 3.0 | loops, until something else begins | new |
| arm lock | `arm_lock` `arm_locked` | all | 2 | 3.0 | loops, until something else begins | new |
| hip throw | `hip_throw` `hip_thrown` | all | 2 | 1.7 | the other lies | new |
| drag somebody | `drag_body` `dragged` | all | 2 | 1.5-2.0 | loops, until something else begins | pack |
| blow with a bag from the shoulder | `swing_bag` | all | 1 | 1.1 | its own end | new |
| with a pole | `swing2_1` `swing2_2` `swing2_down` `swing2_heavy` | all | 1 | 0.7-1.3 | its own end | pack |
| with a tray | `swing_tray` | all | 1 | 1.1 | its own end | new |
| kick from the ground | `kick_ground` | all | 1 | 1.1 | lies again | new |
| cover the head | `cover_high` `cower` | all | 1 | 2.4-4.0 | loops, until something else begins | pack |
| dodge | `dodge_l` `dodge_r` `dodge_back` | all | 1 | 0.5 | its own end | pack |
| wind up and miss | `swing_miss` `swing_miss_l` | all | 1 | 1.2 | its own end | new, grown |
| stagger | `stagger_back` `stagger_l` `stagger_r` | all | 1 | 1.0 | its own end | pack |
| hold a hurt arm, rib, knee, head, stomach | `hold_arm` `hurt_rib` `hurt_rib_r` `hurt_knee` `hurt_knee_l` `hurt_head` `hurt_belly` | all | 1 | 3.0-3.6 | loops, until something else begins | pack, new, grown |
| hop on one leg | `hop_leg` `hop_leg_r` | all | 1 | 0.6 | loops, until something else begins | new, grown |

## 4. Two or more people

`mate` = the clip of the other one, `at` = where he stands.

| motion | clips | for whom | bodies | seconds | what ends it | state |
|---|---|---|---|---|---|---|
| arm in arm | `walk_arm_l` `walk_arm_r` | all | 2 | 1.2 | loops, until something else begins | new |
| hand in hand | `walk_hand_l` `walk_hand_r` | all | 2 | 1.2 | loops, until something else begins | pack |
| arm round the shoulder | `walk_hug_l` `walk_hug_r` | all | 2 | 1.2 | loops, until something else begins | new |
| arm on the shoulder, standing | `arm_shoulder` `arm_shoulder_r` | all | 2 | 4.2 | loops, until something else begins | pack, grown |
| pull somebody along | `pull_along` `pulled_along` | all | 2 | 1.0 | loops, until something else begins | new |
| hold somebody back from a fight | `hold_back` `held_back` | all | 2 | 3.2 | loops, until something else begins | new |
| carry somebody together | `carry_limb` `carry_limb_r` `carried_by_4` | all | 5 | 1.4 | loops, until something else begins | pack |
| help somebody up | `help_up` `helped_up` | all | 2 | 1.7 | its own end | pack |
| support a limping friend | `walk_support` `walk_supported` | all | 2 | 1.4 | loops, until something else begins | new |
| on the shoulders | `carry_shoulders` `on_shoulders` | all | 2 | 3.8 | loops, until something else begins | pack |
| hug | `hug` `hug_long` | all | 2 | 2.8-4.8 | its own end | pack |
| hug and turn | `hug_lift` `hug_lifted` | all | 2 | 3.0 | its own end | pack |
| cheek kiss | `cheek_kiss` | all | 2 | 2.0 | its own end | new |
| kiss | `kiss` `kiss_b` | all | 2 | 2.4 | loops, until something else begins | pack |
| whisper in the ear | `whisper` `whispered` | all | 2 | 3.6 | loops, until something else begins | new |
| share headphones | `share_sound_l` `share_sound_r` | all | 2 | 4.0 | loops, until something else begins | new, grown |
| take a selfie in twos and threes | `selfie` `selfie_lean_l` `selfie_lean_r` | all | 3 | 2.4-4.0 | loops, until something else begins | pack, new, grown |
| pass a thing from hand to hand | `give` `give_flyer` `take_hand` | all | 2 | 1.6-5.2 | its own end | pack, new |
| high five, handshake | `high_five` `handshake` | all | 2 | 1.2-2.3 | its own end | pack |

## 5. Small life

| motion | clips | for whom | bodies | seconds | what ends it | state |
|---|---|---|---|---|---|---|
| tie a shoe | `tie_shoe` `tie_shoe_l` | all | 1 | 4.8 | its own end | new, grown |
| look for keys | `search_pockets` | all | 1 | 4.8 | its own end | pack |
| drop and pick up | `drop_thing` `pickup` | all | 1 | 1.3 | its own end | new, pack |
| scratch, yawn, stretch | `fid_scratch` `fid_yawn` `fid_stretch` | all | 1 | 5.0-6.6 | its own end | pack |
| sneeze | `sneeze` | all | 1 | 2.3 | its own end | new |
| fan oneself | `fan_self` | all | 1 | 2.4 | loops, until something else begins | new |
| shade the eyes | `shade_eyes` | all | 1 | 4.4 | loops, until something else begins | new |
| check the watch | `look_watch` | all | 1 | 1.7 | its own end | pack |
| count coins | `count_coins` | all | 1 | 3.0 | loops, until something else begins | new |
| light a cigarette | `light_up` | all | 1 | 2.8 | smoke | new |
| smoke, vape | `smoke` `vape` | all | 1 | 6.0-7.5 | loops, until something else begins | pack, new |
| open, close an umbrella | `open_umbrella` `close_umbrella` | all | 1 | 1.5 | stand_umbrella | new, grown |
| put on, take off a jacket | `jacket_on` `jacket_off` | all | 1 | 3.6 | its own end | new, grown |
| tie the hair | `tie_hair` | women, long hair | 1 | 4.2 | its own end | new |
| talk with the hands: wait a second (fingers together) | `rega` | all | 1 | 1.5 | its own end | pack |
| talk with the hands: more | `g_what` `g_enough` `g_count` `g_chop` `g_me` `g_crazy` `g_tasty` `g_soso` `g_beg` `g_come` `g_there` `g_big` `g_oy` `g_tap` `g_dust` `g_swear` `g_stop` `g_heaven` `g_nod` | all | 1 | 1.2-2.5 | its own end | pack |
| walk backwards while telling a story | `walk_back_tell` | all | 1 | 3.7 | loops, until something else begins | new |
| imitate somebody | `mimic` | all | 1 | 4.2 | its own end | new |
| laugh bent over | `laugh_hard` `laugh_bent` | all | 1 | 3.6-7.0 | loops, until something else begins | pack, new |
| cry | `cry_stand` `cry_sit` | all | 1 | 4.4-4.6 | loops, until something else begins | pack |
| bite the nails | `bite_nails` | all | 1 | 4.0 | loops, until something else begins | new |
| pray | `pray_sway` `pray_bow` | all | 1 | 2.6-3.0 | loops, until something else begins | new |
| stretch before a run | `stretch_leg` `stretch_leg_l` `stretch_side` | all | 1 | 4.6-5.2 | its own end | new, grown |
| dance | `dance_neutral` `dance_cool` `dance_aggressive` `hora_l` `hora_r` `dance_mizrahi` `dance_techno` `dance_slow` `dance_jump` `dance_old` | all | 1 | 1.0-6.9 | loops, until something else begins | pack, new |

## 6. Habits of the street

Who does it, where and how often: `HABITS` in `game/data/habits.js`, played by `actors/habits.js`; the places are measured from the colliders. `kerb` = distance of the edge and depth of the road, `back` = side of the car behind the start, `seat` = height of the wall and distance of its edge.

| motion | clips | for whom | bodies | seconds | what ends it | state |
|---|---|---|---|---|---|---|
| sit down on the kerb, get up | `kerb_down` `sit_kerb` `kerb_up` | young and tired | 1 | 2.2-5.0 | its own end | new |
| hop on to a low wall, sit, down | `hop_up` `sit_wall` `hop_down` | not the old | 1 | 1.3-4.0 | its own end | new |
| lean on a parked car | `lean_in` `lean_car` `lean_out` | all | 1 | 1.1-6.0 | its own end | new |
| step over a sleeping dog | `step_dog` | not the old, not in heels | 1 | 1.7 | its own end | new |
| pull a trolley up the kerb | `trolley_kerb` | suitcase or market trolley | 1 | 1.9 | its own end | new |
| a hand on the rail | `walk_rail` `walk_rail_r` | old, limping, tipsy | 1 |  | the end of the rail | grown |
| sideways through a narrow gap | `squeeze_l` `squeeze_r` | all | 1 | 1.1 | the other side | new, grown |
| carry a mattress, a door or a painting in pairs | `walk_haul` `stand_haul` | the tie `movers` | 2 |  | loops, until something else begins | grown |
| carry a sofa in pairs | `walk_lift_f` `walk_lift_b` `stand_lift_f` `stand_lift_b` | the tie `movers` | 2 |  | loops, until something else begins | grown |
| push an old pram full of shopping | `walk_pram` `stand_pram` | the way `pram` | 1 |  | loops, until something else begins | grown |
| walk and stand to the music in the headphones | `walk_groove` `stand_groove` | the way `music` | 1 |  | loops, until something else begins | grown |
| jump over a puddle | `leap_puddle` | not the old | 1 | 1.6 | its own end | new |
| wave down a taxi or a bus | `hail` | all | 1 | 3.4 | its own end | new |
| jog on the spot at the red light | `jog_spot` | runners | 1 | 0.7 | loops, until something else begins | new |
| check the hair in a car window | `primp` | all | 1 | 5.2 | its own end | new |
| look into a shop window | `peer_in` | all | 1 | 4.6 | its own end | new |
| over a fence or a low wall | `step_over` `vault` `vault_both` `climb_over` `climb_over_2` | by `ABLE`: slim, plain, in love, drunk | 1 | 1.0-2.2 | its own end | new, pack |

## Everything else in the pack

`aim` `aim_hip` `aim_one` `aim_pistol` `aim_rifle` `air_guitar` `argue` `arms_crossed` `backward_shield` `bag_idle` `bag_listen` `bag_talk` `bandage` `bang_hood` `bang_pot` `block` `block_hit` `boo` `brace` `camera_shoulder` `carry` `carry_walk` `chant` `chant_both` `chant_fist` `check_pulse` `cheer_1` `cheer_2` `cheer_3` `cheer_4` `cheer_5` `clap_1` `clap_2` `clap_chest` `clap_high` `comfort` `counter_r` `cover_low` `cover_nose` `cpr` `crouch_back` `crouch_idle` `crouch_strafe_l` `crouch_strafe_r` `crouch_walk` `crouch_wet` `cuffed` `cuffed_walk` `cycle` `dizzy` `door_open` `draw` `drink` `drink_idle` `drive` `drive_turn_l` `drive_turn_r` `drum` `drum_march` `drum_march_walk` `ears` `eat` `escort_l` `escort_r` `facepalm` `fall_back` `fid_face` `fid_hair` `fid_leg` `fid_leg2` `fid_look_1` `fid_look_2` `fid_neck` `fid_shift` `fid_shrug` `fid_shrug_2` `fid_think` `film` `flag_big` `flag_small` `flag_up` `guard_idle` `guitar` `hands_mouth` `hands_up` `hands_up_walk` `hit_back` `hit_gut` `hit_head_f` `hit_head_l` `hit_head_r` `hit_leg_l` `hit_leg_r` `hit_react` `hold_1h` `hold_2h` `hold_line` `hold_sign` `holster` `horn_blow` `host_hype` `idle_angry` `idle_angry_2` `idle_backhands` `idle_bags` `idle_breathe` `idle_look_around` `idle_neutral_1` `idle_neutral_2` `idle_neutral_3` `idle_neutral_4` `idle_neutral_5` `idle_pockets` `idle_waiting` `jog_back` `jog_strafe_l` `jog_strafe_r` `jump_chant` `jump_start` `kick` `kneel_down` `kneel_help` `kneel_hurt` `kneel_surrender` `knees_down` `laugh` `laugh_low` `lean_rail` `lean_wall` `lie_road` `link_arms_sit` `link_arms_stand` `listen` `listen_2` `listen_3` `listen_4` `listen_angry` `listen_excited` `listen_no` `listen_sad` `look_up` `map_look` `mega_chant` `megaphone` `mic_offer` `mic_talk` `peek_l` `peek_r` `pet` `phone_light` `phone_listen` `phone_talk` `phone_text` `point` `propose` `propose_down` `pump` `punch_l` `punch_r` `push` `push_cart` `push_idle` `push_line` `read_book` `ready_pistol` `ready_rifle` `reload_pistol` `reload_rifle` `reload_shell` `repair` `ride` `ride_stand` `run_fast` `run_injured` `run_neutral_1` `run_neutral_2` `run_slow` `sell_call` `shake_head` `shout` `shrug` `sign_pump` `sit_chair` `sit_chess` `sit_coffee` `sit_darbuka` `sit_down` `sit_eat` `sit_ground` `sit_hurt` `sit_look` `sit_phone` `sit_relaxed` `sit_table` `sit_table_look` `sit_think` `sleep_side` `slide_stop` `sneak` `speech_calm` `speech_fire` `speech_wave` `spray` `stab` `stand_up` `step_up` `stomp` `stop_hand` `strafe_l` `strafe_r` `sway` `sweep` `swing_1` `swing_2` `swing_down` `swing_heavy` `take_cover` `take_picture` `talk_angry` `talk_angry_2` `talk_cool` `talk_excited` `talk_excited_2` `talk_left` `talk_nervous` `talk_neutral_1` `talk_neutral_2` `talk_neutral_3` `talk_neutral_4` `talk_neutral_5` `talk_relaxed` `talk_relaxed_2` `talk_right` `talk_sad` `talk_stressed` `talk_sure` `talk_sure_2` `think` `throw` `throw_2h` `throw_drink` `throw_grenade` `throw_low` `torch_up` `tug` `turn_l180` `turn_r180` `use` `walk_flag` `walk_sign` `wave_1` `wave_2` `wave_flag` `wave_off` `whistle` `wipe_face` `work_counter` `work_mid` `work_table`
