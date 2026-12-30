// What has to be true here and now for a line to be said. The facts are the ids of tools/brain/atoms.mjs, worked out by js/life/situation.js.
// "a|b !c" = (a or b) and not c. Order: the option need of the line itself (data/dialogue/place.js) > LINE (by hand) > KIND + RULES (words of the English text; also for lines that were written after the last build).
// 'never' = the game cannot know it, so nobody says it. A kind that is called for a thing or an event carries its truth itself and needs nothing here.
export const KIND = {
  cutoff:'wheel', horn:'wheel', green:'wheel greenlight', crash_small:'wheel', crash_big:'wheel', blocked:'wheel', parking:'wheel nojam', bus_driver:'busdriver', taxi:'taxidriver', sherut:'sherutdriver', delivery:'courier', bike_lane:'riding|bikelane !wheel', truck:'truckdriver', retort:'wheel', siren:'siren wheel',
  h_drive:'wheel', h_back:'!wheel', h_steal:'wheel', b_bar:'bar|attable', b_table:'attable', b_rain:'rain', b_wait:'crossing|lights|waiting !wheel', b_near:'!wheel', b_horn:'!wheel', drunk:'late|bar|thursday|satnight', pr_hi_evening:'!late', p_ayalon:'ayalon', dm_drumming:'drums|instrument' };
/** what a kind is about. Whoever asks for the kind by name (somebody looks at a tree) has seen it himself; in talk for its own sake it has to be there */
export const SEEN = {
  l_look_tree:'tree', l_look_palm:'palm', l_look_flower:'flowerbed', l_look_bin:'bin', l_look_seat:'bench', l_look_pole:'pole', l_look_bus_stop:'stop', l_look_art:'art', l_look_shop:'shop !shopshut', l_look_bikes:'bikes', l_look_vehicle:'parked', l_look_animal:'cat', l_look_door:'door', l_look_table:'table', l_waitbus:'stop !shabbat', l_press:'lights', l_cash:'atm', l_look_phone:'youphone',
  see_price:'shop !shopshut', see_food:'food !shopshut', see_dog:'dog', see_scooter:'scooterriding|bikeriding', see_rally:'rally|rallynear', h_rally:'rally', h_police:'police', h_wet:'wet', h_money:'atm', rain:'rain', b_rain:'rain', police_seen:'police' };
