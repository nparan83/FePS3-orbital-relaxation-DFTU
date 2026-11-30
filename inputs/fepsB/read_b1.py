"""read_b1.py - FePS3-B P1 ozeti: yakinsama, iterasyon, E, gap, aile agirliklari (A = yz+xy, B = xz+x2-y2), hp.x U tablosu,
E_B - E_A (fixed), E40/8 - E20/4 (U-ramp). Kullanim: python3 read_b1.py (fepsB/ icinde). ASCII-only."""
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
        out.append((b[0], w[2] + w[4], w[1] + w[3]))
    return out

R = {}
for p, n in (('p0/zzU2.25m2_fx', 4), ('p0/zzU2.25m3_fx', 4), ('p1/scR1', 8), ('p1/scR2', 8)):
    if not os.path.exists(p + '.out'): print(p, 'cikti yok'); continue
    t = open(p + '.out').read(); r = read_out(p + '.out'); ok = 'convergence has been achieved' in t; R[p] = r['E'] if ok else None
    it = re.findall(r'convergence has been achieved in\s+(\d+)', t); acc = re.findall(r'estimated scf accuracy\s+<\s+([\d.E+-]+)', t)
    try: g, kind = gap_xml(p)
    except Exception: g, kind = None, 'XML okunamadi'
    print('%-17s yakinsama %s iter %s son_dogruluk %s E %s %s%s' % (p, 'EVET' if ok else 'HAYIR', it[-1] if it else len(acc), acc[-1] if acc else '-',
          '%.6f' % r['E'] if r['E'] else '-', kind, ' gap %.3f' % g if g else ''))
    fa = fam(p + '.out', n)
    if fa: print('   Fe moment/A/B:', ' | '.join('%+.2f %.2f %.2f' % x for x in fa))
    h = p + '.hp.out'
    if os.path.exists(h):
        L = open(h).read().splitlines(); bad = [l.strip() for l in L if re.search(r'Stopping|Error|WARNING', l)]
        print('   hp.x uyari:', ' ; '.join(bad[:3]) if bad else 'yok')
        k = [i for i, l in enumerate(L) if 'Hubbard U parameters' in l or 'Hubbard_U' in l or 'U (eV)' in l]
        for l in (L[k[-1]:k[-1] + 10] if k else ['   U tablosu yok']): print('   ', l.rstrip())
for d in sorted(glob.glob('p0/*Hubbard_parameters*')): print('dosya', d, ':', open(d).read().strip().replace('\n', ' ; ')[:300])
a, b, c = R.get('p0/zzU2.25m2_fx'), R.get('p0/zzU2.25m3_fx'), R.get('p1/scR2')
if a and b: print('E_B - E_A (20 atom, fixed) = %+.2f meV/Fe' % ((b - a) / 4 * RYMEV))
if a and c: print('E40/8 - E20/4 = %+.3f meV/Fe (olcut |deger| <= 0.1)' % ((c / 8 - a / 4) * RYMEV))
