#!/usr/bin/env python3
"""Build stops/: gas, food, lodging, truck stops, rest areas and service plazas near major US roads.

Source: Overture Maps Foundation places and transportation themes (CDLA-Permissive-2.0 for places;
ODbL for transportation, used here only to decide which places are near a major road and not
shipped). Read straight from the public copy on AWS (s3://overturemaps-us-west-2), anonymously.

    python3 tools/build_stops.py OUT_DIR [RELEASE]      e.g. RELEASE=2026-11-18.0

Writes OUT_DIR/index.json and one OUT_DIR/<lat>_<lon>.json per 1-degree tile:
    {"p": [[lat, lon, kind, name], ...]}   kind: g gas, f food, l lodging, t truck stop, r rest area, p service plaza
The app loads only the tiles a route passes through and keeps places within ~1 mile of the route.
"""
import json, math, os, re, sys, time
from collections import defaultdict
import numpy as np
import pyarrow.compute as pc
import pyarrow.dataset as ds
import pyarrow.fs as pfs

OUT = sys.argv[1]; REL = sys.argv[2] if len(sys.argv) > 2 else '2026-11-18.0'
fs = pfs.S3FileSystem(anonymous=True, region='us-west-2', proxy_options=os.environ.get('HTTPS_PROXY') or os.environ.get('https_proxy'))
BASE = f'overturemaps-us-west-2/release/{REL}/'
REGIONS = {'conus': (-125.0, 24.3, -66.8, 49.5), 'ak': (-170.0, 51.0, -129.9, 71.5), 'hi': (-160.4, 18.8, -154.7, 22.4)}
CELL = 0.01          # ~1 km raster of "near a major road"
# keep places up to ~2.7 km from a motorway or trunk road (interstates, freeways, major US highways),
# and gas, lodging, truck stops and rest areas up to ~1 km from other primary roads
ROADS = {'big': (['motorway', 'trunk'], 2.7), 'primary': (['primary'], 1.0)}
FOOD_PER_CELL = 6    # at most this many eateries per ~1 km cell, most reliable first, so city strips don't swamp a tile
t0 = time.time()
log = lambda *a: print(f'[{time.time()-t0:6.0f}s]', *a, flush=True)

def inreg(x0, y0, x1, y1):
    return (ds.field('bbox', 'xmin') >= x0) & (ds.field('bbox', 'xmax') <= x1) & (ds.field('bbox', 'ymin') >= y0) & (ds.field('bbox', 'ymax') <= y1)

# ---- 1. rasters of cells near major roads ----
segs = ds.dataset(BASE + 'theme=transportation/type=segment/', filesystem=fs, format='parquet')
near = {k: {} for k in ROADS}
for rk, (classes, margin) in ROADS.items():
  for rn, (x0, y0, x1, y1) in REGIONS.items():
    W, H = int(math.ceil((x1 - x0) / CELL)) + 2, int(math.ceil((y1 - y0) / CELL)) + 2
    diff = np.zeros((H + 1, W + 1), np.int32)
    n = 0
    for b in segs.to_batches(columns=['bbox'], filter=inreg(x0, y0, x1, y1) & ds.field('class').isin(classes), batch_size=200_000):
        bb = b.column('bbox')
        bx0, bx1 = bb.field('xmin').to_numpy(), bb.field('xmax').to_numpy()
        by0, by1 = bb.field('ymin').to_numpy(), bb.field('ymax').to_numpy()
        my = margin / 111.0
        mx = my / np.cos(np.radians((by0 + by1) / 2))
        c0 = np.clip(((bx0 - mx - x0) / CELL).astype(int), 0, W - 1); c1 = np.clip(((bx1 + mx - x0) / CELL).astype(int), 0, W - 1)
        r0 = np.clip(((by0 - my - y0) / CELL).astype(int), 0, H - 1); r1 = np.clip(((by1 + my - y0) / CELL).astype(int), 0, H - 1)
        np.add.at(diff, (r0, c0), 1); np.add.at(diff, (r0, c1 + 1), -1); np.add.at(diff, (r1 + 1, c0), -1); np.add.at(diff, (r1 + 1, c1 + 1), 1)
        n += len(bx0)
    near[rk][rn] = (x0, y0, diff.cumsum(0).cumsum(1)[:H, :W] > 0)
    log(f'{rk} roads, {rn}: {n} segments, {int(near[rk][rn][2].sum())} cells near them')

