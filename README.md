# GTA TEL AVIV: קוד המקור (source code)

<div dir="rtl">

**רוצים לשחק? המשחק עצמו כאן: https://gurdahari.github.io/gta-tel-aviv/**

המאגר הזה הוא רק הסדנה שבה בונים את המשחק. המשחק המוכן, הדף שלו וההורדות נמצאים במאגר [gta-tel-aviv](https://github.com/gurdahari/gta-tel-aviv).

</div>

**Play in the browser: https://gurdahari.github.io/gta-tel-aviv/**

**Download for Windows and Mac:** [Windows](https://github.com/gurdahari/gta-tel-aviv/raw/downloads/GTA-TEL-AVIV-Windows.exe), [Mac with an Apple chip](https://github.com/gurdahari/gta-tel-aviv/raw/downloads/GTA-TEL-AVIV-Mac-Apple.dmg), [Mac with an Intel processor](https://github.com/gurdahari/gta-tel-aviv/raw/downloads/GTA-TEL-AVIV-Mac-Intel.dmg). How to get past the warning of an unsigned program: [page of the game](https://github.com/gurdahari/gta-tel-aviv#readme)

![Kaplan Street on a Saturday evening](docs/img/protest_2026.jpg)

An unofficial, non-commercial fan game in the browser: an open world on the real streets around **Kaplan Street, Habima Square, Sarona and the Azrieli Center** in Tel Aviv. Drive, ride a scooter, walk, get into trouble, buy falafel in the mall, watch a comedy at the theatre, and stand among tens of thousands of people at a demonstration. Every Saturday a stage goes up on Kaplan Street and at 19:00 the crowds are there: one Saturday the left, the next one the right. Hebrew and English.

**Developer: Gur Dahari** (מפתח: גור דהרי). It is not made by, supported by or connected to Rockstar Games or Take-Two Interactive. All characters, brands, music and art are original; both political camps are treated alike.

<div dir="rtl">

## בעברית

משחק מעריצים לא רשמי ולא מסחרי בדפדפן: עולם פתוח ברחובות האמיתיים סביב קפלן, הבימה, שרונה ועזריאלי. נוהגים, רוכבים על קורקינט, הולכים, מסתבכים, קונים פלאפל בקניון, נכנסים להצגה ועומדים בתוך עשרות אלפי אנשים בהפגנה. בכל שבת בונים במה בקפלן, ובשעה 19:00 כבר מגיעים ההמונים: שבת אחת הפגנה של השמאל ושבת אחת של הימין.

</div>

| | |
|---|---|
| ![Arriving at the Azrieli mall](docs/img/azrieli.jpg) | ![Falafel in the mall](docs/img/falafel.jpg) |

## Play

- Open page of the game: https://gurdahari.github.io/gta-tel-aviv/
- The three Windows and Mac downloads above load about 156 MB on first launch. The game then works offline and installs updates in the background for the next launch.
- On your own computer: `cd game && python3 -m http.server 8000`, then open http://localhost:8000. There is no build step.
- A computer with a current Chrome, Edge or Firefox is best. Phones and tablets get controls on the glass, but the game is heavy for them.

| Keys | |
|---|---|
| W A S D / arrows | walk, drive |
| mouse | look around, click: hit |
| Shift, Space | run, jump (handbrake in a car) |
| F, E | get in and out of vehicles, use things: buy, sit, talk, lift, cash machine |
| 1 to 6 | in the protest: chant, clap, jump, phone light, flag, heckle |
| H, L, C, Esc | horn, lights, camera, menu |
| R, Y | change radio station (hold R for power), skip to the next track |

The car radio starts on Israeli Mix unless you saved a station or switched the radio off. The four original instrumentals are stored as MP3s in `game/assets/audio/radio_tlv_*.mp3`. To add your own local songs, open Settings → My Radio → Add files.

## In this repository

- `game/` the game: plain JavaScript modules with three.js and Rapier. Texts, shops, prices, slogans and vehicles are in `game/data/`, easy to edit.
- `tools/` everything that builds the city, buildings, people, vehicles, sounds and films.
- `docs/` plan and state (`PLAN.md`), formats and rules.
- `CREDITS.md` sources and licences.
