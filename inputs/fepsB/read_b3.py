"""read_b3.py - FePS3-B P3 ozeti: (1) p3/ U 4.85 A/B: yakinsama, E, aile agirliklari, hp.x U, E_B - E_A; (2) Wannier yayilimlari
(son durum, Omega toplam, en buyuk WF yayilimi) ve TB2J exchange.out ilk satirlari. Kullanim: python3 read_b3.py [D PF]. ASCII-only."""
import os, re, sys, glob
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from read_conv import read_out
import gen_sc as S
RYMEV = 13605.693122994
def summ(p):
    if not os.path.exists(p + '.out'): print(p, 'cikti yok'); return None
    t = open(p + '.out').read(); r = read_out(p + '.out'); ok = 'convergence has been achieved' in t; bl = S.nsblocks(p + '.out', 4)[1]
    fa = ' | '.join('%+.2f %.2f %.2f' % ((b[0],) + (lambda w: (w[2] + w[4], w[1] + w[3]))(np.array(S.minority(b)) ** 2)) for b in bl) if bl else '-'
    print('%-18s yakinsama %s E %s  Fe moment/A/B: %s' % (p, 'EVET' if ok else 'HAYIR', '%.6f' % r['E'] if r['E'] else '-', fa)); return r['E'] if ok else None
E = {}
for m in (2, 3):
    pf = 'p3/zzU4.85m%d' % m; summ(pf); E[m] = summ(pf + '_fx')
    for f in glob.glob('p3/zzU4.85m%d*Hubbard_parameters.dat' % m):
        print('   U:', ' '.join(l.split()[-1] for l in open(f) if re.search(r'\d+\s+\d+\s+Fe\d', l)))
if E.get(2) and E.get(3): print('U 4.85: E_B - E_A = %+.2f meV/Fe' % ((E[3] - E[2]) / 4 * RYMEV))
d, pf = (sys.argv[1], sys.argv[2]) if len(sys.argv) > 2 else ('p0', 'zzU2.25m2')
for s in ('up', 'dn'):
    f = '%s/w_%s_%s.wout' % (d, pf, s)
    if not os.path.exists(f): print(f, 'yok'); continue
    t = open(f).read(); fs = t[t.rfind('Final State'):]; sp = [float(x) for x in re.findall(r'WF centre and spread\s+\d+\s+\([^)]*\)\s+([\d.]+)', fs)]
    om = re.findall(r'Omega Total\s*=\s*([\d.]+)', fs); dis = re.findall(r'<<<\s*Delta\s*<\s*[\d.E+-]+\s*over\s*\d+\s*iterations\s*>>>', t)
    print('%s: WF %d, Omega toplam %s A^2, en buyuk yayilim %s A^2, dis yakinsama %s' % (f, len(sp), om[-1] if om else '-', '%.2f' % max(sp) if sp else '-', 'EVET' if dis else '?'))
x = glob.glob('%s/TB2J_%s/exchange.out' % (d, pf))
if x:
    L = open(x[0]).read().splitlines(); k = [i for i, l in enumerate(L) if l.strip().startswith('Exchange')]
    print('\n'.join(L[k[0]:k[0] + 45]) if k else '\n'.join(L[:60]))
else:
    lg = '%s/tb2j_%s.log' % (d, pf); print('TB2J exchange.out yok;', open(lg).read()[-1500:] if os.path.exists(lg) else 'log yok')
