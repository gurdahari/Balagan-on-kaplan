// Fighting: every number and word of it. Change values here; nothing has to be touched in the code.
/** Blows of the bare body, named after their clip.
 *  d damage, k force (0 shakes, 1 pushes, 2 makes stagger, 3 knocks down), at what it is aimed at, rate speed of the motion, push metres per second given to the body,
 *  heavy costs more to block, up impulse upwards when somebody goes down */
export const MOVES = {
  jab_l:     { d:6,  k:0, at:'head',  rate:1.12, push:.9 },
  cross_r:   { d:9,  k:1, at:'head',  rate:1.08, push:1.5 },
  hook_l:    { d:9,  k:1, at:'head',  rate:1.05, push:1.2 },
  hook_r:    { d:11, k:1, at:'head',  rate:1.05, push:1.5 },
  uppercut_r:{ d:14, k:2, at:'head',  rate:1.05, push:1.6, up:26, only:1 },
  elbow_r:   { d:12, k:1, at:'head',  rate:1.08, push:1.2 },
  headbutt:  { d:12, k:2, at:'head',  rate:1.08, push:1.8 },
  knee_r:    { d:13, k:2, at:'belly', rate:1.05, push:1.4, heavy:1 },
  kick_front:{ d:13, k:2, at:'belly', rate:1.08, push:4.2, heavy:1, up:10 },
  kick_low:  { d:8,  k:1, at:'leg',   rate:1.08, push:.8 },
  kick_round:{ d:17, k:2, at:'chest', rate:1.06, push:2.6, heavy:1, up:14 },
  stomp:     { d:12, k:1, at:'lying', rate:1.05, push:.4, heavy:1 },
  shove:     { d:1,  k:2, at:'chest', rate:1.15, push:4.6, heavy:2, soft:1 },
  counter_r: { d:16, k:2, at:'head',  rate:1.15, push:2.6, heavy:2, up:18 },
  // blows with the button held down: the same motions with the whole weight behind them
  heavy_1:   { clip:'hook_r',     d:20, k:2, at:'head', rate:.92, push:3.0, heavy:1, up:16 },
  heavy_2:   { clip:'cross_r',    d:19, k:2, at:'head', rate:.86, push:3.6, heavy:1, up:12 },
  heavy_3:   { clip:'uppercut_r', d:24, k:3, at:'head', rate:.90, push:2.4, heavy:1, up:40, only:1 },
};
/** share of the hit window after which the blow should land, where it is not the middle */
export const LAND = { uppercut_r:.7 };
/** what one press after the other gives; near = somebody stands chest to chest */
export const COMBO = { light:['jab_l','cross_r','hook_l','uppercut_r'], quick:['jab_l','cross_r','hook_l','kick_round'], near:['elbow_r','knee_r','headbutt'], heavy:['heavy_1','heavy_2','heavy_3'], kick:['kick_front','kick_low','kick_round'] };
/** how much a hit counts by the place where it lands */
export const ZONE = { head:1.35, chest:1, belly:1.1, arm:.5, leg:.75, back:1.2 };
/** seconds somebody cannot answer after a hit of force 0..3, seconds the picture holds its breath */
export const STUN = [.26, .42, .80, 1.1], HOLD = [.045, .06, .085, .11];
/** how people give way: first name that exists in the pack is taken. Side = where the blow comes from, seen by the one who gets it */
export const REACT = {
  head:{ f:['hit_head_f','hit_react'], l:['hit_head_l','hit_react'], r:['hit_head_r','hit_react'], b:['hit_back','stumble'] },
  chest:{ f:['hit_react'], l:['hit_react'], r:['hit_react'], b:['hit_back','stumble'] },
  belly:{ f:['hit_gut','hit_react'], l:['hit_gut','hit_react'], r:['hit_gut','hit_react'], b:['hit_back','stumble'] },
  leg:{ f:['hit_leg_l','stumble'], l:['hit_leg_l','stumble'], r:['hit_leg_r','stumble'], b:['hit_leg_r','stumble'] },
  stagger:{ f:['stagger_back','stumble'], l:['stagger_side','stumble'], r:['stagger_side','stumble'], b:['stumble'] },
};
/** health of somebody on the street below which he or she stays down for a while; seconds on the ground; what comes back while lying there */
export const KO = { hp:30, s:[9, 16], back:38 };
/** the person with the controls: share of the damage that arrives, seconds without a hit before health comes back, points per second, up to this share by itself */
export const PLAYER = { armour:.72, wait:8, back:3.2, top:50 };
/** how the people of the street fight; one of the lists is one attack. w = how often, brave = only from this courage on */
export const STREET = [
  { w:4, L:['jab_l','cross_r'] }, { w:3, L:['cross_r'] }, { w:2, L:['jab_l','jab_l','cross_r'] }, { w:3, L:['hook_l','hook_r'] }, { w:2, L:['shove'] }, { w:1.6, L:['kick_front'], brave:.5 }, { w:1.2, L:['kick_low','cross_r'], brave:.5 },
  { w:1, L:['shove','hook_r'], brave:.6 }, { w:.7, L:['headbutt'], brave:.75, near:1 }, { w:.8, L:['jab_l','hook_r','uppercut_r'], brave:.8 },
];
/** sounds as long as the sound system has no events of its own: event -> names in the pack */
export const SND = { 'hit.fist.body':['punch_1','punch_2','punch_3'], 'hit.heavy.body':['punch_2','punch_3'], 'hit.kick.body':['punch_3'], 'hit.block':['punch_1'], 'hit.slam':['body_fall'], 'swing.light':['whoosh_1','whoosh_2'], 'swing.heavy':['whoosh_1','whoosh_2'] };
