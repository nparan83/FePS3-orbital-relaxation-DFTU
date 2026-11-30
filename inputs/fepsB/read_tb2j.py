"""read_tb2j.py - TB2J exchange.out -> FePS3 bag cozumlu J (H = -sum_bag J S.S, her bag bir kez, S = 2, J > 0 FM).
TB2J konvansiyonu (belge): E = -sum_{i != j} J_ij e_i.e_j, birim spin, her cift iki kez -> J_bizim = 2 J_TB2J / S^2.
Siniflama: duzlem ici (|v_z| < 1 A) mesafe kabuklari; kabuk 1-2: zigzag spin carpimina gore a (paralel) / b (antiparalel);
kabuk 3: ayrica yon (|v_y| > |v_x|). Kullanim: python3 read_tb2j.py exchange.out [etiket]. ASCII-only."""
import sys, re
import numpy as np
S = 2.0; MUB = 0.0578838; EEXP = 9.3367
f = sys.argv[1]; tag = sys.argv[2] if len(sys.argv) > 2 else f
T = open(f).read(); L = T.splitlines()
print('\n'.join(l for l in L[:40] if re.search(r'version|convention|normaliz|twice|Hamiltonian', l, re.I)) or 'baslikta konvansiyon satiri yok')
num = r'(-?\d+\.?\d*(?:[eE][-+]?\d+)?)'
mag = {}
for m in re.finditer(r'^\s*(Fe\d+)((?:\s+-?\d+\.\d+){5,7})\s*$', T, re.M):
    mag[m.group(1)] = float(m.group(2).split()[-1])
pr = []
pat = r'^\s*(Fe\d+)\s+(Fe\d+)\s+\(\s*(-?\d+),\s*(-?\d+),\s*(-?\d+)\)\s+' + num + r'\s+\(\s*' + num + r',\s*' + num + r',\s*' + num + r'\)\s+' + num
for m in re.finditer(pat, T, re.M):
    g = m.groups(); pr.append((g[0], g[1], float(g[5]), np.array([float(g[6]), float(g[7]), float(g[8])]), float(g[9])))
assert pr, 'Exchange satiri bulunamadi'; assert len(mag) >= 2, 'Atoms bolumunden moment okunamadi'
sg = {k: np.sign(v) for k, v in mag.items()}; fe = sorted(sg); nfe = len(fe)
print('%s: %d cift, Fe momentleri %s' % (tag, len(pr), ' '.join('%s %+.2f' % (k, mag[k]) for k in fe)))
cls = {}
for i, j, J, v, d in pr:
    if abs(v[2]) > 1.0: c = 'Jc(d%.2f)' % d
    else:
        sh = 1 if d < 4.5 else 2 if d < 6.3 else 3 if d < 7.2 else 0
        if sh == 0: c = 'uzak(d%.1f)' % d
        else:
            ab = 'a' if sg[i] * sg[j] > 0 else 'b'
            c = 'J%d%s' % (sh, ab) + (('_y' if abs(v[1]) > abs(v[0]) else '_d') if sh == 3 else '')
    cls.setdefault(c, []).append((J, d, sg[i] * sg[j]))
print('%-14s %5s %7s %10s %8s %10s %4s' % ('sinif', 'z', 'd(A)', 'J_TB2J', 'yayilim', 'J_bizim', 'ss'))
dE = dEp = 0.0; out = []
for c in sorted(cls, key=lambda c: np.mean([x[1] for x in cls[c]])):
    a = np.array(cls[c]); z = len(a) / nfe; Jt = a[:, 0].mean(); ss = a[0, 2]
    print('%-14s %5.2f %7.3f %10.4f %8.4f %10.4f %+4d' % (c, z, a[:, 1].mean(), Jt, a[:, 0].std(), 2 * Jt / S ** 2, ss))
    out.append((c, z, a[:, 1].mean(), Jt, 2 * Jt / S ** 2))
    if ss < 0:
        dE += -2 * z * Jt
        if not c.startswith('Jc'): dEp += -2 * z * Jt
print('E_FM - E_zz (meV/Fe): duzlem ici %.2f, tumu %.2f; deney %.2f -> oran %.2f; Ising dogrudan B_sf %.1f T' % (dEp, dE, EEXP, dEp / EEXP, dEp / (4 * MUB)))
open('Jbag_%s.csv' % re.sub(r'[^A-Za-z0-9_.-]', '_', tag), 'w').write('sinif,z,d_A,J_TB2J_meV,J_bizim_meV\n' + ''.join('%s,%.2f,%.4f,%.5f,%.5f\n' % o for o in out))
