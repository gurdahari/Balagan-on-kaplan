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
/** junctions with a camera for red lights (two streets that meet there); fine in shekels; over = metres per second above the limit that a patrol car does not forgive, fast = so fast that it follows at once */
export const CAMERA = [['אבן גבירול','שאול המלך'],['אליעזר קפלן','מנחם בגין'],['שאול המלך','מנחם בגין'],['דיזנגוף','המלך ג׳ורג׳'],['אבן גבירול','אליעזר קפלן'],['דרך נמיר','מנחם בגין'],['החשמונאים','מנחם בגין']], FINE = { red:1500, wait:[5, 11], again:240, fast:24, heat:8, over:9 };
/** the small map shows the light of the next junction from this many metres */
export const NEXT = { far:260 };
export const TEXT = {
  what:{ he:'קנס תנועה', en:'Traffic fine' },
  speed:[['מהירות מופרזת ב{street}. 1,500 ש״ח. המכשיר מדד, השוטר הוסיף סימן קריאה.','Speeding at {street}. 1,500 shekels. The device measured it, the officer added the exclamation mark.'],['נמדדת במהירות של מישהו שמצא חניה. 1,500 ש״ח.','You were measured at the speed of somebody who has just spotted a parking space. 1,500 shekels.']],
  cop:[['ניידת עמדה מאחור וראתה הכול. 1,500 ש״ח. השוטר ביקש למסור: בפעם הבאה הוא לא מסתפק בהודעה.','A patrol car stood right there and saw everything. 1,500 shekels. The officer asked to add: next time it will not end with a message.'],['אור אדום ב{street}, מול ניידת. 1,500 ש״ח. צריך אומץ. צריך גם 1,500 ש״ח.','Red light at {street}, in front of a patrol car. 1,500 shekels. That takes courage. It also takes 1,500 shekels.'],['נרשם דוח: אור אדום. 1,500 ש״ח. בסעיף ״מה אמר הנהג״ נכתב: נסע.','A ticket was written: red light. 1,500 shekels. Under "statement of the driver" it says: kept driving.']],
  from:{ he:'משטרת ישראל, אגף התנועה', en:'Israel Police, traffic division' },
  red:[['אור אדום. צולמת. 1,500 ש״ח, ויש תמונה: עיניים עצומות.','Red light. You were photographed. 1,500 shekels, and there is a picture: eyes closed.'],['מצלמת הרמזור תפסה אותך באדום. 1,500 ש״ח. אפשר לערער, המצלמה כבר ערערה על הערעור.','The camera at the lights caught you on red. 1,500 shekels. You may appeal, the camera has already appealed against the appeal.'],['עברת באדום ב{street}. 1,500 ש״ח. הרמזור מוסר שזה לא אישי.','You drove through red at {street}. 1,500 shekels. The traffic light says it is nothing personal.']],
};
