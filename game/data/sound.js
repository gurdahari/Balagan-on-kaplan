// Every event of the game and what it sounds like. Change numbers here; nothing has to be touched in the code.
//
// game.sound.event('hit.fist.body', { x, y, z, k })     k = strength 0..1 (default 1)
// A name that does not exist falls back to the shorter one: hit.bat.glass -> hit.bat -> hit.
//
//   s     sounds (assets/audio/audio.json), one of them is taken, never the same twice in a row
//   v     volume (1 = the level the file was mixed for)      kv  share of the volume that is left at k = 0
//   p     random pitch, plus or minus                        kp  pitch change from k = 0 to k = 1
//   d     metres up to which it is at full volume            r   how fast it falls behind that (1 = like in the open air)
//   pri   1..9: when too many sounds play, low numbers go first
//   gap   seconds before the same event may sound again      max how many of it at the same time
//   bus   world (outside things), body (the player's own), voice, crowd, ui, cars ...
//   echo  share that goes into the echo of the place (0..1)
//   and   more events that sound with it: [name, volume, delay in seconds]
//   duck  everything else steps back: [how much 0..1, seconds]
//   far   [sounds, metres]: beyond that distance these take over
//   loop  runs until it is ended: event(name, { key, on:true, x,y,z,k }) ... event(name, { key, on:false }); kr = speed of the loop at k = 0 and k = 1, mix = second loop that comes in with k while the first one goes
export const EVENTS = {
  // ------------------------------------------------------------------ steps: step.<surface>.<walk|run>
  'step.asphalt':      { s:['step_asphalt_1','step_asphalt_2','step_asphalt_3','step_asphalt_4'], v:.21, p:.07, d:2.5, pri:2, gap:.05, max:6, echo:.10 },
  'step.asphalt.run':  { s:['step_asphalt_1','step_asphalt_2','step_asphalt_3','step_asphalt_4'], v:.40, p:.08, kp:-.05, d:3.5, pri:3, gap:.05, max:6, echo:.16 },
  'step.tile':         { s:['step_tile_1','step_tile_2','step_tile_3','step_tile_4'], v:.20, p:.07, d:2.5, pri:2, gap:.05, max:6, echo:.18 },
  'step.tile.run':     { s:['step_tile_1','step_tile_2','step_tile_3','step_tile_4'], v:.38, p:.08, kp:-.05, d:3.5, pri:3, gap:.05, max:6, echo:.24 },
  'step.grass':        { s:['step_grass_1','step_grass_2','step_grass_3'], v:.22, p:.10, d:2, pri:2, gap:.05, max:5, echo:.03 },
  'step.grass.run':    { s:['step_grass_1','step_grass_2','step_grass_3'], v:.40, p:.10, d:3, pri:3, gap:.05, max:5, echo:.05 },
  'step.gravel':       { s:['step_gravel_1','step_gravel_2','step_gravel_3','step_gravel_4'], v:.24, p:.08, d:2.5, pri:2, gap:.05, max:5, echo:.06 },
  'step.gravel.run':   { s:['step_gravel_1','step_gravel_2','step_gravel_3','step_gravel_4'], v:.44, p:.08, d:3.5, pri:3, gap:.05, max:5, echo:.08 },
  'step.metal':        { s:['step_metal_1','step_metal_2','step_metal_3'], v:.22, p:.06, d:3, pri:2, gap:.05, max:5, echo:.2 },
  'step.metal.run':    { s:['step_metal_1','step_metal_2','step_metal_3'], v:.42, p:.07, d:4, pri:3, gap:.05, max:5, echo:.26 },
  'step.wood':         { s:['step_wood_1','step_wood_2','step_wood_3'], v:.22, p:.06, d:3, pri:2, gap:.05, max:5, echo:.14 },
  'step.wood.run':     { s:['step_wood_1','step_wood_2','step_wood_3'], v:.42, p:.07, d:4, pri:3, gap:.05, max:5, echo:.18 },
  'step.wet':          { s:['step_wet_1','step_wet_2','step_wet_3'], v:.18, p:.09, d:2.5, pri:2, gap:.05, max:5, echo:.05 },
  'step.wet.run':      { s:['step_wet_1','step_wet_2','step_wet_3'], v:.34, p:.09, d:3.5, pri:3, gap:.05, max:5, echo:.08 },
  'step':              { s:['step_asphalt_1','step_asphalt_2'], v:.2, p:.08, d:2.5, pri:2, gap:.05, max:6 },
  'cloth':             { s:['cloth_1','cloth_2','cloth_3'], v:.35, p:.12, d:1.5, pri:1, gap:.25, max:3, bus:'body' },
  'body.jump':         { s:['jump'], v:.40, p:.06, d:3, pri:3, bus:'body' },
  'body.land':         { s:['land'], v:.55, kv:.35, p:.06, kp:-.12, d:3, pri:4, bus:'body', echo:.15 },
  'body.roll':         { s:['cloth_grab_1','cloth_grab_2'], v:.9, p:.08, d:3, pri:3, bus:'body', and:[['step.asphalt.run', .7, .28]] },
  'body.fall':         { s:['body_fall'], v:.75, kv:.4, p:.10, kp:-.10, d:4, pri:4, gap:.12, max:4, echo:.18 },

  // ------------------------------------------------------------------ blows: hit.<with what>.<on what>
  'hit':               { s:['punch_1','punch_2','punch_3'], v:.75, kv:.5, p:.08, d:4, pri:5, max:4, echo:.12 },
  'hit.fist.body':     { s:['punch_1','punch_2','punch_3'], v:.85, kv:.5, p:.08, d:4, pri:5, max:4, echo:.12 },
  'hit.heavy.body':    { s:['punch_heavy_1','punch_heavy_2'], v:1, kv:.7, p:.07, d:5, pri:6, max:3, echo:.16 },
  'hit.kick.body':     { s:['kick_1','kick_2'], v:1, kv:.6, p:.07, d:5, pri:6, max:3, echo:.14 },
  'hit.block':         { s:['block_1','block_2'], v:.9, kv:.6, p:.07, d:4, pri:5, max:3, echo:.12 },
  'hit.slam':          { s:['body_slam_1','body_slam_2'], v:1, kv:.5, p:.07, d:5, pri:6, max:3, echo:.18 },
  'hit.bat':           { s:['bat_hit_1','bat_hit_2'], v:1, kv:.6, p:.05, d:5, pri:6, max:3, echo:.18 },
  'hit.stick':         { s:['bat_hit_1','bat_hit_2'], v:.75, kv:.5, p:.08, kp:.05, d:4, pri:5, max:3, echo:.15 },
  'hit.pipe':          { s:['pipe_hit_1','pipe_hit_2'], v:1, kv:.6, p:.05, d:6, pri:6, max:3, echo:.2 },
  'hit.chair':         { s:['plastic_hit_1','plastic_hit_2'], v:1, kv:.6, p:.07, d:5, pri:5, max:3, echo:.15 },
  'hit.bottle':        { s:['bottle_clonk_1','bottle_clonk_2'], v:1, kv:.6, p:.05, d:4, pri:5, max:3, echo:.15 },
  'hit.pan':           { s:['pan_hit_1'], v:1, kv:.7, p:.04, d:6, pri:6, max:2, echo:.25 },
  'hit.sign':          { s:['cardboard_1','bat_hit_2'], v:.8, kv:.5, p:.08, d:4, pri:4, max:3, echo:.12 },
  'hit.fist.car':      { s:['crash_light'], v:.45, kv:.4, p:.12, d:5, pri:5, max:3, echo:.15 },
  'hit.bat.car':       { s:['crash_light','barrier_hit'], v:.8, kv:.5, p:.10, d:8, pri:6, max:3, echo:.2, and:[['hit.bat', .5, 0]] },
  'hit.pipe.car':      { s:['barrier_hit','metal_clang'], v:.8, kv:.5, p:.08, d:9, pri:6, max:3, echo:.2, and:[['hit.pipe', .6, 0]] },
  'hit.bat.metal':     { s:['barrier_hit','bin_hit'], v:.8, kv:.5, p:.08, d:8, pri:6, max:3, echo:.25, and:[['hit.bat', .5, 0]] },
  'hit.pipe.metal':    { s:['hit_metal_2','metal_clang'], v:.9, kv:.5, p:.08, d:9, pri:6, max:3, echo:.25 },
  'hit.bat.glass':     { s:['glass_break'], v:.9, kv:.6, p:.06, d:8, pri:6, max:3, echo:.2 },
  'hit.pipe.glass':    { s:['glass_break'], v:.9, kv:.6, p:.06, d:8, pri:6, max:3, echo:.2 },
  'hit.bat.wood':      { s:['hit_wood_1','hit_wood_2'], v:1, kv:.6, p:.08, kp:-.1, d:6, pri:5, max:3, echo:.2 },
  'swing':             { s:['whoosh_1','whoosh_2'], v:.45, kv:.6, p:.08, d:2.5, pri:3, max:3 },
  'swing.heavy':       { s:['whoosh_heavy_1','whoosh_heavy_2'], v:.8, kv:.6, p:.07, d:3, pri:3, max:3 },
  'grab':              { s:['cloth_grab_1','cloth_grab_2'], v:.9, p:.07, d:3, pri:4, max:3, bus:'world' },
  'break':             { s:['wood_break_1'], v:1, p:.07, d:7, pri:6, max:3, echo:.18 },
  'break.bottle':      { s:['bottle_break_1','bottle_break_2','bottle_break_3'], v:1, kv:.6, p:.05, d:7, pri:6, max:4, echo:.2 },
  'break.wood':        { s:['wood_break_1'], v:1, p:.07, d:7, pri:6, max:3, echo:.18 },
  'break.chair':       { s:['wood_break_1'], v:.8, p:.07, d:7, pri:6, max:3, echo:.18, and:[['hit.chair', .7, .01]] },
  'drop.metal':        { s:['metal_drop_1','metal_drop_2'], v:.9, kv:.4, p:.06, d:5, pri:3, max:3, gap:.1, echo:.18 },
  'drop.gun':          { s:['metal_drop_1','hit_metal_3'], v:.7, kv:.4, p:.06, kp:.1, d:4, pri:4, max:3, gap:.1, echo:.15 },
  'drop.wood':         { s:['hit_wood_1','hit_wood_2'], v:.6, kv:.4, p:.08, d:4, pri:3, max:3, gap:.1, echo:.15 },
  'drop.plastic':      { s:['plastic_drop_1','plastic_drop_2'], v:.9, kv:.4, p:.08, d:4, pri:3, max:3, gap:.1, echo:.12 },
  'drop.glass':        { s:['glass_roll_1','bottle_clonk_2'], v:.8, kv:.4, p:.06, d:4, pri:3, max:3, gap:.1, echo:.15 },
  'drop':              { s:['cardboard_1'], v:.6, kv:.4, p:.08, d:3, pri:2, max:3, gap:.1, echo:.1 },

  // ------------------------------------------------------------------ guns
  'gun.pistol':        { s:['shot_pistol_1','shot_pistol_2'], v:1, p:.03, d:26, r:.9, pri:9, max:5, echo:.5, duck:[.45,.10], far:[['shot_far_1','shot_far_2'], 90], and:[['casing', .8, .42]] },
  'gun.smg':           { s:['shot_smg_1','shot_smg_2'], v:1, p:.03, d:26, r:.9, pri:9, max:6, echo:.45, duck:[.4,.08], far:[['shot_far_1','shot_far_2'], 90], and:[['casing', .6, .40]] },
  'gun.rifle':         { s:['shot_rifle_1','shot_rifle_2'], v:1, p:.03, d:32, r:.9, pri:9, max:5, echo:.55, duck:[.5,.12], far:[['shot_far_1','shot_far_2'], 110], and:[['casing', .8, .45]] },
  'gun.shotgun':       { s:['shot_shotgun_1'], v:1, p:.04, d:32, r:.9, pri:9, max:4, echo:.55, duck:[.55,.14], far:[['shot_far_1','shot_far_2'], 110] },
  'gun.marksman':      { s:['shot_marksman_1'], v:1, p:.03, d:38, r:.9, pri:9, max:4, echo:.6, duck:[.55,.16], far:[['shot_far_1','shot_far_2'], 130] },
  'gun.silenced':      { s:['shot_muffled_1'], v:1, p:.04, d:9, pri:8, max:4, echo:.25, and:[['casing', .8, .42]] },
  'gun.gas':           { s:['gas_launch_1'], v:1, p:.05, d:16, pri:8, max:3, echo:.4 },
  'gun':               { s:['shot_pistol_1','shot_pistol_2'], v:1, p:.03, d:26, r:.9, pri:9, max:5, echo:.5, duck:[.45,.10], far:[['shot_far_1','shot_far_2'], 90] },
  'gun.dry':           { s:['dry_click'], v:1, p:.05, d:2, pri:5, bus:'body' },
  'gun.magout':        { s:['mag_out'], v:1, p:.03, d:2.5, pri:5 },
  'gun.magin':         { s:['mag_in'], v:1, p:.03, d:2.5, pri:5 },
  'gun.rack':          { s:['slide_rack'], v:1, p:.03, d:3, pri:5 },
  'gun.bolt':          { s:['bolt_rack'], v:1, p:.03, d:3, pri:5 },
  'gun.pump':          { s:['pump'], v:1, p:.03, d:3.5, pri:5 },
  'gun.shell':         { s:['shell_in'], v:1, p:.05, d:2.5, pri:4 },
  'casing':            { s:['casing_1','casing_2','casing_3'], v:.9, p:.08, d:3, pri:2, max:4, gap:.04, echo:.15 },
  'bullet':            { s:['hit_concrete_1','hit_concrete_2'], v:1, p:.08, d:7, pri:5, max:5, gap:.02, echo:.2 },
  'bullet.stone':      { s:['hit_concrete_1','hit_concrete_2'], v:1, p:.08, d:7, pri:5, max:5, gap:.02, echo:.2 },
  'bullet.metal':      { s:['hit_metal_1','hit_metal_2','hit_metal_3'], v:1, p:.08, d:8, pri:5, max:5, gap:.02, echo:.2 },
  'bullet.glass':      { s:['hit_glass_1','hit_glass_2'], v:1, p:.06, d:7, pri:5, max:5, gap:.02, echo:.15 },
  'bullet.wood':       { s:['hit_wood_1','hit_wood_2'], v:1, p:.08, d:6, pri:5, max:5, gap:.02, echo:.15 },
  'bullet.dirt':       { s:['hit_dirt_1'], v:1, p:.12, d:5, pri:4, max:5, gap:.02, echo:.05 },
  'bullet.body':       { s:['hit_body_1','hit_body_2','hit_body_3'], v:1, p:.08, d:6, pri:7, max:5, gap:.02, echo:.1 },
  'bullet.whiz':       { s:['whiz_1','whiz_2','whiz_3'], v:1, p:.08, d:4, pri:6, max:4, gap:.03 },
  'bullet.ricochet':   { s:['ricochet_1','ricochet_2'], v:1, p:.10, d:7, pri:5, max:3, gap:.06, echo:.3 },
  'taser':             { s:['taser_zap_loop'], loop:true, v:1, d:4, pri:7, echo:.15 },

  // ------------------------------------------------------------------ glass, blasts, fire
  'glass':             { s:['glass_break'], v:.9, kv:.5, p:.06, d:8, pri:6, max:4, echo:.2 },
  'glass.break':       { s:['glass_break'], v:.9, kv:.5, p:.06, d:8, pri:6, max:4, echo:.2 },
  'glass.shatter':     { s:['glass_shatter_1','glass_shatter_2'], v:1, kv:.7, p:.05, d:12, pri:7, max:3, echo:.25, duck:[.15,.2] },
  'tyre.burst':        { s:['tyre_burst'], v:1, p:.05, d:16, pri:8, max:3, echo:.35, duck:[.25,.12] },
  'boom.small':        { s:['explosion_1'], v:.7, p:.07, kp:-.1, d:26, r:.8, pri:9, max:3, echo:.5, duck:[.6,.5], far:[['explosion_far'], 160] },
  'boom.big':          { s:['explosion_2'], v:1, p:.04, d:45, r:.8, pri:9, max:2, echo:.6, duck:[.8,.9], far:[['explosion_far'], 220] },
  'boom.far':          { s:['explosion_far'], v:1, p:.05, d:120, r:.7, pri:8, max:2, echo:.4 },
  'boom.stun':         { s:['stun_boom'], v:1, p:.05, d:22, r:.85, pri:9, max:3, echo:.5, duck:[.7,.6], far:[['explosion_far'], 140], ears:12 },
  'boom':              { s:['explosion_1'], v:.8, p:.06, d:30, r:.8, pri:9, max:3, echo:.5, duck:[.6,.5], far:[['explosion_far'], 160] },
  'fire':              { s:['fire_loop'], loop:true, v:1, d:7, pri:5, echo:.1 },
  'smoke':             { s:['smoke_hiss_loop'], loop:true, v:1, d:4, pri:4, echo:.05 },
  'extinguisher':      { s:['extinguisher_loop'], loop:true, v:1, d:4, pri:6, echo:.1 },
  'flare':             { s:['flare_loop'], loop:true, v:1, d:5, pri:4, echo:.08 },
  'jet':               { s:['water_cannon_loop'], loop:true, v:1, d:14, pri:7, echo:.2 },
  'jet.hit':           { s:['splat_1','splat_2'], v:.8, p:.15, d:7, pri:4, gap:.12, max:3 },
  'fountain':          { s:['water_cannon_loop'], loop:true, v:.45, d:5, pri:3, echo:.1 },
  'firework':          { s:['firework_1','firework_2'], v:1, p:.06, d:40, r:.8, pri:6, max:4, echo:.5 },
  'paintgun':          { s:['paintgun_1','paintgun_2'], v:1, p:.05, d:6, pri:5, max:3, echo:.15 },
  'splat':             { s:['splat_1','splat_2'], v:1, p:.10, d:5, pri:4, max:4, gap:.03 },
  'balloon':           { s:['balloon_burst'], v:1, p:.08, d:8, pri:5, max:3, echo:.25 },

  // ------------------------------------------------------------------ collisions: impact.<a>.<b> (either way round), k = energy
  'impact.car.car':    { s:['crash_medium'], v:.85, kv:.35, p:.09, kp:-.08, d:10, pri:7, gap:.14, max:4, echo:.3 },
  'impact.car.car.big':{ s:['crash_heavy'], v:1, kv:.7, p:.07, d:14, pri:8, gap:.3, max:3, echo:.4, duck:[.25,.25], and:[['glass.break', .5, .06]] },
  'impact.car.stone':  { s:['crash_medium'], v:.85, kv:.35, p:.09, kp:-.10, d:10, pri:7, gap:.14, max:4, echo:.3 },
  'impact.car.stone.big':{ s:['crash_heavy'], v:1, kv:.7, p:.07, kp:-.05, d:14, pri:8, gap:.3, max:3, echo:.4, duck:[.25,.25] },
  'impact.car.metal':  { s:['barrier_hit','crash_light'], v:.8, kv:.35, p:.09, d:9, pri:6, gap:.12, max:4, echo:.25 },
  'impact.car.wood':   { s:['wood_break_1','hit_wood_1'], v:.9, kv:.35, p:.09, kp:-.15, d:9, pri:6, gap:.12, max:4, echo:.2 },
  'impact.car.plastic':{ s:['plastic_hit_1','plastic_hit_2'], v:.9, kv:.35, p:.09, d:7, pri:5, gap:.10, max:4, echo:.18 },
  'impact.car.body':   { s:['body_slam_1','body_slam_2'], v:.9, kv:.5, p:.07, d:7, pri:7, gap:.25, max:3, echo:.15, and:[['impact.car.light', .5, 0]] },
  'impact.car.light':  { s:['crash_light'], v:.7, kv:.3, p:.10, d:6, pri:4, gap:.12, max:4, echo:.2 },
  'impact.car':        { s:['crash_light'], v:.8, kv:.3, p:.10, d:7, pri:5, gap:.12, max:4, echo:.2 },
  'impact.metal':      { s:['metal_drop_1','barrier_hit','bin_hit'], v:.7, kv:.2, p:.10, d:5, pri:3, gap:.09, max:4, echo:.2 },
  'impact.metal.metal':{ s:['metal_clang','hit_metal_3'], v:.6, kv:.2, p:.10, d:6, pri:3, gap:.09, max:4, echo:.22 },
  'impact.wood':       { s:['hit_wood_1','hit_wood_2'], v:.7, kv:.2, p:.12, kp:-.1, d:4, pri:3, gap:.08, max:4, echo:.16 },
  'impact.plastic':    { s:['plastic_drop_1','plastic_drop_2','plastic_hit_2'], v:.7, kv:.2, p:.12, d:4, pri:3, gap:.08, max:4, echo:.14 },
  'impact.glass':      { s:['bottle_clonk_1','bottle_clonk_2'], v:.7, kv:.25, p:.10, d:4, pri:3, gap:.08, max:4, echo:.14 },
  'impact.paper':      { s:['cardboard_1'], v:.6, kv:.2, p:.12, d:3, pri:2, gap:.08, max:3, echo:.08 },
  'impact.body':       { s:['body_fall'], v:.8, kv:.25, p:.12, kp:-.12, d:4, pri:4, gap:.14, max:4, echo:.14 },
  'impact.rubber':     { s:['kerb_1','kerb_2'], v:.7, kv:.2, p:.10, d:4, pri:3, gap:.1, max:3, echo:.1 },
  'impact':            { s:['hit_wood_2','plastic_drop_1'], v:.5, kv:.2, p:.12, d:4, pri:2, gap:.08, max:4, echo:.12 },
  'barrier.push':      { s:['barrier_hit'], v:.6, kv:.4, p:.12, d:7, pri:4, gap:.2, max:3, echo:.2 },
  'bang':              { s:['crash_light'], v:.55, p:.12, d:6, pri:4, gap:.08, max:4, echo:.15 },
  'sign.drop':         { s:['cardboard_1'], v:.7, p:.10, d:4, pri:3, gap:.1, max:3 },
  'bin':               { s:['bin_hit'], v:.9, kv:.4, p:.08, d:7, pri:4, max:3, echo:.18 },

  // ------------------------------------------------------------------ vehicles
  'car.door.open':     { s:['car_door_open'], v:.75, p:.04, d:4, pri:5, echo:.12 },
  'car.door.close':    { s:['car_door_close'], v:.85, p:.04, d:5, pri:5, echo:.18 },
  'car.start':         { s:['engine_start'], v:.75, p:.04, d:5, pri:6 },
  'car.kerb':          { s:['kerb_1','kerb_2'], v:.9, kv:.3, p:.08, pri:5, gap:.09, max:3, echo:.1, bus:'body' },
  'car.rails':         { s:['kerb_2'], v:.5, kv:.4, p:.10, kp:.12, pri:4, gap:.07, max:4, bus:'body' },
  'car.airbrake':      { s:['air_brake_1','air_brake_2'], v:.9, p:.06, d:7, pri:3, gap:1.2, max:2, echo:.15 },
  'car.squeal':        { s:['brake_squeal'], v:.6, p:.08, d:8, pri:4, gap:1.5, max:2, echo:.25 },
  'car.reverse':       { s:['reverse_beep_loop'], loop:true, v:.9, d:6, pri:3, echo:.15 },
  'car.alarm':         { s:['car_alarm_loop_1','car_alarm_loop_2'], loop:true, v:1, d:9, pri:5, echo:.25 },
  'alarm':             { s:['car_alarm_loop_1','car_alarm_loop_2'], loop:true, v:1, d:9, pri:5, echo:.25 },
  'car.gear':          { s:['mag_in'], v:.22, p:.10, kp:-.2, d:2, pri:2, gap:.2, bus:'body' },
  // two-wheelers and locks
  'bike.bell':         { s:['bike_bell'], v:.8, p:.03, d:6, pri:5, gap:.3, max:3, echo:.25 },
  'bike.wheel':        { s:['bike_wheel_loop'], loop:true, v:.8, kv:.25, kr:[.35,1.9], d:2.5, pri:2 },
  'bike.skid':         { s:['bike_skid_loop'], loop:true, v:.9, kv:.3, kr:[.85,1.12], d:5, pri:4, echo:.12 },
  'bike.scrape':       { s:['bike_scrape_loop'], loop:true, v:1, kv:.2, kr:[.75,1.15], d:6, pri:5, echo:.15 },
  'bike.fall':         { s:['bike_fall_1','bike_fall_2'], v:1, kv:.4, p:.08, d:6, pri:5, gap:.2, max:3, echo:.18 },
  'bike.stand':        { s:['bike_stand'], v:.9, p:.06, d:2.5, pri:4, gap:.1 },
  'bike.kerb':         { s:['bike_kerb_1','bike_kerb_2'], v:.9, kv:.35, p:.08, d:3.5, pri:4, gap:.09, max:3, echo:.08 },
  'moto.fall':         { s:['moto_fall_1'], v:1, kv:.45, p:.08, d:9, pri:6, gap:.25, max:2, echo:.25 },
  'moto.alarm':        { s:['moto_alarm_loop'], loop:true, v:1, d:8, pri:5, echo:.25 },
  'scoot.unlock':      { s:['scoot_unlock'], v:.8, d:3, pri:5, echo:.08 },
  'scoot.end':         { s:['scoot_end'], v:.8, d:3, pri:5, echo:.08 },
  'lock.rattle':       { s:['lock_rattle_1','lock_rattle_2'], v:.9, p:.06, d:3, pri:4, gap:.2, max:2, echo:.12 },
  'lock.close':        { s:['lock_close'], v:.9, p:.05, d:2.5, pri:4, gap:.1, echo:.1 },
  'lock.pick':         { s:['lock_pick_1','lock_pick_2','lock_pick_3'], v:1, p:.06, d:2, pri:4, gap:.15, max:2 },
  'lock.snip':         { s:['lock_snip'], v:1, kv:.5, p:.05, d:5, pri:6, gap:.2, echo:.2 },
  'lock.cable':        { s:['lock_cable_1','lock_cable_2'], v:.9, kv:.5, p:.06, d:4, pri:5, gap:.15, max:2, echo:.15 },
  'lock.hit':          { s:['lock_hit_1','lock_hit_2'], v:1, kv:.5, p:.05, d:7, pri:6, gap:.1, max:3, echo:.25 },
  'lock.grind':        { s:['lock_spin_loop'], mix:'lock_grind_loop', loop:true, v:1, d:9, pri:6, echo:.25 },
  'lock.open':         { s:['lock_open'], v:1, p:.05, d:4, pri:6, gap:.2, echo:.15 },
  'horn.car':          { s:['horn_1','horn_2'], v:.8, p:.05, d:9, pri:5, max:3, echo:.35 },
  'horn.small':        { s:['horn_3'], v:.75, p:.06, d:8, pri:4, max:3, echo:.3 },
  'horn.big':          { s:['horn_4'], v:.9, p:.03, d:13, pri:5, max:2, echo:.4 },

  // ------------------------------------------------------------------ voices without words, police, crowd one-shots
  'voice.effort':      { m:['effort_m_1','effort_m_2','effort_m_3','effort_m_4'], f:['effort_f_1','effort_f_2','effort_f_3','effort_f_4'], v:.8, p:.03, d:3.5, pri:5, gap:.25, max:3, bus:'voice', echo:.1 },
  'voice.pain':        { m:['pain_m_1','pain_m_2','pain_m_3','pain_m_4','pain_m_5'], f:['pain_f_1','pain_f_2','pain_f_3','pain_f_4','pain_f_5'], v:.9, p:.03, d:5, pri:7, gap:.2, max:3, bus:'voice', echo:.15 },
  'voice.scream':      { m:['scream_m_1','scream_m_2'], f:['scream_f_1','scream_f_2'], v:.9, p:.05, d:11, pri:7, gap:.35, max:3, bus:'voice', echo:.35 },
  'voice.gasp':        { s:['gasp_crowd_1','gasp_crowd_2'], v:.9, p:.05, d:8, pri:5, gap:1.5, max:2, bus:'crowd', echo:.2 },
  'police.radio':      { s:['police_radio_1','police_radio_2','police_radio_3'], v:.8, p:.04, d:3, pri:3, gap:3, max:2, bus:'voice' },
  'police.whistle':    { s:['whistle_1','whistle_2'], v:.8, p:.05, d:12, pri:6, gap:.4, max:3, echo:.4 },
  'megaphone.squeal':  { s:['megaphone_squeal'], v:.6, p:.05, d:10, pri:5, gap:2, max:1, echo:.4 },
  'crowd.whistle':     { s:['whistle_1','whistle_2'], v:.6, p:.10, d:12, pri:3, gap:.2, max:3, bus:'crowd', echo:.4 },
  'crowd.airhorn':     { s:['air_horn'], v:.55, p:.08, d:14, pri:4, gap:.6, max:2, bus:'crowd', echo:.45 },
  'crowd.cheer':       { s:['crowd_cheer_1','crowd_cheer_2'], v:.9, p:.05, d:18, pri:5, gap:.6, max:3, bus:'crowd', echo:.35 },
  'crowd.boo':         { s:['crowd_boo'], v:.9, p:.05, d:18, pri:5, gap:.8, max:3, bus:'crowd', echo:.35 },
  'crowd.gasp':        { s:['gasp_crowd_1','gasp_crowd_2'], v:.9, p:.05, d:12, pri:5, gap:1, max:2, bus:'crowd', echo:.25 },
  'crowd.clap':        { s:['clap_group_1','clap_group_2'], v:.8, p:.06, d:10, pri:4, gap:.4, max:3, bus:'crowd', echo:.3 },

  // ------------------------------------------------------------------ town: shops, streets, animals
  'door.shop':         { s:['shop_bell'], v:.7, p:.03, d:4, pri:4, gap:.5, echo:.15 },
  'door.slide':        { s:['sliding_door'], v:.8, p:.04, d:5, pri:4, gap:.4, echo:.15 },
  'lift':              { s:['elevator_ding'], v:.8, p:.02, d:5, pri:4, gap:.5, echo:.25 },
  'coins':             { s:['coins'], v:.8, p:.05, d:3, pri:4 },
  'cash':              { s:['cash_register'], v:.8, p:.04, d:4, pri:4, gap:.5 },
  'vending':           { s:['vending_machine'], v:.8, p:.03, d:4, pri:4, gap:1 },
  'coffee':            { s:['coffee_machine'], v:.6, p:.05, d:4, pri:2, gap:4, max:1 },
  'camera.shutter':    { s:['camera_shutter'], v:.8, p:.05, d:3, pri:4, gap:.1 },
  'cat':               { s:['cat_meow_1','cat_meow_2','cat_meow_3'], v:.8, p:.10, d:4, pri:3, gap:1.5, max:2, echo:.15 },
  'cat.purr':          { s:['cat_purr_loop'], loop:true, v:.8, d:1.5, pri:2 },
  'dog':               { s:['dog_bark_1','dog_bark_2'], v:.8, p:.08, d:9, pri:3, gap:.5, max:2, echo:.35 },
  'pigeons':           { s:['pigeons'], v:.8, p:.06, d:5, pri:3, gap:1, max:2, echo:.12 },
  'bird':              { s:['bird_1','bird_2','bird_3','bird_4','bird_5','bird_6'], v:.6, p:.05, d:9, pri:1, gap:.4, max:2, bus:'amb', echo:.2 },
  'site':              { s:['site_1','site_2','site_3','site_4'], v:.7, p:.06, d:16, pri:1, gap:.4, max:2, bus:'amb', echo:.35 },

  // ------------------------------------------------------------------ interface: not in the room, always dry
  'ui.click':          { s:['ui_click'], v:.8, p:.02, bus:'ui', pri:8, gap:.03 },
  'ui.confirm':        { s:['ui_confirm'], v:.8, bus:'ui', pri:8, gap:.05 },
  'ui.back':           { s:['ui_back'], v:.8, bus:'ui', pri:8, gap:.05 },
  'ui.notify':         { s:['ui_notify'], v:.8, bus:'ui', pri:8, gap:.3 },
  'ui.wheel':          { s:['wheel_open'], v:1, bus:'ui', pri:7, gap:.1 },
  'ui.tick':           { s:['wheel_tick'], v:1, p:.03, bus:'ui', pri:6, gap:.025 },
  'ui.pickup':         { s:['pickup_1','pickup_2'], v:1, p:.02, bus:'ui', pri:7, gap:.05 },
  'ui.equip.gun':      { s:['equip_1'], v:1, p:.03, bus:'ui', pri:7, gap:.08 },
  'ui.equip.hand':     { s:['equip_2'], v:1, p:.04, bus:'ui', pri:7, gap:.08 },
  'ui.equip':          { s:['equip_2'], v:1, p:.04, bus:'ui', pri:7, gap:.08 },
  'ui.message':        { s:['message_pop'], v:.8, bus:'ui', pri:7, gap:.2 },
  'ui.vibrate':        { s:['phone_vibrate'], v:.8, bus:'ui', pri:7, gap:.6 },
  'ui.money':          { s:['coins'], v:.7, p:.03, bus:'ui', pri:7, gap:.2 },
  'ui.success':        { s:['music_success'], v:.9, bus:'music', pri:9, gap:2, duck:[.35,1.6] },
  'ui.fail':           { s:['music_fail'], v:.9, bus:'music', pri:9, gap:2, duck:[.45,2.2] },
  'phone.ring':        { s:['phone_ring_loop'], loop:true, v:.8, d:3, bus:'ui', pri:8 },
  'heart':             { s:['heartbeat_loop'], loop:true, v:1, bus:'ui', pri:8 },
  'ears':              { s:['ear_ring'], v:1, bus:'ui', pri:9, gap:1.5 },
};

