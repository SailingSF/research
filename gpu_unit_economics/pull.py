"""Refresh every external feed the notebook reads. Run: ~/.venvs/research/bin/python pull.py

Each pull merges into its cache (new values win on overlap), so history the source later drops is kept.
Ornn's free endpoint serves only the last ~3 months, so the cache is the record.
"""
import json
import os
import re
from pathlib import Path

import pandas as pd
import requests

D = Path(__file__).parent / 'data'

# SEC wants a contact User-Agent; keep it out of git in .env (SEC_USER_AGENT=...). python-dotenv isn't installed.
ENV = Path(__file__).parent / '.env'
if ENV.exists():
    for line in ENV.read_text().splitlines():
        if '=' in line and not line.lstrip().startswith('#'):
            k, val = line.split('=', 1)
            os.environ.setdefault(k.strip(), val.strip().strip('"').strip("'"))
UA = {'User-Agent': os.environ.get('SEC_USER_AGENT', 'set SEC_USER_AGENT in .env')}


def ornn(name):
    """Ornn Compute Price Index: daily volume-weighted executed neocloud rental prices, $/GPU-hour."""
    path = D / f'gpu_prices/ornn_{name}.json'
    r = requests.get(f'https://data.ornn.com/api/public-index/gpu/{name.replace("_", " ")}/index-history', timeout=60)
    r.raise_for_status()
    new = r.json()
    assert new['success'], new
    old = json.loads(path.read_text())['data'] if path.exists() else []
    new['data'] = sorted({x['timestamp']: x for x in old + new['data']}.values(), key=lambda x: x['timestamp'])
    path.write_text(json.dumps(new))
    return f"{len(new['data'])} days to {new['data'][-1]['timestamp'][:10]}"


def getdeploying():
    """GetDeploying weekly provider-median list prices (on-demand, spot, reserved)."""
    path = D / 'gpu_prices/getdeploying_weekly.csv'
    keys = ['gpu_slug', 'date', 'billing_type', 'reservation_months']
    new = pd.read_csv('https://getdeploying.com/dataset/gpu-prices/weekly.csv')
    old = pd.read_csv(path) if path.exists() else new.iloc[:0]
    out = pd.concat([old, new]).drop_duplicates(keys, keep='last').sort_values(keys)
    out.to_csv(path, index=False)
    return f'{len(out)} rows to {out.date.max()}'


def polymarket():
    """Polymarket "<GPU> average rental price in <month>" ladders: P(monthly average Ornn index > strike).
    One row per open strike per UTC day; a same-day rerun replaces that day's rows. Prices are not clean probabilities
    (long-dated tails look inflated), and markets that have closed drop out of later snapshots.
    """
    path = D / 'gpu_prices/polymarket_rent_ladders.csv'
    now = pd.Timestamp.now(tz='UTC')
    events, page, more = {}, 1, True
    while more:
        r = requests.get('https://gamma-api.polymarket.com/public-search',
                         params={'q': 'average rental price', 'limit_per_type': 50, 'page': page}, timeout=60)
        r.raise_for_status()
        j = r.json()
        events.update({e['slug']: e for e in j.get('events') or []})
        more, page = j['pagination']['hasMore'], page + 1
    rows = []
    for slug, e in events.items():
        title = re.match(r'(\w+) average rental price in (\w+ \d{4})', e['title'])
        if not title or e['closed']:
            continue
        for m in e['markets']:
            if m.get('closed'):
                continue
            strike = re.fullmatch(r'Above \$([\d.]+)', m['groupItemTitle'])
            assert strike and 'Ornn' in m['description'], (slug, m['groupItemTitle'])  # rules changed: look before caching
            rows.append({'snapshot_date': f'{now:%Y-%m-%d}', 'pulled_at': f'{now:%Y-%m-%dT%H:%MZ}', 'gpu': title[1],
                         'month': f'{pd.to_datetime(title[2], format="%B %Y"):%Y-%m}', 'strike_usd_hr': float(strike[1]),
                         'bid': m.get('bestBid'), 'ask': m.get('bestAsk'), 'last': m.get('lastTradePrice'),
                         'volume_usd': float(m.get('volume') or 0), 'liquidity_usd': float(m.get('liquidity') or 0),
                         'slug': slug})
    assert rows, 'no open Polymarket rental-price ladders found'
    new = pd.DataFrame(rows)
    old = pd.read_csv(path) if path.exists() else new.iloc[:0]
    keys = ['snapshot_date', 'gpu', 'month', 'strike_usd_hr']
    out = pd.concat([old, new]).drop_duplicates(keys, keep='last').sort_values(keys)
    out.to_csv(path, index=False)
    return f'{len(new)} strikes in {new.slug.nunique()} markets; {out.snapshot_date.nunique()} snapshot(s) cached'


def sec(ticker, cik):
    """SEC XBRL company facts (full history each pull). Digital Realty files under its operating partnership's CIK since Q2 2026."""
    r = requests.get(f'https://data.sec.gov/api/xbrl/companyfacts/CIK{cik:010d}.json', headers=UA, timeout=60)
    r.raise_for_status()
    (D / f'edgar/companyfacts_{ticker}.json').write_text(r.text)
    return 'ok'


def fred(sid):
    path = D / f'fred/{sid}.csv'
    new = pd.read_csv(f'https://fred.stlouisfed.org/graph/fredgraph.csv?id={sid}', index_col=0, parse_dates=True, na_values='.')[sid].dropna()
    old = pd.read_csv(path, index_col=0, parse_dates=True)[sid] if path.exists() else new.iloc[:0]
    out = pd.concat([old, new]).groupby(level=0).last().sort_index()
    out.rename_axis('date').to_csv(path)
    return f'to {out.index[-1]:%Y-%m-%d}'


def equity(ticker):
    path = D / f'equity/{ticker}.csv'
    r = requests.get(f'https://query1.finance.yahoo.com/v8/finance/chart/{ticker}', params={'range': '5y', 'interval': '1d'},
                     headers={'User-Agent': 'Mozilla/5.0'}, timeout=30)
    r.raise_for_status()
    res = r.json()['chart']['result'][0]
    q = res['indicators']
    new = pd.DataFrame({'close': q['quote'][0]['close'], 'adjclose': q['adjclose'][0]['adjclose']},
                       index=pd.to_datetime(res['timestamp'], unit='s').normalize()).dropna()
    old = pd.read_csv(path, index_col=0, parse_dates=True) if path.exists() else new.iloc[:0]
    out = pd.concat([old, new]).groupby(level=0).last().sort_index()
    out.rename_axis('date').to_csv(path)
    return f'to {out.index[-1]:%Y-%m-%d}'


if __name__ == '__main__':
    for sub in ['gpu_prices', 'edgar', 'fred', 'equity']:
        (D / sub).mkdir(parents=True, exist_ok=True)
    jobs = {**{f'Ornn {g}': (ornn, g) for g in ['A100_SXM4', 'H100_SXM', 'H200', 'B200', 'B300']},
            'GetDeploying': (getdeploying,), 'Polymarket': (polymarket,),
            **{f'SEC {t}': (sec, t, c) for t, c in {'CRWV': 1769628, 'EQIX': 1101239, 'DLR': 1494877}.items()},
            'FRED SOFR': (fred, 'SOFR'), 'Yahoo CRWV': (equity, 'CRWV')}
    for name, (fn, *args) in jobs.items():
        print(f'{name}: {fn(*args)}')
