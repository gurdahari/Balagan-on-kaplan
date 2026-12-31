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
  trip:      { clip:'trip_kick', d:5, k:1, at:'leg', rate:1.1, push:.4 },
  // blows with the button held down: the same motions with the whole weight behind them
  heavy_1:   { clip:'hook_r',     d:20, k:2, at:'head', rate:.92, push:3.0, heavy:1, up:16 },
  heavy_2:   { clip:'cross_r',    d:19, k:2, at:'head', rate:.86, push:3.6, heavy:1, up:12 },
  heavy_3:   { clip:'uppercut_r', d:24, k:3, at:'head', rate:.90, push:2.4, heavy:1, up:40, only:1 },
  // with something in the hand (w = the thing strikes, its own strength counts too); wide = how many one swing can hit
  swing_1:    { w:1, d:9,  k:1, at:'head',  rate:1.08, push:1.6 },
  swing_2:    { w:1, d:9,  k:1, at:'head',  rate:1.08, push:1.6 },
  swing_down: { w:1, d:13, k:2, at:'head',  rate:1.05, push:1.4, heavy:1 },
  swing_heavy:{ w:1, d:19, k:2, at:'head',  rate:1.05, push:3.0, heavy:2, up:14 },
  stab:       { w:1, d:15, k:1, at:'chest', rate:1.02, push:.8 },
  swing2_1:   { w:1, d:10, k:2, at:'chest', rate:1.06, push:2.4, heavy:1, wide:2, up:10 },
  swing2_2:   { w:1, d:10, k:2, at:'chest', rate:1.06, push:2.4, heavy:1, wide:2, up:10 },
  swing2_down:{ w:1, d:15, k:2, at:'head',  rate:1.05, push:1.6, heavy:2 },
  swing2_heavy:{ w:1, d:20, k:3, at:'chest', rate:1.05, push:3.8, heavy:3, wide:3, up:22 },
};
/** share of the hit window after which the blow should land, where it is not the middle */
export const LAND = { uppercut_r:.7 };
/** what one press after the other gives; near = somebody stands chest to chest */
export const COMBO = { light:['jab_l','cross_r','hook_l','uppercut_r'], quick:['jab_l','cross_r','hook_l','kick_round'], near:['elbow_r','knee_r','headbutt'], heavy:['heavy_1','heavy_2','heavy_3'], kick:['kick_front','kick_low','kick_round'] };
/** the same for things in the hand: one hand, two hands, a blade */
export const ARMED = { 1:{ light:['swing_1','swing_2','swing_1','swing_down'], heavy:'swing_heavy' }, 2:{ light:['swing2_1','swing2_2','swing2_down'], heavy:'swing2_heavy' }, blade:{ light:['stab','swing_1','stab','swing_2'], heavy:'stab' } };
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
  stagger:{ f:['stagger_back','stumble'], l:['stagger_r','stumble'], r:['stagger_l','stumble'], b:['stumble'] },
};
/** health of somebody on the street below which he or she stays down for a while; seconds on the ground; what comes back while lying there */
export const KO = { hp:30, s:[9, 16], back:38, wake:{ fist:1, throw:.9, bat:.55, fall:.8 } }; // below hp out cold for s seconds; share of those who come round by themselves, the others need the ambulance
/** the person with the controls: share of the damage that arrives, seconds without a hit before health comes back, points per second, up to this share by itself */
export const PLAYER = { armour:.5, wait:3, back:16, top:100 }; // the hero: share of a blow he feels, seconds without a blow until he heals, points a second, up to where (the owner, 30 Dec 2026: he has to be himself again quickly)
/** Cover: metres within which the key finds one (and as many more per m/s of the run), distance of the body from low and from high things, lowest height that hides anybody, height up to which one shoots over it and from which one can stand behind it,
 *  speed along it (low, high), on the way into it, out of it to aim and back; seconds of pulling away until he lets go; how much wider blind shots fly */
