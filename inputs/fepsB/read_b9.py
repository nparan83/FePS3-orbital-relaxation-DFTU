"""read_b9.py - FePS3-B P9 ozeti: her p9_U*/ icin yakinsama, gercek aile deseni (A/B agirligi >= 0.9), E - E_zz(AAAA) (meV/Fe) ve
her spin duzeninin en dusuk enerjisi; E_FM - E_zz (orbital gevsemis, en dusukler arasi) deneyle (9.34 meV/Fe) karsilastirilir. ASCII-only."""
import os, re, glob, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from read_conv import read_out
import gen_sc as S
RYMEV = 13605.693122994
def summ(p):
    t = open(p).read(); E = read_out(p)['E']; ok = 'convergence has been achieved' in t; bl = S.nsblocks(p, 4)[1]
    ws = [(lambda w: (w[2] + w[4], w[1] + w[3]))(np.array(S.minority(b)) ** 2) for b in bl] if bl else []
    return ok, E, ''.join('A' if a >= 0.9 else ('B' if b >= 0.9 else '?') for a, b in ws) or '-'
for d in sorted(glob.glob('p9_U*')):
    R = {os.path.basename(p)[:-4]: summ(p) for p in sorted(glob.glob(d + '/*.out'))}; ref = R.get('zigzagA_2222', (0, None, ''))[1]; low = {}
    for k, (ok, E, lab) in R.items():
        dE = (E - ref) / 4 * RYMEV if (ok and E and ref) else float('nan'); c = re.match(r'(zigzag|neel|FM)', k).group(1)
        if dE == dE: low[c] = min(low.get(c, 1e9), dE)
        print('%-11s %-14s %s E %s  E-E_zzA %+8.2f meV/Fe  aile %s' % (d, k, 'EVET' if ok else 'HAYIR', '%.6f' % E if E else '-', dE, lab))
    g = lambda c: low.get(c, float('nan'))
    print('%-11s EN DUSUK zz %+.2f neel %+.2f FM %+.2f -> E_FM-E_zz %.2f meV/Fe (deney 9.34)' % (d, g('zigzag'), g('neel'), g('FM'), g('FM') - g('zigzag')))
