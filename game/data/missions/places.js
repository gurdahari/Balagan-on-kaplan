// Places of the story: [x, z, direction, height]. Three.js coordinates, z = -north; direction: 0 looks to +z (south), PI to the north, PI/2 to the east.
const PI = Math.PI;
export const PLACES = {
  // the kiosk of Savta Mazal on Kaplan
  kiosk:[-105,-48.3,PI], mazal:[-105,-48.6,PI], counter:[-105,-51.5,0], kiosk_road:[-96,-59,PI/2], kiosk_bike:[-99.6,-52.6,PI/2],
  c_dor:[193,-47.5,PI*.9], c_dor_road:[190,-58.9,PI/2], c_yair:[-214,-88.4,.2], c_yair_road:[-211,-81,-PI/2], c_rafi:[-602,100,.6], c_rafi_bike:[-605.6,101.2,-PI*.6], c_rafi_near:[-600.5,102.4,.6], c_rafi_road:[-597.5,108.8,-PI*.6],
  // Sound Check: Shira on the south side of Kaplan, Yair on the north side, the traffic island between them
  s_road:[33,-53.6,PI/2], s_near:[33.4,-45,-PI*.75], s_shira:[32.4,-43.2,PI*.9], s_yair:[67.4,-82.6,.4], s_mid:[51.2,-64.6,-PI/2],
  // No Sides, Just Frames: south side of the rally between the stage and the entrance to Sarona
  f_dubi:[306,-39.4,PI], f_dubi2:[324.6,-37.4,-PI/2], f_pair:[189.4,-40.4,PI/2], f_hana:[193.2,-39.3,1.4], f_shimon:[194.6,-39.5,-1.7], f_side:[322,-39,-PI*.6], f_front:[336.2,-55.5,PI/2], f_gen:[318,-37.4,0], f_tal:[317.12,-37.4,PI/2], f_tomer:[318.88,-37.4,-PI/2], f_pick:[261,-41.4,-PI/2],
  // Generator Chase: HaHashmonaim Street, then two stages on Kaplan
  g_near:[-176,372.6,PI*.47], g_pick:[-133,375.9,1.5], g_stage:[-60,-56.6,1.51],
  // Pulse: from Kaplan to the hospital
  p_roni:[264,-41.2,PI*.9], p_amb:[268,-47.6,1.59], p_far:[-150.8,-223.4,-2.96], p_door:[245.2,-853.4,3.01],
  // Kaplan Switches Sides: the avenue of Sarona and two yards
  k_samira:[83.5,64,PI/2], k_mid:[82.4,66.4,-PI/2], k_a_in:[41.4,66.6,0], k_a_gate:[43.2,69.4,0], k_b_in:[136.4,60.4,PI/2], k_b_out:[134.6,60.2,-PI/2],
  // Heat: Rita's yard, the car on the pavement, two patrol cars
  h_truck:[452,64,1.31], h_lane:[471,149.6,1.8] /* before the narrow last corner: from here the black-out takes the truck into the yard */, h_car:[153,-49.2,PI/2], h_hook:[159.4,-52.9,1.56], h_pa:[40,-57,PI/2], h_pb:[290,-70.6,-PI/2],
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
  // the living room without walls that Mika left on the boulevard: whoever walks by sits down on it (need = the mission that has to be finished; bench = the people of the street may use it)
  { at:[-849.8,-27.0], r:150, need:'sofa', things:[{ thing:'sofa', at:[-849.793,-27.03,-.5528], solid:[.98,.4,.42] }, { thing:'lamp', at:[-848.411,-26.412,-.5528] }], bench:{ x:-849.835, z:-26.962, y:0, yaw:-.5528 } },
];
