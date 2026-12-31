// The rules of life in the street. Nothing here is a scene: a few general rules about what happenings mean, what people can do and what the world does by itself.
// Everything that follows from them is found by the people themselves (js/life/minds.js). One new row is one more way for a thousand chains. How to add one: docs/MINDS.md
// Words in w and if: feelings  anger fear joy sad guilt love wonder (0..1) · traits  brave kind hot curious greedy lawful proud funny shy (-.5..+.5, 0 = like most people)
//   needs  hurry hunger tired lonely broke (0..1) · what it means  pain loss rude good law risk fun show noise warm need loot mess (0..1 of this happening)
//   bad = something about the happening is unpleasant · rival = the target belongs to the other camp
//   and  heat (how hot a rally is, 0 everywhere else)  tie (what I think of the target, -1..1) tieto (of the one it was done to) mine (it was done to me) did (I did it) close (1 beside it .. 0 far off) crowd old night wet again
import * as K from './kaplan.js';
import { TROUBLES, PRIVATE, NEWS } from './citylogic.js';
export const FEEL = ['anger','fear','joy','sad','guilt','love','wonder'], TRAITS = ['brave','kind','hot','curious','greedy','lawful','proud','funny','shy'], NEEDS = ['hurry','hunger','tired','lonely','broke'];
export const DIMS = ['pain','loss','rude','good','law','risk','fun','show','noise','warm','need','loot','mess'];

