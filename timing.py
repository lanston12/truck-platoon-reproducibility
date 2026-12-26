"""Offline discrete event model for a scheduled four-hop reverse relay.

Time zero is request release. Times are in ms unless identified otherwise.
The deadline applies to completion plus guard, before dispatch.
"""
from pathlib import Path
import csv
import math
import numpy as np

PROFILES = [
    # name, copies per link, slot ms, attempts, expected late, missing
    ('triple',   3, .20, 4096,   0,  0),
    ('single',   1, .20, 1024,   0,  0),
    ('boundary', 3, .22, 1024, 761,  0),
    ('overload', 3, .25,  256, 256,  0),
    ('loss',     3, .20,   64,   0, 64),
]
LIMIT, CPU, GUARD = 3., .05, .15


def draws(n, j):
    """Park-Miller stream reshaped in column-major order."""
    x = 260519 + 1009*j
    r = np.empty(n*30)
    for k in range(len(r)):
        x = (16807*x) % 2147483647
        r[k] = x / 2147483647
    return r.reshape((n, 30), order='F')


def quantile(values, prob=.99):
    q = np.sort(values[np.isfinite(values)])
    return float(q[math.ceil(len(q)*prob)-1]) if len(q) else np.nan


def simulate(profile, j):
    name, r, slot, n, expected_late, expected_missing = profile
    u, trial = draws(n, j), np.arange(n)
    # Four logical inputs (tail floor, unobserved scenario).
    tail = (trial % 4 >= 2)
    bit = tail.copy()
    cpu = .035 + .014*u[:, 1:7]
    start = np.zeros((n, 6))
    arrivals = np.zeros((n, 4))
    copies = []
    for h in range(4):
        tx = (CPU+r*slot)*h + CPU + slot*np.arange(r)
        assert np.all(start[:, 5-h]+cpu[:, 5-h] <= tx[0])
        rx = tx + slot*(.78 + .12*u[:, 0:1] + .09*u[:, 7+r*h:7+r*(h+1)])
        # Enumerate no inversion and each single inversion on each link.
        flip = (trial // (4**(h+1))) % 4 if j == 1 else np.zeros(n, dtype=int)
        received = bit[:, None] ^ (flip[:, None] == np.arange(1, r+1))
        if name == 'loss' and h == 3:
            rx[:] = np.nan
        bit = received.sum(axis=1) > r/2
        assert np.all(bit == tail)
        arrivals[:, h] = start[:, 4-h] = rx.max(axis=1)
        copies.append((tx, rx))
    end = start+cpu
    ready = end.max(axis=1)+GUARD
    lost, late = ~np.isfinite(ready), ready > LIMIT
    accept = ~(lost | late)
    latch = LIMIT+.003*u[:, 19:20]+.008*u[:, 20:26]
    latch[~accept] = np.nan
    skew = np.max(np.abs(np.diff(latch, axis=1)), axis=1)*1000
    assert (int(late.sum()), int(lost.sum())) == (expected_late, expected_missing)
    return dict(trial=trial, tail=tail, start=start, end=end, copies=copies,
                arrivals=arrivals, ready=ready, latch=latch, skew=skew,
                late=late, lost=lost, accept=accept)


def run(out):
    out = Path(out)
    out.mkdir(exist_ok=True, parents=True)
    all_stats, counts = [], []
    for j, prof in enumerate(PROFILES, 1):
        name, r, slot, n, *_ = prof
        x = simulate(prof, j)
        a = x['arrivals']
        fields = {'arrival_V'+str(4-h): a[:, h] for h in range(4)}
        fields.update(guarded_ready=x['ready'], last_latch=x['latch'].max(axis=1),
                      max_adjacent_skew=x['skew'])
        for key, values in fields.items():
            unit = 'us' if key.endswith('skew') else 'ms'
            all_stats.append([name, key, unit, np.isfinite(values).sum(),
                              quantile(values, .5), quantile(values), quantile(values, 1.)])
        counts.append([name, r, slot, n, round(.4+4*r*slot, 8), x['late'].sum(),
                       x['lost'].sum(), x['accept'].sum()])
        header = ['trial', 'tail_floor', 'scenario'] + list(fields)
        header += ['late', 'loss', 'accepted']
        mat = np.column_stack([x['trial']+1, x['tail'], (x['trial']%2)*2,
                               *fields.values(), x['late'], x['lost'], x['accept']])
        np.savetxt(out/(name+'.csv'), mat, fmt='%.12g', delimiter=',',
                   header=','.join(header), comments='')
        if j == 1:
            base = x
            check = [quantile(z, p) for z in [a[:, 3], x['ready'], x['skew']]
                     for p in [.99, 1.]]
            np.testing.assert_allclose(check, [2.5951027193, 2.59755339533,
                2.78963981251, 2.79431757461, 7.62981996668, 7.89204657073],
                rtol=0, atol=1e-9)
    for fname, rows, hdr in [
        ('statistics', all_stats, 'profile,quantity,unit,n,p50,p99,max'),
        ('counts', counts, 'profile,copies,slot_ms,n,budget_ms,late,loss,accepted')]:
        with (out/(fname+'.csv')).open('w', newline='') as f:
            w = csv.writer(f)
            w.writerow(hdr.split(','))
            w.writerows(rows)
    print('Timing checks passed. Per-profile output in', out)
    return base


if __name__ == '__main__':
    run(Path(__file__).resolve().parent/'timing_output')
