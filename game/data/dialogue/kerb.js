// At the kerb: somebody crosses at red, one of those who wait has an opinion (jay), and the other one has an answer (jay_back). Said to anybody, the hero too, so nobody is addressed as he or she.
export const LINES = {
  jay: [
    ['jay_01', 'אדום! זה האיש האדום! הוא לא עומד שם לקישוט!', "Red! That's the red man! He isn't standing there for decoration!", { mood:.6 }],
    ['jay_02', 'יש פה ילדים שמסתכלים! ... אין פה ילדים. אבל אם היו!', "There are children watching! ... There are no children. But if there were!", { mood:.5 }],
    ['jay_03', 'לאן ממהרים? לתאונה?', "What's the hurry? Late for an accident?", { mood:.5 }],
    ['jay_04', 'אני {עומד|עומדת} פה באדום כמו {טמבל|טמבלית}, ויש כאלה שפשוט חיים.', "I'm standing here at red like a fool, and some people simply live.", { mood:.4 }],
    ['jay_05', 'בברלין כבר היו קוראים למשטרה! ... בברלין גם אין חומוס, אז בסדר.', "In Berlin they'd have called the police by now! ... In Berlin there's no hummus either, so fine.", { mood:.3 }],
    ['jay_06', 'יש על זה קנס! ... אני לא {יודע|יודעת} כמה, אבל יש!', "There's a fine for that! ... I don't know how much, but there is!", { mood:.5 }],
    ['jay_07', 'עוד עשר שניות! מה כבר יכול לקרות בעשר שניות?! ... תאונה, למשל.', "Ten more seconds! What could possibly happen in ten seconds?! ... An accident, for example.", { mood:.5 }],
    ['jay_08', 'אמא שלי לימדה אותי לחכות לירוק. אמא שלי גם אף פעם לא הגיעה בזמן.', "My mother taught me to wait for green. My mother was also never on time.", { mood:.2 }],
    ['jay_09', 'יפה מאוד! כל הכבוד! ועכשיו בעיניים עצומות!', "Very nice! Well done! And now with your eyes closed!", { mood:.7, shout:true }],
    ['jay_10', 'רגע, אם כולם עוברים, גם אני {עובר|עוברת}? ... לא. {אני אדם|אני אישה} של עקרונות. ... עוד שנייה.', "Wait, if everybody crosses, do I cross too? ... No. I'm a person of principles. ... One more second.", { mood:.1 }],
  ],
  ride_gone: [ // a courier comes back, and what he rode is no longer there
    ['rdg_01', 'היי! ... היי! זה שלי! יש שם פד תאי חם בתיק!', "Hey! ... Hey! That's mine! There's hot pad thai in the bag!", { mood:.9, shout:true }],
    ['rdg_02', 'גנב! תפסו! ... לפחות תמסור את ההזמנה! קומה שלוש!', "Thief! Stop him! ... At least deliver the order! Third floor!", { mood:.95, shout:true }],
    ['rdg_03', 'לא. לא, לא, לא. ... חצי דקה! חצי דקה הייתי למעלה!', "No. No, no, no. ... Half a minute! I was upstairs for half a minute!", { mood:.9, shout:true }],
    ['rdg_04', 'מה אני {אומר|אומרת} ללקוח עכשיו? שהפיצה ברחה?!', "What do I tell the customer now? That the pizza ran away?!", { mood:.85, shout:true }],
    ['rdg_05', 'יש לי עוד ארבע שנים תשלומים על זה! ארבע!', "I've got four more years of payments on that! Four!", { mood:.95, shout:true }],
  ],
  jay_back: [
    ['jab_01', 'אין מכוניות! בשביל מי אני {עומד|עומדת}, בשביל הנורה?', "There are no cars! Who am I standing for, the light bulb?", { mood:.5 }],
    ['jab_02', 'כבר חיכיתי היום! בדואר!', "I've already done my waiting today! At the post office!", { mood:.5 }],
    ['jab_03', 'אדום זו המלצה!', "Red is a recommendation!", { mood:.4, shout:true }],
    ['jab_04', 'אני {עיוור|עיוורת} צבעים! ... היום.', "I'm colour-blind! ... Today.", { mood:.3 }],
    ['jab_05', 'אני כבר באמצע! מאוחר מדי לחרטות!', "I'm already halfway! Too late for regrets!", { mood:.4, shout:true }],
    ['jab_06', 'תגידו תודה שאני לא על קורקינט!', "Be glad I'm not on a scooter!", { mood:.5 }],
  ],
};
