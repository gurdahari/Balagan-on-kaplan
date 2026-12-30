# Handover: recorded voices

## State on 30 December, evening

- **Rules of the owner:** everything new in `eleven_v4`, people of the street too. What exists in Turbo stays, nothing is recorded a second time. People
  born here speak only with the 30 real Hebrew voices of the library (all are in the table; "Judah Israel" and "Bo", listed there under English, are not);
  at most ten real accents, few lines, only for figures who come from there (`ACCENT` in `cast.py`).
- **Recorded:** 2,948 recordings of 1,887 lines, 107 minutes, 38.0 MB with the chants (limit 45). 43 voices speak, ten more only make sounds.
- **21:30, recorded by main:** the 284 lines of `tools/brain/record.txt` that are used most (first 288 rows; 4 left out by the limit): lines chosen by place, hour and deed. 0 of 284 rejected by the listener, 16 minutes, 4,793 credits. Now 3,232 recordings of 2,171 lines, 122 minutes, 42.7 MB (limit 45: the next recordings need 32 kbit or a second folder that loads by quarter). `listen7`: sixteen of them.
- **Money now:** ledger 33,026 of 34,285, account about 33,054 of 38,349: about 1,250 may still be spent, 4,000 always stay.
- **Money before that:** ledger 28,233 of 34,285, account 28,261 of 38,349. So 6,052 could be spent; they are promised to accidents and ambulance (`crash.js`,
  helper `combat`), the threads (`minds`) and reactions that fit place and moment (`brain`). 4,000 always stay on the account.
- **Waiting for the owner's ear:** `listen5.mp3` (15 lines by persons made out of known voices through acting and a slightly slower or faster
  tape). Until the answer all 32 such persons stand in `WAIT` in `cast.py` and get no lines; empty the set for those who are approved. `listen6.mp3` (87 s): short answers, fights, police in v4.
- **Next, cheapest gain first:** the 34 lines of `present.js` for people who stand together (376 credits); more texts for the moments that are heard most and
  have only five to eight old remarks: `near`, `bump`, `hitme`, `hurt`, `crash`, `greet` (`data/people.js`); `KINDS` in `lines.js` names 23 kinds that
  nobody has written (`near`, `bump`, `hit_me`, `hurt_seen`, `witness`, `greet`, `police_seen`, `mutter`, `weather` ...), so the old remarks step in.
- **Written, but called nowhere in the code (main and `work/combat`, 30 December): do not record before somebody calls them:** `fight_weapon`,
  `fight_after`, `fight_bottle`, `pol_stop`, `pol_search`, `pol_mega`, `pol_barrier`, `pol_excuse`. `fight_weapon` and five lines of `pol_stop` are recorded.
- Paid takes and the list of what is done lie in the scratchpad: `agents/voices/work/raw`, `work/state.json`.

ElevenLabs, voices from its library, paid plan. Model: Eleven v4 (0.4 credits a character, stage directions and
line breaks included); the older half is Turbo (0.2). The key is added by the network, it is
nowhere in the repository. The owner has heard three listening files: chants with caller, a quarrel, drivers in Turbo, the hero, ten single lines
("the voices are huge"). Everything else has only been checked by programs: words (two recognisers), pace, pauses, clipping, background, loudness.
Nobody has judged tone, accent or acting of the other lines.

## The standard (approved, do not change)

| Who | Voice | Model |
|---|---|---|
| hero | Dorian | v4, always |
| police | Nimrod (man), Shani (woman) | v4 |
| stage of a rally | Erez, Tamar | v4 |
| radio | Omri | v4 |
| people of the street | m1-m7, m9-m16, m25, f1-f7, f9, f10, f12, ar_m, ar_f, ru_m; see `voices_eleven.json` | v4 |
| people of the missions | one voice each, list `PART` in `cast.py` | v4 |
| chants, callers | all street voices together, caller by list `CALLER` in `chants.py` | v4 |

Settings: stability .5, similarity .75, seed 1, language he, 24 kHz. Chants: stability .35 and the direction `[shouting]`. An accent or an age is a
direction before the line (`tag` in `voices_eleven.json`), a mood too (`make.py`, `spoken`). Accents only for figures who come from there.
Alon (m7) and Liron (f7) get no curses: the owners of these voices do not want them. No cloning, nobody recognisable. Real politicians are never named
in a recording: the four chants with names stay without a voice, their text shows.

Conversations (TALKS) and street scenes are recorded in one piece, every speaker with one voice, so that they answer each other.

