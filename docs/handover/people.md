# people: where the work stands (31 Dec 2026)

How it works: `docs/handover/characters.md` (figures, looks, far crowd, faces), `docs/MOTIONS.md` (all motions).

**Done**
* Faces: 32 invented grown-ups (`tools/characters/facelist.py`), six heads of Rocketbox stay. Skins have the brightness of real skin, so faces keep their features in the sun.
* Hair: every hairline, beard and brow ends in single hairs (one picture of strands for all heads, see `characters.md`); crops, shaved sides, thin crowns and curls show since 31 Dec, before that every man wore the same full cap. White hair keeps its strands, black hair is never black. Men in uniform have short hair, women in uniform tie it.
* Near and far are the same person: skin, cut of hair, beard, jacket, trousers, shoes; street and rally, 2023 and 2026.
* Who walks where: `AS` (type of walker -> kinds of people) and `AT` (street -> more or fewer of them) in `game/data/street.js`; guards at open gates, street cleaners, soldiers in uniform without weapons, tradesmen, runners, tourists, older people with a trolley.
* Motions looked at one by one: phone, cup, calls, trolley, bags, cane, low wall, cigarette, vape, bitten nails, dropped things, hug (now 48 cm apart, the hands lie on the back), cheek kiss, `rega`, `g_what`, `g_soso`, `g_oy`, `g_big`, `g_enough`.

**Tests in the session scratchpad** `agents/people/`: `js/who.js` counts kinds of people per street (`window.__wh = { h, d, n, at }`), `look.sh name x z hour` finds the fullest view, `near.sh name type hour` shows the nearest one of a type or kind, `acts.sh` a row of motions, `lu.sh` a row of people, `auto.sh name` the contact sheet of all heads from 1.5 m at 13:00 and 20:00 with the cost of a frame before and after (works on over several browsers), `emu.py out head:colour:beard` what the shader makes of a head, flat, without a browser, `fc.sh` the same people near and far.

**Open**
* Fingers are merged, so `rega` shows a fist held up instead of the fingertips together.
* Women have fewer figures with shirts that take a print than men; guards who are women wear the vest without words.
* Frame cost of the new far crowd was not measured on a real graphics card.
