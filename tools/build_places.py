#!/usr/bin/env python3
"""Build places.tsv.gz: US cities and towns for instant suggestions in the address boxes.

Sources (all US Census Bureau, public domain):
  - 2024 Gazetteer, places:           2024_Gaz_place_national.txt   (name, state, location)
  - 2024 Gazetteer, county subdivisions: 2024_Gaz_cousubs_national.txt (New England towns)
  - Vintage 2023 population estimates:  sub-est2023.csv
    https://www2.census.gov/geo/docs/maps-data/data/gazetteer/2024_Gazetteer/2024_Gaz_place_national.zip
    https://www2.census.gov/geo/docs/maps-data/data/gazetteer/2024_Gazetteer/2024_Gaz_cousubs_national.zip
    https://www2.census.gov/programs-surveys/popest/datasets/2020-2023/cities/totals/sub-est2023.csv

    python3 tools/build_places.py DATA_DIR places.tsv.gz

Every incorporated place and census-designated place in the 50 states and DC, plus the towns of
the six New England states (where the town, not a "place", is what people call home). One line
per place, most populous first (the order is the ranking; places the population estimates don't
cover, such as census-designated places, come last):  name <TAB> state <TAB> lat <TAB> lon
(coordinates to 3 decimals, about 100 m).
The whole file is gzip-compressed.
"""
import csv, gzip, os, re, sys

NE = {'09', '23', '25', '33', '44', '50'}   # CT ME MA NH RI VT
SUFFIX = re.compile(r'\s+(?:(?:city and borough|consolidated government|metropolitan government|metro government|'
                    r'unified government|urban county|city|town|village|CDP|borough|municipality|plantation|'
                    r'township|charter township|corporation|government|location|reservation|grant|purchase|gore)'
                    r'(?:\s+\(balance\))?)$')


def clean(name):
    prev = None
    while prev != name:
        prev, name = name, SUFFIX.sub('', name).strip()
    return name


def main(d, out):
    pop = {}
    with open(os.path.join(d, 'sub-est2023.csv'), encoding='latin-1') as f:
        for r in csv.DictReader(f):
            if r['SUMLEV'] == '162':
                pop['P' + r['STATE'] + r['PLACE']] = int(r['POPESTIMATE2023'] or 0)
            elif r['SUMLEV'] == '061' and r['STATE'] in NE:
                pop['M' + r['STATE'] + r['COUSUB']] = int(r['POPESTIMATE2023'] or 0)
    rows = {}

    def add(name, st, lat, lon, p):
        if not name or st == 'PR':
            return
        k = (name.lower(), st)
        if k in rows and rows[k][4] >= p:
            return
        rows[k] = (name, st, round(float(lat), 3), round(float(lon), 3), p)

    def read(fn):
        with open(os.path.join(d, fn), encoding='utf-8') as f:
            rd = csv.reader(f, delimiter='\t')
            head = [h.strip() for h in next(rd)]
            for r in rd:
                yield dict(zip(head, (x.strip() for x in r)))

    for r in read('2024_Gaz_place_national.txt'):
        name, st, g = clean(r['NAME']), r['USPS'], r['GEOID']
        p = pop.get('P' + g, 0)
        add(name, st, r['INTPTLAT'], r['INTPTLONG'], p)
        # "Nashville-Davidson", "Louisville/Jefferson County": also findable by the first name
        for sep in ('-', '/'):
            if sep in name and p > 20000:
                add(name.split(sep)[0].strip(), st, r['INTPTLAT'], r['INTPTLONG'], p)
    for r in read('2024_Gaz_cousubs_national.txt'):
        g = r['GEOID']
        if g[:2] in NE and r['FUNCSTAT'] in ('A', 'F') and re.search(r' (town|city|plantation)$', r['NAME']):
            add(clean(r['NAME']), r['USPS'], r['INTPTLAT'], r['INTPTLONG'], pop.get('M' + g[:2] + g[5:], 0))
    lines = sorted(rows.values(), key=lambda x: (-x[4], x[0]))
    with gzip.open(out, 'wt', encoding='utf-8', compresslevel=9) as f:
        for n, st, la, lo, p in lines:
            f.write(f'{n}\t{st}\t{la:g}\t{lo:g}\n')
    print(len(lines), 'places,', os.path.getsize(out), 'bytes')


if __name__ == '__main__':
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2])