// ------------------------------------------------------------------ what a happening means
// kind: [meaning, metres it is noticed, Hebrew, English].  In the sentences {a|b} = done by a man | a woman, <a|b> = to a man | a woman, [a|b] = to somebody | to nobody, %t = to whom, %v = for whom, %w = a thing, %W = the thing, %o = the bare word
export const KINDS = {
  // against somebody
  blow:['pain .8 rude .5 law .7 risk .45 show .8 noise .3', 26, '{נתן|נתנה} אגרוף ל%t', 'punched %t'],
  shove:['pain .2 rude .5 law .15 risk .2 show .5', 15, '{דחף|דחפה} את %t', 'shoved %t'],
  trip:['pain .35 rude .3 fun .2 show .4 need .25', 12, '{הכשיל|הכשילה} את %t', 'tripped %t up'],
  bump:['pain .12 rude .2 show .1', 7, '{נתקע|נתקעה} ב%t', 'bumped into %t'],
  near:['rude .35 risk .4 show .3', 14, 'כמעט {דרס|דרסה} את %t', 'nearly ran %t over'],
  insult:['rude .6 show .35 noise .15', 13, '{קילל|קיללה} את %t', 'swore at %t'],
  tease:['rude .28 fun .4 show .25', 9, '{ירד|ירדה} על %t', 'made fun of %t'],
  threat:['rude .45 risk .22 show .35 law .12', 12, '{הודיע|הודיעה} ל%t שזה לא נגמר פה', 'told %t that this was not over'],
  shout:['rude .32 noise .5 show .35', 24, '{צעק|צעקה} על [%t|כולם]', 'yelled at [%t|everybody]'],
  accuse:['rude .5 show .42', 14, '{האשים|האשימה} את %t', 'put the blame on %t'],
  splash:['rude .55 mess .35 fun .4 show .55 loss .12', 13, '{שפך|שפכה} %w על %t', 'poured %w over %t'],
  hurl:['rude .4 risk .1 fun .35 show .5 mess .2', 15, '{זרק|זרקה} %w על %t', 'threw %w at %t'],
  demand:['rude .2 show .2', 8, '{דרש|דרשה} מ%t פיצויים', 'demanded damages from %t'],
  warn:['rude .22 show .3', 13, '{העיר|העירה} ל%t', 'told %t off'],
  mimic:['rude .3 fun .6 show .35', 11, '{חיקה|חיקתה} את %t', 'did an impression of %t'],
  // a hand held out that nobody took
  tryhug:['warm .1', 4, '{רצה|רצתה} לחבק את %t', 'wanted to hug %t'], tryfive:['fun .1', 4, '{הרים|הרימה} ל%t יד לכיף', 'held up a hand to %t for a high five'], tryshake:['warm .1', 4, '{הושיט|הושיטה} ל%t יד', 'held out a hand to %t'],
  trydance:['fun .1 show .1', 5, '{הזמין|הזמינה} את %t לרקוד', 'asked %t to dance'], trycalm:['warm .1', 4, '{ניסה|ניסתה} להרגיע את %t', 'tried to calm %t down'],
  refuse:['rude .12', 6, '{סירב|סירבה} ל%t', 'said no to %t'],
  cutin:['rude .7 law .15 show .25', 9, '{עקף|עקפה} את %t בתור', 'jumped the queue in front of %t'],
  breakup:['rude .3 loss .4 show .6 noise .2', 15, '{נפרד|נפרדה} מ%t באמצע הרחוב', 'broke up with %t in the middle of the street'],
  stoodup:['loss .45 rude .4 show .2 need .15', 8, '{הבריז|הבריזה} ל%t', 'stood %t up'],
  // property
  theft:['loss .7 law .8 show .35', 13, '{לקח|לקחה} [ל%t את %W|את %W שהיה שם בלי השגחה]', "walked off with [%t's %o|%W nobody was watching]"],
  unpaid:['loss .4 law .5 rude .3 show .25', 11, '{הלך|הלכה} בלי לשלם ל%t', 'left %t without paying'],
  snatch:['loss .35 fun .55 show .5', 14, '{חטף|חטפה} ל%t את %W', "snatched %t's %o"],
  broken:['loss .55 law .2 noise .55 show .5 mess .5 risk .12', 24, '{שבר|שברה} את %W', 'broke %W'],
  topple:['loss .2 law .2 noise .5 show .45 mess .55 fun .2', 20, '{הפיל|הפילה} את %W', 'knocked over %W'],
  spill:['loss .18 rude .15 mess .4 show .3 fun .22', 10, '{שפך|שפכה} %w על [%t|המדרכה]', 'spilt %w over [%t|the pavement]'],
  roll:['loss .3 mess .5 fun .4 show .5 need .5 risk .08', 14, '{הפיל|הפילה} [ל%t |]את %W, והכול התגלגל לכביש', "sent [%t's|all the] %o rolling into the road"],
  litter:['mess .5 law .3 rude .3 show .1', 10, '{השאיר|השאירה} %w על המדרכה', 'left %w on the pavement'],
  lost:['loss .3 loot .8', 7, '{שכח|שכחה} את %W על הספסל', 'left {his|her} %o on the bench'],
  crash:['loss .6 pain .2 noise .8 risk .4 show .9 mess .6 need .15', 38, '{נכנס|נכנסה} ב[%t|עמוד]', 'drove into [%t|a post]'],
  jam:['noise .4 mess .5 show .25', 24, '{חסם|חסמה} את הכביש', 'blocked the road'],
  // for somebody
  help:['good .65 warm .1 show .12', 9, '{עזר|עזרה} ל%t', 'helped %t'],
  calm:['good .3', 9, '{הרגיע|הרגיעה} את %t', 'calmed %t down'],
  gift:['good .6 warm .15', 8, '{נתן|נתנה} ל%t %w', 'gave %t %w'],
  lend:['good .55 warm .2', 8, '{השאיל|השאילה} ל%t %w', 'lent %t %w'],
  return:['good .85 show .2', 10, '{החזיר|החזירה} ל%t את %W', 'gave %t back %W'],
  found:['show .08', 6, '{מצא|מצאה} את %W', 'found %W'],
  apology:['good .4', 7, '{ביקש|ביקשה} מ%t סליחה', 'said sorry to %t'],
  thanks:['good .3 warm .1', 7, '{הודה|הודתה} ל%t', 'thanked %t'],
  forgive:['good .45 warm .15', 7, '{סלח|סלחה} ל%t', 'forgave %t'],
  compliment:['good .38 warm .2', 8, '{החמיא|החמיאה} ל%t', 'paid %t a compliment'],
  pay:['good .45', 7, '{שילם|שילמה} ל%t על הנזק', 'paid %t for the damage'],
  treat:['good .5 fun .25 show .3', 13, '{חילק|חילקה} לכולם %w על חשבון הבית', 'handed out %w on the house'],
  share:['good .42 fun .15 warm .15', 8, '{חלק|חלקה} עם %t %w', 'shared %w with %t'],
  hug:['good .4 warm .5 show .1', 8, '{חיבק|חיבקה} את %t', 'hugged %t'],
  truce:['good .4 warm .2 fun .15 show .15', 10, '{לחץ|לחצה} ל%t את היד', 'shook hands with %t'],
  confess:['good .2 show .35', 12, '{הודה|הודתה} שזה {הוא|היא}', 'owned up to it'],
  heal:['good .7 show .15', 9, '{חבש|חבשה} את %t', 'bandaged %t'],
  // between two
  greet:['good .1', 6, '{אמר|אמרה} שלום ל%t', 'said hello to %t'], talk:['', 5, '{דיבר|דיברה} עם %t', 'talked to %t'],
  flirt:['warm .4 fun .12', 6, '{ניסה|ניסתה} להתחיל עם %t', 'flirted with %t'],
  invite:['warm .3 good .3', 6, '{הזמין|הזמינה} את %t לקפה', 'invited %t for a coffee'],
  accept:['warm .55 good .35 show .1', 7, '{אמר|אמרה} ל%t כן', 'said yes to %t'],
  kiss:['warm .9 good .3 show .55', 13, '{נישק|נישקה} את %t', 'kissed %t'],
  propose:['warm .8 show .95 fun .2', 22, '{כרע|כרעה} ברך מול %t', 'went down on one knee in front of %t'],
  // fun
  laugh:['fun .4 rude .16', 11, '{צחק|צחקה}[ על %t|]', 'laughed[ at %t|]'], joke:['fun .55 good .1', 9, '{סיפר|סיפרה} [ל%t |]בדיחה', 'told [%t |]a joke'],
  cheer:['fun .35 good .25 noise .25 show .3', 18, '{מחא|מחאה} [ל%t |]כפיים', 'applauded[ %t|]'], five:['good .25 fun .25 warm .1', 7, '{נתן|נתנה} ל%t כיף', 'gave %t a high five'],
  music:['fun .35 noise .35 show .5', 24, '{ניגן|ניגנה} %w', 'played %w'], sing:['fun .45 noise .3 show .4', 18, '{הצטרף|הצטרפה} בשירה', 'sang along'], dance:['fun .5 show .55', 16, '{התחיל|התחילה} לרקוד', 'began to dance'],
  film:['show .12 rude .16', 9, '{צילם|צילמה} את [%t|הכול]', 'filmed [%t|everything]'], bet:['fun .35 show .15', 7, '{התערב|התערבה} עם %t על התוצאה', 'took a bet with %t on the outcome'],
  weird:['fun .5 show .7', 18, '{עשה|עשתה} משהו מוזר', 'did something odd'], win:['fun .4 good .3 show .4', 14, '{ניצח|ניצחה} את %t', 'beat %t at it'],
  chant:['noise .4 show .4 fun .2', 30, '{התחיל|התחילה} קריאה וכולם ענו', 'started a chant and everybody answered'],
  // words
  ask:['show .04', 6, '{שאל|שאלה} את %t מה קרה', 'asked %t what had happened'], gossip:['show .06 fun .12', 6, '{סיפר|סיפרה} ל%t הכול, בערך', 'told %t everything, more or less'],
  advice:['good .08 rude .14 fun .16', 9, '{נתן|נתנה} ל%t עצה שאף אחד לא ביקש', 'gave %t advice nobody had asked for'],
  complain:['noise .1', 7, '{התלונן|התלוננה} באוזני %t', 'moaned to %t about it'], beg:['need .25', 6, '{ביקש|ביקשה} מ%t עזרה', 'asked %t for help'],
  sell:['fun .12', 10, '{מכר|מכרה} ל%t %w', 'sold %t %w'], call:['show .05', 6, '{התקשר|התקשרה} [ל%t|הביתה]', 'rang [%t|home]'],
  // fear, sorrow, running
  flee:['show .3 risk .12', 15, '{ברח|ברחה}', 'ran off'], scream:['noise .5 show .5 risk .12', 28, '{צרח|צרחה}', 'screamed'], chase:['show .5 risk .12 noise .15', 18, '{רץ|רצה} אחרי %t', 'ran after %t'],
  hide:['show .12 fun .15', 7, '{הסתתר|הסתתרה} מאחורי %t', 'hid behind %t'], cry:['need .5 show .3', 11, '{פרץ|פרצה} בבכי', 'burst into tears'],
  injury:['pain .5 need .8 show .45', 16, '{נפצע|נפצעה}', 'got hurt'], fall:['pain .35 need .6 show .45 fun .18', 14, '{החליק|החליקה} {ונפל|ונפלה}', 'slipped and fell'], faint:['need .9 show .7 risk .15', 16, '{התעלף|התעלפה}', 'fainted'],
  leave:['show .12', 7, '{הסתלק|הסתלקה} בכעס', 'stormed off'],
  // animals
  loose:['show .4 fun .35 need .35 risk .06', 16, '{ברח|ברחה} מהרצועה', 'slipped the leash'], bark:['noise .4', 18, '{נבח|נבחה} על [%t|כל העולם]', 'barked at [%t|the whole world]'], lick:['good .3 fun .35 warm .3', 8, '{ליקק|ליקקה} את %t', 'licked %t'],
  pee:['mess .3 rude .3 fun .55 show .4', 11, '{הרים|הרימה} רגל על %W', 'lifted a leg on %W'],
  // on wheels
  horn:['noise .55 rude .25', 32, '{צפר|צפרה} [ל%t |]בלי הפסקה', 'would not stop honking[ at %t|]'], brake:['noise .4 risk .3 show .5', 24, '{בלם|בלמה} ברגע האחרון', 'braked at the last moment'], alarm:['noise .75 show .15', 34, 'האזעקה התחילה ליילל', 'the alarm went off'],
  noise:['noise .5 show .15', 30, '{הרעיש|הרעישה} לכל הרחוב', 'made a noise for the whole street'],
  // order
  clean:['good .25', 8, '{ניקה|ניקתה} את הבלגן', 'cleaned up the mess'], report:['law .1', 8, '{התקשר|התקשרה} למשטרה', 'rang the police'], arrive:['show .3 good .1', 14, '{הגיע|הגיעה}', 'turned up'],
  settle:['good .3 show .25', 13, '{הפריד|הפרידה} בין הצדדים', 'got between them'], fine:['loss .3 rude .15 show .2', 9, '{רשם|רשמה} ל%t דוח', 'wrote %t a ticket'], arrest:['loss .5 show .75 rude .1', 20, '{עצר|עצרה} את %t', 'arrested %t'],
  sendoff:['rude .3 show .3', 11, '{סילק|סילקה} את %t', 'sent %t packing'], close:['loss .35 show .25', 13, '{סגר|סגרה} את המקום להיום', 'closed for the day'], queue:['fun .3 show .3', 10, '{נעמד|נעמדה} בתור בלי לדעת למה', 'joined the queue without knowing what for'],
  // things that only come from outside (weapons, the rally, the weather); with weight, never funny
  weapon:['risk 1 law 1 show .7', 40, '{שלף|שלפה} נשק', 'drew a weapon'], shot:['risk 1 law 1 noise 1 show .8', 90, '{ירה|ירתה}', 'fired a shot'], death:['pain 1 loss 1 risk .7 show .8 need .4', 45, '{הרג|הרגה} את %t', 'killed %t'], panic:['risk .7 show .6 noise .5', 45, 'אנשים התחילו לברוח', 'people began to run'], fire:['risk .7 show .8 loss .5 need .3', 45, 'משהו עלה באש', 'something caught fire'],
  rain:['mess .2 show .2', 40, 'התחיל גשם', 'it began to rain'], wind:['mess .15 fun .25 show .35 loot .7 loss .2 need .2', 20, 'הרוח חטפה ל%t את %W', "the wind took %t's %o"], power:['loss .15 show .4 mess .2', 60, 'החשמל נפל', 'the power went'], paint:['law .35 loss .25 show .3', 12, '{ריסס|ריססה} כתובת', 'sprayed a slogan'],
};
/** other words for the same kind of happening */
export const SAME = { wake:'noise', whistle:'noise', ring:'noise', kick:'topple', tidy:'clean', feed:'help', pet:'compliment', shoo:'warn', follow:'ask', drink:'talk', food:'talk', buy:'sell', point:'ask', climb:'weird', sit:'talk', steal:'theft', punch:'blow', fight:'blow', wasted:'faint', vandal:'broken', smash:'broken' };

