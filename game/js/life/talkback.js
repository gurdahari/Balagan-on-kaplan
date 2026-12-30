// The hero writes to somebody (Enter while the two look at each other), the ear understands it (ear.js), and the person answers with what he knows, thinks and has lived through.
// What was said becomes facts for the choice of words (t_rent, i_askopinion) and 64 numbers in the middle of the moment; the light AI of brain.js looks the answer up among everything that is true here (data/dialogue/talkback.js).
// What has a deed in the game (an insult, a joke, a threat ...) goes the way of that deed: the minds decide what follows, the others see it. The answer is never only a sentence: body() and after() say what the person does.
import { TYPED } from '../audio/talk.js';
import { hash, dist2, clamp } from '../core/util.js';
import { lang } from '../core/i18n.js';
import { Ear, clean } from './ear.js';
import { sentence } from './tell.js';
import { jobName } from './citylogic.js';
import { PLACE } from '../../data/rooms.js';
import { NAMES } from '../../data/people.js';
/** question → deed of the game */
const DEED = { greet:'greet', joke:'joke', praise:'compliment', flirt:'flirt', sorry:'apologise', thanks:'thank', calm:'calm', insult:'insult', threat:'threaten', complain:'complain', warn:'warn', askmoney:'beg', photo:'selfie' };
/** question → kinds of answers, best first; the rest is made in say() */
const ANSWER = { howru:'a_howru', laugh:'a_laugh', askopinion:'know', why:'a_why', more:'a_more', askhelp:'a_help', offer:'a_offer', offerhelp:'a_offerhelp', buy:'a_buy', agree:'a_yes', disagree:'a_no', like:'know a_yes', brag:'a_brag', sad:'a_sad', confess:'a_confess', goaway:'a_go', invite:'a_invite', perform:'a_perform', whatlook:'a_look', askreal:'a_real', askme:'again a_me', wish:'a_wish', curse:'a_curse', slogan:'a_slogan', weird:'a_weird', statement:'know a_weird', askjoke:'l_joke_yes', bye:'pr_bye' };
/** what the arms do with it */
const BODY = { askway:'point', askname:'handshake', asktime:'g_nod', howru:'g_soso', laugh:'laugh', why:'fid_shrug', askopinion:'talk_neutral_1', like:'g_nod', offer:'g_give', brag:'clap_1', sad:'comfort', confess:'think', goaway:'talk_what', whatlook:'stop_hand', askreal:'g_me', wish:'g_nod', curse:'laugh_low', slogan:'talk_excited', weird:'think', askwhat:'point', askhelp:'phone_talk', disagree:'g_enough', agree:'g_nod', bye:'wave_1', invite:'g_come', askjoke:'think', more:'g_count' };
/** how the tie between the two changes */
const GLAD = { howru:.06, laugh:.05, agree:.06, disagree:-.05, offer:.1, offerhelp:.12, sad:.05, wish:.08, goaway:-.2, whatlook:-.15, like:.04, askopinion:.03, slogan:0, weird:-.02, brag:-.03, askname:.05, askme:.02 };
/** what the city hears of it: kind of happening and how loud */
const NEWS = { confess:['confess', .3], brag:['bet', .15], slogan:['shout', .5], weird:['weird', .35], sad:['cry', .2], wish:['greet', .1], goaway:['insult', .15], whatlook:['tease', .15], curse:['shout', .3] };
/** place that somebody asks for → kinds of shops, or a point of the city */
const SHOPS = { cafe:'cafe juice', restaurant:'rest sushi grill pizza italian', falafel:'falafel shawarma hummus', bar:'bar pub', kiosk:'kiosk', market:'market grocery', pharm:'pharm', bakery:'bakery', hair:'hair nails', clothes:'clothes shoes', books:'books', bank:'bank', wc:'cafe', hospital:'pharm' };
const POINTS = { azrieli:[540, 185, 'עזריאלי', 'Azrieli'], habima:[-628, 10, 'הבימה', 'Habima'], sarona:[104, 20, 'שרונה', 'Sarona'], sea:[-2400, -500, 'הים', 'the sea'] };
/** streets: the nearest piece of it */
const STREETS = { kaplan:[/קפלן/, 'קפלן', 'Kaplan'], dizengoff:[/^דיזנגוף|כיכר דיזנגוף/, 'דיזנגוף', 'Dizengoff'], rothschild:[/רוטשילד/, 'רוטשילד', 'Rothschild'], ibngabirol:[/אבן גבירול/, 'אבן גבירול', 'Ibn Gabirol'] };
/** slogans of both camps that others take up; nothing else that the hero writes is ever repeated */
const CHANT = [[/דמוקרטיה|democra/, 'against', 'דמוקרטיה!', 'Democracy!'], [/רפורמה עכשיו|reform now|העמ הצביע|הרוב קובע|majority/, 'for', 'העם הצביע!', 'The people voted!'], [/בושה|shame/, '', 'בושה!', 'Shame!'], [/בחירות|election/, 'against', 'בחירות! עכשיו!', 'Elections! Now!'], [/ביחד|together|אחדות|unity/, '', 'ביחד! ביחד!', 'Together! Together!']];
/** the storyteller says 'your character', a person says 'you' */
const YOU = [[/את הדמות שלכם/g, 'אותך'], [/(מאחורי|אחרי|לפני|מול|של|על|אצל) הדמות שלכם/g, (_, w) => ({ מאחורי:'מאחוריך', אחרי:'אחריך', לפני:'לפניך', מול:'מולך', של:'שלך', על:'עליך', אצל:'אצלך' })[w]], [/עם הדמות שלכם/g, 'איתך'], [/(^| )בה?דמות שלכם/g, '$1בך'], [/(^| )לה?דמות שלכם/g, '$1לך'], [/(^| )מהדמות שלכם/g, '$1ממך']];
const LOOSE = /down|flee|fight|arrest|handsup|dead/, W = s => s.split(' '), cap = s => s && s[0].toUpperCase()+s.slice(1);
const HOURS = ['שתים עשרה', 'אחת', 'שתיים', 'שלוש', 'ארבע', 'חמש', 'שש', 'שבע', 'שמונה', 'תשע', 'עשר', 'אחת עשרה'], EN = ['twelve', 'one', 'two', 'three', 'four', 'five', 'six', 'seven', 'eight', 'nine', 'ten', 'eleven'], FIVES = [['', ''], [' וחמישה', 'five past '], [' ועשרה', 'ten past '], [' ורבע', 'a quarter past '], [' ועשרים', 'twenty past '], [' עשרים וחמש', 'twenty-five past '], [' וחצי', 'half past '], [' שלושים וחמש', 'twenty-five to '], ['עשרים ל', 'twenty to '], ['רבע ל', 'a quarter to '], ['עשרה ל', 'ten to '], ['חמישה ל', 'five to ']];
/** the clock as people say it */
export function clock(h) { let m = Math.round((h%1)*12), k = Math.floor(h)%12; if (m === 12) { m = 0; k = (k+1)%12; } const n = (k+1)%12, [a, b] = FIVES[m]; return m > 7 ? [a+HOURS[n], b+EN[n]] : [HOURS[k]+a, m > 6 ? b+EN[n] : b+EN[k]]; }
const DAYS = [['יום ראשון', 'Sunday'], ['יום שני', 'Monday'], ['יום שלישי', 'Tuesday'], ['יום רביעי', 'Wednesday'], ['יום חמישי', 'Thursday'], ['יום שישי', 'Friday'], ['שבת', 'Saturday']];
const TENS = [['', ''], ['עשר', 'ten'], ['עשרים', 'twenty'], ['שלושים', 'thirty'], ['ארבעים', 'forty'], ['חמישים', 'fifty'], ['שישים', 'sixty'], ['שבעים', 'seventy'], ['שמונים', 'eighty'], ['תשעים', 'ninety']], ONES = [['', ''], ['אחת', 'one'], ['שתיים', 'two'], ['שלוש', 'three'], ['ארבע', 'four'], ['חמש', 'five'], ['שש', 'six'], ['שבע', 'seven'], ['שמונה', 'eight'], ['תשע', 'nine']];
const number = n => { const t = TENS[Math.floor(n/10)], o = ONES[n%10]; return o[0] ? [`${t[0]} ו${o[0]}`, `${t[1]}-${o[1]}`] : t; };
const far = m => m < 70 ? ['פה, כמה צעדים', 'right here, a few steps'] : m < 160 ? ['דקה הליכה לשם', 'a minute that way'] : m < 900 ? [`${['', 'שתי', 'שלוש', 'ארבע', 'חמש', 'שש', 'שבע', 'שמונה', 'תשע', 'עשר', 'עשר'][Math.min(10, Math.max(1, Math.round(m/80)-1))]} דקות לשם`, `${['', 'two', 'three', 'four', 'five', 'six', 'seven', 'eight', 'nine', 'ten', 'ten'][Math.min(10, Math.max(1, Math.round(m/80)-1))]} minutes that way`] : m < 1700 ? ['רבע שעה לשם', 'a quarter of an hour that way'] : ['חצי שעה לשם', 'half an hour that way'];

