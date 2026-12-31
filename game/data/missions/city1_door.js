// To the Door: Savta Mazal's scooter is towed, a philosopher with a sprained ankle lends the blue bag. Three orders, four floors, no lift.
import { bag, kerb } from '../../js/missions/city.js';
const PI = Math.PI;
/** pin of the first order (a house nobody ordered from), the right door, the soup kitchen, the hero's own house */
const PIN = [-280.3, 73.0, -2.26], DOOR = [-294.0, 92.2, .88], SOUP = [-427.9, 175.0, PI], HOME = [-637.35, -152.6, 2.91], BACK = [-101.2, -45.4, PI/2];
const scoot = { car:'scooter', firm:'wolt', at:'kiosk_bike', c1:[.92,.93,.95], c2:[.0,.335,.745], need:1, name:{ he:'הקטנוע של נמרוד', en:'Nimrod\'s scooter' } };
const road = p => m => (m.F['k'+p] ||= kerb(m.g, p[0], p[1]));
const HEAT = { label:{ he:'חום המרק', en:'Soup heat' }, v:1, rate:-1/260, tick(m, q) { if (q.v <= .02 && !q.told && !m.ms.talk.busy) { q.told = 1; m.ms.talk.say([['nimrod', 'המרק התקרר? לא נורא. ״גספצ׳ו״. לומר את זה בביטחון.', 'The soup went cold? Never mind. "Gazpacho". Say it with confidence.']]); } } };
const KIOSK = { cam:[-107.5, 1.7, -53.9], look:'mazal', fov:37 };
const once = (k, ...L) => m => { if (!m.F[k]) { m.F[k] = 1; m.ms.talk.say(L); } };
export const TODOOR = {
  id:'door', title:{ he:'עד הדלת', en:'To the Door' }, sub:{ he:'שלוש הזמנות, ארבע קומות, אפס מעליות', en:'Three orders, four floors, zero lifts' }, after:'first', ch:'W', who:'mazal', at:'counter', host:{ at:'mazal', fixed:1, ground:.28, pose:'arms_crossed' }, pay:170, hours:12.6, weather:'cloudy', cast:['nimrod','albert','amalia'],
  around:{ stool:{ thing:'chair', at:[-108.6, -51.0, 2.4] }, sack:{ thing:'wolt', at:[-109.5, -51.7, 2.2] }, nimrod:{ at:[-108.6, -51.0, 2.4], fixed:1 }, bike:scoot },
  invite:{ he:'נשמה, גררו לי את הקטנוע. ריטה צירפה לב לקבלה. יש פה שליח עם תיק כחול ועקב נקוע. חסרות רק רגליים.', en:'Sweetheart, they towed my scooter. Rita put a heart on the receipt. I have a courier here with a blue bag and a sprained ankle. All that is missing is legs.' },
  bump:(m, dv) => m.add('heat', -Math.min(.09, dv*.009)),
  bonus:[{ t:{ he:'המרק הגיע חם', en:'The soup arrived hot' }, ok:m => m.F.hot > .45 }, { t:{ he:'דקה אחת אצל אלברט', en:'One minute with Albert' }, ok:m => !!m.F.stay }, { t:{ he:'הפעמון הנכון, בפעם הראשונה', en:'The right bell, first time' }, ok:m => !m.F.bells }],
  steps:[
    { k:'scene', spawn:{ mazal:{ at:'mazal', fixed:1, ground:.28, pose:'arms_crossed' }, stool:{ thing:'chair', at:[-108.6, -51.0, 2.4] }, sack:{ thing:'wolt', at:[-109.5, -51.7, 2.2] }, nimrod:{ at:[-108.6, -51.0, 2.4], fixed:1 }, bike:scoot }, fx:m => m.A.nimrod.sitOn({ x:-108.6, y:m.g.city.T(-108.6, -51.0)+.02, z:-51.0, yaw:2.4 }), shots:() => [
      { ...KIOSK, say:[['mazal', 'לא לשאול איפה הקטנוע.', 'Do not ask where the scooter is.']] },
      { ...KIOSK, pick:[
        { t:{ he:'איפה הקטנוע?', en:'Where is the scooter?' }, lines:[['mazal', 'ריטה גררה. עמד שתי דקות באדום־לבן. ארבעים שנה אנחנו חברות, והיא שלחה קבלה עם לב.', 'Rita towed it. Two minutes at the red and white kerb. Forty years we are friends, and she sent a receipt with a heart.']] },
        { t:{ he:'לא שאלתי.', en:'I did not ask.' }, lines:[['mazal', 'יפה. ריטה גררה אותו. ארבעים שנה אנחנו חברות, והיא שלחה קבלה עם לב.', 'Good. Rita towed it. Forty years we are friends, and she sent a receipt with a heart.']] }] },
      { two:['me', 'nimrod'], say:[
        ['nimrod', 'נמרוד. דוקטור לפילוסופיה, ושליח. אחד מהם משלם שכר דירה.', 'Nimrod. Doctor of philosophy, and courier. One of them pays the rent.'],
        ['nimrod', 'נפלתי במדרגות. קומה רביעית, בלי מעלית, והלקוח כתב: ״בזהירות, זה מרק״.', 'I fell on the stairs. Fourth floor, no lift, and the customer wrote: "Careful, it is soup".']] },
      { two:['me', 'nimrod'], pick:[
        { t:{ he:'ומה עם המרק?', en:'And the soup?' }, lines:[['nimrod', 'המרק בסדר גמור. חמישה כוכבים.', 'The soup is perfectly fine. Five stars.']] },
        { t:{ he:'ומה עם העקב?', en:'And the ankle?' }, lines:[['nimrod', 'העקב קיבל כוכב אחד. על האיחור.', 'The ankle got one star. For being late.']] }] },
      { ...KIOSK, say:[
        ['mazal', 'הוא יושב, אני בלי גלגלים, והעיר רעבה. התיק הכחול הולך עם מי שעומד.', 'He sits, I have no wheels, and the city is hungry. The blue bag goes with whoever is standing.']] },
      { two:['me', 'nimrod'], say:[
        ['nimrod', 'שלושה כללים. מחפשים את הכניסה, לא את הכתובת. לא מאמינים ל״עוד שתי דקות״. ומרק נוסע כמו תינוק: בלי פתאום.', 'Three rules. Look for the entrance, not for the address. Never believe "two more minutes". And soup travels like a baby: nothing sudden.']] }] },
    { k:'enter', car:'bike', cp:{ at:'counter' }, drop:['sack'], fx:m => bag(m), goal:{ he:'לעלות על הקטנוע של נמרוד', en:'Get on Nimrod\'s scooter' }, say:[['nimrod', 'הראשונה כבר בתיק: חצי מנה של מזל, לדנה, קומה שתיים.', 'The first one is in the bag already: half a portion from Mazal, for Dana, second floor.']] },
    // the pin is wrong, as always
    { k:'go', to:road(PIN), r:5, in:'bike', spawn:{ amalia:{ at:PIN, pose:'arms_crossed' } }, goal:{ he:'הזמנה 1 מתוך 3: חצי מנה לדנה', en:'Order 1 of 3: half a portion for Dana' } },
    { k:'talk', who:'amalia', r:3, goal:{ he:'לבדוק אם זאת הכניסה', en:'See whether this is the entrance' }, lines:[
      ['amalia', 'עוד שליח! לא פה. העירייה החליפה את המספרים, והבית לא הסכים.', 'Another courier! Not here. The city changed the numbers, and the house did not agree.'],
      ['amalia', 'השבוע קיבלתי בטעות שני סושי ומזרן.', 'This week I got two sushis and a mattress by mistake.']],
      pick:[
        { t:{ he:'והחזרת?', en:'And you sent them back?' }, lines:[['amalia', 'את הסושי החזרתי. על המזרן אני ישנה נהדר. דנה זה שם, בשש־עשרה.', 'The sushi I returned. On the mattress I sleep wonderfully. Dana is over there, at number sixteen.']] },
        { t:{ he:'איפה הכניסה האמיתית?', en:'Where is the real entrance?' }, lines:[['amalia', 'אמיתית? בעיר הזאת? שם, שש־עשרה. ואם יש עוד מזרן, אני פה.', 'Real? In this city? Over there, number sixteen. And if there is another mattress, I am here.']] }] },
    { k:'buzz', at:DOOR, cp:{ at:PIN, put:{ bike:road(PIN) } }, goal:{ he:'לסקוב 16: למצוא את הכניסה של דנה ולצלצל', en:'16 Laskov: find Dana\'s entrance and ring' }, head:{ he:'אינטרקום. גם הוא זוכר ימים טובים יותר', en:'Intercom. It has seen better days too' }, note:{ he:'דנה, קומה 2: ״על הפעמון כתוב משפחת אדלר. אין פה אדלר. אין פה גם משפחה.״', en:'Dana, floor 2: "The bell says Adler family. There is no Adler here. There is no family either."' }, wrong:m => { m.F.bells = (m.F.bells || 0)+1; }, names:() => [
      { t:{ he:'כהן', en:'Cohen' }, lines:[['door', 'לא הזמנתי כלום. אבל מה זה? זה מריח טוב.', 'I did not order anything. But what is it? It smells good.']] },
      { t:{ he:'כהן (לא ההוא)', en:'Cohen (not that one)' }, lines:[['door', 'לא אצלי. זה הכהן ההוא. הוא תמיד מזמין ותמיד מתכחש.', 'Not me. It is that Cohen. He always orders and always denies it.']] },
      { t:{ he:'ד״ר פרץ, ייעוץ זוגי', en:'Dr Peretz, couples therapy' }, lines:[['door', 'אנחנו באמצע פגישה. שניהם אומרים שזה באשמתך.', 'We are in the middle of a session. They both say it is your fault.']] },
      { t:{ he:'משפחת אדלר', en:'Adler family' }, ok:1, lines:[['dana', 'שששש! אני בשיחת עבודה, ואמרתי להם שאני בלרנקה.', 'Shhh! I am in a work call, and I told them I am in Larnaca.'], ['dana', 'להשאיר ליד הדלת. ואם מישהו שואל: פה לרנקה.', 'Leave it at the door. And if anybody asks: this is Larnaca.']] },
      { t:{ he:'לא עובד. לדפוק חזק', en:'Out of order. Knock hard' }, lines:[['door', 'מי דופק פה?! ...אה. זה באמת לא עובד.', 'Who is banging down there?! ...Oh. It really is out of order.']] },
      { t:{ he:'גג (בתיאום מראש)', en:'Roof (by appointment)' }, lines:[['door', 'יש תיאום? אין תיאום. לתאם תיאום.', 'Do you have an appointment? No appointment. Make an appointment for an appointment.']] }] },
    { k:'do', free:['amalia'], f:m => { const P = m.g.player; P.hero.an.play('pickup', { fade:.12, rate:1.3, next:'loco' }); m.g.sound.play('cloth_2', { vol:.5 }); m.spawn({ half:{ thing:'tray', at:[DOOR[0], DOOR[1], DOOR[2]], up:.02, s:.5 } }); m.ms.phone.note?.('nimrod', { he:'נמסר! דנה: ״חמישה כוכבים. בלרנקה אין שירות כזה.״ טיפ: אימוג׳י של לב.', en:'Delivered! Dana: "Five stars. There is no such service in Larnaca." Tip: a heart emoji.' }); return true; } },
    // two soups from a real soup kitchen
    { k:'enter', car:'bike', goal:{ he:'חזרה לקטנוע', en:'Back to the scooter' } },
    { k:'go', to:road(SOUP), r:5, in:'bike', cp:{ in:'bike', put:{ bike:road(PIN) } }, goal:{ he:'לאסוף שני מרקים מ־Mr. Marak באבן גבירול', en:'Collect two soups from Mr. Marak on Ibn Gabirol' }, say:[['nimrod', 'עכשיו מרק, פעמיים. מספר ההזמנה 312. במטבח צועקים מספרים כמו בבינגו, רק בלי פרסים.', 'Now soup, twice. Your order number is 312. The kitchen shouts numbers like bingo, only without prizes.']] },
    { k:'counter', at:SOUP, shop:'Mr. Marak', cp:{ at:[SOUP[0], SOUP[1]+.8, PI], put:{ bike:road(SOUP) } }, spawn:{ courier:{ at:[-425.4, 175.6, -2.2], av:'male_adult_12', pose:'idle_waiting', wear:[['mi_wolt', 'chest', [0, -.13, -.31]]] } }, goal:{ he:'להיכנס ולבקש את ההזמנה', en:'Go in and ask for the order' }, goal2:{ he:'ההזמנה שלך: 312. לחכות שיקראו לה', en:'Your order: 312. Wait until it is called' },
      ask:[['kitchen', '312? עוד שתי דקות.', '312? Two more minutes.'], ['courier', 'שתי דקות של מטבח. אני פה מהסיבוב הקודם של הבחירות.', 'Two kitchen minutes. I have been here since the last round of elections.']],
      calls:[['שלוש מאות ושמונה!', 'Three hundred and eight!'], ['מאה ושתים־עשרה!', 'One hundred and twelve!'], ['שלוש מאות עשרים ואחת!', 'Three hundred and twenty-one!'], ['שלוש מאות ושתים־עשרה!', 'Three hundred and twelve!', 1], ['שלוש מאות ושלוש!', 'Three hundred and three!']],
      no:[['kitchen', 'זה סלט בלי עגבנייה, בלי מלפפון ובלי בצל. זה לא שלך. זה בעצם גם לא סלט.', 'That is a salad without tomato, cucumber or onion. It is not yours. It is not really a salad either.'], ['kitchen', 'לאט, לאט. כולם רעבים, רק אתם רצים.', 'Slowly, slowly. Everybody is hungry, only you people run.']],
      got:[['kitchen', '312, שני מרקים. חמים. לא לדבר איתם בדרך.', '312, two soups. Hot. Do not talk to them on the way.']] },
    // rain, and an address that sounds familiar
    { k:'enter', car:'bike', meter:{ heat:HEAT }, weather:'rain', goal:{ he:'מרק לא מחכה. לקטנוע!', en:'Soup does not wait. To the scooter!' } },
    { k:'go', to:road(HOME), r:5, in:'bike', cp:{ in:'bike', put:{ bike:road(SOUP) } }, goal:{ he:'הזמנה 2 מתוך 3: מרק לאלברט, קומה 4', en:'Order 2 of 3: soup for Albert, floor 4' }, say:[['nimrod', 'יורד גשם, אז יש תוספת, וכל העיר נזכרה שהיא רעבה.', 'It is raining, so there is a bonus, and the whole city has remembered that it is hungry.'], ['nimrod', 'השנייה לאלברט, ליד הבימה. קומה רביעית, אין מעלית. מכירים את הסוג.', 'The second is for Albert, near Habima. Fourth floor, no lift. You know the type.']] },
    { k:'pick', ask:{ he:'הכתובת הזאת מוכרת', en:'This address is familiar' }, pick:[
      { t:{ he:'רגע. זה הבית שלי.', en:'Wait. This is my house.' }, lines:[['nimrod', 'מזל טוב! אז אין תירוץ לא למצוא את הכניסה.', 'Congratulations! Then there is no excuse for not finding the entrance.']] },
      { t:{ he:'קומה רביעית? בקושי הגעתי אף פעם לשלישית.', en:'Fourth floor? I barely make it to the third.' }, lines:[['nimrod', 'רגע, זה הבניין שלך? ואף פעם לא עלית עוד קומה? זה כל הסיפור של תל אביב.', 'Wait, that is your building? And you never went up one more floor? That is the whole story of Tel Aviv.']] }] },
    { k:'buzz', at:HOME, cp:{ at:HOME, put:{ bike:road(HOME) } }, goal:{ he:'לצלצל לאלברט', en:'Ring Albert\'s bell' }, head:{ he:'האינטרקום של הבית', en:'The intercom at home' }, note:{ he:'אלברט, קומה 4: ״אצלי כתוב לא לעלות. לעלות.״', en:'Albert, floor 4: "Mine says do not come up. Come up."' }, wrong:m => { m.F.bells = (m.F.bells || 0)+1; m.add('heat', -.04); }, names:() => [
      { t:{ he:'פלד', en:'Peled' }, lines:[['door', 'לא הזמנתי. ואם כבר עולים, אפשר בדרך למטה לקחת את הזבל?', 'I did not order. But since you are coming up, could you take my rubbish on the way down?']] },
      { t:{ he:'ד״ר ארבל · נא לצלצל', en:'Dr Arbel · please ring' }, lines:[['door', 'כתוב ״נא לצלצל״. לא כתוב שאני עונה.', 'It says "please ring". It does not say that I answer.']] },
      { t:{ he:'השותפים', en:'The flatmates' }, lines:[['door', 'מי מאיתנו הזמין? ...אף אחד. אבל אנחנו מסכימים.', 'Which of us ordered? ...Nobody. But we agree to it.']] },
      { t:{ he:'ז׳קלין', en:'Jacqueline' }, lines:[['door', 'שלוש שנים אני פה, והמרק אף פעם לא אליי.', 'Three years I have lived here, and the soup is never for me.']] },
      { t:{ he:'(בלי שם. זה הפעמון שלי)', en:'(no name. that is my bell)' }, lines:[['door', '...', '...'], ['nimrod', 'צלצלת לעצמך? ואף אחד לא ענה? יש על זה ספרים שלמים. כתבתי אחד.', 'You rang your own bell? And nobody answered? There are whole books about that. I wrote one.']] },
      { t:{ he:'גג. לא לעלות', en:'Roof. Do not come up' }, ok:1, lines:[['albert', 'סוף סוף! לעלות, לעלות. לאט. המדרגות מכירות אותי, לא אותך.', 'At last! Come up, come up. Slowly. The stairs know me, not you.']] },
      { t:{ he:'משפחת ביטון־וייס', en:'Biton-Weiss family' }, lines:[['door', 'לא עכשיו! אנחנו באמצע ריב על חניה.', 'Not now! We are in the middle of a fight about parking.']] }] },
    { k:'climb', floor:4, spawn:m => { const q = m.g.home.pt(-.55, m.g.home.Y[4], -1.45); return { albert:{ at:[q[0], q[2], m.g.home.p.yaw+PI/2, q[1]], fixed:1, pose:'idle_waiting' } }; }, goal:{ he:'לעלות לקומה 4', en:'Climb to the fourth floor' }, on:{
      1:once('a1', ['albert', 'זאת הייתה הקלה!', 'That was the easy one!']), 2:m => { if (!m.F.a2) m.g.home.at.stairT = m.g.time; once('a2', ['albert', 'בשנייה תמיד נכבה האור. ועד הבית קורא לזה אווירה.', 'On the second the light always goes out. The house committee calls it atmosphere.'])(m); }, 3:once('a3', ['albert', 'השלישית, זה שלך? שמעתי. יש לך טלוויזיה טובה.', 'The third, is that yours? I have heard. You have a good television.']) } },
    { k:'scene', after:m => { m.F.hot = m.X.get('heat')?.v ?? 0; }, shots:m => [
      { two:['me', 'albert'], say:m.X.get('heat')?.v > .3 ? [
        ['albert', 'ארבע קומות, ולא נשפך כלום. כבוד.', 'Four floors, and nothing spilled. Respect.']] : [
        ['albert', 'ארבע קומות, ונשאר גם מרק. כבוד.', 'Four floors, and there is even some soup left. Respect.']] },
      { two:['me', 'albert'], say:[
        ['albert', 'גם אני הייתי שליח. בשנת שישים, קרח, על הגב. גם אז הבטיחו לי: השנה תהיה מעלית.', 'I was a courier too. In nineteen sixty, ice, on my back. Even then they promised me: this year there will be a lift.'],
        ['albert', 'האפליקציה הייתה רחל מהחלון. צעקה ״קרח!״, ועליתי.', 'The app was Rachel at the window. She shouted "Ice!", and up I went.']] },
      { two:['me', 'albert'], pick:[
        { t:{ he:'וכמה כוכבים היא נתנה?', en:'And how many stars did she give?' }, lines:[['albert', 'התחתנו. חמישים וחמש שנה. זה היה הדירוג.', 'We got married. Fifty-five years. That was the rating.']] },
        { t:{ he:'המרק מתקרר.', en:'The soup is getting cold.' }, lines:[['albert', 'שיתקרר. גם רחל אמרה את זה, וישבנו חמישים וחמש שנה.', 'Let it. Rachel used to say that too, and we sat for fifty-five years.']] }] },
      { two:['me', 'albert'], say:[
        ['albert', 'היום אני מזמין מרק שלוש פעמים בשבוע. אני לא אוהב מרק. אני אוהב שמצלצלים.', 'These days I order soup three times a week. I do not like soup. I like it when the bell rings.']] },
      { two:['me', 'albert'], pick:[
        { t:{ he:'יש לי דקה.', en:'I have a minute.' }, set:{ stay:1 }, f:m => m.add('heat', -.12), lines:[
          ['albert', 'דקה? כולם אומרים לי ״להתראות״ עוד לפני ״שלום״.', 'A minute? Everybody tells me "goodbye" before "hello".'],
          ['albert', 'אז רק דבר אחד. הטלוויזיה שלך, מלמטה. אפשר קצת יותר חזק? אני באמצע העונה.', 'Then just one thing. Your television, downstairs. Could it be a little louder? I am in the middle of the season.']] },
        { t:{ he:'יש לי עוד הזמנה.', en:'I have one more order.' }, lines:[
          ['albert', 'לרוץ, לרוץ. גם הקרח לא חיכה לאף אחד.', 'Run, run. The ice never waited for anybody either.']] }] },
      { two:['me', 'albert'], say:[
        ['albert', 'וזה בשבילך. שלושה שקלים. בשנת שישים זה היה שכר דירה.', 'And this is for you. Three shekels. In nineteen sixty that was the rent.']], do:m => m.ms.pay(3, { he:'טיפ מאלברט', en:'Tip from Albert' }) }] },
    // the last order leads back to where it began
    { k:'enter', car:'bike', dark:1, cp:{ at:[HOME[0], HOME[1]-.4, PI], put:{ bike:road(HOME) } }, drop:['albert'], fx:m => { if (!m.ms.dark) return; m.ms.stand(HOME[0], HOME[1]+.2, 0); }, goal:{ he:'לרדת זה תמיד קל יותר. לקטנוע!', en:'Down is always easier. To the scooter!' } },
    { k:'go', to:'kiosk_road', r:5, in:'bike', cp:{ in:'bike', put:{ bike:road(HOME) } }, drop:['nimrod','stool','mazal'], goal:{ he:'הזמנה 3 מתוך 3: מרק ל״מ. ס.״, קפלן', en:'Order 3 of 3: soup for "M. S.", Kaplan' }, say:[['nimrod', 'האחרונה מוזרה. ״מ. ס., קפלן, ליד הקיוסק. לא לצלצל. לא לצעוק. לבוא מאחורה.״', 'The last one is strange. "M. S., Kaplan, next to the kiosk. Do not ring. Do not shout. Come round the back."'], ['nimrod', 'ליד הקיוסק? אני יושב ליד הקיוסק. אין פה אף מ. ס.', 'Next to the kiosk? I am sitting next to the kiosk. There is no M. S. here.']] },
    { k:'go', to:BACK, r:1.6, on:'foot', spawn:{ mazal:{ at:[BACK[0]-1.5, BACK[1], PI/2], pose:'idle_look_around', fixed:1 } }, goal:{ he:'לבוא מאחורי הקיוסק. בשקט', en:'Go round the back of the kiosk. Quietly' } },
    { k:'scene', meter:{ heat:null }, weather:'cloudy', shots:() => [
      { two:['me', 'mazal'], say:[['mazal', 'ששש! מהר, לפני שמישהו רואה.', 'Shhh! Quick, before anybody sees.']] },
      { two:['me', 'mazal'], pick:[
        { t:{ he:'״מ. ס.״ זה ״מזל סבתא״?', en:'"M. S." is "Mazal Savta"?' }, lines:[['mazal', 'זה שם מקצועי. כמו של זמרים.', 'It is a professional name. Like singers have.']] },
        { t:{ he:'מרק? ומה עם הפלאפל?', en:'Soup? And what about the falafel?' }, lines:[['mazal', 'שלושים שנה אני אוכלת פלאפל. מותר לי מרק.', 'For thirty years I have been eating falafel. I am allowed soup.']] }] },
      { two:['me', 'mazal'], say:[['mazal', 'ואף מילה. אם גדי שומע, הוא מדפיס את זה על שלט.', 'And not a word. If Gadi hears of it, he prints it on a sign.']] },
      { two:['mazal', 'nimrod'], do:m => { m.spawn({ nimrod:{ at:[BACK[0]+2.2, BACK[1]-2.4, -1.9] } }); m.A.nimrod.go(BACK[0]+1.2, BACK[1]-.9, { direct:1 }); }, say:[
        ['nimrod', 'מישהו פה אוכל מרק?', 'Is somebody eating soup here?'],
        ['mazal', 'והנה, הוא הולך! נס של קפלן!', 'And look, he walks! The miracle of Kaplan!']] },
      { two:['me', 'nimrod'], say:[
        ['nimrod', 'העקב עבר לפני שעה. אבל היא הביאה לי מנה, תה וכרית. פעם ראשונה שמישהו עושה אליי משלוח.', 'The ankle got better an hour ago. But she brought me a portion, tea and a cushion. The first time anybody delivered something to me.']] },
      { two:['me', 'nimrod'], pick:[
        { t:{ he:'אז התיק חוזר אליך?', en:'So the bag goes back to you?' }, lines:[['nimrod', 'יש לי עוד אחד. התיק הזה נשאר איתך. הוא ראה יותר דירות בתל אביב מכל מתווך.', 'I have another one. This bag stays with you. It has seen more flats in Tel Aviv than any agent.']] },
        { t:{ he:'והדוקטורט?', en:'And the doctorate?' }, lines:[['nimrod', 'התזה שלי הייתה: האם מישהו באמת מגיע. התשובה: כן, אבל לכניסה הלא נכונה. התיק שלך.', 'My thesis was: does anybody ever really arrive. The answer: yes, but at the wrong entrance. The bag is yours.']] }] }] },
  ],
  end:[{ who:'albert', after:26, t:{ he:'המרק היה פושר, השיחה חמה. קומה 4. מצלצלים גם בלי מרק.', en:'The soup was lukewarm, the talk was warm. Floor 4. You can ring without soup too.' } }],
  tale:[['סבתא מזל הזמינה מרק ממישהו אחר. בסתר. מאחורי הקיוסק של עצמה', 'Savta Mazal ordered soup from somebody else. In secret. Behind her own kiosk'], ['{שליח|שליחה} עם תיק כחול {עלה|עלתה} ארבע קומות ו{גילה|גילתה} שזה הבניין {שלו|שלה}', 'A courier with a blue bag climbed four floors and found out it was the courier\'s own building']],
  fame:[['זה התיק הכחול מהגשם! ראיתי אותך מהמרפסת. אני הזמנתי פיצה ממול, מרוב רגש.', 'The blue bag from the rain! I saw you from the balcony. I was so moved that I ordered a pizza from across the street.'], ['שליחות זה כמו זוגיות: כתוב ״בדרך״, ולך תדע.', 'Deliveries are like relationships: it says "on the way", and who knows.']],
};
