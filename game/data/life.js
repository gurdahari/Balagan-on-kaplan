// Plain data of the engine for all actions (docs/INTERACTIONS.md): what can be done, with what, and what it is called. Add or change rows, nothing else has to change.
// VERBS  id: v(Hebrew, English, on, { ... })
//   on, not     tags the target must have one of / none of, separated by blanks         kind, k, r  event that is sent: word (data/minds.js), strength 0..1, metres
//   rank, hot   how sensible it is for the player, 10..60; hot = { tag:rank }           d           reach in metres from the surface of the thing
//   clip, arms  motion of whoever does it (arms = only the upper body)                  at, s       seconds until it takes effect, seconds one is busy
//   say, ans    kinds of lines: what one says; [answer if welcome, answer if not]       like        how much it pleases the other one, -1..1
//   ask, duo    goodwill it needs, 0..1; duo = both do the motion together at this distance in metres
//   need        'hand' something in the hand, 'edible', 'nis:5' money                   who         'me' = only the player
const words = s => (s || '').split(' ').filter(Boolean);
const v = (he, en, on, o) => ({ he, en, rank:30, k:.1, r:8, d:1.5, s:1.4, ...o, on:words(on), not:words(o.not) });
const OUT = 'down dead flee fight asleep';                       // nobody chats with somebody in this state
export const VERBS = {
  // ---- people: words
  greet:v('להגיד שלום', 'Say hello', 'person', { not:OUT, ask:.24, kind:'greet', r:6, d:3, rank:42, s:1.6, clip:'wave_1', arms:1, say:'say_greet', ans:['l_greet_yes','l_greet_no'], like:.06 }),
  chat:v('לפטפט', 'Chat', 'person', { not:OUT, ask:.36, kind:'talk', r:6, d:2.6, rank:40, hot:{ known:46 }, s:4, clip:'talk_neutral_1', arms:1, say:'l_chat', ans:['l_chat_yes','l_chat_no'], like:.08 }),
  way:v('לשאול את הדרך', 'Ask the way', 'person', { not:OUT+' tourist', ask:.22, kind:'talk', r:6, d:2.6, rank:24, s:4, clip:'talk_neutral_1', arms:1, say:'say_ask_way', ans:['l_way_yes','l_way_no'] }),
  politics:v('לשאול מה דעתם על המצב', 'Ask what they think of it all', 'person', { not:OUT, ask:.42, kind:'talk', k:.2, r:7, d:2.6, rank:17, s:4, clip:'talk_neutral_2', arms:1, say:'say_ask_politics', ans:['l_politics','l_politics_no'] }),
  compliment:v('לפרגן', 'Say something nice', 'person', { not:OUT, ask:.28, kind:'compliment', k:.3, r:7, d:2.8, rank:34, s:2, clip:'talk_excited', arms:1, say:'say_compliment', ans:['l_compliment_yes','l_compliment_no'], like:.2 }),
  joke:v('לספר בדיחה', 'Tell a joke', 'person', { not:OUT, kind:'joke', k:.2, r:8, d:2.8, rank:30, s:3.4, clip:'talk_excited', arms:1, say:'say_joke', ans:['l_joke_yes','l_joke_no'], like:.12 }),
  flirt:v('להתחיל', 'Flirt', 'person', { not:OUT+' busy uniform no_flirt', ask:.82, kind:'flirt', k:.25, r:5, d:2.2, rank:22, s:2.4, clip:'talk_neutral_2', arms:1, say:'say_flirt', ans:['l_flirt_yes','l_flirt_no'] }),
  gossip:v('לרכל', 'Gossip', 'person', { not:OUT, kind:'gossip', k:.2, r:5, d:2, rank:21, s:3.4, clip:'talk_neutral_2', arms:1, say:'l_gossip', ans:['l_gossip_yes','l_gossip_no'], like:.05 }),
  apologise:v('להתנצל', 'Apologise', 'person', { not:'dead flee', ask:.18, kind:'apology', k:.3, r:6, d:3.2, rank:14, hot:{ angry:80 }, s:2, clip:'hands_up', arms:1, say:'say_apologise', ans:['l_sorry_yes','l_sorry_no'], like:.35 }),
  thank:v('להודות', 'Say thank you', 'person', { not:'dead flee asleep', kind:'thanks', k:.2, r:6, d:4, rank:12, hot:{ helped:76 }, clip:'wave_2', arms:1, say:'say_thank', ans:['l_thank','l_thank'], like:.12 }),
  calm:v('להרגיע', 'Calm down', 'angry fight', { not:'dead down asleep', ask:.30, kind:'calm', k:.4, r:9, d:3, rank:50, s:2.4, clip:'stop_hand', arms:1, say:'say_calm', ans:['l_calm_yes','l_calm_no'], like:.1 }),
  tease:v('לעקוץ', 'Tease', 'person', { not:OUT, kind:'tease', k:.25, r:7, d:3, rank:20, s:2, clip:'talk_excited', arms:1, say:'say_tease', ans:['l_tease_yes','l_tease_no'], like:-.06 }),
  insult:v('להעליב', 'Insult', 'person', { not:'dead asleep', kind:'insult', k:.45, r:9, d:6, rank:12, s:1.8, clip:'talk_angry', arms:1, say:'say_insult', ans:['l_insult_yes','l_insult_no'], like:-.4 }),
  threaten:v('לאיים', 'Threaten', 'person', { not:'dead asleep', kind:'threat', k:.7, r:10, d:3, rank:10, s:1.8, clip:'talk_angry', arms:1, say:'say_threaten', ans:['l_threat_yes','l_threat_no'], like:-.7 }),
  complain:v('להתלונן', 'Complain', 'person', { not:OUT, kind:'complain', k:.3, r:9, d:6, rank:14, hot:{ loud:44 }, s:2.4, clip:'talk_angry', arms:1, say:'l_complain', ans:['l_complain_yes','l_complain_no'], like:-.12 }),
  warn:v('להזהיר', 'Warn', 'person', { not:'dead asleep', kind:'warn', k:.35, r:14, d:14, rank:11, clip:'point', say:'l_warn', ans:['l_warn_yes','l_warn_no'], like:.05 }),
  wave:v('לנופף', 'Wave', 'person', { not:'dead down asleep', ask:.34, kind:'greet', k:.05, r:20, d:30, rank:13, clip:'wave_1', arms:1, ans:['l_wave_yes','l_wave_no'] }),
  call:v('לקרוא מרחוק', 'Call out', 'person', { not:'dead asleep', kind:'shout', k:.3, r:26, d:30, rank:12, clip:'shout', arms:1, say:'l_call', ans:['l_call_yes','l_call_no'] }),
  beg:v('לבקש מטבע', 'Ask for a coin', 'person', { not:OUT, ask:.66, kind:'beg', k:.15, r:5, d:2.4, rank:13, s:2.2, clip:'give', say:'l_beg', ans:['l_beg_yes','l_beg_no'], like:-.03 }),
  // ---- people: hands
  hug:v('לחבק', 'Hug', 'person', { not:OUT+' sit uniform no_hug', duo:.46, ask:.74, kind:'hug', k:.4, r:9, d:2, rank:26, hot:{ friend:44, sad:60 }, s:2.8, clip:'hug', say:'l_hug', ans:['l_hug_yes','l_hug_no'], like:.25 }),
  five:v('כיף!', 'High five', 'person', { not:OUT+' sit', duo:.80, ask:.40, kind:'five', k:.25, r:9, d:2, rank:33, s:1.3, clip:'high_five', at:.45, snd:'clap', ans:['l_five_yes','l_five_no'], like:.12 }),
  shake:v('ללחוץ יד', 'Shake hands', 'person', { not:OUT+' sit', duo:.85, ask:.34, kind:'greet', k:.15, r:5, d:2, rank:23, s:2.3, clip:'handshake', say:'l_shake', ans:['l_shake_yes','l_shake_no'], like:.08 }),
  dance:v('לרקוד יחד', 'Dance together', 'person', { not:OUT+' sit no_dance', duo:1.15, ask:.70, kind:'dance', k:.4, r:14, d:2.4, rank:25, hot:{ music:48 }, s:7, clip:'dance_neutral', say:'l_dance', ans:['l_dance_yes','l_dance_no'], like:.2 }),
  coin:v('לתת מטבע', 'Give a coin', 'person', { not:'dead flee fight me', ask:.30, kind:'gift', k:.35, r:7, d:1.9, rank:18, hot:{ musician:58, begging:86, rough:60 }, need:'nis:5', s:1.6, at:.7, clip:'give', snd:'coins', ans:['l_coin_yes','l_coin_no'], like:.25 }),
  give:v('לתת', 'Give', 'person', { not:'dead flee fight', ask:.20, kind:'gift', k:.45, r:7, d:1.9, rank:56, need:'hand', s:1.6, at:.7, clip:'give', say:'l_give', ans:['l_give_yes','l_give_no'], like:.3 }),
  photo:v('לצלם', 'Take a picture', 'person animal vehicle prop tree door shop wall spot thing', { ask:.46, kind:'film', k:.15, r:9, d:14, rank:19, s:1.9, at:.9, clip:'take_picture', snd:'camera_shutter', ans:['l_photo_yes','l_photo_no'] }),
  selfie:v('סלפי יחד', 'Selfie together', 'person', { not:OUT+' sit no_selfie', duo:.50, ask:.58, kind:'film', k:.2, r:8, d:2, rank:24, s:3, at:1.6, clip:'selfie', arms:1, snd:'camera_shutter', say:'l_selfie', ans:['l_selfie_yes','l_selfie_no'], like:.08 }),
  film:v('להסריט', 'Film', 'person', { not:'dead', ask:.60, kind:'film', k:.4, r:11, d:16, rank:12, hot:{ fight:52, music:30 }, s:5, clip:'film', arms:1, ans:['l_film_yes','l_film_no'], like:-.08 }),
  mimic:v('לחקות', 'Mimic', 'person', { not:OUT, kind:'mimic', k:.35, r:10, d:5, rank:20, s:3, ans:['l_mimic_yes','l_mimic_no'], like:-.08 }),
  follow:v('ללכת אחרי', 'Follow', 'person', { not:OUT+' sit chat', ask:.62, kind:'follow', k:.25, r:8, d:8, rank:15, s:1, who:'me', ans:['l_follow_yes','l_follow_no'], like:-.1 }),
  applaud:v('למחוא כפיים', 'Applaud', 'musician sport dancing', { not:'dead down', kind:'cheer', k:.3, r:14, d:12, rank:45, s:2.6, clip:'clap_1', arms:1, snd:'clap', ans:['l_applaud','l_applaud'], like:.18 }),
  pocket:v('לכייס', 'Pick a pocket', 'person', { not:'dead fight flee me uniform', kind:'theft', k:.6, r:12, d:1.3, rank:10, s:1, at:.5, clip:'use', ans:['l_pocket_yes','l_pocket_no'], like:-.8 }),
  shove:v('לדחוף', 'Shove', 'person', { not:'dead down asleep', kind:'shove', k:.5, r:14, d:1.5, rank:11, s:.8, at:.3, clip:'shove', ans:['l_shove_yes','l_shove_no'], like:-.5 }),
  trip:v('להכשיל', 'Trip up', 'person', { not:'dead down sit asleep', kind:'trip', k:.5, r:14, d:1.4, rank:10, s:.9, at:.35, clip:'kick_low', ans:['l_shove_yes','l_shove_no'], like:-.6 }),
  hit:v('להרביץ', 'Hit', 'person', { not:'dead asleep', kind:'blow', k:.8, r:18, d:2, rank:10, hot:{ fight:40 }, s:.9, clip:'jab_l', like:-1 }),
  // ---- people who need something
  help:v('לעזור לקום', 'Help up', 'down', { not:'dead', kind:'help', k:.7, r:14, d:1.7, rank:92, s:2, at:.8, clip:'pickup', say:'l_help', ans:['l_help_yes','l_help_yes'], like:.6 }),
  ambulance:v('להזמין אמבולנס', 'Call an ambulance', 'down hurt', { kind:'report', k:.6, r:12, d:14, rank:70, s:4, clip:'phone_talk', arms:1, say:'l_ambulance' }),
  wake:v('להעיר', 'Wake up', 'asleep', { ask:.52, kind:'wake', k:.25, r:6, d:1.8, rank:55, s:2, at:.8, clip:'use', say:'l_wake', ans:['l_wake_yes','l_wake_no'], like:-.1 }),
  police:v('לקרוא למשטרה', 'Call the police', 'person', { not:'me uniform', kind:'report', k:.6, r:12, d:26, rank:10, hot:{ fight:46, thief:60 }, s:4, clip:'phone_talk', arms:1, say:'l_police', like:-.3 }),
  // ---- animals
  pet:v('ללטף', 'Pet', 'animal', { kind:'pet', k:.2, r:7, d:1.4, rank:60, s:2.8, clip:'pet', say:'l_pet' }),
  feed:v('להאכיל', 'Feed', 'animal', { kind:'feed', k:.3, r:8, d:2.4, rank:70, need:'food', s:2, at:.7, clip:'pickup', say:'l_feed' }),
  come:v('לקרוא אליי', 'Call over', 'animal', { kind:'whistle', k:.2, r:14, d:18, rank:35, s:1.6, clip:'whistle', arms:1, say:'l_come' }),
  play:v('לשחק', 'Play', 'animal', { not:'bird', kind:'pet', k:.3, r:10, d:3, rank:40, s:3, clip:'crouch_idle', say:'l_play' }),
  talkto:v('לדבר איתו', 'Talk to it', 'animal', { kind:'weird', k:.1, r:6, d:3, rank:30, s:2.4, clip:'talk_neutral_1', arms:1, say:'l_talkto' }),
  shoo:v('לגרש', 'Shoo away', 'animal', { kind:'shoo', k:.25, r:9, d:4, rank:14, s:1.2, clip:'wave_2', arms:1, say:'l_shoo' }),
  // ---- vehicles
  peek:v('להציץ פנימה', 'Look inside', 'car', { not:'moving mine', kind:'weird', r:7, d:1, rank:30, s:1.8, clip:'crouch_idle', say:'l_peek' }),
  knock:v('לדפוק', 'Knock', 'driver door shut shelter cabinet wc wall', { not:'moving', kind:'noise', k:.2, r:9, d:1.4, rank:40, hot:{ wall:16, cabinet:22 }, s:1.2, at:.35, clip:'use', snd:'knock', say:'l_knock' }),
  write:v('לכתוב על האבק', 'Write in the dust', 'dusty', { not:'moving', kind:'weird', k:.25, d:1, rank:44, s:2.4, clip:'use', say:'l_write' }),
  rock:v('לנענע', 'Shake it', 'car tree sign', { not:'moving', kind:'noise', k:.3, r:12, d:1.1, rank:18, hot:{ tree:34 }, s:1.8, at:.8, clip:'push' }),
  siton:v('לשבת על מכסה המנוע', 'Sit on the bonnet', 'car', { not:'moving bus truck van', kind:'sit', k:.2, d:1.2, rank:20, s:1, who:'me' }),
  note:v('לשים פתק על השמשה', 'Leave a note', 'car', { not:'moving driver', kind:'litter', r:5, d:1.1, rank:16, s:1.3, at:.6, clip:'use', say:'l_note' }),
  lift:v('לבקש טרמפ', 'Ask for a lift', 'driver', { not:'moving bus uniform', ask:1.4, kind:'talk', k:.15, r:7, d:2, rank:30, s:2.4, clip:'point', say:'l_lift', ans:['l_lift_yes','l_lift_no'] }),
  // ---- street objects, houses, trees
  kick:v('לבעוט', 'Kick', 'vehicle prop tree door shop wall thing', { not:'moving', kind:'kick', k:.4, r:12, d:1.2, rank:14, s:.9, at:.35, clip:'kick_front', snd:'kick' }),
  sit:v('לשבת', 'Sit down', 'seat', { not:'fallen taken', kind:'sit', k:.05, r:5, d:1.4, rank:58, s:1 }),
  lie:v('לשכב', 'Lie down', 'bench', { not:'fallen taken', kind:'weird', k:.15, d:1.4, rank:20, s:1, who:'me' }),
  lean:v('להישען', 'Lean on it', 'lean wall tree door', { not:'fallen', d:1, rank:22, hot:{ wall:30 }, s:4, clip:'lean_wall' }),
  topple:v('להפיל', 'Push over', 'light', { not:'fallen thing', kind:'spill', k:.4, r:14, d:1.2, rank:15, s:1, at:.4, clip:'shove', snd:'thud' }),
  tidy:v('להרים ולסדר', 'Pick up and tidy', 'fallen mess', { not:'person', kind:'tidy', k:.35, r:12, d:1.8, rank:68, s:2, at:.9, clip:'pickup', say:'l_tidy' }),
  clean:v('לנקות', 'Clean', 'painted dusty wet', { not:'moving', kind:'clean', k:.3, r:10, d:1.4, rank:36, hot:{ dusty:20 }, s:3, clip:'use', say:'l_clean' }),
  rummage:v('לחטט', 'Rummage', 'bin', { not:'fallen', kind:'weird', k:.25, r:9, d:1.2, rank:34, s:2.2, at:1.2, clip:'pickup', snd:'paper' }),
  bin:v('לזרוק לפח', 'Throw away', 'bin', { not:'fallen', kind:'tidy', r:5, d:1.6, rank:74, need:'hand', s:1.1, at:.5, clip:'throw_low', snd:'thud', say:'l_bin' }),
  drink:v('לשתות', 'Drink', 'water', { kind:'drink', r:5, d:1.2, rank:60, s:2.4, at:1, clip:'crouch_idle', snd:'water', say:'l_drink' }),
  splash:v('להשפריץ', 'Splash', 'water', { kind:'weird', k:.3, r:9, d:1.3, rank:18, s:1.2, at:.4, clip:'throw_low', snd:'water' }),
  read:v('לקרוא', 'Read', 'read', { d:2, rank:58, s:2.6, clip:'idle_look_around' }),
  tear:v('לתלוש פתק', 'Tear off a strip', 'notes', { d:1.3, rank:26, s:1.2, at:.5, clip:'use', snd:'paper' }),
  scribble:v('להוסיף הערה', 'Add a remark', 'notes', { kind:'weird', r:5, d:1.3, rank:24, s:2.4, clip:'use', say:'l_scribble' }),
  ring:v('לצלצל באינטרקום', 'Ring the intercom', 'door', { kind:'ring', k:.2, d:1.7, rank:52, s:2, at:.4, clip:'use', snd:'buzz' }),
  names:v('לקרוא את השמות', 'Read the names', 'door', { d:1.7, rank:28, s:2, say:'l_names' }),
  listen:v('להקשיב', 'Listen', 'door wall shut shelter tree cabinet', { kind:'weird', k:.12, r:7, d:1.2, rank:24, s:2.6, clip:'lean_wall' }),
  window:v('להסתכל בחלון הראווה', 'Look in the window', 'shop', { d:2.2, rank:46, s:2, say:'l_window' }),
  buy:v('לקנות משהו', 'Buy something', 'sells', { not:'shut', kind:'buy', k:.12, r:4, d:2.4, rank:52, s:.6, arms:1 }),
  steal:v('לסחוב משהו', 'Swipe something', 'sells', { not:'shut', kind:'theft', k:.5, r:14, d:2.1, rank:9, s:1.1, at:.5, clip:'use' }),
  price:v('לשאול כמה זה עולה', 'Ask what it costs', 'shop', { not:'shut', d:2.4, rank:38, s:2.4, clip:'talk_neutral_1', arms:1, say:'l_price' }),
  climb:v('לטפס', 'Climb', 'climb', { not:'fallen', kind:'climb', k:.35, r:14, d:1.1, rank:21, s:2.2, at:1, clip:'climb_up' }),
  hugit:v('לחבק', 'Hug it', 'tree lean wall car', { not:'moving fallen', kind:'weird', k:.3, r:11, d:1, rank:17, hot:{ tree:42 }, s:2.8, clip:'hug', say:'l_hugit' }),
  smell:v('להריח', 'Smell', 'flower food tree plant', { d:1.4, rank:32, s:2, clip:'crouch_idle', say:'l_smell' }),
  pick:v('לקטוף', 'Pick one', 'flower fruit', { not:'picked thing', kind:'theft', k:.1, d:1.4, rank:36, s:1.4, at:.8, clip:'pickup', say:'l_pick' }),
  pullups:v('מתח', 'Pull-ups', 'gym', { kind:'weird', k:.15, r:10, d:2.4, rank:60, s:4, clip:'cheer_2', say:'l_pullups' }),
  warm:v('להתחמם', 'Warm your hands', 'hot', { d:1.6, rank:44, s:3, clip:'hands_up', arms:1, say:'l_warm' }),
  waitbus:v('לחכות לאוטובוס', 'Wait for the bus', 'bus_stop', { d:2.4, rank:40, s:3, clip:'idle_waiting', say:'l_waitbus' }),
  press:v('ללחוץ על הכפתור', 'Press the button', 'button', { d:1.4, rank:60, s:1, at:.4, clip:'use', snd:'ui_click', say:'l_press' }),
  cash:v('למשוך כסף', 'Take out cash', 'atm', { d:1.4, rank:60, s:3, at:1.6, clip:'use', snd:'cash_register', say:'l_cash' }),
  throwat:v('לזרוק על זה את מה שביד', 'Throw what you hold at it', 'person vehicle shop wall prop door', { not:'dead asleep', kind:'blow', k:.45, r:16, d:9, rank:9, need:'hand', s:1.1, at:.45, clip:'throw', ans:['l_shove_yes','l_shove_no'], like:-.5 }),
  greetit:v('לדבר אליו', 'Talk to it', 'prop tree wall vehicle thing', { not:'driver moving', kind:'weird', k:.15, r:7, d:1.8, rank:13, s:2.6, clip:'talk_neutral_1', arms:1, say:'l_greetit' }),
  look:v('להסתכל מקרוב', 'Take a closer look', 'person animal vehicle prop tree door shop wall spot thing', { d:6, rank:16, s:1.6 }),
  // ---- loose things
  pickup:v('להרים', 'Pick up', 'thing', { not:'heavy', kind:'found', k:.15, r:7, d:1.7, rank:72, s:1.4, at:.7, clip:'pickup' }),
  // ---- alone, or with what one holds
  consume:v('לאכול ולשתות', 'Eat and drink', 'self', { kind:'food', k:.05, r:4, d:99, rank:50, need:'edible', s:3 }),
  drop:v('להניח על הרצפה', 'Put it down', 'self', { kind:'litter', k:.15, r:7, d:99, rank:20, need:'hand', s:1.2, at:.6, clip:'pickup' }),
  toss:v('לזרוק הצידה', 'Toss it away', 'self', { kind:'litter', k:.35, r:12, d:99, rank:18, need:'hand', s:1.2, at:.45, clip:'throw' }),
  whistle:v('לשרוק', 'Whistle', 'self', { kind:'whistle', k:.35, r:26, d:99, rank:40, s:1.8, clip:'whistle', arms:1, snd:'whistle' }),
  shout:v('לצעוק...', 'Shout ...', 'self', { kind:'shout', k:.5, r:34, d:99, rank:36, s:1.8, clip:'shout', arms:1 }),
  sing:v('לשיר', 'Sing', 'self', { kind:'music', k:.3, r:18, d:99, rank:30, s:5, clip:'speech_calm', say:'l_sing' }),
  dancealone:v('לרקוד', 'Dance', 'self', { kind:'dance', k:.35, r:16, d:99, rank:34, s:7, clip:'dance_cool' }),
  clapalone:v('למחוא כפיים', 'Clap', 'self', { kind:'noise', k:.2, r:16, d:99, rank:26, s:2.4, clip:'clap_1', arms:1, snd:'clap' }),
  pointup:v('להצביע למעלה', 'Point at the sky', 'self', { kind:'point', k:.4, r:14, d:99, rank:32, s:2.6, clip:'point', say:'l_pointup' }),
  stretch:v('להתמתח', 'Stretch', 'self', { d:99, rank:24, s:3, clip:'cheer_3', say:'l_stretch' }),
  selfie1:v('סלפי', 'Selfie', 'self', { kind:'film', k:.05, r:6, d:99, rank:25, s:3, at:1.6, clip:'selfie', arms:1, snd:'camera_shutter', say:'l_selfie1' }),
  ground:v('לשבת על הרצפה', 'Sit on the ground', 'self', { kind:'sit', k:.15, r:9, d:99, rank:22, s:1, who:'me' }),
  liedown:v('לשכב על הרצפה', 'Lie on the ground', 'self', { kind:'weird', k:.4, r:14, d:99, rank:15, s:1, who:'me' }),
  think:v('לחשוב בקול', 'Think aloud', 'self', { d:99, rank:23, s:2.4, say:'h_idle', who:'me' }),
};
for (const id in VERBS) VERBS[id].id = id;
/** what the player most likely wants to do after somebody did this to them: kind of event -> verb */
/** after an answer: what one would say next */
export const NEXT = { greet:'chat', talk:'chat', joke:'chat', hug:'chat', five:'chat', gift:'chat', compliment:'chat', way:'thank', insult:'apologise', tease:'apologise', mimic:'apologise', threat:'apologise', shove:'apologise', complain:'thank', film:'thank' };
export const REPLIES = { greet:'greet', talk:'chat', beg:'coin', five:'five', hug:'hug', dance:'dance', compliment:'thank', gift:'thank', help:'thank', insult:'insult', tease:'joke', threat:'calm', shove:'shove', complain:'apologise', joke:'chat', film:'photo', flirt:'chat', warn:'thank', apology:'thank', cheer:'thank', return:'thank' };
/** groups of the wheel when more than eight things are possible: Hebrew, English, verbs */
export const CATS = {
  talk:['לדבר', 'Talk', 'greet chat way politics compliment joke flirt gossip apologise thank calm complain warn beg talkto greetit call lift price ambulance police'],
  hands:['ידיים', 'Hands', 'hug five shake dance coin give applaud help wake pet feed play come shoo sit lie lean climb hugit rock siton knock ring buy tidy clean pickup pick rummage'],
  nasty:['להציק', 'Be a pain', 'tease insult threaten mimic follow pocket steal shove trip hit throwat kick topple splash'],
  see:['להסתכל', 'Look', 'look photo selfie film wave peek read tear scribble names listen window smell note write'],
};
/** what one can shout: Hebrew, English, what it does */
export const SHOUTS = [['יעל!', 'Yael!', 'name_f'], ['אבי!', 'Avi!', 'name_m'], ['חינם! הכול חינם!', 'For free! All of it, for free!', 'free'], ['משטרה!', 'Police!', 'police'], ['סליחה, אפשר לשאול משהו את כל הרחוב?', 'Excuse me, may I ask the whole street something?', 'ask'], ['שקט!', 'Quiet!', 'quiet'], ['גול!!!', 'Goal!!!', 'sport'], ['אני אוהב את העיר הזאת!', 'I love this city!', 'love']];

