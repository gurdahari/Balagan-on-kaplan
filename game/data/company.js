// Who walks, stands and sits together: rows only, read by js/life/company.js (they stay together) and js/life/converse.js (they talk). The rule is docs/SENSE.md, explained in docs/MINDS.md
/** he men|women, en, w = how often in the street, n = sizes to draw from, sex and age of the members in order (null = any; 'x' = the other sex than the first), is = what else they count as when a thread asks for a tie,
 *  mind = the tie in data/minds.js and how strong, way = how they walk, v = pace (1 = as fast as the slowest), far = after how many minutes they may part, met = how long they have known each other (0 = just met .. 1 = always) */
export const TIES = {
  friends:{ he:'חברים|חברות', en:'friends', w:5, n:[2,2,2,2,3,3,4], sex:null, age:null, is:'', mind:['friend', .6], way:'side side ahead back', v:.95, far:[9,30], met:.6 },
  best:{ he:'החברים הכי טובים|החברות הכי טובות', en:'best friends', w:2.6, n:[2], sex:['=','='], age:null, is:'friends', mind:['friend', .85], way:'side arm side back hug', v:.92, far:[14,40], met:.95 },
  flatmates:{ he:'שותפים|שותפות', en:'flatmates', w:1.4, n:[2,2,3], sex:null, age:['young','young','young'], is:'friends', mind:['friend', .5], way:'side ahead', v:1, far:[14,40], met:.5 },
  army:{ he:'חברים מהצבא|חברות מהצבא', en:'friends from the army', w:1, n:[2,2,3], sex:['=','=','='], age:null, is:'friends', mind:['friend', .75], way:'side ahead back', v:1, far:[9,25], met:.85 },
  study:{ he:'חברים ללימודים|חברות ללימודים', en:'study partners', w:1.2, n:[2,2,3], sex:null, age:['young','young','young'], is:'friends', mind:['friend', .45], way:'side ahead', v:1, far:[8,20], met:.4 },
  band:{ he:'חברי להקה|חברות להקה', en:'a band', w:.4, n:[3,3,4], sex:null, age:['young','young','young','young'], is:'friends', mind:['friend', .6], way:'side ahead', v:.95, far:[14,40], met:.7 },
  sisters:{ he:'אחים|אחיות', en:'sisters', w:.9, n:[2,2,3], sex:['f','f','f'], age:null, is:'family siblings', mind:['family', .85], way:'side arm', v:.95, far:[12,30], met:1 },
  brothers:{ he:'אחים|אחיות', en:'brothers', w:.8, n:[2,2,3], sex:['m','m','m'], age:null, is:'family siblings', mind:['family', .8], way:'side ahead', v:1, far:[12,30], met:1 },
  sibs:{ he:'אח ואחות|אח ואחות', en:'brother and sister', w:.7, n:[2], sex:['x','x'], age:null, is:'family siblings', mind:['family', .85], way:'side ahead', v:1, far:[12,30], met:1 },
  parent:{ he:'הורה וילד גדול|אמא ובת', en:'parent and grown-up child', w:1.4, n:[2], sex:null, age:['old','young'], is:'family', mind:['family', .9], way:'side arm ahead', v:1, far:[14,40], met:1 },
  couple_new:{ he:'זוג חדש|זוג חדש', en:'a new couple', w:1.5, n:[2], sex:['x','x'], age:['young','young'], is:'couple', mind:['couple', .8], way:'hand hug hand side', v:.85, far:[20,60], met:.3 },
  couple:{ he:'זוג|זוג', en:'a couple', w:2.2, n:[2], sex:['x','x'], age:null, is:'', mind:['couple', .85], way:'hand side side hug arm', v:.92, far:[20,60], met:.9 },
  couple_old:{ he:'זוג ותיק|זוג ותיק', en:'an old couple', w:1.2, n:[2], sex:['x','x'], age:['old','old'], is:'couple', mind:['couple', .95], way:'hand arm ahead', v:.9, far:[20,60], met:1 },
  couple_cross:{ he:'זוג אחרי ריב|זוג אחרי ריב', en:'a couple after a quarrel', w:.7, n:[2], sex:['x','x'], age:null, is:'couple', mind:['couple', .6], way:'ahead', v:1.05, far:[20,60], met:.8 },
  date:{ he:'דייט ראשון|דייט ראשון', en:'a first date', w:1, n:[2], sex:['x','x'], age:['young','young'], is:'', mind:['friend', .3], way:'side', v:.9, far:[12,30], met:0 },
  met:{ he:'הכירו הרגע|הכירו הרגע', en:'just met', w:0, n:[2], sex:null, age:null, is:'', mind:['friend', .3], way:'side', v:.95, far:[3,8], met:0 },
  colleagues:{ he:'עובדים יחד|עובדות יחד', en:'colleagues', w:2.2, n:[2,2,3,3,4], sex:null, age:null, is:'work', mind:['colleague', .45], way:'side ahead', v:1.05, far:[7,18], met:.5 },
  boss:{ he:'מנהל ועובד|מנהלת ועובדת', en:'boss and worker', w:.5, n:[2], sex:null, age:['old','young'], is:'work', mind:['colleague', .3], way:'ahead side', v:1.05, far:[6,14], met:.4 },
  neighbours:{ he:'שכנים|שכנות', en:'neighbours', w:.9, n:[2,2,3], sex:null, age:['old',null,null], is:'', mind:['friend', .35], way:'side', v:.85, far:[5,14], met:.8 },
  running:{ he:'קבוצת ריצה|קבוצת ריצה', en:'a running group', w:.25, n:[3,4], sex:null, age:['young','young','young','young'], is:'friends', mind:['friend', .4], way:'ahead', v:2.2, far:[20,40], met:.4 },
  tourists:{ he:'תיירים|תיירות', en:'tourists', w:.8, n:[2,3,4], sex:null, age:null, is:'', mind:['friend', .6], way:'side ahead', v:.8, far:[30,60], met:.6 },
  movers:{ he:'מעבירים דירה|מעבירות דירה', en:'moving house', w:.8, n:[2], sex:null, age:['young','young'], is:'', mind:['friend', .6], way:'haul sofa', v:.92, far:[90,120], met:.6, hours:[8,21] },
  carer:{ he:'מטפל וקשיש|מטפלת וקשישה', en:'carer and the old person', w:.6, n:[2], sex:null, age:['old','young'], is:'', mind:['friend', .6], way:'arm', v:.72, far:[20,60], met:.8 },
};
/** how they walk: distance between two shoulders, how far one is ahead or behind, clip of the walk for the left and the right one (hand in hand), alt = the same with the roles changed
 *  (load = a thing both carry, drawn by js/actors/habits.js; idle = how they stand with it; arm: who offers it, default the right one; hug: who lays the arm round; support: who is hurt, default the left one), the pace */
