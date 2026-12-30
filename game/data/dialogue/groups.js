// What people say at the small gatherings of data/groups.js. s_ + name = small talk of a group, _what = the answer to "what is this about?", _mega = through the megaphone, _re = answers to what the player asks a figure for.
// Both sides get the same number of lines and the same warmth. {a|b} = spoken by a man | a woman. Format: docs/DIALOGUE.md.
export const LINES = {
  s_any:[
    ['s_any_1', 'אנחנו מעט, אבל אנחנו איכות. זה מה שאומרים כשמעט.', "We're few, but we're quality. That's what one says when there are few.", { mood:.2 }],
    ['s_any_2', 'ביקשו להביא שלט. הבאתי שלט. שכחתי מה כתבתי עליו.', "They asked for a sign. I brought a sign. I've forgotten what I wrote on it.", { mood:.1 }],
    ['s_any_3', 'עוד רבע שעה והולכים לאכול. זה סעיף קבוע.', "Another quarter of an hour and we go and eat. That's a fixed item.", { mood:.2 }],
    ['s_any_4', 'מישהו צילם אותנו מהאוטובוס! זהו, אנחנו מהלך.', "Somebody filmed us from the bus! That's it, we're a movement.", { mood:.5 }],
    ['s_any_5', 'תעמדו קצת יותר צפוף, בתמונה זה נראה כמו תור לרופא.', 'Stand a bit closer together, in the picture it looks like a queue at the doctor.', { mood:.2 }],
    ['s_any_6', 'מי שצפר, תודה. מי שצפר וקילל, גם תודה. העיקר ההשתתפות.', "Whoever honked, thank you. Whoever honked and swore, thank you too. It's the taking part.", { mood:.3 }],
    ['s_any_7', 'יש לנו אישור עד עשר. המשטרה ביקשה שגם תהיה לנו דעה, אז יש.', 'We have a permit until ten. The police asked us to have an opinion as well, so we do.', { mood:.2 }],
    ['s_any_8', 'אמא שלי שאלה אם יש שם מישהו נחמד. בהפגנה, אמא!', 'My mother asked whether there is anybody nice there. At a demonstration, mum!', { mood:.3, age:'young' }],
  ],
  s_come:[
    ['s_come_1', 'חניתם? איפה? באמת? וזה מותר?', "You've parked? Where? Really? And that's allowed?", { mood:.2 }],
    ['s_come_2', 'סליחה על האיחור, חיפשתי את הדבק.', 'Sorry I am late, I was looking for the glue.', { mood:.1 }],
    ['s_come_3', 'יאללה, מי מחזיק את הצד השני של השלט?', 'Come on, who holds the other side of the sign?', { mood:.3 }],
    ['s_come_4', 'תגידו לי שמישהו הביא מים.', 'Tell me somebody brought water.', { mood:.1 }],
  ],
  s_off:[ // whoever leads, through the megaphone, when they set off for a march
    ['s_off_1', 'יוצאים! ... לאט, ביחד, ומי שעייף הולך בצד של הצל.', 'Off we go! ... Slowly, together, and whoever is tired walks on the shady side.', { shout:true, mood:.6 }],
    ['s_off_2', 'הולכים עד הסוף! ... מי שצריך שירותים, זה היה הרגע.', "We're walking all the way! ... Whoever needs the loo, that was the moment.", { shout:true, mood:.5 }],
    ['s_off_3', 'שלט למעלה, ראש למעלה, ואת הטלפון ... גם למעלה, מצלמים אותנו.', "Sign up, head up, and the phone ... up as well, we're being filmed.", { shout:true, mood:.6 }],
    ['s_off_4', 'ארבעה בשורה! ... אמרתי ארבעה, לא ארבע שיחות!', 'Four in a row! ... I said four, not four conversations!', { shout:true, mood:.4 }],
    ['s_off_5', 'זזים! ... מי שמאחור, להגיד לנו אם עוד יש מאחור.', "We're moving! ... Those at the back, tell us whether there still is a back.", { shout:true, mood:.5 }],
    ['s_off_6', 'קדימה! ... בקצב של מי שהכי לאט, זאת כל התורה.', "Forward! ... At the pace of whoever is slowest, that's the whole secret.", { shout:true, mood:.6 }],
  ],
  s_wet:[ // it rains on a gathering, a march or the rally
    ['s_wet_1', 'השלט שלי היה מצחיק לפני שהתחיל לטפטף. עכשיו הוא אבסטרקטי.', "My sign was funny before the drizzle. Now it's abstract.", { mood:.3 }],
    ['s_wet_2', 'שתי טיפות, ואין חניה בכל העיר. ... מאיפה כולם באים?', "Two drops, and there's no parking in the whole city. ... Where do they all come from?", { mood:.2 }],
    ['s_wet_3', 'מישהו הביא מטרייה! ... לא לנשום, נכנסים פה שישה.', "Somebody brought an umbrella! ... Don't breathe, six of us fit under here.", { mood:.6 }],
    ['s_wet_4', 'הסניקרס שלי היו לבנות. ... את זה אני {נותן|נותנת} למדינה.', "My sneakers were white. ... That's what I'm giving the country.", { mood:.3 }],
    ['s_wet_5', 'אמא מתקשרת. ... כן, אמא, יש לי מעיל. ... לא, אמא, הוא בבית.', "It's Mum. ... Yes, Mum, I have a coat. ... No, Mum, it's at home.", { mood:.2 }],
    ['s_wet_6', 'זה לא גשם, זה שטיפת כביש עם רקע פוליטי.', "That's not rain, that's street cleaning with a political background.", { mood:.4 }],
    ['s_wet_7', 'עוד קצת גשם, ואיילון נחסם לבד. ... חוסך לנו את כל הארגון.', "A little more rain and the Ayalon closes by itself. ... Saves us all the organising.", { mood:.5 }],
    ['s_wet_8', 'התוף נרטב. ... עכשיו הוא נשמע כמו השכן מלמעלה.', "The drum got wet. ... Now it sounds like the neighbour upstairs.", { mood:.4 }],
    ['s_wet_9', 'נשארים או בורחים? ... אני רק {שואל|שואלת}, כי הנעליים כבר החליטו.', "Do we stay or do we run? ... I'm only asking because my shoes have already decided.", { mood:.3 }],
    ['s_wet_10', 'יש לי שקית של סופר. ... כן, על הראש. לא לצלם.', "I've got a supermarket bag. ... Yes, on my head. No photos.", { mood:.4 }],
    ['s_wet_11', 'בחורף שעבר עמדנו בשלולית עד הקרסול. ... היום זה בקושי ספריי.', "Last winter we stood in a puddle up to our ankles. ... Today it's barely a spray.", { mood:.3 }],
    ['s_wet_12', 'הגשם יורד על שני הצדדים. ... סוף סוף משהו ממלכתי.', "The rain falls on both sides. ... At last something above politics.", { mood:.4 }],
  ],
  s_walk:[ // in the middle of the road
    ['s_walk_1', 'כמה עוד? ... שאלתי את זה גם ברמזור הקודם.', 'How much further? ... I asked that at the last traffic light too.', { mood:.1 }],
    ['s_walk_2', 'בחיים לא הלכתי באמצע הכביש. ... זה כביש יפה, מהצד הזה.', "I've never walked in the middle of the road. ... It's a nice road, from here.", { mood:.5 }],
    ['s_walk_3', 'המונית מאחורינו צופרת בקצב. ... היא איתנו או נגדנו?', 'The taxi behind us is honking in time. ... Is it with us or against us?', { mood:.4 }],
    ['s_walk_4', 'אני {הולך|הולכת} פה רק בגלל הצעדים. ... טוב, גם בגלל העניין.', "I'm only here for my step count. ... All right, for the cause too.", { mood:.4 }],
    ['s_walk_5', 'מישהי במרפסת מנופפת לנו. ... או תולה כביסה.', 'Somebody on a balcony is waving at us. ... Or hanging up washing.', { mood:.5 }],
    ['s_walk_6', 'הנעליים האלה נקנו לישיבה, לא להליכה.', 'These shoes were bought for sitting, not for walking.', { mood:.1 }],
    ['s_walk_7', 'אם עוצרים עכשיו לקפה, אף פעם לא נגיע.', "If we stop for coffee now we'll never get there.", { mood:.3 }],
    ['s_walk_8', 'הרמזור אדום. ... גם אנחנו עוצרים? ... מזל שלא.', "The light's red. ... Do we stop too? ... Luckily not.", { mood:.4 }],
    ['s_walk_9', 'מי בחר את המסלול? ... עלייה, ובסוף עוד עלייה.', 'Who chose the route? ... Uphill, and at the end more uphill.', { mood:.1 }],
    ['s_walk_10', 'לשמור על השורה! ... איזו שורה? ... זאת שלא קיימת.', "Keep the line! ... Which line? ... The one that doesn't exist.", { mood:.3 }],
  ],
  s_bye:[
    ['s_bye_1', 'תודה שבאתם. מי לוקח את השלטים הביתה? אצלי המרפסת מלאה.', 'Thank you for coming. Who takes the signs home? My balcony is full.', { mood:.2 }],
    ['s_bye_2', 'נתראה בשבוע הבא. אותו מקום, אותו מגפון, בטריות חדשות.', 'See you next week. Same place, same megaphone, new batteries.', { mood:.3 }],
    ['s_bye_3', 'מי בכיוון של אבן גבירול? אני לא {אוהב|אוהבת} ללכת עם שלט לבד.', "Who's going towards Ibn Gabirol? I don't like walking with a sign on my own.", { mood:.1 }],
    ['s_bye_4', 'היה טוב. קטן, אבל טוב. כמו המסבחה פה בפינה.', 'It was good. Small, but good. Like the masabacha on the corner.', { mood:.3 }],
  ],
  s_end:[
    ['s_end_1', 'חברים, תודה לכל מי שבא. לא להשאיר כלום על המדרכה, גם לא ייאוש!', 'Friends, thank you all for coming. Leave nothing on the pavement, not even despair!', { shout:true, mood:.5 }],
    ['s_end_2', 'זהו להיום! מי שהביא כיסא לוקח כיסא. מי שלקח כיסא של מישהו אחר, אנחנו יודעים מי זה!', "That's it for today! Whoever brought a chair takes a chair. Whoever took somebody else's chair, we know who it is!", { shout:true, mood:.5 }],
    ['s_end_3', 'תודה לכולם, תודה לשכנים על הסבלנות! ניפגש שוב, ואם יתקיים הכול כמו שביקשנו, ניפגש לבירה!', 'Thank you all, thank you to the neighbours for their patience! We meet again, and if we get all we asked for, we meet for a beer!', { shout:true, mood:.6 }],
  ],
  s_thanks:[
    ['s_thanks_1', 'תודה! כל חתימה היא צעקה בלי להעיר את השכנים.', 'Thank you! Every signature is a shout that does not wake the neighbours.', { mood:.3 }],
    ['s_thanks_2', 'תודה, תודה! רק להחזיר את העט, זה העט האחרון.', "Thank you! Just give the pen back, it's the last one.", { mood:.3 }],
    ['s_thanks_3', 'תודה. גם הכתובת? לא חייבים, אנחנו לא שולחים מגנטים.', "Thanks. The address too? You don't have to, we don't send fridge magnets.", { mood:.2 }],
  ],
  s_purple:[
    ['s_purple_1', 'אנחנו לא תמימים. תמים זה מי שחושב שזה יעבור לבד.', "We're not naive. Naive is whoever thinks it will pass by itself.", { mood:.2 }],
    ['s_purple_2', 'אני מיפו, היא מרמת גן, והמגפון מתחנת הדלק.', "I'm from Jaffa, she's from Ramat Gan, and the megaphone is from the petrol station.", { mood:.3 }],
    ['s_purple_3', 'בכל פעם שמישהו צועק עלינו משהו מגעיל, מישהי אחרת מביאה לנו עוגה. אנחנו בפלוס.', "Every time somebody shouts something nasty at us, somebody else brings us cake. We're ahead.", { mood:.3 }],
    ['s_purple_4', 'החולצה הסגולה? כיבסתי אותה עם הלבנים. עכשיו כל המשפחה בתנועה.', 'The purple shirt? I washed it with the whites. Now the whole family is in the movement.', { mood:.4 }],
    ['s_purple_5', 'אחות שלי שונאת הפגנות. היא עומדת שם, עם השלט הגדול.', "My sister hates demonstrations. She's over there, with the big sign.", { mood:.3 }],
    ['s_purple_6', 'שלט בשתי שפות זה חצי מקום לכל משפט. לומדים לקצר.', 'A sign in two languages is half the room for every sentence. One learns to be brief.', { mood:.2 }],
  ],
  s_purple_what:[
    ['s_purple_what_1', 'על זה שיהודים וערבים כבר גרים פה ביחד. נשאר רק לספר את זה לכולם.', "That Jews and Arabs live here together already. All that's left is telling everybody.", { mood:.2 }],
    ['s_purple_what_2', 'על שלום, על שוויון ועל שכר דירה. בסדר הזה, אבל אפשר גם הפוך.', 'Peace, equality and rent. In that order, but the other way round works too.', { mood:.3 }],
    ['s_purple_what_3', 'שלא נתרגל. זה כל העניין. שלא נתרגל.', "That we don't get used to it. That's the whole point. Not getting used to it.", { mood:.1 }],
  ],
  s_purple_mega:[
    ['s_purple_mega_1', 'ערב טוב הבימה! מסא אל־ח׳יר! מי שלא הבין אחת מהמילים, יש לו שכן לשאול!', "Good evening Habima! Masa al-kheir! Whoever didn't understand one of the words has a neighbour to ask!", { shout:true, mood:.6 }],
    ['s_purple_mega_2', 'אמרו לנו שזה לא יקרה בדור שלנו. טוב, אנחנו עוד צעירים והערב עוד ארוך!', "They told us it won't happen in our generation. Well, we're still young and the evening is long!", { shout:true, mood:.6 }],
    ['s_purple_mega_3', 'אף אחד לא הולך מפה! לא אנחנו, לא הם. אז בואו נסדר את הכיסאות!', "Nobody is going away from here! Not us, not them. So let's arrange the chairs!", { shout:true, mood:.6 }],
    ['s_purple_mega_4', 'תודה לרופאה שבאה מהמשמרת, לנהג שבא מהאוטובוס, ולסועאד שבאה עם העוגיות!', 'Thank you to the doctor who came from her shift, the driver who came from his bus, and Souad who came with the cookies!', { shout:true, mood:.6 }],
  ],
  s_translate:[
    ['s_translate_1', 'אני אומר משפט, היא מתרגמת, ויוצא שהתרגום יותר חכם ממני.', 'I say a sentence, she translates, and the translation comes out cleverer than me.', { sex:'m', mood:.3 }],
    ['s_translate_2', 'הוא דיבר דקה שלמה. בעברית זה יוצא ״כן״.', 'He talked for a whole minute. In Hebrew it comes out as "yes".', { sex:'f', mood:.4 }],
    ['s_translate_3', 'יש מילה אחת שזהה בשתי השפות. ״יאללה״. מזה נתחיל.', 'There is one word that is the same in both languages. "Yalla". We start with that.', { mood:.4 }],
    ['s_translate_4', 'אתמול רבנו בעברית והשלמנו בערבית. מומלץ.', 'Yesterday we fought in Hebrew and made up in Arabic. Recommended.', { mood:.3 }],
  ],
  s_translate_re:[
    ['s_translate_re_1', 'סבלנות? ״צַבְּר״. כמו הצבר. גם הוא מחכה, וגם הוא דוקר.', 'Patience? "Sabr". Like the sabra. It waits too, and it has thorns too.', { mood:.3 }],
    ['s_translate_re_2', 'סבלנות זה ״צַבְּר״. עכשיו תחכו רגע, אני אכתוב לך. רואה? כבר מתאמנים.', "Patience is \"sabr\". Now wait a moment, I'll write it down. See? You're practising already.", { mood:.3 }],
  ],
  s_souad:[
    ['s_souad_1', 'אני לא מבינה בפוליטיקה. אני מבינה בילדים רעבים, וכולם פה ילדים רעבים.', "I don't understand politics. I understand hungry children, and everybody here is a hungry child.", { sex:'f', age:'old', mood:.3 }],
    ['s_souad_2', 'עוד אחת, עוד אחת. אחת זה לא מעמול, אחת זה טעות.', "Have another. One isn't maamoul, one is a mistake.", { sex:'f', age:'old', mood:.3 }],
    ['s_souad_3', 'השכנה שלי יהודייה. ארבעים שנה רבות על החניה. בלי זה היה לי משעמם.', "My neighbour is Jewish. Forty years we've been fighting about the parking space. Without it I'd be bored.", { sex:'f', age:'old', mood:.4 }],
    ['s_souad_4', 'פעם הבאתי קופסה אחת. אמרו שאנחנו גדלים. עכשיו שלוש.', "I used to bring one box. They say we're growing. Now it's three.", { sex:'f', age:'old', mood:.4 }],
  ],
  s_souad_re:[
    ['s_souad_re_1', 'בתיאבון. את המתכון אני לא מגלה, גם הבת שלי לא יודעת.', "Enjoy. Don't ask for the recipe, my daughter doesn't know it either.", { sex:'f', age:'old', mood:.4 }],
    ['s_souad_re_2', 'טעים? בטח טעים. תמר, חמאה, ושלושים שנה.', 'Good? Of course it is. Dates, butter and thirty years.', { sex:'f', age:'old', mood:.4 }],
  ],
  s_youth:[
    ['s_youth_1', 'אומרים שהצעירים בטלפון. הנה, אני גם בטלפון וגם פה.', "They say the young are on their phones. Look, I'm on the phone and I'm here.", { mood:.3 }],
    ['s_youth_2', 'באתי מהדרום בשלושה אוטובוסים. הדגל תפס מקום ישיבה.', 'I came from the south on three buses. The flag had a seat of its own.', { mood:.3 }],
    ['s_youth_3', 'סבא שלי בנה פה כביש. אני רק {עומד|עומדת} עליו עם דגל.', 'My grandfather built a road here. I just stand on it with a flag.', { mood:.2 }],
    ['s_youth_4', 'מי שצועק עלינו מהחלון, שיירד. יש לנו קפה, ויש לנו תשובות.', 'Whoever shouts at us from the window should come down. We have coffee, and we have answers.', { mood:.4 }],
    ['s_youth_5', 'אח שלי מצביע הפוך ממני. הוא הסיע אותי לפה, ויחזור לקחת אותי.', 'My brother votes the other way. He drove me here, and he will come and pick me up.', { mood:.3 }],
    ['s_youth_6', 'קראו לנו קיצוניים. הקיצוני ביותר פה זה מי ששם קטשופ על הבורקס.', 'They called us extreme. The most extreme one here is whoever puts ketchup on a bourekas.', { mood:.4 }],
  ],
  s_youth_what:[
    ['s_youth_what_1', 'על הארץ. זה מתחיל בסבא וסבתא, ואנחנו רק ממשיכים את המשפט.', 'The land. It begins with grandpa and grandma, and we just go on with the sentence.', { mood:.2 }],
    ['s_youth_what_2', 'שגם בתל אביב יידעו שיש ימין צעיר, מנומס, ועם גיטרה.', "So that Tel Aviv knows too that there's a young right wing, polite, and with a guitar.", { mood:.3 }],
    ['s_youth_what_3', 'שלא נתבייש במה שאנחנו מאמינים. זה כל העניין. שלא נתבייש.', "That we're not ashamed of what we believe in. That's the whole point. Not being ashamed.", { mood:.1 }],
  ],
  s_youth_mega:[
    ['s_youth_mega_1', 'ערב טוב תל אביב! כן, גם אנחנו תל אביב! באנו ברכבת, אבל באנו!', 'Good evening Tel Aviv! Yes, we are Tel Aviv too! We came by train, but we came!', { shout:true, mood:.6 }],
    ['s_youth_mega_2', 'אמרו לנו שהדור הזה מפונק. תראו אותו, עומד ברגליים כבר שעה!', 'They told us this generation is spoilt. Look at it, on its feet for an hour!', { shout:true, mood:.6 }],
    ['s_youth_mega_3', 'לא באנו לריב, באנו להזכיר! ומי שרוצה לריב, בבקשה, אחרי השיר!', "We didn't come to fight, we came to remind! And whoever wants to fight, please, after the song!", { shout:true, mood:.6 }],
    ['s_youth_mega_4', 'תודה למי שבא מהצפון, תודה למי שבא מהדרום, ותודה לאמא של נתי על הסנדוויצ׳ים!', "Thank you to those from the north, thank you to those from the south, and thank you to Nati's mum for the sandwiches!", { shout:true, mood:.6 }],
  ],
  s_list:[
    ['s_list_1', 'עשרים ושלושה. עשרים וארבעה. לא, אותך כבר ספרתי, זה עם הכובע.', "Twenty-three. Twenty-four. No, I counted you already, you're the one with the hat.", { mood:.2 }],
    ['s_list_2', 'מי זה היה אמור להביא את הדבק? כתוב פה ״דבק: נתי״. נתי!', "Who was supposed to bring the glue? It says here \"glue: Nati\". Nati!", { mood:.4 }],
    ['s_list_3', 'האוטובוס יוצא בעשר ורבע. לא בעשר ועשרים. בעשר ורבע.', 'The bus leaves at quarter past ten. Not at twenty past. At quarter past.', { mood:.2 }],
    ['s_list_4', 'מהפכות נופלות על מים ועל שירותים. אצלי יש גם וגם.', "Revolutions fail because of water and toilets. I've got both.", { mood:.3 }],
  ],
  s_list_re:[
    ['s_list_re_1', 'כולם חוץ מנתי. תמיד כולם חוץ מנתי.', "Everybody except Nati. It's always everybody except Nati.", { mood:.3 }],
    ['s_list_re_2', 'לפי הרשימה כן. לפי העיניים שלי חסרים שלושה, והם ליד הפלאפל.', "According to the list, yes. According to my eyes three are missing, and they're at the falafel stand.", { mood:.3 }],
  ],
  s_guitar:[
    ['s_guitar_1', 'אני מכיר ארבעה אקורדים. בתנועה מספיק שלושה, אחד שומרים להדרן.', 'I know four chords. In the movement three are enough, one we keep for the encore.', { sex:'m', mood:.4 }],
    ['s_guitar_2', 'הוא מנגן אותו שיר כבר שעה. אף אחד לא אומר לו, כי הוא גם הנהג.', "He's been playing the same song for an hour. Nobody tells him, because he's also the driver.", { sex:'f', mood:.4 }],
    ['s_guitar_3', 'מיתר אחד נקרע ביום הולדת. מאז זה סגנון.', 'One string broke at a birthday party. Since then it is a style.', { mood:.4 }],
    ['s_guitar_4', 'אם לא יודעים את המילים, שרים חזק את הסוף. ככה זה גם בכנסת.', "If you don't know the words, sing the end loudly. It's the same in parliament.", { mood:.4 }],
  ],
  s_guitar_re:[
    ['s_guitar_re_1', 'שיר שכולם מכירים? בארץ הזאת? טוב, ננסה בלי מילים.', "A song everybody knows? In this country? All right, let's try one without words.", { mood:.4 }],
    ['s_guitar_re_2', 'אפשר. אבל אז גם שרים, לא רק מצלמים.', "Sure. But then you sing too, not just film.", { mood:.4 }],
  ],
  // ---------------------------------------------------------------- the women in white, the mothers of the fighters
  s_white:[
    ['s_white_1', 'אנחנו לובשות לבן. מי שכיבסה פעם גרב אדומה יודעת איזה אומץ זה.', "We wear white. Whoever has once washed a red sock knows what courage that takes.", { sex:'f', mood:.3 }],
    ['s_white_2', 'בעלי שאל מתי אני חוזרת. אמרתי, כשיהיה שלום. הוא הוציא שניצל מהמקפיא.', "My husband asked when I'd be back. When there's peace, I said. He took a schnitzel out of the freezer.", { sex:'f', mood:.4 }],
    ['s_white_3', 'אומרים לי שזה מורכב. גם לידה זה מורכב, ויצאנו מזה שניים.', "They tell me it's complicated. So is giving birth, and two of us came out of it.", { sex:'f', mood:.3 }],
    ['s_white_4', 'יש לי בן במילואים ובת בחוץ לארץ. אני עומדת פה בשביל שניהם.', "I've a son in the reserves and a daughter abroad. I'm standing here for both.", { sex:'f', mood:.1 }],
    ['s_white_5', 'שרנו את אותו שיר ארבע פעמים. בפעם הרביעית הצטרף המאבטח.', 'We sang the same song four times. The fourth time the security guard joined in.', { mood:.4 }],
    ['s_white_6', 'האימהות של הלוחמים עומדות שתי פינות מפה. אנחנו חולקות חניה.', "The mothers of the fighters stand two corners from here. We share a parking space.", { sex:'f', mood:.3 }],
  ],
  s_white_what:[
    ['s_white_what_1', 'שיחזרו לשולחן. לא חשוב איזה שולחן, אצלי יש אחד פנוי.', "That they go back to the table. Never mind which table, I've got one free.", { mood:.2 }],
    ['s_white_what_2', 'שכל אמא תישן בלילה. גם אמא שאני לא מכירה, גם מהצד השני.', "That every mother sleeps at night. Also the one I don't know, also on the other side.", { sex:'f', mood:.1 }],
  ],
  s_white_mega:[
    ['s_white_mega_1', 'אחיות, היום אנחנו לא צועקות! אנחנו מדברות, וזה מפחיד אותם הרבה יותר!', "Sisters, today we're not shouting! We're talking, and that scares them much more!", { shout:true, mood:.6 }],
    ['s_white_mega_2', 'שלחו אותנו למטבח! הלכנו, ועל דלת המקרר כתבנו הסכם!', 'They sent us to the kitchen! We went, and wrote an agreement on the fridge door!', { shout:true, mood:.6 }],
    ['s_white_mega_3', 'אמרו לנו שאין עם מי לדבר! אנחנו דיברנו אתמול שעתיים, והיא שלחה מתכון!', 'They told us there is nobody to talk to! We talked for two hours yesterday, and she sent a recipe!', { shout:true, mood:.6 }],
  ],
  s_table:[
    ['s_table_1', 'השולחן הזה נוסע איתי בגג של האוטו. הוא היה כבר בחמישה צמתים ובחתונה אחת.', "This table travels on the roof of my car. It's been to five junctions and one wedding.", { sex:'f', mood:.3 }],
    ['s_table_2', 'מי שיושב, מדבר. מי שמדבר, אוכל. מי שאוכל, לא צועק. ככה זה עובד.', "Whoever sits, talks. Whoever talks, eats. Whoever eats doesn't shout. That's how it works.", { mood:.3 }],
    ['s_table_3', 'נשארו שתי כוסות. אחת לך ואחת למי שחושב הפוך ממך.', "Two cups are left. One for you and one for somebody who thinks the opposite.", { mood:.3 }],
  ],
  s_table_re:[
    ['s_table_re_1', 'עם נענע מהמרפסת. לאט, זה חם. כמו המצב.', "With mint from my balcony. Slowly, it's hot. Like the situation.", { mood:.3 }],
    ['s_table_re_2', 'בבקשה. והעוגייה היא לא שוחד, היא אידאולוגיה.', "Here you are. And the cookie isn't a bribe, it's an ideology.", { mood:.4 }],
  ],
  s_mothers:[
    ['s_mothers_1', 'אני יודעת לארוז תיק צבאי ביד אחת. ביד השנייה השלט.', 'I can pack an army bag with one hand. The other one holds the sign.', { sex:'f', mood:.3 }],
    ['s_mothers_2', 'הוא כותב לי ״הכול טוב״. שתי מילים, ואני קוראת אותן שעה.', 'He writes "all good". Two words, and I read them for an hour.', { sex:'f', mood:0 }],
    ['s_mothers_3', 'הבאתי חמישים סנדוויצ׳ים. אף אחד לא ביקש. אמא לא מחכה שיבקשו.', "I brought fifty sandwiches. Nobody asked. A mum doesn't wait to be asked.", { sex:'f', mood:.4 }],
    ['s_mothers_4', 'השכנה שלי עומדת עם הנשים בלבן. אנחנו נוסעות ביחד, היא חונה יותר טוב.', "My neighbour stands with the women in white. We drive together, she's better at parking.", { sex:'f', mood:.4 }],
    ['s_mothers_5', 'כשהטלפון שותק אני מנקה. אצלי בבית אפשר לנתח על הרצפה.', 'When the phone is silent I clean. At my place one could operate on the floor.', { sex:'f', mood:.1 }],
    ['s_mothers_6', 'גידלתי שלושה בנים. אחרי זה, דובר משרד זה כלום.', "I raised three boys. After that a ministry spokesman is nothing.", { sex:'f', mood:.4 }],
  ],
  s_mothers_what:[
    ['s_mothers_what_1', 'שיגמרו את מה שהתחילו. הבן שלי לא יצא מהבית בשביל חצי עבודה.', "That they finish what they began. My son didn't leave home for half a job.", { sex:'f', mood:.1 }],
    ['s_mothers_what_2', 'שיזכרו שמאחורי כל קסדה יש מישהי שמחכה להודעה.', 'That they remember: behind every helmet there is somebody waiting for a message.', { mood:0 }],
  ],
  s_mothers_mega:[
    ['s_mothers_mega_1', 'אימהות, אנחנו לא עייפות! טוב, אנחנו עייפות, אבל אנחנו פה!', "Mothers, we're not tired! All right, we are tired, but we are here!", { shout:true, mood:.6 }],
    ['s_mothers_mega_2', 'מי שהוציאה שלושה בנים מהמיטה בשבע בבוקר, לא מפחדת משום ממשלה!', 'Whoever got three boys out of bed at seven in the morning fears no government!', { shout:true, mood:.6 }],
    ['s_mothers_mega_3', 'תנו להם גב, תנו להם כבוד, ותנו להם יום חופש אחד שלם, עם שינה!', 'Give them backing, give them respect, and give them one whole day off, with sleep!', { shout:true, mood:.6 }],
  ],
  s_sandwich:[
    ['s_sandwich_1', 'טונה בצד הזה, אבוקדו בצד הזה. והדעות מפוזרות.', 'Tuna on this side, avocado on that side. The opinions are all over the place.', { mood:.3 }],
    ['s_sandwich_2', 'הבן שלי אמר, אמא, תפסיקי לשלוח. אז אני מאכילה את הבנים של אחרות.', "My son said, mum, stop sending food. So I feed other women's sons.", { sex:'f', mood:.3 }],
    ['s_sandwich_3', 'שוטר לקח שניים. אמר שאחד זה בשביל החוק.', 'A policeman took two. He said one was for the law.', { mood:.4 }],
  ],
  s_sandwich_re:[
    ['s_sandwich_re_1', 'ככה, תאכלו משהו. אי אפשר לדאוג על בטן ריקה.', "That's it, eat something. One can't worry on an empty stomach.", { sex:'f', mood:.3 }],
    ['s_sandwich_re_2', 'עוד אחד לדרך? אני שמה בתיק, לא שואלת.', "Another one for the way? I'm putting it in the bag, I'm not asking.", { sex:'f', mood:.4 }],
  ],
  // ---------------------------------------------------------------- reservists of both sides
  s_reserve_l:[
    ['s_reserve_l_1', 'המ״פ שלי עומד בהפגנה השנייה. בשבוע הבא אנחנו ישנים באותו אוהל.', "My company commander is at the other demonstration. Next week we sleep in the same tent.", { mood:.2 }],
    ['s_reserve_l_2', 'בבית אמרו לי לבחור, מילואים או הפגנות. בחרתי לשטוף כלים.', 'At home they told me to choose, reserves or demonstrations. I chose doing the dishes.', { mood:.4 }],
    ['s_reserve_l_3', 'הפינג׳אן הזה עשה יותר ימי מילואים ממני. גם הוא לא קיבל מענק.', "This coffee pot did more reserve duty than me. It didn't get a grant either.", { mood:.3 }],
    ['s_reserve_l_4', 'הילדה שלי מציירת אותי תמיד עם תיק. אני רוצה שתצייר אותי עם פיג׳מה.', 'My girl always draws me with a bag. I want her to draw me in pyjamas.', { mood:0 }],
    ['s_reserve_l_5', 'אצלנו בצוות יש הכול: מתנחל, קיבוצניק, ואחד שרק ישן. עליו אין ויכוח.', "In our team we have everything: a settler, a kibbutznik, and one who only sleeps. About him there's no argument.", { mood:.4 }],
  ],
  s_reserve_l_what:[
    ['s_reserve_l_what_1', 'מי ששומר על הבית רוצה גם שיהיה בפנים חוק. זה הכול.', "Whoever guards the house wants there to be a law inside it. That's all.", { mood:.1 }],
    ['s_reserve_l_what_2', 'שכולם ייכנסו מתחת לאלונקה. בשניים אי אפשר להרים מדינה.', "That everybody gets under the stretcher. Two people can't lift a country.", { mood:.1 }],
  ],
  s_reserve_l_mega:[
    ['s_reserve_l_mega_1', 'חבר׳ה, להתקרב! לא בשלשות, סתם להתקרב! מי הסתדר בשלשות?!', 'Guys, come closer! Not in threes, just closer! Who lined up in threes?!', { shout:true, mood:.6 }],
    ['s_reserve_l_mega_2', 'בלשכת הגיוס לא שאלו אותנו למי הצבענו! וגם בתוך הטנק לא!', "At the recruitment office nobody asked us who we voted for! Nor inside the tank!", { shout:true, mood:.6 }],
    ['s_reserve_l_mega_3', 'קמנו לשמירה בארבע בבוקר! אז בטח שנקום בשביל הדמוקרטיה, בשעה נורמלית!', "We got up for guard duty at four in the morning! So of course we get up for democracy, at a normal hour!", { shout:true, mood:.6 }],
  ],
  s_reserve_r:[
    ['s_reserve_r_1', 'הסמל שלי עומד בהפגנה השנייה. השאלתי לו גזייה, שלא יקפא.', "My sergeant is at the other demonstration. I lent him a gas burner, so he doesn't freeze.", { mood:.3 }],
    ['s_reserve_r_2', 'הייתי יומיים בבית. הכלב נבח עליי, והחתול ביקש תעודה.', 'I was at home for two days. The dog barked at me, and the cat asked for an ID.', { mood:.4 }],
    ['s_reserve_r_3', 'העסק נסגר, השותף ברח, והגב תפוס. אבל כשקוראים, באים.', "The business closed, the partner ran away, and my back is stiff. But when they call, one comes.", { mood:0 }],
    ['s_reserve_r_4', 'הבת שלי שאלה אם ניצחנו. אמרתי, תשאלי אותי אחרי שאני ישן.', 'My daughter asked whether we won. Ask me after I have slept, I said.', { sex:'m', mood:.1 }],
    ['s_reserve_r_5', 'אצלנו בצוות יש הכול: שמאלני, חובש כיפה, ואחד שרק אוכל. הוא המאחד.', 'In our team we have everything: a lefty, one with a kippah, and one who only eats. He unites us.', { mood:.4 }],
  ],
  s_reserve_r_what:[
    ['s_reserve_r_what_1', 'מי שהתחיל את העבודה, שייתנו לו לסיים אותה. זה הכול.', "Whoever began the job, let him finish it. That's all.", { mood:.1 }],
    ['s_reserve_r_what_2', 'שלא ישכחו אותנו בין צו לצו. הבנק, למשל, לא שכח.', "That they don't forget us between one call-up and the next. The bank, for one, didn't.", { mood:.1 }],
  ],
  s_reserve_r_mega:[
    ['s_reserve_r_mega_1', 'חבר׳ה, חצי גורן! לא לברוח, זה רק ביטוי!', "Guys, half a circle! Don't run away, it's only an expression!", { shout:true, mood:.6 }],
    ['s_reserve_r_mega_2', 'שאלו אותנו אם אנחנו עייפים! ענינו בשתי מילים: מתי יוצאים?!', 'They asked us whether we are tired! We answered in a few words: when do we leave?!', { shout:true, mood:.6 }],
    ['s_reserve_r_mega_3', 'לא באנו נגד אף אחד! באנו בשביל מי שעומד עכשיו בשמירה, בגשם, בלי גרביים!', "We didn't come against anybody! We came for whoever is on guard now, in the rain, without socks!", { shout:true, mood:.6 }],
  ],
  s_finjan:[
    ['s_finjan_1', 'שלוש רתיחות. לא שתיים, לא ארבע. על זה אנחנו לא מתפשרים.', "It boils three times. Not two, not four. On that we don't compromise.", { mood:.3 }],
    ['s_finjan_2', 'מי ששתה מהכוס הזאת, חתם על עוד שלושים יום. סתם. אולי.', 'Whoever drank from this cup has signed up for another thirty days. Just joking. Perhaps.', { mood:.4 }],
    ['s_finjan_3', 'הגזייה הזאת עוברת בין שתי ההפגנות. היא היחידה פה שבאמת ניטרלית.', "This gas burner travels between the two demonstrations. It's the only neutral one here.", { mood:.4 }],
  ],
  s_finjan_re:[
    ['s_finjan_re_1', 'זהירות, הבוץ למטה. לשתות עד השורה, לא עד האמת.', 'Careful, the mud is at the bottom. Drink down to the line, not down to the truth.', { mood:.3 }],
    ['s_finjan_re_2', 'חזק? זה קפה של שלוש בלילה. הוא לא יודע שעכשיו לא.', "Strong? That's three in the morning coffee. It doesn't know that it isn't.", { mood:.3 }],
  ],
  // ---------------------------------------------------------------- Friday, two corners
  s_friday_l:[
    ['s_friday_l_1', 'אנחנו פה מאז שנת שמונים ושמונה. החלפנו שלושה מגפונים וברך אחת.', "We've been here since eighty-eight. We've replaced three megaphones and one knee.", { age:'old', mood:.3 }],
    ['s_friday_l_2', 'פעם היינו מאתיים. עכשיו אנחנו שמונה, אבל מאורגנים.', "Once we were two hundred. Now we're eight, but organised.", { age:'old', mood:.2 }],
    ['s_friday_l_3', 'זה שעומד שם ממול זה שמואל. הוא נגדנו כבר שלושים שנה. אחלה בן אדם.', "The one over there is Shmuel. He's been against us for thirty years. Great fellow.", { age:'old', mood:.4 }],
    ['s_friday_l_4', 'כשאני לא מגיע, מתקשרים אליי הביתה לדאוג. מהצד השני של הצומת.', "When I don't turn up they call me at home, worried. From the other side of the junction.", { sex:'m', age:'old', mood:.3 }],
    ['s_friday_l_5', 'הרופאה אמרה לי לעמוד שעה ביום. היא לא שאלה איפה.', "The doctor told me to stand for an hour a day. She didn't ask where.", { age:'old', mood:.4 }],
  ],
  s_friday_l_what:[
    ['s_friday_l_what_1', 'על אותו הדבר כמו בשבוע שעבר. לא השתנה כלום, אז באנו.', 'The same thing as last week. Nothing has changed, so we came.', { age:'old', mood:.2 }],
    ['s_friday_l_what_2', 'שיהיה פה שקט. לא השקט שמפחיד, השקט של שבת בצהריים.', 'That it may be quiet here. Not the quiet that scares, the quiet of a Saturday noon.', { age:'old', mood:.1 }],
  ],
  s_friday_l_mega:[
    ['s_friday_l_mega_1', 'אני אקריא עכשיו את הנאום של שנת תשעים ושתיים! לא היה צריך לשנות בו מילה!', "I'm now going to read out the speech of ninety-two! Not a word had to be changed!", { shout:true, age:'old', mood:.5 }],
    ['s_friday_l_mega_2', 'חברות וחברים, נוכחות! מי שחסר, שיגיד!', 'Friends, roll call! Whoever is missing, say so!', { shout:true, age:'old', mood:.6 }],
  ],
  s_friday_r:[
    ['s_friday_r_1', 'צביקה מהפינה ממול כבר פה? אז אפשר להתחיל.', "Is Zvika from the other corner here yet? Then we can begin.", { age:'old', mood:.3 }],
    ['s_friday_r_2', 'אנחנו עומדים פה מלפני הרמזור. גם הוא מחליף צבעים יותר מאיתנו.', "We've stood here since before the traffic light. It changes its colours more than we do.", { age:'old', mood:.3 }],
    ['s_friday_r_3', 'אשתי אורזת שני תרמוסים, אחד לנו ואחד לשמאלנים. אותו תה.', 'My wife packs two thermos flasks, one for us and one for the lefties. The same tea.', { sex:'m', age:'old', mood:.4 }],
    ['s_friday_r_4', 'פעם צעקנו מתוך אמונה. היום אנחנו צועקים כי אף אחד פה לא שומע טוב.', "Once we shouted out of conviction. Now we shout because nobody here hears well.", { age:'old', mood:.4 }],
    ['s_friday_r_5', 'בגשם האחרון עמדנו עם צביקה מתחת לאותה שמשייה. שעה בלי פוליטיקה. היה נורא.', "In the last rain we stood under one parasol with Zvika. An hour without politics. It was awful.", { age:'old', mood:.4 }],
  ],
  s_friday_r_what:[
    ['s_friday_r_what_1', 'שלא ימסרו כלום בלי לשאול אותנו. ושישאלו לאט, עם אוזניים כאלה.', "That they give nothing away without asking us. And ask slowly, with ears like ours.", { age:'old', mood:.2 }],
    ['s_friday_r_what_2', 'על הארץ, על הביטחון, ועל האוויר. פה בפינה יש רוח מצוינת.', "The land, security, and the air. There's an excellent breeze on this corner.", { age:'old', mood:.3 }],
  ],
  s_friday_r_mega:[
    ['s_friday_r_mega_1', 'רבותיי, מי ששם כיסא על שביל האופניים, שיזיז! וזה לא קשור לאידאולוגיה!', 'Gentlemen, whoever put a chair on the cycle path, move it! And that has nothing to do with ideology!', { shout:true, age:'old', mood:.5 }],
    ['s_friday_r_mega_2', 'שלושים ושלוש שנה, ולא החסרנו יום שישי אחד! חוץ מהחתונה של הבת!', 'Thirty-three years, and we have not missed a single Friday! Except for my daughter\'s wedding!', { shout:true, age:'old', mood:.6 }],
  ],
  s_chairs:[
    ['s_chairs_1', 'שש־בש. כבר שלושים שנה אנחנו באמצע אותו משחק.', "Double six. We've been in the middle of the same game for thirty years.", { age:'old', mood:.4 }],
    ['s_chairs_2', 'הכיסא הזה מתקפל לפני שאני מתקפל.', "This chair folds before I do.", { sex:'m', age:'old', mood:.4 }],
    ['s_chairs_3', 'אנחנו לא יושבים, אנחנו מפגינים נמוך.', "We're not sitting, we're demonstrating low.", { age:'old', mood:.4 }],
  ],
  s_chairs_re:[
    ['s_chairs_re_1', 'חמש ושלוש! איזו יד! נשארים פה איתנו, זה לא נתון לוויכוח.', "Five and three! What a hand! You stay with us, that's not open to debate.", { age:'old', mood:.5 }],
    ['s_chairs_re_2', 'אחת ושתיים. לא נורא. גם אנחנו התחלנו ככה, בשנות השמונים.', "One and two. Never mind. We started like that too, in the eighties.", { age:'old', mood:.4 }],
  ],
  // ---------------------------------------------------------------- flags and honks
  s_bridge_l:[
    ['s_bridge_l_1', 'צפירה ארוכה זה בעד, צפירה קצרה זה נגד. שתי קצרות, זה הרמזור התחלף.', 'A long honk is for us, a short one against. Two short ones, the light has changed.', { mood:.4 }],
    ['s_bridge_l_2', 'לנהג של האוטובוס אסור לצפור לנו. אז הוא מנפנף במגבים.', "The bus driver isn't allowed to honk for us. So he waves with the wipers.", { mood:.5 }],
    ['s_bridge_l_3', 'פעם התביישתי להחזיק דגל. עכשיו לוקחים אותו בחזרה, יד אחת בכל פעם.', 'Once I was shy about holding a flag. Now we are taking it back, one hand at a time.', { mood:.2 }],
    ['s_bridge_l_4', 'הרוח פה חזקה. שבוע שעבר הדגל כמעט לקח את דינה לחולון.', 'The wind is strong here. Last week the flag nearly took Dina to Holon.', { mood:.4 }],
  ],
  s_bridge_l_what:[
    ['s_bridge_l_what_1', 'שמי שנוסע פה למטה ייזכר שהמדינה היא שלו, ולא רק הפקק.', "So that whoever drives below remembers the country is theirs, and not only the traffic jam.", { mood:.2 }],
    ['s_bridge_l_what_2', 'על חופש. ואם כבר, גם על עוד נתיב.', "Freedom. And while we're at it, another lane.", { mood:.3 }],
  ],
  s_bridge_l_mega:[
    ['s_bridge_l_mega_1', 'להרים גבוה! הנהגים רואים רק מהשמשה ולמעלה!', 'Lift them high! The drivers only see from the windscreen up!', { shout:true, mood:.6 }],
    ['s_bridge_l_mega_2', 'מי שמצפצף איתנו, שיצפצף בקצב! זה לא גן חיות, זו דמוקרטיה!', "Whoever honks with us, honk in time! This isn't a zoo, it's a democracy!", { shout:true, mood:.6 }],
  ],
  s_bridge_r:[
    ['s_bridge_r_1', 'הדגל הזה יותר גדול מהסלון שלי. ברוח הוא מטייל איתי, לא אני איתו.', 'This flag is bigger than my living room. In the wind it takes me for a walk, not the other way round.', { mood:.4 }],
    ['s_bridge_r_2', 'מישהו עצר, ירד, נישק את הדגל ונסע. מאחוריו עמדו ארבעים מכוניות.', 'Somebody stopped, got out, kissed the flag and drove on. Behind him stood forty cars.', { mood:.5 }],
    ['s_bridge_r_3', 'המשאיות הכי אוהבות אותנו. הצופר שלהן מגיע עד הסבתא שלי באשדוד.', 'The lorries love us most. Their horn reaches my grandmother in Ashdod.', { mood:.5 }],
    ['s_bridge_r_4', 'אצלי בבית היו תולים דגל רק בעצמאות. אני הארכתי את החג.', 'At home we put up a flag only on Independence Day. I have extended the holiday.', { mood:.4 }],
  ],
  s_bridge_r_what:[
    ['s_bridge_r_what_1', 'שיראו את הדגל עוד לפני שרואים את הפקק. זה משנה את כל הנסיעה.', 'So that they see the flag before they see the jam. It changes the whole drive.', { mood:.3 }],
    ['s_bridge_r_what_2', 'על גאווה. לא נגד אף אחד, בעד כולם. גם בעד מי שמצפצף עלינו.', 'Pride. Not against anybody, for everybody. Also for those who honk at us.', { mood:.3 }],
  ],
  s_bridge_r_mega:[
    ['s_bridge_r_mega_1', 'להרים גבוה! הרוח איתנו, והמשאיות גם!', 'Lift them high! The wind is with us, and so are the lorries!', { shout:true, mood:.6 }],
    ['s_bridge_r_mega_2', 'מי שהדגל שלו נוגע ברצפה, עושה סיבוב כבוד עם כולם! בזהירות, יש אופניים!', 'Whoever lets the flag touch the ground runs a lap of honour with everybody! Careful, there are bikes!', { shout:true, mood:.6 }],
  ],
  s_honk:[
    ['s_honk_1', 'מאה ארבעים ושלוש, מאה ארבעים וארבע. לא, זה היה קטנוע, הוא נחשב חצי.', 'A hundred and forty-three, a hundred and forty-four. No, that was a scooter, it counts as half.', { mood:.3 }],
    ['s_honk_2', 'רגע, זה היה אמבולנס או תמיכה? אני {רושם|רושמת}.', "Wait, was that an ambulance or support? I'm writing it down.", { mood:.3 }],
  ],
  s_honk_re:[
    ['s_honk_re_1', 'מאתיים ואחת צפירות, שבע עשרה קללות, ומישהו אחד שזרק לנו מנטוס.', "Two hundred and one honks, seventeen curses, and one person who threw us a mint.", { mood:.4 }],
    ['s_honk_re_2', 'יותר מאתמול. אבל אתמול שיחקה מכבי, אז זה לא מדעי.', "More than yesterday. But yesterday there was a match, so it isn't scientific.", { mood:.3 }],
  ],
  // ---------------------------------------------------------------- teachers, doctors, taxi drivers
  s_teachers:[
    ['s_teachers_1', 'תיקנתי את השלט של עצמי. היו שתי שגיאות. נתתי לי שמונים.', 'I corrected my own sign. There were two mistakes. I gave myself eighty.', { mood:.4 }],
    ['s_teachers_2', 'אני {מלמד|מלמדת} היסטוריה. אני {יודע|יודעת} בדיוק איך זה נגמר.', 'I teach history. I know exactly how this ends.', { mood:.1 }],
    ['s_teachers_3', 'בהפסקה אני שותה קפה בשלוש דקות. זה השיא של בית הספר.', "At break I drink a coffee in three minutes. It's the school record.", { mood:.3 }],
    ['s_teachers_4', 'מי שמדבר בזמן הנאום נשאר איתי אחר כך. סליחה. הרגל.', 'Whoever talks during the speech stays with me afterwards. Sorry. Force of habit.', { mood:.4 }],
    ['s_teachers_5', 'יש לי ארבעים מחברות בתיק. גם מהפגנה חוזרים עם שיעורי בית.', "I've got forty notebooks in my bag. Even from a demonstration one comes home with homework.", { mood:.2 }],
  ],
  s_teachers_what:[
    ['s_teachers_what_1', 'על שכר, על כיתות, ועל זה שאת הטושים אנחנו קונים מהכיס.', "Pay, classes, and that we buy the markers out of our own pocket.", { mood:.1 }],
    ['s_teachers_what_2', 'שמישהו טוב ירצה ללמד את הילדים שלכם. כרגע אנחנו מתחננים.', "That somebody good will want to teach your children. At the moment we're begging.", { mood:.1 }],
  ],
  s_teachers_mega:[
    ['s_teachers_mega_1', 'שלום כיתה! לא שמעתי! שלום כיתה! ככה, עכשיו אפשר להתחיל!', "Hello class! I can't hear you! Hello class! That's better, now we can begin!", { shout:true, mood:.6 }],
    ['s_teachers_mega_2', 'להוציא דף! הנושא: ״מה עשיתי בזמן שהמשרד הבטיח״! יש לכם ארבעים שנה!', 'Take out a sheet! Subject: "What I did while the ministry was promising"! You have forty years!', { shout:true, mood:.6 }],
    ['s_teachers_mega_3', 'אומרים שאנחנו עובדים עד שתיים! מי שמאמין לזה, שירים יד! כן, עם אצבע!', 'They say we work until two! Whoever believes it, raise your hand! Yes, with the finger up!', { shout:true, mood:.6 }],
  ],
  s_redpen:[
    ['s_redpen_1', '״ממשלה״ בלי יו״ד. יפה. התוכן פחות.', '"Government" spelled right. Nice. The content less so.', { mood:.3 }],
    ['s_redpen_2', 'אני עובר ובודק שלטים. יש פה אחד עם שלוש שגיאות, ודווקא הוא מצטלם.', "I go round checking signs. One here has three mistakes, and of all signs that's the one in the pictures.", { sex:'m', mood:.4 }],
  ],
  s_redpen_re:[
    ['s_redpen_re_1', 'הופעה: טוב מאוד. הקשבה: טעון שיפור. נוכחות: מעל ומעבר.', 'Appearance: very good. Listening: needs improvement. Attendance: above and beyond.', { mood:.4 }],
    ['s_redpen_re_2', 'תשעים ושתיים. הורדתי שמונה על זה שביקשו ציון.', 'Ninety-two. I took off eight for asking for a mark.', { mood:.4 }],
  ],
  s_doctors:[
    ['s_doctors_1', 'ישנתי ארבע שעות מאז יום שלישי. איזה יום היום? ... אל תגידו לי.', "I've slept four hours since Tuesday. What day is it? ... Don't tell me.", { mood:0 }],
    ['s_doctors_2', 'אמא שלי גאה בי נורא. היא גם היחידה שראתה אותי החודש, בווידאו.', "My mum is terribly proud of me. She's also the only one who has seen me this month, on video.", { mood:.2 }],
    ['s_doctors_3', 'מישהו פה התכופף, ושבעה עשר רופאים קפצו עליו. הוא קשר שרוך.', 'Somebody bent down here, and seventeen doctors jumped on him. He was tying a shoelace.', { mood:.5 }],
    ['s_doctors_4', 'אם אני {נרדם|נרדמת} בעמידה, פשוט תשעינו אותי על הקיר.', 'If I fall asleep on my feet, simply lean me against the wall.', { mood:.2 }],
    ['s_doctors_5', 'למדתי שבע שנים כדי לחפש מיטה פנויה במסדרון.', 'I studied for seven years to look for a free bed in a corridor.', { mood:0 }],
  ],
  s_doctors_what:[
    ['s_doctors_what_1', 'שמי שמנתח אתכם יישן בלילה לפני. זה כל הסיפור.', "That whoever operates on you sleeps the night before. That's the whole story.", { mood:.1 }],
    ['s_doctors_what_2', 'על תורנויות קצרות יותר ועל תור קצר יותר. זה אותו התור.', "Shorter shifts and a shorter queue. It's the same queue.", { mood:.1 }],
  ],
  s_doctors_mega:[
    ['s_doctors_mega_1', 'לא לצעוק חזק! יש פה אנשים שישנים! בעמידה!', "Don't shout too loud! There are people sleeping here! On their feet!", { shout:true, mood:.5 }],
    ['s_doctors_mega_2', 'דרושים: עוד רופאים, עוד אחיות, ומיטה אחת! בשבילי!', 'Wanted: more doctors, more nurses, and one bed! For me!', { shout:true, mood:.6 }],
    ['s_doctors_mega_3', 'קחו נשימה עמוקה! עוד אחת! זהו, זה הטיפול שאפשר לקבל היום בלי תור!', "Take a deep breath! Another one! That's it, that's the treatment you can get today without a queue!", { shout:true, mood:.6 }],
  ],
  s_nap:[
    ['s_nap_1', 'אני לא ישנה. אני בוחנת את העפעפיים מבפנים.', "I'm not asleep. I'm examining my eyelids from the inside.", { sex:'f', mood:.2 }],
    ['s_nap_2', 'עוד חמש דקות, אבא. ... רגע, איפה אני?', 'Five more minutes, dad. ... Wait, where am I?', { sex:'f', mood:.1 }],
  ],
  s_nap_re:[
    ['s_nap_re_1', 'ריח של קפה... אני בגן עדן, או בחדר צוות?', 'The smell of coffee... am I in heaven, or in the staff room?', { sex:'f', mood:.4 }],
    ['s_nap_re_2', 'תודה. הצלתם חיים. את שלי, אבל גם זה נחשב.', 'Thank you. You saved a life. Mine, but that counts too.', { sex:'f', mood:.4 }],
  ],
  s_taxi:[
    ['s_taxi_1', 'אני פותר את כל המדינה בין ארלוזורוב לנמל. חבל שאף אחד לא רושם.', "I solve the whole country between Arlozorov and the port. Pity nobody writes it down.", { sex:'m', mood:.3 }],
    ['s_taxi_2', 'האפליקציה נתנה לי חמישה כוכבים. בשמיים יש יותר, וגם הם לא משלמים דלק.', "The app gave me five stars. There are more in the sky, and they don't pay for petrol either.", { mood:.3 }],
    ['s_taxi_3', 'נוסע אמר לי ״סע לאט״. בתל אביב! זה כלול במחיר.', 'A passenger told me "drive slowly". In Tel Aviv! That is included in the price.', { mood:.4 }],
    ['s_taxi_4', 'שלושים שנה על הכביש. אפליקציות הניווט שואלות אותי.', 'Thirty years on the road. The navigation apps ask me.', { mood:.4 }],
    ['s_taxi_5', 'חתנתי זוג שנסע איתי פעמיים. בפעם השלישית כבר היה צריך כיסא תינוק.', 'I married off a couple who rode with me twice. The third time they needed a baby seat.', { mood:.5 }],
  ],
  s_taxi_what:[
    ['s_taxi_what_1', 'על הדלק, על הביטוח, ועל הרובוט שיחליף אותנו ולא ידע לקלל.', "Petrol, insurance, and the robot that will replace us and won't know how to swear.", { mood:.2 }],
    ['s_taxi_what_2', 'שיכבדו מקצוע. מי שמכיר כל בור בעיר, מכיר את העיר.', 'That they respect a trade. Whoever knows every pothole knows the city.', { mood:.1 }],
  ],
  s_taxi_mega:[
    ['s_taxi_mega_1', 'חברים, לא חוסמים כלום! עומדים כרגיל, אף אחד לא ירגיש בהבדל!', "Friends, we're not blocking anything! We stand as always, nobody will notice the difference!", { shout:true, mood:.6 }],
    ['s_taxi_mega_2', 'אם היו מפעילים מונה על כל ההבטחות, היינו היום בטבריה!', "If they had run a meter on all the promises, we'd be in Tiberias by now!", { shout:true, mood:.6 }],
  ],
  s_rank:[
    ['s_rank_1', 'מי שמפסיד לוקח את הנסיעה לנתניה. בגשם.', 'The loser takes the trip to Netanya. In the rain.', { mood:.4 }],
    ['s_rank_2', 'לא לגעת בקובייה, היא באמצע מחשבה.', "Don't touch the dice, it's in the middle of a thought.", { mood:.4 }],
  ],
  s_rank_re:[
    ['s_rank_re_1', 'עד הנמל? לפי המונה, חמישים. לפי מה שאני אספר בדרך, שווה מאתיים.', "To the port? By the meter, fifty. By what I'll tell on the way, it's worth two hundred.", { mood:.4 }],
    ['s_rank_re_2', 'היום ברגל. אנחנו בהפגנה. וגם ככה זה יותר מהר.', "Today on foot. We're on strike. And it's faster anyway.", { mood:.4 }],
  ],
  // ---------------------------------------------------------------- tenants, animals, climate, the railway
  s_tenants:[
    ['s_tenants_1', 'הדירה האחרונה שראיתי הייתה מקלחת עם מטבח. קראו לזה ״סטודיו״.', 'The last flat I saw was a shower with a kitchen. They called it a "studio".', { mood:.3 }],
    ['s_tenants_2', 'בעל הבית העלה באלף וחמש מאות, ושלח אימוג׳י של לב.', 'The landlord raised it by fifteen hundred, and sent a heart emoji.', { mood:.1 }],
    ['s_tenants_3', 'אנחנו חמישה שותפים. בבוקר יש תור למקלחת עם מספרים, כמו בדואר.', "We're five flatmates. In the morning there's a queue for the shower with numbers, like at the post office.", { mood:.4 }],
    ['s_tenants_4', 'פה לפחות אין עובש. יש יונים, אבל הן לא מבקשות ערבות.', "Here at least there's no mould. There are pigeons, but they don't ask for a guarantee.", { mood:.4 }],
    ['s_tenants_5', 'אמרו לי לוותר על האבוקדו. ויתרתי. עכשיו חסרים לי רק שלושה מיליון.', 'They told me to give up avocado. I did. Now I am only three million short.', { mood:.4 }],
  ],
  s_tenants_what:[
    ['s_tenants_what_1', 'על שכר דירה. כשהמיטה עולה יותר מהחלומות, קמים.', 'Rent. When the bed costs more than the dreams, one gets up.', { mood:.1 }],
    ['s_tenants_what_2', 'שיהיה אפשר לגור בעיר הזאת גם בלי לרשת אותה.', "That it's possible to live in this city without inheriting it.", { mood:.1 }],
  ],
  s_tenants_mega:[
    ['s_tenants_mega_1', 'מי פה עבר דירה השנה? ומי פעמיים? ומי עם ספה במדרגות?!', 'Who here moved this year? And who twice? And who with a sofa on the stairs?!', { shout:true, mood:.6 }],
    ['s_tenants_mega_2', 'אנחנו לא מבקשים וילה! אנחנו מבקשים חלון!', "We're not asking for a villa! We're asking for a window!", { shout:true, mood:.6 }],
    ['s_tenants_mega_3', 'הארגז הזה, חברים, מושכר! תיווך, חודשיים מראש, ובלי חיות!', 'This crate, friends, is to let! Agent\'s fee, two months in advance, and no pets!', { shout:true, mood:.6 }],
  ],
  s_camp:[
    ['s_camp_1', 'יום שביעי באוהל. השכן מהספסל כבר ביקש ממני לשמור על השקט.', "Seventh day in the tent. The neighbour on the bench has asked me to keep it down.", { mood:.4 }],
    ['s_camp_2', 'יש פה אוויר, אור, ותחבורה ציבורית. בעצם זו הדירה הכי טובה שהייתה לי.', "There's air, light and public transport here. It's actually the best flat I ever had.", { mood:.4 }],
    ['s_camp_3', 'אמא שלי מביאה מרק כל ערב. היא אומרת שגם היא מפגינה, בסיר.', "My mum brings soup every evening. She says she's demonstrating too, with a pot.", { mood:.4 }],
  ],
  s_camp_re:[
    ['s_camp_re_1', 'קוראים לו מרדכי. הוא היחיד פה עם חוזה ארוך טווח.', "His name is Mordechai. He's the only one here with a long-term contract.", { mood:.4 }],
    ['s_camp_re_2', 'רק קצת מים, הוא קקטוס. גם הוא התרגל להסתדר עם מעט.', "Just a little, he's a cactus. He too has learned to get by on little.", { mood:.4 }],
  ],
  s_animals:[
    ['s_animals_1', 'יש לי שני כלבים, שלושה חתולים, ובן זוג שמתלבט.', "I've got two dogs, three cats, and a partner who's having second thoughts.", { mood:.4 }],
    ['s_animals_2', 'אימצתי כלב בן שתים עשרה. הוא נוחר כמו משאית. אושר.', 'I adopted a dog of twelve. He snores like a lorry. Bliss.', { mood:.5 }],
    ['s_animals_3', 'לא למחוא כפיים חזק מדי, זה מלחיץ את השיצו.', "Don't clap too loudly, it upsets the shih tzu.", { mood:.4 }],
    ['s_animals_4', 'החתולים של הרחוב שלי מגיעים בשש בדיוק. הבן שלי לא.', "The cats of my street turn up at six sharp. My son doesn't.", { mood:.4 }],
  ],
  s_animals_what:[
    ['s_animals_what_1', 'על המכלאות המלאות, ועל קערת מים אחת ליד כל בניין.', 'The full shelters, and one bowl of water next to every building.', { mood:.2 }],
    ['s_animals_what_2', 'על מי שלא יכול לחתום בעצמו על העצומה.', "Those who can't sign the petition themselves.", { mood:.2 }],
  ],
  s_animals_mega:[
    ['s_animals_mega_1', 'מי שיש לו מקום בלב, שיבדוק אם יש לו גם מקום בסלון!', "Whoever has room in the heart, check whether there's room in the living room too!", { shout:true, mood:.6 }],
    ['s_animals_mega_2', 'הם לא יודעים להצביע! אבל הם זוכרים מי האכיל אותם!', "They can't vote! But they remember who fed them!", { shout:true, mood:.6 }],
  ],
  s_adopt:[
    ['s_adopt_1', 'זה בונו. מעורב. הוא חצי רועה וחצי שטיח.', "This is Bono. A mix. He's half shepherd and half carpet.", { mood:.5 }],
    ['s_adopt_2', 'את המשפחות אנחנו מראיינים. הכלבים מראיינים אותנו.', 'We interview the families. The dogs interview us.', { mood:.4 }],
  ],
  s_adopt_re:[
    ['s_adopt_re_1', 'זאת מלכה, בת תשע. היא לא רצה, היא מגיעה.', "This is Malka, she's nine. She doesn't run, she arrives.", { mood:.4 }],
    ['s_adopt_re_2', 'תסתכלו על העיניים האלה. טוב, עין אחת. אבל איזו עין.', 'Look at those eyes. All right, one eye. But what an eye.', { mood:.4 }],
  ],
  s_climate:[
    ['s_climate_1', 'כתבנו את השלטים על קרטון של פיצה. המסר ירוק, הקרטון עם זיתים.', 'We wrote the signs on pizza boxes. The message is green, the box is with olives.', { mood:.4 }],
    ['s_climate_2', 'באתי באופניים. גנבו לי אותם. עכשיו אני {הולך|הולכת} ברגל, עוד יותר ירוק.', "I came by bike. It got stolen. Now I walk, that's even greener.", { mood:.3 }],
    ['s_climate_3', 'עשרים ושש מעלות בדצמבר. כולם בים, רק אני בפאניקה.', "Twenty-six degrees in December. Everybody's at the beach, only I'm panicking.", { mood:.1 }],
    ['s_climate_4', 'שתלתי עץ במרפסת. בעל הבית ביקש ממנו שכר דירה.', 'I planted a tree on the balcony. The landlord asked it for rent.', { mood:.4 }],
  ],
  s_climate_what:[
    ['s_climate_what_1', 'צל ברחוב, שמש על הגגות, וים שנשאר במקום שבו הוא נמצא.', 'Shade in the street, sun on the roofs, and a sea that stays where it is.', { mood:.3 }],
    ['s_climate_what_2', 'על הקיץ. הוא מתחיל בפסח ונגמר בחנוכה, ומישהו צריך להגיד משהו.', 'The summer. It starts at Passover and ends at Hanukkah, and somebody has to say something.', { mood:.2 }],
  ],
  s_climate_mega:[
    ['s_climate_mega_1', 'מה אנחנו רוצים? צל! מתי אנחנו רוצים? לפני יולי!', 'What do we want? Shade! When do we want it? Before July!', { shout:true, mood:.7 }],
    ['s_climate_mega_2', 'אמרו לנו שזו בעיה של הנכדים! אז הנה, הנכדים הגיעו!', 'They told us it is a problem for the grandchildren! Well, here we are, the grandchildren!', { shout:true, mood:.6 }],
    ['s_climate_mega_3', 'מי שבא במזגן, שלום! מי שבא ברגל, מים שם בצד!', 'Whoever came with air conditioning, hello! Whoever came on foot, water is over there!', { shout:true, mood:.6 }],
  ],
  s_buckets:[
    ['s_buckets_1', 'התוף הזה ממוחזר מבר מצווה. הוא לא שכח כלום.', 'This drum is recycled from a bar mitzvah. It has forgotten nothing.', { mood:.5 }],
    ['s_buckets_2', 'ארבע פעימות ואז צל. לא, קודם צל ואז ארבע. מי סופר?', 'Four beats and then shade. No, first shade and then four. Who is counting?', { mood:.5 }],
  ],
  s_buckets_re:[
    ['s_buckets_re_1', 'על שתיים ועל ארבע! ככה! עכשיו לא להפסיק עד שיורד גשם.', "On two and on four! That's it! Now don't stop until it rains.", { mood:.6 }],
    ['s_buckets_re_2', 'יש קצב! מאיפה הבאתם את הידיים האלה?', "There's rhythm! Where did you get those hands?", { mood:.6 }],
  ],
  s_rail_for:[
    ['s_rail_for_1', 'אני מחכה לרכבת הזאת מאז הצבא. עכשיו הבן שלי משתחרר.', "I've been waiting for this train since the army. Now my son is being discharged.", { mood:.2 }],
    ['s_rail_for_2', 'גם כשבנו את תל אביב היה רעש. היה מי שאמר, תשאירו את החול.', 'When they built Tel Aviv there was noise too. Somebody said, leave the sand alone.', { mood:.3 }],
    ['s_rail_for_3', 'הורדתי את האפליקציה של הקו הסגול. היא אומרת ״בקרוב״ ומתנצלת.', 'I downloaded the app of the new line. It says "soon" and apologises.', { mood:.3 }],
  ],
  s_rail_for_what:[
    ['s_rail_for_what_1', 'שיסיימו. ואם לא מחר, שיגידו מתי, ושזה יהיה נכון.', 'That they finish it. And if not tomorrow, that they say when, and that it is true.', { mood:.2 }],
    ['s_rail_for_what_2', 'שאפשר יהיה להגיע לעבודה בלי לריב עם אף אחד על חניה.', 'That one can get to work without fighting anybody over a parking space.', { mood:.2 }],
  ],
  s_rail_for_mega:[
    ['s_rail_for_mega_1', 'הרכבת מאחרת בשלושים שנה! אנחנו מתנצלים בפני ציבור הנוסעים!', 'The train is thirty years late! We apologise to the passengers!', { shout:true, mood:.6 }],
    ['s_rail_for_mega_2', 'נא להתרחק מהמסילה! כן, אין עוד מסילה, אבל צריך להתאמן!', "Please stand clear of the rails! Yes, there are no rails yet, but one has to practise!", { shout:true, mood:.6 }],
  ],
  s_rail_re:[
    ['s_rail_re_1', 'הבאה? לפי הלוח, בעוד ארבע דקות ושש שנים.', 'The next one? According to the timetable, in four minutes and six years.', { mood:.4 }],
    ['s_rail_re_2', 'הקודמת לא הגיעה, אז הבאה היא בעצם הראשונה.', "The last one didn't come, so the next one is actually the first.", { mood:.4 }],
  ],
  s_rail_against:[
    ['s_rail_against_1', 'הקיר שלי רועד מחמש בבוקר. התמונה של סבתא כבר תלויה אצל השכן.', "My wall has been shaking since five in the morning. Grandma's picture hangs at the neighbour's by now.", { mood:.1 }],
    ['s_rail_against_2', 'אין לי כלום נגד רכבות. יש לי משהו נגד מקדח מתחת למיטה.', "I've nothing against trains. I've something against a drill under my bed.", { mood:.1 }],
    ['s_rail_against_3', 'הלקוחות שלי מגיעים עם קסדה. חשבתי לפתוח חנות קסדות.', 'My customers arrive with hard hats on. I thought of opening a hard hat shop.', { mood:.4 }],
  ],
  s_rail_against_what:[
    ['s_rail_against_what_1', 'שיחפרו ביום, מהר, ושיפצו את החנויות. רכבת כן, על הגב שלנו לא.', 'That they dig by day, quickly, and compensate the shops. The train yes, on our backs no.', { mood:.1 }],
    ['s_rail_against_what_2', 'על שינה. דבר קטן, של שמונה שעות.', 'Sleep. A small thing, of eight hours.', { mood:.2 }],
  ],
  s_rail_against_mega:[
    ['s_rail_against_mega_1', 'הקבלן אמר שזה ייגמר לפני החג! הוא לא אמר איזה חג!', "The contractor said it would be over before the holiday! He didn't say which holiday!", { shout:true, mood:.6 }],
    ['s_rail_against_mega_2', 'שכנים, אני אדבר קצר, כי בשעה תשע מתחיל הקומפרסור!', "Neighbours, I'll be brief, because the compressor starts at nine!", { shout:true, mood:.6 }],
  ],
  s_noise_re:[
    ['s_noise_re_1', 'בשתיים קדחו, בשלוש הפסיקו, ובארבע התווכחו למה הפסיקו.', 'At two they drilled, at three they stopped, and at four they argued why they had stopped.', { mood:.2 }],
    ['s_noise_re_2', 'חלמתי שיש רעידת אדמה. התעוררתי, ובאמת הייתה, עם שלט ״סליחה על ההפרעה״.', "I dreamt there was an earthquake. I woke up and there was one, with a sign \"sorry for the inconvenience\".", { mood:.3 }],
  ],
  s_party:[
    ['s_party_1', 'עשרים ושתיים שנה חיכיתי לערב הזה. בבית חיכו שאני אפסיק לחכות.', "Twenty-two years I've waited for this evening. At home they waited for me to stop waiting.", { mood:.7 }],
    ['s_party_2', 'השוער שלנו נוהג באוטובוס. היום הוא עצר את כולם, גם בלי תחנה.', 'Our goalkeeper drives a bus. Today he stopped everybody, even without a bus stop.', { mood:.7 }],
    ['s_party_3', 'ניצחנו אפס אפס. תשאלו את הקפטן, הוא מסביר את זה יפה.', 'We won nil-nil. Ask the captain, he explains it beautifully.', { mood:.7 }],
    ['s_party_4', 'ביציע היינו ארבעים. מחר יספרו על אלפיים, וכל אחד יישבע שהוא היה שם.', 'There were forty of us in the stand. Tomorrow they will speak of two thousand, and each will swear he was there.', { mood:.6 }],
    ['s_party_5', 'איבדתי את הקול בדקה השמינית. מאז אני {מעודד|מעודדת} עם הידיים.', 'I lost my voice in the eighth minute. Since then I cheer with my hands.', { mood:.7 }],
  ],
  s_party_what:[
    ['s_party_what_1', 'עלינו ליגה! כן, יש ליגה כזאת. כן, אנחנו בה.', "We went up a league! Yes, there is such a league. Yes, we're in it.", { mood:.8 }],
    ['s_party_what_2', 'הקבוצה של השכונה ניצחה. זה קורה פעם בדור, אז חוגגים עד הדור הבא.', 'The team of the neighbourhood won. It happens once in a generation, so we celebrate until the next one.', { mood:.8 }],
  ],
  s_party_mega:[
    ['s_party_mega_1', 'מי האמין בנו?! ... תודה על הכנות! עכשיו כולם לקפוץ!', 'Who believed in us?! ... Thank you for your honesty! Now everybody jump!', { shout:true, mood:.9 }],
    ['s_party_mega_2', 'הקפטן ביקש להודות לאמא שלו, לברך שלו, ולשופט שלא ראה!', "The captain wishes to thank his mother, his knee, and the referee who didn't see!", { shout:true, mood:.9 }],
    ['s_party_mega_3', 'מחר אימון בשש בבוקר! ... סתם! סתם! איזה פרצופים!', 'Tomorrow, training at six in the morning! ... Just kidding! Just kidding! What faces!', { shout:true, mood:.9 }],
  ],
  // ---------------------------------------------------------------- friends who lost each other in a fright, at the rally too
  p_lostmate:[
    ['p_lostmate_1', 'רגע, איפה כולם? ... הם היו פה לפני שנייה!', 'Wait, where is everybody? ... They were here a second ago!', { mood:.1 }],
    ['p_lostmate_2', 'עדי?! ... עדי! ... לא לזוז מאיפה שאתם!', 'Adi?! ... Adi! ... Stay where you are!', { shout:true, mood:.1 }],
    ['p_lostmate_3', 'אני ליד העמוד. ... איזה עמוד? יש פה מאה עמודים!', "I'm by the lamp post. ... Which one? There are a hundred of them here!", { mood:.1 }],
    ['p_lostmate_4', 'הלו? ... לא שומעים כלום! ... איפה אתם?', "Hello? ... I can't hear a thing! ... Where are you all?", { mood:.1 }],
    ['p_lostmate_5', 'החזקנו ידיים, ופתאום החזקתי יד של מישהו אחר.', "We were holding hands, and all of a sudden I was holding somebody else's.", { mood:.2 }],
    ['p_lostmate_6', 'גל! ... גל?! ... סליחה, חשבתי שזה גל.', 'Gal! ... Gal?! ... Sorry, I thought that was Gal.', { shout:true, mood:.1 }],
  ],
  p_found:[
    ['p_found_1', 'הנה <אתה|את>! חיפשתי אותך בכל הרחוב!', "There you are! I've looked for you all over the street!", { mood:.7 }],
    ['p_found_2', '<בוא|בואי> הנה! ... <אתה|את> בסדר?', 'Come here! ... Are you all right?', { mood:.6 }],
    ['p_found_3', 'בפעם הבאה קושרים שרוכים אחד לשני.', 'Next time we tie our laces together.', { mood:.6 }],
    ['p_found_4', 'התקשרתי אליך שבע פעמים! ... שבע!', 'I phoned you seven times! ... Seven!', { mood:.5 }],
    ['p_found_5', 'אל <תעשה|תעשי> לי את זה יותר. ... אף פעם.', "Don't you do that to me again. ... Ever.", { mood:.5 }],
    ['p_found_6', 'ספרתי אותנו, ויצא לי אחד פחות. ... עכשיו זה מסתדר.', 'I counted us and got one less. ... Now it adds up.', { mood:.7 }],
  ],
  p_found_yes:[
    ['p_found_yes_1', 'לא זזתי. ... טוב, זזתי. כולם זזו!', "I didn't move. ... All right, I moved. Everybody moved!", { mood:.6 }],
    ['p_found_yes_2', 'אני בסדר. ... הרגליים רועדות, אבל אני בסדר.', "I'm fine. ... My legs are shaking, but I'm fine.", { mood:.4 }],
    ['p_found_yes_3', 'הטלפון היה ביד, והיד רעדה. לא הצלחתי לענות.', "The phone was in my hand, and my hand was shaking. I couldn't answer.", { mood:.4 }],
    ['p_found_yes_4', 'איבדתי את השלט. ... לפחות מצאתי אותך.', "I lost the sign. ... At least I've found you.", { mood:.7 }],
    ['p_found_yes_5', 'בואו נעמוד רגע בצד. ... ביחד.', "Let's stand aside for a moment. ... Together.", { mood:.5 }],
    ['p_found_yes_6', 'צעקתי את השם שלך, וענו לי שלושה אנשים אחרים.', 'I shouted your name, and three other people answered.', { mood:.6 }],
  ],
  // ---------------------------------------------------------------- the silent row
  s_candles:[
    ['s_candles_1', 'אנחנו לא צועקים. מי שצריך לשמוע, שומע גם ככה.', "We don't shout. Whoever needs to hear, hears it anyway.", { mood:0 }],
    ['s_candles_2', 'כל נר הוא שם. את השמות קוראים בסוף, לאט.', 'Every candle is a name. We read the names at the end, slowly.', { mood:0 }],
    ['s_candles_3', 'אפשר פשוט לעמוד איתנו. לא צריך לדעת מה להגיד.', "You can simply stand with us. There's no need to know what to say.", { mood:0 }],
    ['s_candles_4', 'הרוח כיבתה אחד. תמיד יש מישהו שמדליק אותו מחדש.', 'The wind has blown one out. There is always somebody who lights it again.', { mood:0 }],
  ],
  s_candles_what:[
    ['s_candles_what_1', 'על נשים שהעזרה הגיעה אליהן מאוחר מדי. אנחנו מבקשים שתגיע בזמן.', 'For women whom help reached too late. We ask that it arrives in time.', { mood:0 }],
    ['s_candles_what_2', 'אם מישהי ביקשה פעם עזרה בשקט, שתדע ששמעו. בשביל זה אנחנו פה.', "If somebody ever asked for help quietly, let her know she was heard. That's why we're here.", { mood:0 }],
  ],
};
