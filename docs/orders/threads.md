# talk1 and talk2: long conversations of people who are together (30 Dec 2026, 17:10)

The owner, today, in short: *if two young women walk and talk, it has to be a logical and very long conversation, and they cannot suddenly part. These are only small examples: derive the general rule. What people find out in a conversation leads to a conclusion and to something they do.* Earlier: *thousands of sentences and whole, full dialogues of random people in Tel Aviv, as one reads them in the city's groups.*

The machine is ready and joined (`js/life/company.js`, `converse.js`, helper `minds`): companies stay together, walk, sit, speak a thread from its first to its last line, stop when somebody has to stand still, and do what the end says. **What is missing is what they say: six threads exist.** You write them. No browser is needed.

Read first: `docs/orders/rules.md`, `docs/SENSE.md`, `docs/MINDS.md` (section "Threads": the format with every option), `docs/DIALOGUE.md` (tone, spelling for the voices, limits), then `game/data/dialogue/threads_minds.js` as the example and `game/data/company.js` (TIES, ACTS, DUETS, DEEDS, PLACES). Your old single conversations in `talk1.js` / `talk2*.js` are a store of ideas and lines, not something to repeat.

| | file | subjects | ties |
|---|---|---|---|
| talk1 | `game/data/dialogue/threads_city.js` | flat, rent and flatmates; money, debts, side jobs; work, boss, layoffs, start-up, night shift; buses, light rail, parking, scooters; body, doctor, Pilates, sleep; neighbours, building committee, building sites; dogs and cats; parents who need help; moving abroad and coming back | friends, flatmates, colleagues, boss, neighbours, parent, siblings, study, running |
| talk2 | `game/data/dialogue/threads_heart.js` | first date, stood up, exes, marriage or not, jealousy, secrets, coming out, divorce, weddings and who pays; friendship that cracks and heals; nights, bars, what happened yesterday; food; faith and Friday dinner; politics inside one family and between friends, both sides with the same wit and the same good points; reserve duty and what one does not say; mourning (short, respectful) | couple (all kinds), date, best, sisters, brothers, family, band, army, colleagues, tourists |

**In this step: twenty threads each**, 24 to 40 turns (two to four minutes), two or three ends each. Five of them for three people (`n:3`), five that begin while sitting (`bench`, `cafe`, `bar`), three that only fit an evening, two that are carried on in a second thread (`next` or `needs`).

What makes one good:
1. **It could only go on like this.** Every line answers the one before it; something is found out about every four lines; nobody forgets what was said. Read it aloud as each of them.
2. **It leads somewhere.** The end follows from the facts and from the character (`if`), and something is done: somebody calls, sends money, goes to the boss's street, hugs, gives the ring back, buys the ticket. Two different people reach two different ends.
3. **It is from here and now**: December 2026, Tel Aviv, real prices, how people of that age, origin and trade speak today. Half sentences, interruptions, a joke at the wrong moment. Characters of all origins, in all roles, never as a caricature; crime and violence never hang on an origin or a camp.
4. **Crazy is welcome** as long as it hangs on something real in the conversation or in the place.
5. The street may break in: every six to eight lines one turn with a condition or a deed that uses where they are (somebody passes, a bus is loud, a cat, rain, the smell of a bakery), in general words, so that it fits every street.
6. Limits as always: no real people, no politicians' names, no slurs about groups, nobody under 18, no advice how to hurt oneself or others, 7 October only as a quiet fact in somebody's life, never as material for a joke.

Check with `node tools/dialogue/check.mjs` (0 errors), `threads.mjs` (table), and read five of them aloud with `threads.mjs <id> ff`, `fm`, `mm`. Push after every five threads. Report: number of threads, turns, seconds of speech, the three you like most in five lines each, open points. Then stop.

Money for voices: about 6,000 credits are free this month (15,000 letters). Mark the ten turns of each thread that matter most with nothing, simply order your file by quality: the best threads first; `voices` records from the top.
