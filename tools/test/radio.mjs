// node tools/test/radio.mjs — station data, old saves and the car controls without a browser.
import assert from 'node:assert/strict';
import { readFileSync, statSync } from 'node:fs';
import { Radio } from '../../game/js/audio/radio.js';
import { STATIONS } from '../../game/data/radio.js';

const audio = new URL('../../game/assets/audio/', import.meta.url);
const index = JSON.parse(readFileSync(new URL('audio.json', audio)));
for (const station of STATIONS) {
  assert.ok(station.list.length && station.he && station.en);
  for (const name of station.list) {
    const e = index[name];
    assert.equal(e.kind, 'radio', name);
    assert.equal(e.station, station.id, name);
    assert.ok(e.title && e.titleHe && statSync(new URL(e.file, audio)).size > 0, name);
  }
}

let saved = null;
globalThis.localStorage = {
  getItem: key => key === 'bk.radio' ? JSON.stringify(saved) : null,
  setItem(key, value) { assert.equal(key, 'bk.radio'); saved = JSON.parse(value); },
};
const car = { type:'sedan' };
const game = { player:{ car }, sound:{ ready:true, ctx:{ currentTime:3 }, play() {} }, time:0 };
const old = ['med','hiphop','techno','jazz','surf','my'];
for (const [key, id] of [...old.entries(), [-1, undefined], [null, 'tlv'], ['my','my'], ['unknown','tlv']]) {
  saved = key;
  assert.equal(new Radio(game).st?.id, id);
}
const radio = new Radio(game), played = [];
radio.play = (station, time) => played.push([station.list[station.i], time]);
radio.show = () => {};
radio.enter(car);
game.time = 1.2;
radio.update(.016);
assert.equal(played[0][0], 'radio_tlv_1');
for (const i of [2, 3, 4, 1]) {
  radio.nextTrack();
  assert.deepEqual(played.at(-1), ['radio_tlv_' + i, 0]);
}
radio.next();
assert.equal(new Radio(game).st.id, 'med');
radio.off();
radio.nextTrack();
assert.equal(played.length, 6);
assert.equal(new Radio(game).k, -1);
radio.enter({ type:'scooter' });
radio.turn();
assert.ok(!radio.press);
console.log('Radio stations, saved choices, skip, wrap and off passed.');