// ------------------------------------------------------------------ what people can do
// at = whom it is done to: who (did it) to (whom it was done to) hurt (somebody I harmed) mate (somebody of mine who is here) any (somebody beside me) thing (what lies or stands here) owner (whose thing I have) cop crowd self
// on = only after these kinds · if = all of these must be true: has:tag (I hold it) i:tag / t:tag (what I am / what the target is) e:tag (tag or meaning of the happening) a>b, ! = not
// w = weights, b = base; the sum has to reach min · k strength, s seconds, far = metres one can do it from, max = how often in one chain
// does = what changes: tie+.2 anger-.3 (feelings of the target) my:anger-.2 (my own) give take keep spend wet down up free call:cousin leave (I go) out (the other goes) together close clean · run = one runs, so accidents can happen
export const DEEDS = {
  // ---- anger
  insult:{ at:'who', if:'!did seen bad t:person tie<.7', w:'anger 1.25 hot .7 rude .3 mine .15 kind -.6 shy -.7 fear -.6 again -.3', min:.87, k:.5, s:2.4, far:4, does:'my:anger-.15' },
  shout:{ at:'who', if:'!did seen bad t:person', w:'anger 1.1 hot .5 noise .6 close -.35 shy -.8 fear -.3 again -.3', min:.51, k:.5, s:2.2, far:16, does:'my:anger-.2' },
  shove:{ at:'who', if:'!did seen bad t:person !t:old !t:down !t:police !t:couple anger>.45', w:'anger 1.1 hot 1 brave .7 mine .25 pain .3 kind -1 lawful -.6 fear -.9 tie -.3', min:1.08, k:.5, s:1.2, far:1, max:2, does:'my:anger-.25' },
  blow:{ at:'who', if:'!did seen bad t:person !t:old !t:down !t:police !t:couple anger>.6 !i:police', w:'anger 1.1 hot 1.2 brave .8 mine .3 pain .6 kind -1.5 lawful -1.2 fear -1.2 tie -.5', min:1.43, k:.8, s:1.4, far:1, max:1, does:'down my:anger-.5 my:guilt+.4' },
  threat:{ at:'who', on:'insult shout shove blow theft demand accuse splash hurl sendoff trip crash unpaid tease near', if:'!did seen t:person !t:police !t:old !t:couple', w:'anger 1 proud .7 hot .4 mine .2 kind -.6 brave .1 shy -.5 again .2', min:.87, k:.45, s:2.6, far:3, max:2, does:'fear+.2 my:anger-.2' },
  accuse:{ at:'any', on:'theft broken topple lost paint splash hurl pee litter snatch', if:'!did !seen t:person !t:police !t:mate', w:'anger 1 hot .5 loss .5 mine .3 proud .2 kind -.4 shy -.6', min:.31, k:.45, s:2.4, far:3, max:2, he:'{היה בטוח|הייתה בטוחה} שזה %t', en:"was sure it had been %t and said so" },
  blame:{ kind:'accuse', at:'any', on:'accuse demand warn fine', if:'mine t:person !t:police !t:mate', w:'fear .5 proud .4 funny .2 kind -.7 lawful -.8 guilt -.2 brave -.4 anger .2', b:.22, min:.5, k:.4, s:2.4, far:4, max:1, he:'{טען|טענה} שזה בכלל %t', en:"claimed it had been %t all along" },
  splash:{ at:'who', if:'!did seen bad has:drink t:person !t:police !t:old', w:'anger 1.15 hot .5 funny .4 mine .4 rude .2 kind -.6 lawful -.5 tie .1', min:1.21, k:.5, s:1.5, far:1.6, max:2, does:'wet spend my:anger-.4' },
  hurl:{ at:'who', if:'!did seen bad has:soft t:person !t:police !t:old', w:'anger 1.05 hot .6 funny .5 mine .3 close -.2 kind -.5 lawful -.5', min:.64, k:.45, s:1.4, far:9, max:2, does:'miss spend my:anger-.3' },
  vent:{ kind:'topple', at:'thing', on:'insult shout refuse fine stoodup breakup jam arrest sendoff accuse demand laugh', if:'!did mine t:topple', w:'anger 1.05 hot .7 proud .3 lawful -.8 kind -.3 mine .2 shy .3', min:.91, k:.5, s:1.6, far:1.2, max:1, does:'my:anger-.4', he:'{בעט|בעטה} בעצבים ב%W', en:"kicked %W over in a temper" },
  demand:{ at:'who', on:'spill broken topple crash bump roll fall splash', if:'mine seen t:person !t:mate', w:'loss 1.6 greedy 1 broke .5 proud .3 lawful .2 kind -.5 shy -.6 anger .3', min:.76, k:.4, s:3, far:2.5, max:1 },
  mimic:{ at:'who', on:'shout insult threat warn advice horn scream sing demand', if:'seen t:person', w:'funny 1.1 joy .3 shy -.8 fear -.8 anger -.2 kind -.2', b:.12, min:.6, k:.45, s:2.8, far:6, max:1 },
  tease:{ at:'to', on:'spill bump roll pee wind splash hurl flirt refuse dance sing weird loose fine snatch mimic horn', if:'!did seen t:person !t:down', w:'fun 1 funny .7 proud .3 kind -.6 shy -.7 need -.6 tie .2 anger -.2', min:.49, k:.4, s:2.4, far:5, max:1, does:'joy+.05' },
  complain:{ at:'mate', on:'insult shout horn jam alarm noise litter pee cutin fine unpaid snatch splash demand accuse topple refuse near sendoff bark', if:'!did', w:'anger .8 sad .3 loss .5 noise .5 mess .3 proud .2 shy .2', min:.5, k:.3, s:3, far:3, max:2, does:'my:anger-.25' },
  leave:{ at:'who', on:'insult shout laugh tease mimic refuse accuse breakup sendoff threat stoodup film splash hurl', if:'!did mine', w:'anger .5 sad .5 proud .3 shy .4 hurry .5 fear .3 tie -.2', min:.47, k:.3, s:1.5, far:30, max:2, does:'my:anger-.3 leave' },
  breakup:{ at:'who', on:'insult shout flirt splash laugh tease stoodup kiss refuse mimic', if:'!did t:couple anger>.28', w:'anger 1 proud .6 sad .3 hot .4 kind -.4 mine .2 shy -.2', min:.16, k:.6, s:4, far:2, max:1, does:'tie-1 my:sad+.4 sad+.5 leave' },
  // ---- fear
  flee:{ at:'who', on:'blow shove threat weapon shot death panic crash scream theft unpaid broken topple arrive arrest fire', if:'!i:police !i:medic', w:'fear 1.3 risk .5 guilt .5 brave -.9 curious -.3 close .1', min:.51, k:.4, s:4, far:40, does:'my:fear-.4 leave', run:1 },
  hide:{ at:'any', on:'blow shove threat weapon shot panic shout chase scream arrive loose', if:'t:person', w:'fear 1.1 guilt .3 brave -.6 shy .4 funny .2 hurry -.2', min:.39, k:.3, s:3, far:4, max:1, does:'my:fear-.25' },
  scream:{ at:'who', on:'blow weapon shot death crash fall near snatch loose topple chase fire', w:'fear 1.1 pain .3 show .2 brave -.3 shy -.4', min:.54, k:.5, s:1.6, far:30, max:1, does:'my:fear-.2' },
  cry:{ at:'self', on:'breakup stoodup theft insult shout blow broken fine laugh refuse death arrest crash accuse cry', if:'!i:police !did', w:'sad 1.3 loss .4 mine .3 proud -.5 tired .3 anger -.3 joy -1', min:.6, k:.4, s:5, max:1, does:'my:sad-.2' },
  faint:{ at:'self', if:'i:old', w:'fear 1.2 tired .4 brave -.6 anger .2', min:.74, k:.6, s:2, max:1, does:'my:fear-.8 mydown' },
  // ---- care
  help:{ at:'to', if:'!did !mine t:person e:need', w:'need 1.5 kind 1 tieto .5 brave .2 sad .4 hurry -.6 shy -.3 fear -.7 fun -.3', min:.35, k:.55, s:3.2, far:1.2, max:2, does:'up tie+.3 sad-.3 anger-.15 collect' },
  heal:{ at:'to', if:'!did t:person i:medic e:pain', w:'pain 1.2 need .8 kind .4', b:.3, min:.27, k:.6, s:6, far:1, max:1, does:'up tie+.4 fear-.4' },
  apology:{ at:'hurt', w:'guilt 1.5 kind .5 lawful .2 proud -.8 anger -.7 shy -.1 hot -.2', min:.18, k:.5, s:2.4, far:2.2, max:2, does:'anger-.35 tie+.12 my:guilt-.3' },
  pay:{ at:'hurt', on:'demand cry shout insult accuse fall broken spill roll complain', if:'t:person', w:'guilt 1 lawful .5 kind .5 loss .3 broke -1 greedy -.9 proud -.1 anger -.6', min:.13, k:.45, s:3, far:1.6, max:1, does:'anger-.4 joy+.2 tie+.15 my:guilt-.4 money' },
  confess:{ at:'crowd', on:'accuse shout demand cry arrest fine gossip', if:'!mine guilty', w:'guilt 1.2 kind .5 lawful .5 brave .5 fear -.5 proud -.4 anger -.2', b:.25, min:.13, k:.45, s:3, far:8, max:1, does:'my:guilt-.4 anger-.15' },
  calm:{ at:'who', on:'insult shout shove blow threat accuse demand splash hurl warn horn', if:'!mine !did t:person', w:'kind .9 brave .5 lawful .3 anger -.7 shy -.6 fear -.5 tie .5 show .5 old .2 hurry -.4', b:.2, min:.43, k:.4, s:3, far:1.8, max:2, does:'anger-.35 fear-.2' },
  defend:{ kind:'warn', at:'who', on:'insult shout shove blow threat accuse trip theft splash laugh film tease demand', if:'!mine !did seen t:person tieto>.05', w:'tieto 1.1 brave 1 kind .5 anger .6 fear -.8 shy -.5 lawful .2 tie -.6', min:.52, k:.45, s:2.6, far:2.2, max:2, does:'for', say:'defend', he:'{עמד|עמדה} לצד %v מול %t', en:"stood up to %t for %v" },
  gift:{ at:'to', on:'cry fall theft stoodup breakup snatch spill roll fine faint heal broken arrest rain', if:'!did !mine has:gift t:person', w:'need .6 loss .7 kind 1 tieto .4 love .7 sad .5 greedy -.8 broke -.3 shy -.3 joy .2', min:.52, k:.5, s:2.4, far:1.3, max:2, does:'give tie+.35 sad-.35 joy+.3 anger-.2' },
  lend:{ at:'to', on:'rain spill splash fall cry wind faint', if:'!did !mine has:lend t:person', w:'need .5 mess .5 kind 1.1 love .6 loss .3 greedy -.6 shy -.3', b:.1, min:.17, k:.5, s:2.4, far:1.3, max:1, does:'give tie+.35 joy+.2 anger-.2' },
  comfort:{ kind:'hug', at:'to', on:'cry breakup stoodup fall theft fine blow lost faint insult', if:'!did t:person !t:down tieto>.3', w:'tieto .9 kind .7 sad .5 love .3 shy -.5 proud -.2', min:.35, k:.5, s:3, far:1, max:1, does:'sad-.4 tie+.2 joy+.15 anger-.15', say:'comfort', he:'{חיבק|חיבקה} את %t חזק', en:"gave %t a long hug" },
  hug:{ at:'who', on:'help return forgive gift confess defend warn truce lend heal chase treat', if:'mine t:person !t:police', w:'joy .9 good .6 tie .5 love .4 shy -.7 proud -.3 hurry -.2', min:1.42, k:.5, s:2.8, far:1, max:1, does:'tie+.25 joy+.25' },
  thanks:{ at:'who', on:'help gift lend return compliment pay share calm heal settle warn treat clean chase', if:'forme t:person !t:couple', w:'good 1.3 joy .4 proud -.2 shy -.2 anger -.8', b:.2, min:.88, k:.4, s:2, far:3, max:2, does:'joy+.15 tie+.1' },
  forgive:{ at:'who', on:'apology pay gift confess truce', if:'mine t:person feud', w:'good .8 kind .7 joy .4 tie .5 funny .2 anger -.9 proud -.5 hot -.3', b:.2, min:.47, k:.42, s:2, far:3, max:2, does:'guilt-.5 joy+.2 tie+.15 my:anger-.4' },
  refuse:{ at:'who', on:'apology pay truce flirt invite sell bet beg calm advice propose demand sendoff warn', if:'mine t:person', w:'anger .9 proud .5 hurry .4 kind -.5 tie -.5 love -.8 joy -.3 shy .2 sad .2', b:.2, min:.37, k:.3, s:1.8, far:4, max:2, does:'joy-.15 no' },
  truce:{ at:'who', on:'calm joke forgive confess settle advice treat share laugh apology pay', if:'t:person feud !t:couple', w:'joy .5 good .4 guilt .5 kind .5 funny .3 proud -.6 anger -1', b:.35, min:.49, k:.45, s:2.2, far:1.3, max:1, does:'tie+.3 anger-.4 joy+.2 my:anger-.4' },
  compliment:{ at:'who', on:'return music dance sing defend mimic heal treat chase lend confess win clean', if:'!did seen t:person', w:'joy .8 good .5 fun .5 love .5 kind .4 lonely .3 shy -.7 anger -.7 hurry -.2', min:.67, k:.42, s:2.2, far:3.5, max:1, does:'joy+.25 tie+.12' },
  share:{ at:'any', on:'help joke truce music laugh cheer treat forgive jam rain queue gossip', if:'!did has:food t:person', w:'joy .8 kind .7 lonely .4 greedy -.7 shy -.4 hunger -.4 tie .3', min:.38, k:.42, s:3, far:1.4, max:1, does:'tie+.2 joy+.2' },
  returnit:{ kind:'return', at:'owner', if:'found', w:'lawful .9 kind .8 greedy -1 broke -.4 hurry -.2 tie .3', b:.62, min:.44, k:.6, s:2.6, far:1.3, does:'give tie+.5 joy+.5 anger-.3 sad-.4' },
  // ---- two people
  flirt:{ at:'who', on:'help gift joke dance music sing return apology laugh thanks bump spill lend share warn clean truce compliment five', if:'!did seen t:single i:single t:chem', w:'love 1.1 lonely .6 joy .4 funny .2 shy -.9 brave .2 anger -1 hurry -.4 tie .3', min:.36, k:.45, s:3, far:1.6, max:1, does:'love+.12' },
  invite:{ at:'who', on:'thanks forgive joke return truce share lend help heal', if:'mine t:person !t:couple !i:police !t:police', w:'love .8 tie .6 lonely .6 joy .4 guilt .3 shy -.6 hurry -.8 broke -.2', min:1.06, k:.45, s:2.6, far:1.6, max:1, does:'love+.15 joy+.1' },
  accept:{ at:'who', on:'flirt invite propose', if:'mine t:person', w:'love .7 warm .5 lonely .5 tie .5 joy .4 hurry -.5 anger -1 shy -.1', b:.25, min:1, k:.5, s:2.4, far:1.5, max:1, does:'tie+.3 joy+.4 my:joy+.3 together' },
  kiss:{ at:'who', on:'accept apology gift propose defend music dance forgive return rain warn joke lend confess', if:'t:lover forme', w:'love 1.1 joy .6 tie .4 shy -.6 anger -1 warm .3', b:.1, min:.76, k:.6, s:3, far:.9, max:1, does:'love+.2 joy+.4 tie+.2 my:joy+.3' },
  jealous:{ kind:'shout', at:'who', on:'flirt kiss hug compliment invite', if:'!did !mine t:person !t:couple tocouple', w:'tieto .7 hot .7 proud .6 anger .4 kind -.5 funny -.2', b:.1, min:.16, k:.5, s:2.4, far:6, max:1, does:'my:anger-.1', say:'jealous', he:'{קינא|קינאה} {וצעק|וצעקה} על %t', en:"got jealous and yelled at %t" },
  // ---- fun
  laugh:{ at:'to', if:'!did !mine e:fun !t:down', w:'fun 1.7 funny .6 joy .3 pain -1.4 need -.4 sad -.8 fear -.9 anger -.8 kind -.1', min:.47, k:.4, s:2, far:12, max:2, does:'my:joy+.15' },
  laughoff:{ kind:'joke', at:'who', on:'spill bump laugh fall tease mimic splash hurl pee topple snatch roll advice wind lick', if:'mine seen t:person', w:'funny 1.2 joy .5 fun .5 kind .3 proud -.8 anger -.9 pain -.6 shy -.2', b:.25, min:.6, k:.45, s:2.6, far:4, max:1, does:'joy+.3 anger-.3 guilt-.3 tie+.15', say:'laughoff', he:'{לקח|לקחה} את זה בצחוק', en:"laughed it off" },
  joke:{ at:'who', on:'insult shout threat accuse horn jam queue warn demand advice fine gossip rain alarm complain calm', if:'!did t:person', w:'funny 1.4 fun .4 joy .3 shy -.8 anger -.8 fear -.7 pain -1', b:.18, min:.7, k:.45, s:3, far:6, max:1, does:'joy+.25 anger-.3 tie+.08' },
  cheer:{ at:'who', on:'music dance sing kiss propose defend mimic win return chase heal', if:'!did !mine', w:'joy .8 fun .4 good .6 show .4 warm .3 shy -.4 anger -.6 hurry -.3 crowd .3', min:.78, k:.4, s:2.6, far:14, max:2, does:'joy+.25' },
  five:{ at:'who', on:'joke mimic return defend truce help dance chase win treat', if:'!did seen t:person', w:'joy .9 funny .5 fun .3 shy -.6 tie .3 old -.2 anger -.6', min:1.19, k:.35, s:1.6, far:1.2, max:1, does:'joy+.2 tie+.15' },
  dance:{ at:'crowd', on:'music sing dance kiss cheer chant', if:'!did', w:'joy .7 fun .9 funny .5 shy -1 tired -.5 hurry -.6 anger -.7 old .1', min:.58, k:.45, s:7, far:9, max:2, does:'my:joy+.2', run:.4 },
  sing:{ at:'crowd', on:'music sing dance kiss truce jam rain chant', if:'!did', w:'joy .7 fun .7 funny .3 shy -.9 lonely .2 hurry -.4 anger -.7', min:.6, k:.42, s:6, far:12, max:2, does:'my:joy+.2' },
  play:{ kind:'music', at:'crowd', on:'cheer dance sing kiss jam cry truce rain queue propose accept', if:'!did has:music', w:'joy .5 sad .3 fun .4 kind .3 greedy .2 shy -.2 anger -.5', b:.4, min:.1, k:.5, s:8, far:20, max:1 },
  film:{ at:'who', on:'blow shove insult shout dance music kiss propose crash weird mimic snatch splash hurl chase topple fall pee sing arrest breakup jam wind loose', if:'!mine !did has:phone', w:'wonder .9 show .5 curious .5 kind -.3 need -.7 fear -.5 anger -.3 old -.3 lawful -.1', min:.65, k:.4, s:6, far:9, max:2, does:'clip', run:.15 },
  posing:{ kind:'weird', at:'who', on:'film', if:'mine', w:'funny .9 proud .6 joy .3 shy -1.1 anger -.8 sad -.6 fear -.6', b:.3, min:.44, k:.4, s:3, far:8, max:1, does:'joy+.2', say:'posing', he:'{התחיל|התחילה} לעשות פוזות למצלמה', en:"began to pose for the camera" },
  bet:{ at:'any', on:'insult threat demand accuse chase propose jam fine loose flirt', if:'!mine !did t:person', w:'funny .8 greedy .6 wonder .5 shy -.6 kind -.4 lawful -.3 fear -.5', b:.1, min:.59, k:.35, s:2.6, far:2, max:1, does:'tie+.08' },
  queueup:{ kind:'queue', at:'crowd', on:'treat queue music sell cheer film weird win jam', if:'!mine !did crowd>.45', w:'wonder .7 curious .5 greedy .5 hurry -.5 fear -1 pain -1 anger -.6', b:.05, min:.31, k:.35, s:6, far:9, max:2 },
  // ---- words
  ask:{ at:'to', on:'blow shove shout cry fall faint crash theft broken topple roll loose chase scream flee jam alarm brake arrest breakup stoodup snatch splash queue', if:'!did !mine t:person', w:'wonder 1 curious .7 kind .1 shy -.5 close .1 fear -.4 hurry -.5 need .2', min:.32, k:.25, s:2, far:3, max:1 },
  tell:{ kind:'gossip', at:'who', on:'ask', if:'mine t:person', w:'joy .2 funny .3 proud .3 anger .3 curious .2 hurry -.5 sad .1', b:.55, min:.2, k:.35, s:4, far:3, max:1, does:'story tie+.06 my:anger-.15' },
  gossip:{ at:'mate', on:'blow shove insult shout breakup stoodup propose kiss crash arrest theft unpaid splash hurl snatch chase flirt accept fine topple cutin confess', if:'!did !mine', w:'wonder .8 show .3 curious .4 funny .2 kind -.2 shy -.4 hurry -.3 tie .2', min:.35, k:.35, s:4, far:3, max:1, does:'story' },
  advice:{ at:'to', on:'spill roll fall cry lost crash fine stoodup breakup loose jam topple flirt demand complain theft snatch broken', if:'!did !mine t:person', w:'proud .7 old .35 curious .3 mess .4 need .2 loss .4 funny .2 shy -.8 fear -.8 hurry -.5 kind .2', b:.12, min:.44, k:.4, s:3.4, far:3, max:1 },
  warn:{ at:'who', on:'litter pee topple noise horn jam cutin paint hurl theft loose near splash trip broken unpaid shout spill alarm music', if:'!did seen t:person !t:couple', w:'lawful .9 law .9 mess .6 rude .4 anger .4 old .25 shy -.7 fear -.6 hurry -.4 funny -.3 tie -.2', min:.76, k:.42, s:2.8, far:3.5, max:1 },
  report:{ at:'cop', on:'blow theft weapon shot crash broken paint unpaid death', if:'!did !i:police', w:'law 1.4 lawful .9 loss .4 mine .3 fear .3 kind .1 funny -.4 greedy -.1', min:1.3, k:.4, s:5, far:30, max:1, does:'call:police' },
  callin:{ kind:'call', at:'cousin', on:'insult shove blow threat demand fine theft accuse', if:'!i:called mine has:phone !i:police !i:old', w:'anger .7 fear .5 proud .4 brave -.6 shy .1 loss .3', min:.4, k:.35, s:4, max:1, does:'call:cousin my:anger-.1', he:'{התקשר|התקשרה} לבן דוד', en:"rang a cousin" },
  callmum:{ kind:'call', at:'mum', on:'fall breakup stoodup fine crash theft bump spill cry', if:'!i:called mine has:phone !i:old', w:'sad .9 pain .7 fear .3 loss .3 proud -.6 funny .1', min:.33, k:.3, s:4, max:1, does:'call:mum my:sad-.2', he:'{התקשר|התקשרה} לאמא', en:"rang {his|her} mother" },
  // ---- wishes and profit
  steal:{ kind:'theft', at:'thing', if:'!i:honest !did t:loot t:dropped !i:police', w:'loot 1 greedy 1.2 broke .6 lawful -1.3 kind -.7 fear -.4 brave .2', min:1.13, k:.55, s:1.6, far:1.2, max:1, does:'keep', run:.3 },
  pocket:{ kind:'theft', at:'any', on:'music dance jam blow crash shout insult propose arrest', if:'!mine !did crowd>.4 t:person !t:old t:has:loot !i:police tie<.15', w:'greedy 1.3 broke .8 lawful -1.6 kind -1 show .4 brave .4', min:1.4, k:.5, s:2, far:.9, max:1, does:'take unseen', he:'{שלף|שלפה} ל%t את %W מהכיס', en:"picked %t's pocket and got %W" },
  pickup:{ kind:'found', at:'thing', if:'!did t:dropped', w:'loot .7 curious .4 lawful .3 kind .4 hurry -.3 shy -.1', b:.1, min:.38, k:.3, s:1.6, far:1.2, max:1, does:'keep', say:'pickup', he:'{הרים|הרימה} את %W', en:"picked up %W" },
  chase:{ at:'who', on:'theft snatch loose unpaid wind', if:'!did seen !t:police !i:old', w:'mine .5 loss .6 brave .7 anger .5 lawful .4 tieto .4 fun .3 tired -.6 fear -.7 hurry -.2', b:.15, min:.9, k:.5, s:5, far:25, max:2, does:'catch', run:1 },
  sell:{ at:'any', on:'spill splash rain fall cry jam queue music propose kiss horn cheer arrest', if:'i:trader !did t:person', w:'greedy .6 crowd .5 funny .3 mess .2 show .3 sad -.5', b:.35, min:.89, k:.35, s:3, far:5, max:1, does:'money joy+.05' },
  treat:{ at:'crowd', on:'propose kiss return confess truce music accept help cry forgive jam', if:'i:shop !did', w:'kind 1 joy .8 warm .4 sad .4 greedy -.9 crowd .2', min:.62, k:.5, s:6, far:8, max:1, does:'joy+.3 my:joy+.1' },
  sendoff:{ at:'who', on:'insult shout shove blow topple splash hurl broken threat noise', if:'i:shop !did t:person !t:old', w:'anger .7 mess .5 noise .6 proud .4 brave .4 kind -.3 fear -.5 law .4', b:.1, min:.63, k:.45, s:3, far:3, max:1, does:'out' },
  close:{ at:'self', on:'broken blow theft weapon shot crash topple death', if:'i:shop', w:'fear .8 sad .7 loss .7 mine .4 tired .4 anger .3 greedy -.5', min:.58, k:.5, s:5, max:1, does:'close' },
  clean:{ at:'self', on:'spill roll topple litter broken splash pee crash hurl', w:'mess 1.2 lawful .6 kind .3 proud -.4 hurry -.5 anger -.3 fear -.7 cleaner .7 did .35', b:-.1, min:.62, k:.35, s:6, far:3, max:1, does:'clean my:guilt-.2' },
  // ---- people on duty
  settle:{ at:'who', on:'insult shout shove threat accuse splash hurl demand report blow', if:'i:police !did t:person', w:'rude .5 pain .5 lawful .3', b:.55, min:.36, k:.45, s:4, far:1.6, max:1, does:'anger-.45 fear+.15' },
  arrest:{ at:'who', on:'blow theft weapon shot death', if:'i:police !did seen t:person', w:'law 1 lawful .5 pain .4 kind -.4', min:.73, k:.6, s:6, far:1.2, max:1, does:'out sad+.3 fear+.2' },
  fine:{ at:'who', on:'jam litter topple pee noise horn spill paint loose', if:'i:inspector !did seen t:person', w:'law .8 mess .7 noise .4 lawful .7 kind -.5', b:.3, min:.48, k:.45, s:5, far:1.6, max:1, does:'anger+.15 sad+.1' },
  // ---- animals: they want food, friends and quiet, and are nobody's enemy
  barks:{ kind:'bark', at:'who', on:'shout scream horn alarm noise flee chase music fall bark loose dance', if:'i:dog !did', w:'noise .8 show .3', b:.2, min:.5, k:.4, s:2, far:9, max:2 },
  bolt:{ kind:'loose', at:'self', on:'horn alarm scream crash topple blow noise bark shot snatch', if:'i:dog i:leash', w:'fear 1 noise .8 risk .5 curious .4', min:.58, k:.5, s:2, max:1, does:'free', run:1 },
  grabfood:{ kind:'snatch', at:'any', on:'loose fall spill chase shout music laugh hug kiss film gossip dance roll shove invite', if:'i:animal t:has:food !t:animal reach', w:'hunger .8 greedy .3 fear -.6', b:.2, min:.88, k:.5, s:2, far:7, max:1, does:'take', run:.6 },
  licks:{ kind:'lick', at:'to', on:'cry fall breakup stoodup spill faint roll', if:'i:dog t:person reach', w:'need .6 sad .5 kind .4', b:.35, min:.36, k:.45, s:3, far:6, max:1, does:'joy+.35 sad-.4 anger-.2' },
  pees:{ kind:'pee', at:'thing', on:'topple litter spill gossip invite flirt music loose', if:'i:dog t:topple', w:'joy .1 fun .1 funny .4', b:.22, min:.45, k:.4, s:2.5, far:5, max:1 },
  // ---- behind a wheel
  honk:{ kind:'horn', at:'who', on:'jam brake loose roll dance shove blow fall queue crash', if:'i:driver !did', w:'anger .8 hot .5 hurry .7 mess .4 kind -.5 funny .1 again -.4', b:.2, min:.75, k:.45, s:2, far:22, max:2, does:'my:anger-.1' },
  getout:{ kind:'jam', at:'crowd', on:'horn crash shout insult music dance propose', if:'i:driver road', w:'anger .7 wonder .6 curious .5 hot .3 hurry -.5 shy -.4', b:.05, min:.44, k:.4, s:5, max:1, he:'{עצר|עצרה} באמצע הכביש {ויצא|ויצאה} לראות', en:"stopped in the middle of the road and got out to look" },
};

