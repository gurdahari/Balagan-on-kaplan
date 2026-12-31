// What a gun does to a street: who notices it, what is shouted, how far it reaches. Numbers in metres and seconds. Nobody of the street shoots.
const L = (he, en) => ({ he, en });
/** see = how far a gun in the hand is noticed, aim = the same while it is raised, rate = notices per second close by and far away, word = how far a shout carries, shot = how far a shot is heard as danger,
 *  rally = metres from a rally at which a drawn gun ends the evening, metres of the warning, seconds until somebody has seen it,
 *  cover = share of those near a parked car who crouch behind it, shop = share of those near an open shop who run in, shutter = how far shops let their shutters down and for how long, road = how far the traffic stands or turns away and for how long */
export const FEAR = {
  rally:[100, 140, 1], see:26, aim:42, safe:90, rate:[5, 1.1], word:15, shot:78, cover:.45, shop:.55, reach:[9, 13], shutter:[52, 75], road:[46, 38], stay:[8, 15], forget:26 };
export const CRY = {
  gun:[L('אקדח!', 'A gun!'), L('יש פה אקדח!', 'There is a gun here!'), L('נשק! נשק!', 'Gun! Gun!'), L('אקדח! זוזו!', 'A gun! Move!'), L('כולם פנימה!', 'Everybody inside!')],
  shot:[L('יורים! לרצפה!', 'Shooting! Get down!'), L('לתוך החנות! מהר!', 'Into the shop! Quick!'), L('רוצו!', 'Run!'), L('זה לא זיקוקים!', 'Those are not fireworks!')],
  toy:[L('זה... זה מפלסטיק, נכון?', 'That... that is plastic, right?')],
  shop:[L('סוגרים! פנימה, פנימה!', 'We are closing! Inside, inside!')],
  after:[L('נגמר? ... אפשר לצאת?', 'Is it over? ... Can we come out?'), L('לא זזים מפה עד שיש ניידת.', 'Nobody moves from here until there is a police car.'), L('הלב שלי. ... הלב שלי.', 'My heart. ... My heart.')],
};
/** soldiers on leave and armed guards: they call out, take cover, aim, wait for the police and never shoot into a street with people */
export const GUARDS = {
  stop:[L('לא לזוז! לזרוק את הנשק!', 'Do not move! Drop the weapon!'), L('נשק על הרצפה! עכשיו!', 'Weapon on the ground! Now!')], cover:[L('כולם למטה! מאחורי הרכב!', 'Everybody down! Behind the car!'), L('לא יורים! יש פה אנשים!', 'No shooting! There are people here!')],
  well:[L('ידיים איפה שרואים אותן. המשטרה בדרך.', 'Hands where they can be seen. The police are on their way.')], gone:[L('נעלם. המשטרה על הקו.', 'Gone. The police are on the line.')],
};
/** what a witness says about the clothes: the same order as OUTFITS in data/home.js */
export const LOOK = [L('מעיל כחול־לבן', 'blue and white jacket'), L('חולצה שחורה', 'black shirt'), L('חולצה לבנה', 'white shirt'), L('חולצה כתומה ומשקפי שמש', 'orange shirt and sunglasses'), L('חולצה תכולה ומשקפיים', 'light blue shirt and glasses'), L('אימונית ירוקה ואוזניות', 'green tracksuit and headphones'), L('חולצה ורודה', 'pink shirt'), L('חולצת זית ותיק גב', 'olive shirt and a backpack')];
