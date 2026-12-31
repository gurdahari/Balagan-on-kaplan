// The beach: those who play, dance, surf, train and lie in the sun between the Hilton and Charles Clore (js/life/shore.js). Format: docs/DIALOGUE.md.
export const LINES = {
  // the ball that must not fall
  sea_keep:[
    ['sea_ke1', 'שלי, שלי, שלי!', "Mine, mine, mine!", { shout:true, tags:['sport'] }],
    ['sea_ke2', 'גבוה יותר, אני לא דולפין!', "Higher, I am not a dolphin!", { shout:true, tags:['sport'] }],
    ['sea_ke3', 'רגוע... רגוע... יופי, עכשיו לא לחשוב.', "Easy... easy... good, now do not think.", { tags:['sport'] }],
    ['sea_ke4', 'מי שמפיל קונה לכולם אבטיח.', "Whoever drops it buys everyone watermelon.", { tags:['sport','food'] }],
    ['sea_ke5', 'עם החזה! יש לך חזה, תשתמש בו!', "With the chest! You own one, use it!", { shout:true, to:'m', tags:['sport'] }],
  ],
  sea_drop:[
    ['sea_dr1', 'מי נגע אחרון? לא אני. אני הייתי רגש.', "Who touched it last? Not me. I was pure emotion.", { tags:['sport'] }],
    ['sea_dr2', 'זו הרוח. בחיים לא היה פה כזאת רוח.', "It was the wind. There has never been such a wind.", { tags:['sport'] }],
    ['sea_dr3', 'השמש נכנסה לי לעין. שתי העיניים.', "The sun got in my eye. Both eyes.", { tags:['sport'] }],
    ['sea_dr4', 'נו באמת! היינו בדרך להיסטוריה!', "Oh come on! We were making history!", { mood:.6, tags:['sport'] }],
    ['sea_dr5', 'לא נורא, מתחילים מאפס, כמו כל יום ראשון.', "Never mind, back to zero, like every Sunday.", { tags:['sport'] }],
  ],
  sea_volley:[
    ['sea_vo1', 'בפנים! היה על הקו!', "In! It was on the line!", { shout:true, tags:['sport'] }],
    ['sea_vo2', 'בחוץ! ראיתי את החול מתנצל.', "Out! I saw the sand apologise.", { shout:true, tags:['sport'] }],
    ['sea_vo3', 'יש! תרשום!', "Yes! Write that down!", { shout:true, tags:['sport'] }],
    ['sea_vo4', 'מי הבא אחרינו? יש פה תור, זה לא קופת חולים.', "Who is next after us? There is a queue here, this is no clinic.", { tags:['sport'] }],
    ['sea_vo5', 'סליחה, סליחה, הפעם אני עם רגליים.', "Sorry, sorry, this time I am bringing my legs.", { tags:['sport'] }],
    ['sea_vo6', 'הרמה מושלמת, חבל על מה שעשיתי איתה.', "A perfect set, a pity what I did with it.", { tags:['sport'] }],
  ],
  sea_matkot:[
    ['sea_ma1', 'חזק יותר! השכנים עוד ישנים!', "Harder! The neighbours are still asleep!", { shout:true, tags:['sport'] }],
    ['sea_ma2', 'במטקות אין מנצחים. אבל אני מוביל.', "Nobody wins at matkot. But I am ahead.", { sex:'m', tags:['sport'] }],
    ['sea_ma3', 'שלושים שנה אני פה, אותה מטקה, אותו מרפק.', "Thirty years I have been here, same paddle, same elbow.", { age:'old', tags:['sport'] }],
    ['sea_ma4', 'זה לא רעש, זה הדופק של העיר.', "That is no noise, that is the pulse of the city.", { tags:['sport','city'] }],
    ['sea_ma5', 'הכדור חתך! ראית איך הוא חתך?', "The ball cut! Did you see how it cut?", { tags:['sport'] }],
  ],
  sea_dance:[
    ['sea_da1', 'ימינה, ימינה, והברך עוד איתנו!', "To the right, to the right, and the knee is still with us!", { shout:true, tags:['party'] }],
    ['sea_da2', 'מי שלא מכיר את הצעדים, עושה אותם בביטחון.', "If you do not know the steps, do them with confidence.", { tags:['party'] }],
    ['sea_da3', 'עוד ריקוד אחד והולכים. אמרתי את זה לפני שעתיים.', "One more dance and we go. I said that two hours ago.", { tags:['party'] }],
    ['sea_da4', 'ידיים! לא טלפונים, ידיים!', "Hands! Not phones, hands!", { shout:true, tags:['party','phone'] }],
    ['sea_da5', 'הבריאות באה מהרגליים, הרופא שלי רוקד בשורה השנייה.', "Health comes from the legs, my doctor dances in the second row.", { age:'old', tags:['party','health'] }],
  ],
  sea_gym:[
    ['sea_gy1', 'עוד אחת. זו השמינית פעם שאני אומר עוד אחת.', "One more. That is the eighth time I say one more.", { sex:'m', tags:['sport'] }],
    ['sea_gy2', 'מנוי חודשי: אפס. נוף: ים. מאמן: יונה.', "Monthly fee: zero. View: the sea. Trainer: a pigeon.", { tags:['sport','money'] }],
    ['sea_gy3', 'אני לא נח, אני מתכונן נפשית.', "I am not resting, I am preparing mentally.", { tags:['sport'] }],
    ['sea_gy4', 'מי לקח את החבל? פה תמיד מישהו לוקח את החבל.', "Who took the rope? Somebody always takes the rope here.", { tags:['sport'] }],
  ],
  sea_surf:[
    ['sea_su1', 'אתמול היו גלים. תמיד אתמול היו גלים.', "There were waves yesterday. There were always waves yesterday.", { tags:['weather','sport'] }],
    ['sea_su2', 'שלי! הייתי פה לפני הגל!', "Mine! I was here before the wave!", { shout:true, tags:['sport'] }],
    ['sea_su3', 'עוד גל אחד ואני בעבודה.', "One more wave and I am at work.", { tags:['work','sport'] }],
  ],
  // the Gordon pool: ground water of 24 degrees all year, changed every day (page of the municipality)
  sea_pool:[
    ['sea_po1', 'עשרים וארבע מעלות כל השנה. המים יותר יציבים ממני.', "Twenty-four degrees all year round. The water is steadier than I am.", { tags:['sport','weather'] }],
    ['sea_po2', 'זה המסלול המהיר. ככה לפחות כתוב.', "This is the fast lane. At least that is what the sign says.", { tags:['sport'] }],
    ['sea_po3', 'ארבעים בריכות. טוב, ארבע. אבל עם המון אופי.', "Forty lengths. All right, four. But with a lot of character.", { tags:['sport'] }],
    ['sea_po4', 'המים פה מלוחים כמו השכירות.', "The water here is as salty as the rent.", { tags:['rent','money'] }],
    ['sea_po5', 'הרופא אמר לשחות. על לצאת מהמים בדצמבר הוא לא אמר כלום.', "The doctor said to swim. He said nothing about getting out of the water in December.", { tags:['weather','sport'] }],
    ['sea_po6', 'ים? בים יש גלים, מדוזות ומטקות. פה יש קווים.', "The sea? The sea has waves, jellyfish and matkot. Here we have lines.", { tags:['sport','city'] }],
  ],
  sea_pool_day:[
    ['sea_pd1', 'ביום חול שישים ותשע שקל, בשבת שבעים ותשע. המים כלולים.', "Sixty-nine shekels on a weekday, seventy-nine on Shabbat. Water included.", { tags:['money'] }],
  ],
  sea_pool_sat:[
    ['sea_ps1', 'היום שבת, אז שבעים ותשע שקל. בשש סוגרים.', "It is Shabbat, so seventy-nine shekels. We close at six.", { tags:['money'] }],
  ],
  sea_sun:[
    ['sea_so1', 'שני מטר מהמגבת, תודה. שלושה אם מנערים.', "Two metres from the towel, thank you. Three if you are shaking sand.", { tags:['weather'] }],
    ['sea_so2', 'דצמבר, חולצה קצרה. שלא יספרו לאירופה.', "December, short sleeves. Do not tell Europe.", { tags:['weather'] }],
    ['sea_so3', 'באתי לרבע שעה. לפני שלוש שעות.', "I came for a quarter of an hour. Three hours ago.", { tags:['weather'] }],
    ['sea_so4', 'הטלפון על שקט, גם אני.', "The phone is on silent, and so am I.", { tags:['phone'] }],
  ],
  sea_dusk:[
    ['sea_du1', 'הנה הוא יורד... מהר מדי, תגידו לו לאט.', "There it goes... too fast, tell it to slow down.", { tags:['weather'] }],
    ['sea_du2', 'כל ערב אותו סרט, ובכל זאת אין מקום.', "The same film every evening, and still no free seat.", { tags:['weather','city'] }],
    ['sea_du3', 'לא לצלם. טוב, רק אחת. טוב, בווידאו.', "No photos. All right, just one. All right, on video.", { tags:['phone','weather'] }],
    ['sea_du4', 'השקיעה היחידה בעיר בלי עמלת תיווך.', "The only sunset in town without a broker's fee.", { tags:['money','rent'] }],
  ],
  // somebody walks through a game or bumps into it
  sea_bump:[
    ['sea_bu1', 'היי! באמצע המשחק?!', "Hey! In the middle of the game?!", { mood:.7, shout:true, tags:['sport'] }],
    ['sea_bu2', 'מסביב, מסביב! יש פה ארבעה קילומטר חוף!', "Around, around! There are four kilometres of beach here!", { mood:.6, shout:true, tags:['sport','city'] }],
    ['sea_bu3', 'או שמצטרפים או שזזים, רק לא עומדים באמצע.', "Either join in or move, just do not stand in the middle.", { mood:.5, tags:['sport'] }],
  ],
  sea_ball_kicked:[
    ['sea_bk1', 'תודה! הכיוון היה יותר שאלה מתשובה.', "Thanks! The direction was more of a question than an answer.", { tags:['sport'] }],
    ['sea_bk2', 'הכדור! מי ראה את הכדור?', "The ball! Who saw the ball?", { shout:true, tags:['sport'] }],
  ],
  sea_join:[
    ['sea_jo1', 'יש מקום לעוד אחד. רק לא להיבהל מהכדור.', "Room for one more. Just do not be afraid of the ball.", { tags:['sport'] }],
    ['sea_jo2', 'יאללה, נכנסים! פה מתקבלים בלי קורות חיים.', "Come on in! No resume needed here.", { tags:['sport','work'] }],
  ],
  sea_mat_join:[
    ['sea_mj1', 'קח את המטקה שלי, אני צריך אוויר. וכתף חדשה.', "Take my paddle, I need air. And a new shoulder.", { sex:'m', tags:['sport'] }],
    ['sea_mj2', 'הנה מטקה. חוק אחד: לא להפיל. אין חוק שני.', "Here is a paddle. One rule: do not drop it. There is no second rule.", { tags:['sport'] }],
  ],
  sea_left:[
    ['sea_lf1', 'כבר הולכים? בדיוק התחלנו להשתפר.', "Leaving already? We were just getting better.", { tags:['sport'] }],
    ['sea_lf2', 'תודה על המשחק! אותו חול, אותה שעה.', "Thanks for the game! Same sand, same time.", { tags:['sport'] }],
  ],
  sea_good:[
    ['sea_go1', 'איפה למדת את זה? סתם, לא רוצה לדעת.', "Where did you learn that? No, I do not want to know.", { tags:['sport'] }],
    ['sea_go2', 'וואו! מישהו ראה את זה חוץ ממני?', "Wow! Did anybody see that apart from me?", { tags:['sport'] }],
  ],
  // the lifeguard through his megaphone
  sea_guard:[
    ['sea_gu1', 'הבחור עם המזרן, לקפריסין זה לכיוון השני!', "You there on the air bed, Cyprus is the other way!", { shout:true, who:['neutral'], tags:['sport'] }],
    ['sea_gu2', 'לצאת מהמים מצד ימין של הדגל! ימין! הימין השני!', "Out of the water, right of the flag! Right! Your other right!", { shout:true, tags:['sport'] }],
    ['sea_gu3', 'גברת, המטקות יפות מאוד, אבל לא בשטח הרחצה!', "Madam, lovely matkot, but not in the swimming area!", { shout:true, tags:['sport'] }],
    ['sea_gu4', 'מי ששכח תיק ליד התורן, התיק מתגעגע!', "Whoever left a bag by the flagpole, the bag misses you!", { shout:true, tags:['sport'] }],
    ['sea_gu5', 'לא להתרחק! אני רואה הכול, גם אותך עם הכובע!', "Do not swim out! I see everything, you with the hat as well!", { shout:true, tags:['sport'] }],
  ],
  sea_fish:[
    ['sea_fi1', 'לא תפסתי כלום, תודה ששאלת.', "I caught nothing, thanks for asking.", { tags:['food'] }],
    ['sea_fi2', 'ששש... הדגים שומעים חדשות כל היום, תן להם שקט.', "Shh... the fish hear news all day, give them some quiet.", { tags:['food'] }],
  ],
};
