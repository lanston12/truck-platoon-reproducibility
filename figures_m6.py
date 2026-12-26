"""Plot numerical counterparts of Figs. 3 and 5. Fig. 2 is built by the core."""
import csv
import json
import math
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Patch
from timing import quantile
BLUE, RED, INK, LIGHT = '#2054aa', '#a63455', '#17273d', '#eaf1fc'
plt.rcParams.update({'font.size': 7, 'axes.titlesize': 8, 'axes.titleweight': 'bold',
    'axes.labelcolor': INK, 'text.color': INK, 'axes.edgecolor': '#74879d',
    'axes.spines.top': False, 'axes.spines.right': False, 'axes.linewidth': .5,
    'xtick.major.width': .5, 'ytick.major.width': .5, 'pdf.fonttype': 42})


def rows(file):
    with file.open(encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))


def timing_plot(x, out):
    i = np.argsort(x['arrivals'][:, 3])[math.ceil(.99*len(x['ready']))-1]
    fig = plt.figure(figsize=(4.0, 2.95))
    a = fig.add_axes([.09, .615, .87, .30])
    for k in range(1, 6):
        a.barh(k, x['end'][i,k]-x['start'][i,k], left=x['start'][i,k], color=INK, height=.54)
    for h, (tx, rx) in enumerate(x['copies']):
        a.barh(5-h, rx[i]-tx, left=tx, color=BLUE, height=.43)
        a.plot([rx[i,-1]]*2, [5-h, 4-h], color=BLUE, linewidth=.6)
    a.barh(1, x['ready'][i]-x['end'][i,1], left=x['end'][i,1], color='#98a6b6', height=.48)
    a.axvline(3, color=RED, ls='--', lw=.85)
    a.set(xlim=(0,3.05), yticks=range(1,6), yticklabels=['V'+str(k) for k in range(1,6)],
          xlabel='Time from release (ms)')
    a.set_title('(a) Simulated relay', loc='left')
    a.legend(handles=[Patch(color=c, label=l) for c,l in [(INK,'Task'),(BLUE,'Copy'),('#98a6b6','Guard')]],
             frameon=False, ncol=3, fontsize=6.7, handlelength=.9, handletextpad=.45,
             columnspacing=.9, loc='lower right', bbox_to_anchor=(1,.975), borderaxespad=0)
    for number,(v, label, limits) in enumerate([(x['ready'], '(b) Ready time (ms)', (2.74,2.80)),
                (x['skew'], '(c) Adjacent skew (µs)', (0,8))]):
        ax = fig.add_axes([.09+number*.49,.145,.38,.25])
        ax.step(np.sort(v), 100*np.arange(1,len(v)+1)/len(v), where='post', lw=1.1, color=BLUE)
        q = quantile(v)
        ax.plot(q, 99, 'o', color=RED, ms=3)
        ax.set(ylim=(0,105), yticks=[0,50,100], xlim=limits, xticks=np.linspace(*limits,3))
        ax.grid(axis='y', color='#cfd8e2', lw=.4)
        ax.set_title(label, loc='left', pad=3)
        ax.text(0,-.46,'P99 %.3f    Max %.3f'%(q, v.max()), transform=ax.transAxes, fontsize=6.6)
    fig.savefig(out/'figures'/'timing.pdf' if (out/'figures').exists() else out/'timing.pdf')
    plt.close(fig)


