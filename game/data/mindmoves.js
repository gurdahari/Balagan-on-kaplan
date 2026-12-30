// How the deeds of data/minds.js look and sound in the running game, and who somebody is by his looks. Plain data for js/life/live.js.
// deed: [verb of data/life.js or '', motion, how, more kinds of lines]
//   verb = the engine of all actions does it (motion, things, consent); without one: walk there, motion, words
//   how: g = gesture above the legs · a = the whole body · l = whole body, again and again until the time is over · d = both together, face to face · h = arms held up as long as it takes
// Lines: do_<deed> (data/dialogue/deeds.js) and dm_<deed> (data/dialogue/minds.js) always come first
export const MOVES = {
  insult:['','talk_angry','g','fight_before'], shout:['','shout','g','l_call'], shove:['shove','shove','a','fight_before'], blow:['hit','jab_l','a','fight_during'], threat:['','point','g','say_threaten'], accuse:['','point','g'], blame:['','point','g'], splash:['','throw_low','a'], hurl:['','throw','a'],
  vent:['kick','kick_front','a','h_wet'], demand:['','talk_angry','g'], mimic:['mimic','talk_excited','g','say_tease'], tease:['','talk_excited','g','say_tease'], complain:['','talk_angry','g','l_complain'], leave:['','facepalm','g'], breakup:['','talk_angry','g'],
  hide:['','cower','a'], scream:['','ears','a'], cry:['','facepalm','l'], faint:['','','x'], help:['help','pickup','a','l_help'], heal:['','bandage','l','p_medic'], apology:['','hands_up','g','say_apologise l_sorry_yes'], pay:['','give','a'], confess:['','talk_neutral_2','g'], calm:['','stop_hand','g','say_calm'],
  defend:['','stop_hand','g'], gift:['','give','a','l_give'], lend:['','give','a','l_give'], comfort:['hug','hug','d','l_hug'], hug:['hug','hug','d','l_hug'], thanks:['','wave_2','g','say_thank l_thank'], forgive:['','talk_relaxed','g','l_sorry_yes'], refuse:['','stop_hand','g'],
  truce:['shake','handshake','d','l_shake'], compliment:['','talk_excited','g','say_compliment'], share:['','give','a','l_give'], returnit:['','give','a','l_return l_finder'], flirt:['','talk_neutral_2','g','say_flirt'], invite:['','talk_neutral_1','g'], accept:['','laugh_low','g','l_flirt_yes'], kiss:['','hug','d'], jealous:['','talk_angry','g'],
  laugh:['','laugh','g','l_see_weird'], laughoff:['','laugh','g'], joke:['','talk_excited','g','say_joke'], cheer:['','clap_1','l','l_applaud'], five:['five','high_five','d','l_five_yes'], dance:['','dance_neutral','l','l_dance'], sing:['','speech_calm','l'], play:['','','x'], film:['','film','h','l_see_film'], posing:['','selfie','a'], bet:['','handshake','a'], queueup:['','idle_waiting','l'],
  ask:['','talk_neutral_1','g'], tell:['','talk_excited','g','l_gossip'], gossip:['','talk_neutral_2','g','l_gossip'], advice:['','talk_neutral_1','g'], warn:['','point','g','l_warn'], report:['','phone_talk','h','l_police'], callin:['','phone_talk','h','fight_cousin'], callmum:['','phone_talk','h'],
  steal:['','pickup','a'], pocket:['pocket','use','a'], pickup:['','pickup','a'], chase:['','shout','g','fight_robbed'], sell:['','sell_call','g'], treat:['','give','a'], sendoff:['','stop_hand','g'], close:['','facepalm','a'], clean:['','sweep','l'], settle:['','stop_hand','g','pol_plain pol_tired'], arrest:['','cuffed','x','pol_arrest'], fine:['','phone_text','h','pol_inspector pol_fine'],
  honk:['','','c'], getout:['','','c','blocked'],
};
/** beginnings and what nobody wanted: what the one it happens to says */
export const OOPS = { spill:'dm_oops', bump:'dm_oops bump', roll:'dm_roll', topple:'dm_oops', fall:'dm_fall', lost:'', loose:'dm_loose', rain:'rain weather', broken:'dm_roll' };
/** things of data/minds.js -> [thing of data/life.js, colour] and what somebody visibly holds -> thing */
export const REAL = { coffee:'coffee', icecoffee:'icecoffee', juice:'icecoffee', water:'water', beer:'beer', sahlab:'coffee', pita:'pita', burekas:'pastry', sufganiya:'pastry', wallet:'wallet', phone:'phone', keys:'keys', bag:'bag', flowers:'bouquet', umbrella:'umbrella', book:'book', books:'book', clementines:'orange', papers:'leaflet', parcel:'bag', seeds:'leaflet', tissue:'leaflet', hat:'bag' };
export const HOLDS = { cup:'coffee', coffee_cup:'coffee', juice_cup:'juice', water_bottle:'water', beer_bottle:'beer', beer_green:'beer', pita:'pita', bun:'burekas', bag:'clementines', bouquet:'flowers', guitar:'guitar', book:'book', parcel:'parcel', box:'parcel', umbrella_open:'umbrella', umbrella_closed:'umbrella', phone:'phone', tote:'clementines', pastry:'burekas' };
/** what one sees people carry: thing of data/life.js, share by day, share in the evening */
export const CARRY = [['coffee', .15, .07], ['icecoffee', .06, .03], ['bag', .09, .06], ['pastry', .03, .02], ['pita', .03, .05], ['water', .04, .02], ['beer', 0, .08], ['bouquet', .025, .03], ['book', .02, .01]];
/** street objects that can be knocked over -> thing of data/minds.js */
export const STANDS = { escooters:'scooters', moto:'moped', ebike:'bikes', bikeshare:'bikes', bin:'bin', chairP:'chairs', chairA:'chairs', chairW:'chairs', menu:'board', planter:'plant' };

