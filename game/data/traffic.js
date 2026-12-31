// Which vehicles drive and park, and how often (weights). Names are the types in data/vehicles.js and the 3D models.
export const FLEET = {
  park: [['hatch',34],['sedan',22],['suv',20],['ev',9],['van',5],['pickup',3],['sport',1]],
  yard: [['hatch',30],['sedan',26],['suv',24],['ev',10],['van',2],['sport',2]],
  road: [['hatch',26],['sedan',18],['suv',17],['ev',9],['taxi',11],['van',7],['pickup',3],['bus',5],['sherut',3],['scooter',9],['motorbike',3],['truck',2],['sport',1]],
};
// colours of cars in the streets of Tel Aviv: mostly white, silver, grey
export const PAINTS = [[34,[.93,.93,.92]],[15,[.66,.68,.70]],[13,[.33,.35,.37]],[12,[.06,.065,.07]],[6,[.14,.23,.42]],[5,[.52,.08,.08]],[4,[.74,.70,.62]],[3,[.22,.38,.55]],[2,[.12,.28,.22]],[2,[.80,.42,.12]],[2,[.36,.24,.18]],[1,[.86,.76,.22]]];
/** who stops for somebody, in seconds: bus = at a stop, taxi = from one that is waved down or lets somebody out to the next, pay = until he has got out, van = from one delivery to the next, unload = with hazard lights in the second row, only between these hours, never on Shabbat; vans = at the same time; dash = from one who only runs into a shop to the next, shop = how long he is inside */
export const SERVICE = { bus:[9, 17], taxi:[7, 22], pay:[5, 11], van:[12, 34], unload:[45, 150], hours:[6.5, 18.5], vans:3, dash:[5, 16], shop:[14, 42],
  stay:[50, 220], wait:{ day:[[5.3, 7, 1], [7, 9.8, 5], [9.8, 15.3, 2.4], [15.3, 19.8, 5], [19.8, 23.5, 1.6], [0, .7, .8]], shabbat:[[9.5, 18, .8]] } }; // stay = how long somebody waits for the bus; wait = [from, to, people at a stop]
/** How the streets are driven at certain hours: d = days (0 = Sunday), h = from, to; the first row that fits counts, `on` = only when that is going on (names of rhythm.js live).
 *  near = the cars of the quality level gather within so many metres round the player, so the same number makes a jam or an empty street (120 = ordinary); far = who has passed and is further away than this comes again from the other side; v = speed; horn = how soon somebody sounds the horn (1 = ordinary, 2 = twice as soon);
 *  row2 = cars in the second row with hazard lights at the same time while the driver runs into a shop; take = what he comes back with [thing, weight]; seek = share of those who look for a place to park: slow, on the right; out = taxis that let somebody out rather than pick somebody up; box = share that drives into a full crossing all the same */
export const TEMPER = [
  { k:'rally', on:'rally', near:66, far:190, v:.8, horn:1.7, row2:0, seek:.3, out:.85, box:.12 },
  { k:'rush', d:'01234', h:[7.3, 9.8], near:62, far:180, v:.88, horn:1.7, row2:1, seek:.05, box:.16, take:[['coffee_cup', 5], ['shopping_bag', 1]] },
  { k:'rush', d:'01234', h:[15.8, 19.2], near:60, far:180, v:.88, horn:1.9, row2:2, seek:.08, box:.18, take:[['shopping_bag', 4], ['bouquet', .4]] },
  { k:'friday', d:'5', h:[9, 14.6], near:72, far:190, v:.82, horn:2, row2:4, seek:.16, box:.14, take:[['bouquet', 4], ['shopping_bag', 5]] },
  { k:'out', d:'3456', h:[20.5, 24], near:80, far:210, v:.85, horn:1.2, row2:1, seek:.24, box:.08, take:[['shopping_bag', 1]] },
  { k:'late', d:'0456', h:[0, 3.2], near:86, far:230, v:.9, horn:1, row2:1, seek:.14, take:[['shopping_bag', 1]] },
  { k:'shabbat', d:'5', h:[16.6, 20.5], near:150, v:1.06, horn:.4, row2:0, seek:.02 },
  { k:'shabbat', d:'6', h:[3.2, 17.4], near:150, v:1.04, horn:.4, row2:0, seek:.05 },
  { k:'day', near:104, far:230, v:1, horn:1, row2:1, seek:.06, out:.5, box:.07, take:[['shopping_bag', 4], ['coffee_cup', 2]] },
];
