"""Reproduce the boundary-cost report's tables from the files in ./sources.

   Run from this folder: python compute.py. Needs pandas, openpyxl and xlrd.
   Prints, by year, the shares of US GDP and of pay that the report's tables give."""

import csv
from collections import defaultdict

import pandas as pd

SRC = 'sources'
TRADE = ('Wholesale trade', 'Retail trade')
FIRE = 'Finance, insurance, real estate, rental, and leasing'
# NIPA series: GDP, owner-occupied nonfarm housing gross value added (Table 7.4.5 line 9), and the narrow
# governance functions of Table 3.16 (executive and legislative, tax collection and financial management, police,
# law courts, prisons, general economic and labor affairs).
GDP, OWNER_OCCUPIED = 'A191RC', 'B1300C'
GOVERNANCE = ('G16003', 'G16004', 'G16009', 'G16011', 'G16012', 'G16014')
# Freight: the transport industries that move or hold goods (BEA value added, TVA105-A). Air and transit are left out
# as mainly passenger travel; other transportation and support activities, mainly couriers and freight support, are
# kept.
FREIGHT = ('Rail transportation', 'Water transportation', 'Truck transportation', 'Pipeline transportation',
           'Other transportation and support activities', 'Warehousing and storage')
# Occupational groups by the first two digits of their SOC code, in the order the figure draws them.
GROUPS = {'sales': ('41',), 'services': ('13', '15', '23', '43'), 'management': ('11',)}
# OEWS sectors counted in the first band, so left out of the organisation's pay; with freight, transport (48-49,
# passenger travel included, which the sector level does not separate).
FIRST_BAND_SECTORS = {'42', '44-45', '52', '53'}
TRANSPORT_SECTOR = '48-49'
SECTOR_FILES = {
    2004: 'natsector-2004.xls', 2009: 'natsector-2009.xls', 2014: 'natsector-2014.xlsx',
    2019: 'natsector-2019.xlsx', 2025: 'natsector-2025.xlsx',
}


def nipa():
    """Annual NIPA values for the series used, by series and year."""
    wanted = {GDP, OWNER_OCCUPIED, *GOVERNANCE}
    out = defaultdict(dict)
    with open(f'{SRC}/bea-nipa-annual.txt') as f:
        for code, year, value in csv.reader(f):
            if code in wanted:
                out[code][int(year)] = float(value.replace(',', ''))
    return out


def industry_shares():
    """Trade and FIRE value added as a percentage of GDP, by year, 1947 to 2025."""
    out = {}
    hist = pd.read_excel(f'{SRC}/bea-gdp-by-industry-1947-1997.xls', '1947-87_02NAICS_VA', header=None)
    years = hist.iloc[0, 2:].astype(int).tolist()
    rows = {str(r[1]).strip(): r[2:].tolist() for _, r in hist.iterrows() if r[0] == 'VA'}
    for i, y in enumerate(years):
        gdp = float(rows['Gross domestic product'][i])
        out[y] = (sum(float(rows[t][i]) for t in TRADE) / gdp * 100, float(rows[FIRE][i]) / gdp * 100)
    cur = pd.read_excel(f'{SRC}/bea-gdp-by-industry-1997-2025.xlsx', 'TVA110-A', header=None)
    years = [int(a) for a in cur.iloc[7, 3:]]
    rows = {str(r[1]).strip(): r[3:].tolist() for _, r in cur.iloc[8:].iterrows()}
    for j, y in enumerate(years):
        if y > 1987:
            out[y] = (sum(rows[t][j] for t in TRADE), rows[FIRE][j])
    return out


def freight_share(year=2025):
    """Freight's value added as a percentage of GDP (TVA105-A, millions of dollars)."""
    cur = pd.read_excel(f'{SRC}/bea-gdp-by-industry-1997-2025.xlsx', 'TVA105-A', header=None)
    j = [int(a) for a in cur.iloc[7, 3:]].index(year)
    rows = {str(r[1]).strip(): r[3 + j] for _, r in cur.iloc[8:].iterrows()}
    return sum(rows[t] for t in FREIGHT) / rows['Gross domestic product'] * 100


