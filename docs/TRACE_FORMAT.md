# Street tracing (tools/map/trace/*.json)
Real street geometry read by eye from the municipality's aerial photo of 2026 with `tools/map/aerial.py`. Units are map metres: x east, y north
(origin lat 32.0728, lon 34.7862). Angles are degrees, 0 = east, counter-clockwise. Inside `region` the trace replaces what the generator makes up.
```json
{ "name": "kaplan",
  "region": [[x,y],...],                       one polygon; the first point is not repeated (same for every ring below)
  "road":  [{"r":[[x,y],...], "h":[[[x,y],...]]}],   asphalt at street level, kerb to kerb; "h" = holes (islands, medians)
  "area":  [{"k":"grass", "r":[...], "h":[...]}],     what lies on the rest: grass, planted, paved, stone, concrete, cycle, water, wood, gravel, soil, rubber.
                                                      Everything in the region that is not road, building or area becomes ordinary pavement
  "xw":    [[x,y,dir,len,width]],              zebra: centre, direction people walk, length along that direction (kerb to kerb), width
  "line":  [{"k":"dash", "p":[[x,y],...]}],    dash, solid, double, stop, yellow (white unless yellow)
  "lane":  [{"p":[[x,y],...], "bus":false}],   centre line of every lane, in driving direction, from junction to junction
  "arrow": [[x,y,dir,"SL"]],                   painted arrows: S straight, L left, R right and combinations; dir = driving direction
  "bay":   [{"k":"parking", "r":[...]}],       parking, loading, bus, taxi, motorcycle
  "wall":  [{"k":"parapet", "p":[...], "h":1.1}],   parapet, fence, retaining, railing, glass
  "obj":   [[x,y,dir,"kind"]] }                palm, tree, bush, planter, bench, shelter, gantry, sign, booth, stairs, glasshouse, pergola, bikes...
```
Israel drives on the right. Municipal layers already give exact trees, lamp posts, buildings and hydrants, so trace trees only where that layer misses them.
