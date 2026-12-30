// Accidents: how often, what goes wrong before them, who comes, what it costs. The cars collide by themselves (js/combat/whims.js only makes somebody inattentive for a moment),
// what follows is played by js/combat/crash.js and js/combat/crew.js. The lines: data/dialogue/crash.js.
export const EVERY = [600, 1200], FIRST = [260, 520], AGAIN = 14; // seconds of play between two accidents, before the first one, after a try from which nothing came
// change of speed in m/s: from when one gets out, when it is more than a scratch, when it is bad
export const DV = { see:1.2, stop:1.9, bad:4.2, worst:7.5 };
// what goes wrong: weight, seconds until the plan is given up, lines of the one who did it, which weather or hour it needs
export const CAUSES = {
  phone:{ w:3, s:9, say:'cr_phone', he:'נהג עם טלפון', en:'driver on the phone' },
  red:{ w:2.4, s:7, say:'cr_red', he:'נסיעה באור אדום', en:'ran a red light' },
  lane:{ w:1.8, s:6, say:'cr_sorry', he:'מעבר נתיב בלי להסתכל', en:'changed lanes without looking' },
  taxi:{ w:1.6, s:8, say:'cr_taxi', other:'cr_angry', he:'מונית שעצרה פתאום', en:'taxi that stopped dead' },
  cat:{ w:1.5, s:8, say:'cr_cat', he:'חתול שחצה את הכביש', en:'cat crossing the road' },
  wet:{ w:2.2, s:9, say:'cr_rain', he:'שמן ומים על הכביש', en:'oil and water on the road' },
  door:{ w:2, s:10, say:'cr_door', he:'דלת שנפתחה', en:'car door opened' },
  wrong:{ w:1.6, s:14, say:'cr_scooter', he:'קורקינט נגד הכיוון', en:'scooter against the traffic' },
  squeeze:{ w:1.8, s:12, say:'cr_rider', he:'שליח שהשתחל בין מכוניות', en:'delivery rider between two cars' },
  walk:{ w:2, s:9, say:'cr_walk', he:'הולך רגל עם העיניים בטלפון', en:'pedestrian staring at a phone' },
  pedals:{ w:1.2, s:8, say:'cr_old', he:'בלבול בין הדוושות', en:'mixed up the pedals' },
  none:{ w:0, s:0, say:'cr_sorry', he:'חוסר תשומת לב', en:'not paying attention' },
};
// who comes. wait = seconds until they set out, r = where they start (metres), top = m/s, stop = how close they drive up
export const UNITS = {
  medic:{ type:'motorbike', wait:[6, 14], r:[90, 170], top:17, stop:6.5, siren:1, c1:[.90,.36,.04], c2:[.92,.92,.90], he:'"שתי דקות", חובשים מתנדבים', en:'"Two Minutes", volunteer medics' },
  police:{ type:'police', wait:[16, 32], r:[95, 180], top:15, stop:10, siren:1, c1:[.94,.94,.94], he:'ניידת תנועה', en:'traffic police' },
  fire:{ type:'truck', wait:[14, 26], r:[110, 200], top:13, stop:12, siren:1, big:true, c1:[.62,.03,.03], c2:[.62,.03,.03], he:'כבאית', en:'fire engine' },
  tow:{ type:'truck', wait:[38, 62], r:[100, 190], top:11.5, stop:2.2, siren:0, big:true, c1:[.93,.62,.05], c2:[.12,.12,.13], he:'גרר', en:'tow truck' },
  sweep:{ type:'pickup', wait:[44, 70], r:[90, 170], top:11, stop:9, siren:0, c1:[.90,.90,.88], he:'ניקיון עירוני', en:'street cleaning' },
};
// what the player can do after a crash of his own
export const ME = {
  ask:['הנהג השני מחכה לתשובה', 'The other driver is waiting for an answer'],
  swap:['להחליף פרטים', 'Swap details'], pay:['לסגור במזומן, {n} ₪', 'Settle in cash, ₪{n}'], sorry:['לבקש סליחה', 'Apologise'], argue:['להתווכח', 'Argue'], poor:['אין מספיק כסף בכיס', 'Not enough cash'],
  swapped:['הפרטים הוחלפו. הביטוח עוד יתקשר.', 'Details swapped. The insurance will be in touch.'], fled:['ברחת ממקום תאונה. מישהו רשם את המספר.', 'You left the scene of an accident. Somebody wrote down the plate.'],
  owed:['הפרטים אצלך. הביטוח שלהם עוד ישלם.', 'You have their details. Their insurance will pay.'], ride:['החובש רוצה לקחת אותך לבית החולים', 'The medic wants to take you to hospital'], go:['לנסוע', 'Go along'], stay:['להישאר. אני בסדר', "Stay. I'm fine"],
  drunk:['הינשוף מצפצף. לילה בתחנה ורישיון בחוץ.', 'The breath test beeps. A night at the station and no licence.'], clean:['נשיפה נקייה.', 'The breath test is clean.'],
};
// messages on the phone afterwards: from whom, text; n = shekels. When: minutes of play
export const INSURANCE = { wait:[4, 9], who:{ he:'ביטוח "בסדר גמור"', en:'"Quite Fine" insurance' },
  swap:[{ he:'שלום, קיבלנו את הפרטים מהתאונה. השתתפות עצמית: {n} ₪. נגבה עכשיו, תודה על הסבלנות שלא הייתה.', en:'Hello, we have the details of the accident. Your excess: ₪{n}. Charged just now, thank you for the patience you did not have.' }, { he:'התיק נסגר. {n} ₪ ירדו מהחשבון. הפגוש שלהם שולח ד״ש.', en:'Case closed. ₪{n} taken from your account. Their bumper sends its regards.' }],
  hurt:[{ he:'שלום, כאן הביטוח של מי שפגע בך. {n} ₪ נכנסו לחשבון. החלמה מהירה, בלי קשר לסכום.', en:'Hello, this is the insurance of whoever ran into you. ₪{n} are in your account. Get well soon, regardless of the amount.' }, { he:'קיבלנו את הטופס. {n} ₪ על כאב, סבל ומכנסיים. זה התעריף.', en:'We have your form. ₪{n} for pain, suffering and trousers. That is the rate.' }],
  fled:[{ he:'שלום. שלושה עדים, סרטון אחד ומספר רכב. {n} ₪ ירדו מהחשבון. בפעם הבאה עוצרים.', en:'Hello. Three witnesses, one video and a number plate. ₪{n} taken from your account. Next time, stop.' }, { he:'הבריחה עלתה {n} ₪. לעצור היה עולה פחות.', en:'Driving off cost you ₪{n}. Stopping would have cost less.' }] };
export const COST = { swap:[180, 420], pay:[150, 900], fled:[600, 1400] };
