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
};