const p = (he, en, tags, best) => ({ he, en, tags, best });
/** street objects by the name of their kind in world/props.js and world/dining.js: name, tags, what E does */
export const PROPS = {
  bench:p('ספסל', 'Bench', 'seat bench wood lean', 'sit'), bin:p('פח', 'Litter bin', 'bin light metal', 'rummage'), hydrant:p('ברז כיבוי', 'Hydrant', 'metal low lean', 'look'), bollard:p('עמודון', 'Bollard', 'metal low', 'look'), lamp:p('עמוד תאורה', 'Street lamp', 'metal pole lean electric climb', 'lean'), lamp2:p('פנס רחוב', 'Lamp', 'metal pole lean electric', 'lean'), lampH:p('עמוד תאורה גבוה', 'Tall lamp', 'metal pole lean electric', 'look'), pole:p('עמוד חשמל', 'Electricity pole', 'wood pole lean electric notes read', 'read'),
  planter:p('אדנית', 'Planter', 'plant flower seat', 'smell'), bikerack:p('מתקן אופניים', 'Bike rack', 'metal bikes', 'look'), busflag:p('תחנת אוטובוס', 'Bus stop', 'metal bus_stop read', 'read'), busstop:p('תחנת אוטובוס', 'Bus shelter', 'glass bus_stop seat read', 'sit'), board:p('לוח מודעות', 'Notice board', 'notes read glass', 'read'), recycling:p('מתקן מיחזור', 'Recycling bin', 'bin metal', 'rummage'), greenbin:p('פח ירוק', 'Wheelie bin', 'bin metal cat_home', 'rummage'), cage:p('כלוב מיחזור', 'Bottle cage', 'bin metal', 'rummage'),
  cabinet:p('ארון תקשורת', 'Telecom cabinet', 'cabinet metal electric lean', 'knock'), news:p('דוכן עיתונים', 'Newsstand', 'read', 'read'), atm:p('כספומט', 'Cash machine', 'atm electric', 'cash'), wc:p('שירותים ציבוריים', 'Public toilet', 'wc', 'knock'), shelter:p('מקלט ציבורי', 'Public shelter', 'shelter concrete lean', 'listen'), gym:p('מתקני כושר', 'Outdoor gym', 'gym metal climb', 'pullups'), playground:p('מתקני שעשועים', 'Playground', 'climb seat', 'sit'), fountain:p('ברזייה', 'Drinking fountain', 'water metal', 'drink'), bikeshare:p('תחנת אופניים', 'Bike station', 'bikes electric', 'look'), motopark:p('חניית אופנועים', 'Motorcycle parking', 'metal read', 'read'),
  sign:p('שלט', 'Sign', 'sign metal pole read', 'read'), cooler:p('מקרר שתייה', 'Drinks fridge', 'cold glass electric', 'look'), moto:p('קטנועים', 'Mopeds', 'bikes metal', 'look'), ebike:p('אופניים חשמליים', 'E-bike', 'bikes metal light', 'look'), escooters:p('קורקינטים', 'Shared scooters', 'bikes metal light scooters', 'look'), artwork:p('פסל', 'Sculpture', 'art stone climb', 'look'), siglight:p('רמזור', 'Traffic light', 'metal pole electric button', 'press'), sigmast:p('רמזור', 'Traffic light', 'metal pole electric button', 'press'),
  chairA:p('כיסא', 'Chair', 'seat metal light', 'sit'), chairW:p('כיסא', 'Chair', 'seat wood light', 'sit'), chairP:p('כיסא פלסטיק', 'Plastic chair', 'seat light', 'sit'), stool:p('כיסא בר', 'Bar stool', 'seat metal light', 'sit'), tblR:p('שולחן', 'Table', 'table light', 'look'), tblS:p('שולחן', 'Table', 'table light', 'look'), tblL:p('שולחן', 'Table', 'table', 'look'), tblH:p('שולחן בר', 'Bar table', 'table light', 'look'), para:p('שמשייה', 'Parasol', 'pole light', 'lean'), heat:p('תנור חימום', 'Patio heater', 'hot metal', 'warm'), menu:p('לוח תפריט', 'Menu board', 'read light food', 'read'), tubs:p('עציצים', 'Plant tubs', 'plant flower', 'smell'),
  // what hangs and lies about (life/lying.js)
  sheet:p('מודעה', 'Notice', 'notes read', 'read'), takesofa:p('ספה למסירה', 'Sofa to give away', 'seat soft read', 'sit'), takechair:p('כורסה למסירה', 'Armchair to give away', 'seat soft read', 'sit'), takeseat:p('כיסא משרדי', 'Office chair', 'seat light read', 'sit'), takedrawers:p('שידה למסירה', 'Chest of drawers', 'wood lean read', 'read'), takebed:p('מזרן', 'Mattress', 'soft lean read', 'read'), taketv:p('טלוויזיה ישנה', 'Old television', 'electric read', 'read'), takebox:p('ארגז ספרים', 'Box of books', 'light read', 'read'),
  bowl:p('קערת מים לכלבים', 'Water for the dogs', 'water read', 'read'), crates:p('פירות וירקות', 'Fruit and vegetables', 'food smell', 'smell'), pails:p('דליי פרחים', 'Buckets of flowers', 'plant flower', 'smell'), rail:p('קולב בגדים', 'Clothes rail', 'light', 'look'), bargain:p('ספרים משומשים', 'Second-hand books', 'read', 'read'), kickdown:p('קורקינט', 'Scooter', 'bikes metal light read', 'read'), bread:p('לחם בשקית', 'Bread in a bag', 'food read', 'read'), cup:p('כוס קפה', 'Coffee cup', 'light read', 'read'), bookseat:p('ספר', 'Book', 'light read', 'read'),
};
/** trees and bushes by the name of their model in world/plants.js: name and tags */
export const TREES = {
  ficus:['פיקוס', 'Ficus', 'climb'], sissoo:['סיסם', 'Sissoo tree', ''], tipuana:['מכנף', 'Tipu tree', ''], pine:['אורן', 'Pine', ''], olive:['עץ זית', 'Olive tree', 'climb'], citrus:['עץ חושחש', 'Bitter orange tree', 'fruit'], bauhinia:['בוהיניה', 'Orchid tree', 'flower'],
  cypress:['ברוש', 'Cypress', ''], jacaranda:['סיגלון', 'Jacaranda', ''], poinciana:['צאלון', 'Flame tree', 'climb'], poin:['צאלון', 'Flame tree', ''], brachy:['ברכיכיטון', 'Kurrajong', ''], eucalypt:['איקליפטוס', 'Eucalyptus', ''], date:['דקל תמר', 'Date palm', 'palm'], washi:['וושינגטוניה', 'Fan palm', 'palm'],
  bush:['שיח', 'Bush', 'bush'], hibiscus:['היביסקוס', 'Hibiscus', 'flower bush'], bougain:['בוגנוויליה', 'Bougainvillea', 'flower bush'], oleander:['הרדוף', 'Oleander', 'flower bush'],
};
/** things that lie around or are carried: name, tags, model (things.js or life/gear.js), value in shekels */
const i = (he, en, tags, model, nis = 0) => ({ he, en, tags, model, nis });
export const ITEMS = {
  wallet:i('ארנק', 'Wallet', 'owned light', 'wallet', 120), phone:i('טלפון', 'Phone', 'owned light electric', 'phone', 900), keys:i('צרור מפתחות', 'Bunch of keys', 'owned light metal', 'keys'), bag:i('תיק בד', 'Tote bag', 'owned light', 'tote', 40), coin:i('מטבע', 'Coin', 'money light metal', 'coin', 5), note:i('שטר', 'Banknote', 'money light', 'banknote', 50),
  coffee:i('קפה', 'Coffee', 'drink edible hot light', 'coffee_cup', 14), icecoffee:i('קפה קר', 'Iced coffee', 'drink edible cold light', 'juice_cup', 16), water:i('בקבוק מים', 'Bottle of water', 'drink edible light', 'water_bottle', 9), beer:i('בירה', 'Beer', 'drink edible glass light', 'beer_bottle', 22), sandwich:i('כריך', 'Sandwich', 'food edible light', 'pita', 32), pita:i('פלאפל בפיתה', 'Falafel in pita', 'food edible light', 'pita', 24), pastry:i('בורקס', 'Boureka', 'food edible light', 'pastry', 14), flower:i('פרח', 'Flower', 'flower light gift', 'flower', 8), bouquet:i('זר פרחים', 'Bunch of flowers', 'flower light gift', 'bouquet', 45),
  umbrella:i('מטרייה', 'Umbrella', 'light owned', 'umbrella_closed', 30), leaflet:i('עלון', 'Leaflet', 'light read', 'leaflet'), paper:i('נייר', 'Scrap of paper', 'light mess read', 'leaflet'), bottle:i('בקבוק ריק', 'Empty bottle', 'light glass mess', 'beer_bottle'), cup:i('כוס ריקה', 'Empty cup', 'light mess', 'coffee_cup'), book:i('ספר', 'Book', 'light read', 'book', 20), matkot:i('מטקה', 'Matkot bat', 'light wood', 'matkot', 60), orange:i('תפוז', 'Orange', 'food edible light', 'orange', 2),
};
/** names for the middle of the wheel */
export const WHO = { me:['אני', 'Me'], police:['שוטר|שוטרת', 'Police officer'], medic:['פרמדיק|פרמדיקית', 'Medic'], builder:['פועל בניין', 'Builder'], courier:['שליח|שליחה', 'Courier'], business:['איש עסקים|אשת עסקים', 'Office worker'], sporty:['ספורטאי|ספורטאית', 'Runner'], old:['איש מבוגר|אישה מבוגרת', 'Older person'], man:['עובר אורח', 'Passer-by'], woman:['עוברת אורח', 'Passer-by'], self:['לבד ברחוב', 'On your own'], wall:['קיר', 'Wall'], door:['כניסה לבניין', 'Entrance'], cat:['חתול|חתולה', 'Cat'], dog:['כלב|כלבה', 'Dog'] };
export const CARS = { sedan:['מכונית', 'Car'], hatch:['מכונית קטנה', 'Small car'], suv:['ג׳יפון', 'SUV'], ev:['מכונית חשמלית', 'Electric car'], sport:['מכונית ספורט', 'Sports car'], taxi:['מונית', 'Taxi'], police:['ניידת', 'Police car'], van:['מסחרית', 'Van'], sherut:['מונית שירות', 'Shared taxi'], bus:['אוטובוס', 'Bus'], truck:['משאית', 'Lorry'], pickup:['טנדר', 'Pickup'], ambulance:['אמבולנס', 'Ambulance'], watercannon:['מכת״זית', 'Water cannon'], scooter:['קטנוע', 'Moped'], motorbike:['אופנוע', 'Motorbike'], policebike:['אופנוע משטרתי', 'Police motorbike'], escooter:['קורקינט', 'E-scooter'], bicycle:['אופניים', 'Bicycle'], ebike:['אופניים חשמליים', 'E-bike'] };
/** texts of the interface */
export const UI = { alone:['לבד ברחוב', 'On your own'], more:['עוד (להחזיק)', 'More (hold)'], next:['עוד...', 'More ...'], poor:['אין מספיק כסף', 'Not enough money'], busy:['רגע', 'One moment'] };
// ------------------------------------------------------------------ cats and dogs: p = pattern (0 plain 1 stripes 2 patches 3 dark back), a b = colours, w = how much white, e = eyes, s = size, ear and tail = how they hang
const c = (he, en, sex, p, a, b, w, e, s = 1) => ({ he, en, sex, p, a, b, w, e, s }), d = (he, en, sex, p, a, b, w, s, ear = 0, tail = 0, e) => ({ he, en, sex, p, a, b, w, s, ear, tail, e });
// what one can take along from the front of a shop, by kind of shop (names in ITEMS)
export const GOODS = { cafe:'coffee icecoffee pastry', bakery:'pastry sandwich coffee', kiosk:'water beer umbrella', market:'water orange beer sandwich', greens:'orange', street:'pita water beer', falafel:'pita water', hummus:'pita water', shawarma:'pita water', deli:'sandwich beer', juice:'orange icecoffee', gelato:'icecoffee', sweet:'pastry coffee', flowers:'flower bouquet', books:'book', print:'book', bags:'bag', clothes:'bag umbrella', home:'umbrella', toys:'matkot', sport:'matkot water', health:'water orange', wineshop:'beer', pharm:'water', nuts:'orange' };
export const PETS = {
  cat:[c('ג׳ינג׳י', 'Ginger', 'm', 1, 'd98a45', 'a8561f', .5, 'c9a53a', 1.08), c('שוקו', 'Shoko', 'f', 0, '4a3a30', '4a3a30', 0, '9fb03c'), c('מוישל׳ה', 'Moishele', 'm', 1, '9a8c78', '3e362c', .55, '9db24a', 1.12), c('פיצי', 'Pitzi', 'f', 2, 'efe8dc', '2b2725', 0, 'c7b448', .9), c('לילה', 'Laila', 'f', 0, '1c1a1b', '1c1a1b', 0, 'd6c23e'), c('פינגווין', 'Penguin', 'm', 0, '201e1f', '201e1f', 1, '86a84a', 1.05), c('חומוס', 'Hummus', 'm', 0, 'd8bf95', 'd8bf95', .8, '7fa0b8'), c('ארנונה', 'Council Tax', 'f', 2, 'ece4d6', 'c77a37', 0, 'a9b24a'), c('הבוס', 'The Boss', 'm', 1, '7e776e', '2c2926', .2, 'd0a93a', 1.16), c('שמנת', 'Cream', 'f', 0, 'efe9df', 'efe9df', 0, '6fa2c4', .95), c('בורקס', 'Boureka', 'm', 1, 'c9a878', '7a5a35', .9, 'b8b048'), c('גברת לוי', 'Mrs Levy', 'f', 2, '35302d', 'b8733a', .7, 'c4b03c')],
  dog:[d('שוקי', 'Shuki', 'm', 0, 'd9b483', 'd9b483', .8, .86), d('רוקי', 'Rocky', 'm', 3, 'b98247', '241f1c', .25, 1.05, 0, -1.7), d('אבוקדו', 'Avocado', 'm', 0, 'e9dfcf', 'e9dfcf', 0, .52, -.9), d('פלפל', 'Pepper', 'm', 2, 'eae4da', '262322', 0, .8, -1.5, -.9), d('אספרסו', 'Espresso', 'm', 0, '5a3a24', '5a3a24', .3, .98, -1.6, -1.6), d('שניצל', 'Schnitzel', 'm', 0, 'b5712f', 'b5712f', .2, .5, -1.4, -.9), d('קפטן', 'Captain', 'm', 3, 'c9a06a', '2a2422', .6, 1.1, 0, -1.2), d('צ׳ילי', 'Chili', 'm', 0, '1f1c1c', '1f1c1c', .9, .9, -1.2), d('טופי', 'Toffee', 'm', 0, 'c58f4e', 'c58f4e', .6, .7, -1.1), d('קוסקוס', 'Couscous', 'm', 2, 'e6ddd0', 'a8683a', 0, .62, -1.5)],
};
