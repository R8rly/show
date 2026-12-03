#!/usr/bin/env python3
"""Calibration stats: SHOW v2.1 parent-ceiling bands vs Australian classification.

Usage:
  python3 compute.py            # print stats from titles.csv (read-only)
  python3 compute.py --fill     # (re)derive show_band, au_band, agree, driver_axis in titles.csv, then print stats
  python3 compute.py --json     # also print stats as JSON

Ceilings are the SHOW for Platforms 1.5 suggested starting ceilings (Nov 2026):
  Under 10  S0 H1 O1 W2 | 10-12 S0 H2 O1 W2 | 13-15 S1 H3 O2 W4 | 16-17 S1 H4 O2 W4 | above all = adult
A title is "allowed in" the youngest band whose ceiling it does not exceed on ANY axis (1.5: above the
ceiling on any axis is not served). AU implied band: G->Under 10, PG->10-12, M->13-15, MA15+->16-17, R18+/X18+->adult.
"""
import csv, json, os, sys
from collections import Counter, defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
CSV = os.path.join(HERE, 'titles.csv')
BANDS = ['Under 10', '10-12', '13-15', '16-17', 'adult']
CEIL = {  # S, H, O, W
    'Under 10': (0, 1, 1, 2),
    '10-12': (0, 2, 1, 2),
    '13-15': (1, 3, 2, 4),
    '16-17': (1, 4, 2, 4),
}
AXES = 'SHOW'
AU2BAND = {'G': 'Under 10', 'PG': '10-12', 'M': '13-15', 'MA15+': '16-17', 'R18+': 'adult', 'X18+': 'adult'}


def show_band(v):
    for b in BANDS[:-1]:
        if all(x <= c for x, c in zip(v, CEIL[b])):
            return b
    return 'adult'


def driver(v, sb, ab, au_rating):
    if sb == ab:
        return ''
    if BANDS.index(sb) > BANDS.index(ab):
        # SHOW stricter: which axes exceed the AU-implied band's ceiling
        over = [f'{a}{x}>{a}{c}' for a, x, c in zip(AXES, v, CEIL[ab]) if x > c]
        return f'blocked for {ab}: ' + ', '.join(over)
    # SHOW more permissive: nothing on the axes reaches the AU band
    return f'allowed in {sb} though AU says {au_rating}: no axis exceeds the {sb} ceiling (AU element not on SHOW axes)'


def load():
    with open(CSV, newline='') as fh:
        rows = list(csv.DictReader(fh))
    for r in rows:
        r['_v'] = tuple(int(r[f'show_{a.lower()}']) for a in AXES)
    return rows


def fill(rows):
    for r in rows:
        sb, ab = show_band(r['_v']), AU2BAND[r['au_rating']]
        r['show_band'], r['au_band'] = sb, ab
        r['agree'] = 'yes' if sb == ab else 'no'
        r['driver_axis'] = driver(r['_v'], sb, ab, r['au_rating'])
    fields = [k for k in rows[0].keys() if not k.startswith('_')]
    with open(CSV, 'w', newline='') as fh:
        w = csv.DictWriter(fh, fieldnames=fields)
        w.writeheader()
        w.writerows({k: r[k] for k in fields} for r in rows)


def stats(rows):
    out = {}
    for r in rows:  # consistency check: stored columns must match recomputation
        sb, ab = show_band(r['_v']), AU2BAND[r['au_rating']]
        assert r['show_band'] == sb and r['au_band'] == ab, (r['title'], r['show_band'], sb)
    n = len(rows)
    agree = sum(r['agree'] == 'yes' for r in rows)
    out['n'] = n
    out['overall'] = (agree, round(100 * agree / n, 1))
    out['by_media'] = {m: (sum(r['agree'] == 'yes' for r in g), len(g)) for m, g in group(rows, 'media').items()}
    out['by_au_rating'] = {a: (sum(r['agree'] == 'yes' for r in g), len(g)) for a, g in group(rows, 'au_rating').items()}
    out['by_media_rating'] = {f'{m}/{a}': (sum(r['agree'] == 'yes' for r in g), len(g))
                              for (m, a), g in group(rows, ('media', 'au_rating')).items()}
    conf = Counter((r['au_band'], r['show_band']) for r in rows)
    out['confusion'] = {ab: {sb: conf[(ab, sb)] for sb in BANDS} for ab in BANDS}
    dirn = Counter('agree' if r['agree'] == 'yes' else ('show_stricter' if BANDS.index(r['show_band']) > BANDS.index(r['au_band']) else 'show_more_permissive') for r in rows)
    out['direction'] = dict(dirn)
    # which axis is binding in stricter disagreements (count each exceeding axis)
    ax = Counter()
    ax_only = Counter()
    for r in rows:
        if r['agree'] == 'no' and BANDS.index(r['show_band']) > BANDS.index(r['au_band']):
            over = [a for a, x, c in zip(AXES, r['_v'], CEIL[r['au_band']]) if x > c]
            ax.update(over)
            if len(over) == 1:
                ax_only[over[0]] += 1
    out['stricter_axis_counts'] = dict(ax)
    out['stricter_single_axis'] = dict(ax_only)
    # counterfactual: agreement if a single ceiling value were changed (all else equal)
    out['what_if'] = what_if(rows)
    out['by_confidence'] = {c: (sum(r['agree'] == 'yes' for r in g), len(g)) for c, g in group(rows, 'confidence').items()}
    out['high_conf_only'] = out['by_confidence'].get('high')
    return out


