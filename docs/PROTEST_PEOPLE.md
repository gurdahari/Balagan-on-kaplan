# Who comes to Kaplan: research and what to build (30 Dec 2026)

The owner wants sharp types on both sides, like GTA: more older, Ashkenazi, secular people at the evening of 2023, big families and tough guys at the evening of December 2026, and more violence there. This page says what is documented, what is only a stereotype, and how both become the game.

**Rules.** Satire of *types*, both camps equally sharp and equally loved. Trouble, crime and violence belong to single characters and small gangs, never to an origin, a religion or a whole camp; every origin appears in every role on both evenings. No slurs, no hate chants (some were documented: they are not in the game, the noise stays without words), no real persons or real fan groups, nobody under 18 (about half of the real arrests were minors: ours are 18 to 25), no reward for hurting somebody over an opinion.

## What is documented
| Subject | Evening 2023 (against the overhaul) | Evening Dec 2026 (against the Eisenkot government) |
|---|---|---|
| Age | 55+ about half of the participants [1]; 39.5 % of Jews over 65 took part, all adults 23 % [2]; mean age 54 in a sample of 4,036 protesters (not representative) [3]; adults up to 34 the second peak | no survey found; reports speak of young people on the Ayalon [4]; 137 of 255 arrested were minors [5] |
| Origin, religion | secular 75 %, among Jews 51 % Ashkenazi and 26 % Mizrahi, hardly any Haredim [1]: **so a quarter is Mizrahi** | no survey found; religious organisers and settlers were prominent at the rallies of 2023 for the reform [6]; Druze joined on 26 Dec [7] |
| Women | 25 % of women, 21 % of men took part [2] | no number found |
| Size | 80,000 to 200,000 on the big evenings | 12, 19 and 26 Dec: tens of thousands, one channel says 100,000 to 150,000 |
| Violence | Ayalon blocked, bonfires, water cannon, mounted police; most evenings without injured; in single cases attacks from this camp too: reporter of Channel 14 attacked in May 2023 [8], flares at the house in Caesarea in Nov 2024, four accused [9] | **clearly more:** 19 Dec: 45 to 53 arrested, 43 officers hurt, police car burnt, six hours on the Ayalon, stones, iron bars and fences thrown [5]; 26 Dec: about 100 arrested, 123 treated, 37 of them officers [10]; at least eight reporters attacked in a week [11]; Arab drivers attacked [12]. Against it: 2,000 officers, 300 in plain clothes, horses, water cannon, stun grenades |
| The public | - | 53 % support the rallies, most of them only without violence; 7 % justify violence [13]: **so most who come are peaceful** |

Where no survey was found, the mix below is my estimate and marked "est.".

## The mix (data in `game/data/rally.js`)
| | 2023 | Dec 2026 |
|---|---|---|
| looks 55 or older | .45 | .20 est. |
| looks 18 to 25 | .12 | .38 est. |
| kippa (men) | .05 | .46 est. (as now), black hat .11 |
| comes alone or as a couple / friends of 3 to 6 / big group of 10 to 25 | .45 / .45 / .10 | .25 / .45 / .30 est. |
| temperature of the evening (0 calm .. 1 riot) | .35 | .80 |
| share who ever take part in trouble | 1 % | 3 % |

## Types, evening 2023
1. **The retired squadron**: five friends of 70 in the same jacket, thermos, folding chairs, military timing for every chant.
2. **Dr. Ruth of Ramat Aviv**: corrects the spelling on other people's signs, whistle on a cord, knows every article of the Basic Laws.
3. **The kibbutz bus**: thirty people of 65+, sandals in December, egg sandwiches, oranges from their own trees, one accordion.
4. **Start-up team**: hoodie, power bank, coffee for 24 shekels, "after the exit I leave for Lisbon", still here every week.
5. **Reservist in the brown shirt**: hoarse, carries the drum, has organised the shifts in a table.
6. **Drum circle**: women of 50 to 60, better rhythm than any band.
7. **The accountant from Holon**: Moroccan family, Likud home, came once "only to look", now holds the megaphone.
8. **The student with the pink flag** and her grandmother, who shouts louder.
9. **The professional neighbour**: lives on Kaplan, hates the noise, agrees with every word.
10. **The tycoon with a sign about equality**: driver waits round the corner, builder of towers, has "a small matter" with the tax office. *(the crook of this camp)*
11. **The hothead with the flare**: 24, mask, wants to be on the news; the older ones pull him back by the sleeve. *(trouble)*
12. **The bonfire crew**: three men with pallets and a lighter on the Ayalon, argue about how to stack wood.

