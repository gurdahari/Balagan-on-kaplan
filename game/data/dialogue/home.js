// The hero at home, the neighbours behind their doors, whoever rings at the intercom. Format: docs/DIALOGUE.md; {a|b} = said by a man | a woman, <a|b> = said to a man | a woman.
const N = { who:['neighbour'] }, J = { who:['grandma'], sex:'f' }, F = { who:['customer'], sex:'f' }, V = { who:['passer'] }, D = { who:['delivery'] }, C = { who:['neighbour'], sex:'m' };
export const LINES = {
  // ------------------------------------------------------------------ coming home
  hm_in: [
    ['hmi_1', 'הבית. אותו בלגן, אבל שלי.', "Home. The same mess, but mine."],
    ['hmi_2', 'שלום בית. ... הבית לא עונה. מצוין.', "Hello, home. ... Home doesn't answer. Perfect."],
    ['hmi_3', 'שלוש קומות. מי צריך חדר כושר.', "Three floors. Who needs a gym."],
    ['hmi_4', 'נעליים בצד, טלפון בצד, עולם בצד.', "Shoes aside, phone aside, world aside."],
    ['hmi_5', 'ארבעים מטר עם אופי. ככה זה היה כתוב במודעה.', "Forty square metres with character. That's what the ad said."],
  ],
  hm_night: [
    ['hmn_1', 'כולם ישנים. גם אני, עוד שתי דקות.', "Everybody is asleep. Me too, in two minutes.", { hour:'night' }],
    ['hmn_2', 'בשקט, בשקט. ז׳קלין שומעת גרב נופלת.', "Quiet, quiet. Jacqueline can hear a sock drop.", { hour:'night' }],
    ['hmn_3', 'מזל שהספה מחכה. היא אף פעם לא שואלת איפה הייתי.', "Lucky the sofa waits. It never asks where I was.", { hour:'night' }],
  ],
  hm_rally: [
    ['hmr_1', 'גם בקומה שלוש עוד שומעים את התופים.', "Even on the third floor you still hear the drums."],
    ['hmr_2', 'חצי מהרחוב צעק ימינה, חצי שמאלה. עכשיו מים.', "Half the street shouted right, half left. Now water."],
    ['hmr_3', 'סגרו את הרחוב, פתחו לי את הראש.', "They closed the street and opened my headache."],
  ],
  hm_stairs: [
    ['hms_1', 'קומה ראשונה. קל.', "First floor. Easy."],
    ['hms_2', 'שנייה. פה המתווך אמר: ״עוד רגע״.', "Second. Here the agent said: \"almost there\"."],
    ['hms_3', 'שלישית. פה הבנתי למה הוא חיכה למטה.', "Third. Here I understood why he waited downstairs."],
  ],
  hm_dark: [
    ['hmd_1', 'שוב האור. מי קבע דקה אחת? אצן?', "The light again. Who chose one minute? A sprinter?"],
    ['hmd_2', 'חושך מצרים. איפה הכפתור הכתום הקטן.', "Pitch dark. Where is that little orange button."],
    ['hmd_3', 'ועד הבית חוסך בחשמל, אני חוסך בשיניים.', "The house committee saves on power, I save on teeth."],
    ['hmd_4', 'דקה. בדיוק כמה שלקח לי לחתום על החוזה.', "One minute. Exactly as long as it took me to sign the lease."],
    ['hmd_5', 'כפתור כתום, תשמור על עצמך. אתה היחיד שעובד פה.', "Orange button, take care. You're the only thing here that works."],
    ['hmd_6', 'קליק. גם הבניין אומר לי לילה טוב.', "Click. Even the building says good night to me."],
  ],
  // ------------------------------------------------------------------ things
  hm_mirror: [
    ['hmm_1', 'נראה עייף. זה הסגנון.', "Looks tired. That's the style."],
    ['hmm_2', 'שלום, יפה תואר. ... המראה לא מתווכחת.', "Hello, handsome. ... The mirror doesn't argue."],
    ['hmm_3', 'אם אני אחייך, זה נראה כמו בקשה להלוואה.', "If I smile it looks like I'm asking for a loan."],
    ['hmm_4', 'צריך תספורת. או כובע. כובע זה זול יותר.', "I need a haircut. Or a hat. A hat is cheaper."],
  ],
  hm_mirror_hurt: [
    ['hmh_1', 'אאוץ׳. מי זה, ולמה הוא נראה כמוני?', "Ouch. Who is that, and why does he look like me?"],
    ['hmh_2', 'קצת מים, קצת יוד, ולספר שזה מכדורסל.', "Some water, some iodine, and say it was basketball."],
  ],
  hm_fridge: [
    ['hmf_1', 'פותחים, מסתכלים, סוגרים. ופותחים שוב. אולי השתנה.', "Open, look, close. And open again. Maybe it changed."],
    ['hmf_2', 'הקוטג׳ הזה כבר ראה בחירות.', "This cottage cheese has lived through an election."],
    ['hmf_3', 'יש פה ארוחת ערב. היא פשוט עוד לא יודעת.', "There is a dinner in here. It just doesn't know yet."],
  ],
  hm_fridge_empty: [
    ['hme_1', 'חצי לימון, צנצנת זיתים ואור. האור יפה.', "Half a lemon, a jar of olives and a light. Nice light."],
    ['hme_2', 'ריק. אפילו ההד הלך לקנות.', "Empty. Even the echo went shopping."],
  ],
  hm_fill: [
    ['hml_1', 'מקרר מלא. עכשיו אני מבוגר אחראי. לשבוע.', "A full fridge. Now I'm a responsible adult. For a week."],
    ['hml_2', 'חלב בדלת, חומוס מקדימה, ירקות איפה ששוכחים אותם.', "Milk in the door, hummus in front, vegetables where one forgets them."],
  ],
  hm_coffee: [
    ['hmc_1', 'קפה בבית: שני שקלים. הנוף: חינם.', "Coffee at home: two shekels. The view: free."],
    ['hmc_2', 'שחור, חזק, ובלי לעמוד בתור מאחורי מישהו עם שלוש בקשות.', "Black, strong, and no queue behind somebody with three requests."],
    ['hmc_3', 'אה. עכשיו אפשר לדבר איתי.', "Ah. Now one can talk to me."],
  ],
  hm_cook: [
    ['hmk_1', 'שקשוקה זה לא מתכון. זה מצב רוח.', "Shakshuka is not a recipe. It's a mood."],
    ['hmk_2', 'בצל, עגבנייה, סבלנות. סבלנות אין. יש פלפל חריף.', "Onion, tomato, patience. No patience. There's hot pepper."],
  ],
  hm_burnt: [
    ['hmb_1', 'זה לא שרוף. זה מעושן. ... טוב, זה שרוף.', "It's not burnt. It's smoked. ... All right, it's burnt."],
    ['hmb_2', 'רציתי ארוחת ערב, יצאה אזעקת עשן.', "I wanted dinner and got a smoke alarm."],
  ],
  hm_guitar: [
    ['hmg_1', 'שלושה אקורדים. עם זה בונים קריירה.', "Three chords. Careers are built on that."],
    ['hmg_2', 'השיר הזה עוד לא גמור. כבר שלוש שנים.', "This song isn't finished yet. It's been three years."],
  ],
  hm_dry: [
    ['hmp_1', 'סליחה, סליחה. הייתי עסוק. לכם אין עבודה.', "Sorry, sorry. I was busy. You don't have a job."],
    ['hmp_2', 'הבזיליקום מסתכל עליי כמו אמא.', "The basil looks at me like my mother."],
  ],
  hm_wet: [
    ['hmw_1', 'שתו, שתו. בבית הזה לפחות מישהו שותה מים.', "Drink, drink. At least somebody in this house drinks water."],
  ],
  hm_window: [
    ['hmv_1', 'שלוש בלוק שלם מחפש חניה. עדיף מטלוויזיה.', "A whole block looking for parking. Better than television.", { hour:'day' }],
    ['hmv_2', 'העיר לא ישנה. יש לה קפה חינם או מה?', "The city doesn't sleep. Does it get free coffee or what?", { hour:'night' }],
    ['hmv_3', 'מאה ארבעים ושתיים. מגיע כשאני בבית, אף פעם לא כשאני בתחנה.', "Line one four two. Comes when I'm at home, never when I'm at the stop."],
    ['hmv_4', 'מפה כולם נראים קטנים וצודקים.', "From up here everybody looks small and right."],
  ],
  hm_rain: [
    ['hmx_1', 'גשם. חמש טיפות, והעיר עוצרת.', "Rain. Five drops, and the city stops."],
    ['hmx_2', 'הכביסה! ... הכביסה בחוץ!', "The washing! ... The washing is outside!"],
  ],
  hm_cold: [
    ['hmo_1', 'קר! קר! שכחתי את הדוד!', "Cold! Cold! I forgot the boiler!"],
    ['hmo_2', 'אהההה! ... התעוררתי. בזה זה טוב.', "Aaaah! ... I'm awake. It's good for that."],
  ],
  hm_hot: [
    ['hmq_1', 'מים חמים. כל השאר זה פרטים.', "Hot water. Everything else is details."],
    ['hmq_2', 'במקלחת אני תמיד צודק.', "In the shower I'm always right."],
  ],
  hm_sleep: [
    ['hmz_1', 'עוד פרק אחד. ... לא. לישון.', "One more episode. ... No. Sleep."],
    ['hmz_2', 'לילה טוב, תל אביב. תנסי בשקט.', "Good night, Tel Aviv. Try to be quiet.", { to:'f' }],
  ],
  hm_wake: [
    ['hmu_1', 'בוקר. משאית זבל, שיפוצים, ציפור. בסדר הזה.', "Morning. Rubbish truck, renovation, bird. In that order."],
    ['hmu_2', 'חלמתי שמצאתי חניה. לא רציתי לקום.', "I dreamt I found a parking space. I didn't want to get up."],
    ['hmu_3', 'מי משפץ בשבע? כולם. כולם משפצים בשבע.', "Who renovates at seven? Everybody. Everybody renovates at seven."],
  ],
  hm_nap: [
    ['hmy_1', 'רק עוצם עיניים. ... מה השעה?!', "Just closing my eyes. ... What time is it?!"],
  ],
  hm_clothes: [
    ['hma_1', 'כן. זה אומר: ״התאמצתי, אבל לא יותר מדי״.', "Yes. It says: \"I tried, but not too hard\"."],
    ['hma_2', 'גם זה שחור. וגם זה. מגוון.', "This is black too. And this. Variety."],
    ['hma_3', 'נקי. מגוהץ זה למשפחות.', "Clean. Ironed is for families."],
  ],
  hm_flat: [
    ['hmt_1', 'שני חדרים, שמונת אלפים, ״אווירה״. האווירה בפנים או בחוץ?', "Two rooms, eight thousand, \"atmosphere\". Is the atmosphere inside or outside?"],
    ['hmt_2', '״מתאים לזוג״. זוג נעליים.', "\"Suitable for a pair\". Of shoes."],
    ['hmt_3', 'טוב. נשארים. בעל הבית עוד לא יודע כמה הוא אהוב.', "Right. We stay. The landlord has no idea how loved he is."],
  ],
  hm_bill: [
    ['hmj_1', 'ארנונה, חשמל, מים. אוויר עוד חינם. בינתיים.', "Rates, power, water. Air is still free. For now."],
    ['hmj_2', 'שילמתי. מגיע לי עציץ.', "Paid. I deserve a plant."],
  ],
  hm_fine: [
    ['hmj_3', 'דוח. עם תמונה. דווקא יצאתי טוב.', "A fine. With a photo. I look good in it, actually."],
  ],
  hm_card: [
    ['hmj_4', 'מישהו כתב תודה. ביד. עם עט. ... תולה את זה על המקרר.', "Somebody wrote thank you. By hand. With a pen. ... This goes on the fridge."],
  ],
  hm_cat: [
    ['hmj_5', 'אתה לא גר פה. ... טוב, אתה גר פה.', "You don't live here. ... Fine, you live here.", { to:'m' }],
    ['hmj_6', 'שכר דירה: אפס. ציפיות: גבוהות. חתול.', "Rent: zero. Expectations: high. A cat."],
  ],
  hm_who: [
    ['hmj_7', 'כן? מי זה?', "Yes? Who is it?"],
    ['hmj_8', 'הלו? לדבר לחור, לא לשמיים.', "Hello? Talk into the hole, not to the sky."],
  ],
  hm_street: [
    ['hmj_9', 'האינטרקום: הפודקאסט הכי ותיק ברחוב.', "The intercom: the oldest podcast in the street."],
  ],
  // ------------------------------------------------------------------ the neighbour below and the others behind their doors
  nb_noise: [
    ['nbn_1', 'אחת־עשרה בלילה! פה לא היכל התרבות!', "Eleven at night! This is not a concert hall!", { ...J, mood:.8 }],
    ['nbn_2', 'אני שומעת הכול! גם את המחשבות!', "I hear everything! Your thoughts too!", { ...J, mood:.7 }],
    ['nbn_3', 'או שתנמיך, או שתלמד עוד אקורד!', "Either turn it down or learn another chord!", { ...J, mood:.7 }],
    ['nbn_4', 'מותק, החדשות אותן חדשות גם בשקט!', "Sweetie, the news is the same news when it's quiet!", { ...J, mood:.6 }],
  ],
  nb_door: [
    ['nbd_1', 'רגע, רגע! יש לי שניצל על האש!', "Wait, wait! I have a schnitzel on the fire!", { ...J }],
    ['nbd_2', 'זה מקומה שלוש? אכלת? לא אכלת. אני שומעת לפי הצעדים.', "Is that the third floor? Have you eaten? You haven't eaten. I can hear it in your steps.", { ...J }],
    ['nbd_3', 'אם זה בשביל הוועד, שילמתי! אם זה בשביל עוגה, יש!', "If it's for the committee, I've paid! If it's for cake, there is some!", { ...J }],
  ],
  nb_soup: [
    ['nbs_1', 'הבאתי מרק. לא בשבילך, בשביל המצפון שלי.', "I brought soup. Not for you, for my conscience.", { ...J }],
    ['nbs_2', 'סיר. להחזיר נקי. הקודם עוד אצלך משנה שעברה.', "A pot. Return it clean. You still have the last one from a year ago.", { ...J }],
  ],
  nb_quiet: [
    ['nbq_1', 'תודה על אתמול. שקט כזה לא שמעתי מאז שהמציאו שכנים.', "Thanks for yesterday. I haven't heard such quiet since neighbours were invented.", { ...J }],
  ],
  nb_smell: [
    ['nbs_3', 'מי שורף פה בצל?! ככה לא קוברים בצל!', "Who is burning onions here?! That's no way to treat an onion!", { ...J, mood:.7 }],
  ],
  nb_peled: [
    ['nbp_1', 'לא קונים כלום.', "We're not buying anything.", { ...N, sex:'m', mood:.5 }],
    ['nbp_2', 'אם זה בעניין המעלית, אני בעד, בתנאי שאני לא משלם.', "If it's about the lift, I'm in favour, as long as I don't pay.", { ...N, sex:'m' }],
  ],
  nb_doctor: [
    ['nba_1', 'אני רופאת שיניים. אם זה לא שיניים, זה לא דחוף.', "I'm a dentist. If it isn't teeth, it isn't urgent.", { ...N, sex:'f' }],
  ],
  nb_mates: [
    ['nbm_1', 'אם זה המשלוח, להשאיר ליד הדלת! אם זה בעל הבית, אנחנו לא פה!', "If it's the delivery, leave it by the door! If it's the landlord, we're not here!", { ...N, sex:'m' }],
    ['nbm_2', 'יש לך במקרה תמציות? ... קפה? ... כיסא?', "Do you have a tea bag by any chance? ... Coffee? ... A chair?", { ...N, sex:'f' }],
  ],
  nb_opposite: [
    ['nbo_1', 'לא לפתוח! החתול יוצא! ... יצא.', "Don't open! The cat gets out! ... He's out.", { ...N, sex:'f' }],
    ['nbo_2', 'קומה שלוש אחים. מי שמגיע לפה בחיים, משפחה.', "Third floor, brothers. Whoever gets up here alive is family.", { ...N, sex:'m' }],
  ],
  nb_top: [
    ['nbt_1', 'שקט, הילדה הגדולה לומדת לתואר שלישי!', "Quiet, my grown-up daughter is studying for a doctorate!", { ...N, sex:'f' }],
  ],
  // ------------------------------------------------------------------ the intercom
  ic_delivery: [
    ['icd_1', 'משלוח! סושי, שתי רביעיות. ... לא הזמנת? אז קומה כמה זה?', "Delivery! Sushi, two sets. ... You didn't order? So which floor is it?", { ...D, sex:'m' }],
    ['icd_2', '<אחי, תפתח|אחותי, תפתחי>, אני עם שלוש פיצות ובלי בלמים.', "Hey, open up, I've got three pizzas and no brakes.", { ...D, sex:'m' }],
  ],
  ic_committee: [
    ['icc_1', 'זה שמוליק מהוועד. לא באתי לבקש כסף. באתי להזכיר.', "It's Shmulik from the committee. I didn't come to ask for money. I came to remind you.", { ...C }],
    ['icc_2', 'שמוליק. חדר המדרגות לא מנקה את עצמו. ניסינו.', "Shmulik. The stairs don't clean themselves. We tried.", { ...C }],
  ],
  ic_friend: [
    ['icf_1', '<תפתח|תפתחי>, זאת אני. הבאתי בירה ושאלה.', "Open up, it's me. I brought beer and a question.", { ...F }],
    ['icf_2', 'אני למטה. אין חניה, אז אני כבר פה.', "I'm downstairs. There's no parking, so I'm here already.", { ...F }],
  ],
  ic_wrong: [
    ['icw_1', 'מיכל? ... לא מיכל? ... טוב, אם <תראה|תראי> את מיכל, <תגיד|תגידי> לה שסלחתי.', "Michal? ... Not Michal? ... Well, if you see Michal, tell her I forgive her.", { ...V, sex:'m' }],
    ['icw_2', 'סליחה, צלצלתי לא נכון. אבל קול יפה.', "Sorry, wrong bell. Nice voice though.", { ...V, sex:'f' }],
  ],
  ic_survey: [
    ['ics_1', 'סקר קצר, רבע שעה. בסולם מאחת עד עשר, כמה נמאס לך מסקרים?', "A short survey, a quarter of an hour. On a scale of one to ten, how tired are you of surveys?", { ...V, sex:'f' }],
  ],
  ic_flyer: [
    ['icy_1', 'רק לפתוח, אני שם פליירים. ... כן, אני יודע שכתוב ״לא״.', "Just open, I'm putting in flyers. ... Yes, I know it says \"no\".", { ...V, sex:'m' }],
  ],
  ic_scene: [
    ['icn_1', 'שלום, אולי לא תזכור אותי. עזרת לי ברחוב. רציתי להגיד תודה פנים אל פנים.', "Hello, you may not remember me. You helped me in the street. I wanted to say thank you in person.", { ...V }],
    ['icn_2', 'זה אני, מההוא בפינה. יצאנו שנינו קצת חמומים. באתי לגמור את זה בקפה.', "It's me, from that thing at the corner. We both got a bit heated. I came to end it with a coffee.", { ...V }],
  ],
  ic_thanks: [
    ['ict_1', 'מלך! עלית לי בנקודה!', "You legend! That's a point for you!", { ...V, sex:'m' }],
    ['ict_2', 'תודה, תודה. הבניין הזה בסדר.', "Thanks, thanks. This building is all right.", { ...V }],
  ],
  ic_no: [
    ['icz_1', 'טוב. לא נורא. יש עוד שמונה פעמונים.', "Fine. Never mind. There are eight more bells.", { ...V }],
  ],
  // ------------------------------------------------------------------ the friend comes up
  vf_hi: [
    ['vfh_1', 'שלוש קומות! בפעם הבאה ניפגש אצלי. גם שם אין מעלית, אבל זה שלך להתנשף.', "Three floors! Next time we meet at mine. No lift there either, but then you do the panting.", { ...F }],
    ['vfh_2', 'וואו, סידרת! ... לא? ... אז מה זה, האור?', "Wow, you tidied up! ... No? ... So what is it, the light?", { ...F }],
  ],
  vf_chat: [
    ['vfc_1', 'אתמול חיפשתי חניה שעה. בסוף מצאתי. ליד הבית שלי.', "I looked for parking for an hour yesterday. I found it in the end. Next to my own house.", { ...F }],
    ['vfc_2', 'הבוס שלי אמר ״אנחנו משפחה״. ... אז ביקשתי ממנו כסף.', "My boss said \"we are family\". ... So I asked him for money.", { ...F }],
    ['vfc_3', 'תשים משהו מצחיק. חדשות זה גם בסדר.', "Put on something funny. News is fine too.", { ...F }],
    ['vfc_4', 'ההורים שלי הצביעו הפוך ממני, והעוגה עדיין טעימה. מדינה מוזרה.', "My parents voted the opposite of me, and the cake is still good. Strange country.", { ...F }],
    ['vfc_5', 'יש לך משהו לאכול? ... למה פתחתי את המקרר. אני בסדר, אני בסדר.', "Got anything to eat? ... Why did I open that fridge. I'm fine, I'm fine.", { ...F }],
  ],
  vf_me: [
    ['vfm_1', 'שבי, שבי. הספה כבר מכירה אותך.', "Sit, sit. The sofa knows you by now.", { to:'f' }],
    ['vfm_2', 'רוצה קפה? יש שני סוגים: יש ואין.', "Want coffee? There are two kinds: there is and there isn't."],
    ['vfm_3', 'ככה זה. העיר יקרה, השיחה חינם.', "That's how it is. The city is expensive, talk is free."],
  ],
  vf_bye: [
    ['vfb_1', 'טוב, אני זזה. החניה שלי פגה לפני שעה.', "Right, I'm off. My parking ran out an hour ago.", { ...F }],
  ],
  vs_hi: [
    ['vsh_1', 'לא נעים לבוא בידיים ריקות, אז יש עוגיות. אמא שלי אפתה, אני רק הלכתי.', "One doesn't come empty-handed, so there are biscuits. My mother baked, I only walked.", { ...V }],
    ['vsh_2', 'אז... באתי לפה עם נאום. שכחתי אותו בקומה השנייה.', "So... I came with a speech. I lost it on the second floor.", { ...V }],
  ],
  vs_me: [
    ['vsm_1', 'בחייך, זה כלום. כל אחד היה עושה את זה.', "Come on, it's nothing. Anybody would have done it."],
    ['vsm_2', 'קומה שלישית ברגל בשביל תודה? עכשיו מגיעה לך תודה ממני.', "Three floors on foot for a thank you? Now you deserve one from me."],
  ],
  vc_hi: [
    ['vch_1', 'מאה עשרים לחודש. בשביל זה יש אור דקה שלמה. בלי הוועד היו עשרים שניות.', "One hundred and twenty a month. For that there's light for a whole minute. Without the committee it would be twenty seconds.", { ...C }],
  ],
  vc_paid: [
    ['vcp_1', 'יפה מאוד. אני רושם. בעט. זה מחייב.', "Very nice. I'm writing it down. In pen. That's binding.", { ...C }],
  ],
  vs_dark: [
    ['vsd_1', 'האור! ... תודה. למי אמרתי תודה?', "The light! ... Thanks. Who did I just thank?", { mood:.4 }],
    ['vsd_2', 'דקה אחת. המיקרוגל שלי נותן יותר.', "One minute. My microwave gives me more.", { mood:.4 }],
    ['vsd_3', 'אני {סופר|סופרת} מדרגות. ... שמונה. ... איפה הייתי?', "I'm counting stairs. ... Eight. ... Where was I?", { mood:.5 }],
  ],
  vc_no: [
    ['vcn_1', 'אין בעיה. אני אעבור שוב. אני תמיד עובר שוב.', "No problem. I'll come by again. I always come by again.", { ...C, mood:.5 }],
  ],
  vn_hi: [
    ['vnh_1', 'פתחת? יופי. תטעם. אם זה מלוח, זה מהדמעות של העדשים.', "You opened? Good. Taste. If it's salty, it's from the tears of the lentils.", { ...J }],
  ],
  vn_me: [
    ['vnm_1', 'ז׳קלין, אם היית מסעדה, היה תור עד הבימה.', "Jacqueline, if you were a restaurant there'd be a queue to Habima."],
  ],
};