// ------------------------------------------------------------------ who is who
/** avatar -> what strangers call somebody who looks like this: Hebrew, English, gender of the piece of clothing; % = its colour */
export const FACES = {
  business_female_02:['האישה בחליפה %','the woman in the % suit','f'], business_male_04:['הקירח בחליפה %','the bald man in the % suit','f'], business_male_06:['הבחור בחולצה המכופתרת %','the young man in the % office shirt','f'], construction_male_07:['הפועל עם הקסדה','the builder in the helmet'], delivery_male_01:['השליח עם כובע הצמר','the courier in the woolly hat'],
  female_adult_01:['הבחורה בחולצה %','the young woman in the % shirt','f'], female_adult_04:['הבחורה בז׳קט %','the young woman in the % jacket','m'], female_adult_05:['הבחורה בבלייזר %','the young woman in the % blazer','m'], female_adult_06:['האישה בשמלה %','the woman in the long % dress','f'], female_adult_08:['הבחורה בסוודר %','the young woman in the % jumper','m'], female_adult_12:['הבחורה בקפוצ׳ון %','the young woman in the % hoodie','m'], female_adult_13:['האישה בווסט %','the woman in the % vest','m'], female_adult_15:['הבחורה בחצאית %','the young woman in the % skirt','f'], female_adult_17:['הבחורה בטישרט %','the young woman in the % T-shirt','f'],
  male_adult_01:['הבחור במכנסיים הקצרים','the young man in shorts'], male_adult_03:['האדון בז׳קט %','the gentleman in the % jacket','m'], male_adult_04:['המזוקן בקפוצ׳ון %','the bearded man in the % hoodie','m'], male_adult_05:['המזוקן בווסט %','the bearded man in the % vest','m'], male_adult_06:['הבחור בחולצה %','the young man in the % shirt','f'], male_adult_08:['האיש בחולצה המכופתרת %','the man in the % shirt','f'], male_adult_09:['הבחור בטישרט %','the young man in the % T-shirt','f'], male_adult_11:['הבחור בחולצה הפתוחה %','the young man in the open % shirt','f'], male_adult_12:['הבחור בז׳קט הג׳ינס','the young man in the denim jacket'], male_adult_14:['האיש המבוגר בחולצה %','the older man in the % shirt','f'], male_adult_16:['הבחור בסוודר %','the young man in the % jumper','m'], male_adult_17:['הבחור עם כובע המצחייה','the young man in the cap'], male_adult_18:['הבחור עם הקפוצ׳ון על הראש','the young man with his hood up'], male_adult_20:['הבחור בקפוצ׳ון %','the young man in the % hoodie','m'],
  medical_male_02:['הפרמדיק','the medic'], sports_male_04:['הרץ','the runner'],
};
/** which part somebody plays when his looks do not say it: [part, weight] */
export const PARTS = [['passer', 8],['student', 2.2],['techie', 2.4],['tourist', .9],['lover', 0],['barber', .4],['lawyer', .5],['influencer', .5],['neighbour', .9],['nurse', .3]];
/** how often a beginning by chance happens near the player, in seconds: [least, most], and how many stories can run at once by quality */
/** whoever sits at the wheel, by the vehicle: [he man|woman, en]; % = colour, and whether the word is feminine */
export const WHEELS = {
  sedan:['הנהג של המכונית %|הנהגת של המכונית %', 'the driver of the % car', 'f'], suv:['הנהג של הג׳יפ %|הנהגת של הג׳יפ %', 'the driver of the % jeep', 'm'], van:['הנהג של המסחרית %|הנהגת של המסחרית %', 'the driver of the % van', 'f'],
  ev:['הנהג של המכונית החשמלית %|הנהגת של המכונית החשמלית %', 'the driver of the % electric car', 'f'], sport:['הנהג של מכונית הספורט %|הנהגת של מכונית הספורט %', 'the driver of the % sports car', 'f'], pickup:['הנהג של הטנדר %|הנהגת של הטנדר %', 'the driver of the % pickup', 'm'],
  bus:['נהג האוטובוס|נהגת האוטובוס', 'the bus driver', ''], truck:['נהג המשאית|נהגת המשאית', 'the lorry driver', ''], sherut:['נהג מונית השירות|נהגת מונית השירות', 'the driver of the shared taxi', ''],
  scooter:['הרוכב על הקטנוע|הרוכבת על הקטנוע', 'the rider of the moped', ''], motorbike:['הרוכב על האופנוע|הרוכבת על האופנוע', 'the rider of the motorbike', ''],
};
export const PACE = { every:[10, 26], live:{ low:2, medium:3, high:3, ultra:4 }, far:[70, 160] };
/** what the player is asked when somebody wants something from him: [question, [[answer, kind, price], ...]] */
export const OFFERS = {
  demand:[['משלמים על הנזק?', 'Pay for the damage?'], [[['לשלם 50 ₪', 'Pay 50 shekels'], 'pay', 50], [['לסרב', 'Refuse'], 'refuse']]],
  invite:[['קפה?', 'Coffee?'], [[['למה לא', 'Why not'], 'accept'], [['אולי בפעם אחרת', 'Another time'], 'refuse']]],
  flirt:[['מה עונים?', 'What do you say?'], [[['לחייך בחזרה', 'Smile back'], 'accept'], [['לסרב בעדינות', 'Say no, kindly'], 'refuse']]],
  sell:[['לקנות?', 'Buy it?'], [[['לקנות ב־15 ₪', 'Buy it for 15 shekels'], 'pay', 15], [['לא, תודה', 'No, thanks'], 'refuse']]],
  bet:[['מתערבים?', 'Take the bet?'], [[['20 ₪, הולך', '20 shekels, you are on'], 'accept', 20], [['לא נכנסים לזה', 'Stay out of it'], 'refuse']]],
  apology:[['סולחים?', 'Forgive them?'], [[['הכול בסדר', 'It is all right'], 'forgive'], [['ממש לא', 'Not a chance'], 'refuse']]],
  hug:[['חיבוק?', 'A hug?'], [[['בשמחה', 'Gladly'], '+hug'], [['לא היום', 'Not today'], 'refuse']]],
  five:[['כיף?', 'High five?'], [[['כיף!', 'Up here!'], '+five'], [['לוותר', 'Pass'], 'refuse']]],
  truce:[['משלימים?', 'Make peace?'], [[['ללחוץ ידיים', 'Shake hands'], '+shake'], [['עוד לא', 'Not yet'], 'refuse']]],
  accuse:[['זה קרה בגללכם?', 'Was it you?'], [[['להודות', 'Own up'], 'confess'], [['להכחיש', 'Deny it'], 'refuse']]],
};