const by = s => { const L = {}; for (const q of s.split(/;\s*/)) { const [c, ids] = q.split(': '); for (const id of ids.trim().split(' ')) L[id] = c.trim(); } return L; };
/** by hand: condition: ids; condition: ids */
export const LINE = by(`morning: lgy_3 lmx_16 pr_him_1 pr_him_2 pr_hibm_1 pr_hibm_2 pr_hibm_3; wheel greenlight morning: grn_06; truckdriver morning: trk_06 trk_13; sherutdriver morning: shr_02; day: sgr_07 lbu_1 lsm_2 lin_2 lmx_63; day !evening: mown_2;
  evening|night !late: b_greet_2 sgr_06 pr_hie_1 pr_hie_2 pr_hibe_1 pr_hibe_2 pr_bye_5 efr_01 eph_01 wtk_01 efu_04 fbf_12 dksr_4 lgy_8 wmn_05 wsf_01; night: pr_hibe_3 bye_last_4 lap_1 mlt_2 hti_02; evening !late: lpn_1;
  clearnight: mli_3; dark: hhu_03 mle_2 msu_2 dmwe_3; late|dawn: hti_01; afternoon sunny: lcx_4; afternoon|evening single: lmx_32; !morning !late: lmx_54 lzb_97; !night: lmx_34 hfl_07; day !afternoon: lcy_2;
  work officejob|techie: lmx_39; work !evening !afternoon officejob|techie: lmx_42; work officejob|techie !afternoon: fbg_10; weekday: lsb_1; midweek: lzb_8; wednesday: lsa_4; friday: lmx_23; satnight: fcz_03; !satnight: faf_02;
  !thursday: bye_plan_3 fbg_05; !summer: mlo_2 dmje_4; !shabbat !late: bye_reason_7; !shabbat day|evening !fridayeve: bye_reason_5; day !shabbat !evening: bye_reason_4 bye_reason_6; work: lpx_1 lmx_74; dawn|morning !noon: lcm_4;
  december|winter: msm_2 lfn_5 lmx_84 mwm_1 mwm_2 lzb_93 frb_10; december|winter flowerbed|flowers: mlw_1; y2026: mlx_1 dkse_2; rain december|winter: b_rain_0; rain: b_rain_1; !rain december|winter: lmx_25; !rain: fwn_16;
  rain|wetground|e:spill|e:splash: fls_04 dwa_05; rain|wetground: hwt_02 hwt_06; e:splash|rally: hwt_04; sunny: b_table_4 lmx_59 lwy_4 mli_1 mown_4; sunny|hot: lzb_21; summer|hot: lmx_95 fwt_02 fbt_02;
  lights !wheel: b_wait_0 b_wait_1; wheel old: cut_15; wheel !busdriver: cut_16; bench day: lzb_30; clothes|shoes|electro|books|toys|homeware|jewels|sport !shopshut: lzb_44; lights|crossing: lmx_10 lost_you_1 mwd_2 hid_08; lights wheel|taxidriver: txi_05 shr_10; stop: lmx_15 lmx_62 lfy_1 mbs_1 mbs_2 lzb_94 mlo_a mlo_b lzb_36 lzb_37; !shabbat stop: lbg_1;
  bench: hti_03; tree: hid_06 lmx_50 pfe_r23_3; pole: hcr_03; bin: lsp_2 mbn_2 fbt_06; crane: hid_05 hlo_05 lch_9 lmx_18 lwy_7 lse_1 mcb_1 lzb_99 mse_2; works: lmx_49 b_horn_4; atm: mcs_1 mcs_2 lzb_96;
  parked: mwd_1 mlx_4 lch_6 b_table_6 fgn_07; bikes: lzb_19; bikes|motos: mpho_1; shop: lgo_4; cafe: lmx_22 lgo_2 frb_09 bkl_11; bakery: lmx_47; pizza|bakery: lch_5; falafel: fwn_07 fls_13; falafel|restaurant|burger: hhg_01;
  kiosk: faf_07; food|table: dmso_3; sweet|bakery|cafe: see_food_4; cafe !shopshut: see_food_5; queue: see_food_3 lcm_3; yard|sidestreet: hpo_06; sidestreet !late: hid_12; sidestreet|door: dmsh_5; flowers|flowerbed: msm_1 msm_3;
  crossing|lights wheel: hdr_07; wheel kaplan|rally: hdr_06; birds day: hid_03 lmx_21 mlt_1 mlm_2; birds: han_04; cat: han_01 lmx_24 lph_3; dog: han_02 lwy_3; cat|dog: han_03 mlz_1 mlz_2 lzb_13 lzb_14; scooterriding|bikeriding: lwr_2;
  runner: lmx_19; heli: hpo_04; drums: hra_02 hra_08; crowd|people: lsy_d lhy_1 lay_4; !police: dmbe_3; jam: mly_1; e:spill|e:splash: lsn_1 fwt_18; e:spill|coffee: dmcr_4 fcm_14; e:crash|e:horn|e:brake|e:near: fcm_07 faf_06;
  e:fall|hurt: dmlo_4; e:roll|greens: dmro_3; kaplan|rally: b_horn_2; !kaplan !rally: sap_06; !habima: saw_01; !azrieli: saw_02;
  !indoors: lgy_4 lmx_7 lcy_4 dmsh_6 dmte_3 dmco_3 dmfi_3 dmjo_3 dmrp_2 dmso_1 mdk_01 fgn_05 lcq_1 ldy_1 dca_03; mydog: lmx_4 lmx_41 mown_1 mown_3 mown_10 mown_11 lzb_107 lzb_108 lzb_109; mydog flatmates: lfy_4; !mydog: bye_reason_8;
  phone: lmx_8 lmx_13 lcn_4 lcn_6; walking: lmx_12 lhn_1; coffee: lch_8 ljy_5; bag: fbg_08 see_dog_5; bag|market: lmx_17; old: lcy_8 lcy_10 lwy_8; doctor|nurse: lmx_28; techie: lmx_30; busdriver: lmx_40; religious: lmx_33;
  partner: lmx_35 lfn_2 lcx_1; renter: lmx_37; flatmates: lmx_69; nurse: lmx_31; never: fbf_02 fwt_15 mlp_1 mlp_4 lzb_3 lzb_6 sct_06;
  riding: hpo_08 sct_07 sct_08 sct_09 sct_10 sct_11 sct_13 sct_14 sct_16 bkl_01 bkl_02 bkl_03 bkl_04 bkl_09 bkl_06 bkl_12 bkl_13; cop: dmst_2; keeper|waiter: dmtt_3; mydog|dog: dmlk_1 dmlk_2;
  !wheel: hrn_04 hrn_07 hrn_08 hrn_10 hrn_11 hrn_17 hbk_05; late !wheel: hrn_18; youphone: lwn_2 b_bump_5 dmbl_2; yousign: lmx_71; youwheel: sco_06; youwalk: ste_06; youstand: ste_02; youarmed: fwp_09; wheel jam: cut_05 hrn_02 hrn_05;
  wheel redlight: cut_07 hrn_13 hrn_19 hst_03; wheel jam bus: hrn_15; wheel people: crs_09 crs_17; wheel never: crb_05 crb_12 hrn_03 blk_04 blk_05 blk_06 blk_14 blk_16 blk_17 prk_01 prk_07 crs_06; wheel passenger: crb_14;
  wheel ibngabirol: blk_08; wheel kaplan: blk_10; wheel bus: blk_07; wheel crane|works: blk_18; wheel filming: blk_15; wheel friday: prk_13; wheel motos: prk_15; mybus: hst_09 stl_08; mytaxi: stl_07;
  mycar: stl_03 stl_04 stl_05 stl_06 stl_12 stl_14 b_steal_1 b_steal_3; myscooter: stl_13; people: stl_15; busdriver inside: bus_01 bus_02 bus_03 bus_04 bus_05 bus_10 bus_11 bus_12 bus_13 bus_15; busdriver rally|rallynear: bus_14;
  taxidriver inside: txi_01 txi_02 txi_03 txi_04 txi_07 txi_08 txi_09 txi_10 txi_11 txi_12 txi_13 txi_14 txi_15 txi_16 txi_17 txi_18 txi_19; taxidriver satnight inside: txi_06;
  sherutdriver inside: shr_01 shr_03 shr_04 shr_05 shr_06 shr_07 shr_08 shr_09 shr_11 shr_12; courier rally|rallynear: dlv_04 dlv_06; courier rain: dlv_08; truckdriver jam: trk_07; truckdriver e:crash|e:near: trk_10;
  truckdriver never: trk_02 trk_03 trk_12; scooterriding: sct_01 sct_02 sct_03 sct_04 sct_12 sct_15 sct_17; scooterlying: sct_05; riding|bikelane !wheel dog: bkl_10; riding|bikelane !wheel youphone: bkl_05;
  riding|bikelane !wheel bikeriding: bkl_08 bkl_15; bikelane !wheel !riding: bkl_07 bkl_14; wheel ambulance: srn_01 srn_02 srn_03 srn_07 srn_12; policecar: srn_04 srn_05; wheel policecar: srn_08; ambulance policecar heli: srn_09;
  firetruck: srn_13; siren: srn_11`);
