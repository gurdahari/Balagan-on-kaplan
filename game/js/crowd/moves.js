// What people in a crowd do. One table for the skinned people nearby and for the small pictures used far away, so both always show the same moment.
// n0 / n1 = pictures per cycle seen from eye level / from above; rate = cycles per second, or per beat when beat = 1; span = part of the clip that makes one cycle.
// The first clip that exists is used; {m,f} = different clips for men and women. The last field: 'r' = only the atlas of a rally has pictures of it, 's' = only the one of the streets, nothing = both.
const M = [
  ['idle',   ['idle_neutral_1'],                          2,1, 0, 0],
  ['idle2',  ['idle_neutral_2'],                          2,1, 0, 0],
  ['listen', ['listen'],                                  1,1, 0, 0, {}, 'r'],
  ['arms',   ['arms_crossed'],                            1,1, 0, 0],
  ['talk',   ['talk_excited'],                            2,1, 0, 0],
  ['chant',  ['chant_fist','chant'],                      4,2, .5, 1, { chant:.5 }, 'r'],
  ['clap',   ['clap_chest', { m:'clap_1', f:'clap_2' }],  2,1, .5, 1, { clap_1:.42, clap_2:.34 }, 'r'],
  ['cheer',  ['chant_both', { m:'cheer_2', f:'wave_2' }], 2,1, .25, 1, {}, 'r'],
  ['sway',   ['sway','wave_2'],                           2,1, .25, 1, {}, 'r'],
  ['film',   ['film'],                                    1,1, 0, 0],
  ['sign',   ['sign_pump','hold_sign'],                   2,1, .5, 1, {}, 'r'],
  ['flag',   ['flag_big','wave_flag'],                    4,2, .25, 1, {}, 'r'],
  ['mega',   ['mega_chant','megaphone'],                  1,1, .25, 1, {}, 'r'],
  ['drum',   ['drum_march','drum'],                       2,1, .25, 1, {}, 'r'],
  ['walk',   ['walk_neutral_1'],                          6,3, 0, 0],
  ['run',    ['run_neutral_1'],                           4,2, 0, 0],
  ['sit',    ['link_arms_sit','sit_ground'],              1,1, 0, 0, {}, 'r'],
  ['lie',    ['lie_road'],                                1,1, 0, 0, {}, 'r'],
  ['hands',  ['hands_up'],                                1,1, 0, 0, {}, 'r'],
  ['cover',  ['cover_nose'],                              1,1, 0, 0, {}, 'r'],
  ['text',   ['phone_text'],                              1,1, 0, 0],
  ['guard',  ['block'],                                   1,1, 0, 0, {}, 'r'],
  ['push',   ['push'],                                    1,1, 0, 0, {}, 'r'],
  ['light',  ['phone_light','film'],                      1,1, .25, 1, {}, 'r'],
  ['jump',   ['jump_chant','chant_fist','chant'],         3,1, .5, 1, { chant:.5 }, 'r'],
  ['clap2',  ['clap_high','cheer_2'],                     2,1, .5, 1, {}, 'r'],
  // with a flag or a sign on the way; the hands of the crowd on a bonnet; those who help, hold the line, link arms or protest against the police (n1 = 0: seen from above the same pictures are used)
  ['walkflag',['walk_flag','walk_neutral_1'],             4,2, 0, 0, {}, 'r'],
  ['walksign',['walk_sign','walk_neutral_1'],             4,2, 0, 0, {}, 'r'],
  ['bang',   ['bang_hood','shout'],                       2,0, 0, 0, {}, 'r'],
  ['kneel',  ['kneel_help','crouch_idle'],                1,0, 0, 0, {}, 'r'],
  ['line',   ['hold_line','guard_idle','block'],          1,1, 0, 0, {}, 'r'],
  ['shield', ['backward_shield','block'],                 1,0, 0, 0, {}, 'r'],
  ['shout',  ['shout'],                                   2,0, 0, 0, {}, 'r'],
  ['boo',    ['boo'],                                     2,0, .25, 1, {}, 'r'],
  ['link',   ['link_arms_stand','arms_crossed'],          1,0, 0, 0, {}, 'r'],
  ['pushline',['push_line','walk_neutral_1'],             4,0, 0, 0, {}, 'r'],
  ['wet',    ['crouch_wet','cover_nose'],                 1,0, 0, 0, {}, 'r'],
  ['ears',   ['ears','cover_nose'],                       1,0, 0, 0, {}, 'r'],
  ['torch',  ['torch_up','hold_sign'],                    1,0, 0, 0, {}, 'r'],
  // a flag or a sign held up without moving it, as long as nobody chants; an adult on somebody's shoulders
  ['hold',   ['flag_up','hold_sign'],                     1,1, 0, 0, {}, 'r'],
  ['ride',   ['on_shoulders','sit_chair'],                2,1, .125, 1, {}, 'r'],
  ['bear',   ['carry_shoulders','arms_crossed'],          1,1, 0, 0, {}, 'r'],
  // on a bench or a wall; with something to eat or to drink in the hand
  ['seat',   ['sit_look','sit_chair'],                    1,1, 0, 0, {}, 'r'],
  ['eat',    ['eat'],                                     1,1, 0, 0, {}, 'r'],
  // the first row of a march with the long banner in both hands; only figures, no pictures
  ['bar',    ['carry','hold_sign'],                       1,0, 0, 0, {}, 'n'],
  ['walkbar',['carry_walk','walk_neutral_1'],             4,0, 0, 0, {}, 'n'],
  // somebody on the stage has made a joke
  ['laugh',  ['laugh','talk_excited'],                    1,1, 0, 0, {}, 'r'],
  // the ordinary streets: on a chair or a bench, runners, people with bags, smokers (js/town)
  ['chair',  ['sit_chair'],                               1,1, 0, 0, {}, 's'],
  ['jog',    ['run_slow','run_neutral_1'],                4,0, 0, 0, {}, 's'],
  ['load',   ['walk_load','walk_bags'],                   4,0, 0, 0, {}, 's'],
  ['smoke',  ['smoke'],                                   1,0, 0, 0, {}, 's'],
];
/** people flee faster than the calm run of the clip */
const RATE = { run:1.32 };
export const MV = Object.fromEntries(M.map((m, i) => [m[0], i])), NMV = 56, AZ = 5;
/** what people nearby do instead of the plain motion: [clip, share, things in the hands, pictures per beat (missing = the clip runs in its own time), part of the clip]. The small pictures far away keep the plain one */
const VAR = {
  idle:[['idle_pockets',.22],['idle_look_around',.16],['drink_idle',.07,[['water_bottle','handR']]],['idle_neutral_4',.12],['fid_look_1',.10],['fid_neck',.05]],
  idle2:[['idle_neutral_3',.25],['idle_backhands',.15],['idle_breathe',.10],['drink',.06,[['coffee_cup','handR']]],['fid_stretch',.04]],
  listen:[['listen_2',.35],['think',.10],['look_up',.06]], arms:[['think',.15],['idle_neutral_5',.20]],
  talk:[['talk_neutral_1',.22],['talk_relaxed',.22],['laugh',.14],['talk_neutral_2',.14],['point',.06]],
  laugh:[['laugh_hard',.18],['clap_1',.16],['point',.08],['talk_excited',.14]], film:[['take_picture',.30],['selfie',.14]], text:[['phone_talk',.36]],
  chant:[['chant_both',.22,null,.25],['shout',.05],['horn_blow',.06,[['vuvuzela','handR']]],['whistle',.06],['bang_pot',.05,[['pot','handL'],['spoon','handR']]]],
  cheer:[['cheer_1',.16],['cheer_3',.14],['cheer_4',.12],['whistle',.12],['wave_1',.10]], clap:[['clap_1',.30,null,.5,.42]], seat:[['sit_relaxed',.40],['sit_phone',.22],['sit_chair',.16]],
};
/** how people near the camera walk while they have a way before them: [clip, share, for whom (1 = under 55, 2 = from 55 on, 3 = with a belly), things in the hands]; whoever is left over walks like the pictures. Clips with a short stride (old people with a stick) would have to trot here */
const PHONE = [['phone','handR']], CUP = [['coffee_cup','handR']], GAIT = {
  m:[['walk_belly',1,3],['walk_neutral_3',.12],['walk_neutral_2',.07],['walk_pockets',.12],['walk_strap',.05],['walk_boots',.08],['walk_swagger',.07,1],['walk_cool_2',.08,1],['walk_phone',.04,1,PHONE],['walk_call',.04,0,PHONE],['walk_coffee',.03,0,CUP],['walk_tired',.04],['walk_angry',.03],['walk_backhands',.22,2],['walk_slow',.13,2],['walk_amble',.10,2]],
  f:[['walk_belly',1,3],['walk_neutral_3',.10],['walk_neutral_2',.10],['walk_neutral_5',.07],['walk_strap',.07],['walk_proud',.07],['walk_heels',.07],['walk_flipflop',.05],['walk_dancer',.04,1],['walk_pockets',.04],['walk_cool',.05,1],['walk_phone',.04,1,PHONE],['walk_call',.04,0,PHONE],['walk_coffee',.04,0,CUP],['walk_tired',.03],['walk_angry',.02],['walk_slow',.20,2],['walk_amble',.14,2]],
};
/** two side by side: hand in hand, arm in arm; the one on the left, the one on the right */
export const PAIR = ['walk_hand_r','walk_hand_l','walk_arm_r','walk_arm_l'];
/** looks up the clips: list of { name, n0, n1, b0, b1, top, rate, beat, v, cpm, m:{c,span}, f:{c,span} }; b0/b1 = number of the first picture, v = speed at which the feet do not slide, cpm = cycles per metre for everything that walks. kind = whose pictures: 'r' rally, 's' street */
export function moves(lib, kind = 'r') {
  const gait = s => GAIT[s].map(([n, p, who = 0, wear]) => ({ c:lib.get(n, s), p, who, wear, span:1 })).filter(q => q.c?.speed && (q.L = q.c.speed*q.c.dur));
  const pair = n => { const q = s => { const c = lib.get(n, s); return { c, L:c.speed*c.dur, span:1, two:true }; }; return lib.get(n, 'm')?.speed && lib.get(n, 'f')?.speed ? { m:q('m'), f:q('f') } : null; };
  let k = 0; const L = M.map(([name, clips, n0, n1, rate, beat, span = {}, only]) => { const get = s => { for (const c of clips) { const n = typeof c === 'string' ? c : c[s], q = lib.get(n, s); if (q) return { c:q, span:span[n] || 1 }; } return { c:lib.get('idle_neutral_1', s), span:1 }; }, m = get('m'), f = get('f'), v = beat ? 0 : m.c.speed || 0; const near = s => (VAR[name] || []).map(([n, p, wear, beats, part]) => ({ c:lib.get(n, s), p, wear, beat:beats || 0, span:part || 1 })).filter(q => q.c); return { name, n0, n1, beat, near:kind === 'r' ? { m:near('m'), f:near('f') } : null, gait:name === 'walk' && kind === 'r' ? { m:gait('m'), f:gait('f'), pair:PAIR.map(pair) } : null, none:only && only !== kind, rate:rate || (RATE[name] || 1)/(m.c.dur*m.span), m, f, v:v*(RATE[name] || 1), cpm:v ? 1/(v*m.c.dur*m.span) : 0 }; });
  for (const q of L) if (!q.none) { q.b0 = k; k += q.n0*AZ; } for (const q of L) if (!q.none) { q.b1 = q.n1 ? k : q.b0; k += q.n1*AZ; q.top = q.n1 || q.n0; } for (const q of L) if (q.none) { const o = L[q.v ? MV.walk : MV.idle]; q.b0 = o.b0; q.b1 = o.b1; q.n0 = o.n0; q.n1 = o.n1; q.top = o.top; } L.cells = k; return L;
}
