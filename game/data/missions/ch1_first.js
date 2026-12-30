// First Shift: three deliveries for Savta Mazal, the last customer is a spy with a digital scale.
// cold falafel costs the bonus, never the mission
const COLD = [['mazal', 'שמעתי שהפלאפל התקרר. נו, גם אני התקררתי השנה. להמשיך!', 'I hear the falafel went cold. Well, I caught a cold this year too. Carry on!'], ['mazal', 'קר זה לא נורא. נגיד שזה שף.', 'Cold is not so bad. We will say it is a chef\'s dish.']];
const HOT = { label:{ he:'חום הפלאפל', en:'Falafel heat' }, v:1, rate:-1/140, tick(m, q) { if (q.v <= 0 && !q.told && !m.ms.talk.busy) { q.told = true; m.F.cold = (m.F.cold || 0)+1; m.ms.talk.say([COLD[(m.F.cold-1)%COLD.length]]); } } };
const bike = { car:'scooter', at:'kiosk_bike', c1:[.72,.10,.05], c2:[.9,.86,.76], need:1, name:{ he:'הקטנוע', en:'the scooter' } };
const warm = m => m.add('hot', .5);
const FLIGHT = ['slip', [120, -58.9], [215, -58.9]];
const WAITS = [[['rafi', 'גדי? כן, אני בדרך! לא, לא עומד, מי אמר שאני עומד?', 'Gadi? Yes, I am on my way! No, I am not standing still, who says I am standing still?']], [['rafi', 'רגע, יש הודעה בקבוצה של הבניין...', 'Hang on, there is a message in the house committee group...']], [['rafi', 'אדום זה אדום. גם לגנבים יש רישיון.', 'Red means red. Thieves have a licence too.']]];
const SPY = [['rafi', 'היי! זה קטנוע מושכר!', 'Hey! This scooter is rented!'], ['rafi', 'לא על הברך! יש לי כמון בכיס!', 'Not the knee! I have cumin in my pocket!'], ['rafi', 'גדי לא משלם לי על זה!', 'Gadi does not pay me for this!']];
export const FIRST = {
  id:'first', title:{ he:'משמרת ראשונה', en:'First Shift' }, sub:{ he:'שלוש מנות, קטנוע אחד, אפס סבלנות', en:'Three portions, one scooter, zero patience' }, who:'mazal', at:'counter', road:[-116,-62.6,1.4], host:{ at:'mazal', fixed:1, ground:.28, pose:'work_counter' }, around:{ bike }, pay:250, hours:16.2, weather:'clear',
  invite:{ he:'נשמה, השליח שלי ברח עם הטחינה. יש לי שלוש הזמנות, קטנוע אחד ואפס סבלנות. בדוכן בקפלן, עכשיו.', en:'Sweetheart, my courier ran off with the tahini. I have three orders, one scooter and zero patience. The kiosk on Kaplan, now.' },
  bump:(m, dv) => m.add('hot', -Math.min(.12, dv*.012)),
  bonus:[{ t:{ he:'בלי אף תאונה', en:'Not a single crash' }, ok:m => m.dents === 0 }, { t:{ he:'הפלאפל הגיע רותח', en:'Delivered piping hot' }, ok:m => m.F.hot > .55 }, { t:{ he:'רפי קיבל דחיפה או שתיים', en:'Rafi got a nudge or two' }, ok:m => m.F.bumps > 0 }],
  steps:[
    { k:'talk', who:'mazal', r:3.4, now:1, spawn:{ mazal:{ at:'mazal', fixed:1, ground:.28, pose:'work_counter' }, bike }, lines:[
      ['mazal', 'סוף סוף. פנים שאפשר לסמוך עליהן, פחות או יותר. ידיים נקיות?', 'At last. A face one can trust, more or less. Clean hands?'],
      ['me', 'נקיות יחסית לתל אביב.', 'Clean for Tel Aviv.'],
      ['mazal', 'השליח שלי ברח עם הטחינה, והערב כל קפלן רעב. שני הצדדים.', 'My courier ran off with the tahini, and tonight all of Kaplan is hungry. Both sides.'],
      ['mazal', 'פלאפל נשאר חם שתי דקות. אחרי זה הוא כדור פטאנק.', 'Falafel stays hot for two minutes. After that it is a petanque ball.'],
      ['mazal', 'וכלל ברזל: לא שואלים לקוח למי הוא מצביע. שואלים רק עם חריף או בלי.', 'And an iron rule: never ask a customer who he votes for. Only ask spicy or not.']],
      pick:[{ t:{ he:'ואם לקוח לא רוצה חריף?', en:'And if he does not want it spicy?' }, lines:[['mazal', 'אז הוא לא רעב, הוא סתם עובר אורח. לזוז!', 'Then he is not hungry, he is just passing by. Move!']] }, { t:{ he:'כמה משלמים פה?', en:'What does it pay?' }, lines:[['mazal', 'מאתיים וחמישים שקל וארוחה. על הארוחה אין ויכוח. לזוז!', 'Two hundred and fifty shekels and a meal. The meal is not up for discussion. Move!']] }] },
    { k:'enter', car:'bike', cp:{ at:'counter' }, goal:{ he:'לעלות על הקטנוע של סבתא מזל', en:'Get on Savta Mazal\'s scooter' } },
    { k:'go', to:'dor', r:5, in:'bike', meter:{ hot:HOT }, spawn:{ dor:{ at:'c_dor', pose:'idle_waiting' } }, goal:{ he:'למסור את המנה הראשונה: דור מדוכן הדגלים', en:'Deliver the first portion: Dor from the flag stand' }, say:[['mazal', 'הראשון זה דור, מדוכן הדגלים. הרבה חמוצים, מעט פוליטיקה.', 'The first one is Dor from the flag stand. Many pickles, little politics.']] },
    { k:'talk', who:'dor', r:3, goal:{ he:'לתת לדור את המנה', en:'Give Dor his portion' }, lines:[
      ['dor', 'זה שלי! אני על הרגליים מחמש בבוקר.', 'That is mine! I have been on my feet since five in the morning.'],
      ['dor', 'אותו דגל אני מוכר לשני הצדדים. חצי מנופפים ביד ימין, חצי ביד שמאל. ספק אחד.', 'I sell the same flag to both sides. Half wave it with the right hand, half with the left. One supplier.'],
      ['me', 'עם חריף?', 'Spicy?'],
      ['dor', 'הרבה. ורק לא לספר ליאיר, זה עם התוף, שגם אני מזמין מסבתא מזל. יש בינינו מתח.', 'Lots. Just do not tell Yair, the one with the drum, that I order from Savta Mazal too. There is tension between us.']], after:warm },
    { k:'go', to:'yair', r:5, in:'bike', cp:{ in:'bike', put:{ bike:'c_dor_road' } }, spawn:{ yair:{ at:'c_yair', pose:'drum_march' } }, goal:{ he:'המנה השנייה: יאיר המתופף', en:'The second portion: Yair the drummer' }, say:[['mazal', 'השני זה יאיר עם התוף. לא להתקרב עם אוזניים פתוחות.', 'The second is Yair with the drum. Do not come close with open ears.']] },
    { k:'talk', who:'yair', r:3, goal:{ he:'לתת ליאיר את המנה', en:'Give Yair his portion' }, lines:[
      ['yair', 'רגע, הידיים רועדות. שעתיים תיפוף בלי גרם סוכר.', 'Wait, my hands are shaking. Two hours of drumming without a gram of sugar.'],
      ['yair', 'עם חריף, ברור. ואם עוברים ליד דוכן הדגלים, לא מילה לדור. הוא חושב שאני מזמין סושי.', 'Spicy, of course. And if you pass the flag stand, not a word to Dor. He thinks I order sushi.'],
      ['me', 'הסוד שלך שמור אצלי. גם שלו.', 'Your secret is safe with me. So is his.'],
      ['yair', 'רגע... של מי?', 'Wait... whose?']], after:m => { m.F.hot = m.X.get('hot')?.v; warm(m); } },
    { k:'go', to:'rafi', r:5, in:'bike', cp:{ in:'bike', put:{ bike:'c_yair_road' } }, spawn:{ rafi:{ at:'c_rafi', pose:'idle_look_around' }, get:{ car:'scooter', at:'c_rafi_bike', c1:[.30,.06,.36], c2:[.95,.95,.9] } }, goal:{ he:'מנה אחרונה, על שם ״ממש לא גדי״', en:'Last portion, in the name of "Definitely Not Gadi"' }, say:[['mazal', 'נשמה, ההזמנה האחרונה מוזרה. על שם ״ממש לא גדי״, וכל רכיב בשקית נפרדת.', 'Sweetheart, the last order is strange. In the name of "Definitely Not Gadi", every ingredient in its own bag.']] },
    { k:'talk', who:'rafi', r:3, goal:{ he:'למסור את המנה האחרונה', en:'Hand over the last portion' }, meter:{ hot:null }, lines:[
      ['rafi', 'שלום. אני לקוח רגיל לגמרי. עם משקל דיגיטלי.', 'Hello. I am a perfectly ordinary customer. With a digital scale.'],
      ['me', 'ואלה מלקחיים?', 'And those are tweezers?'],
      ['rafi', 'כמון... כוסברה... שלושה עשר גרם... ומה זה, פתק? ״המתכון של מזל״?!', 'Cumin... coriander... thirteen grams... and what is this, a note? "Mazal\'s recipe"?!'],
      ['me', 'רגע, הפתק הזה לא חלק מהמנה.', 'Hold on, that note is not part of the dish.'],
      ['rafi', 'עכשיו הוא חלק מהעתיד שלי! גדי, אני בדרך!', 'Now it is part of my future! Gadi, I am on my way!']] },
    { k:'enter', car:'bike', cp:{ at:'c_rafi_near', put:{ bike:'c_rafi_road' } }, goal:{ he:'מהר, על הקטנוע!', en:'Quick, on the scooter!' }, music:'music_chase_1', fx:m => { m.A.rafi.board(m.A.get, 0); m.A.get.drive(m.path(FLIGHT), { v:7.5, end:8, hold:() => m.t < 1.4 && m.s?.k === 'enter' }); } },
    { k:'chase', car:'get', path:FLIGHT, in:'bike', v:14, lose:260, max:150, keep:{ near:12, far:58 }, waits:WAITS, enough:[['mazal', 'להירגע! אני כבר רואה אותו מגיע אליי. לחזור לקפלן בנחת, בלי סלטות.', 'Calm down! I can already see him coming my way. Come back to Kaplan nice and easy, no somersaults.']], goal2:{ he:'לחזור לקיוסק של סבתא מזל. רפי בדרך לשם', en:'Go back to Savta Mazal\'s kiosk. Rafi is on his way there' }, until:(m, a) => Math.hypot(a.x+105, a.z+61.5) < 26, on:(m, n) => { const L = SPY[(n-1)%SPY.length]; if (!m.ms.talk.busy) m.ms.talk.say([L]); }, goal:{ he:'לא לאבד את רפי! הוא חייב לעבור בקפלן', en:'Do not lose Rafi! He has to come along Kaplan' }, lost:{ he:'רפי הגיע לגדי עם הפתק', en:'Rafi reached Gadi with the note' }, say:[['mazal', 'הפתק שלי?! כדי להגיע לעזריאלי הוא חייב לעבור לידי. רק לדחוף אותו לכיוון שלי, אני כבר אסתדר.', 'My note?! To get to Azrieli he has to pass me. Just push him my way, I will manage.']], after:m => { m.F.bumps = m.hits; } },
    { k:'scene', music:null, zone:[-105, -62, 52], shots:m => [
      { cam:[-93.5,.75,-57.4], look:'get', lh:.9, fov:46, t:2.2, hard:1, do:() => { const a = m.A.get; m.ms.stand(-106.6, -57.2, 2.4); m.A.bike.place(-110.5, -58.6, 1.5); a.place(-131, -61.7, 1.57, 12); a.drive([[-104, -61.7], [-60, -60]], { v:12.5, raw:1, end:12 }); m.drop('mazal'); m.spawn({ mazal:{ at:'curb', pose:'arms_crossed', fixed:1 } }); } },
      { cam:[-96,1.1,-56.6], look:[-101,.5,-61.6], fov:50, t:1.7, hard:1, do:() => { const g = m.g, a = m.A.get, r = m.A.rafi; a.stop(); a.place(-96.4, -62.6, 2.3); r.leave(true); m.drop('rafi'); m.spawn({ rafi:{ at:'slip', yaw:2.7, pose:'sit_ground', fixed:1, eye:.95 } }); const y = g.city.T(-101, -61.6); g.particles.emit('dust', -101, y+.3, -61.6, 5, [1.2,1,0], 1.4, { w:1.4, size:.6, c:[.93,.88,.76] }); g.particles.emit('water', -101, y+.3, -61.6, 90, [1.6,3.6,.3], 2.6, { w:1.2, size:.7, c:[.93,.86,.70], o:2 }); g.sound.play('body_fall', { vol:.9 }); g.sound.play('metal_clang', { vol:.5 }); } },
      { two:['mazal', 'rafi'], say:[
        ['rafi', 'זה... זה טחינה?!', 'Is this... is this tahini?!'],
        ['mazal', 'גולמית. מהיקרה. להגיד תודה.', 'Raw. The expensive one. Say thank you.']] },
      { two:['me', 'mazal'], say:[
        ['me', 'הנה הפתק. רגע... הוא ריק.', 'Here is the note. Wait... it is empty.'],
        ['mazal', 'ברור שהוא ריק. שלושים שנה גדי שולח אליי גנבים, ושלושים שנה אני רק מחליפה פתק.', 'Of course it is empty. For thirty years Gadi has been sending me thieves, and for thirty years I just change the note.']] },
      { two:['mazal', 'rafi'], say:[
        ['rafi', 'אז מה המתכון?', 'So what is the recipe?'],
        ['mazal', 'לטגן טרי, ולהגיש לכולם. בוא, חמוד, לשבת. גם מרגלים צריכים לאכול.', 'Fry it fresh and serve everybody. Come, sweetie, sit down. Even spies have to eat.']] }] },
  ],
  // afterwards: what strangers tell each other about it (tale), what passers-by say to the player (fame)
  tale:[['סבתא מזל עצרה גנב של מתכונים עם טחינה גולמית, ו{מישהו|מישהי} על קטנוע {הביא|הביאה} לה אותו עד הדוכן', 'Savta Mazal stopped a recipe thief with raw tahini, and somebody on a scooter drove him right up to her kiosk'], ['המתכון הסודי של סבתא מזל הוא דף ריק. שלושים שנה גונבים לה דף ריק', 'Savta Mazal\'s secret recipe is an empty sheet. For thirty years people have been stealing an empty sheet from her']],
  fame:[['זה מהפלאפל של סבתא מזל! ראיתי את המרדף מהמרפסת. עשר.', 'From Savta Mazal\'s falafel! I saw the chase from my balcony. Ten out of ten.'], ['סליחה, רק שאלה אחת: שלושה עשר גרם של מה?', 'Excuse me, only one question: thirteen grams of what?'], ['סבתא מזל סיפרה לכל התור. לכל התור! חיכיתי שעה, והיה שווה.', 'Savta Mazal told the whole queue. The whole queue! I waited an hour, and it was worth it.']],
  later:{ gift:'food', say:[
    [['mazal', 'נשמה! לשבת, לאכול. אצלי מי שרודף אחרי גנבים לא משלם.', 'Sweetheart! Sit, eat. At my place whoever chases thieves does not pay.'], ['me', 'ומי שלא רודף?', 'And whoever does not?'], ['mazal', 'משלם, אבל עם חיוך.', 'Pays, but with a smile.']],
    [['mazal', 'גדי פתח דוכן לידי. קוראים לו ״כמעט מזל״.', 'Gadi has opened a stall next to mine. It is called "Almost Mazal".'], ['me', 'והפלאפל?', 'And the falafel?'], ['mazal', 'כמעט פלאפל.', 'Almost falafel.']],
    [['mazal', 'שני הצדדים עומדים אצלי באותו תור. ביקשו חריף, והסכימו שזה לא מספיק חריף. היסטוריה!', 'Both sides stand in the same queue here. They asked for hot sauce and agreed that it is not hot enough. History!'], ['mazal', 'הנה מנה. ולא להגיד תודה, להגיד עוד.', 'Here, a portion. Do not say thank you, say more.']] ] },
  end:[{ who:'gadi', after:9, t:{ he:'שאלה תאורטית לחלוטין: מה זה ״לטגן טרי״? באיזו טמפרטורה??', en:'A purely theoretical question: what does "fry it fresh" mean? At what temperature??' } }],
};
