#!/usr/bin/env python3
"""Schools, synagogues, youth movements, clinics and all other institutions of the game area.
institutions.py fetch   the city's public lists (gisn.tel-aviv.gov.il, credit "עיריית תל אביב-יפו") -> $INST/raw/l<id>.json
institutions.py save    those raw files -> inputs/institutions.json.xz (in the repository)
institutions.py build   + inputs/institutions_fix.txt (by hand) -> institutions.tsv, ../../game/data/institutions.js
FIELDS is a whitelist on purpose: many of these layers also hold names and telephone numbers of teachers, head teachers, rabbis, wardens, owners
and contact persons. Never ask for '*' here, never add such a field; layers 925 and 964 (businesses) are not to be used at all."""
import json, os, re, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
I = os.environ.get('INST', '/tmp/claude-0/s/565722510795/scratchpad/agents/today/inst/')
BOX = '34.7565,32.0565,34.7980,32.0925'                                                   # play area and the sea strip from Hilton beach to Charles Clore
FIELDS = {461:'oid_mosad,shem_mosad,shem_rechov,ms_bait,knisa,t_peilut,t_shlav_chinuch,me_kita,ad_kita,t_zerem,t_migzar,t_sug_chinuch,t_baalut,t_mikum',
          460:'oid_mosad,shem_mosad,shem_rechov,ms_bait,knisa,t_peilut,t_shlav_chinuch,t_zerem,t_sug_chinuch,t_baalut,t_mikum',
          568:'oid_cneset,name_bet_cneset,name_str,bait,ketovet,nosah,daily_shaharit,sat_shaharit', 545:'oid_mikve,shem_mikve,shem_rechov,ms_bait,nashim,gvarim,kelim',
          634:'oid_mosad,shem_mosad,t_dat,t_sug,shem_rechov,ms_bait,knisa', 404:'OBJECTID,NAME,address', 745:'OBJECTID,NAME,NAME_ENG,MAIN_TARBOT,KTOVET,SUG,SAT_OP,LATE,status',
          695:'oid_info,shem,name,street_name,house_num,opening_hours,opening_hour', 558:'oid_embassy,medina,medina_anglit,t_sug,shem_rechov,ms_bait,address',
          553:'oid_mosad,shem,t_sug_rashi,t_sug_mishni,shem_rechov,ms_bait,knisa,Full_Address,for_senior_citizens', 596:'oid_tnua,shem,sug,address,shem_rechov,ms_bait',
          576:'oid_mosad,shem_mosad2,type,shem_rechov,ms_bait', 436:'oid,IDATAR,Name,Address,Details', 936:'oid,facility_sport,facility_name,Street,house_number,Full_Address',
          938:'oid,facility_sport,facility_name,Street,house_number,Full_Address', 939:'oid,facility_sport,facility_name,Street,house_number,Full_Address',
          943:'OBJECTID,facility_sport,facility_name,Street,house_number,Full_Address', 565:'oid_mosad,shem_mosad,t_sug_mosad,shem_rechov,ms_bait',
          563:'oid_kupa,shem,t_kupa,shem_rechov,ms_bait,knisa,activity_hours,open_hours', 564:'oid_merkahat,shem,sug_esek,shem_rechov,ms_bait,knisa,activity_hours,open_hours',
          561:'OBJECTID,shem_thana,shem_rechov,ms_bait,knisa,Full_Address,is_open', 560:'oid_tahana,shem_tahana,shem_rechov,ms_bait', 583:'OBJECTID,NAME,shem_rechov,ms_bait,knisa,Full_Address',
          582:'oid_avot,shem,t_sug,shem_rechov,ms_bait,knisa', 600:'OBJECTID,NAME,t_sug,subcategory,Full_Address,knisa', 592:'oid_mitkan,ms_miklat,shem,t_sug,shem_recho,ms_bait,knisa,Full_Address,h_sug,opening_times',
          595:'oid_thana,shem_mitkan,shem_rechov,ms_bait,knisa', 593:'oid_thana,shem_tahana,ms_tahana', 482:'OBJECTID,NAME,shem_rechov,ms_bait,knisa,activity_time'}
PRIVATE = re.compile(r'rav|gabay|telef|phone|mail|cel|maneg|menahel|ganenet|rakez|baalim|resp_|contact|kesher|fax', re.I)
def fetch(ids):
    import fetch_gis as f
    os.makedirs(I+'raw', exist_ok=True)
    for i in ids or list(FIELDS):
        if i not in FIELDS or PRIVATE.search(FIELDS[i]): sys.exit(f'layer {i}: not on the whitelist')
        F = []
        while True:
            j = f.post(i, dict(where='1=1', geometry=BOX, geometryType='esriGeometryEnvelope', inSR=4326, outSR=4326, spatialRel='esriSpatialRelIntersects', outFields=FIELDS[i], returnGeometry='true', geometryPrecision=7, resultOffset=len(F), resultRecordCount=1000, f='json'))
            if not j: break
            F += j.get('features', [])
            if not j.get('exceededTransferLimit') or not j.get('features'): break
        json.dump(F, open(f'{I}raw/l{i}.json', 'w'), ensure_ascii=False); print(i, len(F), flush=True); time.sleep(.5)

# ---- saving the lists for the repository ----------------------------------------------------------------------------------------------------------
IN = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'inputs/institutions.json.xz')
PH = re.compile(r'(?:\+?972|\b0)[-\s]?\d{1,2}[-\s]?\d{3}[-\s]?\d{3,4}|\*\d{4}|@|https?:|www\.'); BAD = re.compile('סמים|התמכר|מתדון|אלכוהול|גמילה')
def save():
    """raw/ -> inputs/institutions.json.xz: without telephone numbers, mail, links and long texts, without the drug-treatment centres."""
    import glob, lzma
    out = {}
    for p in sorted(glob.glob(I+'raw/l*.json')):
        k = re.search(r'l(\d+)\.json', p).group(1); out[k] = []
        for r in json.load(open(p)):
            a = {n:v for n, v in r['attributes'].items() if v not in (None, '') and not (isinstance(v, str) and (PH.search(v) or len(v) > 140))}; g = r.get('geometry') or {}
            if BAD.search(json.dumps(r, ensure_ascii=False)): continue
            if 'x' in g: a['x'] = round(g['x'], 7); a['y'] = round(g['y'], 7)
            out[k].append(a)
    with lzma.open(IN, 'wt', encoding='utf-8') as f: f.write(json.dumps(out, ensure_ascii=False, separators=(',', ':')))
    print(len(out), 'lists', sum(map(len, out.values())), 'rows')
if __name__ == '__main__':
    if sys.argv[1:2] == ['fetch']: fetch([int(a) for a in sys.argv[2:]])
    elif sys.argv[1:2] == ['save']: save()
    elif sys.argv[1:2] == ['build']: import institutions_build; institutions_build.main()
