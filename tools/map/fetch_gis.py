"""Download the public GIS layers of Tel Aviv-Yafo municipality for the game area (only fields the game needs; holder names and the like are never asked for).
python3 fetch_gis.py [layer ids]   ->  $GISDATA/l<id>.json      Source: gisn.tel-aviv.gov.il, credit "עיריית תל אביב-יפו"."""
import json, sys, subprocess, urllib.parse as up, time, os
B = 'https://gisn.tel-aviv.gov.il/arcgis/rest/services/IView2/MapServer/'; BOX = '34.7709,32.0641,34.7996,32.0846'
G = os.environ.get('GISDATA', '/tmp/claude-0/s/565722510795/scratchpad/gis/')
L = {513: 'oid_mivne,id_binyan,t_sug_mivne,ms_komot,shem_mivne,t_amudim,gova_simplex_2019,min_height,max_height,year,dsm_mean,dsm_max', 628: 'oid,location_type,tree_name,scientific_name', 574: 'OBJECTID,Shape_Area', 543: 'oid_amud,k_sug,t_sug,ms_panasim',
     547: 'oid_zomet,id_tzomet,shem_tzomet_win,sw_ramzor,sw_pail', 956: 'oid_tachana,makat_mot,stop_name,signs', 577: '*', 611: '*', 387: 'OBJECTID,t_rechov,t_sug_tezu,speed', 503: 'oid_shetach,shem_gan,sug_gan,ms_area', 551: 'oid_shetach,shem_gan,sug_gan,ms_area',
     507: 'oid_rechov,k_rechov,t_rechov,shem_angli,t_sug,k_kivun,k_reka', 499: 'oid_site,matzav_bniya', 925: 'OBJECTID,shimush,shem_rechov,ms_bayit,shetach', 527: 'oid_ktovet,t_rechov,ms_bayit,ms_zavit,t_rechov_eng', 951: 'oid_hanaya,ms_mekomot', 835: 'OBJECTID,tachana_id',
     841: 'oid_mdaa,mikum', 787: 'oid,t_sug,ms_mechalim', 673: 'oid_berez,t_sug', 916: 'oid_phone', 550: '*', 662: 'OBJECTID,mekum', 690: 'oid_ATM,ATM_type', 592: 'oid_mitkan,t_sug', 682: 'oid,t_hatraa', 696: 'OBJECTID', 834: 'OBJECTID', 524: '*', 514: '*', 837: '*'}
def post(i, d):
    for k in range(5):
        r = subprocess.run(['curl', '-sS', '--compressed', '--http1.1', '-m', '60', '-X', 'POST', '--data', up.urlencode(d), f'{B}{i}/query'], capture_output=True, text=True)
        try:
            j = json.loads(r.stdout)
            if 'error' not in j: return j
            if j['error'].get('code') == 400: print(i, j['error']); return None
        except Exception: pass
        time.sleep(2*(k+1))
if __name__ == '__main__':
    os.makedirs(G, exist_ok=True)
    for i in [int(a) for a in sys.argv[1:]] or list(L):
        F = []; n = 500 if i == 574 else 1000
        while True:
            j = post(i, dict(where='1=1', geometry=BOX, geometryType='esriGeometryEnvelope', inSR=4326, outSR=4326, spatialRel='esriSpatialRelIntersects', outFields=L.get(i, '*'), returnGeometry='true', geometryPrecision=8, resultOffset=len(F), resultRecordCount=n, f='json'))
            if not j: break
            F += j.get('features', [])
            if not j.get('exceededTransferLimit') or not j.get('features'): break
        json.dump(F, open(f'{G}l{i}.json', 'w'), ensure_ascii=False); print(i, len(F), flush=True)
