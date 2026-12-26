#!/usr/bin/env python3
"""Correct reviewed points of the released data/schools.json without rebuilding the rest (School 0.7.15).

  python3 -I scripts/apply-points.py [--check]

scripts/point-review.json names each school whose register point was checked against the point its own office publishes:
the former point, the accepted one, the day it was checked and the source. The row takes the accepted point and says
whose it is (coordRoles), its nearest stations are measured again (straight line, at most 2,000 m), and meta.points.review
keeps the former point. Everything else stays as built. A second run changes nothing; --check writes nothing.
"""
import argparse
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RAIL_MAX_M = 2000


def metres(a, b):
    la, lb = math.radians(a[0]), math.radians(b[0])
    h = math.sin((lb - la) / 2) ** 2 + math.cos(la) * math.cos(lb) * math.sin(math.radians(b[1] - a[1]) / 2) ** 2
    return 2 * 6371008.8 * math.asin(math.sqrt(h))


def nearest(stations, status, point):
    best = min(((metres(point, (s['lat'], s['lon'])), i) for i, s in enumerate(stations) if s['status'] == status), default=None)
    return (best[1], int(round(best[0]))) if best and best[0] <= RAIL_MAX_M else (-1, -1)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--check', action='store_true')
    a = ap.parse_args()
    rule = json.loads((ROOT / 'scripts/point-review.json').read_text(encoding='utf-8'))
    before = (ROOT / 'data/schools.json').read_text(encoding='utf-8')
    data = json.loads(before)
    cols, stations = data['cols'], data['stations']
    at = {k: i for i, k in enumerate(cols['key'])}
    if rule['role'] not in data['coordRoles']:
        data['coordRoles'].append(rule['role'])
    for c in rule['corrections']:
        i = at[c['key']]
        now = [cols['lat'][i], cols['lon'][i]]
        if now not in (c['from'], c['to']):
            raise SystemExit(f"STOP: {c['key']} stands at {now}, neither the former nor the accepted point")
        cols['lat'][i], cols['lon'][i] = c['to']
        cols['coord'][i] = data['coordRoles'].index(rule['role'])
        cols['rail'][i], cols['railM'][i] = nearest(stations, 'operating', c['to'])
        cols['rail2'][i], cols['rail2M'][i] = nearest(stations, 'construction', c['to'])
    data['meta']['points']['review'] = {'readOn': rule['readOn'], 'corrected': rule['corrections']}
    after = json.dumps(data, ensure_ascii=False, separators=(',', ':')) + ('\n' if before.endswith('\n') else '')
    if a.check:
        raise SystemExit(0 if after == before else 'the points were not reviewed: run scripts/apply-points.py')
    (ROOT / 'data/schools.json').write_text(after, encoding='utf-8')
    print(f"{len(rule['corrections'])} corrected")


if __name__ == '__main__':
    main()