// ------------------------------------------------------------------ what the world does by itself, without anybody wanting it
// after = kinds · p = how likely · s = seconds later · near = metres · to = who has to be there, it happens to him · thing = what has to stand there · by = none: nobody's fault · self = he does it himself · gives = the happening
export const WORLD = [
  { after:'flee chase dance film snatch loose', p:.34, s:[.4, 1.6], near:3.2, to:'has:drink', gives:'spill', k:.45, does:'spend wet' },
  { after:'flee chase snatch loose', p:.34, s:[.4, 1.8], near:3.2, to:'has:roll', gives:'roll', k:.5, does:'spend' },
  { after:'flee chase shove snatch', p:.22, s:[.4, 1.8], near:3.5, thing:'topple', gives:'topple', k:.5 },
  { after:'flee chase snatch', p:.3, s:[.4, 1.6], near:2.6, to:'person !down', gives:'bump', k:.45 },
  { after:'flee chase scream horn crash alarm blow', p:.14, s:[.3, 1.2], near:8, to:'dog leash', gives:'loose', k:.5, self:1, does:'free' },
  { after:'spill splash rain roll', p:.13, s:[3, 12], near:7, to:'person !down !old', gives:'fall', k:.45, self:1, does:'down' },
  { after:'roll loose', p:.2, s:[1.5, 5], near:16, to:'driver', gives:'brake', k:.5, self:1 },
  { after:'brake blow crash dance propose fall', p:.22, s:[2, 6], near:22, road:1, to:'driver', gives:'jam', k:.45, self:1 },
  { after:'topple', p:.3, s:[.5, 1.5], near:4, thing:'alarm', by:'none', gives:'alarm', k:.5 },
  { after:'leave flee breakup hug kiss chase', p:.13, s:[.5, 2], near:3, of:'who', to:'has:loot', gives:'lost', k:.45, self:1, does:'dropit' },
  { after:'spill', p:.10, s:[.5, 1.5], near:3, to:'has:laptop', gives:'broken', k:.5, does:'spend' },
];