def is_near(x, y, rk):
    out = np.zeros(len(x), bool)
    for x0, y0, g in near[rk].values():
        c = ((x - x0) / CELL).astype(int); r = ((y - y0) / CELL).astype(int)
        ok = (c >= 0) & (r >= 0) & (c < g.shape[1]) & (r < g.shape[0])
        out[ok] |= g[r[ok], c[ok]]
    return out

# ---- 2. places ----
GAS = {'gas_station', 'fueling_station', 'truck_gas_station'}
FOOD = {'restaurant', 'fast_food_restaurant', 'casual_eatery', 'cafe', 'coffee_shop', 'diner', 'sandwich_shop', 'pizza_restaurant', 'burger_restaurant', 'breakfast_and_brunch_restaurant', 'steakhouse', 'barbecue_restaurant', 'mexican_restaurant', 'chinese_restaurant', 'american_restaurant'}
LODGE = {'hotel', 'motel', 'inn'}
TRUCKCAT = {'truck_stop', 'truck_gas_station'}
TRUCKRX = re.compile(r"love'?s travel|pilot travel|flying j travel|flying j\b(?!.*(dealer|scale|electric))|travel ?cent(er|re)|truck ?stop|petro (stopping|travel)|\bta (travel|express)|travelcenters|sapp bros|bosselman|iowa 80|kenly 95|ambest|roady'?s|little america|buc-ee'?s|town pump", re.I)
RESTRX = re.compile(r"\b(rest area|rest stop|safety rest|welcome center|travel information center|text stop)\b", re.I)
PLAZARX = re.compile(r"\b(service plaza|travel plaza|service area)\b", re.I)
ANYRX = r"(?i)(rest area|rest stop|welcome center|travel information center|service plaza|travel plaza|service area|travel cent|truck ?stop|love'?s|pilot|flying j|petro|sapp bros|bosselman|iowa 80|ambest|roady|buc-ee|town pump|little america)"
places = ds.dataset(BASE + 'theme=places/type=place/', filesystem=fs, format='parquet')
cols = {'name': ds.field('names', 'primary'), 'cat': ds.field('basic_category'), 'tp': ds.field('taxonomy', 'primary'), 'brand': ds.field('brand', 'names', 'primary'),
        'conf': ds.field('confidence'), 'st': ds.field('operating_status'), 'x': ds.field('bbox', 'xmin'), 'y': ds.field('bbox', 'ymin')}
want = (ds.field('basic_category').isin(list(GAS | FOOD | LODGE | {'convenience_store', 'travel_service', 'ground_transport_facility_or_service', 'lodging'}))
        | ds.field('taxonomy', 'primary').isin(list(GAS | FOOD | LODGE | TRUCKCAT))
        | pc.match_substring_regex(ds.field('names', 'primary'), ANYRX))
