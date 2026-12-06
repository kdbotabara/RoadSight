#!/usr/bin/env python3
"""Build climate.bin.gz: typical conditions by week of the year at NOAA weather stations.

Source: NOAA NCEI Global Historical Climatology Network - Daily (GHCN-Daily), read from the
public copy on AWS (s3://noaa-ghcn-pds, parquet/by_year). Run tools/build_climate.sh first to
download the yearly parquet files, then:

    python3 tools/build_climate.py DATA_DIR OUT_FILE [FIRST_YEAR LAST_YEAR]

For each US station with 10 years of daily precipitation, snowfall and temperature, and one
well-reporting station per ~0.5 degree cell (plus every airport station that records wind),
it stores, for each 7-day block of the year (52 blocks):
  share of days with snow (>= 0.5 cm), heavy snow (>= 5 cm), rain or snow (>= 2 mm),
  likely icing (precipitation that is not all snow, on a day with a freezing low and either a
  high of 2 C or less or some snow mixed in, or reported
  glaze or ice pellets), freezing temperatures (low <= 0 C), thunder (where recorded),
  strong wind (gusts >= 60 km/h, where recorded), and median high and low;
plus one bit per past day (10 years x 7 days) saying whether it snowed, so the app can tell
how often snow fell anywhere along a leg on the same days.

File layout (little-endian):
  'RSC1', u16 first_year, u16 last_year, u16 blocks, u32 stations
  per station: i16 lat*100, i16 lon*100, u8 flags (1 wind, 2 thunder, 4 airport),
               blocks x 9 bytes [snow, heavy, wet, ice, freeze, thunder, wind (0-250 = 0-100%,
               255 = no data), i8 high C, i8 low C],
               blocks x 9 bytes snow-day bits (bit y*7+d)
The whole file is gzip-compressed.
"""
import gzip, os, struct, sys
from collections import defaultdict
import numpy as np
import pyarrow.parquet as pq
import pyarrow.compute as pc

DATA, OUT = sys.argv[1], sys.argv[2]
Y0, Y1 = (int(sys.argv[3]), int(sys.argv[4])) if len(sys.argv) > 4 else (2016, 2025)
YEARS = list(range(Y0, Y1 + 1)); NY = len(YEARS); NB = 52; CELL = 0.5
CUM = [0, 31, 59, 90, 120, 151, 181, 212, 243, 273, 304, 334]  # day of a 365-day year

def doy(md):  # 'MMDD' -> 0..364, Feb 29 dropped
    m, d = int(md[:2]), int(md[2:])
    return -1 if (m == 2 and d == 29) else CUM[m - 1] + d - 1

# ---- stations ----
meta = {}
for ln in open(os.path.join(DATA, '..', 'ghcnd-stations.txt')):
    if ln.startswith('US'):
        meta[ln[:11]] = (float(ln[12:20]), float(ln[21:30]))
inv = defaultdict(dict)
for ln in open(os.path.join(DATA, '..', 'ghcnd-inventory.txt')):
    if ln.startswith('US'):
        inv[ln[:11]][ln[31:35]] = (int(ln[36:40]), int(ln[41:45]))
span = lambda s, e: e in inv[s] and inv[s][e][0] <= Y0 and inv[s][e][1] >= Y1
core = [s for s in inv if s in meta and all(span(s, e) for e in ('PRCP', 'SNOW', 'TMAX', 'TMIN'))]
windy = {s for s in core if span(s, 'WSF2') or span(s, 'WSFG')}
print(f'{len(core)} candidate stations, {len(windy)} with wind', flush=True)
idx = {s: i for i, s in enumerate(core)}; N = len(core)

ELEMS = ['PRCP', 'SNOW', 'TMAX', 'TMIN', 'WSF2', 'WSFG', 'WT03', 'WT04', 'WT06']
arr = {e: np.full((N, NY, 365), np.nan, np.float32) for e in ELEMS}
ids = __import__('pyarrow').array(core)
for yi, y in enumerate(YEARS):
    for e in ELEMS:
        d = os.path.join(DATA, str(y), e)
        if not os.path.isdir(d):
            continue
        for f in sorted(os.listdir(d)):
            t = pq.read_table(os.path.join(d, f), columns=['ID', 'DATE', 'DATA_VALUE', 'Q_FLAG'])
            t = t.filter(pc.and_(pc.is_in(t['ID'], value_set=ids), pc.is_null(t['Q_FLAG'])))
            if not t.num_rows:
                continue
            si = np.array([idx[s] for s in t['ID'].to_pylist()])
            dd = np.array([doy(x[4:]) for x in t['DATE'].to_pylist()])
            v = t['DATA_VALUE'].to_numpy().astype(np.float32)
            ok = dd >= 0
            arr[e][si[ok], yi, dd[ok]] = v[ok]
    print('loaded', y, flush=True)

