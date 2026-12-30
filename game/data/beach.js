// The beach: weather of the sea, prices, sections, things and people of the strip between Hilton beach and Charles Clore park. Everything here can be edited.
/** states of the sea. h = height of the waves outside the breakwaters (m), t = seconds between two waves, chop = small ripples 0..1.2, wind 0..1, foam 0..1.2,
 *  tide = water level (m), flag = what hangs at the lifeguards' towers (white: swim, red: careful, black: nobody goes in), temp = degrees of the water */
export const SEAS = {
  summer: { h:.22, t:4.6, chop:.22, wind:.15, foam:.75, tide:.02, flag:'white', temp:28 },   // the flat mornings of July and August 2023
  fair:   { h:.45, t:5.6, chop:.36, wind:.25, foam:.9, tide:.03, flag:'white', temp:24 },
  winter: { h:.95, t:7.0, chop:.55, wind:.40, foam:1, tide:.05, flag:'red', temp:19 },        // a clear day in December
  rough:  { h:1.45, t:7.4, chop:.85, wind:.72, foam:1.05, tide:.14, flag:'black', temp:19 },
  storm:  { h:2.2, t:8.2, chop:1.1, wind:1, foam:1.15, tide:.30, flag:'black', temp:18 },
};
