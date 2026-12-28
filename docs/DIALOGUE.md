# Dialogue: how the texts are written
All spoken text lives in `game/data/dialogue/*.js`. Plain modules, one line of text per row; change or add rows, nothing else has to change.

`export const LINES = { kind: [ ['id', 'Hebrew', "English", { options }], ... ] }`
* **id** short, never used twice in the whole folder (`cut_01`). **kind** = the moment it is said (`cutoff`, `horn`, `parking` ...); a kind name belongs to one file only.
* Hebrew brackets, only where the written form differs: `{a|b}` = the SPEAKER is a man | a woman, `<a|b>` = the person ADDRESSED is a man | a woman. No brackets in English, so English must fit anyone.
* Inside Hebrew use ״ and ׳ (never straight quotes), numbers as words (voices read them aloud).
* Options, all optional: `mood` 0..1 (0 calm, 1 furious), `who:['taxi']` who can say it, `sex:'m'|'f'` (then no `{a|b}`), `camp:'against'|'for'` + `era:2023|2026` as in `slogans.js` (for or against the government of that time), `hour:'day'|'night'`, `place`, `shout:true`, `reply:'kind'` (what may answer it).

`export const TALKS = [ { id, who:['taxi','hero'], sex:['m',null], camp:[...], where, era, rate, lines:[[speakerIndex, 'he', "en"], ...] } ]` (`sex` and `camp` optional, `rate` 0..1 = how often).
`export const PHONE = [ { id, who:['neutral'], lines:[['he', "en"], ...] } ]` = one side of a phone call heard in passing.

Limits: see "Hard limits" in `docs/handover/dialogue.md`.
