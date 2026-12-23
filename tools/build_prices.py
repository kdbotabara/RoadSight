#!/usr/bin/env python3
"""Build prices.json: fuel and electricity prices for RoadSight's trip cost estimates.

    python3 tools/build_prices.py prices.json

Downloads, from the U.S. Energy Information Administration (public, no key needed):
  - weekly average retail prices (dollars per gallon) for regular, midgrade and premium gasoline and
    No. 2 diesel, for the U.S., each PADD region and sub-region, and the states EIA reports separately
    https://www.eia.gov/dnav/pet/pet_pri_gnd_a_epm0_pte_dpgal_w.htm
  - monthly average residential electricity price by state (cents per kWh), Electric Power Monthly table 5.6.A
    https://www.eia.gov/electricity/monthly/epm_table_grapher.php?t=epmt_5_6_a

With EIA_API_KEY set (a free key from https://www.eia.gov/opendata/register.php), the same figures come from
EIA's API instead. The GitHub workflow needs that: EIA refuses the file downloads from GitHub's servers.

The typical public fast-charging rate is not published by EIA; FAST below is a planning figure from Paren's
Q3 2026 report on Tesla Supercharger prices (non-member average; members paid about $0.40/kWh). Update it
when a newer report is out.

The GitHub workflow .github/workflows/prices.yml runs this every Wednesday and commits prices.json when
prices changed. If a download fails or a price looks wrong, it stops and the old file stays.

    python3 tools/build_prices.py --same prices.json     (exit 0 if only the build date differs from the last commit)
"""
import datetime, io, json, os, subprocess, sys, urllib.error, urllib.parse, urllib.request

FAST = {'rate': 0.57, 'member': 0.40, 'source': 'Paren, Q3 2026 report on Tesla Supercharger prices (non-member average)'}
GAS = {'regular': 'EPMR', 'midgrade': 'EPMM', 'premium': 'EPMP', 'diesel': 'EPD2D'}
# series names in EIA's sheets -> the area codes the app uses
AREAS = [('U.S.', 'US'), ('New England (PADD 1A)', 'P1A'), ('Central Atlantic (PADD 1B)', 'P1B'), ('Lower Atlantic (PADD 1C)', 'P1C'),
         ('East Coast', 'P1'), ('Midwest', 'P2'), ('Gulf Coast', 'P3'), ('Rocky Mountain', 'P4'),
         ('West Coast (PADD 5) Except California', 'P5X'), ('West Coast', 'P5'),
         ('California', 'CA'), ('Colorado', 'CO'), ('Florida', 'FL'), ('Massachusetts', 'MA'), ('Minnesota', 'MN'),
         ('New York', 'NY'), ('Ohio', 'OH'), ('Texas', 'TX'), ('Washington', 'WA')]
STATES = {'Alabama': 'AL', 'Alaska': 'AK', 'Arizona': 'AZ', 'Arkansas': 'AR', 'California': 'CA', 'Colorado': 'CO', 'Connecticut': 'CT',
          'Delaware': 'DE', 'District of Columbia': 'DC', 'Florida': 'FL', 'Georgia': 'GA', 'Hawaii': 'HI', 'Idaho': 'ID', 'Illinois': 'IL',
          'Indiana': 'IN', 'Iowa': 'IA', 'Kansas': 'KS', 'Kentucky': 'KY', 'Louisiana': 'LA', 'Maine': 'ME', 'Maryland': 'MD',
          'Massachusetts': 'MA', 'Michigan': 'MI', 'Minnesota': 'MN', 'Mississippi': 'MS', 'Missouri': 'MO', 'Montana': 'MT',
          'Nebraska': 'NE', 'Nevada': 'NV', 'New Hampshire': 'NH', 'New Jersey': 'NJ', 'New Mexico': 'NM', 'New York': 'NY',
          'North Carolina': 'NC', 'North Dakota': 'ND', 'Ohio': 'OH', 'Oklahoma': 'OK', 'Oregon': 'OR', 'Pennsylvania': 'PA',
          'Rhode Island': 'RI', 'South Carolina': 'SC', 'South Dakota': 'SD', 'Tennessee': 'TN', 'Texas': 'TX', 'Utah': 'UT',
          'Vermont': 'VT', 'Virginia': 'VA', 'Washington': 'WA', 'West Virginia': 'WV', 'Wisconsin': 'WI', 'Wyoming': 'WY'}


def get(url):
    req = urllib.request.Request(url, headers={'User-Agent': 'RoadSight price builder'})
    try:
        with urllib.request.urlopen(req, timeout=120) as r:
            return r.read()
    except urllib.error.HTTPError as e:   # say why, without the address (it holds the API key)
        why = ' '.join(e.read(2000).decode('utf-8', 'replace').split())
        key = os.environ.get('EIA_API_KEY', '').strip()
        sys.exit(f"EIA answered HTTP {e.code} for {url.split('?')[0]}: {(why.replace(key, '***') if key else why)[:400]}")


def area_of(name):
    for prefix, code in AREAS:   # longest names first where they share a start (West Coast ... Except California)
        if name.startswith(prefix + ' '):
            return code
    return None


def gas_prices():
    import xlrd
    out, week = {}, None
    for fuel, code in GAS.items():
        b = xlrd.open_workbook(file_contents=get(f'https://www.eia.gov/dnav/pet/xls/PET_PRI_GND_A_{code}_PTE_DPGAL_W.xls'))
        out[fuel] = {}
        for sh in b.sheets():
            if not sh.name.startswith('Data'):
                continue
            for c in range(1, sh.ncols):
                name = str(sh.cell_value(2, c)).replace('Weekly ', '')
                area = area_of(name)
                if not area or area in out[fuel]:
                    continue
                # latest week with a value for this series
                for r in range(sh.nrows - 1, 2, -1):
                    v = sh.cell_value(r, c)
                    if v != '':
                        d = xlrd.xldate_as_datetime(sh.cell_value(r, 0), b.datemode).date()
                        out[fuel][area] = round(float(v), 3)
                        if area == 'US':
                            week = max(week or d, d)
                        break
    return out, week


