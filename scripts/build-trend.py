#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""School · students over time (time-series plan TS-10) → data/trend/students-obec.json and students-all.json.

Reads production's school answers (GET only) for the country, the 77 provinces and their 928 districts, and writes two
trend files in the citymeter-trend/1 contract (the hub's docs/time-series/trend.schema.json):

  students-obec.json   students in OBEC schools only (typeId 111), 2007–2026: one definition, so a 20-year line
  students-all.json    students in every affiliation production reports (typeId 101–116), 2022–2026

The two are never joined into one line: before 2022 production reports OBEC schools only, from 2022 every affiliation,
so the national count jumps from about 6.6 to about 10.9 million because the definition changed, not the children.
Counts are by the school's location. A year without a school row for an area is `no_data`, never 0. Every size class
production reports (XS · S · M · L · XL · Many · Unknown) is summed.

  CITYMETER_API_BASE=<api base> python3 -I scripts/build-trend.py --fetch   # read production into .cache/school-trend
  python3 -I scripts/build-trend.py                                          # build from the raw answers
  python3 -I scripts/build-trend.py --check                                  # rebuild and compare byte for byte

District addresses come from the hub's area crosswalk (TS-04, by code only): --crosswalk ../CityMETER/.cache/crosswalk.
The raw answers stay out of the repository (.cache/, about 230 MB); data/trend/students-receipts.json keeps the bytes,
SHA-256 and time of every answer read. Checks that stop the build: the districts of a province add up to the province
and the provinces to the country in every year of both files, and the national OBEC count is 8,001,104 in 2007 and
6,165,852 in 2026 (the plan's acceptance, read from production on 2026-12-12).
"""
import argparse
import datetime as dt
import hashlib
import json
import os
import sys
import time
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'data/trend'
RAW = ROOT / '.cache/school-trend'
ICT = dt.timezone(dt.timedelta(hours=7))
OBEC = 111
OBEC_YEARS = range(2007, 2027)
ALL_YEARS = range(2022, 2027)
COUNTRY_KEY = '00000000-0000-0000-0000-000000000000'
ACCEPT = {('TH', 2007): 8001104, ('TH', 2026): 6165852}


def dump(obj):
    return json.dumps(obj, ensure_ascii=False, separators=(',', ':')) + '\n'


def fetch(base, route, target):
    request = urllib.request.Request(base.rstrip('/') + '/' + route, headers={'User-Agent': 'CityMETER-School-trend-build', 'Accept-Encoding': 'identity'})
    with urllib.request.urlopen(request, timeout=300) as response:
        if response.status != 200:
            raise SystemExit(f'{route}: HTTP {response.status}')
        body = response.read()
    json.loads(body)  # a body that is not JSON stops here, before it is kept
    target.write_bytes(body)
    return {'bytes': len(body), 'sha256': hashlib.sha256(body).hexdigest(), 'retrievedAt': dt.datetime.now(ICT).isoformat(timespec='seconds')}


def read_raw(raw):
    meta = json.loads((raw / '_reads.json').read_text('utf-8'))
    lv0 = raw / 'lv0.json'
    if hashlib.sha256(lv0.read_bytes()).hexdigest() != meta['lv0']['sha256']:
        raise SystemExit('lv0.json differs from its receipt')
    provinces = {}
    for code, rec in meta['lv1'].items():
        body = (raw / f'lv1-{code}.json').read_bytes()
        if hashlib.sha256(body).hexdigest() != rec['sha256']:
            raise SystemExit(f'lv1-{code}.json differs from its receipt')
        provinces[code] = json.loads(body)['value']
    return meta, json.loads(lv0.read_bytes())['value'], provinces


def totals(rows):
    """Students per year: OBEC only, and every affiliation."""
    obec, every = {}, {}
    for r in rows:
        y, n = int(r['year']), r['totalStudent']
        if not isinstance(n, int) or n < 0:
            raise SystemExit(f'unexpected totalStudent {n!r}')
        every[y] = every.get(y, 0) + n
        if r['typeId'] == OBEC:
            obec[y] = obec.get(y, 0) + n
    return obec, every


def points(values, years):
    return [[str(y), values[y], 'measured_zero' if values[y] == 0 else 'measured'] if y in values else [str(y), None, 'no_data'] for y in years]


def build(raw, crosswalk):
    meta, lv0, lv1 = read_raw(raw)
    districts = json.loads((crosswalk / 'D.json').read_text('utf-8'))['map']
    provinces = json.loads((crosswalk / 'P.json').read_text('utf-8'))['map']
    obec, every = {}, {}
    o, a = totals(lv0['countryDatas'][COUNTRY_KEY]['rows'])
    obec['TH'], every['TH'] = o, a
    for uuid, body in lv0['provinceDatas'].items():
        code = provinces.get(uuid)
        if not code:
            raise SystemExit(f'province {uuid} is not in the crosswalk')
        obec[code], every[code] = totals(body['rows'])
    placed = set()
    for code, value in lv1.items():
        for uuid, body in value['districtDatas'].items():
            at = districts.get(uuid)
            if not at or not at.startswith(code + '/D/'):
                raise SystemExit(f'district {uuid} of {code} is not in the crosswalk')
            obec[at], every[at] = totals(body['rows'])
            placed.add(at)
    problems = []
    for years, table, label in ((OBEC_YEARS, obec, 'OBEC'), (ALL_YEARS, every, 'all')):
        prov = [k for k in table if k != 'TH' and '/' not in k]
        for y in years:
            if sum(table[p].get(y, 0) for p in prov) != table['TH'].get(y, 0):
                problems.append(f'{label} {y}: provinces {sum(table[p].get(y, 0) for p in prov):,} ≠ country {table["TH"].get(y, 0):,}')
            for p in prov:
                ds = [k for k in table if k.startswith(p + '/D/')]
                if sum(table[d].get(y, 0) for d in ds) != table[p].get(y, 0):
                    problems.append(f'{label} {y} {p}: districts {sum(table[d].get(y, 0) for d in ds):,} ≠ province {table[p].get(y, 0):,}')
    for (at, y), want in ACCEPT.items():
        if obec[at].get(y) != want:
            problems.append(f'OBEC {at} {y}: {obec[at].get(y)} ≠ {want:,} (acceptance)')
    parents = {k: (k.split('/')[0] if '/' in k else 'TH') for k in obec if k != 'TH'}
    order = sorted(obec, key=lambda k: (k != 'TH', '/' in k, k))
    lv0_receipt = meta['lv0']
    source = {
        'name': 'CityMETER production · school (ทะเบียนนักเรียน)',
        'endpoint': 'school/info/lv0 · school/info/lv1/{province uuid}',
        'retrievedAt': lv0_receipt['retrievedAt'][:19] + lv0_receipt['retrievedAt'][19:],
        'sha256': lv0_receipt['sha256'],
    }
    boundary = {'level': 'D', 'version': 'CityMETER production base · 77 จังหวัด · 928 อำเภอ',
                'crosswalk': 'hub docs/time-series/crosswalk-summary.json (TS-04)'}
    direction = {'rule': 'yearly-first-last', 'flatPct': 2, 'consistency': [80, 60]}
    common_notes = ['นับตามที่ตั้งโรงเรียน ไม่ใช่ที่อยู่ของนักเรียน',
                    'ปีที่พื้นที่ไม่มีแถวโรงเรียนในคำตอบเป็น no_data ไม่ใช่ศูนย์',
                    'คำตอบดิบทุกจังหวัด ขนาด และ SHA-256 อยู่ใน data/trend/students-receipts.json']
    obec_doc = {
        'schema': 'citymeter-trend/1',
        'measure': {'id': 'students-obec', 'th': 'นักเรียนสังกัด สพฐ.', 'en': 'Students in OBEC schools', 'unit': 'คน',
                    'unitEn': 'students', 'denominator': None, 'kind': 'S1', 'additive': True},
        'source': source,
        'time': {'mode': 'YEAR', 'grain': 'year', 'start': '2007', 'end': '2026', 'preliminaryFrom': None, 'calendar': 'gregorian'},
        'boundary': boundary,
        'segments': [{'id': 'obec', 'from': '2007', 'to': '2026',
                      'definition': 'นักเรียนในโรงเรียนสังกัด สพฐ. (typeId 111) ทุกขนาด นับตามที่ตั้งโรงเรียน'}],
        'areas': {k: points(obec[k], OBEC_YEARS) for k in order},
        'parents': {k: parents[k] for k in order if k != 'TH'},
        'display': {'chart': 'line', 'transform': 'index', 'scale': 'landometer-series-10-v8',
                    'question': 'นักเรียนสังกัด สพฐ. ในพื้นที่นี้เพิ่มหรือลดอย่างไร เทียบกับพื้นที่ที่ใหญ่กว่า',
                    'questionEn': 'How have OBEC students here changed against the larger area', 'table': True},
        'direction': direction,
        'notes': common_notes + ['สังกัด สพฐ. เท่านั้นทั้ง 20 ปี จึงอ่านต่อกันได้ · ตั้งแต่ 2565 production รายงานทุกสังกัดด้วย ซึ่งอยู่ในไฟล์ students-all.json และไม่ต่อกับเส้นนี้'],
    }
    all_doc = {
        'schema': 'citymeter-trend/1',
        'measure': {'id': 'students-all', 'th': 'นักเรียนทุกสังกัด', 'en': 'Students in every affiliation', 'unit': 'คน',
                    'unitEn': 'students', 'denominator': None, 'kind': 'S1', 'additive': True},
        'source': source,
        'time': {'mode': 'YEAR', 'grain': 'year', 'start': '2022', 'end': '2026', 'preliminaryFrom': None, 'calendar': 'gregorian'},
        'boundary': boundary,
        'segments': [{'id': 'all-types', 'from': '2022', 'to': '2026',
                      'definition': 'นักเรียนทุกสังกัดที่ production รายงาน (typeId 101–116) ทุกขนาด นับตามที่ตั้งโรงเรียน',
                      'note': 'เริ่ม 2565 เพราะก่อนหน้านั้น production รายงานเฉพาะ สพฐ. จึงไม่ต่อกับเส้น สพฐ.'}],
        'areas': {k: points(every[k], ALL_YEARS) for k in order},
        'parents': {k: parents[k] for k in order if k != 'TH'},
        'display': {'chart': 'line', 'transform': 'index', 'scale': 'landometer-series-10-v8',
                    'question': 'นักเรียนทุกสังกัดในพื้นที่นี้ 5 ปีล่าสุดเป็นอย่างไร',
                    'questionEn': 'Students in every affiliation here over the latest five years', 'table': True},
        'direction': direction,
        'notes': common_notes,
    }
    receipts = {'schema': 'citymeter-school-trend-receipts/1', 'task': 'TS-10', 'routeHostless': True,
                'lv0': {'endpoint': 'school/info/lv0', **meta['lv0']},
                'lv1': [{'province': code, 'endpoint': 'school/info/lv1/{province uuid}', **meta['lv1'][code]} for code in sorted(meta['lv1'])],
                'areas': {'country': 1, 'provinces': len([k for k in obec if k != 'TH' and '/' not in k]), 'districts': len(placed)},
                'checks': {'districtsSumToProvince': not [p for p in problems if 'districts' in p],
                           'provincesSumToCountry': not [p for p in problems if 'provinces' in p],
                           'acceptance': {f'{at} {y}': v for (at, y), v in ACCEPT.items()}}}
    return {'students-obec.json': dump(obec_doc), 'students-all.json': dump(all_doc),
            'students-receipts.json': json.dumps(receipts, ensure_ascii=False, indent=1) + '\n'}, problems, len(placed)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('--fetch', action='store_true')
    ap.add_argument('--check', action='store_true')
    ap.add_argument('--raw', type=Path, default=RAW)
    ap.add_argument('--crosswalk', type=Path, default=ROOT.parent / 'CityMETER/.cache/crosswalk')
    a = ap.parse_args()
    if a.fetch:
        base = os.environ.get('CITYMETER_API_BASE')
        if not base:
            raise SystemExit('set CITYMETER_API_BASE to the production API base')
        a.raw.mkdir(parents=True, exist_ok=True)
        provinces = json.loads((a.crosswalk / 'P.json').read_text('utf-8'))['map']
        meta = {'lv0': fetch(base, 'school/info/lv0', a.raw / 'lv0.json'), 'lv1': {}}
        for uuid, code in sorted(provinces.items(), key=lambda kv: kv[1]):
            meta['lv1'][code] = fetch(base, f'school/info/lv1/{uuid}', a.raw / f'lv1-{code}.json')
            print(code, meta['lv1'][code]['bytes'], flush=True)
            time.sleep(0.5)
        (a.raw / '_reads.json').write_text(json.dumps(meta, indent=1) + '\n', 'utf-8')
    files, problems, districts = build(a.raw, a.crosswalk)
    for p in problems:
        print('PROBLEM', p)
    if problems:
        raise SystemExit(f'{len(problems)} problems; nothing written')
    if districts != 928:
        raise SystemExit(f'{districts} districts placed, expected 928')
    if a.check:
        bad = [n for n, text in files.items() if (OUT / n).read_text('utf-8') != text]
        if bad:
            raise SystemExit(f'differs from the committed files: {bad}')
        print(f'OK: {len(files)} files rebuilt byte for byte · {districts} districts · sums and acceptance hold')
        return
    OUT.mkdir(parents=True, exist_ok=True)
    for n, text in files.items():
        (OUT / n).write_text(text, 'utf-8')
        print(n, len(text.encode('utf-8')))


if __name__ == '__main__':
    main()