// ------------------------------------------------------------------ things in hands and pockets
// name: [tags, Hebrew, English with article, English "the ..."]
export const GOODS = {
  coffee:['drink hot gift','קפה|הקפה','a coffee'], icecoffee:['drink gift','קפה קר|הקפה הקר','an iced coffee'], beer:['drink','בירה|הבירה','a beer'], juice:['drink gift','מיץ גזר|מיץ הגזר','a carrot juice'], sahlab:['drink hot gift','סחלב|הסחלב','a cup of sahlab'], water:['drink gift','בקבוק מים|בקבוק המים','a bottle of water'], soup:['drink hot gift','מרק כתום|המרק הכתום','a pumpkin soup'],
  pita:['food soft','פיתה עם פלאפל|הפיתה עם הפלאפל','a falafel in pita'], burekas:['food soft gift','בורקס|הבורקס','a burekas'], pizza:['food soft gift','מגש פיצה|מגש הפיצה','a pizza'], sufganiya:['food soft gift','סופגנייה|הסופגנייה','a doughnut'], schnitzel:['food soft','שניצל בחלה|השניצל בחלה','a schnitzel in challah'], cake:['food soft gift','עוגת גבינה|עוגת הגבינה','a cheesecake'], seeds:['food gift','גרעינים|הגרעינים','a bag of sunflower seeds'],
  clementines:['roll','שקית קלמנטינות|הקלמנטינות','a bag of clementines|the clementines'], lemons:['roll','ארגז לימונים|הלימונים','a crate of lemons|the lemons'], books:['roll','ערימת ספרים|הספרים','a pile of books|the books'], papers:['roll wind','ערימת טפסים|הטפסים','a pile of forms|the forms'],
  flowers:['gift soft love','זר פרחים|זר הפרחים','a bunch of flowers|the flowers'], ring:['loot love','טבעת|הטבעת','a ring'], umbrella:['lend wind','מטרייה|המטרייה','an umbrella','rain splash wind'], coat:['lend','מעיל|המעיל','a coat'], tissue:['gift','טישו|הטישו','a tissue'], book:['gift','ספר מתח|ספר המתח','a thriller'], hat:['wind','כובע|הכובע','a hat'], car:['','מכונית|המכונית','a car'],
  phone:['phone loot','טלפון|הטלפון','a phone'], wallet:['loot','ארנק|הארנק','a wallet'], keys:['loot','צרור מפתחות|צרור המפתחות','a bunch of keys|the keys'], bag:['loot','תיק|התיק','a bag'], laptop:['laptop loot','מחשב נייד|המחשב הנייד','a laptop'], parcel:['loot','חבילה|החבילה','a parcel'],
  sax:['music','סקסופון|הסקסופון','the saxophone'], guitar:['music','גיטרה|הגיטרה','the guitar'], speaker:['music','מוזיקה מהרמקול|הרמקול','music from a speaker|the speaker'], accordion:['music','אקורדיון|האקורדיון','the accordion'], drum:['music','תוף|התוף','the drum'],
};
/** what stands around */
export const FURNITURE = {
  window:['','חלון|החלון','a window'], shopfront:['','חלון ראווה|חלון הראווה','a shop window'], door:['','דלת|הדלת','a door'], balcony:['','מעקה זכוכית|מעקה הזכוכית','a glass balustrade'], wall:['','קיר|הקיר','a wall'], awning:['','סוכך|הסוכך','an awning'], shutter:['','תריס גלילה|תריס הגלילה','a roller shutter'], garage:['','שער חניון|שער החניון','a garage door'], pillar:['','עמוד|העמוד','a pillar'], fence:['','גדר|הגדר','a fence'], kiosk:['','קיוסק|הקיוסק','a kiosk'], house:['','בניין|הבניין','a building'],
  scooters:['topple alarm','שורת קורקינטים|שורת הקורקינטים','a row of scooters|the whole row of scooters'], bin:['topple','פח|הפח','a bin'], moped:['topple alarm','קטנוע|הקטנוע','a moped'], bikes:['topple','שורת אופניים|שורת האופניים','a row of bicycles|the whole row of bicycles'], board:['topple','שלט|השלט של המסעדה','a restaurant sign'], stall:['topple','דוכן תותים|דוכן התותים','a strawberry stall'], chairs:['topple','ערימת כיסאות|ערימת הכיסאות','a stack of chairs'], plant:['topple','עציץ ענק|העציץ הענק','a huge flowerpot'],
};

