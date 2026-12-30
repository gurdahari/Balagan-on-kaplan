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
};
/** what a line gets for an answer */
export const REPLY = { see_ex:'see_ex_ask', wait_up:'come_on'
};
