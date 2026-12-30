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
    ['s_list_1', 'עשרים ושלושה. עשרים וארבעה. לא, אותך כבר ספרתי, אתה עם הכובע.', "Twenty-three. Twenty-four. No, I counted you already, you're the one with the hat.", { mood:.2 }],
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
};
