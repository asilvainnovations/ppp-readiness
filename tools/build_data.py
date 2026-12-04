"""Rebuild assets/survey.json from the workbook (Deliverable B V3, Raw Data sheet).
Run: python tools/build_data.py   (needs openpyxl)

Remediation (PPP-Research-01, Part A) applied here:
  A1 percentages use the valid-response denominator; A2 headline figures use the
  current-BARMM subset (Sulu is a comparative survey area, Region IX since EO 91, s. 2025);
  A5 areas with valid n < 10 are flagged "indicative"; A6 readiness means are reported with
  a banding rule and the share rating Ready or better; A7 the LGU-vs-self difference is a
  paired comparison with a seeded bootstrap interval; A9 heard x participated cross-tabulation."""
import collections
import json
import math
import os
import random
from decimal import ROUND_HALF_UP, Decimal

import openpyxl

HERE = os.path.dirname(os.path.abspath(__file__))
wb = openpyxl.load_workbook(os.path.join(HERE, 'source-workbook.xlsx'), data_only=True)
rows = list(wb['Raw Data'].iter_rows(min_row=3, max_row=110, values_only=True))
AREAS = [('Basilan', 'Basilan'), ('Sulu', 'Sulu'), ('Tawi', 'Tawi-Tawi'), ('Lanao', 'Lanao del Sur'), ('Maguindanao', 'Maguindanao (combined)')]
S = lambda v: str(v).strip() if v is not None else ''
recs, area = [], None
for r in rows:
    if isinstance(r[0], str) and r[0].strip():
        for k, n in AREAS:
            if r[0].strip().startswith(k): area = n
    elif isinstance(r[0], int):
        yn = lambda v: {'1': 'Yes', '2': 'No'}.get(S(v))
        lvl = lambda v: int(S(v)) if S(v) in ('1', '2', '3', '4') else None
        recs.append(dict(id=r[0], area=area, heard=yn(r[1]), aware={'L': 'Low', 'M': 'Medium', 'H': 'High'}.get(S(r[21]).upper()),
                         part=yn(r[22]), self=lvl(r[42]), lgu=lvl(r[43])))
assert len(recs) == 98
RL = {1: 'Not ready', 2: 'A little ready', 3: 'Ready', 4: 'Very much ready'}
def pct(k, n):
    """Percentage to one decimal, rounding halves up (11.25 -> 11.3) to match the study text."""
    return float(Decimal(str(100 * k / n)).quantize(Decimal('0.1'), ROUND_HALF_UP)) if n else None


BANDS = [(1.75, 'Not ready'), (2.50, 'A little ready'), (3.25, 'Ready'), (4.00, 'Very much ready')]


def band(m):
    return None if m is None else next(lbl for top, lbl in BANDS if m <= top + 1e-9)


def wilson(k, n, z=1.96):
    if not n:
        return None
    p = k / n; d = 1 + z * z / n; c = p + z * z / (2 * n); h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return [round(100 * (c - h) / d, 1), round(100 * (c + h) / d, 1)]


def dist(rs, key, cats):
    vals = [x[key] for x in rs if x[key] is not None]
    c = collections.Counter(vals); n = len(vals)
    out = dict(n=n, missing=len(rs) - n, counts=[dict(cat=RL.get(k, k), count=c.get(k, 0), pct=pct(c.get(k, 0), n)) for k in cats])
    if cats == [1, 2, 3, 4]:
        mean = round(sum(vals) / n, 2) if n else None
        ready = sum(1 for v in vals if v >= 3)
        out.update(mean=mean, band=band(mean), ready_plus=dict(count=ready, pct=pct(ready, n), ci95=wilson(ready, n)))
    elif cats[0] == 'Yes':
        out['ci95'] = wilson(c.get('Yes', 0), n)
    return out


def paired(rs, seed=11966, reps=10000):
    """LGU minus self rating for respondents who answered both (A7)."""
    d = [x['lgu'] - x['self'] for x in rs if x['self'] and x['lgu']]
    if not d:
        return None
    rnd = random.Random(seed)
    boots = sorted(sum(rnd.choices(d, k=len(d))) / len(d) for _ in range(reps))
    return dict(n=len(d), mean_diff=round(sum(d) / len(d), 2), ci95=[round(boots[int(.025 * reps)], 2), round(boots[int(.975 * reps)], 2)],
                higher=sum(1 for v in d if v > 0), same=sum(1 for v in d if v == 0), lower=sum(1 for v in d if v < 0))


def crosstab(rs):
    cells = collections.defaultdict(list)
    for x in rs:
        if x['heard'] and x['part']:
            cells[(x['heard'], x['part'])].append(x['self'])
    n = sum(len(v) for v in cells.values())
    out = []
    for h, p in (('Yes', 'Yes'), ('Yes', 'No'), ('No', 'Yes'), ('No', 'No')):
        v = cells.get((h, p), []); sv = [s for s in v if s]
        out.append(dict(heard=h, participated=p, count=len(v), pct=pct(len(v), n),
                        self_mean=round(sum(sv) / len(sv), 2) if sv else None, self_n=len(sv)))
    return dict(n=n, cells=out)


def block(rs):
    b = dict(records=len(rs), heard=dist(rs, 'heard', ['Yes', 'No']), aware=dist(rs, 'aware', ['Low', 'Medium', 'High']),
             part=dist(rs, 'part', ['Yes', 'No']), self=dist(rs, 'self', [1, 2, 3, 4]), lgu=dist(rs, 'lgu', [1, 2, 3, 4]),
             paired=paired(rs), crosstab=crosstab(rs))
    b['indicative'] = len(rs) < 10
    return b


out = dict(generated='2026-12-05', source='Deliverable B V3 workbook, Raw Data sheet (98 records), recalculated',
           rules=dict(denominator='valid responses; blanks stay missing', headline_scope='current-BARMM subset (91 records, excludes Sulu)',
                      small_n=10, bands=[dict(upto=t, label=l) for t, l in BANDS], bootstrap=dict(seed=11966, reps=10000)),
           all=block(recs), current=block([x for x in recs if x['area'] != 'Sulu']),
           areas={n: block([x for x in recs if x['area'] == n]) for n in sorted(n for _, n in AREAS)})
a = out['all']  # reconcile with the workbook's Executive Dashboard and Deliverable A
assert (a['heard']['counts'][0]['count'], a['heard']['n']) == (56, 94)
assert (a['aware']['counts'][0]['count'], a['aware']['n']) == (46, 85)
assert (a['part']['counts'][0]['count'], a['part']['n']) == (24, 81)
assert [c['count'] for c in a['self']['counts']] == [20, 39, 22, 9]
assert [c['count'] for c in a['lgu']['counts']] == [13, 35, 22, 12]
assert [out['areas'][n]['records'] for _, n in AREAS] == [9, 7, 4, 21, 57]
c = out['current']  # reconcile with PPP-Research-01 (Remediated), Errata and Section 6.6
assert (c['heard']['counts'][0]['count'], c['heard']['n']) == (56, 90)
assert (c['self']['mean'], c['self']['n'], c['lgu']['mean'], c['lgu']['n']) == (2.18, 84, 2.39, 76)
assert (c['paired']['n'], c['paired']['higher'], c['paired']['same'], c['paired']['lower']) == (76, 18, 51, 7)
json.dump(out, open(os.path.join(HERE, '..', 'assets', 'survey.json'), 'w'), ensure_ascii=False, indent=1)
print('reconciled OK; current-BARMM heard:', c['heard']['counts'][0], 'paired:', c['paired'])
