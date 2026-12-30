// Hospital, police and arrest: every word and every number of it.
export const WORDS = {
  wasted:{ he:'הלך עליך', en:'DOWN AND OUT' }, busted:{ he:'עוכבת לחקירה', en:'TAKEN IN' }, icu:{ he:'איכילוב, מיון', en:'Ichilov, emergency room' }, station:{ he:'השתחררת בערבות', en:'Out on bail' }, low:{ he:'כדאי לאכול משהו. בכל קיוסק יש.', en:'Eat something. Every kiosk has food.' },
};
/** what the hospital takes: share of the purse, at least, at most */
export const BILL = { share:.12, min:140, max:2400 };
export const BILLS = [
  { he:'מיון באיכילוב: {n} ₪ השתתפות עצמית. בלי טופס 17 לא מדברים.', en:'Ichilov emergency room: ₪{n} co-payment. Nobody talks to you without Form 17.' },
  { he:'תפרו, חבשו, החתימו על שישה טפסים. {n} ₪.', en:'Stitched, bandaged, six forms signed. ₪{n}.' },
  { he:'ארבע שעות במסדרון ואקמול אחד. {n} ₪, כולל חניה.', en:'Four hours in the corridor and one paracetamol. ₪{n}, parking included.' },
  { he:'הרופאה אמרה לנוח. גם הארנק צריך לנוח: {n} ₪.', en:'The doctor says you need rest. So does your wallet: ₪{n}.' },
  { he:'האחות אמרה: ״שוב?״. {n} ₪.', en:'The nurse said: "You again?" ₪{n}.' },
];
export const BROKE = { he:'אין כסף בארנק? נרשם חוב. {n} ₪ בתשלומים.', en:'Nothing in your wallet? It goes on the tab: ₪{n} in instalments.' };
/** where one wakes up: x, z, direction */
export const PLACES = { hospital:[272, -862, -1.35] };
/** what the crew of the ambulance says */
export const CREW = {
  come:[{ he:'מד״א! לפנות מקום בבקשה!', en:'Ambulance! Make room, please!' }, { he:'זוזו רגע, תנו לעבוד!', en:'Step back, let us work!' }, { he:'מי ראה מה קרה פה?', en:'Who saw what happened here?' }],
  aid:[{ he:'שומעים אותי? לא לזוז.', en:'Can you hear me? Do not move.' }, { he:'יש דופק. חבישת לחץ, מהר.', en:'There is a pulse. Pressure bandage, quick.' }, { he:'איך קוראים לך? איזה יום היום?', en:'What is your name? What day is it?' }, { he:'נושמים איתי. יופי. עוד פעם.', en:'Breathe with me. Good. Once more.' }],
  dead:[{ he:'אין דופק. שעת מוות, תרשום.', en:'No pulse. Write down the time.' }, { he:'איחרנו. מצטערים.', en:'We were too late. We are sorry.' }],
  go:[{ he:'לאיכילוב. תודיע שאנחנו בדרך.', en:'To Ichilov. Tell them we are on our way.' }, { he:'על שלוש. אחת, שתיים...', en:'On three. One, two...' }],
};