export const COVER = { reach:3.6, run:.55, off:[.45, .30], min:.62, over:1.42, high:1.62, v:[2.1, 2.5], go:5.8, out:4.2, let:.20, blind:3.2, far:8 };
/** Quick moves with a gun in the hand. rate of the clip, len metres on the way, cancel = second of the clip from which something new may begin, inv = as long nobody hits him with a fist */
export const QUICK = {
  roll: { clip:'roll', rate:1.26, len:2.3, cancel:.74, inv:.6 },
  dive: { clip:'dive_side', rate:1.22, len:2.35, cancel:1.18, inv:.5, hold:.84 },
  slide:{ clip:'slide_knees', rate:1, len:3.0, dur:.78, cancel:.5, inv:.3 },
};
/** Focus: seconds the meter holds, speed of the world and of the hero while it lasts, what fills it (a hit, somebody out, a bullet that passes close), from how much on it can be used, how much there is at the beginning */
export const FOCUS = { max:4, world:1/3, me:.82, hit:.32, out:.9, near:.35, from:.5, first:2 };
/** how hard the fights are (settings). pause = longer wait between two attacks, slow = share of the speed with which the others wind up, skill = how often they cover and dodge, turns = how many attack at the same time,
 *  power = what a blow of the player counts, stun = how long the player is shaken, grip = how quickly he gets out of a hold, me = PLAYER of this level,
 *  aim = soft help with a gun: a line that passes an opponent within so many metres (and as many more per metre of distance) goes to him, speed of the view while it passes over him, how far (radians) it turns to him when the gun comes up */
export const LEVEL = {
  easy:  { pause:1.9, slow:.30, skill:.55, turns:1, power:1.05, warn:2.2, stun:.55, grip:1.35, aim:[.42, .040, .55, .32], me:{ armour:.5, wait:3, back:16, top:100 } },
  normal:{ pause:1.15, slow:.40, skill:.85, turns:2, power:1, warn:1.2, stun:.85, grip:1.1, aim:[.16, .014, .78, .14], me:{ armour:.75, wait:6, back:7, top:80 } },
  hard:  { pause:.8, slow:.55, skill:1.2, turns:3, power:.9, warn:.6, stun:1.1, grip:.75, aim:null, me:{ armour:1, wait:10, back:3, top:50 } },
};
/** how the people of the street fight; one of the lists is one attack. w = how often, brave = only from this courage on */
export const STREET = [
  { w:4, L:['jab_l','cross_r'] }, { w:3, L:['cross_r'] }, { w:2, L:['jab_l','jab_l','cross_r'] }, { w:3, L:['hook_l','hook_r'] }, { w:2, L:['shove'] }, { w:1.6, L:['kick_front'], brave:.5 }, { w:1.2, L:['kick_low','cross_r'], brave:.5 },
  { w:1, L:['shove','hook_r'], brave:.6 }, { w:1.3, L:['grab'], brave:.45 }, { w:.35, L:['tackle'], brave:.8 }, { w:.7, L:['headbutt'], brave:.75, near:1 }, { w:.8, L:['jab_l','hook_r','uppercut_r'], brave:.8 },
];
/** sounds as long as the sound system has no events of its own: event -> names in the pack */
export const SND = { 'hit.fist.body':['punch_1','punch_2','punch_3'], 'hit.heavy.body':['punch_2','punch_3'], 'hit.kick.body':['punch_3'], 'hit.block':['punch_1'], 'hit.slam':['body_fall'], 'swing.light':['whoosh_1','whoosh_2'], 'swing.heavy':['whoosh_1','whoosh_2'] };
/** Things for the hand. slot of the weapon wheel; hand 1 = one hand, 2 = both on the grip, b = between both palms, h = hangs from the hand; d = how hard it hits, k = added force, life = hits it stands (into = what is left);
 *  mat = material (sound of falling), snd = sound of hitting; keep = goes into the bag or on the back when the hand takes something else, all others are put down; fly = metres per second when thrown; blade = cuts */
