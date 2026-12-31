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
};
