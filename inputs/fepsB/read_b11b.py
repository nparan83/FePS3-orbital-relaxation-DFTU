"""read_b11b.py - FePS3-B P11b ozeti. p11b_col (SR NC, kolinear): yakinsama, E - E_zz,min (meV/Fe), gercek aile (read_b9 olcutu).
p11b_soc (FR NC, SOC): yakinsama, E - E_zz,min(SOC), iterasyon, sure. Son satir: her iki set icin en dusuk Neel - zz ve FM - zz, ve
Delta_SOC = (SOC) - (SOC'suz). Orbital karakter SOC'ta yerelde ns ciktisindan cozulur (tar). ASCII-only."""
import os, re, glob, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import gen_sc as S
RYMEV = 13605.693122994
def fam(p):
    try:
        bl = S.nsblocks(p, 4)[1]; ws = [(lambda w: (w[2] + w[4], w[1] + w[3]))(np.array(S.minority(b)) ** 2) for b in bl] if bl else []
        return ''.join('A' if a >= 0.9 else ('B' if b >= 0.9 else '?') for a, b in ws) or '-'
    except Exception:
        return '-'
low = {}
for d in ('p11b_col', 'p11b_soc'):
    R = {}
    for p in sorted(glob.glob(d + '/*.out')):
        t = open(p).read(); e = re.findall(r'^!\s+total energy\s+=\s+([-\d.]+)\s+Ry', t, re.M); w = re.findall(r'PWSCF\s+:.*CPU\s+(.*)WALL', t)
        R[os.path.basename(p)[:-4]] = ('convergence has been achieved' in t, float(e[-1]) if e else None, w[-1].strip() if w else '-', len(re.findall(r'estimated scf accuracy', t)), fam(p) if d == 'p11b_col' else '-')
    zz = [v[1] for k, v in R.items() if k.startswith('zigzag') and v[0] and v[1]]; ref = min(zz) if zz else None
    for k, (ok, E, w, it, lab) in R.items():
        dE = (E - ref) / 4 * RYMEV if (ok and E and ref) else float('nan'); c = re.match(r'(zigzag|neel|FM)', k).group(1)
        if dE == dE: low[(d, c)] = min(low.get((d, c), 1e9), dE)
        print('%-9s %-13s %s E %s  E-E_zz,min %+8.2f meV/Fe  aile %-5s it %3d  wall %s' % (d, k, 'EVET' if ok else 'HAYIR', '%.6f' % E if E else '-', dE, lab, it, w))
g = lambda d, c: low.get((d, c), float('nan'))
for c in ('neel', 'FM'):
    print('%-5s - zz: SOC yok %+.2f  SOC %+.2f  Delta_SOC %+.2f meV/Fe' % (c, g('p11b_col', c), g('p11b_soc', c), g('p11b_soc', c) - g('p11b_col', c)))
