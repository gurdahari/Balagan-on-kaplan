// Places of the story: [x, z, direction, height]. Three.js coordinates, z = -north; direction: 0 looks to +z (south), PI to the north, PI/2 to the east.
const PI = Math.PI;
export const PLACES = {
  // the kiosk of Savta Mazal on Kaplan
  kiosk:[-105,-48.3,PI], mazal:[-105,-48.6,PI], counter:[-105,-51.5,0], kiosk_road:[-96,-60.2,PI/2], kiosk_bike:[-99.6,-52.6,PI/2],
  c_dor:[193,-47.5,PI*.9], c_dor_road:[190,-58.9,PI/2], c_yair:[-214,-88.4,.2], c_yair_road:[-211,-81,-PI/2], c_rafi:[-602,100,.6], c_rafi_bike:[-598.6,103.2,-PI*.6], c_rafi_near:[-600.5,102.4,.6], c_rafi_road:[-597.5,108.8,-PI*.6],
  slip:[-101,-61.6,PI/2], curb:[-103.5,-57.6,PI*.86],
  // the plaza of Moti Megaphone
  moti:[-298,243,PI*.75], moti_van:[-303.5,262.2,PI/2], moti_boxes:[-295.4,241.4,0],
  // the yard of Rita Sirena in Montefiore
  rita:[445,70,0], rita_truck:[452,66.5,-PI/2],
  habima:[-600,95,0], habima_road:[-600,113.6,-PI/2], sarona:[252,20,PI], tower:[280,-30,PI], print:[-133,388,PI], hospital:[246.6,-868,0],
};
/** things that always stand in the city: built when the player comes near */
export const SETS = [
  { at:[-105,-48.3], r:190, things:[{ thing:'kiosk', at:[-105,-48.3,PI], solid:[1.7,1.3,1.05] }] },
  { at:[-298,243], r:150, things:[{ thing:'speaker', at:[-296,240.6,PI*.9], solid:[.36,.6,.36] }, { thing:'speaker', at:[-294.9,240.9,PI*1.1], solid:[.36,.6,.36] }, { thing:'generator', at:[-300.6,240.2,.4], solid:[.8,.55,.45] }] },
];
