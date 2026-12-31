// Signs on a wall that do not belong to one shop front: the name of a house, large letters over an entrance. World: signs.js (wall), buildings.js (wallSigns).
// key = building number (bid in city.pack); x y = a point near the wall in map metres (x east, y north), h = lower edge of the letters over the ground, H = their height, w = widest;
// word or logo (cell of brands.webp), word2 = small line below, sign = letters | halo | neon | panel | box, ink, board (without one the letters stand on the wall itself), font as in brands.js
export const WALLS = {
  31185:[{ x:-667.2, y:114, h:3.05, H:.62, w:3.4, word:'HELENA', sign:'halo', ink:'#f3ead8', board:'#1d2426', font:'bellefair' }],
};
/** the same on the houses made by hand (assets/landmarks): n = where the wall looks to (x east, y north), h = lower edge of the letters over the zero of the model. World: inside.js */
export const LM = {
  habima:[{ x:-643.17, y:8.05, n:[.972,-.2355], h:4.38, H:.72, w:4.2, word:'בבקה', sign:'letters', ink:'#3a2417', font:'frank' }],
  heichal:[{ x:-675.75, y:65.2, n:[-.972,.232], h:3.1, H:.5, w:3.4, word:'CROUTE', sign:'letters', ink:'#f2e6cf', board:'#2b2a27', font:'bellefair' }],
  // Aluf Kalman Magen 3, 5, 7 and Lova Eliav 5: the real tenants of the podiums under the three towers south of Sarona (places_fix.json); which bay belongs to whom is not known
  kaplan_towers:[
    { x:125.44, y:-142.37, n:[.033,.999], h:-0.15, H:0.4, w:2.9, word:'Benedict', font:'bellefair', ink:'#f4efe4', board:'#1b1b1c', sign:'letters' },
    { x:129.57, y:-142.51, n:[.033,.999], h:-0.15, H:0.4, w:2.9, word:'FISHOP', font:'heebo', ink:'#ffffff', board:'#1d4e6b', sign:'letters' },
    { x:133.71, y:-142.65, n:[.033,.999], h:-0.15, H:0.4, w:2.9, word:'ג\'ונאם', font:'frank', ink:'#f3d9a0', board:'#5a1f1a', sign:'halo' },
    { x:141.97, y:-142.92, n:[.033,.999], h:-0.15, H:0.4, w:2.9, word:'Fiori', font:'frank', ink:'#f6f1e4', board:'#28483a', sign:'letters' },
    { x:146.11, y:-143.06, n:[.033,.999], h:-0.15, H:0.4, w:2.9, word:'פיתה בסטה', font:'karantina', ink:'#1c1c1e', board:'#f2c230', sign:'panel' },
    { x:154.38, y:-143.33, n:[.033,.999], h:-0.15, H:0.4, w:2.9, logo:'superpharm', ink:'#1d3f8f', board:'#ffffff', sign:'box' },
    { x:122.89, y:-153.84, n:[-1,.028], h:-0.15, H:0.4, w:2.9, word:'mexicana', font:'karantina', ink:'#ffffff', board:'#c8322b', sign:'letters' },
    { x:123.14, y:-144.84, n:[-1,.028], h:-0.15, H:0.4, w:2.9, word:'גיאטק', font:'rubik', ink:'#ffffff', board:'#23262b', sign:'letters' },
    { x:140.4, y:-187.48, n:[-.032,-.999], h:-0.15, H:0.4, w:2.9, word:'רוטיסרי צ\'יקן קלאב', font:'secular', ink:'#f7e7c6', board:'#7a2a1c', sign:'letters' },
    { x:131.99, y:-187.21, n:[-.032,-.999], h:-0.15, H:0.4, w:2.9, word:'דלי פליישמן', font:'suez', ink:'#f4efe4', board:'#2a2422', sign:'panel' },
    { x:84.12, y:-141.16, n:[.03,1], h:-0.44, H:0.4, w:2.9, word:'BEEF', font:'heebo', ink:'#e9dcc4', board:'#1a1716', sign:'letters' },
    { x:100.62, y:-141.66, n:[.03,1], h:-0.44, H:0.4, w:2.9, word:'MEAT BAR', font:'karantina', ink:'#ffffff', board:'#a8201c', sign:'letters' },
    { x:104.74, y:-141.78, n:[.03,1], h:-0.44, H:0.4, w:2.9, logo:'hummuseliyahu', ink:'#0d7a3f', board:'#ffffff', sign:'panel' },
    { x:34.43, y:-139.65, n:[.033,.999], h:-0.7, H:0.4, w:2.9, word:'מיטמן', font:'secular', ink:'#ffffff', board:'#8a1f1b', sign:'letters' },
  ],
};
