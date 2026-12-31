// Where things come from: the man with the table in the afternoon, "Nobody" in a yard at night, a robbery, the case a guard forgets. All of them are invented, grown up and of no origin; no maker, no shop, no model of a real gun.
const L = (he, en) => ({ he, en });
/** who sells. hours = when he is there, after = seconds of play until he writes, money and done = what the player needs before that, every = seconds of play until he writes again,
 *  goods = [thing, price, rounds in it, rounds with it], more = price and number of rounds for those who have the thing, tonight = how many different things he brings, at = places (x, z, where he looks) */
export const SELLERS = {
  nir:{
    who:{ he:'ניר מהפיינטבול', en:'Nir from the paintball site', col:'#7fe08a' }, name:L('ניר, מובטל טרי', 'Nir, freshly unemployed'), av:'male_adult_20', hours:[14, 20], after:420, money:60, done:0, every:5400, table:['paintgun','water_gun','flaregun'],
    goods:[['water_gun', 45, 70, 0], ['paintgun', 480, 40, 80], ['flaregun', 220, 1, 2], ['pepper_spray', 70, 60, 0]], more:{ paintgun:[60, 80], flaregun:[90, 3], pepper_spray:[60, 60] }, at:[[-672, 141, -1.84], [-420, 14, 1.55], [-264, -186, .06], [-181, 62, -1.75]],
    sms:L('היי, כאן ניר. מתחם הפיינטבול נסגר, והמשכורת האחרונה שלי שולמה בציוד. רובה צבע, אקדח מים, זיקוקים של סירות. אני עם שולחן ליד {st} עד שמונה. לא על פנים, ולא על סבתות.', 'Hi, Nir here. The paintball site has closed and my last salary was paid in equipment. Paint gun, water gun, flares for boats. I am with a table near {st} until eight. Not at faces, and not at grandmothers.'),
    again:L('ניר. מצאתי עוד ארגז במחסן של אמא. השולחן ליד {st}, עד שמונה.', 'Nir. I found another box in my mother\'s store room. The table is near {st}, until eight.'),
    hello:[L('הנה, ככה נראים פיצויי פיטורים.', 'Here, this is what severance pay looks like.'), L('רובה צבע, כמעט חדש. ירו איתו רק על רואי חשבון.', 'A paint gun, nearly new. Only accountants were shot with it.'), L('אקדח המים הוא הלהיט. הכי קונים אותו מנהלי בנקים.', 'The water gun is the hit. Bank managers buy it most.')],
    sold:[L('תודה! עוד שלוש מאות כאלה, וההלוואה סגורה.', 'Thanks! Three hundred more of those, and the loan is paid.'), L('רק לא על שוטרים. אין להם חוש הומור לצבע.', 'Only not at police officers. They have no sense of humour about paint.'), L('בהצלחה. ושטיפה במים קרים, הצבע יורד.', 'Good luck. And cold water, the paint comes off.')],
    poor:[L('חסר קצת. ברוכים הבאים למועדון.', 'A little short. Welcome to the club.')], bye:[L('אני פה עד שמונה. אחר כך אני שוב מובטל.', 'I am here until eight. After that I am unemployed again.')], drawn:[L('וואו, וואו. זה לא מהמתחם שלנו. להחביא, ואז מדברים.', 'Whoa. That one is not from our site. Put it away, then we talk.')], aimed:[L('קחו הכול! זה בסך הכול צבע!', 'Take it all! It is only paint!')],
  },
  nobody:{
    who:{ he:'אף אחד', en:'Nobody', col:'#9aa3ad' }, name:L('אף אחד', 'Nobody'), av:'business_male_04', hours:[22, 4], after:1500, money:900, done:2, every:4200, shy:1, tonight:2,
    goods:[['revolver', 1900, 6, 6], ['pistol', 2800, 15, 15], ['shotgun', 3600, 6, 6], ['smg', 4800, 30, 30]], more:{ revolver:[160, 6], pistol:[240, 15], shotgun:[180, 6], smg:[420, 30] }, at:[[-1078.5, 459], [-966, 483], [-1147, 476], [-1142.5, 551]],
    sms:L('ערב טוב. כאן אף אחד. שמעתי שיש צרות ברחוב ושיש כסף בארנק. אחרי עשר בלילה, חצר ליד {st}. לבד. בלי שאלות, בלי קבלה.', 'Good evening. This is Nobody. I hear there is trouble in the street and money in the purse. After ten at night, a yard near {st}. Alone. No questions, no receipt.'),
    again:L('יש סחורה. אותו סידור: אחרי עשר, חצר ליד {st}. אף אחד.', 'Goods in. The same arrangement: after ten, a yard near {st}. Nobody.'),
    hello:[L('עד כאן זה מספיק קרוב. ... מי שאל? אף אחד. מי מכר? אף אחד.', 'That is close enough. ... Who asked? Nobody. Who sold? Nobody.'), L('שקט פה, נכון? בגלל זה אני פה.', 'Quiet here, right? That is why I am here.'), L('לאט. והידיים איפה שרואים אותן.', 'Slowly. And the hands where they can be seen.')],
    sold:[L('נעים לא להכיר.', 'Nice not to have met you.'), L('זה היה אצלך תמיד. אני לא הייתי פה.', 'You have always had it. I was never here.'), L('מעט כדורים, כן. מי שצריך הרבה, עושה משהו לא נכון.', 'Few rounds, yes. Whoever needs many is doing something wrong.'), L('אחריות? האחריות כולה שלך.', 'Guarantee? The responsibility is all yours.')],
    poor:[L('אני לא בנק. וגם בנק היה אומר לא.', 'I am not a bank. And a bank would say no, too.')], bye:[L('לילה טוב. לא לספר לאף אחד. זה אני.', 'Good night. Tell nobody. That is me.')], drawn:[L('קודם זה נעלם מהיד. אחר כך מדברים.', 'First that disappears from the hand. Then we talk.')],
    aimed:[L('טעות. גדולה.', 'A mistake. A big one.')], blue:[L('יש כחול ברחוב. לא היינו פה.', 'There is blue in the street. We were not here.')],
  },
};
/** words of the question and of the notes at the edge */
export const WORD = {
  hear:L('לשמוע מה יש', 'Hear what there is'), ask:L('מה לקחת?', 'What will it be?'), no:L('לא, תודה', 'No, thank you'), rounds:L('{n}: עוד {k} כדורים', '{n}: {k} more rounds'), refill:L('{n}: מילוי', '{n}: a refill'), line:L('{n}, {k} כדורים', '{n}, {k} rounds'), thing:L('{n}', '{n}'),
  bag:L('{n} בתיק. {key} שולף ומחביא. מי שרואה אותו ביד, מתקשר למשטרה.', '{n} in the bag. {key} draws it and puts it away. Whoever sees it in the hand calls the police.'), toy:L('{n} בתיק. {key} שולף ומחביא.', '{n} in the bag. {key} takes it out and puts it away.'),
};
/** a robbery in a quiet street at night: hours, seconds of play before the first one and until the next, what he takes (share of the cash, at least, at most), what he holds and how few rounds are in it */
export const HOLDUP = {
  hours:[22.5, 4.7], after:1500, every:[1500, 2700], share:.35, min:40, max:450, guns:[['revolver', 2, 4], ['pistol', 2, 4]], name:L('מישהו עם אקדח', 'Somebody with a gun'),
  ask:L('״הארנק. לאט, ובלי סרטים.״', '"The wallet. Slowly, and no films."'), again:L('״פעם אחרונה. הארנק.״', '"Last time. The wallet."'), give:L('לתת מזומן, {n} ₪', 'Give the cash, ₪{n}'), talk:L('לדבר איתו', 'Talk to him'), no:L('לא.', 'No.'),
  meddle:L('״לא להתערב! ללכת מפה!״', '"Stay out of this! Move on!"'), stop:L('״מספיק. לעזוב, וללכת.״', '"Enough. Let go and leave."'), back:L('להתרחק לאט', 'Step back slowly'),
  say:{
    come:[L('סליחה... יש אולי שעה?', 'Excuse me... do you have the time?'), L('רגע, רגע. שאלה קטנה.', 'Wait, wait. A small question.')], pull:[L('הארנק. עכשיו. בשקט.', 'The wallet. Now. Quietly.'), L('זה לא אישי. הארנק.', 'Nothing personal. The wallet.')], took:[L('לא ראינו אחד את השני.', 'We have not seen each other.'), L('להסתובב. לספור עד מאה.', 'Turn round. Count to a hundred.')],
    soft:[L('די. איזה לילה. ... לא היה פה כלום.', 'Enough. What a night. ... Nothing happened here.'), L('גם אמא שלי מדברת ככה. ... עזבו.', 'My mother talks like that, too. ... Forget it.')], half:[L('חצי. וסוגרים עניין.', 'Half. And we call it settled.')], hard:[L('לא באתי לדבר!', 'I did not come to talk!')], go:[L('אין פה מה לחפש.', 'Nothing to be had here.'), L('לא שווה את זה.', 'Not worth it.')],
    lost:[L('לא! די, די!', 'No! Enough, enough!'), L('זה בכלל לא שלי!', 'It is not even mine!')], drop:[L('זורק! זורק! לא לירות!', 'Dropping it! Dropping it! Do not shoot!')], him:[L('התיק. בשקט. ואף אחד לא נפגע.', 'The bag. Quietly. And nobody gets hurt.')],
    victim:[L('קחו, קחו הכול! רק לא לירות!', 'Take it, take it all! Only do not shoot!'), L('אין לי כלום! רק חשבון חשמל!', 'I have nothing! Only an electricity bill!')], thanks:[L('תודה. ... הידיים עוד רועדות לי.', 'Thank you. ... My hands are still shaking.'), L('תודה! אף אחד אחר לא עצר.', 'Thank you! Nobody else stopped.')], call:[L('משטרה? שוד! עם אקדח! הוא ברח, מהר!', 'Police? A robbery! With a gun! He ran, quick!')],
  },
  cash:L('הכסף חזר: {n} ₪', 'The money is back: ₪{n}'), gone:L('נלקחו {n} ₪', '₪{n} taken'), gun:L('האקדח שלו על הרצפה. להרים, או להשאיר למשטרה.', 'His gun lies on the ground. Pick it up, or leave it to the police.'),
};
/** the case of a guard who gets up from his bench without it */
export const CASE = {
  hours:[8, 21], after:900, every:3600, rounds:8, tint:[.11, .14, .24, 1], name:L('מאבטח', 'Security guard'), thing:L('מזוודה קטנה נעולה', 'Small locked case'), call:L('לקרוא אחרי המאבטח', 'Call after the guard'), take:L('לקחת את המזוודה', 'Take the case'), ask:L('המזוודה נעולה. בפנים משהו כבד.', 'The case is locked. Something heavy is in it.'), open:L('לפרוץ אותה', 'Break it open'), bring:L('להחזיר אותה', 'Take it back'), leave:L('להשאיר אותה כאן', 'Leave it here'),
  say:{ phone:[L('כן, אני בדרך. ... מה פתאום, לא שכחתי כלום.', 'Yes, on my way. ... Of course not, I have not forgotten anything.')], thanks:[L('אוי. ... אם היו יודעים על זה בעבודה. הנה, גז פלפל. על חשבון הבית.', 'Oh no. ... If they knew about this at work. Here, pepper spray. On the house.'), L('הצלת לי את המשכורת. קחו, זה אצלי סתם בכיס.', 'You have saved my job. Take this, it only sits in my pocket.')], where:[L('המזוודה. ... איפה המזוודה?!', 'The case. ... Where is the case?!')], mine:[L('היי! זה שלי! משטרה!', 'Hey! That is mine! Police!')], report:[L('משטרה? נגנבה לי מזוודה מהספסל. ... כן, אני המאבטח.', 'Police? A case was stolen from my bench. ... Yes, I am the guard.')] },
  got:L('בפנים: אקדח, {k} כדורים, וטופס על שכחה חוזרת.', 'Inside: a pistol, {k} rounds, and a form about repeated forgetting.'),
};