// ------------------------------------------------------------------ who is in the street
// name: [Hebrew man|woman (with article), English, tags, traits and needs that differ from most people, what is in the hands and pockets (? = sometimes, a|b = one of them)]
export const ROLES = {
  passer:['הבחור בחולצה הצהובה|הבחורה בחולצה הצהובה', 'the man in the yellow shirt|the woman in the yellow shirt', 'single', '', 'phone ?coffee ?bag'],
  courier:['השליח|השליחה', 'the courier', 'work', 'hurry .8 brave .1', 'phone parcel|pizza'],
  waiter:['המלצר|המלצרית', 'the waiter|the waitress', 'work cleaner single', 'tired .5 funny .1', 'phone ?coffee'],
  kiosk:['בעל הקיוסק|בעלת הקיוסק', 'the kiosk owner', 'shop trader old', 'curious .2 funny .15', 'phone seeds water coffee'],
  florist:['מוכר הפרחים|מוכרת הפרחים', 'the flower seller', 'trader shop', 'funny .15', 'flowers flowers phone'],
  baker:['האופה|האופה', 'the baker', 'shop trader', 'kind .15 tired .5', 'burekas sufganiya'],
  grandma:['|הסבתא עם העגלה', '|the grandmother with the trolley', 'old', 'kind .2 proud .15 curious .2 shy -.3', 'clementines tissue coat'],
  grandpa:['הסבא עם השש־בש|', 'the grandfather with the backgammon board|', 'old', 'proud .15 funny .1', 'seeds hat'],
  dogs:['האיש עם הכלב|האישה עם הכלב', 'the man with the dog|the woman with the dog', 'owner single', 'kind .1', 'phone ?coffee'],
  tourist:['התייר עם המפה|התיירת עם המפה', 'the tourist with the map', 'single', 'curious .3 kind .1 hot -.2', 'phone wallet hat bag'],
  student:['הסטודנט|הסטודנטית', 'the student', 'single', 'broke .7 tired .5 funny .1', 'phone books|laptop ?icecoffee'],
  techie:['ההייטקיסט|ההייטקיסטית', 'the software man|the software woman', 'single', 'hurry .4', 'phone laptop icecoffee'],
  lover:['הבחור בדייט|הבחורה בדייט', 'the man on a date|the woman on a date', 'date', 'hurry -.2 lonely -.3', 'phone ?flowers ?coffee wallet'],
  runner:['הבחור עם נעלי הריצה|הבחורה עם נעלי הריצה', 'the man in running shoes|the woman in running shoes', 'single', 'brave .15 tired .3', 'phone ?water'],
  pilates:['האיש עם מזרן הפילאטיס|האישה עם מזרן הפילאטיס', 'the man with the pilates mat|the woman with the pilates mat', 'single', 'proud .1 tired .3', 'phone icecoffee'],
  busker:['הנגן ברחוב|הנגנית ברחוב', 'the street musician', 'musician single', 'broke .6 shy -.4', 'sax|guitar|accordion'],
  cleaner:['מנקה הרחובות|מנקת הרחובות', 'the street cleaner', 'cleaner work', 'lawful .2 tired .4', '?water'],
  builder:['הפועל עם הקסדה|הפועלת עם הקסדה', 'the builder with the helmet', 'work', 'brave .2 hunger .4', 'phone pita|schnitzel'],
  taxi:['נהג המונית|נהגת המונית', 'the taxi driver', 'driver', 'hot .15 proud .2 funny .15 shy -.3', 'phone ?coffee wallet'],
  driver:['הנהג|הנהגת', 'the driver', 'driver', 'hurry .5 hot .1', 'phone wallet'],
  rider:['הרוכב על הקורקינט|הרוכבת על הקורקינט', 'the man on the scooter|the woman on the scooter', 'driver single', 'hurry .5 lawful -.2', 'phone'],
  cyclist:['רוכב האופניים|רוכבת האופניים', 'the cyclist', 'driver single', 'lawful .1 proud .15', 'phone water'],
  nurse:['האח מאיכילוב|האחות מאיכילוב', 'the nurse', 'medic single', 'kind .25 tired .6 brave .2', 'phone coffee tissue'],
  police:['השוטר|השוטרת', 'the policeman|the policewoman', 'police', 'lawful .35 brave .3 tired .5', 'seeds'],
  inspector:['הפקח|הפקחית', 'the municipal inspector', 'inspector', 'lawful .4 proud .2', 'phone papers'],
  soldier:['החייל עם התיק|החיילת עם התיק', 'the soldier with the big bag', 'single', 'tired .8 brave .2', 'phone bag ?pita'],
  influencer:['המשפיען|המשפיענית', 'the influencer', 'single', 'proud .25 shy -.4 curious .1', 'phone juice'],
  neighbour:['השכן מהמרפסת|השכנה מהמרפסת', 'the neighbour from the balcony', 'old', 'curious .3 tired .4 lawful .15', 'soup coat'],
  board:['יושב ראש ועד הבית|יושבת ראש ועד הבית', 'the head of the house committee', 'old', 'lawful .3 proud .3 shy -.3', 'papers keys phone'],
  lawyer:['עורך הדין|עורכת הדין', 'the lawyer', 'single', 'proud .2 lawful .1 greedy .15 hurry .4', 'phone coffee papers'],
  barber:['הספר|הספרית', 'the barber', 'shop', 'curious .3 shy -.4 funny .1', 'phone coffee'],
  carer:['המטפל עם כיסא הגלגלים|המטפלת עם כיסא הגלגלים', 'the carer with the wheelchair', 'medic', 'kind .25 shy .05', 'phone tissue ?umbrella'],
  drummer:['המתופף|המתופפת', 'the drummer', 'musician single', 'shy -.4 hot .05', 'drum phone water'],
  flagman:['הבחור עם הדגל|הבחורה עם הדגל', 'the man with the flag|the woman with the flag', 'camp single', 'proud .1 shy -.2', 'phone ?water'],
  bride:['החתן עם הנעליים הלבנות|הכלה בנעלי הספורט', 'the groom in white shoes|the bride in trainers', 'date', 'joy .4 shy -.2 hurry .3', 'flowers phone'],
  greengrocer:['הירקן|הירקנית', 'the greengrocer', 'shop trader', 'funny .15 shy -.4', 'lemons juice'],
  cousin:['הבן דוד|הבת דודה', 'the cousin', 'single', 'brave .3 proud .2 hot .1', 'phone pita'],
  mum:['|אמא', '|the mother', 'old', 'kind .3 proud .2 shy -.4 curious .3', 'soup tissue coat'],
  dog:['הכלב|הכלבה', 'the dog', 'dog animal leash', 'hunger .5 curious .3', ''], cat:['החתול|החתולה', 'the cat', 'cat animal', 'hunger .7', ''], crow:['העורב|', 'the crow', 'bird animal', 'hunger .7 greedy .3', ''],
};
/** strangers have to be told apart: man|woman, Hebrew and English */
export const LOOKS = [['הבחור בחולצה הצהובה|הבחורה בחולצה הצהובה','the man in the yellow shirt|the woman in the yellow shirt'],['הבחור עם הזקן|הבחורה עם השיער הכחול','the man with the beard|the woman with the blue hair'],['האיש עם התיק האדום|האישה עם התיק האדום','the man with the red bag|the woman with the red bag'],['הבחור עם האוזניות|הבחורה עם האוזניות','the man with the headphones|the woman with the headphones'],['האיש בכפכפים|האישה בכפכפים','the man in flip-flops|the woman in flip-flops'],['הבחור עם הכובע|הבחורה עם הכובע','the man with the hat|the woman with the hat'],['האיש עם השפם|האישה עם המשקפיים הגדולים','the man with the moustache|the woman with the big glasses'],['הבחור בחליפה|הבחורה בחליפה','the man in the suit|the woman in the suit'],['האיש עם הצעיף|האישה עם הצעיף','the man with the scarf|the woman with the scarf'],['הבחור הגבוה|הבחורה הגבוהה','the tall man|the tall woman'],
  ['הבחור עם הקעקוע|הבחורה עם הקעקוע','the man with the tattoo|the woman with the tattoo'],['האיש עם שקיות הסופר|האישה עם שקיות הסופר','the man with the shopping bags|the woman with the shopping bags'],['הבחור במעיל הירוק|הבחורה במעיל הירוק','the man in the green coat|the woman in the green coat'],['האיש עם הקוקו|האישה עם הקוקו','the man with the ponytail|the woman with the ponytail'],['הבחור עם משקפי השמש|הבחורה עם משקפי השמש','the man in sunglasses|the woman in sunglasses'],['האיש עם המזוודה|האישה עם המזוודה','the man with the suitcase|the woman with the suitcase'],
  ['הבחור בטרנינג|הבחורה בטרנינג','the man in the tracksuit|the woman in the tracksuit'],['הבחור עם התיק מבד|הבחורה עם התיק מבד','the man with the cloth bag|the woman with the cloth bag'],['האיש בסוודר הפסים|האישה בסוודר הפסים','the man in the striped jumper|the woman in the striped jumper'],['הבחור בג׳ינס הקרוע|הבחורה בג׳ינס הקרוע','the man in torn jeans|the woman in torn jeans'],['האיש עם הלפטופ מתחת ליד|האישה בשמלה האדומה','the man with a laptop under his arm|the woman in the red dress'],['הבחור עם המגבת|הבחורה עם המגבת','the man with the beach towel|the woman with the beach towel']];
