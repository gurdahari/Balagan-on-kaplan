// Getting over, on to and under things: which motion for which height, and who can do it. Read by js/player/climb.js.
/** clip; g = until when the body has to be as high as the thing asks (the hands are on it), off = when it has passed (a lower ground behind: from here on he falls), back = how much further away he stays than the clip says (knees out of the wall), out = metres a second at the end, rate = fastest play of the clip */
export const MOVES = {
  step_over:{ g:.3, off:1.1, out:1.2, rate:1.25 }, step_up:{ g:.28, rate:1.35 }, climb_low:{ g:.24, rate:1.35, back:.10 }, climb_mid:{ g:.34, rate:1.25, back:.08 }, climb_up:{ g:.42, rate:1.2 }, pull_up:{ g:.01, rate:1.15 },
  vault:{ g:.26, off:.62, out:3.4, rate:1.6, back:.12 }, vault_both:{ g:.30, off:.72, out:1.9, rate:1.35 }, slide_bonnet:{ g:.30, off:1.05, out:2.6, rate:1.5, back:.12 }, climb_over:{ g:.30, off:1.12, out:.8, rate:1.25 }, climb_over_2:{ g:.42, off:1.42, out:.8, rate:1.25 },
  duck_under:{ g:.3, off:9, out:.9, rate:1.5 }, climb_off:{ g:.3, rate:1.3 }, climb_down:{ g:.3, rate:1.3 },
};
/** what a body can do. top = highest wall (m), thin = highest fence, over = highest thing he goes over with a hand, run = over it while running, hang = holds his own weight on his hands, rate = tempo, slip = how often it goes wrong,
 *  down = how he comes back to his feet, d = tempo of getting up; roll = rolls when he lands */
export const ABLE = {
  hero:  { top:2.9, thin:2.5, over:1.35, run:1, hang:1, rate:1, slip:0, d:1, roll:1 },
  slim:  { top:2.5, thin:2.3, over:1.3, run:1, hang:1, rate:1.1, slip:.03, d:1.15, roll:1 },
  plain: { top:2.0, thin:1.9, over:1.2, run:1, hang:0, rate:1, slip:.07, d:1, roll:0 },
  heavy: { top:1.15, thin:0, over:0, run:0, hang:0, rate:.72, slip:.22, down:'get_up_hurt', d:.9, roll:0 },
  old:   { top:.62, thin:0, over:0, run:0, hang:0, rate:.62, slip:.12, down:'get_up_hurt', d:.8, roll:0 },
  heels: { top:.9, thin:0, over:0, run:0, hang:0, rate:.78, slip:.25, d:.8, roll:0 },
  bags:  { top:.62, thin:0, over:0, run:0, hang:0, rate:.85, slip:.08, d:.9, roll:0 },
  drunk: { top:1.6, thin:1.7, over:1.1, run:0, hang:0, rate:.78, slip:.62, down:'get_up_hurt', d:.95, roll:0 },
  tired: { top:1.1, thin:0, over:0, run:0, hang:0, rate:.75, slip:.12, d:.75, roll:0 },
  love:  { top:1.6, thin:1.5, over:1.1, run:1, hang:0, rate:.95, slip:.06, d:.95, roll:0 },
};