export class TalkBack {
  constructor(g, X) { this.g = g; this.X = X; g.typed = this; this.ear = new Ear(); this.box = null; this.on = false; this.p = null; this.told = new WeakMap(); this.stats = { n:0, silent:0 }; if (globalThis.document?.addEventListener && globalThis.document.createElement) addEventListener('keydown', e => this.key(e), true); }
  get L() { return this.g.life; }
  /** who hears it: whoever the hero talks to, else the person in front of him */
  who() { const g = this.g, P = g.player, b = g.present?.b; if (P.car || !P.alive || P.f?.busy || g.missions?.scene || g.missions?.busy || g.input.text || g.input.enabled === false) return null; const p = b?.p || (!P.near && this.L.focus?.k === 'person' ? this.L.focus.o : null); return p && !p.gone && p.alive && !p.rag && !LOOSE.test(p.state) && p.lookAt && dist2(p.x, p.z, P.x, P.z) < 16 ? p : null; }
  /** the hint beside the others: only while the two already talk */
  hint() { const p = this.g.present?.b?.both && !this.on && this.who(); return p ? ['Enter', lang() === 'en' ? 'write something' : 'לכתוב משהו'] : null; }
  key(e) { if (this.on) { e.stopImmediatePropagation(); if (e.code === 'Escape') { e.preventDefault(); this.close(); } else if (e.code === 'Enter' || e.code === 'NumpadEnter') { e.preventDefault(); const s = this.box.i.value.trim(); this.close(); if (s) this.say(this.p, s); } return; } if (e.code !== 'Enter' || e.repeat || this.L.reach_.w || this.L.reach_.q || this.g.card?.on || this.g.phone?.on) return; const p = this.who(); if (p) { e.preventDefault(); e.stopImmediatePropagation(); this.open(p); } }
  open(p) {
    this.ear.load(); let b = this.box; if (!b) { const d = document.createElement('div'), i = document.createElement('input'); d.className = 'ltype'; i.type = 'text'; i.maxLength = 90; i.dir = 'auto'; i.autocomplete = 'off'; i.spellcheck = false; i.enterKeyHint = 'send'; d.append(i); (document.getElementById('hud') || document.body).append(d); b = this.box = { d, i }; i.addEventListener('blur', () => { if (this.on) this.close(); }); }
    this.p = p; this.on = true; const I = this.g.input; I.text = true; I.down.clear(); I.hit.clear(); b.i.value = ''; b.i.placeholder = lang() === 'en' ? 'Say something' : 'מה אומרים?'; b.d.classList.add('on'); b.i.focus(); this.g.present.bind(p, 12, true); this.L.stay(p, 12);
  }
  close() { if (!this.on) return; this.on = false; this.g.input.text = false; this.box.d.classList.remove('on'); this.box.i.blur(); }
  /** once per frame: whoever is written to waits */
  update() { if (this.on) { const b = this.g.present.b, p = this.p; if (p.gone || !p.alive || p.rag || LOOSE.test(p.state)) this.close(); else if (b?.p === p) b.until = Math.max(b.until, this.g.people.time+5); else this.g.present.bind(p, 6, true); } const Y = this.X.typed; if (Y && this.g.people.time > Y.until) this.X.typed = null; }
  // ------------------------------------------------------------------ the hero has written something
  /** returns what was understood */
  say(p, text) {
    const g = this.g, L = this.L, T = g.people.time, q = this.ear.read(text) || { what:'weird', sure:0, about:[], tone:0, v:null }, M = this.mem(p); this.stats.n++; let what = q.what; const about = q.about.length ? q.about : /^(why|more|agree|disagree|laugh)$/.test(what) ? M.about : [];
    if (what === 'askopinion' && !about.length && q.sure < .5) what = q.second === 'statement' ? 'weird' : q.second; if (what === 'more' && M.about.length) what = 'askopinion'; q.did = what; g.present.bind(p, 9, true); const s = clamp(.6+text.length*.05, .9, 3.6); L.say('player', [text, text], s*1000+700, p); this.X.typed = { p, v:q.sure > .25 ? q.v : null, f:[...about.map(a => ['t_'+a, 1]), ['i_'+what, .35]], until:T+s+7 }; if (q.about.length && /^(askopinion|statement|like|complain|brag|sad|offer|buy|joke)$/.test(what)) M.about = q.about; M.n++; M.t = T;
    if (what === 'greet' && M.n > 1 && M.about.length && T-M.t0 > 40) { const old = M.about; g.after(s+3.4, () => { if (!p.gone && p.alive && !p.rag && !LOOSE.test(p.state) && g.present.b?.p === p) { this.X.typed = { p, v:null, f:old.map(a => ['t_'+a, 1]), until:g.people.time+4 }; this.reply(p, ['know'], 'askopinion', old, { pre:['חשבתי על זה עוד. ... ', 'I thought about it some more. ... '] }); } }); } M.t0 = T; const v = DEED[what]; if (v && L.can('player', v, p) && L.act('player', v, p, { said:s, force:true })) return q; g.after(s+.2, () => { if (p.gone || p.rag || !p.alive || LOOSE.test(p.state)) return; this.answer(p, what, q, about, text); }); if (/slogan|statement|curse/.test(what)) this.chant(p, text, s); const N = NEWS[what]; if (N) g.after(s*.6, () => L.event(N[0], p.x, p.z, { who:'player', to:p, k:N[1], r:9, verb:null })); return q;
  }
  /** 'דמוקרטיה!' and whoever thinks the same takes it up */
  chant(p, text, s) { const g = this.g, K = g.scape?.talk, c = clean(text), q = K && CHANT.find(q => q[0].test(c)); if (!q) return; let n = 0; for (const o of g.people.near) { if (o === p || n > 2 || !o.speak || !o.alive || o.rag || o.animal || LOOSE.test(o.state) || o.say > g.people.time || dist2(o.x, o.z, p.x, p.z) > 200) continue; const camp = o.camp || K.ctx(o).camp; if (q[1] && camp !== q[1]) continue; g.after(s+.15+n*.3, () => { if (!o.gone && o.alive && !o.rag) { K.line(o, ['chant', q[2], q[3], { shout:true }], 'm', null, { loud:'loud' }); g.present.sign(o, 'cheer_2'); } }); n++; } }
  mem(p) { let m = this.told.get(p); if (!m) this.told.set(p, m = { about:[], ids:new Set(), n:0, t:0, t0:0 }); return m; }
  answer(p, what, q, about, text) {
    const g = this.g, L = this.L, life = g.minds?.live?.(p) || p.mind?.life, put = this.put(p, what, q, text, life); let kinds = put?.k || ANSWER[what] || 'a_weird'; if (kinds === 'know' || kinds.startsWith('know ')) { if (about.length) { const s = this.reply(p, ['know'], what, about); if (s) return s; } kinds = about.length ? 'a_more' : kinds === 'know' ? q.sure < .5 ? 'a_huh' : 'a_why' : kinds.slice(5); } if (q.sure < .3 && what !== 'weird' && !put) kinds = 'a_huh';
    const s = this.reply(p, W(kinds), what, about, put); if (!s) { this.stats.silent++; g.present.sign(p, 'fid_shrug'); } this.after(p, what, q, s, put); return s;
  }
  /** one line of these kinds, not one that he has said to the hero in this talk */
  reply(p, kinds, what, about, put) {
    const g = this.g, K = g.scape?.talk, M = this.mem(p); if (!K) return 0; if (p.ty && TYPED[what] && !put) kinds = [...TYPED[what], ...kinds]; const C = K.ctx(p, 'player'); let l = null; for (let i = 0; i < 4; i++) { l = K.L.pick(kinds, p, C, K.V); if (!l || !M.ids.has(l[0])) break; l = null; } if (!l) return 0; M.ids.add(l[0]); if (put?.pre) l = [l[0], put.pre[0]+l[1], put.pre[1]+l[2], l[3]]; if (put?.t && l[1].includes('%')) l = [l[0], l[1].replace(/%/g, () => put.t[0]), l[2].replace(/^%/, cap(put.t[1])).replace(/%/g, () => put.t[1]), l[3]];
    const b = BODY[what]; if (b && (what !== 'askway' || put?.at)) g.after(.25, () => { if (put?.at) p.lookAt?.(put.at[0], (p.y ?? 0)+1.6, put.at[1], 1.8); g.present.sign(p, b); }); const d = GLAD[what] ?? 0; if (d) { this.L.like(p, d); const m = g.minds?.of(p); if (m) { if (d > .04) m.feel('joy', d); else if (d < -.1) m.feel('anger', -d); } } this.last = { p, what, id:l[0], he:l[1], en:l[2] }; return K.line(p, l, g.player.sex || 'm', 'player', { why:'typed' });
  }
  /** what the game knows and the line has a place for (%): { t:[he, en], k:kinds, at:[x, z] } */
  put(p, what, q, text, L) {
    const g = this.g, c = ' '+clean(text)+' ', seed = Math.abs(p.av ? hash(Math.round((p.temper ?? .5)*9973), Math.round((p.courage ?? .5)*9973)) : .5), old = p.av?.tags?.includes('older');
    if (what === 'askname') { if (this.L.like(p) < -.4) return { k:'a_name' }; const N = NAMES[p.sex === 'f' ? 'f' : 'm']; return { k:'a_name', t:p.name || N[Math.floor(seed*N.length)] }; }
    if (what === 'asktime') return / (יומ|תאריכ|day|date|today)/.test(c) ? { k:'a_day', t:DAYS[g.life?.day ?? 4] } : { k:'a_time', t:clock(g.sky.hours) };
    if (what === 'askjob') return L?.J ? { k:'a_job', t:[jobName(L, 0), jobName(L, 1)] } : { k:'a_weird' };
    if (what === 'asklife') { if (/ (בנ|בת|גיל|old|age) /.test(c) && !/בנ אדמ/.test(c)) { const n = old ? 66+Math.floor(seed*17) : 22+Math.floor(seed*26); return { k:'a_age', t:number(n) }; } if (/ילד|נשו|זוג|משפח|kids|child|marr|family|wife|husband/.test(c)) return { k:'a_fam' }; if (/ (לאנ|where).*(הולכ|ממהר|נוסע|head|going|off to)| לאנ /.test(c)) { const w = L && g.minds.city?.to(L); if (w) return { k:'a_to', t:w }; } if (/מה (אתה|את|אתמ) עוש|what.*(doing|do) here/.test(c)) { const w = L && g.minds.city?.to(L); if (w) return { k:'a_to', t:w }; } if (L?.home?.he) return { k:'a_home', t:[/^ה/.test(L.home.he) ? 'ב'+L.home.he.slice(1) : 'ב'+L.home.he, 'in '+L.home.en] }; return { k:'a_howru' }; }
    if (what === 'askway') return this.way(p, q.place, c); if (what === 'askwhat') { const e = this.seen(p); return !e ? { k:'a_whatnot' } : e === true ? { k:'you_did a_whatnot' } : { k:'a_what', t:e }; }
    if (what === 'offer' && g.life.held?.get(g.player)) return null; return null;
  }
  /** the nearest one there is, with the real direction and time on foot */
  way(p, id, c) {
    const g = this.g, P = POINTS[id] || STREETS[id]; let to = POINTS[id], d = 0; if (/ (איפה אני|איפה אנחנו|where am i|where are we) /.test(c) || id === 'home') { const n = this.here(p); return n ? { k:'a_here', t:n } : { k:'a_waynot' }; } if (!P && SHOPS[id]) { let bd = 1e12; for (const k of W(SHOPS[id])) for (const s of g.minds?.city?.shops || []) if (s.kind === k) { const e = dist2(s.x, s.z, p.x, p.z); if (e < bd) { bd = e; to = [s.x, s.z, ...(PLACE[k] || ['', ''])]; } } }
    if (STREETS[id]) { const [re, he, en] = P, G = g.graph; let bd = 1e12; for (const l of G?.links || []) { if (!re.test(G.names[l.name]?.[0] || '')) continue; const q = l.P[l.P.length>>1], e = dist2(q[0], q[2], p.x, p.z); if (e < bd) { bd = e; to = [q[0], q[2], he, en]; } } }
    if (id === 'stop') { let bd = 1e12; g.life?.find?.props?.(p.x, p.z, 120, t => { if (/busstop|bus_stop|shelter/.test(t.o?.kind || '')) { const e = dist2(t.x, t.z, p.x, p.z); if (e < bd) { bd = e; to = [t.x, t.z, 'התחנה', 'the stop']; } } }); } if (!to) return { k:'a_waynot' };
    d = Math.sqrt(dist2(to[0], to[1], p.x, p.z)); const w = far(d), n = to[2] ? [`${to[2]}? ... `, `${cap(to[3])}? ... `] : ['', '']; return { k:'a_way', t:[n[0]+w[0], n[1]+w[1]], at:[to[0], to[1]] };
  }
  /** 'Dizengoff Street', the place itself when it has a name */
  here(p) { const g = this.g, W2 = g.rooms?.where?.(p); if (W2) return [W2.he, cap(W2.en)]; const s = g.graph?.streetAt?.(p.x, p.z), a = Array.isArray(s) ? s : s ? [s, s] : null; return a?.[0] ? [String(a[0]), String(a[1] || a[0])] : null; }
  /** the loudest thing that he has lived through in the last minutes, as a sentence; true = the hero did it himself, then the place has its own words (you_did) */
  seen(p) {
    const M = this.g.minds, m = M?.of(p), t = M?.M?.t ?? 0; let b = null, v = .12; for (const q of m?.mem || []) { const e = q.e || q, k = (e.k || .2)*(1-Math.min(1, (t-(e.t ?? t))/240)); if (e.kind && k > v && !/^(greet|talk|ask|shout|near)$/.test(e.kind)) { v = k; b = e; } } if (!b || !b.who) return null; if (b.who === M.me) return true;
    try { const he = YOU.reduce((s, [a, c]) => s.replace(a, c), sentence(b, 0, {})), en = sentence(b, 1, {}); return he && en && !he.includes('הדמות שלכם') ? [he, en] : null; } catch { return null; }
  }
  // ------------------------------------------------------------------ what follows
  after(p, what, q, s, put) {
    const g = this.g, L = this.L, m = g.minds?.of(p), later = (t, f) => g.after(t, () => { if (!p.gone && p.alive && !p.rag && !LOOSE.test(p.state)) f(); }), fun = m?.funny ?? .5, like = L.like(p), go = t => later(t, () => { g.present.free(); if (p.co) p.co.go?.(); if (!p.brain && p.state !== 'sit') { p.until = 0; p.state = 'walk'; } });
    if (what === 'bye') go(s+.3); else if (what === 'goaway' && (p.courage < .45 || like < -.3)) go(s*.7); else if (what === 'perform' && (fun > .5 || like > .25)) later(s+.2, () => L.act(p, 'dancealone', p)); else if (what === 'sad' && like > -.2 && (m?.soft ?? .5) > .55) later(s*.6, () => L.move('player', 'comfort', { arms:1 }));
    else if (what === 'invite' && like > -.15 && !(m?.hurry > .6) && this.last?.id?.startsWith('bi')) later(s+.2, () => this.walk(p, 40)); else if (what === 'weird' && fun < .35) later(s, () => { p.gesture?.('phone_talk', { mask:'upper', fade:.25 }); }); else if (what === 'weird' && this.mem(p).n > 2) go(s+.4);
    else if (what === 'confess' && /הרג|רצח|גנב|שדד|kill|murder|stole|rob/.test(clean(q.text || '')) && (m?.honest ?? .5) > .5 && p.courage > .3) later(s+.5, () => { this.reply(p, ['a_callcops'], 'askhelp', []); L.event('report', p.x, p.z, { who:p, to:'player', k:.4 }); });
  }
  /** goes along with the hero for a while */
  walk(p, t) { const M = this.g.minds, m = M?.of(p); if (!m || !M.me || !p.act || p.brain || !M.able(m)) return; this.g.present.free(); if (p.co) p.co.go?.(); M.follow(m, M.me, t); }
}