export const DOGS = [['שניצל','Schnitzel'],['במבה','Bamba'],['מלפפון','Cucumber'],['ביסלי','Bissli'],['טחינה','Tahini'],['לימון','Lemon'],['חומי','Hummi'],['סבאבה','Sababa'],['צ׳יפס','Chips'],['קוקוס','Coconut']];
/** how people belong together: what they think of each other at first */
export const TIES = { couple:.85, family:.8, friend:.62, colleague:.42, pet:.9 };

// ------------------------------------------------------------------ streets for the test and for everything that happens far away, as numbers only
// people: how many of whom (below 1 = sometimes) · things · road = cars can be blocked here
export const PLACES = {
  boulevard:{ he:'בשדרה', en:'on the boulevard', road:0, people:'kiosk 1 grandpa 1.6 grandma .8 carer .5 dogs 2.2 student 1.6 techie 1.4 lover 2 runner 1.2 pilates 1 busker .7 tourist 1 rider 1.5 cyclist 1.3 passer 5 soldier .7 influencer .5 cleaner .4 nurse .3 courier 1 crow .8 cat .5 police .25', things:'scooters bin bikes board' },
  corner:{ he:'בפינה ליד הקיוסק', en:'at the corner by the kiosk', road:1, people:'kiosk 1 taxi 1.4 driver 2.2 courier 1.8 inspector .5 passer 6 student 1 techie 1 grandma .9 dogs 1.2 rider 1.5 lawyer .6 barber .8 builder .8 neighbour .9 soldier .4 cat .6 police .35 tourist .6', things:'scooters moped bin stall' },
  terrace:{ he:'ליד בית הקפה', en:'outside the cafe', road:1, people:'waiter 2 lover 3 techie 2 student 1.6 influencer .8 lawyer .7 passer 4 dogs 1.4 florist .6 busker .5 driver 1.6 taxi .7 courier 1 grandma .5 bride .12 cat .7 crow .5 tourist .8 inspector .3', things:'chairs plant scooters board' },
  market:{ he:'בין הדוכנים', en:'between the stalls', road:0, people:'greengrocer 1.4 baker 1 florist 1 grandma 1.8 passer 6 tourist 1.4 courier 1 student 1 builder .8 cleaner .7 busker .6 lover 1.2 dogs .8 cat 1 crow .4 carer .6 grandpa .7 police .25', things:'stall stall bin chairs' },
  entrance:{ he:'ליד הכניסה לבניין', en:'by the entrance of the house', road:1, people:'board 1 neighbour 2 courier 1.3 grandma 1 grandpa .8 dogs 1.4 student 1.4 passer 3.5 driver 1.6 carer .6 lawyer .4 runner .6 techie .8 cat 1.1 builder .7 soldier .4 inspector .3 rider .8', things:'bin moped bikes plant' },
  rally:{ he:'בשולי ההפגנה', en:'at the edge of the rally', road:0, people:'flagman 5 drummer 1.4 passer 3 kiosk .8 florist .3 grandma .8 police 1.2 nurse .4 lover 1.2 student 1.4 techie 1 influencer .6 tourist .8 grandpa .6 dogs .5 soldier .5 cleaner .4 waiter .5', things:'bin scooters board' },
  bars:{ he:'ליד הברים', en:'by the bars', road:1, people:'waiter 1.4 lover 3 passer 5 student 1.8 techie 1.4 taxi 1.4 driver 1 influencer .6 busker .6 neighbour 1.2 courier .8 police .4 rider 1.3 nurse .4 cat .8 drummer .3 soldier .4 kiosk .7', things:'scooters chairs bin plant' },
};
/** how it begins. The game has a hundred other beginnings (the player, scenes, traffic); this list is for the test and for far away. w = how often */
export const STARTS = [
  { kind:'spill', who:'person has:drink', to:'person', acc:1, w:3, does:'wet spend' }, { kind:'bump', who:'person', to:'person', acc:1, w:2 }, { kind:'loose', who:'dog leash', w:2, does:'free' }, { kind:'fall', who:'person !old', w:1.4, does:'mydown' }, { kind:'lost', who:'person has:loot', w:2, does:'dropit' },
  { kind:'theft', who:'person single !honest', to:'person has:loot !old', w:.5, does:'take' }, { kind:'theft', who:'person single !honest', to:'person has:loot !old', w:.5, does:'take unseen' }, { kind:'topple', who:'person', thing:'topple', w:.5, does:'unseen' }, { kind:'compliment', who:'person', to:'person', w:1.6 }, { kind:'music', who:'musician', w:1.6 }, { kind:'horn', who:'driver', to:'person', w:1.2 }, { kind:'topple', who:'person', thing:'topple', acc:1, w:1.6 },
  { kind:'snatch', who:'animal', to:'person has:food', w:1.8, does:'take' }, { kind:'insult', who:'person', to:'person', w:1 }, { kind:'propose', who:'date', to:'couple', w:.35, k:.7 }, { kind:'wind', to:'person has:wind', w:1.2, does:'dropit' }, { kind:'cutin', who:'person', to:'person', w:1.5 },
  { kind:'roll', who:'person', to:'person has:roll', acc:1, w:1.4, does:'spend' }, { kind:'jam', who:'driver', w:1 }, { kind:'fine', who:'inspector', to:'driver', w:1.6 }, { kind:'stoodup', who:'date', to:'couple', w:.6 }, { kind:'shout', who:'person', to:'person', w:1 }, { kind:'litter', who:'person has:food', w:.8, does:'spend' },
  { kind:'gift', who:'person has:gift', to:'person', not:'tissue', w:1, does:'give' }, { kind:'pee', who:'dog', thing:'topple', w:.8 }, { kind:'flirt', who:'single', to:'single', w:.9 }, { kind:'rain', w:.6 }, { kind:'crash', who:'driver', to:'driver', acc:1, w:.35, k:.45 }, { kind:'cry', who:'person', w:.8 }, { kind:'weird', who:'person', w:.7 }, { kind:'unpaid', who:'person', to:'shop', w:.7 }, { kind:'chant', who:'camp', w:.8 },
];
// ------------------------------------------------------------------ rows that belong to one place
for (const [a, b] of [[KINDS, TROUBLES],[KINDS, PRIVATE],[KINDS, NEWS.KINDS],[DEEDS, NEWS.DEEDS],[KINDS, K.KINDS],[DEEDS, K.DEEDS],[GOODS, K.GOODS],[ROLES, K.ROLES],[PLACES, K.PLACES]]) Object.assign(a, b); STARTS.push(...K.STARTS, ...NEWS.STARTS); for (const d in NEWS.ALSO) DEEDS[d].on += ' '+NEWS.ALSO[d];
for (const f in K.FIGS) ROLES['fig_'+f] = K.FIGS[f]; for (const f in K.OLD) ROLES['fig_'+f+'_old'] = K.OLD[f]; for (const f in ROLES) if (f.startsWith('fig_')) ROLES[f][2] += ' fig'; for (const d in K.ALSO) DEEDS[d].on += ' '+K.ALSO[d]; for (const d in K.HOT) if (DEEDS[d]) DEEDS[d].w += ' heat '+K.HOT[d];
