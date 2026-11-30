"""read_b2.py - FePS3-B P2 ozeti. (1) p2/ U 5.10: yakinsama, E, gap, aile agirliklari, hp.x U (oz-tutarlilik). (2) p0/zzU2.25m2 nscf:
E_F, 1 eV dilimlerde PDOS (Fe d, S p, S s, P s+p; up/dn) ve Wannier pencere sayimlari (k basina bant sayisi min/maks). ASCII-only."""
import os, re, sys, glob
import xml.etree.ElementTree as ET
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from read_conv import read_out
from read_orb import gap_xml
import gen_sc as S
HA = 27.211386245988; RYMEV = 13605.693122994
def fam(f, n):
    bl = S.nsblocks(f, n)[1]
    if not bl: return None
    try: return [(b[0],) + tuple(float(x) for x in (lambda w: (w[2] + w[4], w[1] + w[3]))(np.array(S.minority(b)) ** 2)) for b in bl]
    except (KeyError, IndexError): return None
def summ(p):
    if not os.path.exists(p + '.out'): print(p, 'cikti yok'); return None
    t = open(p + '.out').read(); r = read_out(p + '.out'); ok = 'convergence has been achieved' in t
    try: g, kind = gap_xml(p)
    except Exception: g, kind = None, '-'
    print('%-18s yakinsama %s E %s %s%s' % (p, 'EVET' if ok else 'HAYIR', '%.6f' % r['E'] if r['E'] else '-', kind, ' gap %.3f' % g if g else ''))
    fa = fam(p + '.out', 4)
    if fa: print('   Fe moment/A/B:', ' | '.join('%+.2f %.2f %.2f' % x for x in fa))
    return r['E'] if ok else None
E = {}
for m in (2, 3):
    pf = 'p2/zzU5.10m%d' % m; summ(pf); E[m] = summ(pf + '_fx')
    for f in glob.glob('p2/zzU5.10m%d*Hubbard_parameters.dat' % m):
        print('   U:', ' '.join(l.split()[-1] for l in open(f) if re.search(r'\d+\s+\d+\s+Fe\d', l)))
if E.get(2) and E.get(3): print('U 5.10: E_B - E_A = %+.2f meV/Fe' % ((E[3] - E[2]) / 4 * RYMEV))
p = 'p0/zzU2.25m2'; no = p + '_nscf.out'
if os.path.exists(no):
    t = open(no).read(); h = re.findall(r'highest occupied, lowest unoccupied level \(ev\):\s+([-\d.]+)\s+([-\d.]+)', t)
    ef = float(h[-1][0]) if h else None; print('nscf', 'JOB DONE' if 'JOB DONE' in t else 'YOK', 'HOMO/LUMO (eV)', h[-1] if h else '-')
    x = ET.parse(glob.glob('p0/out_zzU2.25m2/zzU2.25m2.save/data-file-schema.xml')[0]).getroot(); bs = next(x.iter('band_structure'))
    nu = int(bs.findtext('nbnd_up')); ev = np.array([[float(v) * HA for v in k.find('eigenvalues').text.split()] for k in bs.iter('ks_energies')]) - ef
    for s, B in (('up', ev[:, :nu]), ('dn', ev[:, nu:])):
        print('spin', s, 'nk', len(B), 'nbnd', B.shape[1], 'HOMO bandi', int((B < 1e-3).sum(1).max()))
        for lo, hi in ((-6, 3), (-7, 3), (-8, 4), (-9, 4), (-10, 5), (-12, 5)):
            c = ((B > lo) & (B < hi)).sum(1); print('   pencere [%+d,%+d] eV: k basina %d-%d bant' % (lo, hi, c.min(), c.max()))
    def pd(pat):
        fs = glob.glob(p + '.pdos_atm#*' + pat); a = sum(np.loadtxt(f, comments='#')[:, 1:3] for f in fs) if fs else None
        return a, (np.loadtxt(fs[0], comments='#')[:, 0] - ef) if fs else None
    D = {k: pd(v) for k, v in (('Fe_d', '(Fe*)_wfc#*(d)'), ('S_p', '(S)_wfc#*(p)'), ('S_s', '(S)_wfc#*(s)'), ('P_sp', '(P)_wfc#*'))}
    print('E-E_F dilim | Fe_d up dn | S_p up dn | S_s up dn | P_sp up dn  (durum sayisi / hucre)')
    for lo in range(-14, 6):
        row = []
        for k in ('Fe_d', 'S_p', 'S_s', 'P_sp'):
            a, e = D[k]; m_ = (e >= lo) & (e < lo + 1) if a is not None else None
            row.append('%5.1f %5.1f' % tuple(a[m_].sum(0) * 0.05) if a is not None else '  -     -')
        print('[%+3d,%+3d) | %s' % (lo, lo + 1, ' | '.join(row)))
