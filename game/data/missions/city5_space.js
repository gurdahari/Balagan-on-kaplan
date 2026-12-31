// One Parking Space: a mother keeps a space in front of the house with a kitchen chair, because her son comes to eat if there is parking. Whoever sits, keeps it.
import { getin } from '../../js/missions/kit.js';
const PI = Math.PI, S = [-665.54, -281.24, -.08], L = 7.6;
/** a metres along the street (the way the traffic goes), b metres to the right: towards the pavement of her house, number 13. yaw 0 = along the street, PI/2 = towards the house */
const pt = (a, b, yaw = 0) => { const s = Math.sin(S[2]), c = Math.cos(S[2]); return [S[0]+s*a-c*b, S[1]+c*a+s*b, S[2]-yaw]; }, cam = (a, b, h) => { const q = pt(a, b); return [q[0], h, q[1]]; };
const GATE = [-668.2, -279.1], DOOR = [-671.9, -280.9], CHAIR = pt(.1, .05, PI/2), IN = { x:S[0], z:S[1], yaw:S[2], side:1 };
const ROW = { front:{ car:'suv', at:pt(L/2+2.45, .05), c1:[.80,.80,.78] }, back:{ car:'hatch', at:pt(-L/2-2.25, .1), c1:[.50,.10,.10] }, chair:{ thing:'chair', at:CHAIR } };
const BLUE = { car:'hatch', c1:[.16,.34,.62], c2:[.05,.05,.06], need:1, name:{ he:'הרכב של אורי', en:'Uri\'s car' } };
const sits = (m, k) => m.A[k]?.sitOn({ x:CHAIR[0], y:m.g.city.T(CHAIR[0], CHAIR[1])+.02, z:CHAIR[1], yaw:CHAIR[2] });
export const SPACE = {
  id:'space', draft:1, title:{ he:'חניה אחת', en:'One Parking Space' }, sub:{ he:'ממש מול הבית. מאז עשר בבוקר', en:'Right in front of the house. Since ten in the morning' }, after:'sofa', ch:'W', who:'margalit', from:'mazal', at:pt(.4, 1.9, -PI/2), host:{ at:CHAIR, fixed:1 }, around:{ chair:ROW.chair }, pay:190, hours:12.4, weather:'clear', cast:['margalit','uri','zvika','shuki'],
  invite:{ he:'אישה יושבת על כיסא מטבח באמצע רחוב שמריהו לוין ולא זזה. לא הפגנה, נשמה. חניה.', en:'A woman is sitting on a kitchen chair in Shmaryahu Levin Street and will not move. Not a demonstration, sweetheart. Parking.' },
  bump:(m, dv) => { if (m.s?.k === 'parkin') m.F.touch = 1; },
  bonus:[{ t:{ he:'כל נהג, במילה הראשונה', en:'Every driver with the first word' }, ok:m => !m.F.no }, { t:{ he:'בלי לגעת בפגוש', en:'Not a bumper touched' }, ok:m => !m.F.touch }, { t:{ he:'המרק עוד רותח', en:'The soup is still boiling' }, ok:m => (m.F.soup || 0) > 30 }],
  steps:[
    { k:'scene', spawn:{ ...ROW, margalit:{ at:CHAIR, fixed:1 } }, fx:m => sits(m, 'margalit'), shots:() => [
      { cam:cam(-3.2, 2.7, 1.7), look:'margalit', fov:42, t:3, say:[['margalit', 'תפוס.', 'Taken.']] },
      { two:['me', 'margalit'], pick:[
        { t:{ he:'אין פה רכב.', en:'There is no car here.' }, lines:[['margalit', 'יש. הוא בדרך. מחיפה.', 'There is. It is on its way. From Haifa.']] },
        { t:{ he:'כמה זמן כבר?', en:'How long already?' }, lines:[['margalit', 'מעשר. הבאתי תרמוס.', 'Since ten. I brought a thermos.']] }] },
      { on:'margalit', off:[1.0, 1.3, 1.3], look:'margalit', fov:36, say:[['margalit', 'הבן שלי בא לאכול אם יש חניה. אז היום יש חניה.', 'My son comes to eat if there is parking. So today there is parking.'], ['margalit', 'רק שהמרק על האש. שבע דקות. לעמוד פה ולא לזוז. מי שזז, איבד את תל אביב.', 'Only the soup is on the stove. Seven minutes. Stand here and do not move. Whoever moves has lost Tel Aviv.']] }] },
    { k:'reserve', at:IN, len:L, cars:0, cp:{ at:pt(.3, 1.2, -PI/2) }, spawn:ROW, fx:(m, quiet) => { const a = m.A.margalit; if (!a?.p) return; a.p.state = 'stand'; a.go(...GATE, { direct:true, v:1.4, then:() => m.A.margalit === a && a.go(...DOOR, { direct:true, v:1.3, then:() => m.A.margalit === a && m.drop('margalit') }) }); }, goal:{ he:'לשמור על החניה של מרגלית', en:'Keep Margalit\'s parking space' }, wrong:m => { m.F.no = 1; },
      tells:[[1, [['margalit', '(מהחלון) מה קורה שם?! יש חניה?!', '(from the window) What is going on down there?! Is there parking?!']]], [3, [['margalit', '(מהחלון) עוד שתי דקות! המרק עקשן!', '(from the window) Two more minutes! The soup is stubborn!']]]],
      of:[
        { car:'suv', c1:[.10,.10,.11], from:1, who:'c_suv', head:{ he:'הג׳יפ', en:'The jeep' }, ask:[['c_suv', 'סליחה, זה רכב?', 'Excuse me, is this a car?']], ways:[
          { t:{ he:'שומרים פה מקום.', en:'This space is being kept.' }, lines:[['c_suv', 'למי? לאוויר? האוויר חונה פה בחינם מאז 1948.', 'For whom? For the air? The air has parked here for free since 1948.']] },
          { t:{ he:'עדיין לא.', en:'Not yet.' }, ok:1, lines:[['c_suv', 'אז להגיד לי כשכן. אני באוטו. בשנה הקרובה.', 'Then tell me when it is. I will be in the car. For the next year.']] },
          { t:{ he:'זה של אמא של מישהו.', en:'It belongs to somebody\'s mother.' }, ok:1, lines:[['c_suv', '...אמא? ...בסדר. עם אמא לא מתעסקים.', '...A mother? ...All right. One does not mess with a mother.']] }] },
        { car:'hatch', c1:[.86,.86,.84], from:-1, who:'c_two', head:{ he:'הבעל', en:'The husband' }, ask:[['c_two', 'שתי דקות! אני רק מוריד את אשתי.', 'Two minutes! I am only dropping off my wife.']], ways:[
          { t:{ he:'שתי דקות? בסדר.', en:'Two minutes? All right.' }, lines:[['c_two', 'תודה! שתי דקות! אולי יומיים!', 'Thank you! Two minutes! Two days at most!'], ['margalit', '(מהחלון) על גופתי!', '(from the window) Over my dead body!']] },
          { t:{ he:'אין דבר כזה שתי דקות.', en:'There is no such thing as two minutes.' }, ok:1, lines:[['c_two', 'אשתי אומרת שזה נכון. היא גם אומרת שידעתי.', 'My wife says that is true. She also says that I knew.']] },
          { t:{ he:'שתרד תוך כדי נסיעה.', en:'She can get out while you drive.' }, lines:[['c_two', 'ניסינו. היא חזרה עם דוח.', 'We tried. She came back with a ticket.']] }] },
        { who:'shuki', ask:[['shuki', 'או! מה יש לנו פה? חמישה־עשר מטר, קומת קרקע, אוויר מכל הכיוונים!', 'Oh! What have we here? Fifteen square metres, ground floor, air from every side!']], ways:[
          { t:{ he:'זאת חניה.', en:'This is a parking space.' }, lines:[['shuki', 'זאת הייתה חניה. עכשיו זה ״סטודיו פתוח״. ארבע שש מאות, לא כולל אספלט.', 'It was a parking space. Now it is an "open studio". Four thousand six hundred, asphalt not included.']] },
          { t:{ he:'יש דיירת. היא רק עלתה למרק.', en:'There is a tenant. She only went up to see to the soup.' }, ok:1, lines:[['shuki', 'דיירת מוגנת?! לא נגעתי, לא ראיתי, לא הייתי!', 'A protected tenant?! I touched nothing, saw nothing, was never here!']] },
          { t:{ he:'יש כבר ארבעים איש לפניך.', en:'Forty people came before you.' }, ok:1, lines:[['shuki', 'ארבעים? אז המחיר עלה! אני רץ להביא שלט.', 'Forty? Then the price has gone up! I am running to get a sign.']] }] },
        { who:'zvika', ask:[['zvika', 'אסור לשמור חניה עם כיסא. אסור גם עם אדם. אדם ליד כיסא, זה... רגע, אני צריך לבדוק.', 'It is forbidden to keep a space with a chair. Also with a person. A person next to a chair, that is... wait, I have to look it up.']], ways:[
          { t:{ he:'אז לרשום דוח לכיסא.', en:'Then give the chair a ticket.' }, lines:[['zvika', 'רשמתי. איפה השמשה?', 'I have written it. Where is the windscreen?']] },
          { t:{ he:'אפשר לשלם על הכיסא. לפי שעה.', en:'The chair can pay. By the hour.' }, ok:1, f:m => m.ms.pay(-7, { he:'חניה: כיסא, שעה אחת', en:'Parking: chair, one hour' }), lines:[['zvika', 'מספר רכב? ...יש לו ארבע רגליים. זה כמעט. שעה.', 'Registration number? ...It has four legs. That is close. One hour.']] },
          { t:{ he:'זה של מרגלית.', en:'It is Margalit\'s.' }, ok:1, lines:[['zvika', 'מרגלית?! למה לא אמרו! פעם אחת היא ביטלה לי דוח. לי. אני הפקח.', 'Margalit?! Why did nobody say so! She once cancelled a ticket of mine. Mine. And I am the warden.']] }] }] },
    { k:'call', who:'uri', cp:{ at:pt(.3, 1.2, -PI/2) }, spawn:{ ...ROW, zvika:{ at:pt(-.6, 1.5, PI/2), fixed:1, pose:'arms_crossed' } }, goal:{ he:'הטלפון של מרגלית מצלצל על הכיסא', en:'Margalit\'s phone is ringing on the chair' }, lines:[['uri', 'אמא? סיבוב שישי. אין חניה. עוד סיבוב אחד ואני חוזר לחיפה. נדבר בשבת.', 'Mum? Sixth round. There is no parking. One more round and I am going back to Haifa. We will talk on Saturday.']] },
    { k:'scene', spawn:{ blue:{ ...BLUE, at:[-592.4, -300, .1], drive:1 }, uri:{ at:[-590, -300, 0] } }, fx:m => m.A.uri.board(m.A.blue, 0), shots:() => [
      { two:['me', 'zvika'], say:[['zvika', 'הוא נוסע?! לרוץ, לרוץ! אני בהפסקה. אני יושב.', 'He is leaving?! Run, run! I am on my break. I will sit.']], do:m => m.g.after(1.6, () => m.A.zvika && sits(m, 'zvika')) }] },
    { k:'flag', cp:{ at:pt(.3, 1.6, PI/2) }, car:'blue', v:6.2, round:[[-664, -262], [-668, -224], [-676, -152], [-606, -140], [-592, -320], [-658, -336]], goal:{ he:'לעצור את אורי. רכב כחול, מסתובב סביב הבלוק', en:'Stop Uri. A blue car, going round the block' } },
    { k:'talk', who:'uri', r:9, now:1, fx:(m, quiet) => { const a = m.A.uri; if (a?.car) a.leave(); }, lines:[
      ['uri', 'חניה? לא להצחיק אותי. אני מסתובב פה מאז הצבא.', 'Parking? Do not make me laugh. I have been going round here since the army.']],
      pick:[
        { t:{ he:'ממש מול הבית.', en:'Right in front of the house.' }, lines:[['uri', 'מול הבית אין חניה מאז 1987. ...ברצינות?', 'There has been no parking in front of the house since 1987. ...Seriously?']] },
        { t:{ he:'אמא שלך מחכה.', en:'Your mother is waiting.' }, lines:[['uri', 'היא תמיד אומרת ״לא נורא״. זה הכי נורא.', 'She always says "never mind". That is the worst thing she can say.']] }],
      then:[['uri', 'אז ההגה אצלך. הידיים שלי כבר לא פונות ימינה.', 'Then you drive. My hands no longer turn right.']] },
    { k:'enter', car:'blue', fx:m => getin(m, 'uri', 'blue', 1), goal:{ he:'לנהוג ברכב של אורי', en:'Drive Uri\'s car' } },
    { k:'go', to:() => { const q = pt(L/2+5.6, -2.7); return { x:q[0], z:q[1], yaw:q[2] }; }, r:4.6, in:'blue', time:95, late:{ he:'המרק התקרר, ואורי איתו', en:'The soup went cold, and Uri with it' }, cp:{ in:'blue', put:{ blue:[-668.0, -226, -.03] } }, after:m => { m.F.soup = m.left; }, say:[['uri', 'סיבוב שביעי. אם יש שם חניה, אני בוכה. אם אין, גם.', 'Seventh round. If there is a space, I will cry. If there is none, too.']], goal:{ he:'לבית של מרגלית, לפני שהמרק מתקרר', en:'To Margalit\'s house, before the soup goes cold' } },
    { k:'parkin', in:'blue', at:IN, len:L, cars:0, cp:{ in:'blue', put:{ blue:pt(L/2+5.6, -2.7) } }, drop:['chair'], fx:m => { const a = m.A.zvika; if (a?.p) { a.p.state = 'stand'; const q = pt(-.4, 2.0, -PI/2); a.p.x = q[0]; a.p.z = q[1]; a.p.yaw = q[2]; a.pose('point_far'); } }, goal:{ he:'לחנות ברוורס, בין שני הרכבים', en:'Reverse into the space between the two cars' },
      tells:[['zvika', 'עוד, עוד, עוד, עוד...', 'More, more, more, more...'], ['uri', 'פה עמדה פעם הפיאט של אבא.', 'Dad\'s Fiat used to stand here.'], ['zvika', 'עוד קצת. לא כל כך קצת.', 'A little more. Not that little.'], ['zvika', 'סטופ! ...לא, זה היה לטלפון.', 'Stop! ...No, that was into the phone.']] },
    { k:'leave', cp:{ in:'blue', put:{ blue:S } }, goal:{ he:'לצאת מהרכב', en:'Get out of the car' } },
    { k:'scene', dark:true, drop:['uri','zvika','chair'], cp:{ at:pt(1.2, 1.9, -PI/2) }, spawn:{ uri:{ at:pt(-.5, 1.8, PI*.6), fixed:1 }, margalit:{ at:pt(1.0, 2.7, -PI/2), fixed:1 }, zvika:{ at:pt(-2.2, 2.6, .9), fixed:1, pose:'arms_crossed' }, chair:{ thing:'chair', at:pt(-1.6, 2.2, 1.2) } }, shots:() => [
      { cam:cam(3.8, 2.4, 1.6), look:'margalit', lookTo:'uri', fov:42, say:[['margalit', 'אורי?! מצאת חניה?!', 'Uri?! You found parking?!'], ['uri', 'ממש מול הבית. איזה מזל!', 'Right in front of the house. What luck!'], ['margalit', 'איזה מזל.', 'What luck.']] },
      { two:['margalit', 'uri'], say:[['uri', 'אמא, למה הכיסא של המטבח ברחוב?', 'Mum, why is the kitchen chair in the street?'], ['margalit', 'איזה כיסא?', 'What chair?']] },
      { on:'zvika', off:[.8, 1.5, 1.5], look:'zvika', fov:40, say:[['zvika', 'שלי. אני... בודק אותו.', 'Mine. I am... inspecting it.']] },
      { two:['me', 'margalit'], do:m => m.A.uri.go(...GATE, { direct:true, v:1.5 }), say:[['margalit', 'כל יום שישי הוא מסתובב ארבעים דקות ונוסע. אז היום ירדתי בעשר.', 'Every Friday he drives round for forty minutes and leaves. So today I came down at ten.']], pick:[
        { t:{ he:'למה לא לספר לו?', en:'Why not tell him?' }, lines:[['margalit', 'כי אז הוא לא יבוא, כדי שלא אשב. ככה הוא בא, כי יש חניה.', 'Because then he would stay away, so that I need not sit. This way he comes, because there is parking.']] },
        { t:{ he:'ומה בשישי הבא?', en:'And next Friday?' }, lines:[['margalit', 'יש לי גם מטרייה.', 'I have an umbrella, too.']] }] },
      { cam:cam(-5.2, 2.8, 1.7), look:'zvika', lookTo:'chair', fov:40, t:3.4, say:[['zvika', 'אני חייב לרשום משהו. ...רשמתי: ״המקום תפוס. כחוק.״', 'I have to write something down. ...I wrote: "Space occupied. According to the law."']] }] },
  ],
  end:[{ who:'margalit', after:26, t:{ he:'יום שישי, עשר בבוקר. להביא משהו לקרוא. הוא מספר לכולם שבתל אביב דווקא יש חניה.', en:'Friday, ten in the morning. Bring something to read. He tells everybody that there is parking in Tel Aviv after all.' } }],
  tale:[['אדם מחיפה מצא חניה מול הבית של אמא שלו. החוקרים מגיעים מחר', 'A man from Haifa found parking in front of his mother\'s house. The scientists arrive tomorrow'], ['פקח ישב על כיסא באמצע רחוב שמריהו לוין ארבעים דקות. לדבריו: ״בדיקה״', 'A warden sat on a chair in Shmaryahu Levin Street for forty minutes. He says it was an "inspection"']],
  fame:[['אני הג׳יפ. אני עוד מסתובב. להגיד לי כשזה רכב.', 'I am the jeep. I am still going round. Tell me when it is a car.'], ['שמעתי שאפשר לשלם חניה על כיסא. שילמתי. הוא עדיין שם.', 'I heard one can pay parking for a chair. I did. It is still there.']],
};
