// Small gatherings: a dozen or two people with a cause who stand somewhere in the city. Every side gets the same number of groups, the same wit and the same dignity; what is written on a sign may be a real slogan
// or the name of a movement, what people say is invented (data/dialogue/groups.js). No names of living persons, nobody under 18. Played by js/crowd/small.js, put up by g.rally.small.put({ type:'purple', at:[x, z, yaw], n:20 }).
//   camp: for or against the government of 2026 (like in the written lines), or nothing; name; member = what one of them is called; leader = who speaks; n = [from, to]; shape: row, arc, circle, cluster, rail
//   look: age { young, old }, kippa, hat (shares), shirts [[weight, r, g, b], ...], own = share in these shirts, figures { avatar:factor }, mix { cell of the flag:share }
//   signs: like in slogans.js, hold = share of the people with a sign; flags in the cells 1-7 ({ bg, fg, text } or { bands }), 0 is the flag of the state; fly = share with a flag
//   cast: figures as in figures.js, at:[right, front, turn, half width, half depth]; lead:true = has the megaphone. say, what (what is this about?), speech (through the megaphone) = kinds of lines
//   acts: how often they chat, chant, speak, sing, clap, or somebody comes by (meet). chants = SHOUTS of rally.js or of CHANTS below. quiet = a silence, stay = also in the rain, sign = they collect signatures
//   meet: [{ who, me:the player can say the words of x too, L:[['x' | 'y', Hebrew, English, { clip }], ...] }], x comes by, y is one of them
import { SHOUTS } from './rally.js';
/** a sign: the words with | between the lines, what they mean, ground, letters */
const S = (he, en, bg, fg, type = 'heavy-sans', shape = 'rect', accent = null) => ({ he:he.replace(/\|/g, ' '), en, look:{ bg, fg, type, shape, accent, lines:he.split('|') } }), PI = Math.PI;
/** who comes when a group says nothing about it */
export const LOOK = { age:{ young:.3, old:.25 }, kippa:.08, hat:.01, own:0, warm:true };
export const MEMBER = ['{אחד|אחת} מהקבוצה', 'One of the group'];
/** what the player can do with every group */
export const DEEDS = {
  ask:{ he:'לשאול על מה עומדים פה', en:'Ask what they stand here for' }, flyer:{ he:'לקחת פלייר', en:'Take a flyer' }, argue:{ he:'להתווכח', en:'Argue' },
  sign:{ he:'לחתום על העצומה', en:'Sign the petition', say:[['חתימה מספר {n}. העט הלך עם החתימה שלפניה','Signature number {n}. The pen left with the one before'],['חתימה מספר {n}. עוד קצת וזה כבר המון','Signature number {n}. A little more and it is a crowd'],['חתימה מספר {n}. הכתב יד שלך כבר נושא בדיון','Signature number {n}. Your handwriting is already being discussed']] },
  again:{ he:'', en:'', say:[['החתימה שלך כבר שם. גם בפעם הראשונה ספרו אותה','Your signature is there already. They counted it the first time'],['פעם אחת מספיקה, זאת לא הגרלה','Once is enough, this is not a lottery']] },
  photo:{ he:'לצלם את כולם', en:'Take a picture of everybody', say:[['תמונה של {n} אנשים. חצי מהם מצמצו','A picture of {n} people. Half of them blinked'],['כולם בפריים, חוץ מזה שתמיד מאחורי השלט','Everybody is in it, except the one who is always behind the sign'],['התמונה כבר בשלוש קבוצות וואטסאפ','The picture is in three group chats already']] },
};
/** calls nobody at the big rallies uses; the words are old and belong to everybody */
export const CHANTS = {
  small_neighbours:{ call:'יהודים וערבים', answer:'מסרבים להיות אויבים!', en:'Jews and Arabs refuse to be enemies!', bars:[1,1], beat:['ye hu|DIM|ve ara|VIM','mesar|VIM li|HYOT oy|VIM'] },
  small_amchai:{ call:'עם ישראל', answer:'חי!', en:'The people of Israel live!', bars:[.5,.5], beat:['AM yis|ra EL','CHAI|-'] },
};
Object.assign(SHOUTS, CHANTS);
const PURPLE = [[9,112,48,158],[2,240,240,238],[1,30,30,34]], WHITE = [[9,240,240,238],[2,206,220,236],[1,34,52,96]];
export const GROUPS = {
  /** at Habima, now and then: Jews and Arabs together in purple */
  purple:{ camp:'for', name:['המשמרת הסגולה','The purple shift'], leader:['סמאח עם המגפון','Samah with the megaphone'], member:['{סגול|סגולה} מהמשמרת','One of the purple shift'], n:[14,34], shape:'arc',
    look:{ age:{ young:.48, old:.14 }, kippa:.02, own:.86, shirts:PURPLE, figures:{ female_adult_12:1.6, female_adult_06:1.5, male_adult_18:1.4, business_male_04:0, business_male_06:0, business_female_02:0 } }, hold:.52, fly:.06, flags:[{ bg:'#6a2c91', fg:'#ffffff', text:'ביחד|معًا' }], mix:{ 1:1 },
    signs:[S('עומדים ביחד|نقف معًا', 'Standing Together', '#6a2c91', '#ffffff', 'heavy-sans', 'wide'), S('שלום|سلام', 'Peace', '#ffffff', '#6a2c91'), S('שכנים|לא אויבים|جيران لا أعداء', 'Neighbours, not enemies', '#f4f1e6', '#3a1a55', 'round-sans'), S('איפה שיש מאבק|יש תקווה', 'Where there is struggle there is hope', '#6a2c91', '#ffffff', 'condensed-sans', 'wide'), S('הבית של כולנו|بيتنا جميعًا', "Everybody's home", '#ffffff', '#6a2c91', 'round-sans', 'wide'), S('שוויון|مساواة', 'Equality', '#ffe31a', '#3a1a55'), S('רק שלום|יביא ביטחון', 'Only peace brings security', '#ffffff', '#1a1a1a', 'handwritten'), S('ביחד זה|לא סיסמה', 'Together is not a slogan', '#6a2c91', '#ffe31a', 'condensed-sans')],
    say:'s_purple', what:'s_purple_what', speech:'s_purple_mega', chants:['small_neighbours','chant_lonevater'], acts:{ chat:3, chant:3, speak:2, clap:1, meet:2 }, sign:true,
    cast:[
      { id:'samah', lead:true, name:['סמאח עם המגפון','Samah with the megaphone'], at:[0, 1.9, PI, .45, .45], say:'s_purple', who:[['female_adult_12 female_adult_06', 0, 0, 0, 'lead', null, { tint:[112,48,158] }]] },
      { id:'translators', name:['המתרגמים','The translators'], at:[3.4, 1.5, -.7, .8, .6], say:'s_translate', who:[['m1', -.38, 0, .9, 'chat', [['glasses','head']], { tint:[112,48,158] }], ['f0', .38, 0, -.9, 'chat', null, { tint:[112,48,158] }]], act:{ id:'word', he:'לשאול איך אומרים ״סבלנות״', en:'Ask how to say "patience"', re:'s_translate_re' } },
      { id:'souad', name:['סבתא סועאד מיפו','Grandmother Souad from Jaffa'], at:[-3.6, 1.2, .6, .7, .6], say:'s_souad', set:[['folding_chair', 0, -.05, 0, 0], ['cookie_jar', .42, .25, .4, 0]], who:[['f2', 0, 0, 0, 'eatsit', null, { hair:'grey' }]], act:{ id:'maamoul', he:'לקחת מעמול מסבתא סועאד', en:'Take a maamoul from Grandmother Souad', give:'pastry', hp:6, re:'s_souad_re' } },
    ],
    meet:[
      { who:'m2', me:true, L:[['x','תגידו, ביחד עם מי בדיוק?','Tell me, together with whom exactly?'],['y','עם מי שעומד לידי. היום זה <אתה|את>.','With whoever stands next to me. Today that is you.'],['x','יפה. ומה אם אני לא מסכים איתך?','Nice. And what if I do not agree with you?',{ clip:'g_what' }],['y','אז ניקח שני כיסאות. <אתה|את> תביא את הקפה.','Then we take two chairs. You bring the coffee.'],['x','עם הל?','With cardamom?'],['y','רואה? כבר הסכמנו על משהו.','See? We agree on something already.',{ clip:'laugh_low' }]] },
      { who:'f1', L:[['x','אני גרה מעל הכיכר. אפשר שקט אחרי עשר?','I live above the square. Could it be quiet after ten?'],['y','בעשר אנחנו מקפלים. הסבתא שלי מחכה.','At ten we pack up. My grandmother waits for me.'],['x','טוב. ומי הביא את העוגיות?','Good. And who brought the cookies?'],['y','סועאד. תגידי לה שאת מהבניין, היא תיתן לך קופסה.','Souad. Tell her you are from the building, she will give you a box.',{ clip:'point' }],['x','מהבניין? אני הוועד.','From the building? I am the house committee.',{ clip:'g_me' }]] },
    ] },
  /** wherever there is a square: a youth movement of the right, eighteen to twenty-five, with flags, a guitar and a list */
  youth:{ camp:'against', name:['המשמרת הצעירה','The young guard'], leader:['אלעד עם המגפון','Elad with the megaphone'], member:['{חבר|חברה} מהתנועה','One of the movement'], n:[14,34], shape:'arc',
    look:{ age:{ young:.78, old:.05 }, kippa:.55, own:.74, shirts:WHITE, figures:{ male_adult_18:1.4, male_adult_20:1.3, female_adult_12:1.3, business_male_04:0, business_male_06:0 } }, hold:.34, fly:.24, flags:[{ bg:'#1b4fc0', fg:'#ffffff', text:'עם ישראל|חי' }], mix:{ 0:.8, 1:.2 },
    signs:[S('עם ישראל חי', 'The people of Israel live', '#1447b8', '#ffffff', 'heavy-sans', 'wide'), S('ארץ ישראל|לעם ישראל', 'The Land of Israel for the people of Israel', '#ffffff', '#1447b8', 'condensed-sans', 'wide'), S('נצח ישראל|לא ישקר', 'The Eternal One of Israel does not lie', '#f4f1e6', '#1b2f6b', 'serif'), S('דור|הניצחון', 'The generation of victory', '#1447b8', '#ffe31a'), S('ריבונות|עכשיו', 'Sovereignty now', '#ffffff', '#c8202c', 'condensed-sans'), S('לא מתנצלים|שאנחנו פה', 'No apology for being here', '#ffffff', '#111111', 'handwritten'), S('גם אנחנו|תל אביב', 'We are Tel Aviv too', '#ffe31a', '#101010', 'round-sans'), S('ביחד|ננצח', 'Together we win', '#1447b8', '#ffffff', 'condensed-sans')],
    say:'s_youth', what:'s_youth_what', speech:'s_youth_mega', chants:['small_amchai','chant_yehudit'], acts:{ chat:3, chant:3, speak:2, sing:2, meet:2 }, sign:true,
    cast:[
      { id:'elad', lead:true, name:['אלעד עם המגפון','Elad with the megaphone'], at:[0, 1.9, PI, .45, .45], say:'s_youth', who:[['male_adult_18 male_adult_20', 0, 0, 0, 'lead', null, { tint:[240,240,238], kip:1 }]] },
      { id:'list', name:['הרכזת עם הרשימה','The organiser with the list'], at:[3.5, 1.4, -.7, .5, .5], say:'s_list', who:[['f0', 0, 0, .3, 'list', null, { tint:[240,240,238] }]], act:{ id:'count', he:'לשאול אם כולם הגיעו', en:'Ask whether everybody has arrived', re:'s_list_re' } },
      { id:'guitar', name:['הגיטרה של התנועה','The guitar of the movement'], at:[-3.6, 1.1, .6, 1.0, .7], say:'s_guitar', set:[['crate', .1, 0, .2, 0]], who:[['m0', -.35, .1, .3, 'guitar', null, { tint:[240,240,238], kip:4 }], ['f0', .45, .1, -.6, 'chat', null, { tint:[206,220,236] }]], act:{ id:'chord', he:'לבקש שיר שכולם מכירים', en:'Ask for a song everybody knows', re:'s_guitar_re' } },
    ],
    meet:[
      { who:'f2', me:true, L:[['x','אתם לא צעירים מדי בשביל להיות כל כך בטוחים?','Are you not too young to be so sure?'],['y','ומתי מתחילים? שאלתי את סבא שלי, הוא עוד מחכה.','And when does one begin? I asked my grandfather, he is still waiting.'],['x','אני הצבעתי הפוך כל החיים.','I have voted the other way all my life.',{ clip:'g_me' }],['y','אז בואי, תגידי לי למה. יש לנו זמן, השבת יוצאת רק מחר.','Then come and tell me why. We have time.'],['x','ואם אני אשכנע אותך?','And if I convince you?'],['y','אז תצטרכי לבוא גם בשבוע הבא. זה הנוהל.','Then you have to come next week too. Those are the rules.',{ clip:'laugh_low' }]] },
      { who:'m1', L:[['x','סליחה, אפשר לעבור? אני רק רציתי בורקס.','Sorry, may I pass? I only wanted a bourekas.'],['y','בבקשה, אחי. גבינה או תפוחי אדמה?','Please, brother. Cheese or potato?'],['x','תפוחי אדמה.','Potato.'],['y','תראו, חברים, יש פה איש עם עקרונות!','Look, friends, here is a man with principles!',{ clip:'point' }],['x','תוסיפו לשלט: בלי חמוץ.','Put it on the sign: no pickles.',{ clip:'wave_1' }]] },
    ] },
};
