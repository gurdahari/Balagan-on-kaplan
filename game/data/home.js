// The hero's home: where it is, what hangs in the stairwell, letters, visitors, what the things say. Everything is made up; no address, no name of the owner.
// {a|b} = said by a man | by a woman. The player is addressed without gender.
/** the house, found by its middle; T = metres along its front to the middle of the entrance, BACK = where the rear wall starts seen from there */
export const HOUSE = { x:-630.65, z:-157.2, T:11.69, BACK:10.37, front:0, rear:10 };
/** gap in the hedge of the front garden, so that a straight path leads to the entrance; w = half its width */
export const WAY = { x:-638.04, z:-149.70, w:1.15 };
/** heights of the floors from the pavement: entrance hall, first to fourth floor */
export const floors = (gf, fh) => [.15, gf, gf+fh, gf+2*fh, gf+3*fh];
/** openings in the walls [side, from, to, low, high, open = one can walk through], metres along the side and above the pavement */
export function openings(B) {
  const Y = floors(B.gf, B.fh), T = HOUSE.T, H = (f, x0, x1, u, v, open) => ({ f, a:x0, b:x1, u, v, open }), F = (x0, x1, u, v, o) => H(HOUSE.front, T+x0, T+x1, u, v, o);
  return [F(-1.5, 1.5, 0, 2.62, true), ...[1,2,3,4].map(k => F(-.94, .94, Y[k]+.14, Y[k]+2.66)), F(2.505, 4.20, Y[3]+.94, Y[3]+2.03), F(5.39, 7.56, Y[3]+.02, Y[3]+2.31, true), H(HOUSE.rear, HOUSE.BACK-6.305, HOUSE.BACK-4.65, Y[3]+.94, Y[3]+2.03)];
}
export const SIGNS = {
  /** next to the stairs, one per floor */
  stairs:[
    { k:1, at:.0, t:['נא לא להשאיר','אופניים במדרגות.','תודה, ועד הבית'], w:.36, h:.26 },
    { k:2, at:.35, t:['מי שלוקח לי את העיתון:','לפחות להחזיר','את התשבץ. קומה 2'], w:.38, h:.26, col:'#fff3b8' },
    { k:3, at:-.3, t:['כאן אין מעלית.','זה לא כושר,','זה שכר דירה.'], w:.34, h:.25, col:'#dff0ea' },
  ],
  /** doors of the neighbours: two per floor from the first floor on, left and right */
  doors:[
    { name:'פלד', col:'#6d7f86', paint:true, mat:'#3a4a54', shoes:'#e8e4da' }, { name:'ד״ר ארבל · נא לצלצל', col:'#7a5230', mat:'#5a3a2a' },
    { name:'השותפים', col:'#8a9a7a', paint:true, mat:'#a8502a', shoes:'#c8202a', bag:true }, { name:'ז׳קלין', col:'#6a3f26', mat:'#7a2a34', plant:'#b8674a' },
    { name:'כאן גר גם חתול', col:'#a8b4a8', paint:true, mat:'#4a5a6a', plant:'#e8e0cc' }, { name:'', col:'#8a5a34' },
    { name:'גג. לא לעלות', col:'#8d9291', paint:true }, { name:'משפחת ביטון־וייס', col:'#7a5230', mat:'#3a3a44', shoes:'#2f5a8a' },
  ],
  /** the board of the house committee: x, y = middle of the note on the board (.84 x .62 m) */
  board:[
    { x:.20, y:.44, w:.32, h:.27, a:.03, t:['ועד הבית','דצמבר: מאה עשרים','לשלם עד העשירי.','כן, גם קומה שלוש'] },
    { x:.58, y:.46, w:.34, h:.24, a:-.02, col:'#ffe98a', t:['אסיפת דיירים','נושא: מעלית. שוב.','יום ד׳ בשמונה, במדרגות'] },
    { x:.20, y:.14, w:.30, h:.18, a:-.04, col:'#cfe8f0', t:['הפסקת מים','יום ג׳, עשר עד אחת'] },
    { x:.50, y:.15, w:.22, h:.20, a:.05, col:'#f6c8c0', t:['נמצאה גרב.','ירוקה. שמאל.'] },
    { x:.74, y:.16, w:.17, h:.22, a:-.03, t:['שיעורי','פילאטיס','במרפסת','שמולי'] },
  ],
};