def electricity():
    import openpyxl
    wb = openpyxl.load_workbook(io.BytesIO(get('https://www.eia.gov/electricity/monthly/xls/table_5_06_a.xlsx')), read_only=True, data_only=True)
    rows = list(wb.worksheets[0].iter_rows(values_only=True))
    month = next((str(x) for r in rows[:6] for x in r if x and str(x).split(' ')[0] in
                  ('January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December')), '')
    out, us = {}, None
    for r in rows:
        name = str(r[0] or '').strip()
        if name in STATES and isinstance(r[1], (int, float)):
            out[STATES[name]] = round(float(r[1]), 2)          # residential, latest month, cents per kWh
        elif name.startswith('U.S. Total') and isinstance(r[1], (int, float)):
            us = round(float(r[1]), 2)
    return out, us, month


DUO = {'NUS': 'US', 'R10': 'P1', 'R1X': 'P1A', 'R1Y': 'P1B', 'R1Z': 'P1C', 'R20': 'P2', 'R30': 'P3', 'R40': 'P4', 'R50': 'P5', 'R5XCA': 'P5X',
       'SCA': 'CA', 'SCO': 'CO', 'SFL': 'FL', 'SMA': 'MA', 'SMN': 'MN', 'SNY': 'NY', 'SOH': 'OH', 'STX': 'TX', 'SWA': 'WA'}


def api(path, params, key):
    q = urllib.parse.urlencode(params + [('sort[0][column]', 'period'), ('sort[0][direction]', 'desc'), ('length', '5000'), ('api_key', key)])
    return json.loads(get(f'https://api.eia.gov/v2/{path}/data/?{q}'))['response']['data']


def gas_api(key):
    start = (datetime.date.today() - datetime.timedelta(days=35)).isoformat()
    rows = api('petroleum/pri/gnd', [('frequency', 'weekly'), ('data[0]', 'value'), ('facets[process][]', 'PTE'), ('start', start)]
               + [('facets[product][]', c) for c in GAS.values()], key)
    fuel, out, week = {c: f for f, c in GAS.items()}, {f: {} for f in GAS}, None
    for r in rows:   # newest first: the first value for each area is the latest
        f, a = fuel.get(r['product']), DUO.get(r['duoarea'])
        if f and a and r['value'] is not None and a not in out[f]:
            out[f][a] = round(float(r['value']), 3)
            if a == 'US':
                week = max(week or '', r['period'])
    return out, datetime.date.fromisoformat(week) if week else None


def elec_api(key):
    start = (datetime.date.today() - datetime.timedelta(days=200)).strftime('%Y-%m')
    rows = api('electricity/retail-sales', [('frequency', 'monthly'), ('data[0]', 'price'), ('facets[sectorid][]', 'RES'), ('start', start)], key)
    out, us, month = {}, None, ''
    for r in rows:
        if r['price'] is None:
            continue
        if r['stateid'] == 'US' and us is None:
            us, month = round(float(r['price']), 2), datetime.date.fromisoformat(r['period'] + '-01').strftime('%B %Y')
        elif r['stateid'] in STATES.values():
            out.setdefault(r['stateid'], round(float(r['price']), 2))
    return out, us, month


def main(dest):
    key = os.environ.get('EIA_API_KEY', '').strip()
    gas, week = gas_api(key) if key else gas_prices()
    elec, elec_us, month = elec_api(key) if key else electricity()
    for fuel in GAS:
        if 'US' not in gas[fuel]:
            sys.exit(f'no U.S. average for {fuel}; EIA may have changed its sheets')
    if len(elec) < 50 or not elec_us:
        sys.exit(f'only {len(elec)} states of electricity prices; EIA may have changed its table')
    # a changed sheet layout could put the wrong number in a cell: refuse anything outside a plausible range
    bad = [f'{f} {a} {v}' for f, m in gas.items() for a, v in m.items() if not 1 <= v <= 12]
    bad += [f'electricity {a} {v}' for a, v in elec.items() if not 5 <= v <= 90]
    if bad:
        sys.exit('implausible prices: ' + ', '.join(bad[:10]))
    if (datetime.date.today() - week).days > 21:
        sys.exit(f'the newest fuel prices are from {week}; EIA may have moved its files')
    data = {'week': week.isoformat(), 'gas': gas, 'elecMonth': month, 'elec': elec, 'elecUS': elec_us, 'fast': FAST,
            'source': 'U.S. Energy Information Administration (weekly retail fuel prices; Electric Power Monthly table 5.6.A)',
            'built': datetime.date.today().isoformat()}
    with open(dest, 'w') as f:
        json.dump(data, f, separators=(',', ':'), sort_keys=True)
    print(f'{dest}: fuel prices for the week of {week}, electricity for {month}; '
          + ', '.join(f'{k} {len(v)} areas' for k, v in gas.items()))


def same(path):
    new = json.load(open(path))
    old = json.loads(subprocess.check_output(['git', 'show', f'HEAD:{path}']))
    new.pop('built', None), old.pop('built', None)
    return new == old


if __name__ == '__main__':
    if len(sys.argv) == 3 and sys.argv[1] == '--same':
        sys.exit(0 if same(sys.argv[2]) else 1)
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(sys.argv[1])
