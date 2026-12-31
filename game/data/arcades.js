// Houses that stand on pillars over the pavement: one walks along their shops under a colonnade (world/buildings.js: passage, arcade, colonnade).
// Ibn Gabirol, houses of about 1950 to 1975. Seen 31 Dec 2026, pictures only looked at:
//   plan  municipal plan TA/4562 for the street, hearing of 1 March 2023 (www.tel-aviv.gov.il, DocLib, "תכנית אבן גבירול דיון בהתנגדויות"): in the typical plots a front of shops behind a colonnade
//         at least 4 m deep and 4.50 m high is compulsory; mostly three floors over a high ground floor, "a colonnade unique in its length, its continuity and its quality", about 70 houses of the typical kind
//   air   municipal aerial photo of 2026 (tools/map/survey/notes_src/31_ibn_gabirol_air.py): the footpath disappears under the house
//   photo of 2009 from the city hall (32_ibn_gabirol_photo.py), of the podium of number 2 (30_ibn_gabirol.py): square pillars
//   shop  the place's own picture (wlyt.co.il, GDB at number 22): tables between square white pillars, white ceiling, dark pavers
// How it looks: Globes 1001520538 (2025), pudlowski on Brasserie/terraces: square pillars in white paint or rough white plaster, white ceiling, grey pavers, coolers over the shop fronts, boards on the beam between the pillars.
// municipal number: [way the front looks: 1 east, -1 west, from where it is known, { d depth, h height of the ground floor, w width of a pillar, p 0 painted 1 rough plaster 2 small tiles 3 concrete }]
const E = 1, W = -1;
export const ARCADES = {
  // west side, from Marmorek to Rabin Square (numbers 27, 29, 35, 41 and 55 are houses with gardens and have none)
  31402:[E, 'air'], 31401:[E, 'air'], 31428:[E, 'air'], 31427:[E, 'air'], 31406:[E, 'air'], 31407:[E, 'air'], 31408:[E, 'air'], 31409:[E, 'air'], 31410:[E, 'air'], 31056:[E, 'air'], 31411:[E, 'air'], 31412:[E, 'air'], 31415:[E, 'air'], 31416:[E, 'air'],
  36686:[E, 'air'], 31027:[E, 'air'], 31020:[E, 'air'], 31021:[E, 'air'], 31015:[E, 'air'], 31016:[E, 'air'], 31017:[E, 'air'], 31298:[E, 'air'], 31236:[E, 'air'], 31235:[E, 'plan'], 31082:[E, 'plan'], 31083:[E, 'plan'], 30956:[E, 'plan'],
  // east side
  51148:[W, 'photo', { h:4.6, w:.6, p:3 }], 31057:[W, 'air'], 31058:[W, 'air'], 31059:[W, 'air'], 31060:[W, 'air'], 31064:[W, 'photo', { h:4.8, w:.7, p:3 }], 31573:[W, 'shop'], 31418:[W, 'air'],
  25108:[W, 'air'], 25109:[W, 'air'], 25110:[W, 'air'], 25111:[W, 'air'], 25099:[W, 'air'], 25100:[W, 'air'], 25096:[W, 'air'], 25128:[W, 'air'], 25159:[W, 'plan'], 25129:[W, 'plan'], 24895:[W, 'photo'], 24791:[W, 'photo', { w:.55 }], 29332:[W, 'photo'], 24790:[W, 'photo'],
  23856:[W, 'photo'], 23858:[W, 'photo'], 23859:[W, 'photo'], 23860:[W, 'photo'], 29140:[W, 'photo', { h:5, w:.55, p:3 }], 29181:[W, 'plan'], 23915:[W, 'plan'], 23916:[W, 'plan']
};
