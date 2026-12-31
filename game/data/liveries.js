// Which companies drive through Tel Aviv in December 2026. game/js/vehicles/livery.js dresses every car that the city itself puts on the street.
// Pictures: tools/vehicles/brands.py (names there and here are the same). Bodies and signs: extras of the models, tools/vehicles/liveries.py.

/** second colour of the vehicles of the state: stripes of the police, of Magen David Adom, of the water cannon */
export const STRIPE = { police:[.008,.061,.392], policebike:[.008,.061,.392], ambulance:[.761,.017,.010], watercannon:[.016,.040,.078] };
/** outfits of a type: name -> extras of its model that are drawn with it */
export const FITS = {
  van:{ sign:['sign'] }, truck:{ box:['boxbody'], refuse:['refuse'], tow:['tow'], towed:['tow','towed'], tipper:['tipper'], fire:['fire'] }, bus:{ ad:['ad'] }, taxi:{ app:['app'] }, sherut:{ num:['num'] }, hatch:{ share:['share'], school:['school'] },
  scooter:{ box:['box'] }, escooter:{ hire:['zuz','steer_zuz'] }, bicycle:{ hire:['basket'], basket:['basket'] },
};
/** [weight, firm, outfit, first colour, second colour]; firm null = nobody's, a colour left out = as the car is */
export const FIRMS = {
  van:[[46], [6,'post','sign','#f4f4f2'], [4,'dhl','sign','#ffcc00'], [2,'ups','sign','#3c2415'], [2,'fedex','sign','#f4f4f4'], [6,'shufersal','sign','#f4f4f2'], [3,'tnuva','sign','#f4f4f2'], [4,'bezeq','sign','#f2f3f3'], [3,'hot','sign','#f2f3f3'], [3,'partner','sign','#f2f3f3'], [4,'iec','sign','#f4f4f2'],
    [3,'cheetah','sign','#f4f4f2'], [4,'city','sign','#f4f4f2'], [3,'angel','sign','#f4f4f2'], [3,'berman','sign','#f4f4f2'], [2,'strauss','sign','#f4f4f2'], [2,'sano','sign','#f4f4f2'], [2,'tadiran','sign','#f4f4f2'], [2,'ksp','sign','#1c1c1e'], [6,'hfd','sign','#f4f4f2'], [3,'ramilevy','sign','#f4f4f2'], [2,'tivtaam','sign','#f4f4f2'], [3,'tami4','sign','#f4f4f2'], [2,'meiavivim','sign','#f4f4f2'], [2,'yes','sign','#f4f4f2']],
  truck:[[6], [7,'cola','box','#e4101c','#e4101c'], [6,'tnuva','box','#f3f4f4','#a9dcf5'], [6,'shufersal','box','#f3f4f4','#f4f4f2'], [4,'osem','box','#f3f4f4','#ffc81e'], [4,'strauss','box','#f3f4f4','#f4f4f2'], [3,'goldstar','box','#7a1018','#8a1018'], [3,'neviot','box','#f3f4f4','#2f86c8'], [4,'post','box','#d2122e','#f4f4f2'], [3,'ramilevy','box','#f3f4f4','#d2141e'], [3,'heineken','box','#f3f4f4','#0a6b34'], [1,'fire','fire','#b3121a','#b3121a'],
    [8,'city','refuse','#f3f4f4','#2f7d46'], [3,'shagrir','tow','#f3f4f4','#e8841c'], [7,'shagrir','towed','#f3f4f4','#e8841c'], [6,null,'tipper','#e8a01c','#d8641c'], [5,null,'tipper','#f3f4f4','#2f5d8c'], [4,null,'tipper','#b5402b','#5a5d60']],
  taxi:[[30], [44,'gett','app'], [26,'yango','app']],
  hatch:[[900], [46,'autotel','share','#f4f4f2'], [22,'school','school','#f1f0ec'], [5,'inspector','share','#f4f4f2'], [4,'remax','share','#f4f4f2'], [3,'anglosaxon','share','#f4f4f2'], [6,'sixt','share','#f4f4f2']],
  sherut:[[40,'4','num'], [40,'5','num'], [12,'16','num'], [4,'51','num'], [4,'66','num']],
  scooter:[[46], [24,'wolt','box','#f3f4f2','#00c2e8'], [12,'10bis','box','#1a1c1f','#ff7a00'], [4,'mishloha','box','#f3f4f2','#e6222e'], [3,'haat','box','#f3f4f2','#f0322d'], [4,'dominos','box','#f3f4f2','#0b648f'], [3,'pizzahut','box','#b51d1d','#1c1c1e'], [2,'mcdonalds','box','#f3f4f2','#c8102e'], [2,'japanika','box','#1a1c1f','#161616'], [2,'kfc','box','#f3f4f2','#e4002b'], [2,'bbb','box','#1a1c1f','#17191c'], [4,'hatzala','box','#f26a1b','#f26a1b'], [2,'mda','box','#f3f4f2','#f3f4f2']],
  escooter:[[26], [30,'lime','hire','#f2f4f2','#17191c'], [30,'bird','hire','#1b1d20','#17191c'], [14,'dott','hire','#e9edf2','#17191c']],
  bicycle:[[60], [30,'metrofun','hire','#138a3e','#e9ecea'], [10,'lime','hire','#e9ecea','#17191c']],
};
/** colours of two-wheelers that belong to somebody */
export const OWN = { scooter:['#f3f4f2','#1a1c1f','#b51d1d','#2f6f9f','#7b8a90','#c9b48a'], motorbike:['#17191c','#b3261e','#2a4d7a','#4a4f55','#d8d9d6'], escooter:['#17191c','#2a2d31','#4a4f55'], bicycle:['#1d1f22','#8f2a22','#2a4d6e','#c8c4b8','#3f6b4a','#d9a02c'] };
/** the picture on the scooter of a courier and his jacket: true = 10bis (dress.courier in actors/looks.js knows Wolt and 10bis) */
export const COURIER = { wolt:false, '10bis':true };
/** buses: [weight, company, lines, colours, on the sabbath?]. All companies drive the green and white of the Ministry of Transport, some older ones of Dan are blue */
export const BUSES = [[60,'dan',['4','5','18','25','26','61','63','66','72','82'],'#f3f5f4','#0f8a5f'], [16,'dan',['4','5','18','25','61','63','66','82'],'#f3f5f4','#1c5fae'], [9,'superbus',['19','38'],'#f3f5f4','#0f8a5f'], [6,'kavim',['55'],'#f3f5f4','#0f8a5f'], [5,'metropoline',['501'],'#f3f5f4','#0f8a5f'], [6,'egged',['480'],'#f3f5f4','#0f8a5f'], [70,'dan',['705','707'],'#f3f5f4','#0f8a5f',true]];
/** how many buses carry a poster */
export const POSTER = .55;
/** two-wheelers at the places of the map (js/vehicles/hire.js). n: how many, from - to; step: metres between them, x: metres from the place; gap: share of empty places; fell, stray: share of those that lie there or stand in the way; dock: exactly in a rack; firm: [weight, firm], without it they belong to somebody, work: share of those that may carry a firm */
export const STAND = {
  escooters:{ n:[2,5], step:.56, types:[[1,'escooter']], firm:[[42,'lime'],[42,'bird'],[16,'dott']], fell:.07, stray:.09 },
  bikeshare:{ n:[7,7], at:[-1.86,-1.24,-.62,0,.62,1.24,1.86], x:.80, gap:.36, dock:true, types:[[1,'bicycle']], firm:[[1,'metrofun']] },
  bikerack:{ n:[4,4], at:[-1.02,-.22,.58,1.38], gap:.42, types:[[88,'bicycle'],[12,'escooter']] },
  ebike:{ n:[1,2], step:.62, types:[[62,'bicycle'],[38,'escooter']] },
  moto:{ n:[2,4], step:.84, gap:.10, work:.2, types:[[80,'scooter'],[20,'motorbike']] },
};