recs = []
for rn, (x0, y0, x1, y1) in REGIONS.items():
    n = 0
    for b in places.to_batches(columns=cols, filter=inreg(x0, y0, x1, y1) & want & (ds.field('confidence') >= 0.6), batch_size=200_000):
        x, y = b.column('x').to_numpy(zero_copy_only=False), b.column('y').to_numpy(zero_copy_only=False)
        big = is_near(x, y, 'big'); keep = big | is_near(x, y, 'primary')
        if not keep.any():
            continue
        d = b.to_pydict()
        for i in np.nonzero(keep)[0]:
            nm, cat, tp, br, st = d['name'][i] or '', d['cat'][i] or '', d['tp'][i] or '', d['brand'][i] or '', d['st'][i] or ''
            if not nm or st in ('permanently_closed', 'temporarily_closed'):
                continue
            both = nm + ' ' + br
            if RESTRX.search(nm) and not cat in FOOD | LODGE: k = 'r'
            elif PLAZARX.search(nm) and not cat in LODGE: k = 'p'
            elif tp in TRUCKCAT or (TRUCKRX.search(both) and (cat in GAS | {'convenience_store', 'travel_service', 'ground_transport_facility_or_service'} or tp in GAS)): k = 't'
            elif cat in GAS or tp in GAS: k = 'g'
            elif cat in LODGE or tp in LODGE or (cat == 'lodging' and re.search(r'\b(inn|motel|hotel|suites|lodge)\b', nm, re.I)): k = 'l'
            elif (cat in FOOD or tp in FOOD) and big[i]: k = 'f'
            else:
                continue
            recs.append((round(float(y[i]), 5), round(float(x[i]), 5), k, nm[:60], float(d['conf'][i] or 0)))
            n += 1
    log(f'{rn}: {n} places kept')

# ---- 3. de-duplicate (the same business often appears several times) ----
def m(a, b):  # metres between two (lat, lon)
    return math.hypot((a[0] - b[0]) * 111_000, (a[1] - b[1]) * 111_000 * math.cos(math.radians(a[0])))
RAD = {'g': 120, 'f': 60, 'l': 120, 't': 350, 'r': 600, 'p': 600}
recs.sort(key=lambda r: -r[4])
grid = defaultdict(list); out = []; food_n = defaultdict(int)
norm = lambda s: re.sub(r'[^a-z0-9]', '', s.lower())[:12]
for r in recs:
    key = (int(r[0] * 200), int(r[1] * 200))
    near_ = [o for dx in (-1, 0, 1) for dy in (-1, 0, 1) for o in grid[(key[0] + dx, key[1] + dy)]]
    dup = False
    for o in near_:
        d = m(r, o)
        if o[2] == r[2] and d < RAD[r[2]] and (r[2] in 'trp' or norm(o[3]) == norm(r[3])):
            dup = True; break
        if r[2] == 'g' and o[2] == 't' and d < 300:   # the fuel desk of a truck stop already listed
            dup = True; break
    if not dup and r[2] == 'f':   # thin out eateries in busy areas (records are in confidence order)
        cell = (int(r[0] / CELL), int(r[1] / CELL))
        food_n[cell] += 1
        dup = food_n[cell] > FOOD_PER_CELL
    if not dup:
        grid[key].append(r); out.append(r)
log(f'{len(recs)} -> {len(out)} after removing duplicates')

# ---- 4. tiles ----
os.makedirs(OUT, exist_ok=True)
for f in os.listdir(OUT):
    if f.endswith('.json'):
        os.remove(os.path.join(OUT, f))
tiles = defaultdict(list)
for la, lo, k, nm, _ in out:
    tiles[f'{math.floor(la)}_{math.floor(lo)}'].append([la, lo, k, nm])
for t, ps in tiles.items():
    ps.sort(key=lambda p: (p[0], p[1]))
    with open(os.path.join(OUT, t + '.json'), 'w') as f:
        json.dump({'p': ps}, f, separators=(',', ':'), ensure_ascii=False)
counts = defaultdict(int)
for r in out:
    counts[r[2]] += 1
with open(os.path.join(OUT, 'index.json'), 'w') as f:
    json.dump({'source': f'Overture Maps Foundation, release {REL}', 'built': time.strftime('%Y-%m-%d'), 'tiles': sorted(tiles), 'counts': counts}, f, separators=(',', ':'))
size = sum(os.path.getsize(os.path.join(OUT, x)) for x in os.listdir(OUT))
log(f'wrote {len(tiles)} tiles, {len(out)} places, {size/1e6:.1f} MB: {dict(counts)}')