/** surfaces of world/ground.js -> name of the step and of the wheel sound */
export const GROUND = { 0:'asphalt', 1:'asphalt', 2:'tile', 3:'gravel', 4:'tile', 5:'gravel', 6:'grass', 7:'gravel', 8:'tile', 19:'gravel', 25:'wood', 32:'asphalt', 33:'grass', 34:'asphalt', 255:'tile' };

/** what a thing of fx/breakables.js or a loose prop is made of, for impacts */
export const MADE = {
  chairA:'metal', chairW:'wood', chairP:'plastic', stool:'metal', tblR:'metal', tblS:'wood', tblL:'wood', tblH:'metal', para:'metal', heat:'metal', menu:'wood', tubs:'wood', greenbin:'plastic', cabinet:'metal', cooler:'metal', board:'metal', cage:'metal', moto:'metal', motopark:'metal', busflag:'metal', siglight:'metal',
  barrier:'metal', bin:'metal', hydrant:'metal', bollard:'metal', sign:'metal', signpost:'metal', sigmast:'metal', lamp:'metal', pole:'metal', bike:'metal', scooter:'metal', cart:'metal', fence:'metal', mailbox:'metal', dumpster:'metal', drum:'metal', can:'metal', pan:'metal', pipe:'metal', gun:'metal',
  chair:'plastic', table:'plastic', crate:'plastic', cone:'plastic', bucket:'plastic', bag:'plastic', helmet:'plastic', megaphone:'plastic', phone:'plastic', umbrella:'plastic',
  bench:'wood', artwork:'metal', fountain:'stone', tree:'wood', palm:'wood', bat:'wood', stick:'wood', pallet:'wood', planter:'stone', box:'paper', poster:'paper', placard:'paper', book:'paper', bottle:'glass', glass:'glass', window:'glass', tyre:'rubber', ball:'rubber',
};

/** loudness of the groups; `amb` and everything below hangs under the master slider, music and radio under the music slider, voice and crowd have their own */
export const MIX = { world:1, body:.9, cars:1, voice:1, crowd:1, amb:.8, ui:.9, music:1, radio:1 };

/** how many sounds may play at once, by picture quality */
export const VOICES = { low:38, medium:52, high:68, ultra:72 };

/** rooms of sound: seconds of echo, how bright, how strong, delay of the first walls in ms, width */
export const ROOMS = {
  open:   { rt:.5,  hi:2600, wet:.10, pre:22, er:3 },
  street: { rt:1.15, hi:3400, wet:.30, pre:16, er:7 },
  canyon: { rt:1.9, hi:3000, wet:.42, pre:20, er:9 },
  tunnel: { rt:2.6, hi:2600, wet:.62, pre:9,  er:12 },
  hall:   { rt:2.2, hi:4200, wet:.40, pre:18, er:9 },
  room:   { rt:.42, hi:5200, wet:.26, pre:4,  er:8 },
};
