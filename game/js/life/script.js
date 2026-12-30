// A scene as it is written in data/scenes -> steps that the director can play. Also finds slips (unknown roles, motions, blocks) and collects all spoken lines for the recordings.
//   'a do phone_text 4'   who verb what ...      ['a','he','en',{ do, to, mood }]   a spoken line      '> block'   go on there      '?.4 block'   sometimes
/** short stable name for a text: the same words always have the same id */
export const id5 = s => { let h = 2166136261; for (let i = 0; i < s.length; i++) h = Math.imul(h ^ s.charCodeAt(i), 16777619); return ('0000'+(h >>> 0).toString(36)).slice(-5); };
/** verbs of a person: how many words follow */
export const VERBS = { do:1, pose:0, arms:1, go:1, run:1, sit:0, stand:0, look:1, face:1, give:2, hold:1, lose:0, drop:0, throw:0, bin:0, leave:0, follow:1, stop:0, call:0, fall:0, rise:0, fight:1, shove:1, mood:1, pair:2, bark:1, back:0, vanish:0, pick:1, grab:2, flee:0, in:0, freeze:1 };
/** verbs of the bystanders */
export const CROWD = { watch:1, film:1, laugh:1, clap:1, talk:1, side:1, police:0, off:0, bark:1, dance:1, shock:1, phone:1 };
/** stage directions without a person */
export const FREE = { wait:1, near:1, end:1, event:1, sound:1, pay:1, earn:1, open:0, close:0, like:2, calm:0, slide:2, swap:2, down:3, gone:1, hand:2 };
const num = w => w !== undefined && w !== '' && !Number.isNaN(+w);
export function compile(def) {
  if (def.C) return def.C; const C = def.C = { B:{}, lines:[], bad:[], jumps:new Set() }, roles = Object.keys(def.cast || {}), bad = t => C.bad.push(`${def.id}: ${t}`), ends = def.ends || {};
  const role = (w, at) => { const L = w === 'all' ? roles : w.split('+'); for (const r of L) if (!roles.includes(r) && r !== 'me' && r !== '*') bad(`nobody is called "${r}" (${at})`); return L; };
  const line = (w, he, en, o = {}, at) => { if (typeof he !== 'string' || typeof en !== 'string' || !he || !en) { bad(`a line needs Hebrew and English (${at})`); return null; } const id = `sc_${def.id}_${id5(he)}`, q = [id, he, en, o]; if (!C.lines.some(l => l.q[0] === id)) C.lines.push({ w, q, o }); else if (C.lines.find(l => l.q[0] === id).q[1] !== he) bad(`two texts with one id ${id}`); return q; };
  C.line = line;
  for (const b in def.play || {}) C.B[b] = def.play[b].map((s, i) => {
    const at = `${b} ${i+1}`; if (typeof s === 'function') return { op:'code', f:s };
    if (Array.isArray(s)) { if (s[0] === 'ask') { const [, w, he, en, L, o = {}] = s; role(w, at); for (const q of L) C.jumps.add([q[2], at]); if (o.no) C.jumps.add([o.no, at]); return { op:'ask', w, q:line(w, he, en, { to:'me', ...o }, at), L:L.map(q => ({ he:q[0], en:q[1], to:q[2], q:q[3] ? line('me', q[3][0], q[3][1], { to:w }, at) : null })), o }; } const [w, he, en, o = {}] = s; role(w, at); if (o.to) role(o.to, at); return { op:'say', w, q:line(w, he, en, o, at), o }; }
    let W = s.trim().split(/\s+/), go = true; if (W[W.length-1] === '&') { go = false; W = W.slice(0, -1); }
    if (W[0] === '>') { C.jumps.add([W[1], at]); return { op:'jump', to:W[1] }; } if (W[0][0] === '?') { C.jumps.add([W[1], at]); const c = W[0].slice(1); if (!num(c) && !/^!?(rain|night|rally|seen|close|car|friday|bin)$/.test(c)) bad(`unknown condition ${W[0]} (${at})`); return { op:'maybe', c:num(c) ? +c : c, to:W[1] }; }
    if (W[0] in FREE) { if (W.length-1 < FREE[W[0]]) bad(`"${s}" needs more words (${at})`); if (W[0] === 'pay' && W[2]) C.jumps.add([W[2], at]); if (W[0] === 'end' && !(W[1] in ends)) bad(`no end "${W[1]}" (${at})`); return { op:W[0], a:W.slice(1), go }; }
    if (W[0] === '*') { if (!(W[1] in CROWD)) bad(`bystanders cannot "${W[1]}" (${at})`); return { op:'crowd', v:W[1], a:W.slice(2), go }; }
    const who = role(W[0], at); if (!(W[1] in VERBS)) { bad(`unknown verb in "${s}" (${at})`); return { op:'wait', a:['.1'] }; } if (W.length-2 < VERBS[W[1]]) bad(`"${s}" needs more words (${at})`); if (W[1] === 'pick' && W[3]) C.jumps.add([W[3], at]); if (/^(fight|shove|give|grab|pair|follow)$/.test(W[1]) && who[0] !== 'me') role(W[/give|grab/.test(W[1]) ? 3 : 2] || '?', at); return { op:'act', who, v:W[1], a:W.slice(2), go };
  });
  if (!C.B.start) bad('no block "start"'); for (const q of def.can || []) { const W = q[0].split(' '); for (const w of W) role(w, 'can'); C.jumps.add([q[1], 'can']); if (q[4]?.say) q.q = line('me', q[4].say[0], q[4].say[1], { to:q[4].to || W[0] }, 'can '+q[1]); } for (const k in def.on || {}) C.jumps.add([def.on[k], 'on '+k]);
  for (const k in def.felled || {}) { role(k, 'felled'); C.jumps.add([def.felled[k], 'felled']); } for (const [b, at] of C.jumps) if (!C.B[b]) bad(`no block "${b}" (${at})`); for (const k in ends) { const E = ends[k]; for (const r in E.later || {}) { role(r, 'later'); E.later[r].q = line(r, E.later[r][0], E.later[r][1], { to:'me' }, 'end '+k); } for (const r in E.like || {}) role(r, 'like'); }
  if (def.lost) def.lost.q = line(def.lost[0], def.lost[1], def.lost[2], def.lost[3] || {}, 'lost'); return C;
}
/** fixed sex of a role, or null when it is decided at the casting ('any', '!a' = the other sex, '=a' = the same) */
export function sexOf(def, r) { if (r === 'me') return 'm'; const s = def.cast[r]?.sex; if (s === 'm' || s === 'f') return s; if (s && /^[!=]/.test(s)) { const o = sexOf(def, s.slice(1)); return o ? s[0] === '=' ? o : o === 'm' ? 'f' : 'm' : null; } return null; }
/** who is spoken to when the line does not say it: the other one of two, else the first other person */
export const heardBy = (def, w, o) => o?.to || (w === 'me' || w === '*' ? Object.keys(def.cast)[0] : def.cast[w]?.to || Object.keys(def.cast).find(r => r !== w && !def.cast[r].extra) || 'me');
/** all lines of all scenes in the format of docs/DIALOGUE.md: { sc_<scene>: [[id, he, en, options], ...] } */
export function lines(list) {
  const out = {}; for (const def of list) { const C = compile(def), L = []; for (const { w, q, o } of C.lines) { const c = def.cast[w] || {}, x = {}, s = w === '*' ? null : sexOf(def, w), y = heardBy(def, w, o), t = y === '*' ? null : sexOf(def, y); if (c.who) x.who = [c.who]; else if (w === 'me') x.who = ['hero']; if (s) x.sex = s; if (o.any) x.to = 'any'; else if (t) x.to = t; if (c.age && !c.who) x.age = c.age; const m = o.mood ?? c.mood; if (m !== undefined) x.mood = m; if (o.shout) x.shout = true; if (def.when?.era && def.when.rally) x.era = def.when.era; if (c.camp) { x.camp = c.camp; x.era = def.when?.era || 2026; } L.push([q[0], q[1], q[2], x]); } if (L.length) out['sc_'+def.id] = L; } return out;
}
