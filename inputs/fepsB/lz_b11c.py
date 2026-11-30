"""lz_b11c.py - Fe basina orbital moment L_z (projwfc j,m_j PDOS; noncollinear + SOC, momentler z). FeCl2 fecl2_lz.py (TRUBA'da
calisti, 19.11.2026) uyarlamasi: yalniz Fe atomlari. n(j,m_j) = E_F'ye kadar pdos integrali; J_z = sum m_j n; S_z = (Tr ns up - down)/2
(son Hubbard blogu); L_z = J_z - S_z. Hund (d6): L_z*S_z > 0. Kullanim: python3 lz_b11c.py <scf.out> <filpdos>. ASCII-only."""
import sys, re, glob
import numpy as np
out, pre = sys.argv[1], sys.argv[2]
t = open(out).read(); ef = float(re.findall(r'the Fermi energy is\s+(-?[\d.]+)\s+ev', t)[-1])
tr = [(float(a), float(b)) for a, b in re.findall(r'Tr\[ns\(\s*\d+\)\] \(up, down, total\) =\s+(\S+)\s+(\S+)', t)][-4:]
print('%s  E_F = %.4f eV' % (out, ef)); print('atom  S_z(ns)  J_z(d)  L_z  L_z*S_z  n_d | n(m_j) j=5/2 | j=3/2')
ats = sorted(set(int(re.search(r'atm#(\d+)', f).group(1)) for f in glob.glob(pre + '.pdos_atm#*(Fe*)_wfc#*(d_j*')))
for ia, at in enumerate(ats):
    nm = {}
    for j in ('2.5', '1.5'):
        d = np.loadtxt(glob.glob('%s.pdos_atm#%d(*)_wfc#*(d_j%s)' % (pre, at, j))[-1]); e = d[:, 0]; nm[j] = d[e <= ef, 2:].sum(axis=0) * (e[1] - e[0])
    jz = sum((np.arange(len(v)) - (len(v) - 1) / 2.0) @ v for v in nm.values()); sz = 0.5 * (tr[ia][0] - tr[ia][1]) if ia < len(tr) else float('nan')
    print('Fe%-3d %7.3f %7.3f %7.3f %7.3f %6.3f | %s | %s' % (at, sz, jz, jz - sz, (jz - sz) * sz, sum(v.sum() for v in nm.values()), ' '.join('%.3f' % x for x in nm['2.5']), ' '.join('%.3f' % x for x in nm['1.5'])))
