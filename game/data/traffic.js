// Which vehicles drive and park, and how often (weights). Names are the types in data/vehicles.js and the 3D models.
export const FLEET = {
  park: [['hatch',34],['sedan',22],['suv',20],['ev',9],['van',5],['pickup',3],['sport',1]],
  yard: [['hatch',30],['sedan',26],['suv',24],['ev',10],['van',2],['sport',2]],
  road: [['hatch',26],['sedan',18],['suv',17],['ev',9],['taxi',11],['van',7],['pickup',3],['bus',5],['sherut',3],['scooter',9],['motorbike',3],['truck',2],['sport',1]],
};
// colours of cars in the streets of Tel Aviv: mostly white, silver, grey
export const PAINTS = [[34,[.93,.93,.92]],[15,[.66,.68,.70]],[13,[.33,.35,.37]],[12,[.06,.065,.07]],[6,[.14,.23,.42]],[5,[.52,.08,.08]],[4,[.74,.70,.62]],[3,[.22,.38,.55]],[2,[.12,.28,.22]],[2,[.80,.42,.12]],[2,[.36,.24,.18]],[1,[.86,.76,.22]]];
/** who stops for somebody, in seconds: bus = at a stop, taxi = from one that is waved down or lets somebody out to the next, pay = until he has got out, van = from one delivery to the next, unload = with hazard lights in the second row, only between these hours, never on Shabbat; vans = at the same time */
export const SERVICE = { bus:[9, 17], taxi:[7, 22], pay:[5, 11], van:[12, 34], unload:[45, 150], hours:[6.5, 18.5], vans:3 };
