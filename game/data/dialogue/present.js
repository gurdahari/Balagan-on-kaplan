// Near enough, face to face, in time: what is said in passing, to somebody who has already gone, to whoever stands too close or listens. Used by js/life/present.js; nobody here says man or woman to the player
export const LINES = {
  // ---------------------------------------------------------------- in passing: under a second
  pr_hi: [
    ['pr_hi_1','אהלן.','Hey.',{ mood:.3 }], ['pr_hi_2','היי!','Hi!',{ mood:.4 }], ['pr_hi_3','שלום.','Hello.',{ mood:.2 }], ['pr_hi_4','מה קורה?','What is up?',{ mood:.35 }], ['pr_hi_5','אהלן אהלן.','Hey hey.',{ mood:.4 }],
  ],
  pr_hi_morning: [ ['pr_him_1','בוקר טוב!','Good morning!',{ mood:.4 }], ['pr_him_2','בוקר אור.','Morning.',{ mood:.3 }] ],
  pr_hi_evening: [ ['pr_hie_1','ערב טוב.','Good evening.',{ mood:.25 }], ['pr_hie_2','ערב טוב!','Evening!',{ mood:.4 }] ],
  pr_hi_back: [
    ['pr_hib_1','אהלן!','Hey!',{ mood:.4 }], ['pr_hib_2','היי.','Hi.',{ mood:.25 }], ['pr_hib_3','שלום שלום.','Hello, hello.',{ mood:.35 }], ['pr_hib_4','או, אהלן.','Oh, hey.',{ mood:.35 }], ['pr_hib_5','מה נשמע.','How is it going.',{ mood:.3 }], ['pr_hib_6','ברוך השם.','Thank God, fine.',{ mood:.2, who:['grandpa','grandma'] }], ['pr_hib_7','הלו הלו.','Hello there.',{ mood:.4 }], ['pr_hib_8','גם לך.','You too.',{ mood:.25 }],
  ],
  pr_hib_morning: [ ['pr_hibm_1','בוקר טוב!','Good morning!',{ mood:.4 }], ['pr_hibm_2','בוקר אור!','Morning!',{ mood:.45 }], ['pr_hibm_3','בוקר. בערך.','Morning. Sort of.',{ mood:.2 }] ],
  pr_hib_evening: [ ['pr_hibe_1','ערב טוב.','Good evening.',{ mood:.25 }], ['pr_hibe_2','ערב מצוין!','An excellent evening!',{ mood:.45 }], ['pr_hibe_3','לילה טוב כבר.','Good night, by now.',{ mood:.2, hour:'night' }] ],
  pr_busy: [
    ['pr_busy_1','לא עכשיו.','Not now.',{ mood:.4 }], ['pr_busy_2','{ממהר|ממהרת}!','In a hurry!',{ mood:.45 }], ['pr_busy_3','אחר כך.','Later.',{ mood:.35 }], ['pr_busy_4','סליחה, אין זמן.','Sorry, no time.',{ mood:.35 }], ['pr_busy_5','לא, תודה.','No, thank you.',{ mood:.3 }],
  ],
  // ---------------------------------------------------------------- too late: to a back
  pr_late: [
    ['pr_late_1','אה, סתם אמרת שלום?','Oh, that was just a hello?',{ mood:.5 }], ['pr_late_2','גם לך שלום! נעים מאוד!','Hello to you too! Pleased to meet you!',{ mood:.55 }], ['pr_late_3','נו, ולאן ממהרים?','Well, and where is the fire?',{ mood:.5 }], ['pr_late_4','היי! לא חיכית לתשובה!','Hey! You did not wait for the answer!',{ mood:.6 }], ['pr_late_5','שלום ולא להתראות, הבנתי!','Hello and goodbye, I get it!',{ mood:.55 }],
  ],
  pr_late_us: [
    ['pr_lus_1','ראית את זה? אומרים שלום ובורחים.','Did you see that? They say hello and run away.',{ mood:.4 }], ['pr_lus_2','מי זה היה? ... לא משנה.','Who was that? ... Never mind.',{ mood:.3 }], ['pr_lus_3','עכשיו זה יעסיק אותי כל היום.','Now that will keep me busy all day.',{ mood:.35 }], ['pr_lus_4','אנחנו מכירים? נראה לי שלא.','Do we know each other? I do not think so.',{ mood:.3 }],
  ],
  // ---------------------------------------------------------------- left standing in the middle of a sentence
  pr_left: [
    ['pr_left_1','היי! אני באמצע משפט!','Hey! I am in the middle of a sentence!',{ mood:.7 }], ['pr_left_2','יופי. לדבר אל הקיר.','Lovely. Talking to the wall.',{ mood:.55 }], ['pr_left_3','נו באמת! עוד לא סיימתי!','Oh come on! I had not finished!',{ mood:.65 }], ['pr_left_4','ככה? באמצע? בסדר גמור!','Just like that? In the middle? Perfectly fine!',{ mood:.65 }], ['pr_left_5','גם אמא שלי הולכת לי באמצע.','My mother walks off on me too.',{ mood:.4 }],
  ],
  pr_left_low: [
    ['pr_low_1','טוב. לא משנה.','Right. Never mind.',{ mood:.25 }], ['pr_low_2','אז דיברתי לעצמי.','So I was talking to myself.',{ mood:.3 }], ['pr_low_3','נו, שיהיה.','Well, whatever.',{ mood:.3 }], ['pr_low_4','היה לי סוף ממש טוב לסיפור הזה.','I had a really good ending for that story.',{ mood:.3 }],
  ],
  // ---------------------------------------------------------------- waiting for the next word
  pr_wait: [ ['pr_wait_1','כן?','Yes?',{ mood:.3 }], ['pr_wait_2','רצית לשאול משהו?','Did you want to ask something?',{ mood:.25 }], ['pr_wait_3','נו? אני {מקשיב|מקשיבה}.','Well? I am listening.',{ mood:.35 }], ['pr_wait_4','זהו? רק שלום?','That is all? Only hello?',{ mood:.35 }] ],
  pr_bye: [
    ['pr_bye_1','טוב, יום טוב.','Well, have a good day.',{ mood:.25, hour:'day' }], ['pr_bye_2','טוב, אני {ממשיך|ממשיכה}. ביי.','Right, I am off. Bye.',{ mood:.3 }], ['pr_bye_3','יאללה, היה נעים.','Okay, that was nice.',{ mood:.35 }], ['pr_bye_4','טוב, אם אין שאלות נוספות.','Well, if there are no further questions.',{ mood:.35 }], ['pr_bye_5','ערב טוב שיהיה.','Have a good evening.',{ mood:.25, hour:'night' }],
  ],
  pr_bye_back: [ ['pr_byb_1','ביי!','Bye!',{ mood:.4 }], ['pr_byb_2','יאללה, ביי.','Okay, bye.',{ mood:.35 }], ['pr_byb_3','להתראות!','See you!',{ mood:.4 }] ],
  // ---------------------------------------------------------------- too close
  pr_close: [ ['pr_close_1','אפשר קצת אוויר?','Can I have some air?',{ mood:.5 }], ['pr_close_2','סליחה, חצי מטר אחורה.','Excuse me, half a metre back.',{ mood:.5 }], ['pr_close_3','אני לא {רוקד|רוקדת}, תודה.','I am not dancing, thank you.',{ mood:.5 }], ['pr_close_4','היי, יש רחוב שלם פה.','Hey, there is a whole street here.',{ mood:.55 }] ],
  pr_close_hot: [ ['pr_hot_1','לזוז ממני! עכשיו!','Get off me! Now!',{ mood:.9 }], ['pr_hot_2','צעד אחד אחורה, אני לא {חוזר|חוזרת} על זה!','One step back, I am not saying it again!',{ mood:.85 }] ],
  // ---------------------------------------------------------------- somebody listens
  pr_listen_us: [ ['pr_lisu_1','לא להסתכל. מקשיבים לנו.','Do not look. Somebody is listening.',{ mood:.4 }], ['pr_lisu_2','רגע. יש לנו קהל.','Wait. We have an audience.',{ mood:.45 }], ['pr_lisu_3','ניכנס לזה אחר כך. לא פה.','We will get into that later. Not here.',{ mood:.35 }] ],
  pr_listen: [ ['pr_lis_1','סליחה, זאת שיחה פרטית.','Excuse me, this is a private conversation.',{ mood:.5 }], ['pr_lis_2','אפשר לעזור במשהו?','Can I help you with something?',{ mood:.45 }], ['pr_lis_3','הפרק הבא מחר, באותה שעה.','Next episode tomorrow, same time.',{ mood:.45 }], ['pr_lis_4','ומה דעתך? לא, באמת. שמעת הכול.','And what do you think? No, really. You heard it all.',{ mood:.5 }] ],
  // ---------------------------------------------------------------- somebody walks behind them
  pr_follow: [ ['pr_fol_1','סליחה, מישהו פה הולך אחריי?','Excuse me, is somebody here walking behind me?',{ mood:.5 }], ['pr_fol_2','אנחנו הולכים לאותו מקום, או שזה אחריי?','Are we going to the same place, or is this about me?',{ mood:.55 }], ['pr_fol_3','כבר שלושה רחובות. מה הסיפור?','Three streets already. What is the story?',{ mood:.6 }] ],
  pr_follow_hot: [ ['pr_folh_1','עוד צעד אחריי ואני {מתקשר|מתקשרת} למשטרה!','One more step behind me and I call the police!',{ mood:.85 }], ['pr_folh_2','עזרה! עוקבים אחריי!','Help! I am being followed!',{ mood:.95 }] ],
};
/** what a line gets for an answer */
export const REPLY = { pr_listen_us:'pr_listen' };