## Types, evening December 2026
1. **The family Shalev from the moshav**: twenty-three people, one tribe: grandmother in a chair on the pavement as chief of staff, pots of rice, cousins with the same shirt, everybody feeds everybody, also police and people from the other camp.
2. **The brothers with the van**: loudspeakers bigger than the van, Mediterranean pop, tea with mint, sell and give away flags.
3. **The veteran of the branch**: 68, member number 214, was at every rally since 1977, keeps a folder with photos.
4. **Yeshiva friends**: circle dance, guitar, lost bus.
5. **The lawyer from Petah Tikva**: suit, live stream, "gentlemen, everything is on record".
6. **Women of the hill**: head scarves, prams without child (carry the food), organise rides for four hundred.
7. **The professor who changed sides**: tweed, footnotes, was on Kaplan in 2023 too, explains the difference to nobody in particular.
8. **The Druze delegation**: flag, moustaches, best coffee of the evening.
9. **The Russian chess player**: folding table, plays against both camps, never looks up.
10. **The macher with two bodyguards**: gold chain, "I know everybody", wants one photo beside the stage and gets nervous when a policeman says hello. *(the crook of this camp)*
11. **Stand Zero**: twenty lads of 18 to 25, invented fan club, drum, scarves over the face, fireworks; look for a fight, run when it comes. *(trouble)*
12. **The brothers Shelo**: two debt collectors who come because it is crowded, collect here too; carry no opinion at all, and stand on Kaplan in 2023 as well. *(crime, both evenings)*

Crime of both evenings, without a camp: pickpockets, sellers of fake flags, the scooter thieves, the ticket seller for a free rally.

## Violence: how an evening gets hot
`temperature` drives one curve per evening; the player can heat it up or cool it down.
1. **19:00 to 21:00 rally**: 97 % peaceful on both evenings. Single quarrels, pushing at the fence, bottles only above .6.
2. **21:00 the move**: a stream of people towards the Ayalon ramp; the van calls "stay together", families go home.
3. **Road**: sitting down, bonfires; above .6 also fireworks at police, fences pulled down, stones and bars from Stand Zero; a police car can burn (2026 only, once an evening at most).
4. **Police**: warning by loudspeaker, plain clothes officers pull out single people, horses, water cannon, stun grenades, arrests in the mall doorway; also mistakes: peaceful people get wet and hurt, the police inspector's office hears about it.
5. **Aftermath**: hoses, burnt patch, lost shoes, father looks for his son, first news at 23:00 with what the player did.

Moments for the player (every one with a good way out): **reporter surrounded** (stand between, film, lead away; the interview afterwards), **driver stuck in the crowd and threatened because of who he is** (get him out through the side street; a man with a kippa and the grandmother of the Shalevs help), peaceful father against the lads of Stand Zero, policeman alone on the ground, girl with a stun grenade ringing in her ears, macher loses his wallet, hothead of 2023 drops his flare into the bonfire crew's pallets, both camps meet at the same falafel stand.
Attacking people for their opinion or origin brings police at once, no money, no points; helping brings respect from **both** camps.

## Who builds what
- `protest`: mix, groups, the 24 types as named figures with a place on the street, temperature curve, the gangs, the moments with the police.
- `people`: older figures (grey and white hair, glasses, folds, slower walk, bent back), the shirts of the Shalevs and of Stand Zero, jackets of the squadron.
- `scenes`: the moments for the player. `minds`: temperature spreads from person to person. `talk1`, `talk2`, `voices`: their lines, after the types stand.

## Sources (seen as search extracts, the pages themselves mostly refuse automatic reading)
1 IDI/Yedioth survey, Feb 2023, second hand: https://www.jewishpress.com/news/left-vs-right/survey-who-actually-participates-in-the-anti-judicial-reform-protests/2023/02/03/ ·
2 Ayalon and Okun, J. Gerontology B 2024 (cites IDI, March 2023): https://academic.oup.com/psychsocgerontology/article/79/2/gbad172/7468474 ·
3 https://pmc.ncbi.nlm.nih.gov/articles/PMC11894752/ ·
4 https://timesofisrael.com/saturday-night-fever-how-tel-avivs-main-road-becomes-a-weekly-battleground-for-right-wing-rioters ·
5 https://www.haaretz.co.il/news/politi/2026-12-20/ty-article/.premium/000001a2-902c-de99-a1bb-96fd80950000 , https://www.kipa.co.il/חדשות/פוליטי/1239894-0/ (149 officers hurt and 255 arrested in three weeks) , https://www.kikar.co.il/news/tel-aviv-protest-clashes-ayalon-reopened ·
6 https://www.timesofisrael.com/religious-settler-groups-lead-charge-on-thursdays-pro-overhaul-million-march/ ·
7 https://www.israelnationalnews.com/news/439612 ·
8 https://www.timesofisrael.com/reporter-for-right-wing-network-attacked-while-covering-anti-government-protest/ ·
9 https://www.jns.org/four-face-terror-charges-after-flare-launch-at-pms-residence/ ·
10 https://www.israelhayom.com/2026/12/27/night-of-riots-in-tel-aviv-leaves-nearly-100-arrested-123-injured/ ·
11 https://rsf.org/en/israel-least-eight-reporters-threatened-and-assaulted-anti-government-protesters-one-week , https://cpj.org/2026/12/right-wing-israeli-protesters-assault-kick-journalists-as-new-government-voted-in/ ·
12 https://www.kyivpost.com/analysis/93728 ·
13 https://www.inn.co.il/news/713526
