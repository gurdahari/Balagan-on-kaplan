# Dialogue: how the texts are written
All spoken text is in `game/data/dialogue/*.js`: plain modules, one row per line. To add a line, add a row and run `node tools/dialogue/check.mjs`. A new file needs one import in `index.js`. An id that has been pushed stays with its text, because recordings are found by it.

`export const LINES = { kind: [ ['id', 'Hebrew', "English", { options }], ... ] }`
* **id** short, small letters, never twice in the folder. **kind** = the moment it is said (`cutoff`, `fight_watch`, `p_drum`); a kind belongs to one file.
* `{a|b}` = the SPEAKER is a man | a woman, `<a|b>` = the person ADDRESSED is a man | a woman, only in the Hebrew and only where the letters differ. The English must fit anyone and is a line of its own, as funny as the Hebrew, not a gloss.
* Hebrew quotes are ״ and ׳, numbers are words, ` ... ` is a beat of silence. Two to six seconds is best.

| option | meaning |
|---|---|
| `mood` 0..1, `shout:true` | calm to furious; shouted |
| `who:['taxi']` | who may say it: names from `cast.js` (left out = anybody) |
| `need:'rain stop'` | only when this is true here and now: ids of `tools/brain/atoms.mjs`, `a\|b` = one of them, `!c` = not (see `docs/handover/brain.md`) |
| `sex:'m'\|'f'`, `age:'young'\|'adult'\|'old'` | only this speaker (then no `{a\|b}`); young = about twenty, nobody is under eighteen |
| `to:'m'\|'f'\|'any'` | said to a man, a woman, or to nobody in particular (then no `<a\|b>`) |
| `era:2023\|2026` + `camp:'against'\|'for'` | against or for the government of that year, as in `slogans.js` |
| `hour:'day'\|'night'`, `place` | only then, only there (names in `tools/dialogue/words.mjs`) |
| `tags:['food','dry']` | one to five words of `TAGS` in `cast.js`: what it is about, by which an answer is found |
| `act:'whispering'` | stage direction for the recorded voice, one to four English words, only where it would be read wrongly |
| `say:'...'` | the whole Hebrew text with nikud where a machine misreads it. Slang, names and שלך / רוצה for him or her are done by `tools/dialogue/say.mjs` |

`TALKS = [ { id, who:['taxi','hero'], sex:['m',null], age:[...], camp:[...], era, where, hour, rate, tags, lines:[ [speaker, 'he', "en", { mood, shout, act, say }], ... ] } ]`: two to four people, speaker counted from 0, `rate` 0..1 = how often, `where` = street car taxi bus shop cafe bar kiosk restaurant bench queue rally theatre window home stage radio.
`PHONE = [ { id, who:['neutral'], lines:[ ['he', "en"], ... ] } ]`: one side of a call. `ADS` like TALKS, for the radio.
`REPLY = { say_joke:'re_joke' }`: the kind that answers a whole kind. Kinds `h_...` are the hero's remarks to himself, `say_...` what the hero can say, `re_...` the answers (need `who` and `tags`).
`SPEECHES = [ { id, era, camp, who:{he,en}, sex, lines:[ ['he', "en"], { cheer:1 }, { clap:1 }, { boo:1 }, { silence:2 }, { light:1 }, { sing:1 }, { chant:'exact text of CHANTS' } ] } ]`.
`SONGS = [ { id, title:{he,en}, artist:{he,en}, lang, style, bpm, lyrics, nikud, en } ]`: line by line the same in all three texts, structure tags like `[chorus]`.

`cast.js`: who speaks (name, sex, age, voice, what kind of person). `node tools/dialogue/check.mjs --read road cutoff f` prints lines as a woman says them, `--notes` lists possible slips, `node tools/dialogue/spoken.mjs [file or kind]` exports everything for the recordings.
Limits: "Hard limits" in `docs/handover/dialogue.md`. Curses hit behaviour, never a group; both camps get the same number, wit and dignity.
