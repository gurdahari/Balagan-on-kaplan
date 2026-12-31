// Who rides about on light wheels, on what, how fast, and what couriers do. How many there are now says data/rhythm.js (the curves rider, scooter, bike of COMMON, times the area); the engine is js/town/riders.js.
/** curve = the row in COMMON; on = machines with weights (types of data/vehicles.js); v = metres per second from slow to fast; red = share of those who ride on at red when nobody comes; two = share with somebody on the back */
export const RIDERS = {
  courier:{ curve:'rider', on:[['bicycle',5],['scooter',4],['escooter',1.5]], v:[5.8,7.2], red:.45, two:0 },
  rent:{ curve:'scooter', on:[['escooter',8],['bicycle',1.6]], v:[4.8,6.6], red:.3, two:.15 },
  cyclist:{ curve:'bike', on:[['bicycle',1]], v:[3.8,6], red:.2, two:0 },
};
/** a motor scooter is faster and never uses the cycle path */
export const MOTOR = [8.5, 11.5];
/** what one can hire on every kind of machine (names of data/liveries.js), with weights */
export const HIRE = { escooter:[['lime',42],['bird',42],['dott',16]], bicycle:[['metrofun',3],['lime',1]] };
/** colours [paint, second], linear: machines of the companies, the e-bikes of couriers, private bicycles */
export const PAINT = {
  lime:[[.10,.72,.03],[.86,.88,.86]], bird:[[.03,.035,.045],[.75,.78,.80]], dott:[[.80,.84,.88],[.02,.022,.025]], metrofun:[[.01,.25,.05],[.80,.82,.80]], wolt:[[.80,.81,.82],[0,.54,.80]], '10bis':[[.012,.013,.015],[1,.19,0]], courier:[[[.02,.022,.025],[.05,.05,.05]],[[.10,.11,.12],[.02,.02,.02]],[[.30,.31,.32],[.03,.03,.03]]],
  cyclist:[[[.42,.05,.04],[.03,.03,.03]],[[.04,.12,.32],[.6,.6,.6]],[[.03,.18,.12],[.05,.05,.05]],[[.55,.56,.57],[.04,.04,.04]],[[.02,.02,.022],[.45,.25,.05]],[[.62,.42,.05],[.04,.04,.04]]],
};
/** where a courier fetches: kinds of data/shops.js; after how many metres he looks for the house; seconds: wait = outside with the phone, in = inside, ring = at the door of the house, far = the whole stop when nobody is near */
export const STOP = { food:'rest italian asian burger pizza grill fish hummus cafe shawarma falafel bakery gelato juice', house:'flat tower', way:[110, 420], wait:[7, 26], in:[4, 9], ring:[4, 9], far:[14, 34], most:3 };