export const WAYS = { side:{ d:.72 }, arm:{ d:.43, clip:['walk_arm_r', 'walk_arm_l'], alt:['walk_arm_lm', 'walk_arm_rm'] }, hug:{ d:.40, clip:['walk_hug_r', 'walk_hug_l'], alt:['walk_hug_lm', 'walk_hug_rm'] },
  support:{ d:.40, clip:['walk_supported', 'walk_support'], alt:['walk_support_r', 'walk_supported_l'] }, hand:{ d:.60, clip:['walk_hand_r', 'walk_hand_l'] }, ahead:{ d:.70, f:[.42, 0, .1, -.3] }, back:{ d:.95, f:[0, 0] }, haul:{ d:0, f:[0, -1.55], clip:['walk_haul', 'walk_haul'], idle:'stand_haul', load:['mattress','mattress','door_old','picture_big'] }, sofa:{ d:0, f:[0,-1.98], clip:['walk_lift_f', 'walk_lift_b'], idle:['stand_lift_f', 'stand_lift_b'], load:'sofa_two', at:[0, .70] }, row:{ d:.1, f:[0, -.98, -1.9, -2.8] } };
/** share of the people on foot who are not alone, by the hour (day, evening) and on the weekend; share of the places taken by those who stand and talk */
export const SHARE = { day:.42, evening:.62, morning:.2, weekend:.12, stand:.07 };
/** what a gesture is made of: by the mood of the line 0 calm .. 1 furious, and by how it is meant */
export const HANDS = { calm:['talk_neutral_1','talk_neutral_2','talk_neutral_3','talk_neutral_4','talk_relaxed','talk_left','talk_right','talk_cool'], warm:['talk_excited','talk_neutral_5','talk_sure','talk_excited_2'], hot:['talk_angry','talk_stressed','argue','talk_angry_2'], sad:['talk_sad','talk_nervous'], hear:['listen','listen_2','listen_3','listen_4'], hearsad:['listen_sad'], hearhot:['listen_angry','listen_no'], hearwarm:['listen_excited','listen_3'] };
/** stage directions of a line (`do`): [clip, 'u' = arms and head only, 'b' = whole body and they stand still, seconds]; stop and go are for the whole company */
export const ACTS = {
  stop:[null,'s'], go:[null,'g'], laugh:['laugh','u',2.6], laughhard:['laugh_hard','b',4], cry:['cry_stand','b',4], facepalm:['facepalm','u',2.4], shrug:['fid_shrug','u',1.6], nod:['g_nod','u',1.5], no:['shake_head','u',1.8], point:['point','u',1.9], there:['g_there','u',2], count:['g_count','u',2.4], me:['g_me','u',1.6], oy:['g_oy','u',2.3], what:['g_what','u',1.6], crazy:['g_crazy','u',1.7], big:['g_big','u',1.7], swear:['g_swear','u',1.8], beg:['g_beg','u',1.9], heaven:['g_heaven','u',1.9], enough:['g_enough','u',1.2], tasty:['g_tasty','u',1.5], chop:['g_chop','u',1.6], come:['g_come','u',1.7], soso:['g_soso','u',1.5], tap:['g_tap','u',1.5],
  think:['fid_think','u',3], hair:['fid_hair','u',3], yawn:['fid_yawn','u',3], look:['look_watch','u',1.7], phone:['phone_text','u',4], show:['give','u',1.6], call:['phone_talk','u',4], whisper:['hands_mouth','u',2.4], clap:['clap_1','u',2.3], hands:['hands_up','u',2], wipe:['wipe_face','u',2.4], bag:['search_pockets','b',3.4], watch:['look_up','u',3], kick:['kick_low','b',.8], mimic:['host_hype','u',3], pic:['take_picture','u',2.4], heart:['clap_chest','u',1], angry:['talk_angry','u',3], sigh:['facepalm','u',2],
};
/** the hands of those one does not hear: names of ACTS that need no words, calm and in a quarrel */
export const SILENT = { calm:['oy','what','big','soso','tasty','me','count','there','shrug','hair','heaven','tap','think'], hot:['enough','chop','swear','crazy','no','what','heaven'] };
/** what comes of a conversation (`do` of an end: [who, verb, target]; who = a b c, both, all; besides these every name of ACTS and DUETS): what is seen */
export const DEEDS = {
  go:'they go there: see PLACES', back:'they turn round, something was forgotten', wait:'they wait', part:'they part with a goodbye', slow:'they walk slowly for a while', run:'they run', race:'they race to the corner', dance:'they dance', laugh:'they laugh',
  call:'a phone call, one hears half of it', message:'types a message', transfer:'sends money', photo:'a picture of them all', film:'films what is there', search:'searches bag and pockets', sit:'sits down', buy:'goes into the next shop and comes out with a bag', lend:'gives something', share:'shares food', swap:'two things change hands', giveback:'gives something back',
  confront:'goes to somebody who stands there and has a word with him', apologise:'says sorry with the hand on the heart', hide:'turns away and hides the face', follow:'they follow somebody', ring:'rings a bell', ask:'asks a passer-by', askhero:'asks the player', scooter:'looks for a scooter', taxi:'waves for a taxi', bus:'goes to the bus stop',
  bet:'they shake hands on a bet', mimic:'imitates somebody', help:'helps whoever needs it', ambulance:'calls an ambulance', police:'calls the police', join:'they go and join the rally', leave:'they leave the rally', argue:'goes to a stand and argues',
};
/** where a conclusion or a plan can lead: [kinds of units (KINDS in data/shops.js), English, what somebody carries when he comes out]; without kinds: a rule of js/life/company.js (head) */
export const PLACES = {
  cafe:['cafe bakery sweet gelato', 'a café', 'coffee_cup coffee_cup bag'], kiosk:['kiosk juice', 'a kiosk', 'water_bottle juice_cup beer_bottle'], bar:['bar wine', 'a bar'], food:['rest italian pizza burger grill fish asian street falafel hummus shawarma deli', 'something to eat', 'pita bag'], shop:['clothes shoes sport jewels flowers electro bikes home books pets optic toys wineshop health bags music gallery cosmetics', 'the shop', 'shopping_bag shopping_bag bag'], market:['market greens butcher nuts', 'the supermarket', 'shopping_bag bag'], pharmacy:['pharm', 'the pharmacy', 'bag'], bank:['bank', 'the bank'],
  bench:['', 'a bench'], beach:['', 'the sea'], rally:['', 'the rally'], home:['', 'home'], work:['', 'work'], bus:['', 'the bus stop'], corner:['', 'the next corner'],
};
/** what people on foot have in mind by themselves: [place, who (ties or groups of ties, null = all), from hour to hour, weight]; PLANNED = share of the companies with a plan */
export const PLANNED = .5, PLANS = [
  ['cafe', ['friends','family','couple','date','met','neighbours'], [8, 20.5], 3], ['bar', ['friends','couple','date','work'], [18.5, 2], 3], ['food', ['friends','work','family','tourists'], [12, 15.5], 4], ['food', null, [18.5, 23.5], 2.5], ['bench', ['couple','carer','friends','family','neighbours'], [7, 24], 2.2],
  ['shop', ['friends','family','couple','tourists'], [10, 20], 2], ['market', ['flatmates','couple','family','neighbours'], [8, 22], 1], ['kiosk', null, [7, 1], .8], ['bus', ['work','study','neighbours','flatmates'], [7, 23], .9], ['pharmacy', ['carer','couple_old','parent'], [8, 20], .8],
];
/** how a story changes when it is told on: [Hebrew, what becomes of it, English, what becomes of it]; and what people add when nothing else has changed */
export const TWISTS = [
  ['אלפיים ושמונה מאות', 'שמונת אלפים', 'two thousand eight hundred', 'eight thousand'], ['מרפסת קטנה', 'מרפסת ענקית', 'a little balcony', 'a huge balcony'], ['בסוף החודש', 'כבר מחר', 'at the end of the month', 'tomorrow already'], ['תשע עשרה', 'תשעים', 'nineteen', 'ninety'],
  ['לשלושה אוטובוסים', 'לשלושים אוטובוסים', 'three buses', 'thirty buses'], ['אחד עשר שמות', 'מאה ועשרה שמות', 'eleven names', 'a hundred and ten names'], ['ביום חמישי', 'ביום ראשון', 'on Thursday', 'on Sunday'], ['מאפייה', 'רשת מאפיות', 'a bakery', 'a chain of bakeries'],
  ['לא לקח כלום', 'הוסיף עוד מאה שקל', 'took nothing', 'put in another hundred shekels'], ['לא לקחה כלום', 'הוסיפה עוד מאה שקל', 'took nothing', 'put in another hundred shekels'], ['לבן אדם, סתם ככה', 'לשלושה אנשים, סתם ככה', 'hit a person', 'hit three people'], ['בלי מוזיקה', 'שעתיים, בלי מוזיקה', 'without music', 'for two hours, without music'],
  ['היה דייט ראשון טוב', 'היו אירוסים', 'had a good first date', 'got engaged'], ['להביא גרביים', 'להביא חליפה', 'bring socks', 'bring a suit'], ['חודשיים', 'שנתיים', 'two months', 'two years'], ['שבועיים', 'חודשיים', 'two weeks', 'two months'], ['שלושה ימים', 'שלושה חודשים', 'three days', 'three months'],
  ['אלף שקל', 'עשרת אלפים שקל', 'a thousand shekels', 'ten thousand shekels'], ['אופניים', 'אופנוע', 'a bicycle', 'a motorbike'], ['דירה קטנה', 'דירת גג', 'a small flat', 'a roof flat'], ['קטנה', 'ענקית', 'small', 'huge'], ['קטן', 'ענק', 'small', 'huge'], ['לחיפה', 'לברלין', 'to Haifa', 'to Berlin'], ['חתול', 'שלושה חתולים', 'a cat', 'three cats'],
];
/** what the player did in front of others and what they make of it: 1 = they think well of him, 0 = not; {he|she} = the player, %N = whom, %W = the thing */
export const HEARD = {
  return:[1, '{מישהו|מישהי} ברחוב {החזיר|החזירה} ל%N %W, ו{לא לקח כלום|לא לקחה כלום}', 'somebody in the street gave %N %W back and took nothing'], help:[1, '{מישהו|מישהי} ברחוב {עצר|עצרה} ליד בן אדם שנפל, ו{עזר|עזרה} לו לקום', 'somebody stopped in the street beside a person who had fallen and helped him up'],
  dance:[1, '{מישהו|מישהי} {רקד|רקדה} באמצע הרחוב, בלי מוזיקה', 'somebody danced in the middle of the street, without music'], blow:[0, '{מישהו|מישהי} ברחוב {הרביץ|הרביצה} לבן אדם, סתם ככה', 'somebody in the street hit a person, just like that'],
  theft:[0, '{מישהו|מישהי} ברחוב {לקח|לקחה} משהו שלא {שלו|שלה} ו{ברח|ברחה}', 'somebody in the street took something that was not theirs and ran'], crash:[0, '{מישהו|מישהי} {נסע|נסעה} פה כאילו זה מרוץ, ו{נכנס|נכנסה} באוטו של מישהו', 'somebody drove here as if it were a race and ran into a car'],
};
/** what people do not forget: [how much and which way (-1..1), kind of line when they meet the player again] */
export const MEET = { return:[.9, 'ag_return'], help:[.8, 'ag_help'], gift:[.4, 'ag_good'], kiss:[.5, 'ag_good'], hug:[.4, 'ag_good'], dance:[.35, 'ag_good'], thanks:[.1, 'ag_good'], blow:[-.9, 'ag_blow'], theft:[-.8, 'ag_theft'], threat:[-.6, 'ag_bad'], shove:[-.5, 'ag_blow'], insult:[-.35, 'ag_bad'], bump:[-.1, 'ag_bad'], apology:[.45, 'ag_sorry'] };
/** what one leaves behind: [thing of data/life.js, how often, Hebrew and English with the article] */
/** after which happenings (KINDS in data/minds.js) two who walk together speak of what they have just seen: weight, chance, threads or a kind of remark. From weight 3 on their old subject is over, from 2 on it has to wait, below that it is a word between two sentences */
export const SAW = {}; for (const [k, w, c, s] of [
  ['death', 5, 1, 'th_saw_death'], ['shot weapon', 4, 1, 'th_saw_gun'], ['injury', 3, 1, 'th_saw_hurt'], ['faint fall', 2.6, .8, 'th_saw_fall'], ['crash', 2.4, .8, 'th_saw_crash'], ['blow threat', 2.2, .75, 'th_saw_fight th_saw_near'], ['arrest', 2.1, .7, 'th_saw_police'], ['kiss propose', 2, .3, 'th_saw_love'],
  ['theft snatch', 1.6, .6, 'l_see_theft'], ['weird', 1.2, .6, 'l_see_weird'], ['dance', 1.1, .5, 'l_see_dance'], ['music', 1, .35, 'l_see_music'], ['hug accept', 1, .4, 'l_see_hug'], ['shout insult argue', 1, .4, 'l_see_shout'], ['help gift return', 1.1, .4, 'l_see_help'], ['topple', 1, .3, 'l_see_kick'], ['spill', 1, .4, 'l_see_spill'], ['clean', .8, .3, 'l_see_tidy'],
]) for (const n of k.split(' ')) SAW[n] = { k:n, w, c, say:s.split(' ') };
/** who the two of a short talk (TALKS) are to each other: ties. A talk that has no `rel` and is not in here is for people who only meet, a company never plays it */
export const REL = {}; for (const [k, s] of [
  ['couple', 't2_sleep_order t2_please t2_a_hint t2_two_oh_seven t2_half_a_boat'], ['couple couple_old couple_cross', 't2_our_slot t2_voucher t2_zalman t2_full_stop t2_two_mums t2_guest_list'], ['couple_old', 't2_blue_dress t2_going_home_time'], ['couple siblings', 't2_uncle_sunset'], ['date', 't2_sorry_light t2_tortoise t2_not_from_haifa'],
  ['friends', 't2_lookout t2_ladder_bus t2_xray_truth t2_ribs t2_bye_mum t2_enforcement t2_slide_three t2_fish_photo t2_half_a_name t2_white_heart'], ['best', 't2_cinnamon'], ['siblings', 't2_behind_the_flour t2_dry_fish t2_on_his_head'], ['parent', 't2_hila_writes t2_door_frame t2_shoshana_knew t2_pink_brush'], ['neighbours', 't2_two_tyres t2_repeat_no'],
]) for (const id of s.split(' ')) REL[id] = k.split(' ');
export const LOSE = [['wallet', 4, 'את הארנק', 'the wallet'], ['phone', 3, 'את הטלפון', 'the phone'], ['keys', 3, 'את המפתחות', 'the keys'], ['umbrella', 1.5, 'את המטרייה', 'the umbrella'], ['book', 1, 'את הספר', 'the book']];
export const ADDED = [
  ['ככה לפחות סיפרו לי', 'That is what I was told, at least'], ['ובגרסה אחת הכול קרה בחיפה', 'And in one version it all happened in Haifa'], ['ומישהו מחא כפיים', 'And somebody clapped'], ['והכול התחיל מחניה', 'And it all began with a parking space'],
  ['אומרים שיש תמונות', 'They say there are pictures'], ['ויש שם גם כלב, לא הבנתי למה', 'And there is a dog in it, I did not understand why'], ['ומאז יש שם שקט', 'And it has been quiet there ever since'], ['וזה רק מה ששמעתי באוטובוס', 'And that is only what I heard on the bus'],
];
/** words of a condition (`if`, `cast`, `like`): numbers 0..1 to compare with > and <, and words that are true or not */
export const WORDS = { num:'brave kind hot curious greedy lawful proud funny shy anger fear joy sad guilt love hurry hunger tired lonely', tag:'man woman young adult old night rain walk sit student soldier renter owner broke single parent dog new knows lucky medic honest left right badnews goodnews funnynews' };
/** pairs of motions done by two: [the one, the other, distance, seconds] */
export const DUETS = { hug:['hug','hug',.48,2.8], hugs:['hug','hug',.48,2.8], long:['hug_long','hug_long',.45,4.4], kiss:['kiss','kiss_b',.40,2.4], five:['high_five','high_five',.78,1.2], shake:['handshake','handshake',.78,2.3], comfort:['comfort','cry_stand',.55,3.6], push:['shove','stagger_back',.8,1], give:['give','give',.8,1.6], show:['phone_text','listen',.6,3.2] };
