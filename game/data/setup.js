// The Saturday afternoon on Kaplan (js/crowd/setup.js): when each part of the stage stands, who works where, what the crew says. Hours are parts of the time between SATURDAY.build (0) and SATURDAY.from (1), so .5 is about a quarter past four.
export const SITE = {
  at:{ yard:[.08, .66], floor:[.03, .20], frame:[.18, .52], cover:[.53, .66], mast:[.26, .74, .07], lamps:.50, screen:.56, skirt:.68, wingL:.70, wingR:.715, header:.73, lectern:.90, cloth:.66, glass:.80, test:.66, light:.62, check:.80, title:.86, edge:.80 },
  /** cases, drums and truss are unloaded here; cones with tape round the site */
  yard:{ at:[326.5,-57.6], cases:16, truss:9 },
  cones:[[318.5,-50.2],[318.5,-60],[318.5,-69],[327,-72.4],[336,-73.4],[343,-73.4]],
  cars:[{ type:'truck', at:[330.5,-52.4], yaw:Math.PI/2, k:[-1,.70], c:[.93,.93,.92] }, { type:'truck', at:[359.4,-64.4], yaw:0, k:[-1,9], stay:true, c:[.10,.12,.16] }, { type:'van', at:[339.5,-73.2], yaw:Math.PI/2, k:[.04,.76], c:[.05,.05,.055] }],
  /** job, place, hours; carry: from the lorry to the stage and back; mast: on the left or the right of the mast that is being built */
  crew:[
    { job:'carry', at:[325.9,-53.6], to:[340.2,-57.4], k:[0,.66], vest:true }, { job:'carry', at:[324.6,-58.9], to:[340.4,-61.6], k:[.02,.68] }, { job:'carry', at:[327.8,-59.0], to:[340.6,-66.2], k:[.04,.66] }, { job:'carry', at:[325.2,-55.2], to:[341.4,-53.4], k:[.06,.62] },
    { job:'fix', at:[341.0,-68.4], yaw:Math.PI/2, k:[.02,.70], vest:true }, { job:'fix', at:[341.2,-55.8], yaw:Math.PI/2, k:[.05,.72] }, { job:'fix', at:[347.0,-53.4], yaw:Math.PI, k:[.08,.60], vest:true },
    { job:'mast', mast:1, k:[.26,.80], vest:true }, { job:'mast', mast:-1, k:[.26,.80] },
    { job:'boss', at:[334.4,-62.6], yaw:Math.PI/2, k:[0,.84], vest:true }, { job:'sound', at:[331.8,-64.4], yaw:Math.PI/2, k:[.62,1.2] },
    { job:'cop', at:[-398.5,-67.5], yaw:-Math.PI/2, k:[0,.86] }, { job:'cop', at:[337.5,-46.6], yaw:Math.PI/2, k:[0,.86] },
  ],
  home:[372,-66], load:[['mi_case','chest',[0,-.12,.34]],['mi_speaker','chest',[0,-.12,.34]],['mi_speaker','chest',[0,-.12,.34]],['mi_box','chest',[0,-.10,.34]]],
  clips:{ fix:['repair','repair','work_mid','repair','look_up','fid_neck'], mast:['repair','look_up','repair','work_mid'], boss:['arms_crossed','point','phone_talk','look_up','arms_crossed'], sound:['phone_text','look_up','phone_text','think'], cop:['arms_crossed','guard_idle','fid_look_1'] },
  noise:['pipe_hit_1','pipe_hit_2','metal_clang','metal_drop_1','metal_drop_2','hit_metal_2'], tools:['site_1','site_2','site_3','site_4','hit_metal_1','hit_metal_3'],
  title:['הערב ב־19:00','Tonight at 19:00'], card:'בדיקה · מסך 4',
  say:{
    boss:[['שמאלה! עוד! עוד! סטופ! ... עכשיו טיפה ימינה.','Left! More! More! Stop! ... Now a touch to the right.'],['בשבת שעברה בנינו את אותה במה לצד השני. אותם ברגים בדיוק.','Last Saturday we built the same stage for the other side. The very same bolts.'],['בשש זה עומד. גם אם אני מחזיק את זה ביד.','At six it stands. Even if I have to hold it up myself.'],['מי לקח לי את מפתח שלוש־עשרה? אני סופר עד שלוש־עשרה.','Who took my thirteen spanner? I am counting to thirteen.'],['כל שבת סוגרים, בונים, מפרקים. סיזיפוס היה מבקש פה שעות נוספות.','Close, build, take down, every Saturday. Sisyphus would ask for overtime.']],
    carry:[['הבמה לא ימין ולא שמאל. היא פשוט כבדה.','The stage is neither right nor left. It is just heavy.'],['חם, כבד, זזים!','Hot, heavy, coming through!'],['אמרו לי "עבודה באירועים". לא אמרו שהאירוע הוא ארגז.','They told me "a job in events". Nobody said the event is a crate.'],['אם זה נופל לי על הרגל, אני מפגין לבד.','If this lands on my foot I hold a demonstration of my own.']],
    fix:[['תעביר לי את הבורג הזה. לא, את השני. לא, את השני השני.','Pass me that bolt. No, the other one. No, the other other one.'],['מחזיק? מחזיק. ... מחזיק?','Does it hold? It holds. ... Does it hold?'],['ראש! ... לא, הכול טוב, רק תזוז.','Heads up! ... No, all good, just move.'],['עוד שלוש שעות יעמוד פה מישהו ויגיד שהוא בנה את המדינה. אני בניתי את הבמה.','In three hours somebody will stand here and say he built the country. I built the stage.']],
    mast:[['המסך הזה רואה עד אבן גבירול. אבן גבירול פחות רואה אותו.','This screen can see as far as Ibn Gabirol. Ibn Gabirol sees it less.'],['שישה רמקולים לצד. השכנים כבר שלחו הודעה.','Six speakers a side. The neighbours have already sent a message.'],['תחזיק חזק, אני משחרר. ... סתם, סתם.','Hold tight, I am letting go. ... Only joking.']],
    sound:[['אחת, שתיים. אחת, שתיים. למה תמיד רק עד שתיים?','One, two. One, two. Why does it always stop at two?'],['יש פה זמזום. או שזה הרמקול או שזה המזגן של הקריה.','There is a hum. Either the speaker or the air conditioning of the Kirya.'],['הבס מרעיד לי את הקפה. מצוין, ככה זה צריך להיות.','The bass makes my coffee tremble. Perfect, that is how it should be.']],
    cop:[['קפלן סגור לרכב עד חצות. ברגל זה חופשי.','Kaplan is closed to cars until midnight. On foot you are free to go.'],['כל שבת אני פה. השלטים מתחלפים, החניה לא חוזרת.','I am here every Saturday. The signs change, the parking never comes back.'],['נסה דרך קרליבך. בהצלחה עם זה.','Try Carlebach. Good luck with that.']],
    away:[['היי! לרדת משם, אנחנו שמים פה רצפה!','Hey! Off there, we are laying a floor!'],['אתם עומדים בתוך הבמה. עוד לא התחלנו לנאום!','You are standing inside the stage. The speeches have not started yet!']],
    way:[['סליחה, סליחה, יש לי פה חצי במה בידיים!','Excuse me, excuse me, I have half a stage in my hands!'],['אפשר לעבור? זה לא נהיה קל יותר.','May I pass? This is not getting any lighter.']],
  },
};
