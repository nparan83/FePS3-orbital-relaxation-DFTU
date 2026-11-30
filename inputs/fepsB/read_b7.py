"""read_b7.py - FePS3-B P6+P7 ozeti: yakinsama, E, gercek aile deseni (her Fe icin A = yz+xy, B = xz+x2-y2 agirligi >= 0.9; aksi ?)
ve E - E_zzA (meV/Fe). k 6x4x6 icin referans p3/zzU4.85m2.out; k 8x5x8 icin p7k/zigzagA_2222.out. ASCII-only."""
import os, glob, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from read_conv import read_out
import gen_sc as S
RYMEV = 13605.693122994
def summ(p):
    t = open(p).read(); E = read_out(p)['E']; ok = 'convergence has been achieved' in t; bl = S.nsblocks(p, 4)[1]
    ws = [(lambda w: (w[2] + w[4], w[1] + w[3]))(np.array(S.minority(b)) ** 2) for b in bl] if bl else []
    lab = ''.join('A' if a >= 0.9 else ('B' if b >= 0.9 else '?') for a, b in ws) or '-'
    return ok, E, lab, (' '.join('%+.2f' % b[0] for b in bl) if bl else '-')
rows = [(p, 'k646') for p in ['p3/zzU4.85m2.out', 'p3/zzU4.85m3.out'] + sorted(glob.glob('p6/*.out') + glob.glob('p7/*.out'))]
rows += [(p, 'k858') for p in sorted(glob.glob('p7k/*.out'))]
R = [(p, k) + summ(p) for p, k in rows]
ref = {'k646': R[0][3], 'k858': next((r[3] for r in R if r[0] == 'p7k/zigzagA_2222.out' and r[2]), None)}
for p, k, ok, E, lab, mom in R:
    d = (E - ref[k]) / 4 * RYMEV if (ok and E and ref[k]) else float('nan')
    print('%-24s %s %s E %s  E-E_zzA %+8.2f meV/Fe  aile %s  moment %s' % (p, k, 'EVET' if ok else 'HAYIR', '%.6f' % E if E else '-', d, lab, mom))
