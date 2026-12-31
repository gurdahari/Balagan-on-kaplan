# Sense: why people do what they do

The owner, 30 Dec 2026: *"The space of actions has to be enormous, for the people and for the main character. What they find out while they talk must lead them to a conclusion, and to something they do. If two young women walk and talk, that is a sensible and very long conversation, and they cannot suddenly part, that makes no sense. These are only small examples: work out the general rule, repair it in general, and give the characters loads of text and complexity."* Later the same day: injuries of every kind, movements of every kind (climbing, crawling, all sorts of blows) that differ from person to person, numbers of people by place, hour and weekday, small political groups that stand somewhere by chance, accidents with an ambulance.

This page is the rule. Every helper keeps to it; `tools/test/sense.mjs` watches the running street and counts who breaks it.

## Eight sentences
1. **Everybody has a why.** Where from, where to, with whom, until when. A person is a plan with stops (work, coffee, bank, home), never a point that wanders. Whoever stands still for more than a minute waits for something one can see or hear.
2. **Whoever belongs together stays together.** A *company* walks at one pace, waits at the kerb, turns, sits, flees and disappears as one. If one stops, the others stop, or walk on slowly, look back and call. If one is hurt, the others kneel, call for help, ride along. A scene, a quarrel or a crowd takes the whole company or nobody.
3. **Nobody parts without a reason and a goodbye.** The reason comes first ("my bus", "I'm on at six"), then two or three lines, then hug, kiss, high five or wave, a look back. Parted by force (panic, a closed road) they look for each other and phone.
4. **A conversation has a thread.** Somebody wants something: to tell, to ask, to complain, to borrow, to be comforted, to persuade, to gossip, to flirt, to plan. It is about one thing for at least a dozen turns, every line answers the one before it, and one thread leads to the next by a bridge. Two people who walk ten minutes talk ten minutes.
5. **Interrupted is not ended.** A scooter that nearly hits them, a price in a window, a dog, the rally: they react, then somebody says "where were we", and it goes on exactly there.
6. **What one learns changes what one wants.** A line can give a *fact*. Facts make a *conclusion*, the conclusion makes a *deed* one can see: call, turn round, go in, buy, confess, confront, sit down and cry, hug, bet, race to the corner, join the rally or leave it. A conclusion can be wrong, and then there is a second conversation about it.
7. **Deeds and facts go on.** Others saw it, heard it, tell it on with a mistake in it. The hero may overhear, and can use it. People remember faces.
8. **Feelings and bodies change in steps.** From laughing to shouting there are at least three steps. A hurt knee limps the whole evening. Somebody of seventy with two bags does not jump a fence; somebody of twenty who climbs for a hobby does.

## Company
`{ m:[people], tie, plan, way, t0 }`. Ties: friends, best friends, couple (new, old, just quarrelled, first date), sisters, brothers, parent and grown-up child, flatmates, colleagues, boss and worker, neighbours, army friends, study partners, band, running group, dog people, tourists with a guide, carer and the old person. `way`: side by side, arm in arm, hand in hand, one half a step ahead, one pushes a bicycle, one walks backwards while telling, in a row on a narrow pavement (and side by side again behind it). People who are added, drawn, frozen, sent through doors, on to buses or away are always whole companies.

## Threads (`game/data/dialogue/threads_*.js`)
```js
export const THREADS = [ { id:'th_flat', he:'השותף עוזב', en:'The flatmate moves out', tie:['friends','flatmates'], n:2, sex:null, age:['young','adult'], where:['street','bench','cafe'], hour:null, w:1,
  want:{ a:'tell', b:'comfort' },
  facts:{ moves:{ he:'השותף של {a} עוזב בסוף החודש', en:"{a}'s flatmate moves out at the end of the month" }, short:{ he:'חסרים ל{a} אלפיים שקל לשכירות', en:'{a} is two thousand short for the rent' } },
  say:[
    ['a1', 'a', 'טוב, אז קרה משהו.', 'Right, so something happened.', { do:'stop' }],
    ['b1', 'b', 'מה, שוב הדוד?', 'What, the boiler again?'],
    ['a2', 'a', 'הלוואי הדוד. נועם עוזב.', 'I wish. Noam is moving out.', { gives:'moves' }],
    ['b2', 'b', 'מה זאת אומרת עוזב? יש לכם חוזה!', "What do you mean, moving out? You've got a contract!"],
    // 14 to 30 turns; a row may have `if:'proud>.5'` or `if:'!short'`, several rows with the same id are variants, `to:'x9'` jumps
  ],
  ends:[ { id:'lend', needs:['short'], if:'b.kind>.55', say:[...two to six turns...], do:[['b','transfer'],['a','hug','b']], fact:'lent', next:'th_owe' },
         { id:'scheme', say:[...], do:[['both','go','kiosk'],['a','call','landlord']] } ] } ]
```
* Speakers `a b c`. Hebrew with `{man|woman}` for the speaker and `<man|woman>` for whoever is addressed, as in `DIALOGUE.md`; numbers as words; English is a line of its own.
* **At least two ends** per thread, each with a deed. Names inside a story are first names only, invented.
* Also needed as rows of `LINES`: bridges (`br_new`, `br_by_the_way`, `br_forget_him`), little answers (`mm_yes`, `mm_no_way`, `mm_go_on`, `mm_laugh`), "where were we" (`back_to`), reactions to what is around (`see_price`, `see_dog`, `see_ex`, `see_rally`, `see_scooter`), goodbyes (`bye_reason`, `bye_plan`, `bye_last`), and calling somebody who walks too fast (`wait_up`).
* A listener shows it: nods, laughs, stops, hand on the arm, looks away. The one who tells uses the hands.

## Deeds a conclusion can lead to
go to (café, kiosk, bench, beach, rally, home, work, that shop) · turn back (keys, phone, umbrella) · call, message, send money · buy, share, swap, give back, lend · search bag and pockets · hug, kiss, high five, shake hands, push away · sit down, cry, laugh till it hurts · confront, apologise, hide from, follow, wait for · photograph, film, show the phone · ring a bell, knock, ask the way, ask the hero · take a scooter, a taxi, the bus · bet, race, dance, imitate somebody · help, call an ambulance, call the police · join, leave, argue at a stand · split up with a goodbye.
A deed is done with the verbs of `life` and the moves of the minds; a new one is added there, not in a thread.

## How much
Numbers by place, hour and weekday are data (`game/data/town.js`): Dizengoff at one in the morning on a Friday is full, HaHashmonaim is empty; Shabbat morning is quiet with people on the way to the synagogue, dogs and runners; Sunday at half past eight everybody has a coffee and is late; Saturday evening Kaplan. By chance, a few times a week, something small and public stands somewhere: a dozen people with signs, a table with a petition, a prayer stand, a drum circle, a farmers' stand, a silent row. All camps and causes get the same number, wit and dignity.

## Limits
As in `PLAN.md`: invented people, no children, nothing sexual, no slurs, both camps equal, crime belongs to single characters, nobody is rewarded for hurting somebody over an opinion. Injuries are shown by how somebody moves, holds and sounds, by a bandage and a stain, never as gore.
