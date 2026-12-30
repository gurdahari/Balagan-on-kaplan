# The view: how large things are, how the camera moves

Wish of 30 Dec 2026: everything looks small; fewer buildings on the screen and each of them bigger; people clearer; no turning of the camera by hand while walking; find the best state from research and other games.

## Decision
The map stays 1:1 (it must be identical to the real streets). "Bigger" comes from the lens, the distance and the height of the camera, not from the houses. Only if that is not enough: talk about a stretched world (factor 1.15 to 1.25), which would touch map, data, navigation and driving.

## What is known (links in the answer to the owner of 30 Dec)
| Finding | Source | What follows here |
|---|---|---|
| A room or street in true size looks tiny through a game camera, because it stands behind and above the player | GamesRadar on doors, several developers | narrower lens, camera nearer and lower |
| A lens much wider than the angle under which the screen is seen makes everything look shrunk; up to about 1.5 times is accepted as natural | Steinicke 2010, Zhang and Kuhl 2012 | the smaller the window, the narrower the lens |
| The camera has to turn where the player wants, the player's hand always comes first; no turning against his movement | Nesky, "50 camera mistakes" | follow slowly, never when he walks towards the camera, stop at once when the mouse moves |
| Usual wait before a camera goes back: 1 to 2 s, then with constant speed | Unreal forums | .9 s for the mouse, then up to 45 degrees a second walking, 75 running |
| Frame rate matters more than resolution for how well one plays, below about 30 clearly worse | Claypool | resolution goes down to 76 percent first, below that only when it would be slower than about 37 frames |
| Something to see or do about every 40 seconds | The Witcher 3 | life map, chains, scenes (docs/SENSE.md), not more markers |
| GTA 6: three distances of the third-person camera, no wide first person, 30 frames a second | guides after its release | C changes between three distances on foot |
| GTA 6: one person is chosen (near, in front), both turn to each other, then greet, taunt, defuse, provoke; standing too close or listening in is noticed | interviews with Rockstar North, guides | `g.focus` while talking, docs/SENSE.md and life/present.js |

## Values (game/js/player/camera.js)
| | before | now |
|---|---|---|
| vertical angle on foot | 60 always | 37 at 400 px window height, 43.8 at 856, 48 from 1130 px on |
| walking hero on the screen | about 42 percent of the height | 57 percent asked for, 53 measured |
| distance on foot | 3.35 m (aim 1.75) | 2.9 to 4.1 m, so that the size stays; C: near, normal, far |
| looks down | .16 | .07, in a crowd up to .16 |
| height of the eye | 1.62 m | 1.44 m, in a crowd +.42 |
| turning | only by mouse | swings behind the walker: sine of the angle times (.55 + .13 x pace) rad/s |
| B on foot | nothing | view goes behind the hero |
| car | 60 to 77 by speed | angle of the window + 4, up to +16 by speed, a little farther back |
| motion blur | full | a fifth on foot, .6 in vehicles |
| detail of figures, crowd, trees, things | fixed distances | distances x `R.zk` (how much the lens magnifies, at most 1.5) |

Settings: size of the picture (far .84, normal 1, close 1.18, very close 1.4), camera turns by itself (yes, no), sharp picture or smooth motion when the computer struggles; "full screen" in the first menu and in the pause.

## Checks
`$W/view.js` (`VP.at`, `VP.old`, `VP.now`): the same place with the old and the new camera. `$W/follow.js` (`FO.go`): walking left turns the view by up to 45 degrees a second and the pitch comes back to .07; running into a bend 47; walking towards the camera 0.

## Open
* done 16:41: closer view over the shoulder while bound to somebody (`chat()` in camera.js reads `g.focus.p`): both in the picture, lens 4 degrees narrower, arm a fifth shorter; mouse and legs end it
* done 16:57: on a phone the street sign stands beside the small map (it lay under the health bar)
* done 17:03: on stairs and ramps the view leans with the way (`slope()` measures rise over run of the last steps, not the wanted speed): down it looks up to .50 rad towards the lower landing, up it lifts by .10, flat ground unchanged; looked at on the moving stairs of Azrieli in both directions
* a better enlarging filter for pictures below full resolution
* the houses' second level of detail (world/facades.js R0, R1) does not know the lens yet
