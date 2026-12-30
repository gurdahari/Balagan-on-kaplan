# brain: reactions that belong to the place, the hour and the moment (30 Dec 2026, 16:30)

The owner, today, in short: *people's reactions have to be logical for the situation. They may still be crazy reactions, only always related to the space, the place, the time and what is going on, and an AI engine.* Earlier: *an original AI that wakes up when you are near somebody, you can talk to them and provoke them, and the AI understands from it what the character should do; look for a light AI and give every character and every political position its own knowledge (RAG).*

Copy: `/home/user/wt/brain`, branch `work/brain`, port 8824. Read first: `docs/orders/README.md`, `rules.md`, `docs/SENSE.md`, `docs/MINDS.md`, `docs/DIALOGUE.md`, then `game/js/audio/lines.js` (`pick`), `audio/talk.js`, `life/minds.js`, `life/ears.js`, `life/react.js`.

## What is wrong today
`Lines.pick()` takes a line of the right *kind* nearly by chance: chance x 1.2, mood, role, recorded or not. Place and hour only forbid ("rally", "night"). So somebody at the kerb in the rain says what anybody could say anywhere.

## What you build
Everything runs in the browser of a weak computer: no cloud, no key, nothing that is typed leaves the machine, no large language model (a downloaded one of 300 MB and more would need the owner's word first).

1. **The situation** (`js/life/situation.js`): for people within about 15 m, a few times a second, and once more at the moment somebody opens the mouth. One small object with atoms and weights, the near and the new weigh most:
   * where: street, kind of place, what is within four metres (shop with name and kind, bench, stop, crossing, scooter lying on the pavement, building site, queue, dog, police, sea later), what can be seen from here (rally, tower, smoke, siren light);
   * when: hour, weekday (Friday noon, Shabbat, Sunday morning), season and date of the evening, rain, wind, heat;
   * what has just happened within 40 m and two minutes: the events of `minds` and `scenes`, who did it, how bad;
   * who I am: job, age, camp, mood, needs, plan (from where, to where, late or not), what I hold and wear, wet, hurt, with whom;
   * who the other one is: stranger, seen before, friend, boss, officer, or the hero (running, wet, bandaged, armed, sign in the hand, stolen scooter, what he did in the last minutes, how close, how long he has been staring).
2. **The light AI** (`js/life/brain.js`, `tools/brain/`): meaning as numbers. Here, once, with a good open sentence model (licence MIT or Apache, from huggingface.co, for example multilingual-e5; note licence and source in `docs/CREDITS.md`): every line of `data/dialogue` and every atom of the situation becomes a vector; reduced to about 64 numbers of 8 bits. In the game: situation = weighted sum of its atoms, and a line is chosen by
   `true here and now (hard) + nearness of meaning + fits the character + not heard lately + recorded voice`.
   * Hard means: nothing that is not true (no "good morning" at night, no rain in the sun, no sea at Azrieli, no "you ran me over" to somebody who did not). Write the few conditions a line needs beside it, found by rule from its words and corrected by hand where the rule fails.
   * **Wild, but attached**: depending on humour and temper somebody takes the crooked line instead of the obvious one, but only one that touches at least one strong atom of the situation. A lady who tells the scooter on the pavement that it has no manners is right; a sentence about tahini out of nowhere is not, unless somebody eats.
   * `Lines.pick` keeps its name and its callers; your score goes inside. Below a threshold: a sound without words or nothing. Silence is better than nonsense.
3. **Understanding the player.** He picks a deed (greet, provoke, calm, ask ...), and he can write to somebody: a field that opens with Enter while he is bound to a person (`g.focus`, helper `minds` makes that in `life/present.js`), short Hebrew or English, slang, no vowels, typing mistakes. A small model of your own (letters in groups, hashed, at most 2.5 MB, trained here to imitate the large one) turns it into the same 64 numbers in under a millisecond: about 40 intents (greet, ask the way, ask an opinion, praise, joke, insult, threaten, flirt, apologise, offer, ask for money, buy, confess, brag, lie, say goodbye ...), about 60 topics, the tone. Test: 400 sentences written by you as people really type; at least 85 percent of the intents right; the ones that go wrong are listed.
4. **Knowledge of every character (RAG).** Per role, camp, age and job 20 to 30 short facts and opinions as rows (`data/brain/facts_*.js`), plus what this person has lived through (`mind.mem`, news of the day, what the hero did to him). An answer is looked up there: what do I know or think about what he has just said, here and now. Both camps equal in number, wit and dignity, no real person speaks, no slurs, no invitation to violence.
5. **What follows.** The answer is never only a sentence: body (turns, steps back, laughs, points, walks off, calls somebody over, films, calls the police), voice, and what stays in the mind. The choice of the deed remains with the minds: you give them what was understood and how it fits.

## Who does what
`minds`: nearness, turning, time (`present.js`), companies, threads. You: which words and which reaction. `voices`: records; lines you miss go to `voices` as a list (at most 250 now, most used first), written by you in the way of `docs/DIALOGUE.md`, places by name only for Kaplan, Azrieli, Habima, Dizengoff, Ibn Gabirol, Rothschild, Sarona, Ayalon.

## Proof
`tools/brain/judge.mjs`: 300 situations (200 built, 100 taken from the running game). For each: the line that would come today, the line that comes with you, three runners-up, the atoms it touches. By rule: how many say something untrue (today / with you, goal: under 1 percent). Then read 100 of them yourself, aloud in your head, and count honestly: would somebody say that here and now, wild ones included. Time per choice below .3 ms for one person, all people together below .4 ms a frame.

Steps, push after each: 1 and 2 with the numbers of today and after (tell `main`, it goes into the game at once), then 3, then 4 and 5. Ordinary limits: `docs/PLAN.md`.