/** words that tie a line to something, for lines nobody has looked at yet */
export const RULES = [
  [/\bgood morning\b|^morning[.!]/i, 'morning'], [/\bgood evening\b/i, 'evening|night !late'], [/\bgood night\b/i, 'night'], [/\btonight\b/i, '!late !dawn'], [/\bshabbat shalom\b/i, 'friday|fridayeve|shabbat'], [/\b(it's|it is) (raining|pouring)\b|in this rain/i, 'rain'], [/\bthis heat\b/i, 'hot|summer'], [/\bin this cold\b/i, 'cold|winter'],
  [/\bthis (traffic )?light\b.*(red|green)/i, 'lights|crossing'], [/\bthis bench\b/i, 'bench'], [/\bthis (queue|line)\b/i, 'queue'], [/\bthis (traffic )?jam\b/i, 'jam'], [/\bmy dog\b/i, 'mydog'], [/\bmy (wife|husband)\b/i, '!single'], [/\bofficer[,!?.]/i, 'police|youpolice|cop'], [/\bmy (landlord|flatmates?)\b/i, 'renter|flatmates'] ];
export const cut = s => s ? s.split(' ').map(c => c.split('|')) : [];
/** [[a, b], ['!c']] for a line: one of each has to be true. o.need (written into the line itself) wins, then LINE */
export function needs(id, kind, en, o) { if (o?.need) return cut(KIND[kind] ? KIND[kind]+' '+o.need : o.need); if (LINE[id] !== undefined) return cut(LINE[id]); let s = KIND[kind] || ''; for (const [re, c] of RULES) if (re.test(en)) s += (s ? ' ' : '')+c; return cut(s); }
