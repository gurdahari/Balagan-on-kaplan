// What people who are together say between two subjects: bridges, little answers, "where were we", what they see on the way, goodbyes, a hand for whoever fell. Used by js/life/company.js and js/life/converse.js; format in docs/DIALOGUE.md
export const LINES = {
  // ---------------------------------------------------------------- from one subject to the next
  br_new: [
    ['br_new_1','רגע, לא סיפרתי לך משהו.','Wait, there is something I have not told you.',{ mood:.3 }],
    ['br_new_2','טוב, נושא אחר.','Right, different subject.',{ mood:.2 }],
    ['br_new_3','<תגיד|תגידי>, נזכרתי במשהו.','Hey, I just remembered something.',{ mood:.25 }],
    ['br_new_4','רגע רגע רגע, לפני שאני {שוכח|שוכחת}.','Wait wait wait, before I forget.',{ mood:.4 }],
    ['br_new_5','מה שרציתי להגיד לך כל היום.','What I have been wanting to tell you all day.',{ mood:.3 }],
    ['br_new_6','שנייה, זה מזכיר לי משהו.','Hold on, that reminds me of something.',{ mood:.25 }],
    ['br_new_7','<בוא|בואי> נדבר רגע על משהו אחר.','Let us talk about something else for a moment.',{ mood:.15 }],
    ['br_new_8','אוקיי, הנושא הזה סגור. הבא בתור.','Okay, that one is closed. Next in line.',{ mood:.35 }],
    ['br_new_9','<תקשיב|תקשיבי>, יש עוד משהו.','Listen, there is something else.',{ mood:.25 }],
    ['br_new_10','יאללה, די עם זה. משהו חדש.','Come on, enough of that. Something new.',{ mood:.35 }],
    ['br_new_11','אה! שכחתי את הדבר הכי חשוב.','Oh! I forgot the most important thing.',{ mood:.5 }],
    ['br_new_12','טוב. עכשיו תורי.','Good. Now it is my turn.',{ mood:.3 }],
    ['br_new_13','בין לבין, יש משהו שיושב לי על הלב.','In between all that, something has been sitting on my heart.',{ mood:.15 }],
    ['br_new_14','<עזוב|עזבי> את זה רגע. <שומע|שומעת>?','Leave that for a second. Are you listening?',{ mood:.35 }],
  ],
  br_by_the_way: [
    ['br_btw_1','אגב, על משהו אחר לגמרי.','By the way, something else entirely.',{ mood:.25 }],
    ['br_btw_2','לא קשור, אבל.','Not related, but.',{ mood:.25 }],
    ['br_btw_3','סתם עלה לי לראש.','It just popped into my head.',{ mood:.25 }],
    ['br_btw_4','דרך אגב, רציתי לשאול.','By the way, I meant to ask.',{ mood:.2 }],
    ['br_btw_5','<שמע|שמעי> משהו קטן.','Listen to this little thing.',{ mood:.3 }],
    ['br_btw_6','רגע, כן, עוד דבר.','Wait, yes, one more thing.',{ mood:.3 }],
    ['br_btw_7','יצא לי לחשוב על משהו אתמול.','I got to thinking about something yesterday.',{ mood:.15 }],
    ['br_btw_8','זה לא קשור לכלום, אבל נזכרתי.','It has nothing to do with anything, but I remembered.',{ mood:.3 }],
    ['br_btw_9','לפני שנגיע, משהו קצר.','Before we get there, something short.',{ mood:.25 }],
    ['br_btw_10','ובלי שום הקשר.','And with no connection whatsoever.',{ mood:.35 }],
  ],
  br_forget_him: [
    ['br_forget_1','די, לא נותנים לזה להרוס לנו את הדרך.','Enough, we are not letting that spoil the walk.',{ mood:.4 }],
    ['br_forget_2','<עזוב|עזבי>. לא שווה את האוויר.','Leave it. Not worth the breath.',{ mood:.35 }],
    ['br_forget_3','מעכשיו אסור להזכיר את השם הזה.','From now on that name is forbidden.',{ mood:.4 }],
    ['br_forget_4','יאללה, מוחקים. מה עוד?','Come on, deleted. What else?',{ mood:.4 }],
    ['br_forget_5','טוב, דיברנו על זה מספיק להיום.','Right, we have talked about that enough for one day.',{ mood:.2 }],
    ['br_forget_6','נשימה. ועוברים הלאה.','Deep breath. And on we go.',{ mood:.2 }],
  ],
  // ---------------------------------------------------------------- little answers
  mm_yes: [
    ['mm_yes_1','ברור.','Of course.'], ['mm_yes_2','בדיוק.','Exactly.'], ['mm_yes_3','נכון.','True.'], ['mm_yes_4','לגמרי.','Totally.'], ['mm_yes_5','כן, כן.','Yes, yes.'],
    ['mm_yes_6','אני {יודע|יודעת}.','I know.'], ['mm_yes_7','<צודק|צודקת>.','You are right.'], ['mm_yes_8','וואלה.','Really.'], ['mm_yes_9','אהה.','Uh-huh.'], ['mm_yes_10','הבנתי.','Got it.'],
    ['mm_yes_11','זהו. בדיוק זה.','That is it. Exactly that.'], ['mm_yes_12','מה זה נכון.','So true.'],
  ],
  mm_no_way: [
    ['mm_no_1','לא נכון!','No way!',{ mood:.6 }], ['mm_no_2','די!','Stop it!',{ mood:.6 }], ['mm_no_3','אין מצב.','Not a chance.',{ mood:.5 }], ['mm_no_4','מה?!','What?!',{ mood:.7 }], ['mm_no_5','<אתה רציני|את רצינית>?','Are you serious?',{ mood:.5 }],
    ['mm_no_6','נו באמת.','Oh come on.',{ mood:.4 }], ['mm_no_7','מה <אתה אומר|את אומרת>!','You do not say!',{ mood:.5 }], ['mm_no_8','לא {מאמין|מאמינה}.','I do not believe it.',{ mood:.5 }], ['mm_no_9','<תגיד|תגידי> לי שזה בצחוק.','Tell me you are joking.',{ mood:.55 }],
    ['mm_no_10','סתם. <נשבע|נשבעת>?','No. You swear?',{ mood:.5 }],
  ],
  mm_go_on: [
    ['mm_go_1','נו?','And?',{ mood:.35 }], ['mm_go_2','ואז?','And then?',{ mood:.35 }], ['mm_go_3','אני {מקשיב|מקשיבה}.','I am listening.',{ mood:.15 }], ['mm_go_4','<תמשיך|תמשיכי>.','Go on.',{ mood:.2 }], ['mm_go_5','עד כאן אני איתך.','I am with you so far.',{ mood:.25 }],
    ['mm_go_6','אממ.','Mm-hm.',{ mood:.1 }], ['mm_go_7','רגע, מההתחלה.','Wait, from the beginning.',{ mood:.4 }], ['mm_go_8','נו נו נו.','Go on, go on, go on.',{ mood:.5 }], ['mm_go_9','ומה עוד?','And what else?',{ mood:.3 }], ['mm_go_10','כן...','Yes...',{ mood:.1 }],
  ],
  mm_laugh: [
    ['mm_laugh_1','חחח, די!','Haha, stop!',{ mood:.55 }], ['mm_laugh_2','אני {מת|מתה}.','I am dying.',{ mood:.55 }], ['mm_laugh_3','לא, לא, לא, כואבת לי הבטן.','No, no, no, my stomach hurts.',{ mood:.6 }], ['mm_laugh_4','<אתה קורע|את קורעת>.','You crack me up.',{ mood:.5 }],
    ['mm_laugh_5','אוי, אני כבר בוכה.','Oh, I am already crying.',{ mood:.55 }], ['mm_laugh_6','זה גאוני.','That is genius.',{ mood:.5 }], ['mm_laugh_7','חחח, ידעתי!','Haha, I knew it!',{ mood:.55 }], ['mm_laugh_8','<תפסיק|תפסיקי>, מסתכלים עלינו.','Stop it, people are looking at us.',{ mood:.5 }],
  ],
  mm_sad: [
    ['mm_sad_1','אוי.','Oh.',{ mood:.1 }], ['mm_sad_2','וואי.','Oh no.',{ mood:.15 }], ['mm_sad_3','באסה.','That is rough.',{ mood:.15 }], ['mm_sad_4','זה לא קל.','That is not easy.',{ mood:.1 }], ['mm_sad_5','אני {מצטער|מצטערת}.','I am sorry.',{ mood:.1 }],
    ['mm_sad_6','אוף, נשמה.','Oh, dear.',{ mood:.1 }], ['mm_sad_7','אין מילים.','There are no words.',{ mood:.05 }], ['mm_sad_8','אני פה.','I am here.',{ mood:.1 }],
  ],
  // ---------------------------------------------------------------- interrupted is not ended
  back_to: [
    ['back_to_1','רגע. איפה עצרנו?','Wait. Where did we stop?',{ mood:.25 }], ['back_to_2','רגע, על מה דיברנו?','Wait, what were we talking about?',{ mood:.25 }], ['back_to_3','טוב. חזרה לעניין.','Right. Back to business.',{ mood:.25 }], ['back_to_4','אז בקיצור.','So, in short.',{ mood:.3 }],
    ['back_to_5','כן, אז ככה.','Yes, so.',{ mood:.25 }], ['back_to_6','נו, הייתי באמצע משפט.','Hey, I was in the middle of a sentence.',{ mood:.4 }], ['back_to_7','מה אמרתי? כן.','What was I saying? Yes.',{ mood:.25 }], ['back_to_8','ברח לי... אה, כן.','It slipped my mind... oh, yes.',{ mood:.2 }],
  ],
  back_go: [
    ['back_go_1','אז מה אמרת?','So what were you saying?',{ mood:.25 }], ['back_go_2','נו, <תמשיך|תמשיכי>. עצרת באמצע.','Come on, go on. You stopped in the middle.',{ mood:.3 }], ['back_go_3','רגע, לא סיימת לספר.','Wait, you had not finished telling me.',{ mood:.3 }], ['back_go_4','דיברת ופתאום הכול נעצר. נו?','You were talking and suddenly everything stopped. And?',{ mood:.3 }],
    ['back_go_5','לא ברחת לי. מה היה בסוף?','You are not getting away. How did it end?',{ mood:.35 }], ['back_go_6','כן. אני שוב איתך. <דבר|דברי>.','Yes. I am with you again. Speak.',{ mood:.2 }],
  ],
  // ---------------------------------------------------------------- on the way
  see_price: [
    ['see_price_1','רגע. ראית את המחיר בחלון?','Wait. Did you see the price in the window?',{ mood:.45 }], ['see_price_2','<תראה|תראי> את זה. יפה, נכון? עכשיו <תראה|תראי> את התווית.','Look at that. Pretty, right? Now look at the tag.',{ mood:.4 }], ['see_price_3','מבצע, הם כותבים. מבצע על מי?','Sale, it says. Whose sale?',{ mood:.4 }],
    ['see_price_4','אני רק {מסתכל|מסתכלת}. להסתכל עדיין חינם.','I am only looking. Looking is still free.',{ mood:.3 }], ['see_price_5','זה מה שאני {צריך|צריכה}. לא. אני לא {צריך|צריכה} את זה. נכון?','That is what I need. No. I do not need it. Right?',{ mood:.35 }],
    ['see_price_6','אותו דבר בדיוק, בחצי מחיר, שתי חנויות משם.','The very same thing, half the price, two shops down.',{ mood:.35 }],
  ],
  see_food: [
    ['see_food_1','<מריח|מריחה> את זה? אוי, אני {רעב|רעבה}.','Do you smell that? Oh, I am hungry.',{ mood:.4 }], ['see_food_2','פה אכלנו פעם. היה טעים. החשבון היה פחות.','We ate here once. It was tasty. The bill was less so.',{ mood:.3 }], ['see_food_3','<תראה|תראי> איזה תור. מה הם מחלקים שם?','Look at that queue. What are they giving away?',{ mood:.4 }],
    ['see_food_4','אל <תסתכל|תסתכלי> על העוגות. ממשיכים ללכת.','Do not look at the cakes. Keep walking.',{ mood:.4 }], ['see_food_5','כמה עולה פה קפה? לא. לא רוצה לדעת.','How much is a coffee here? No. I do not want to know.',{ mood:.35 }], ['see_food_6','שולחן פנוי! לא. מישהו כבר התיישב.','A free table! No. Somebody just sat down.',{ mood:.45 }],
  ],
  see_dog: [
    ['see_dog_1','אוי, <תראה|תראי> איזה כלב!','Oh, look at that dog!',{ mood:.55 }], ['see_dog_2','<חכה|חכי> שנייה, גם אני רוצה ללטף.','Wait a second, I want to pet him too.',{ mood:.5 }], ['see_dog_4','לכלב הזה יש תספורת יותר טובה משלי.','That dog has a better haircut than I do.',{ mood:.5 }],
    ['see_dog_5','הוא מסתכל עליי. הוא יודע שיש לי אוכל בתיק.','He is looking at me. He knows I have food in my bag.',{ mood:.45 }], ['see_dog_6','איזה מתוק! לא אני. הכלב.','How sweet! Not me. The dog.',{ mood:.5 }], ['see_dog_7','זהו, אני {מאמץ|מאמצת} כלב. השבוע.','That is it, I am adopting a dog. This week.',{ mood:.5 }],
  ],
  see_scooter: [
    ['see_scooter_1','היי! לאט!','Hey! Slow down!',{ mood:.8 }], ['see_scooter_2','ראית אותו? סנטימטר מהכתף שלי.','Did you see him? An inch from my shoulder.',{ mood:.7 }], ['see_scooter_3','יום אחד אני קונה פעמון. לא לאופניים. לי.','One day I am buying a bell. Not for a bike. For me.',{ mood:.5 }],
    ['see_scooter_4','זהירות, מאחורה. עוד אחד.','Careful, behind you. Another one.',{ mood:.6 }], ['see_scooter_5','בלי קסדה, בלי אור, עם שווארמה ביד.','No helmet, no light, a shawarma in his hand.',{ mood:.5 }],
  ],
  see_rally: [
    ['see_rally_1','<שומע|שומעת>? כבר מתחילים שם.','Do you hear that? They are starting over there.',{ mood:.4 }], ['see_rally_2','כמה אנשים. וואו.','So many people. Wow.',{ mood:.4 }], ['see_rally_3','נראה לי שחצי מהכיתה שלי פה.','I think half of my old class is here.',{ mood:.45 }],
    ['see_rally_4','איזה תוף. זה נכנס לי לבטן.','What a drum. I feel it in my stomach.',{ mood:.5 }], ['see_rally_5','להיצמד אליי, פה הולכים לאיבוד.','Stay close to me, people get lost here.',{ mood:.4 }], ['see_rally_6','<תראה|תראי> את השלט ההוא. מישהו השקיע.','Look at that sign. Somebody made an effort.',{ mood:.45 }],
  ],
  see_ex: [
    ['see_ex_1','אל <תסתכל|תסתכלי> עכשיו. משמאל. זה האקס שלי.','Do not look now. On the left. That is my ex.',{ mood:.6, sex:'f' }], ['see_ex_2','אל <תסתובב|תסתובבי>. האקסית שלי יושבת שם, עם מישהו גבוה.','Do not turn round. My ex is sitting over there, with somebody tall.',{ mood:.55, sex:'m' }],
    ['see_ex_3','לא, לא, לא. מכל הרחובות בעיר. <תעמוד|תעמדי> מלפניי.','No, no, no. Of all the streets in this city. Stand in front of me.',{ mood:.65 }], ['see_ex_4','<תצחק|תצחקי> עכשיו. חזק. כאילו אמרתי משהו מצחיק. האקס שלי פה.','Laugh now. Loud. As if I had said something funny. My ex-boyfriend is here.',{ mood:.6, sex:'f' }],
    ['see_ex_5','רגע, השרוך שלי. אין לי שרוך. זאת האקסית שלי, פשוט <תישאר|תישארי> <מתכופף|מתכופפת> איתי.','Wait, my shoelace. I have no shoelace. That is my ex, just stay down here with me.',{ mood:.6, sex:'m' }],
  ],
  see_ex_ask: [
    ['see_ex_ask_1','איפה? איפה? לא {מסתכל|מסתכלת}. איפה?','Where? Where? I am not looking. Where?',{ mood:.6 }], ['see_ex_ask_2','זה? עם החולצה הזאת?','That one? With that shirt?',{ mood:.55 }], ['see_ex_ask_3','רוצים שנעבור לצד השני?','Shall we cross to the other side?',{ mood:.45 }], ['see_ex_ask_4','<תנשום|תנשמי>. <אתה נראה|את נראית> מצוין.','Breathe. You look great.',{ mood:.4 }],
  ],
  see_ex_end: [
    ['see_ex_end_1','רגע. לא. סתם מישהו דומה. טוב, ממשיכים כאילו כלום.','Wait. No. Just somebody who looks alike. Right, carry on as if nothing happened.',{ mood:.4 }], ['see_ex_end_2','זהו, עבר. ראית? אפילו לא הסתכלתי.','That is it, gone. You saw? I did not even look.',{ mood:.4 }], ['see_ex_end_3','היד שלי רועדת. זה מגוחך. שלוש שנים.','My hand is shaking. That is ridiculous. Three years.',{ mood:.3 }], ['see_ex_end_4','<יודע|יודעת> מה? כלום. לא הרגשתי כלום. זה חדש.','You know what? Nothing. I felt nothing. That is new.',{ mood:.35 }],
  ],
  // ---------------------------------------------------------------- one pace for all
  wait_up: [
    ['wait_up_1','<חכה|חכי> לי!','Wait for me!',{ mood:.5 }], ['wait_up_2','היי, לאן <אתה רץ|את רצה>?','Hey, where are you running to?',{ mood:.45 }], ['wait_up_3','לאט! לי יש רגליים קצרות.','Slowly! I have short legs.',{ mood:.45 }], ['wait_up_4','אני פה מאחור, אם מישהו שואל.','I am back here, in case anybody asks.',{ mood:.4 }],
    ['wait_up_5','שנייה, השרוך.','One second, my shoelace.',{ mood:.3 }], ['wait_up_6','זה טיול או אימון?','Is this a stroll or a workout?',{ mood:.45 }],
  ],
  come_on: [
    ['come_on_1','<בוא|בואי>, נו!','Come on, will you!',{ mood:.45 }], ['come_on_2','<אתה בא|את באה>?','Are you coming?',{ mood:.3 }], ['come_on_3','מה מצאת שם?','What did you find there?',{ mood:.3 }], ['come_on_4','איפה נעלמת לי?','Where did you vanish to?',{ mood:.35 }], ['come_on_5','הכול בסדר? למה עצרת?','Everything all right? Why did you stop?',{ mood:.25 }],
  ],
  lost_you: [
    ['lost_you_1','איפה <אתה|את>? איבדתי אותך. אני ליד הרמזור.','Where are you? I lost you. I am by the traffic light.',{ mood:.5 }], ['lost_you_2','<אתה שלם|את שלמה>? יופי. <תישאר|תישארי> במקום, אני {בא|באה}.','Are you in one piece? Good. Stay where you are, I am coming.',{ mood:.5 }], ['lost_you_3','הנה <אתה|את>! לא עושים לי את זה יותר.','There you are! Never do that to me again.',{ mood:.55 }],
  ],
  // ---------------------------------------------------------------- goodbye: the reason, the plan, the last word
  bye_reason: [
    ['bye_reason_1','טוב, פה אני פונה. יש לי מחר בוקר מוקדם.','Well, this is where I turn. I have an early morning tomorrow.',{ mood:.2, hour:'night' }], ['bye_reason_2','אוי, השעה! אמרתי שאהיה בבית לפני עשר.','Oh, the time! I said I would be home before ten.',{ mood:.4, hour:'night' }], ['bye_reason_3','טוב, אני {חייב|חייבת} לזוז. מחכים לי.','Right, I have to go. They are waiting for me.',{ mood:.25 }],
    ['bye_reason_4','פה הדרכים שלנו נפרדות. יש לי תור לרופא בעוד עשר דקות.','This is where we part. I have a doctor\'s appointment in ten minutes.',{ mood:.2, hour:'day' }], ['bye_reason_5','אני {צריך|צריכה} עוד להספיק לסופר לפני שסוגרים.','I still have to make it to the supermarket before it closes.',{ mood:.3 }], ['bye_reason_6','יש לי פגישה ממש עכשיו. ממש לא רוצה ללכת.','I have a meeting right now. I really do not want to go.',{ mood:.3, hour:'day' }],
    ['bye_reason_7','האוטובוס שלי מגיע בעוד שלוש דקות. הפעם באמת.','My bus comes in three minutes. For real this time.',{ mood:.35 }], ['bye_reason_8','טוב, הכלב שלי כבר חוצה את הרגליים בבית.','Right, my dog is crossing his legs at home by now.',{ mood:.4 }], ['bye_reason_9','אני {נשבר|נשברת}, חייבים לישון. גם <אתה|את>.','I am done in, we must sleep. You too.',{ mood:.15, hour:'night' }],
  ],
  bye_plan: [
    ['bye_plan_1','אז מדברים מחר, כן?','So we talk tomorrow, yes?',{ mood:.3 }], ['bye_plan_2','<תשלח|תשלחי> הודעה כש<אתה מגיע|את מגיעה>.','Send a message when you get there.',{ mood:.2 }], ['bye_plan_3','יום חמישי אצלי. לא מתחמקים.','Thursday at my place. No excuses.',{ mood:.35 }], ['bye_plan_4','אז סגרנו, <אתה|את> על הקפה בפעם הבאה.','Then it is settled, the next coffee is on you.',{ mood:.4 }],
    ['bye_plan_5','<תעדכן|תעדכני> אותי מה היה בסוף!','And let me know how it ended!',{ mood:.4 }], ['bye_plan_7','לא מחכים שוב חודש. שבוע הבא.','Not another month. Next week.',{ mood:.35 }], ['bye_plan_8','<לך|לכי>, <לך|לכי>. נשלים את זה בטלפון.','Go, go. We will finish this on the phone.',{ mood:.3 }],
  ],
  bye_last: [
    ['bye_last_1','ביי, נשמה.','Bye, dear.',{ mood:.3 }], ['bye_last_2','<תשמור|תשמרי> על עצמך.','Take care of yourself.',{ mood:.2 }], ['bye_last_3','יאללה, ביי. ביי. ביי!','Okay, bye. Bye. Bye!',{ mood:.4 }], ['bye_last_4','לילה טוב, ותודה שהקשבת.','Good night, and thanks for listening.',{ mood:.2, hour:'night' }],
    ['bye_last_5','<סע|סעי> בזהירות.','Get home safe.',{ mood:.2 }], ['bye_last_6','היה כיף. באמת.','That was fun. Really.',{ mood:.35 }], ['bye_last_7','נשיקות בבית.','Kisses to everybody at home.',{ mood:.3 }], ['bye_last_8','נתראה. ואל <תדאג|תדאגי>, יהיה בסדר.','See you. And do not worry, it will be fine.',{ mood:.2 }],
  ],
  // ---------------------------------------------------------------- one of them is hurt
  co_hurt: [
    ['co_hurt_1','אני פה, אני פה. אל <תזוז|תזוזי>.','I am here, I am here. Do not move.',{ mood:.6 }], ['co_hurt_2','<תסתכל|תסתכלי> עליי. איפה כואב?','Look at me. Where does it hurt?',{ mood:.5 }], ['co_hurt_3','לא קמים עדיין. קודם נושמים. יחד איתי.','No getting up yet. First we breathe. Together with me.',{ mood:.4 }], ['co_hurt_4','<תגיד|תגידי> לי משהו! מה השם שלי?','Say something! What is my name?',{ mood:.75 }],
    ['co_hurt_5','לא קרה כלום, אני איתך. <תנשום|תנשמי>.','Nothing happened, I am with you. Breathe.',{ mood:.4 }],
  ],
  co_call: [
    ['co_call_1','שלום, צריך פה אמבולנס. כן, בהכרה. אני לא {יודע|יודעת}, נפילה חזקה!','Hello, we need an ambulance here. Yes, conscious. I do not know, a hard fall!',{ mood:.7 }], ['co_call_2','מישהו פה רופא? מישהו?','Is anybody here a doctor? Anybody?',{ mood:.75 }], ['co_call_3','הם שואלים אם יש דימום. תסתכלו, יש דימום?','They are asking whether there is bleeding. Look, is there any bleeding?',{ mood:.6 }], ['co_call_4','לתת מקום, אנשים, אוויר! תודה.','Give us room, people, air! Thank you.',{ mood:.7 }],
  ],
  co_ok: [
    ['co_ok_1','<אתה בטוח|את בטוחה> ש<אתה יכול|את יכולה> ללכת?','Are you sure you can walk?',{ mood:.3 }], ['co_ok_2','<תישען|תישעני> עליי. לא ממהרים לשום מקום.','Lean on me. We are in no hurry.',{ mood:.2 }], ['co_ok_3','<תראה|תראי> לי את היד. אוי. את זה שוטפים.','Show me your hand. Ouch. That needs washing.',{ mood:.3 }], ['co_ok_4','כמעט עצרת לי את הלב, <אתה יודע|את יודעת>?','You nearly stopped my heart, you know that?',{ mood:.45 }],
  ],
  co_fine: [
    ['co_fine_1','אני בסדר. בערך. לאט.','I am fine. More or less. Slowly.',{ mood:.2 }], ['co_fine_2','הברך. רק הברך. ממשיכים.','The knee. Only the knee. Let us go on.',{ mood:.25 }], ['co_fine_3','מה שכואב לי זה הכבוד.','What hurts is my pride.',{ mood:.35 }], ['co_fine_4','תודה שנשארת.','Thank you for staying.',{ mood:.15 }],
  ],
  // ---- a call, of which one hears one half
  call_open:[
    ['call_open_0', 'הלו? היי, זה אני. ... כן. יש לך דקה?', "Hello? Hi, it's me. ... Yes. Do you have a minute?"],
    ['call_open_1', 'אהלן. לא, הכול בסדר. ... למה תמיד חייב לקרות משהו?', "Hey. No, everything's fine. ... Why does something always have to have happened?"],
    ['call_open_2', 'הלו? ... הלו? ... עכשיו שומעים אותי?', "Hello? ... Hello? ... Can you hear me now?"],
    ['call_open_3', 'היי. אני ברחוב, אז אני {צועק|צועקת} קצת.', "Hi. I'm in the street, so I'm shouting a bit."] ],
  call_mid:[
    ['call_mid_0', 'כן. ... כן. ... לא, ברצינות.', "Yes. ... Yes. ... No, seriously."],
    ['call_mid_1', 'רגע, מה הוא אמר? ... ומה אמרת לו?', "Wait, what did he say? ... And what did you tell him?"],
    ['call_mid_2', 'לא, תקשיבו לי שנייה. ... שנייה. ... תודה.', "No, listen to me for a second. ... One second. ... Thank you."],
    ['call_mid_3', 'אז ככה: החלטנו. ... כן, הרגע. ברחוב.', "So: we decided. ... Yes, just now. In the street."],
    ['call_mid_4', 'אהה. ... אהה. ... את זה אני {רושם|רושמת}.', "Uh-huh. ... Uh-huh. ... I'm writing that down."],
    ['call_mid_5', 'בסדר, אבל לא היום. ... גם לא מחר. ... בסדר, מחר.', "Fine, but not today. ... Not tomorrow either. ... Fine, tomorrow."] ],
  call_end:[
    ['call_end_0', 'סגור. תודה. ביי. ביי ביי. ... ביי.', "Deal. Thanks. Bye. Bye bye. ... Bye."],
    ['call_end_1', 'אני {חייב|חייבת} לסיים, מסתכלים עליי. ביי.', "I have to go, people are looking at me. Bye."],
    ['call_end_2', 'טוב, נשיקות. ... גם לכלב.', "Okay, kisses. ... The dog too."],
    ['call_end_3', 'יאללה, נדבר בערב. ... כן, אני {אוכל|אוכלת} משהו.', "Okay, we'll talk tonight. ... Yes, I'm eating something."] ],
  call_help:[
    ['call_help_0', 'הלו, מד״א? צריך אמבולנס. ... כן, ברחוב. ... כן, אנחנו לידו.', "Hello, ambulance? We need one. ... Yes, in the street. ... Yes, we're with him."],
    ['call_help_1', 'שלום, יש פה פצוע. ... בהכרה. ... כמה זמן?', "Hello, someone's hurt here. ... Conscious. ... How long?"] ],
  call_police:[
    ['call_police_0', 'מאה? שלום. ... לא, אני לא {מוכן|מוכנה} להמתין על הקו.', "Police? Hello. ... No, I don't want to hold the line."],
    ['call_police_1', 'שלום, אני {צריך|צריכה} לדווח על משהו. ... כן, אני עדיין פה.', "Hello, I want to report something. ... Yes, I'm still here."] ],
  // ---- they ask somebody who walks by: the player
  ask_hero:[
    ['ask_hero_0', 'סליחה, אפשר חוות דעת מבחוץ? ... לא חשוב, רואים לפי הפנים.', "Excuse me, can we get an outside opinion? ... Never mind, it's written on your face."],
    ['ask_hero_1', 'שאלה קטנה ואנחנו משחררים: מי צודק, מי שמאחר בעשר דקות, או מי שסופר אותן?', "One small question and you're free: who's right, the one who's ten minutes late or the one who counts them?"],
    ['ask_hero_2', 'רגע, אולי דעה שלישית תעזור. ... אנחנו שניים, וכבר יש לנו שלוש.', "Wait, maybe a third opinion helps. ... There are two of us and we already have three."] ],
  // ---- stories that travel, whoever they are about, and the player who has heard something
  ru_open: [
    ['ru_open_1', 'שמעתי משהו ברחוב, ואני לא {יודע|יודעת} אם זה נכון.', 'I heard something in the street, and I do not know whether it is true.'],
    ['ru_open_2', 'עמדתי בתור לקפה ושמעתי הכול. לא התכוונתי. טוב, קצת.', 'I was standing in line for coffee and heard everything. I did not mean to. Well, a little.'],
    ['ru_open_3', '<תשמע|תשמעי> סיפור. לא על אף אחד שאנחנו מכירים.', 'Listen to this. It is nobody we know.'],
    ['ru_open_4', 'אל <תגיד|תגידי> שזה ממני.', 'You did not hear this from me.'],
    ['ru_open_5', 'בעיר הזאת אין סודות, יש רק שולחנות צפופים.', 'There are no secrets in this city, only tables close together.'],
    ['ru_open_6', 'זה סיפור של אנשים זרים, אבל אני לא {מפסיק|מפסיקה} לחשוב עליו.', 'It is a story about strangers, but I cannot stop thinking about it.'] ],
  ru_react: [
    ['ru_react_1', 'ומאיפה <אתה יודע|את יודעת> את זה?', 'And how do you know that?'],
    ['ru_react_2', 'רגע, לאט. מי זה בכלל?', 'Wait, slowly. Who is that anyway?'],
    ['ru_react_3', 'וואלה? לי סיפרו את זה אחרת.', 'Really? I was told it differently.'],
    ['ru_react_4', 'העיר הזאת היא סלון אחד גדול.', 'This city is one big living room.'],
    ['ru_react_5', 'ומה אמרו בבית?', 'And what did they say at home?'],
    ['ru_react_6', 'די. עכשיו אני {חייב|חייבת} לדעת איך זה נגמר.', 'No. Now I have to know how it ends.'],
    ['ru_react_7', 'יש לזה המשך? תמיד יש לזה המשך.', 'Is there more? There is always more.'] ],
  ru_end: [
    ['ru_end_1', 'ככה סיפרו לי. אני רק {מעביר|מעבירה} הלאה.', 'That is how I was told. I only pass it on.'],
    ['ru_end_2', 'אל <תספר|תספרי> לאף אחד. טוב, אולי לאחד.', 'Do not tell anybody. Well, maybe one.'],
    ['ru_end_3', 'מחר זה כבר יהיה סיפור אחר לגמרי.', 'By tomorrow it will be a different story altogether.'],
    ['ru_end_4', 'בסוף זה יחזור אליהם, <תראה|תראי>.', 'In the end it will come back to them, you will see.'],
    ['ru_end_5', 'ואם זה לא נכון, זה לפחות סיפור טוב.', 'And if it is not true, at least it is a good story.'],
    ['ru_end_6', 'כמעט שאלתי אותם איך זה נגמר. התאפקתי.', 'I nearly asked them how it ended. I held back.'] ],
  ru_back: [
    ['ru_back_1', 'סליחה, <אתה|את> לא מהסיפור?', 'Sorry, are you not the one from the story?'],
    ['ru_back_2', 'רגע, זה <עליך|עלייך> מספרים? סליחה, אני {חייב|חייבת} לשאול.', 'Wait, is it you they are talking about? Sorry, I have to ask.'],
    ['ru_back_3', 'סליחה שאני {עוצר|עוצרת} ככה ברחוב. שמעתי <עליך|עלייך> משהו.', 'Sorry to stop you like this in the street. I heard something about you.'],
    ['ru_back_4', 'לא נעים לי, אבל כל הרחוב כבר יודע, אז אולי כדאי שגם <אתה|את>.', 'I do not like to say it, but the whole street knows by now, so maybe you should too.'] ],
  ru_back_yes: [
    ['ru_back_yes_1', 'מי סיפר לך? ... כולם? ... איזו עיר.', 'Who told you? ... Everybody? ... What a city.'],
    ['ru_back_yes_2', 'זה לא היה ככה. אבל הגרסה הזאת יותר טובה.', 'That is not how it was. But this version is better.'],
    ['ru_back_yes_3', 'סיפרתי את זה לפני רבע שעה. רבע שעה!', 'I told that a quarter of an hour ago. A quarter of an hour!'],
    ['ru_back_yes_4', 'חצי מזה נכון. ... איזה חצי, אני לא {אומר|אומרת}.', 'Half of it is true. ... Which half, I am not saying.'],
    ['ru_back_yes_5', 'זה היה אמור להישאר בינינו. ... מסתבר שבינינו זה כל תל אביב.', 'That was meant to stay between us. ... Between us turns out to be all of Tel Aviv.'],
    ['ru_back_yes_6', 'מצוין. עכשיו גם אנשים זרים דואגים לי.', 'Excellent. Now strangers worry about me too.'] ],
  say_join_in: [
    ['say_join_in_1', 'סליחה, לא יכולתי לא לשמוע.', 'Sorry, I could not help hearing.'],
    ['say_join_in_2', 'סליחה שאני {מתערב|מתערבת}. גם לי קרה דבר כזה.', 'Sorry to butt in. Something like that happened to me too.'],
    ['say_join_in_3', 'רגע, ומה היה בסוף?', 'Wait, and how did it end?'],
    ['say_join_in_4', 'אני לא {מקשיב|מקשיבה}. ... אבל אני {מסכים|מסכימה}.', 'I am not listening. ... But I agree.'],
    ['say_join_in_5', 'קול שלישי מהרחוב: יהיה בסדר.', 'A third voice from the street: it will be all right.'] ],
  join_in_yes: [
    ['join_in_yes_1', 'חצי רחוב כבר בפנים. <בוא|בואי>, <תצטרף|תצטרפי>.', 'Half the street is in already. Come on, join us.'],
    ['join_in_yes_2', 'וכמה זמן <אתה הולך|את הולכת> לידינו? ... לא משנה. תודה.', 'And how long have you been walking beside us? ... Never mind. Thank you.'],
    ['join_in_yes_3', 'זאת שיחה פרטית. ... אבל נכון.', 'This is a private conversation. ... But true.'],
    ['join_in_yes_4', '<אתה לא מכיר|את לא מכירה> אותנו בכלל. ... וזה בדיוק היתרון.', 'You do not know us at all. ... And that is exactly the advantage.'],
    ['join_in_yes_5', 'סוף סוף מישהו שמקשיב לי.', 'At last somebody who listens to me.'],
    ['join_in_yes_6', 'יפה. אז אנחנו כבר שלושה, ועדיין אין החלטה.', 'Nice. So there are three of us now, and still no decision.'] ],
  say_talked: [
    ['say_talked_1', 'סליחה, רק <שתדע|שתדעי>: מדברים <עליך|עלייך> ברחוב.', 'Sorry, just so you know: the street is talking about you.'],
    ['say_talked_2', 'שמעתי את הסיפור שלך פעמיים היום. בפעם השנייה הוא כבר היה ארוך יותר.', 'I have heard your story twice today. The second time it was longer already.'],
    ['say_talked_3', 'הסיפור שלך מסתובב פה. חשבתי <שתרצה|שתרצי> לדעת.', 'Your story is going around here. I thought you would want to know.'] ],
  talked_yes: [
    ['talked_yes_1', 'מה מספרים? ... לא, אל <תגיד|תגידי>. ... מה מספרים?', 'What are they saying? ... No, do not tell me. ... What are they saying?'],
    ['talked_yes_2', 'שיספרו. העיקר שזה סיפור טוב.', 'Let them. As long as it is a good story.'],
    ['talked_yes_3', 'ידעתי. ליד הקיוסק עמד מישהו עם אוזניות, בלי מוזיקה.', 'I knew it. By the kiosk somebody stood with headphones on and no music.'],
    ['talked_yes_4', 'תודה שאמרת לי. ברצינות. רוב האנשים רק מעבירים הלאה.', 'Thank you for telling me. Seriously. Most people only pass it on.'],
    ['talked_yes_5', 'אוי לא. ... ומה אמרו על הסוף?', 'Oh no. ... And what did they say about the ending?'] ],
  // ---- something stays behind; and people who have heard of the player
  lost_now: [
    ['lost_now_1', 'רגע. רגע. משהו חסר לי.', 'Wait. Wait. Something is missing.'],
    ['lost_now_2', 'לא, לא, לא. זה היה בכיס. אני {בטוח|בטוחה} שזה היה בכיס.', 'No, no, no. It was in my pocket. I am sure it was in my pocket.'],
    ['lost_now_3', 'שנייה. אני {חושב|חושבת} ששכחתי משהו.', 'One second. I think I left something behind.'],
    ['lost_now_4', 'הכיס שלי קל מדי. ... למה הכיס שלי קל?', 'My pocket is too light. ... Why is my pocket light?'] ],
  lost_where: [
    ['lost_where_1', 'מתי ראית את זה בפעם האחרונה?', 'When was the last time you saw it?'],
    ['lost_where_2', 'בכיס השני בדקת?', 'Did you check the other pocket?'],
    ['lost_where_3', '<תנשום|תנשמי>. חוזרים לאן שהיינו.', 'Breathe. We go back to where we were.'],
    ['lost_where_4', 'שוב? ... טוב, חוזרים.', 'Again? ... All right, back we go.'] ],
  lost_found: [
    ['lost_found_1', 'הנה! בדיוק איפה שהשארתי. תל אביב, אני {אוהב|אוהבת} אותך.', 'There! Exactly where I left it. Tel Aviv, I love you.'],
    ['lost_found_2', 'יש! אף אחד לא לקח. אנשים לא רעים בכלל.', 'Got it! Nobody took it. People are not bad at all.'],
    ['lost_found_3', 'מצאתי. לא קרה כלום, ולא מספרים על זה לאמא.', 'Found it. Nothing happened, and nobody tells my mother.'] ],
  sc_try: [
    ['sc_try_1', 'סוללה, שישה אחוז. גם אצלי.', 'Battery at six per cent. Same as me.'],
    ['sc_try_2', 'הוא רוצה צילום של הרישיון. עוד פעם.', 'It wants a picture of my licence. Again.'],
    ['sc_try_3', 'נעול. מישהו באמצע נסיעה מאתמול בערב.', 'Locked. Somebody is in the middle of a ride since last night.'],
    ['sc_try_4', 'שלושים שקל עד הים? ברגל זה גם ספורט.', 'Thirty shekels to the sea? Walking is a sport too.'],
    ['sc_try_5', 'האפליקציה מתעדכנת. אצלי זה סימן ללכת.', 'The app is updating. I take that as a sign to walk.'] ],
  lost_none: [
    ['lost_none_1', 'זה היה פה. בדיוק פה.', 'It was here. Right here.'],
    ['lost_none_2', 'אין. מישהו לקח את זה.', 'It is gone. Somebody took it.'],
    ['lost_none_3', 'אני {זוכר|זוכרת} את המקום הזה. לפני רגע זה עוד היה פה.', 'I remember this spot. A moment ago it was still here.'] ],
  lost_ask: [
    ['lost_ask_1', 'סליחה, ראית פה משהו על הרצפה?', 'Sorry, did you see something on the ground here?'],
    ['lost_ask_2', 'היי, אולי <אתה מצאת|את מצאת> פה משהו עכשיו?', 'Hey, did you perhaps find something here just now?'] ],
  lost_mine: [
    ['lost_mine_1', 'סליחה, מה ש<אתה מחזיק|את מחזיקה> ביד. ... זה שלי.', 'Sorry, what you have in your hand. ... That is mine.'],
    ['lost_mine_2', 'רגע, <אתה מצאת|את מצאת> את זה? זה שלי! ... אפשר?', 'Wait, did you find that? It is mine! ... May I?'] ],
  lost_thanks: [
    ['lost_thanks_1', 'עכשיו <אתה חייב|את חייבת> פה קפה למישהו.', 'Now you owe somebody here a coffee.'],
    ['lost_thanks_2', '<אתה רואה|את רואה>? יש אנשים.', 'You see? There are good people.'],
    ['lost_thanks_3', 'את זה אני {מספר|מספרת} לכולם.', 'I am telling everybody about this.'] ],
  call_lost: [
    ['call_lost_1', 'הלו? אני רוצה לבטל כרטיס. ... כן, שוב.', 'Hello? I want to cancel a card. ... Yes, again.'],
    ['call_lost_2', 'שלום, איבדתי משהו ברחוב. ... מה זה היה? הכול.', 'Hello, I lost something in the street. ... What was it? Everything.'] ],
  ru_hero_good: [
    ['ru_hero_good_1', 'רגע, זה <אתה|את> מהסיפור! שמעתי <עליך|עלייך> דברים טובים.', 'Wait, you are the one from the story! I heard good things about you.'],
    ['ru_hero_good_2', 'היי, דיברו <עליך|עלייך> עכשיו. לטובה, אל <תדאג|תדאגי>.', 'Hey, people were just talking about you. Kindly, do not worry.'],
    ['ru_hero_good_3', 'את זה <אתה עשית|את עשית>, נכון? כל הכבוד.', 'That was you, right? Well done.'] ],
  ru_hero_bad: [
    ['ru_hero_bad_1', 'זה <אתה|את>. ... שמעתי מה קרה שם.', 'It is you. ... I heard what happened there.'],
    ['ru_hero_bad_2', 'אני {יודע|יודעת} מי <אתה|את>. כל הרחוב כבר יודע.', 'I know who you are. The whole street knows by now.'],
    ['ru_hero_bad_3', 'סיפרו לי <עליך|עלייך>. לא סיפור יפה.', 'I was told about you. Not a nice story.'] ],
  // ---- somebody meets the player again
  ag_return: [
    ['ag_return_1', 'היי, זה <אתה|את>! החזרת לי אז את מה שאיבדתי. סיפרתי עליך לאמא שלי.', 'Hey, it is you! You gave me back what I had lost. I told my mother about you.'],
    ['ag_return_2', 'אני {זוכר|זוכרת} אותך מצוין. בזכותך לא ביטלתי שום כרטיס.', 'I remember you very well. Thanks to you I did not have to cancel a single card.'] ],
  ag_help: [
    ['ag_help_1', 'זה <אתה|את> שעזרת לי לקום! הברך בסדר, תודה ששאלת. ... לא שאלת, אבל תודה.', 'It is you who helped me up! The knee is fine, thank you for asking. ... You did not ask, but thank you.'],
    ['ag_help_2', 'היי! נפלתי, עזרת לי, ומאז אני {מסתכל|מסתכלת} לאן אני {הולך|הולכת}.', 'Hey! I fell, you helped me, and since then I look where I am going.'] ],
  ag_good: [
    ['ag_good_1', 'אנחנו מכירים! היה לי יום טוב בזכותך.', 'We know each other! I had a good day because of you.'],
    ['ag_good_2', 'שוב <אתה|את>! תל אביב קטנה.', 'You again! Tel Aviv is small.'],
    ['ag_good_3', 'היי! ידעתי שניפגש שוב. ... טוב, לא ידעתי. קיוויתי.', 'Hey! I knew we would meet again. ... All right, I did not know. I hoped.'] ],
  ag_blow: [
    ['ag_blow_1', 'לא. לא, לא, לא. <אתה|את>. לא להתקרב.', 'No. No, no, no. You. Do not come closer.'],
    ['ag_blow_2', 'הנה מי שהרביץ לי. ... כן, אני {זוכר|זוכרת}. גם הלסת זוכרת.', 'Here is the one who hit me. ... Yes, I remember. My jaw remembers too.'] ],
  ag_theft: [
    ['ag_theft_1', 'היי! משהו שלי עוד אצלך.', 'Hey! You still have something of mine.'],
    ['ag_theft_2', 'אני {יודע|יודעת} מי <אתה|את>. הכיסים שלי סגורים היום.', 'I know who you are. My pockets are closed today.'] ],
  ag_bad: [
    ['ag_bad_1', 'אה. <אתה|את>. ... חיכיתי לרגע הזה, ועכשיו אין לי מה להגיד.', 'Ah. You. ... I have been waiting for this moment, and now I have nothing to say.'],
    ['ag_bad_2', 'אנחנו כבר נפגשנו. לא היה נעים.', 'We have met before. It was not pleasant.'] ],
  ag_sorry: [
    ['ag_sorry_1', 'בסדר, אז התנצלת. ... אני עדיין {מסתכל|מסתכלת} עליך, כן?', 'All right, so you said sorry. ... I am still keeping an eye on you, yes?'],
    ['ag_sorry_2', 'סלחתי. לא שכחתי, אבל סלחתי.', 'I have forgiven you. Not forgotten, but forgiven.'] ]
};
/** what a line gets for an answer */
export const REPLY = { see_ex:'see_ex_ask', wait_up:'come_on'
};
