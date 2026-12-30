#!/usr/bin/env python3
# © You've Been Flocked!, all rights reserved.
"""Asks the public Overpass service for every mapped plate reader in the United States and on Bonaire
(PLACES) and writes the camera list. When the answer fails it asks again after 10 minutes, three times in all. When no answer
comes, or it holds over 5 % fewer cameras than the last list, it stops with exit code 3 and the old
list stays.
Usage: weekly_cameras.py <the last cameras_info.json, or -> <out folder>"""
import datetime, gzip, hashlib, json, math, pathlib, sqlite3, sys, time, urllib.parse, urllib.request
from zoneinfo import ZoneInfo

EASTERN = ZoneInfo('America/New_York')
TRIES, APART = 3, 600  # seconds
# each place on the list: its name, then where it is, as an area's tags or as a box south,west,north,east
PLACES = [
    ('United States', '["ISO3166-1"="US"]["admin_level"="2"]'),
    ('Bonaire', '11.98,-68.47,12.34,-68.17'),
]
READERS = 'node["surveillance:type"~"^alpr$",i]'
AREAS = ''.join(f'area{where}->.p{n};' for n, (_, where) in enumerate(PLACES) if where.startswith('['))
EACH = ''.join(f'{READERS}({f"area.p{n}" if where.startswith("[") else where});' for n, (_, where) in enumerate(PLACES))
QUESTION = f'[out:json][timeout:600][maxsize:1073741824];{AREAS}({EACH});out meta;'

# each line: the name in the list, then the map's tags it is taken from, the first that is filled in
FIELDS = [line.split() for line in '''
manufacturer manufacturer surveillance:manufacturer brand
direction direction camera:direction
model camera:model model
operator operator
mount camera:mount mount
zone surveillance:zone
type camera:type
ref ref
started start_date
checked check_date survey:date
description description
'''.strip().splitlines()]


def stop(why):
    print('KEPT THE OLD LIST:', why)
    sys.exit(3)


def moment(text):
    return datetime.datetime.fromisoformat(text.replace('Z', '+00:00')).astimezone(EASTERN)


def camera(point):
    """One entry of the list. Who mapped it is never read."""
    tags = point.get('tags', {})
    entry = {'id': point['id'], 'lat': round(point['lat'], 7), 'lon': round(point['lon'], 7), 'manufacturer': None, 'direction': None}
    for name, *sources in FIELDS:
        filled = [tags[s].strip() for s in sources if tags.get(s, '').strip()]
        if filled:
            entry[name] = filled[0]
    if 'timestamp' in point:
        entry['changed'] = moment(point['timestamp']).strftime('%Y-%m-%d')
    return entry


def database(cameras, path):
    """The same list for the phone, findable by squares of one degree."""
    path.unlink(missing_ok=True)
    db = sqlite3.connect(path)
    db.executescript('''PRAGMA page_size = 4096;
        CREATE TABLE cameras(id INTEGER PRIMARY KEY, square INTEGER NOT NULL, lat REAL NOT NULL, lon REAL NOT NULL,
                             maker TEXT, direction TEXT, details TEXT NOT NULL);''')
    for c in cameras:
        rest = dict(c)
        number, lat, lon, maker, direction = (rest.pop(k) for k in ('id', 'lat', 'lon', 'manufacturer', 'direction'))
        db.execute('INSERT INTO cameras VALUES(?,?,?,?,?,?,?)', (number, (math.floor(lat) + 90) * 1000 + math.floor(lon) + 180, lat, lon, maker, direction,
                                                               json.dumps(rest, ensure_ascii=False, separators=(',', ':'))))
    db.execute('CREATE INDEX by_square ON cameras(square)')
    db.commit()
    db.execute('VACUUM')
    db.close()
    return path.read_bytes()


def ask():
    """The whole answer, or the end of this run after the last try."""
    request = urllib.request.Request('https://overpass-api.de/api/interpreter', urllib.parse.urlencode({'data': QUESTION}).encode(),
                                     {'User-Agent': 'youve-been-flocked-data, weekly camera list'})
    for n in range(1, TRIES + 1):
        try:
            with urllib.request.urlopen(request, timeout=900) as reply:
                answer = json.load(reply)
            why = answer.get('remark') or ('' if answer.get('elements') else 'an empty answer')
        except Exception as e:
            why = f'the question failed: {e}'
        if not why:
            return answer
        print(f'try {n} of {TRIES}: {why}', flush=True)
        if n < TRIES:
            time.sleep(APART)
    stop(why)


def main():
    last, out = sys.argv[1], pathlib.Path(sys.argv[2])
    answer = ask()
    cameras = sorted((camera(p) for p in answer['elements']), key=lambda c: c['id'])
    before = 0 if last == '-' else json.loads(pathlib.Path(last).read_text())['cameras']
    print(len(cameras), 'cameras now,', before, 'in the last list')
    if not cameras or len(cameras) < before * 0.95:
        stop('over 5 % fewer cameras')
    taken = moment(answer['osm3s']['timestamp_osm_base'])
    plain = json.dumps(cameras, ensure_ascii=False, separators=(',', ':')).encode()
    (out / 'cameras.json.gz').write_bytes(gzip.compress(plain, 9, mtime=0))
    raw = database(cameras, out / 'cameras.sqlite')
    (out / 'cameras.sqlite.gz').write_bytes(gzip.compress(raw, 9, mtime=0))
    (out / 'cameras_info.json').write_text(json.dumps({
        'area': ', '.join(name for name, _ in PLACES), 'data_date': taken.strftime('%Y-%m-%d'), 'data_time_eastern': taken.strftime('%Y-%m-%d %H:%M:%S %Z'), 'source': 'OpenStreetMap',
        'licence': 'ODbL 1.0, © OpenStreetMap contributors', 'cameras': len(cameras), 'bytes': len(raw), 'sha256': hashlib.sha256(raw).hexdigest()}, ensure_ascii=False))


if __name__ == '__main__':
    main()
