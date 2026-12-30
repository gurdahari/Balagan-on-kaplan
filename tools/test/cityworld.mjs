// The city for tests without a browser: real businesses and street names from the map data, houses as points at sensible places. Used by day.mjs and chains.mjs
import fs from 'node:fs';
import { City } from '../../game/js/life/citylogic.js';
import { hash } from '../../game/js/core/util.js';
const at = f => new URL('../../game/assets/city/'+f, import.meta.url);
export function cityWorld() {
  const biz = JSON.parse(fs.readFileSync(at('biz.json'))), names = JSON.parse(fs.readFileSync(at('city.pack.json'))).meta.names.filter(n => n[0]), streets = names.map((n, i) => [n[0], n[1], hash(i, 1)*1900-1000, hash(i, 2)*1500-700]), near = (x, z) => { let b = null, d = 1e12; for (const s of streets) { const q = (s[2]-x)**2+(s[3]-z)**2; if (q < d) { d = q; b = s; } } return b; }, houses = [];
  for (let i = 0; i < 60; i++) houses.push([hash(i, 3)*1500-700, hash(i, 4)*1200-500, 1000+i, i%3 === 0 ? 'office' : i%11 === 0 ? 'hotel' : i%5 === 0 ? 'flat' : 'tower']); return new City({ shops:biz.list.map(b => [b[0], -b[1], biz.kinds[b[2]]]), houses, streets, street:near });
}
