"""read_b6.py - FePS3-B P6 ozeti: p6/*.out yakinsama, E, Fe moment ve aile agirliklari (A = yz+xy, B = xz+x2-y2), E - E_zz (meV/Fe)
ve TB2J (MFT, U 4.85, 84 WF) Ising tahminleriyle karsilastirma. Referans zigzag: p3/zzU4.85m2.out (A), p3/zzU4.85m3.out (B). ASCII-only."""
import os, re, glob, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from read_conv import read_out
import gen_sc as S
RYMEV = 13605.693122994
MFT = {('A', 'FM'): 31.49, ('A', 'neel'): -2.92, ('B', 'FM'): 24.20, ('B', 'neel'): -10.84}
def summ(p):
    t = open(p).read(); r = read_out(p); ok = 'convergence has been achieved' in t; bl = S.nsblocks(p, 4)[1]
    fa = ' | '.join('%+.2f %.2f %.2f' % ((b[0],) + (lambda w: (w[2] + w[4], w[1] + w[3]))(np.array(S.minority(b)) ** 2)) for b in bl) if bl else '-'
    return ok, r['E'], fa
ref = {}
for fam, p in (('A', 'p3/zzU4.85m2.out'), ('B', 'p3/zzU4.85m3.out')):
    ok, E, fa = summ(p); ref[fam] = E; print('%-16s yakinsama %s E %.6f  Fe moment/A/B: %s' % ('zz' + fam + ' (p3)', 'EVET' if ok else 'HAYIR', E, fa))
for p in sorted(glob.glob('p6/*.out')):
    pf = os.path.basename(p)[:-4]; cfg, fam = re.match(r'(zigzag|FM|neel)([AB])_', pf).groups(); ok, E, fa = summ(p)
    d = (E - ref[fam]) / 4 * RYMEV if (ok and E) else float('nan'); m = MFT.get((fam, cfg))
    print('%-16s yakinsama %s E %s  E-E_zz %+8.2f meV/Fe  MFT %s  Fe moment/A/B: %s' % (pf, 'EVET' if ok else 'HAYIR', '%.6f' % E if E else '-', d, '%+.2f' % m if m is not None else '-', fa))