export const ITEMS = {
  bat:{ he:'אלת בייסבול', en:'Baseball bat', slot:'melee', hand:2, d:1.9, k:1, life:80, mat:'wood', snd:'bat', keep:1 },
  pipe:{ he:'צינור ברזל', en:'Iron pipe', slot:'melee', hand:2, d:2.0, k:1, mat:'metal', snd:'pipe', keep:1 },
  plank:{ he:'קרש', en:'Plank', slot:'melee', hand:2, d:1.7, k:1, life:7, mat:'wood', snd:'stick' },
  golf_club:{ he:'מקל גולף', en:'Golf club', slot:'melee', hand:2, d:1.6, k:0, life:16, mat:'metal', snd:'pipe', keep:1 },
  broom_club:{ he:'מטאטא', en:'Broom', slot:'melee', hand:2, d:1.1, k:0, life:9, mat:'wood', snd:'stick' },
  guitar_club:{ he:'גיטרה', en:'Guitar', slot:'melee', hand:2, d:1.7, k:1, life:3, mat:'wood', snd:'chair' },
  skateboard:{ he:'סקייטבורד', en:'Skateboard', slot:'melee', hand:2, d:1.7, k:1, life:30, mat:'wood', snd:'stick' },
  crowbar:{ he:'לום', en:'Crowbar', slot:'melee', hand:2, d:2.1, k:1, mat:'metal', snd:'pipe', keep:1 },
  chair_plastic:{ he:'כיסא כתר', en:'Plastic chair', slot:'melee', hand:2, d:1.2, k:1, life:7, mat:'plastic', snd:'chair', fly:9 },
  chair_cafe:{ he:'כיסא של בית קפה', en:'Café chair', slot:'melee', hand:2, d:1.7, k:1, life:12, mat:'metal', snd:'chair', fly:8.5 },
  stool:{ he:'שרפרף', en:'Stool', slot:'melee', hand:2, d:1.6, k:1, life:10, mat:'wood', snd:'chair', fly:9 },
  table_round:{ he:'שולחן בית קפה', en:'Café table', slot:'melee', hand:2, d:2.0, k:1, life:14, mat:'metal', snd:'chair', fly:7 },
  sandwich_board:{ he:'שלט תפריט', en:'Menu board', slot:'melee', hand:2, d:1.7, k:1, life:7, mat:'wood', snd:'sign', fly:7.5 },
  barrier:{ he:'מחסום', en:'Barrier', slot:'melee', hand:2, d:1.8, k:1, life:12, mat:'metal', snd:'sign', fly:7 },
  fire_extinguisher_club:{ he:'מטף', en:'Fire extinguisher', slot:'melee', hand:2, d:2.4, k:1, mat:'metal', snd:'pipe', fly:8 },
  wrench:{ he:'מפתח שוודי', en:'Wrench', slot:'melee', hand:1, d:1.6, k:0, mat:'metal', snd:'pipe', keep:1, fly:14 },
  hammer:{ he:'פטיש', en:'Hammer', slot:'melee', hand:1, d:1.9, k:1, mat:'metal', snd:'pipe', keep:1, fly:13 },
  frying_pan:{ he:'מחבת', en:'Frying pan', slot:'melee', hand:1, d:1.7, k:1, mat:'metal', snd:'pan', keep:1, fly:12 },
  matkot:{ he:'מטקה', en:'Matkot bat', slot:'melee', hand:1, d:1.1, k:0, life:14, mat:'wood', snd:'stick', keep:1, fly:14 },
  cane_club:{ he:'מקל הליכה', en:'Walking stick', slot:'melee', hand:1, d:1.2, k:0, life:14, mat:'wood', snd:'stick' },
  umbrella_closed:{ he:'מטרייה', en:'Umbrella', slot:'melee', hand:1, d:.9, k:0, life:9, mat:'plastic', snd:'stick' },
  baton:{ he:'אלה', en:'Baton', slot:'melee', hand:1, d:1.5, k:1, mat:'plastic', snd:'stick', keep:1 },
  flashlight:{ he:'פנס', en:'Torch', slot:'melee', hand:1, d:1.3, k:0, mat:'metal', snd:'pipe', keep:1 },
  kitchen_knife:{ he:'סכין מטבח', en:'Kitchen knife', slot:'melee', hand:1, blade:1, d:1.9, k:0, mat:'metal', snd:'stick', keep:1, fly:13 },
  broken_bottle:{ he:'בקבוק שבור', en:'Broken bottle', slot:'melee', hand:1, blade:1, d:1.5, k:0, life:6, mat:'glass', c:[.30,.24,.10], snd:'bottle', fly:13 },
  beer_bottle_club:{ he:'בקבוק בירה', en:'Beer bottle', slot:'throw', hand:1, d:1.7, k:1, life:1, into:'broken_bottle', mat:'glass', c:[.34,.19,.06], snd:'bottle', fly:15, stack:3 },
  beer_green_club:{ he:'בקבוק בירה', en:'Beer bottle', slot:'throw', hand:1, d:1.7, k:1, life:1, into:'broken_bottle', mat:'glass', c:[.14,.33,.12], snd:'bottle', fly:15, stack:3 },
  wine_bottle_club:{ he:'בקבוק יין', en:'Wine bottle', slot:'throw', hand:1, d:2.0, k:1, life:2, into:'broken_bottle', mat:'glass', c:[.09,.19,.09], snd:'bottle', fly:14, stack:2 },
  arak_bottle_club:{ he:'בקבוק ערק', en:'Bottle of arak', slot:'throw', hand:1, d:2.0, k:1, life:2, into:'broken_bottle', mat:'glass', snd:'bottle', fly:14, stack:2 },
  stone:{ he:'אבן', en:'Stone', slot:'throw', hand:1, d:1.5, k:0, mat:'stone', snd:'stick', fly:16, stack:5, short:1 },
  brick:{ he:'לבנה', en:'Brick', slot:'throw', hand:1, d:1.9, k:1, mat:'stone', snd:'stick', fly:12.5, stack:3, short:1 },
  can:{ he:'פחית', en:'Can', slot:'throw', hand:1, d:.7, k:0, life:3, mat:'metal', snd:'stick', fly:16, stack:4, short:1, wet:1 },
  water_bottle:{ he:'בקבוק מים', en:'Water bottle', slot:'throw', hand:1, d:.8, k:0, life:6, mat:'plastic', snd:'stick', fly:15, stack:3, short:1, wet:1 },
  soda_bottle:{ he:'בקבוק קולה גדול', en:'Large bottle of cola', slot:'throw', hand:1, d:1.1, k:1, life:6, mat:'plastic', snd:'stick', fly:12, stack:2, short:1, wet:1 },
  tumbler:{ he:'כוס זכוכית', en:'Glass', slot:'throw', hand:1, d:1.1, k:0, life:1, mat:'glass', snd:'bottle', fly:15, stack:3, short:1 },
  mug:{ he:'ספל', en:'Mug', slot:'throw', hand:1, d:1.1, k:0, life:2, mat:'glass', c:[.80,.78,.74], snd:'bottle', fly:15, stack:3, short:1 },
  coffee_cup:{ he:'הפוך לקחת', en:'Coffee to go', slot:'throw', hand:1, d:.4, k:0, life:1, mat:'plastic', snd:'stick', fly:12, stack:2, short:1, wet:1 },
  juice_cup:{ he:'מיץ בכוס', en:'Cup of juice', slot:'throw', hand:1, d:.4, k:0, life:1, mat:'plastic', snd:'stick', fly:12, stack:2, short:1, wet:1 },
  cone:{ he:'קונוס', en:'Traffic cone', slot:'throw', hand:1, d:1, k:1, life:20, mat:'plastic', snd:'chair', fly:10 },
  bin_lid:{ he:'מכסה של פח', en:'Bin lid', slot:'throw', hand:1, d:1.2, k:1, life:30, mat:'metal', snd:'pan', fly:13 },
  crate:{ he:'ארגז', en:'Crate', slot:'throw', hand:'b', d:1.2, k:1, life:6, mat:'plastic', snd:'chair', fly:10 },
  box_card:{ he:'קרטון', en:'Cardboard box', slot:'throw', hand:'b', d:.6, k:1, life:4, mat:'plastic', snd:'chair', fly:9 },
  parcel:{ he:'חבילה', en:'Parcel', slot:'throw', hand:'b', d:.6, k:0, life:5, mat:'plastic', snd:'chair', fly:11 },
  tyre:{ he:'צמיג', en:'Tyre', slot:'throw', hand:'b', d:1.4, k:2, mat:'plastic', snd:'chair', fly:8 },
  flowerpot:{ he:'עציץ', en:'Flower pot', slot:'throw', hand:'b', d:1.8, k:2, life:1, mat:'glass', c:[.52,.26,.16], snd:'bottle', fly:9 },
  gun_case:{ he:'מזוודה קטנה נעולה', en:'Small locked case', slot:'throw', hand:1, d:8, k:1, life:20, mat:'plastic', snd:'chair', fly:9 },
  trash_bag:{ he:'שקית זבל', en:'Bin bag', slot:'throw', hand:1, d:.7, k:1, life:4, mat:'plastic', snd:'chair', fly:9 },
  gas_bottle:{ he:'בלון גז', en:'Gas bottle', slot:'throw', hand:1, d:2.2, k:2, mat:'metal', snd:'pipe', fly:6.5 },
  jerrycan:{ he:'ג׳ריקן מים', en:'Water canister', slot:'throw', hand:1, d:1.6, k:2, mat:'plastic', snd:'chair', fly:7 },
  // guns: no names, no brands. d = damage of one hit, gap = seconds between two shots, mag = rounds in it, max = rounds one can carry, spr = spread in radians calm | after long fire, up = how far the barrel jumps, e = energy in joule for walls and sheet metal,
  // far = full damage up to | falls until | what is left; pel = pellets of a shot; auto = fires as long as the button is held; pierce = goes through a body; rel = motion of loading; calm = no panic, no police (a toy)
  pistol:{ he:'אקדח', en:'Pistol', slot:'pistol', hand:1, gun:1, mat:'metal', d:27, k:1, gap:.17, mag:15, max:90, spr:[.007,.05], up:.017, e:500, far:[16,70,.45], snd:'gun.pistol', rel:'reload_pistol', clip:'mag_pistol' },
  revolver:{ he:'אקדח תופי', en:'Revolver', slot:'pistol', hand:1, gun:1, mat:'metal', d:50, k:2, gap:.42, mag:6, max:36, spr:[.006,.05], up:.036, e:850, far:[20,80,.5], snd:'gun.pistol', rel:'reload_pistol', loud:1.2 },
  smg:{ he:'תת מקלע', en:'Submachine gun', slot:'smg', hand:2, gun:1, mat:'metal', d:16, k:0, gap:.074, mag:30, max:180, auto:1, spr:[.013,.075], up:.0085, e:450, far:[12,55,.4], snd:'gun.smg', rel:'reload_rifle', clip:'mag_pistol' },
  shotgun:{ he:'רובה ציד', en:'Shotgun', slot:'shotgun', hand:2, gun:1, mat:'metal', d:11, k:2, pel:8, gap:.86, mag:6, max:36, spr:[.045,.065], up:.05, e:200, far:[6,30,.12], snd:'gun.shotgun', rel:'reload_shell', shell:1, pump:1 },
  rifle:{ he:'רובה סער', en:'Assault rifle', slot:'rifle', hand:2, gun:1, mat:'metal', d:30, k:1, gap:.096, mag:30, max:150, auto:1, spr:[.005,.055], up:.0125, e:1800, far:[45,150,.6], snd:'gun.rifle', rel:'reload_rifle', clip:'mag_rifle', pierce:1 },
  marksman:{ he:'רובה צלפים', en:'Marksman rifle', slot:'rifle', hand:2, gun:1, mat:'metal', d:96, k:3, gap:1.05, mag:8, max:32, spr:[.0012,.08], up:.042, e:3000, far:[120,320,.9], snd:'gun.marksman', rel:'reload_rifle', clip:'mag_rifle', pierce:1, zoom:12 },
  taser:{ he:'טייזר', en:'Taser', slot:'special', hand:1, gun:1, mat:'gun', kind:'zap', d:5, k:3, gap:1.7, mag:1, max:12, spr:[.004,.02], up:.01, e:0, far:[9,9,1], snd:'gun.gas', rel:'reload_pistol', look:'melee' },
  pepper_spray:{ he:'גז פלפל', en:'Pepper spray', slot:'special', hand:1, gun:1, mat:'metal', kind:'spray', d:1, k:0, gap:.12, mag:60, max:120, auto:1, spr:[.05,.05], up:0, e:0, far:[3.6,3.6,1], rel:'reload_pistol', look:'melee' },
  paintgun:{ he:'רובה פיינטבול', en:'Paintball gun', slot:'special', hand:2, gun:1, mat:'plastic', kind:'paint', d:1.5, k:0, gap:.11, mag:40, max:200, auto:1, spr:[.012,.04], up:.003, e:12, far:[60,60,1], snd:'gun.silenced', rel:'reload_rifle', look:'toy' },
  water_gun:{ he:'אקדח מים', en:'Water gun', slot:'special', hand:1, gun:1, mat:'plastic', kind:'water', d:0, k:0, gap:.07, mag:70, max:0, free:1, auto:1, spr:[.012,.02], up:0, e:0, far:[9,9,1], rel:'reload_pistol', look:'toy' },
  flaregun:{ he:'אקדח זיקוקים', en:'Flare gun', slot:'special', hand:1, gun:1, mat:'plastic', kind:'flare', d:0, k:0, gap:1.1, mag:1, max:6, spr:[.01,.02], up:.02, e:0, far:[120,120,1], snd:'gun.gas', rel:'reload_pistol', look:'toy' },
};
/** names under which the same thing stands about or is held by people -> what it is in the hand of somebody who fights */
export const AS = { beer_bottle:'beer_bottle_club', beer_green:'beer_green_club', wine_bottle:'wine_bottle_club', arak_bottle:'arak_bottle_club', broom:'broom_club', cane:'cane_club', guitar:'guitar_club', fire_extinguisher:'fire_extinguisher_club' };
/** street furniture that can be lifted: kind of data in breakables.js -> thing, colour that is taken over */
export const LIFT = { chairP:'chair_plastic', chairA:'chair_cafe', chairW:'chair_cafe', stool:'stool', tblR:'table_round', menu:'sandwich_board' };
/** what lies about: place -> [thing, how often] */
export const LITTER = { bin:[['beer_bottle',3], ['beer_green',2], ['can',3], ['water_bottle',2], ['wine_bottle',.6]], greenbin:[['wine_bottle',2], ['beer_bottle',2], ['crate',1.4], ['box_card',2], ['trash_bag',2], ['plank',.6], ['chair_plastic',.5], ['broom',.4]], bench:[['can',2], ['beer_green',2], ['water_bottle',1.5], ['coffee_cup',2]], site:[['brick',4], ['plank',2.4], ['pipe',1.6], ['stone',2], ['cone',2], ['hammer',.4], ['crowbar',.35], ['wrench',.3]] };
/** words on the glass */
/** what the keys do in a fight, and which ones: letters beside W A S D, the left hand for those who walk with the arrows, a gamepad */
export const KEYS = {
  letters:{ hit:'J', kick:'K', guard:'L', dodge:'U', grab:'I', reload:'R', holster:'H', drop:'G', crouch:'X', cover:'Q', focus:'F', aimnext:'E', shoulder:'C', jump:'␣', run:'⇧' }, arrows:{ hit:'A', kick:'S', guard:'D', dodge:'W', grab:'Q', reload:'R', holster:'H', drop:'G', crouch:'X', cover:'Q', focus:'F', aimnext:'E', shoulder:'C', jump:'␣', run:'⇧' }, pad:{ hit:'RT', kick:'B', guard:'LT', dodge:'A', grab:'X', reload:'X', holster:'RB', drop:'▶', crouch:'L3', cover:'B', focus:'Y', aimnext:'◀', shoulder:'R3', jump:'A', run:'A' },
  hit:{ he:'מכה, החזקה = חזקה', en:'hit, hold = heavy' }, kick:{ he:'בעיטה', en:'kick' }, guard:{ he:'הגנה', en:'guard' }, dodge:{ he:'התחמקות', en:'dodge' }, grab:{ he:'תפיסה', en:'grab' },
  free:{ he:'להשתחרר, שוב ושוב', en:'break free, again and again' }, knee:{ he:'ברך או מרפק', en:'knee or elbow' }, fling:{ he:'הטלה, עם כיוון', en:'throw, with a direction' }, lock:{ he:'יד מאחורי הגב', en:'arm lock' }, let:{ he:'לעזוב', en:'let go' }, floor:{ he:'לרצפה', en:'to the ground' },
  shoot:{ he:'ירי', en:'shoot' }, spray:{ he:'להתיז', en:'spray' }, aim:{ he:'כיוון', en:'aim' }, load:{ he:'טעינה', en:'reload' }, away:{ he:'להחביא', en:'put away' }, drop:{ he:'לזרוק', en:'drop it' }, hands:{ he:'לזרוק ולהרים ידיים', en:'drop it, hands up' },
  hide:{ he:'לקפוץ למחסה', en:'into cover' }, peep:{ he:'להציץ ולכוון', en:'look out and aim' }, blindly:{ he:'ירי בלי להציץ', en:'shoot without looking' }, over:{ he:'לקפוץ מעל', en:'over it' }, dash:{ he:'לזנק הלאה', en:'dash on' }, leave:{ he:'לצאת מהמחסה', en:'leave cover' },
  roll:{ he:'גלגול, הצידה = צלילה', en:'roll, sideways = dive' }, slide:{ he:'החלקה תוך כדי ריצה', en:'slide while running' }, slow:{ he:'זמן איטי', en:'slow time' }, next:{ he:'לכוון אל הבא בתור', en:'next one' }, side:{ he:'כתף שנייה', en:'other shoulder' },
};
export const TXT = { grab:{ he:'להרים: {n}', en:'Pick up: {n}' }, fists:{ he:'ידיים', en:'Bare hands' }, slots:{ fists:{ he:'ידיים', en:'Hands' }, melee:{ he:'להכות', en:'To hit' }, throw:{ he:'לזרוק', en:'To throw' }, pistol:{ he:'אקדח', en:'Pistol' }, smg:{ he:'תת מקלע', en:'Submachine gun' }, shotgun:{ he:'רובה ציד', en:'Shotgun' }, rifle:{ he:'רובה', en:'Rifle' }, special:{ he:'מיוחד', en:'Special' } }, empty:{ he:'ריק', en:'Empty' } };
/** what a bullet does by the part of the body */
export const BULLET = { head:3.3, chest:1, belly:.9, arm:.45, leg:.5 };
/** what people say who got wet from the water gun, and who see a flare over the roofs */
export const WET = {
  fun:[{ he:'היי! סוף סוף מזגן ברחוב.', en:'Hey! At last, air conditioning in the street.' }, { he:'עוד פעם, בצד השני. שיהיה שווה.', en:'Again, on the other side. To make it even.' }, { he:'כבר התקלחתי הבוקר!', en:'I had my shower this morning!' }, { he:'מה אנחנו, בני חמש? ... עוד קצת.', en:'What are we, five years old? ... A little more.' }, { he:'יפה. עכשיו גם הטלפון נקי.', en:'Nice. Now the phone is clean, too.' }, { he:'זה מהברז או מהים?', en:'Is that from the tap or from the sea?' }],
  cross:[{ he:'זה היה קפה! היה!', en:'That was coffee! Was!' }, { he:'יש לי פגישה עוד רגע. זה מצחיק?', en:'I have a meeting in a moment. Is this funny?' }, { he:'עוד טיפה אחת ופה יהיה דלי.', en:'One more drop and there will be a bucket.' }, { he:'די! נגמרו המים!', en:'Enough! The water is finished!' }],
  cop:[{ he:'מים. באמת. ... להוריד את זה, בבקשה.', en:'Water. Really. ... Put it down, please.' }, { he:'יש לי מכת״זית במגרש. רוצים להשוות?', en:'I have a water cannon in the yard. Want to compare?' }, { he:'לרשום: אירוע רטוב.', en:'I am writing it down: wet incident.' }],
  sky:[{ he:'מישהו מתחתן?', en:'Is somebody getting married?' }, { he:'וואו. ... רגע, זה בכוונה?', en:'Wow. ... Wait, is that on purpose?' }, { he:'זיקוק אדום. זה של סירות, לא?', en:'A red flare. Those are for boats, no?' }],
};
/** a car whose engine burns: seconds until only a black wreck is left, how long that burns on, what it costs per second to stay inside */
export const FIRE = { wait:[7, 11], burns:60, d:14 };
