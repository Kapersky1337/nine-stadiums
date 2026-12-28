#!/usr/bin/env python3
"""Check stored results offline. The optional network checks use public Wikimedia data only."""
from pathlib import Path
from collections import Counter, defaultdict
from urllib.parse import urlsplit, parse_qs, urlencode
from urllib.request import Request, urlopen
import argparse
import csv
import gzip
import hashlib
import json
import math
import re
import sys
import time

ROOT = Path(__file__).resolve().parent
MARK = {'ja': r'37\|23\|2\.63\|N\|5\|58\|13\.80*\|W(?:\||})',
        'zh': r'33\|50\|49\.64\|S\|151\|3\|48\.30*\|E(?:\||})'}
DIGEST = {'ja': '58babc78398645e95fed08f9c6dc0369a22788ef060174cf98114fd33496e059',
          'zh': 'faa73253b98c9d60bf073ffb7987f28064a25367499057cef0a485e124bd1d56'}

def read(name):
    with (ROOT/name).open(encoding='utf-8',newline='') as source:
        return list(csv.DictReader(source))

def check(ok, message):
    if not ok:
        raise ValueError(message)

def dms(parts):
    deg,minutes,sec,hemisphere = parts
    check(hemisphere in 'NSEW' and len(hemisphere)==1, 'Unknown hemisphere')
    return (-1 if hemisphere in 'SW' else 1)*(float(deg)+float(minutes)/60+float(sec)/3600)

def distance(a,b):
    p,q=map(math.radians,a)
    u,v=map(math.radians,b)
    s=math.sin((p-u)/2)**2+math.cos(p)*math.cos(u)*math.sin((q-v)/2)**2
    return 2*6371.0088*math.asin(math.sqrt(min(s,1)))

def fetch(language,params):
    url='https://'+language+'.wikipedia.org/w/api.php?'+urlencode(dict(format='json',maxlag=5,**params))
    req=Request(url,headers={'User-Agent':'StadiumPins/1.0 (public revision verification; https://github.com/Kapersky1337)'})
    for delay in [1,8,20]:
        time.sleep(delay)
        with urlopen(req,timeout=60) as response:
            doc=json.load(response)
        if not doc.get('error'):return doc
        if doc['error']['code']!='maxlag':break
    raise RuntimeError(doc.get('error'))

def check_history(row, records):
    lang=row['language']
    after=[r['revision'] for r in records]
    for i in range(0,len(records),40):
        group=records[i:i+40]
        result=fetch(lang,dict(action='query',prop='revisions',revids='|'.join(after[i:i+40]),rvprop='ids|timestamp|content',rvslots='main'))
        revs=result['query']['pages'][row['pageid']]['revisions']
        by_id={str(r['revid']):r for r in revs}
        for r in group:
            data=by_id[r['revision']]
            check(data['timestamp']==r['timestamp_utc'],'Timestamp changed')
            compact=re.sub(r'\s+','',data['slots']['main']['*']).upper()
            found=bool(re.search(MARK[lang],compact))
            check(found==bool(int(r['contains_target_dms'])), 'Check revision '+r['revision'])
    print('Rechecked',row['title_en'],len(records),'public revision texts',flush=True)

def verify_dump(folder, lang, rows):
    filename=folder/(lang+'wiki-20261201-geo_tags.sql.gz')
    with filename.open('rb') as f:
        h=hashlib.sha256()
        for data in iter(lambda:f.read(1048576),b''):h.update(data)
    check(h.hexdigest()==DIGEST[lang], 'Unexpected dump checksum')
    ids=set()
    with gzip.open(filename,'rb') as f:
        for line in f:
            m=re.match(rb"^\(\d+,(\d+),'earth',1,([^,]+),([^,]+),",line)
            if m and m[2].decode()==rows[0]['link_lat'] and m[3].decode()==rows[0]['link_lon']:
                ids.add(m[1].decode())
    check(ids==set(r['pageid'] for r in rows),'Dump page list mismatch')
    print(filename.name,'matches',len(ids),'primary Earth records')

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--history',action='store_true',help='Refetch historical public source revisions in batches')
    parser.add_argument('--dumps',type=Path,help='Check a local folder containing the two December 1 Wikimedia geo_tags dumps')
    parser.add_argument('--live',action='store_true',help='Report current coordinate differences, including subsequent edits')
    args=parser.parse_args()
    history=defaultdict(list)
    for r in read('revisions.csv'):history[r['item']].append(r)
    summaries=defaultdict(list)
    clusters=Counter()
    for r in read('coordinates.csv'):
        q=r['item']
        lang=r['language']
        summaries[lang].append(r)
        url=urlsplit(r['geohack'])
        check(url.hostname=='geohack.toolforge.org','Unexpected link domain')
        fields=parse_qs(url.query)['params'][0].split('_')
        linked=(dms(fields[:4]),dms(fields[4:8]))
        check(all(abs(linked[i]-float(r['link_'+axis]))<5.1e-9 for i,axis in enumerate(['lat','lon'])),'DMS mismatch '+q)
        clusters[linked]+=1
        km=distance((float(r['map_lat']),float(r['map_lon'])),linked)
        check(abs(km-float(r['km_spherical']))<=.00051,'Distance mismatch '+q)
        check((km<0.05)==(r['status']=='control'),'Control mismatch '+q)
        records=history[q]
        check(len(records)==int(r['inspected']) and records[-1]['revision']==r['revision'],'Revision mismatch '+q)
        flags=[int(x['contains_target_dms']) for x in records]
        check(flags==sorted(flags) and sum(flags)==int(r['matching']),'Transition mismatch '+q)
        first=records[flags.index(1)]
        check(first['revision']==r['first_match'] and first['timestamp_utc']==r['first_utc'],'First occurrence mismatch '+q)
        print(lang,r['title_en'],f'{km:,.3f} km',first['timestamp_utc'],r['status'],flush=True)
        if args.history: check_history(r,records)
    check(sorted(clusters.values())==[3,9], 'Group sizes differ')
    for lang,rows in summaries.items():
        if args.dumps:verify_dump(args.dumps,lang,rows)
        if args.live:
            data=fetch(lang,dict(action='query',pageids='|'.join(r['pageid'] for r in rows),prop='coordinates|info',colimit='max'))
            for r in rows:
                t=data['query']['pages'][r['pageid']]
                p=[(c['lat'],c['lon']) for c in t.get('coordinates',[]) if c.get('globe')=='earth' and 'primary' in c]
                match=(float(r['link_lat']),float(r['link_lon'])) in p
                print('Live',r['title_en'],t.get('lastrevid'),'same point' if match else 'changed or absent',p)
    print('Checks passed for',sum(clusters.values()),'pages and',sum(map(len,history.values())),'revision records.')

if __name__=='__main__':
    main()