## Commands (`tools/audio/speech`)

    export SPEECH_MODELS=<recognisers, see asr.py> SPEECH_WORK=<folder for raw takes, keep it>
    python make.py todo                          # still_to_record.tsv: what is missing, most heard first, with price
    python make.py plan  --files sc_drip         # price of a file, a kind or single ids
    python make.py speak --files sc_drip --max 300
    python make.py judge                         # hears rejected takes again after a change of the rules, free
    python make.py list                          # what still fails (is not shipped)
    python make.py pack --kbit 40                # new lines into new files, voice.json
    python make.py check --n 60                  # listens to lines cut out of the finished files
    python make.py budget
    python make.py speak --batch 260 ...         # several lines of one voice and one mood in one order: the direction is paid once
    python short.py --plan                       # the short answers, every voice every kind; without --plan it records what is missing
    python sounds.py                             # laughs, sighs, coughs, "nu", "oy"
    python real.py new|check|clean|add p01       # voice of a real person who agrees; `add` is locked until the owner says yes
    python chants.py record|build|beds [ids]     # chants and crowd, crowd.json

Texts come from `game/data`: `dialogue/*` through `tools/dialogue/spoken.mjs`, the rest (short remarks, restaurants, missions, calls) through `more.mjs`.
`ledger.tsv` is the purse: every request is written down before it goes out, above `limit` in `voices_eleven.json` nothing is sent. An answer that was
paid for lies in `SPEECH_WORK/raw` and is never ordered again. If that folder is lost, the finished lines are still in `game/assets/voice`
(`takes.json` remembers them), only the raw takes of the chants would have to be bought again to build them differently.

## In the game

* `voice.json`: line id or key(text) -> `[[file, start, length, voice, "m"|"f" only if the words depend on the listener], ...]`, `voices` with sex, age and
  the voices that sound alike (`near`, measured), `packs` = files with MB, in the order in which the game fetches them.
* `js/audio/voices.js` `now()`, `next()`: one file after the other while the game runs, first the kinds that the moment needs (on foot short answers, sounds,
  remarks; in the car drivers; at a rally protest; in a fight or wanted by the police those), then the order of `voice.json`. At most 60 MB in memory; a weak
  device keeps 10 and lets go what the moment does not need. With data saver none. Nobody waits: what is not here yet shows as text only.
* `scape.hush(person, .35)` stops one person in the middle of his line, at the next short pause or by fading out; `scape.hush()` silences everybody.
* `voices.noise(person, kind)`: a sound without words, called by gestures and by listeners. `pace()`: everybody speaks a little faster or slower than the
  recording (.9 to 1.11, always the same for one person), so that one voice is several people.
* `V.length(text, id, person)` is the real length. Short answers in passing: middle .76 s, three quarters up to .8 s, nine of ten up to 1 s.
* Fighters: `KINDS` `swing`, `won`, `beg` in `lines.js`, called in `combat/brains.js`. `fight` is only for people who watch.
* Whoever has spoken once keeps his voice. Lines in it are preferred, then lines in a voice that sounds alike (`worth`, `suits`, `alike`).
* `js/life/director.js`: a scene casts the sex in which its lines were recorded. `js/missions/scene.js`: a line lasts at least as long as its recording.

## Chants

125 bpm, 7.68 s, `loopStart` .1, `loopEnd` 7.78. `<id>_near` 12 people, `<id>` 55, `<id>_far` 60 dull with cheers under it, `<id>_call` the caller, dry.
More people or more echo sound like wind to a classifier, so there are not more. New words: table `STREET` or `CALL` in `chants.py`, then `record`, `build`.
Syllables were put on other beats than in `SHOUTS` (`game/data/rally.js`) here, length and `bars` are the same; what counts is in `crowd.json`:
busha `- bu|SHA|- bu|SHA`; dor street `- ha|LO na|CHON|-`; eifo street `- be|KAP lan|-|-`; reforma street `re FOR|- ma|mish pa|TIT`;
pshara `LO|ro TSIM|- psha|RA`; ayalon street `- ba|a ya|LON|-`; nilachem street `al ha|de mo|KRAT|ya`.

## Missing (30 December 2026, evening, in v4)

| File | recorded | missing | letters | credits |
|---|---|---|---|---|
| short answers: passing, present, company (`short.py`) | 964 | 1 | 7 | 3 |
| company, present: whole sentences while standing or walking together | 0 | 188 | 5,388 | 2,156 |
| fight, police | 232 | 210 | 13,002 | 5,200 |
| hero | 107 | 135 | 5,240 | 2,096 |
| life, life_things, minds, deeds, citylife | 34 | 1,366 | 58,450 | 23,380 |
| talk2_family, talk2_love | 255 | 822 | 32,019 | 12,807 |
| protest | 216 | 612 | 34,527 | 13,811 |
| street scenes | 343 | 1,238 | 39,454 | 15,782 |
| missions 1 to 7, calls | 0 | 228 | 10,278 | 4,111 |
| table | 131 | 63 | 2,593 | 1,037 |

All of it would cost about 80,000 credits. `make.py todo` writes every line with its price into a file (not in git).