def pay_shares(year):
    """Shares of pay (employment times mean annual wage, by sector and major group) for sales, services and
       management, over all sectors and over the sectors outside the first band. A few small cells are suppressed
       in the source and count as nothing."""
    df = pd.read_excel(f'{SRC}/oews/sector/{SECTOR_FILES[year]}')
    df.columns = [c.upper() for c in df.columns]
    group = next(c for c in df.columns if 'GROUP' in c and not c.startswith('I_'))
    df = df[df[group].astype(str).str.lower() == 'major'].copy()
    df['NAICS'] = df['NAICS'].astype(str).str.replace(r'0000$', '', regex=True)
    df['pay'] = pd.to_numeric(df['TOT_EMP'], errors='coerce') * pd.to_numeric(df['A_MEAN'], errors='coerce')
    df['soc'] = df['OCC_CODE'].str[:2]

    def shares(d):
        total = d['pay'].sum()
        return tuple(d[d['soc'].isin(codes)]['pay'].sum() / total * 100 for codes in GROUPS.values())

    return (shares(df), shares(df[~df['NAICS'].isin(FIRST_BAND_SECTORS)]),
            shares(df[~df['NAICS'].isin(FIRST_BAND_SECTORS | {TRANSPORT_SECTOR})]))


def main():
    n, ind = nipa(), industry_shares()
    print('Industry band, % of GDP: year, trade, FIRE, owner-occupied housing, FIRE less housing, total, total less housing')
    for y in sorted(ind):
        if y % 5 == 2 or y in (1947, 2025):
            trade, fire = ind[y]
            ooh = n[OWNER_OCCUPIED][y] / n[GDP][y] * 100
            print(y, *(round(x, 1) for x in (trade, fire, ooh, fire - ooh, trade + fire, trade + fire - ooh)))

    print('\nGovernance (narrow), % of GDP')
    for y in (1959, 1967, 1977, 1987, 1997, 2007, 2017, 2025):
        print(y, round(sum(n[s][y] for s in GOVERNANCE) / n[GDP][y] * 100, 1))

    pay = {y: pay_shares(y) for y in SECTOR_FILES}
    print('\nShares of pay, %: year, sales, services, management, the work itself (all sectors | outside the first band)')
    for y, (everywhere, outside, _) in pay.items():
        print(y, *(round(x, 1) for x in (*everywhere, 100 - sum(everywhere))), '|',
              *(round(x, 1) for x in (*outside, 100 - sum(outside))))

    print('\nBetween client and production, % of cost: year, first band, Figure 1, with governance; '
          'then the 2025 bands')
    for y, (_, outside, beyond) in pay.items():
        trade, fire = ind[y]
        first = trade + fire - n[OWNER_OCCUPIED][y] / n[GDP][y] * 100
        gov = sum(n[s][y] for s in GOVERNANCE) / n[GDP][y] * 100
        boundary = sum(outside) / 100
        figure1 = first + (100 - first) * boundary
        with_gov = first + gov + (100 - first - gov) * boundary
        print(y, round(first, 1), round(figure1, 1), round(with_gov, 1))
        if y == 2025:
            print('  Figure 1 bands:', *(f'{k} {round((100 - first) * s / 100, 1)}' for k, s in zip(GROUPS, outside)),
                  f'work {round((100 - first) * (1 - boundary), 1)}')
            print('  with governance:', *(f'{k} {round((100 - first - gov) * s / 100, 1)}' for k, s in zip(GROUPS, outside)),
                  f'work {round((100 - first - gov) * (1 - boundary), 1)}')
            freight = freight_share(y)
            rest, b2 = 100 - first - gov - freight, sum(beyond) / 100
            print(f'  with governance and freight ({round(freight, 1)}), pay outside the first band and transport:',
                  *(f'{k} {round(s, 1)}%' for k, s in zip(GROUPS, beyond)))
            print('  bands:', f'first {round(first, 1)}, governance {round(gov, 1)}, freight {round(freight, 1)},',
                  *(f'{k} {round(rest * s / 100, 1)},' for k, s in zip(GROUPS, beyond)),
                  f'work {round(rest * (1 - b2), 1)}; before the work {round(100 - rest * (1 - b2), 1)}')


if __name__ == '__main__':
    main()