def offline_plots(root, out):
    d = root/'inputs'
    res = out/'fusion'/'results'
    witness = rows(res/'figure1.csv')
    assert [(int(a['nominal']),int(a['joint']),int(a['forced'])) for a in witness] == [(18,4,0),(1,0,1)]
    diag = json.loads((res/'coding.json').read_text())
    assert diag['depth'] == {'0':708,'1':4,'2':2,'3':2,'4':4}
    assert diag['projection_conflicts'] == 41472
    c = diag['counts']
    assert c['lost']+c['recoverable'] == c['old_invalid']
    assert c['nominal']-c['original_joint'] == 18964
    assert c['robust_joint']+c['lost'] == c['original_joint']
    band = np.loadtxt(d/'offset.csv', delimiter=',', skiprows=1)
    with (out/'offset_brackets.csv').open('w', newline='') as f:
        w = csv.writer(f)
        w.writerow(['clocks','grid_ms','largest_pass_ms','smallest_fail_ms'])
        for k, clocks, ref in [(0,'NN',(2.5,2.75)),(3,'QQ',(4.875,5.125))]:
            b = []
            for g in [1,.5,.25,.125]:
                v = band[(band[:,0]==k) & (band[:,1]==g)]
                b.append((v[v[:,3]<=20,2].max(), v[v[:,3]>20,2].min()))
                w.writerow([clocks,g,*b[-1]])
            # Last offset passing on all four grids, first failing on all four.
            lo, hi = np.min(b,axis=0)[0], np.max(b,axis=0)[1]
            assert (lo,hi) == ref
            for off, sign in [(lo,False), (hi,True)]:
                mask = (band[:,0]==k) & (band[:,2]==off)
                assert mask.sum()==4 and np.all((band[mask,3]>20)==sign)
            w.writerow([clocks,'all',lo,hi])
    fig,(a,b,cax) = plt.subplots(1,3,figsize=(7.13,1.88))
    fig.subplots_adjust(left=.043, right=.986, bottom=.24, top=.85, wspace=.35)
    peaks = rows(d/'closure_peaks.csv')
    a.axhline(20, ls='--', color=INK, lw=.7)
    a.axvspan(float(peaks[0]['first_exit_s']), float(peaks[0]['end_s']), color=LIGHT)
    for k, (tag, word, color, kind) in enumerate([('frozen','111210',RED,'-'),('relay','101210',BLUE,'--')]):
        # Thinned plotting vertices for the simulated fleet maximum.
        # Use the unthinned peak summary for its value and time.
        time, value = np.loadtxt(d/('closure_'+tag+'.csv'), delimiter=',', skiprows=1).T
        top, at = float(peaks[k]['peak_m']), float(peaks[k]['peak_time_s'])
        assert abs(value.max()-top) < .0001
        a.plot(time, value, kind, label=tag.capitalize()+' '+word, color=color, lw=1.25)
        a.plot(at, top, 'o', color=color, ms=3)
        a.annotate('%.3f'%top, (at,top), xytext=(0,4 if k==0 else -9),
                   textcoords='offset points', color=color, ha='center', weight='bold')
    a.legend(loc='upper left', bbox_to_anchor=(0,.78), borderaxespad=0, frameon=False, fontsize=6.6)
    a.set(xlim=(0,8.26), ylim=(0,24.5), xlabel='Model time (s)')
    a.set_title('(a) Order 24, fleet closure (m)', loc='left')
    f = [r for r in rows(res/'software_flip.csv') if r['order']=='26' and int(r['flip_at'])]
    f.sort(key=lambda r:int(r['flip_at']))
    pct = [100*(int(r['undefined'])+int(r['invalid_when_defined']))/int(r['admitted']) for r in f]
    assert np.allclose(np.round(pct,1),[35.6,56.8,34.7,34.7])
    b.barh(range(4), pct, color=[BLUE,RED,BLUE,BLUE], height=.53)
    for y,p in enumerate(pct):
        b.text(p+1.2,y,'%.1f'%p, va='center')
    b.set(xlim=(0,70), xlabel='Failed requests (%)', yticks=range(4),
          yticklabels=[str(i+1)+' to '+str(i) for i in range(1,5)])
    b.set_title('(b) Order 26, bit inversion', loc='left')
    for name, key, style, col, label in [('budgets','budget','-',BLUE,'Optimal'),
                                        ('radii','bits','o',RED,'Equal reach')]:
        data = rows(res/(name+'.csv'))
        t = [int(r[key]) for r in data]
        y = [int(r['withheld'])/1000 for r in data]
        assert y[t.index(12)] == (10.496 if name=='budgets' else 12.032)
        cax.plot(t, y, style, color=col, label=label, ms=3, lw=1.25)
    cax.set(xlim=(-.5,30.5), xticks=range(0,31,6), xlabel='Total reverse bits')
    cax.legend(loc='upper right', frameon=False, fontsize=6.7)
    cax.set_title('(c) Withheld requests (10³)', loc='left')
    fig.savefig(out/'figures'/'decisions.pdf')
    plt.close(fig)
