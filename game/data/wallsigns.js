// Signs on a wall that do not belong to one shop front: the name of a house, large letters over an entrance. World: signs.js (wall), buildings.js (wallSigns).
// key = building number (bid in city.pack); x y = a point near the wall in map metres (x east, y north), h = lower edge of the letters over the ground, H = their height, w = widest;
// word or logo (cell of brands.webp), word2 = small line below, sign = letters | halo | neon | panel | box, ink, board (without one the letters stand on the wall itself), font as in brands.js
export const WALLS = {
  // London Ministore, corner of Ibn Gabirol and Shaul HaMelech: name along the edge of the roof on both streets
  31182: [{ x:-409, y:268, h:13.08, H:.72, word:'לונדון מיניסטור', sign:'letters', ink:'#d3202a', font:'heebo' }, { x:-398, y:283, h:13.08, H:.66, word:'LONDON MINISTORE', sign:'letters', ink:'#d3202a', font:'heebo' }],
  36733: [{ x:-342, y:56, h:8.02, H:.56, word:'בית סוקולוב', sign:'letters', ink:'#2b3a4a', font:'frank' }],   // house of the journalists, Kaplan 4
  24800: [{ x:-1173, y:745, h:16.05, H:.70, word:'בית ליסין', sign:'letters', ink:'#d3202a', font:'heebo' }],   // theatre, Dizengoff 101
  31104: [{ x:-398, y:204.2, h:8.1, H:.40, w:5, word:'בית ציוני אמריקה', sign:'letters', ink:'#1f4a86', font:'heebo' }],   // ZOA house
  31676: [{ x:-1089, y:590, h:17.05, H:.74, word:'CINEMA HOTEL', sign:'letters', ink:'#e0342c', font:'bellefair' }],   // the old cinema Esther on the square
  31185:[{ x:-667.2, y:114, h:3.05, H:.62, w:3.4, word:'HELENA', sign:'halo', ink:'#f3ead8', board:'#1d2426', font:'bellefair' }],
};
/** the same on the houses made by hand (assets/landmarks): n = where the wall looks to (x east, y north), h = lower edge of the letters over the zero of the model. World: inside.js */
export const LM = {
  habima:[{ x:-643.17, y:8.05, n:[.972,-.2355], h:4.38, H:.72, w:4.2, word:'בבקה', sign:'letters', ink:'#3a2417', font:'frank' }],
  heichal:[{ x:-675.75, y:65.2, n:[-.972,.232], h:3.1, H:.5, w:3.4, word:'CROUTE', sign:'letters', ink:'#f2e6cf', board:'#2b2a27', font:'bellefair' }],
  // Aluf Kalman Magen 3, 5, 7 and Lova Eliav 5: the real tenants of the podiums under the three towers south of Sarona (places_fix.json); which bay belongs to whom is not known
  kaplan_towers:[
    { x:125.43, y:-142.29, n:[.033,.999], h:-1.16, H:0.4, w:2.9, word:'Benedict', font:'bellefair', ink:'#f4efe4', board:'#1b1b1c', sign:'letters' },
    { x:129.56, y:-142.42, n:[.033,.999], h:-1.16, H:0.4, w:2.9, word:'FISHOP', font:'heebo', ink:'#ffffff', board:'#1d4e6b', sign:'letters' },
    { x:133.70, y:-142.56, n:[.033,.999], h:-1.16, H:0.4, w:2.9, word:'ג\'ונאם', font:'frank', ink:'#f3d9a0', board:'#5a1f1a', sign:'letters' },
    { x:141.96, y:-142.84, n:[.033,.999], h:-1.16, H:0.4, w:2.9, word:'Fiori', font:'frank', ink:'#f6f1e4', board:'#28483a', sign:'letters' },
    { x:146.10, y:-142.97, n:[.033,.999], h:-1.16, H:0.4, w:2.9, word:'פיתה בסטה', font:'karantina', ink:'#1c1c1e', board:'#f2c230', sign:'panel' },
    { x:154.37, y:-143.25, n:[.033,.999], h:-1.16, H:0.4, w:2.9, logo:'superpharm', ink:'#1d3f8f', board:'#ffffff', sign:'box' },
    { x:122.71, y:-153.85, n:[-1,.028], h:-1.16, H:0.4, w:2.9, word:'mexicana', font:'karantina', ink:'#ffffff', board:'#c8322b', sign:'letters' },
    { x:122.96, y:-144.85, n:[-1,.028], h:-1.16, H:0.4, w:2.9, word:'גיאטק', font:'rubik', ink:'#ffffff', board:'#23262b', sign:'letters' },
    { x:140.41, y:-187.62, n:[-.032,-.999], h:-1.16, H:0.4, w:2.9, word:'רוטיסרי צ\'יקן קלאב', font:'secular', ink:'#f7e7c6', board:'#7a2a1c', sign:'letters' },
    { x:132.00, y:-187.35, n:[-.032,-.999], h:-1.16, H:0.4, w:2.9, word:'דלי פליישמן', font:'suez', ink:'#f4efe4', board:'#2a2422', sign:'panel' },
    { x:84.11, y:-141.03, n:[.03,1], h:-1.45, H:0.4, w:2.9, word:'BEEF', font:'heebo', ink:'#e9dcc4', board:'#1a1716', sign:'letters' },
    { x:100.61, y:-141.53, n:[.03,1], h:-1.45, H:0.4, w:2.9, word:'MEAT BAR', font:'karantina', ink:'#ffffff', board:'#a8201c', sign:'letters' },
    { x:104.73, y:-141.66, n:[.03,1], h:-1.45, H:0.4, w:2.9, logo:'hummuseliyahu', ink:'#0d7a3f', board:'#ffffff', sign:'panel' },
    { x:34.42, y:-139.46, n:[.033,.999], h:-1.71, H:0.4, w:2.9, word:'מיטמן', font:'secular', ink:'#ffffff', board:'#8a1f1b', sign:'letters' },
  ],
};