# ---- choose stations: one per cell (best record), plus airports with wind ----
def cover(e):
    return np.mean(~np.isnan(arr[e]), axis=(1, 2))
cov = np.minimum.reduce([cover('PRCP'), cover('TMAX'), cover('TMIN')])
csn = cover('SNOW')
good = [i for i in range(N) if cov[i] >= .75 and csn[i] >= .4]
best = {}
for i in good:
    s = core[i]; la, lo = meta[s]
    key = (int(np.floor(la / CELL)), int(np.floor(lo / CELL)))
    score = cov[i] + .5 * csn[i] + (.05 if s.startswith('USW') else 0)
    if key not in best or score > best[key][0]:
        best[key] = (score, i)
pick = {i for _, i in best.values()}
wcov = np.maximum(cover('WSF2'), cover('WSFG'))
pick |= {i for i in good if core[i] in windy and wcov[i] >= .6}
pick = sorted(pick, key=lambda i: (meta[core[i]][0], meta[core[i]][1]))
print(f'{len(pick)} stations kept', flush=True)

# ---- per-station weekly statistics ----
def blk(a, b):  # days of block b (the last block takes the leftover day)
    return a[..., b * 7:(365 if b == NB - 1 else b * 7 + 7)]
q = lambda x: 255 if x is None else int(round(min(1, max(0, x)) * 250))
def frac(ev, valid, mind=20):
    n = int(valid.sum()); return None if n < mind else float(ev[valid].sum()) / n

out = bytearray(b'RSC1' + struct.pack('<HHHI', Y0, Y1, NB, len(pick)))
for i in pick:
    s = core[i]; la, lo = meta[s]
    P, SN, TX, TN = (arr[e][i] for e in ('PRCP', 'SNOW', 'TMAX', 'TMIN'))
    G2, GF = arr['WSF2'][i], arr['WSFG'][i]
    W3, W4, W6 = arr['WT03'][i], arr['WT04'][i], arr['WT06'][i]
    has_w = wcov[i] >= .6; has_t = s.startswith('USW') and not np.all(np.isnan(W3))  # thunder is only recorded reliably at airports
    out += struct.pack('<hhB', round(la * 100), round(lo * 100), (1 if has_w else 0) | (2 if has_t else 0) | (4 if s.startswith('USW') else 0))
    rows, bits = bytearray(), bytearray()
    for b in range(NB):
        p, sn, tx, tn = blk(P, b), blk(SN, b), blk(TX, b), blk(TN, b)
        snow = sn >= 5; heavy = sn >= 50; wet = p >= 20
        # wet, freezing overnight, and either a cold day (high <= 2 C) or a rain/snow mix (some snow, but not all snow)
        mixed = (p >= 5) & (tn <= 0) & ((tx <= 20) | (sn > 0)) & ~(sn >= p / 10 * 5)
        glaze = (blk(W6, b) == 1) | (blk(W4, b) == 1)
        ice = mixed | glaze
        gust = np.where(np.isnan(blk(GF, b)), blk(G2, b) * 1.3, blk(GF, b))
        hi = np.nanmedian(tx) / 10 if np.any(~np.isnan(tx)) else 0
        lw = np.nanmedian(tn) / 10 if np.any(~np.isnan(tn)) else 0
        rows += bytes([q(frac(snow, ~np.isnan(sn))), q(frac(heavy, ~np.isnan(sn))), q(frac(wet, ~np.isnan(p))),
                       q(frac(ice, ~np.isnan(p) & ~np.isnan(tn))), q(frac(tn <= 0, ~np.isnan(tn))),
                       q(frac(blk(W3, b) == 1, ~np.isnan(p))) if has_t else 255,
                       q(frac(gust >= 167, ~np.isnan(gust))) if has_w else 255])
        rows += struct.pack('<bb', int(round(max(-127, min(127, hi)))), int(round(max(-127, min(127, lw)))))
        m = 0
        for yi in range(NY):
            for d in range(7):
                if sn[yi, d] >= 5:
                    m |= 1 << (yi * 7 + d)
        bits += m.to_bytes(9, 'little')
    out += rows + bits
raw = bytes(out)
with gzip.open(OUT, 'wb', compresslevel=9) as f:
    f.write(raw)
print(f'wrote {OUT}: {len(raw)/1e6:.2f} MB raw, {os.path.getsize(OUT)/1e6:.2f} MB gzipped')