def what_if(rows):
    """Agreement under alternative ceiling tables (SHOW levels unchanged)."""
    global CEIL
    base = dict(CEIL)
    scen = {
        'current (1.5)': base,
        'O ceiling 13-15 & 16-17 -> O3': {**base, '13-15': (1, 3, 3, 4), '16-17': (1, 4, 3, 4)},
        'O: 10-12 -> O2, 13-15 -> O3, 16-17 -> O4': {**base, '10-12': (0, 2, 2, 2), '13-15': (1, 3, 3, 4), '16-17': (1, 4, 4, 4)},
        'H: U10 -> H2, 13-15 -> H5, 16-17 -> H5': {**base, 'Under 10': (0, 2, 1, 2), '13-15': (1, 5, 2, 4), '16-17': (1, 5, 2, 4)},
        'S: 16-17 -> S3': {**base, '16-17': (3, 4, 2, 4)},
        'W: 16-17 -> W6': {**base, '16-17': (1, 4, 2, 6)},
        'O + H only (S and W unchanged)': {'Under 10': (0, 2, 1, 2), '10-12': (0, 2, 2, 2), '13-15': (1, 5, 3, 4), '16-17': (1, 5, 4, 4)},
        'combined proposal': {'Under 10': (0, 2, 1, 2), '10-12': (0, 2, 2, 2), '13-15': (1, 5, 3, 4), '16-17': (3, 5, 4, 6)},
    }
    res = {}
    for name, table in scen.items():
        CEIL = table
        ok = sum(show_band(r['_v']) == AU2BAND[r['au_rating']] for r in rows)
        stricter = sum(BANDS.index(show_band(r['_v'])) > BANDS.index(AU2BAND[r['au_rating']]) for r in rows)
        looser = sum(BANDS.index(show_band(r['_v'])) < BANDS.index(AU2BAND[r['au_rating']]) for r in rows)
        per_media = {m: '{}/{}'.format(sum(show_band(r['_v']) == AU2BAND[r['au_rating']] for r in g), len(g))
                     for m, g in group(rows, 'media').items()}
        res[name] = {'agree': ok, 'pct': round(100 * ok / len(rows), 1), 'show_stricter': stricter, 'show_looser': looser,
                     'per_media': per_media, 'table': {b: 'S{}·H{}·O{}·W{}'.format(*v) for b, v in table.items()}}
    CEIL = base
    return res


def group(rows, key):
    g = defaultdict(list)
    for r in rows:
        g[tuple(r[k] for k in key) if isinstance(key, tuple) else r[key]].append(r)
    return g


def report(s):
    p = print
    p(f"Titles: {s['n']}   Overall agreement: {s['overall'][0]}/{s['n']} = {s['overall'][1]}%")
    p('By media:', {k: f'{a}/{n}' for k, (a, n) in s['by_media'].items()})
    p('By AU rating:', {k: f'{a}/{n}' for k, (a, n) in s['by_au_rating'].items()})
    p('By media/rating:', {k: f'{a}/{n}' for k, (a, n) in sorted(s['by_media_rating'].items())})
    p('Direction:', s['direction'])
    p('Axes exceeding AU-implied ceiling (stricter cases):', s['stricter_axis_counts'], ' single-axis:', s['stricter_single_axis'])
    p('By confidence:', {k: f'{a}/{n}' for k, (a, n) in s['by_confidence'].items()})
    p('\nConfusion (rows = AU-implied band, cols = SHOW band)')
    p('AU \\ SHOW'.ljust(10) + ''.join(b.rjust(10) for b in BANDS))
    for ab in BANDS:
        p(ab.ljust(10) + ''.join(str(s['confusion'][ab][sb]).rjust(10) for sb in BANDS))
    p('\nWhat-if ceilings (SHOW levels unchanged):')
    for k, v in s['what_if'].items():
        p(f"  {k:45s} agree {v['agree']:2d} ({v['pct']}%)  stricter {v['show_stricter']:2d}  looser {v['show_looser']:2d}  {v['per_media']}")
        p(f"  {'':45s} {v['table']}")


if __name__ == '__main__':
    rows = load()
    if '--fill' in sys.argv:
        fill(rows)
        rows = load()
    s = stats(rows)
    report(s)
    if '--json' in sys.argv:
        print(json.dumps(s, indent=1, ensure_ascii=False))
