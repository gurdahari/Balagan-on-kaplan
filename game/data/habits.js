// Habits of the street: what people do with their bodies besides walking and standing. Rows only: js/actors/habits.js finds the place and plays them, js/actors/over.js measures walls and fences. How the motions are made: docs/MOTIONS.md
/** he, en; at = the place it needs: kerb (step down to the road), car (parked, beside the way), seat (low wall), wall (something low between two ways: over it instead of round it), rail (beside the way), dog (asleep in the way), gap (narrow, people on both sides), light (waiting at a crossing), up (pavement after a crossing), here (anywhere)
 *  w = how often somebody does it, times an hour, if there is a place, c = or how likely each time somebody passes such a place; x = more or less for whom (words of js/actors/ways.js: age0 young .. age2 old, m, f, belly, heels, night, rain, tags of the figure, name of the way he walks); need = one of these words has to be true
 *  do = the motions in order, a|b = one of them, name:a-b = a loop for so many seconds; hands = what the hands do in the loop, with weights; full = also with full hands; duo = also in company, the others wait, all = a company does it together, side by side, and goes on talking; k = how loud it is for others (an event on the bus); say = what he says and how likely (BARKS in data/people.js) */
export const HABITS = {
  kerb:   { he:'יושבים על שפת המדרכה', en:'sits on the kerb', at:'kerb', w:60, say:'rest:.14', all:1, do:'kerb_down sit_kerb:16-60 kerb_up', hands:'phone_text:4 smoke:1.4 -:4', x:{ age0:1.6, age1:.5, age2:0, business:.12, long_dress:.2, heels:.4, belly:.6, uniform:.2, worker:2.2, night:1.8, rain:0, hurry:0, brisk:.2, tired:3, tipsy:4, sad:3, gloomy:2, puffed:3 } },
  car:    { he:'נשענים על רכב חונה', en:'leans on a parked car', at:'car', w:60, all:1, do:'lean_in lean_car:14-55 lean_out', hands:'phone_text:4 arms_crossed:3 smoke:1.6 -:2.4', x:{ age2:.2, business:.5, uniform:.15, hurry:0, brisk:.3, rain:0, cool:2.5, swagger:2.6, tired:1.8, belly:1.3 } },
  low:    { he:'יושבים על חומה נמוכה', en:'sits on a low wall', at:'seat', w:0, c:.22, all:1, do:'hop_up sit_wall:15-60 hop_down', hands:'phone_text:4 smoke:1.2 arms_crossed:.4 -:4', x:{ age1:.6, age2:0, business:.25, long_dress:.2, heels:.7, belly:.35, uniform:.15, rain:0, hurry:0, brisk:.3, tired:1.8, cool:1.8, in_love:2, tipsy:2 } },
  shoe:   { he:'קושרים שרוך', en:'ties a shoe', at:'here', w:16, do:'tie_shoe|tie_shoe_l', duo:1, x:{ heels:0, flipflop:0, boots:.4, age2:.1, belly:.5, sport:2.5, business:.5, long_dress:.1, uniform:.4 } },
  hair:   { he:'אוספים שיער', en:'ties the hair back', at:'here', w:10, need:'f', do:'tie_hair', x:{ hijab:0, uniform:.3, cold:.5, hot:3, sport:2 } },
  leg:    { he:'מותחים רגל', en:'stretches a leg', at:'here', w:1, do:'stretch_leg', x:{ sport:22, puffed:14, age2:0, heels:0, business:.1, long_dress:0 } },
  keys:   { he:'מחפשים מפתחות', en:'looks for the keys', at:'here', w: 5, do:'search_pockets:4-7', duo:1, x:{ sport:.3, long_dress:.3, age2:1.4, tipsy:3 } },
  lost:   { he:'מסתכלים בטלפון ומחפשים את הרחוב', en:'looks at the phone and for the street', at:'here', w:0.15, do:'idle_look_around:5-9 look_up:4-6 idle_look_around:3-7', hands:'phone_text:1', x:{ tourist:90, uniform:0, business:.3 } },
  sneeze: { he:'מתעטשים', en:'sneezes', at:'here', w: 2.4, duo:1, do:'sneeze', x:{ cold:2.2, wet:3 } },
  smoke:  { he:'עוצרים לסיגריה', en:'stops for a cigarette', at:'here', w:9, do:'light_up idle_neutral_5:18-45', hands:'smoke:1', x:{ sport:0, rain:0, uniform:.2, age2:.6, hurry:0, night:1.7, tired:1.6, gloomy:2 } },
  tile:   { he:'נתקעים במרצפת', en:'trips on a paving stone', at:'here', w: 2.2, duo:1, do:'stumble', x:{ heels:3, tipsy:9, texting:3, age2:.3, uniform:.4 } },
  glance: { he:'מסתדרים מול החלון של הרכב', en:'checks the hair in the window of a car', at:'glass', w:30, do:'primp', x:{ age2:.4, uniform:.5, worker:.3, business:1.6, in_love:4, model:2.5, eve:1.8, sport:.5, hurry:.4 } },
  window: { he:'מציצים לחנות', en:'looks into a shop window', at:'shop', w:46, do:'peer_in', x:{ hurry:.1, uniform:.3, sport:.2, tourist:2, age2:1.4 } },
  taxi:   { he:'עוצרים מונית', en:'waves down a taxi', at:'road', w:14, say:'taxi:.6', do:'idle_look_around:2-5 hail idle_look_around:2-4 hail|wave_2 look_watch', x:{ rain:3, night:3, load:2, trolley:3, age2:1.6, sport:.1, running:0, tired:1.6, market:0 } },
  puddle: { he:'קופצים מעל שלולית', en:'jumps over a puddle', at:'puddle', w:0, full:1, duo:1, do:'leap_puddle', x:{ age1:.7, age2:0, heels:.25, belly:.4, limp:0, backache:0, trolley:0, market:0, long_dress:.2, load:.4, uniform:.7 } },
  stretch:{ he:'מתמתחים', en:'stretches', at:'here', w:9, do:'fid_stretch|stretch_side', x:{ tired:4, early:2.5, sport:2, uniform:.4, hurry:.2 } },
  dance:  { he:'רוקדים עם האוזניות', en:'dances with the headphones on', at:'here', w:60, need:'music', do:'dance_cool|dance_neutral:4-10', x:{ shy:.1, business:.2 } },
  // in passing, without stopping (on): a gesture, or a thing in the hand for some seconds
  drop:   { he:'נופל משהו ומרימים', en:'drops something and picks it up', at:'here', w:1.6, do:'drop_thing pickup', x:{ hurry:3, rush:2, tired:1.6, sport:.4 } },
  vapor:  { he:'מאדים בהליכה', en:'vapes while walking', on:1, w:8, do:'vape:9-24', x:{ sport:0, running:0, uniform:.1, age0:2, age2:.05, night:1.6, business:1.3 } },
  nails:  { he:'כוססים ציפורניים', en:'bites the nails', on:1, w:3, do:'bite_nails:3-7', x:{ running:0, sport:.2, stressed:5, hurry:2, age2:.4 } },
  sip:    { he:'שותים בדרך', en:'takes a sip', on:1, w:12, do:'drink:3-5', x:{ hot:3, sport:3, running:2, cold:.6 } },
  puff:   { he:'מעשנים בהליכה', en:'smokes while walking', on:1, w:9, do:'smoke:18-45', x:{ sport:0, running:0, uniform:.1, rain:.2, night:1.5, stressed:3 } },
  yawn:   { he:'מפהקים', en:'yawns', on:1, w:9, do:'fid_yawn', x:{ tired:5, early:3, night:2, running:0 } },
  watch:  { he:'מציצים בשעון', en:'looks at the watch', on:1, w:10, do:'look_watch', x:{ hurry:4, rush:2.5, business:2, running:.5 } },
  itch:   { he:'מתגרדים', en:'scratches', on:1, w:12, do:'fid_scratch|fid_neck|fid_face', x:{ running:0 } },
  fringe: { he:'מסדרים שיער', en:'puts the hair back', on:1, w:12, do:'fid_hair', x:{ m:.35, hijab:0, uniform:.3 } },
  brow:   { he:'מנגבים זיעה', en:'wipes the brow', on:1, w:40, need:'hot running puffed', do:'wipe_face', x:{} },
  fan:    { he:'מנפנפים ביד', en:'fans the face', on:1, w:30, need:'hot puffed', do:'fan_self:3-7', x:{ f:1.6 } },
  jog:    { he:'רצים במקום ברמזור', en:'jogs on the spot at the light', at:'light', w:0, full:1, need:'running', do:'jog_spot', x:{} },
  groove: { he:'רוקדים ברמזור', en:'dances at the red light', at:'light', w:0, need:'music dancer', do:'dance_neutral|dance_cool', x:{ shy:.1 } },
  light:  { he:'ממתינים ברמזור על רגל אחת', en:'waits with the weight on one leg', at:'light', w:0, full:1, duo:1, do:'stand_hip|stand_hip_r|stand_folded|stand_akimbo_1|idle_look_around', x:{} },
  late:   { he:'ממהרים ומחכים לירוק', en:'waits and has no time', at:'light', w:0, full:1, need:'hurry brisk angry business rush', do:'stand_tap|stand_akimbo|look_watch', x:{} },
  rail:   { he:'מחזיקים במעקה', en:'holds the rail', at:'rail', w:0, need:'age2 limp backache tipsy', do:'walk_rail', x:{} },
  wall:   { he:'חוצים מעל החומה הנמוכה', en:'over the low wall instead of round it', at:'wall', w:0, c:.25, do:'-', k:.12, x:{ age1:.35, age2:0, business:.25, long_dress:0, uniform:.15, shy:.3, heels:.2, hurry:2.5, brisk:1.5, sport:2, swagger:2, cool:1.5, tipsy:4, amble:.4 } },
  dog:    { he:'עוברים מעל הכלב הישן', en:'steps over the sleeping dog', at:'dog', w:0, full:1, duo:1, say:'dog:.4', do:'step_dog', x:{ age2:0, heels:.4, belly:.5, long_dress:0, timid:.3, shy:.3, tipsy:2 } },
  gap:    { he:'נדחקים בצד בין אנשים', en:'squeezes sideways between people', at:'gap', w:0, full:1, say:'pass:.7', do:'squeeze_l:9-9', x:{ belly:.5, age2:.6, trolley:0, market:0 } },
  trolley:{ he:'מושכים את המזוודה מעל שפת המדרכה', en:'pulls the suitcase up the kerb', at:'up', w:0, need:'trolley market', full:1, duo:1, do:'trolley_kerb', x:{} },
};
/** which row of ABLE somebody has: the first with a word that fits him, else plain */
export const BODY = [['drunk', 'tipsy'], ['old', 'age2 cane backache limp'], ['bags', 'load load_l load_r trolley market coffee umbrella'], ['heels', 'heels model'], ['heavy', 'belly'], ['tired', 'tired puffed'], ['love', 'in_love dancer'], ['slim', 'sport cool swagger hiker']];
/** clip; g = until when the body has to be as high as the thing asks (the hands are on it), off = when it has passed (a lower ground behind: from here on he falls), back = how much further away he stays than the clip says (knees out of the wall), out = metres a second at the end, rate = fastest play of the clip */
export const MOVES = {
  step_over:{ g:.3, off:1.1, out:1.2, rate:1.25 }, step_up:{ g:.28, rate:1.35 }, climb_low:{ g:.24, rate:1.35, back:.10 }, climb_mid:{ g:.34, rate:1.25, back:.08 }, climb_up:{ g:.42, rate:1.2 }, pull_up:{ g:.01, rate:1.15 },
  vault:{ g:.26, off:.62, out:3.4, rate:1.6, back:.12 }, vault_both:{ g:.30, off:.72, out:1.9, rate:1.35 }, step_dog:{ g:.3, off:9, out:1, rate:1.2 }, slide_bonnet:{ g:.30, off:1.05, out:2.6, rate:1.5, back:.12 }, climb_over:{ g:.30, off:1.12, out:.8, rate:1.25 }, climb_over_2:{ g:.42, off:1.42, out:.8, rate:1.25 },
  duck_under:{ g:.3, off:9, out:.9, rate:1.5 }, climb_off:{ g:.3, rate:1.3 }, climb_down:{ g:.3, rate:1.3 },
};
/** what a body can do. top = highest wall (m), thin = highest fence, over = highest thing he goes over with a hand, run = over it while running, rate = tempo, slip = how often it goes wrong,
 *  down = how he comes back to his feet, d = tempo of getting up */
export const ABLE = {
  slim:  { top:2.5, thin:2.3, over:1.3, run:1, rate:1.1, slip:.03, d:1.15 },
  plain: { top:2.0, thin:1.9, over:1.2, run:1, rate:1, slip:.07, d:1 },
  heavy: { top:1.15, thin:0, over:0, run:0, rate:.72, slip:.22, down:'get_up_hurt', d:.9 },
  old:   { top:.62, thin:0, over:0, run:0, rate:.62, slip:.12, down:'get_up_hurt', d:.8 },
  heels: { top:.9, thin:0, over:0, run:0, rate:.78, slip:.25, d:.8 },
  bags:  { top:.62, thin:0, over:0, run:0, rate:.85, slip:.08, d:.9 },
  drunk: { top:1.6, thin:1.7, over:1.1, run:0, rate:.78, slip:.62, down:'get_up_hurt', d:.95 },
  tired: { top:1.1, thin:0, over:0, run:0, rate:.75, slip:.12, d:.75 },
  love:  { top:1.6, thin:1.5, over:1.1, run:1, rate:.95, slip:.06, d:.95 },
};
