# Handover: recorded voices

## State on 30 December, step "more people" (unfinished)

- **Done:** 46 new voices tried with one line each (`cast5.mp3`, 638 credits). The owner: the earlier voices were good, many of these are not. After that only sounds without words: 168 laughs, sighs, coughs, "nu", "oy" and so on in 28 voices (483 credits), made with `tools/audio/speech/sounds.py`, cut and checked by programs, not yet in the game.
- **Money:** account 20,134 of 38,349 used, ledger 20,106. The ledger limit is 34,285, so 14,179 credits may still be spent; 4,000 stay untouched.
- **Decided:** nothing more is recorded with the 43 voices of other languages. Those that play people born here go out of `cast.py` and `voices_eleven.json` (they still stand there); at most ten real accents stay, with few lines.
- **Library, searched to the end:** 30 Hebrew voices, all in the game. Two Hebrew speakers are listed under English (Judah Israel, Bo).
- **Next:** 1. take the 43 out, choose the ten accents. 2. Two or three persons out of each Hebrew voice: other acting (tired, hoarse, old, drunk, nervous, slow), and a light change of pitch by playing faster or slower, which leaves no machine sound; persons of one voice never in one scene. 3. `listen5.mp3`, 12 to 15 lines with a list, to the coordinator. 4. Pack the sounds and let people around react with them.
- **Open after that, in this order:** fights, police (Turbo except shouting), `dm_` lines of minds, new answers of life, the four moments of Kaplan, types of the rally, restaurants, street scenes by weight. Not missions 2 to 7, television, workshops.
- Paid recordings (raw) and the list of what is done lie in the scratchpad, `agents/voices/work/raw` and `work/state.json`.

ElevenLabs, voices from its library, paid plan. Models: Eleven v4 (0.4 credits a character) and Turbo (0.2). The key is added by the network, it is
nowhere in the repository. The owner has heard three listening files: chants with caller, a quarrel, drivers in Turbo, the hero, ten single lines
("the voices are huge"). Everything else has only been checked by programs: words (two recognisers), pace, pauses, clipping, background, loudness.
Nobody has judged tone, accent or acting of the other lines.

## The standard (approved, do not change)

| Who | Voice | Model |
|---|---|---|
| hero | Dorian | v4, always |
| police | Nimrod (man), Shani (woman) | v4 when chasing or shouting, else Turbo; megaphone and radio Turbo |
| stage of a rally | Erez, Tamar | v4 |
| radio | Omri | Turbo |
| people of the street | m1-m13, f1-f10, ar_m ar_f ru_m ru_f fr_f en_m, see `voices_eleven.json` | Turbo; v4 for fights, crying, shouting, anything with mood of .6 or more |
| people of the missions | one voice each, list `PART` in `cast.py` | v4 |
| chants, callers | all street voices together, caller by list `CALLER` in `chants.py` | v4 |

Settings: stability .5, similarity .75, seed 1, language he, 24 kHz. Chants: stability .35 and the direction `[shouting]`. An accent or an age is a
direction before the line (`tag` in `voices_eleven.json`), a mood too (`make.py`, `spoken`). Voices with an accent play every kind of person.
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
    python chants.py record|build|beds [ids]     # chants and crowd, crowd.json

Texts come from `game/data`: `dialogue/*` through `tools/dialogue/spoken.mjs`, the rest (short remarks, restaurants, missions, calls) through `more.mjs`.
`ledger.tsv` is the purse: every request is written down before it goes out, above `limit` in `voices_eleven.json` nothing is sent. An answer that was
paid for lies in `SPEECH_WORK/raw` and is never ordered again. If that folder is lost, the finished lines are still in `game/assets/voice`
(`takes.json` remembers them), only the raw takes of the chants would have to be bought again to build them differently.

## In the game

* `voice.json`: line id or key(text) -> `[[file, start, length, voice, "m"|"f" only if the words depend on the listener], ...]`, `voices` with sex, age and
  the voices that sound alike (`near`, measured), `packs` = files with MB, in the order in which the game fetches them.
* `js/audio/voices.js` `next()`: one file after the other while the game runs, the most used first (on foot: remarks, then hero; at a rally: protest).
  At most 60 MB in memory, 10 on weak devices; with data saver none. Nobody waits: what is not here yet shows as text only.
* Whoever has spoken once keeps his voice. Lines in it are preferred, then lines in a voice that sounds alike (`worth`, `suits`, `alike`).
* `js/life/director.js`: a scene casts the sex in which its lines were recorded. `js/missions/scene.js`: a line lasts at least as long as its recording.

## Chants

125 bpm, 7.68 s, `loopStart` .1, `loopEnd` 7.78. `<id>_near` 12 people, `<id>` 55, `<id>_far` 60 dull with cheers under it, `<id>_call` the caller, dry.
More people or more echo sound like wind to a classifier, so there are not more. New words: table `STREET` or `CALL` in `chants.py`, then `record`, `build`.
Syllables were put on other beats than in `SHOUTS` (`game/data/rally.js`) here, length and `bars` are the same; what counts is in `crowd.json`:
busha `- bu|SHA|- bu|SHA`; dor street `- ha|LO na|CHON|-`; eifo street `- be|KAP lan|-|-`; reforma street `re FOR|- ma|mish pa|TIT`;
pshara `LO|ro TSIM|- psha|RA`; ayalon street `- ba|a ya|LON|-`; nilachem street `al ha|de mo|KRAT|ya`.

## Recorded, missing (30 December 2026, texts of `main` 0ba0459)

1,619 lines, 77 minutes, 37 files with 24 MB, and 4 MB chants and crowd: all remarks of passers-by, drivers and restaurants, the hero's everyday lines,
51 conversations and phone calls (the ones the writers rate .9 and better), 17 street scenes, the answers to greetings and small talk, crowd at the rally.

| Subject | recorded | missing | characters v4 | characters Turbo | credits |
|---|---|---|---|---|---|
| street scenes | 343 | 1,110 | 15,524 | 14,787 | 9,167 |
| protest | 216 | 445 | 3,356 | 21,689 | 5,680 |
| fights | 0 | 232 | 12,168 | 588 | 4,985 |
| missions 1 to 7, calls | 0 | 227 | 10,179 | 0 | 4,072 |
| talk2_love, talk2_family | 255 | 822 | 1,315 | 30,692 | 6,665 |
| life, life_things | 34 | 571 | 669 | 22,330 | 4,734 |
| police | 0 | 208 | 1,329 | 9,958 | 2,523 |
| hero | 107 | 135 | 5,240 | 0 | 2,096 |
| minds | 0 | 237 | 1,215 | 6,196 | 1,725 |
| deeds | 0 | 92 | 498 | 3,992 | 998 |
| all | 1,619 | 4,079 | 51,493 | 110,232 | 42,644 |

Paid so far 18,985 credits (346 of them second takes); 19,336 are left on the account, 4,000 of them are the reserve. So about a third of what is
missing can still be recorded. Cheapest gain: greetings of `life`, `pol_stop`, `fight_during`, the first mission.
The table comes from `make.py todo`, every line with its price stands in the file that it writes (not in git).
