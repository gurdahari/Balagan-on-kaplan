// Traffic lights: numbers and words. The controller is Graph.tick (js/world/graph.js), what one sees and hears js/world/signals.js.
/** seconds of green: two = [first street, second street], one = [street, people on foot]. Both make the same cycle, so that green waves stay together */
export const TIMES = { two:[23, 15], one:[26, 12] };
/** green waves: the street (all its names on the map), v = metres per second, am and pm = where one drives without stopping before and after 13:00 (n s e w) */
export const WAVES = [
  { names:['אבן גבירול'], v:11.2, am:'s', pm:'n' }, { names:['אליעזר קפלן','קפלן'], v:10.6, am:'w', pm:'e' }, { names:['שאול המלך'], v:11.2, am:'w', pm:'e' }, { names:['מנחם בגין'], v:13, am:'s', pm:'n' }, { names:['דיזנגוף'], v:9.4, am:'s', pm:'n' },
];
/** in the small hours junctions without a big street only flash amber; late = in the nights when the city goes out */
export const NIGHT = { from:1, late:3, to:5.2, big:['motorway','trunk','primary','secondary'] };
/** seconds: after a crash into a post all lamps of the junction are out, then it flashes amber until somebody has repaired it */
export const FAULT = { dark:26, flash:900 };
/** junctions with a camera for red lights (two streets that meet there); fine in shekels as in the law of 2026 */
export const CAMERA = [['אבן גבירול','שאול המלך'],['אליעזר קפלן','מנחם בגין'],['שאול המלך','מנחם בגין'],['דיזנגוף','המלך ג׳ורג׳'],['אבן גבירול','אליעזר קפלן'],['דרך נמיר','מנחם בגין'],['החשמונאים','מנחם בגין']], FINE = { red:1500, wait:[5, 11] };
export const TEXT = {
  from:{ he:'משטרת ישראל, אגף התנועה', en:'Israel Police, traffic division' },
  red:[['אור אדום. צולמת. 1,500 ש״ח, ויש תמונה: עיניים עצומות.','Red light. You were photographed. 1,500 shekels, and there is a picture: eyes closed.'],['מצלמת הרמזור תפסה אותך באדום. 1,500 ש״ח. אפשר לערער, המצלמה כבר ערערה על הערעור.','The camera at the lights caught you on red. 1,500 shekels. You may appeal, the camera has already appealed against the appeal.'],['עברת באדום ב{street}. 1,500 ש״ח. הרמזור מוסר שזה לא אישי.','You drove through red at {street}. 1,500 shekels. The traffic light says it is nothing personal.']],
};
