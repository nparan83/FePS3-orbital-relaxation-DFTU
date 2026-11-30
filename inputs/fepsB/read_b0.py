"""read_b0.py - FePS3-B pilot P0 ozeti: E, gap, Fe momentleri, azinlik orbital ailesi (A = yz+xy, B = xz+x2-y2; agirlik = bilesen^2),
E_B - E_A (20 atom), E40/8 - E20/4, hp.x U, duvar suresi. Kullanim: python3 read_b0.py (fepsB/ icinde). ASCII-only."""
import os, re, sys, glob
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from read_conv import read_out
from read_orb import gap_xml
import gen_sc as S
RYMEV = 13605.693122994

def fam(f, n):
    bl = S.nsblocks(f, n)[1]
    if not bl: return None
    out = []
    for b in bl:
        try: w = np.array(S.minority(b)) ** 2
        except (KeyError, IndexError): return None
        out.append((b[0], w[2] + w[4], w[1] + w[3], w[0]))
    return out

def wall(t, tag):
    m = re.findall(tag + r'\s*:.*?([\dhms. ]+)WALL', t); return m[-1].strip() if m else '-'
R = {}
for p, n in (('p0/zzU2.25m2', 4), ('p0/zzU2.25m3', 4), ('p0/sczzU2.25m2', 8)):
    if not os.path.exists(p + '.out'): print(p, 'cikti yok'); continue
    t = open(p + '.out').read(); r = read_out(p + '.out'); fa = fam(p + '.out', n); R[p] = r['E'] if r['done'] else None
    try: g, kind = gap_xml(p)
    except Exception as e: g, kind = None, 'XML okunamadi'
    print('%-16s DONE %s  E %s Ry  %s%s  sure %s' % (p, 'ok' if r['done'] else 'YOK', '%.6f' % r['E'] if r['E'] else '-', kind,
          ' gap %.3f eV' % g if g else '', wall(t, 'PWSCF')))
    if fa: print('   Fe: moment A B z2 =', ' | '.join('%+.2f %.2f %.2f %.2f' % x for x in fa))
    h = p + '.hp.out'
    if os.path.exists(h):
        th = open(h).read(); print('   hp.x', 'DONE' if 'JOB DONE' in th else 'YOK', 'sure', wall(th, 'HP'))
        for l in th.splitlines():
            if re.search(r'Fe\d.*3d', l) and re.search(r'\d+\.\d{3,}\s*$', l): print('   U', l.strip())
        for d in sorted(set(glob.glob('p0/*Hubbard_parameters.dat') + glob.glob('p0/out_*/*Hubbard_parameters.dat'))):
            if os.path.basename(d).startswith(os.path.basename(p)): print('   dosya', d, ':', open(d).read().strip().replace('\n', ' ; ')[:240])
a, b, c = R.get('p0/zzU2.25m2'), R.get('p0/zzU2.25m3'), R.get('p0/sczzU2.25m2')
if a and b: print('E_B - E_A (20 atom) = %+.2f meV/Fe' % ((b - a) / 4 * RYMEV))
if a and c: print('E40/8 - E20/4 = %+.3f meV/Fe (olcut |deger| <= 0.1)' % ((c / 8 - a / 4) * RYMEV))
