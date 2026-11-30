"""gen_b6.py - FePS3-B P6: U 4.85'te dogrudan DFT siralama testi (TB2J/MFT J'lerinin dogrulamasi). Her Fe ayri tur (Fe1..Fe4),
atom basina starting_ns_eigenvalue m (gen_peratom.py tarifi). p6/<cfg><aile>_<m1m2m3m4>.in, prefix ayni ad. ASCII-only."""
import sys, os, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gen_inputs as G
JOBS = {'A': [('zigzag', '2222'), ('FM', '2222'), ('neel', '2332')], 'B': [('FM', '3333'), ('neel', '3223'), ('neel', '3333')]}
def make(cfg, fam, ms, U=4.85, ec=70.0, kk=(6, 4, 6), dd='p6'):
    os.makedirs(dd, exist_ok=True); pf = '%s%s_%s' % (cfg, fam, ms); p = '%s/%s.in' % (dd, pf)
    G.write_pw(p, pf, cfg, U, ec, kk); t = open(p).read(); s = G.fe_spins(cfg, [q for e, q in G.atoms() if e == 'Fe'])
    head, pos = t.split('ATOMIC_POSITIONS crystal\n'); L = pos.split('\n'); k = 0
    for i, l in enumerate(L):
        if l.startswith('Fe') and k < 4: L[i] = '%-4s' % ('Fe%d' % (k + 1)) + l[4:]; k += 1
    assert k == 4; t = head + 'ATOMIC_POSITIONS crystal\n' + '\n'.join(L)
    sp = ''.join('Fe%d 55.845 %s\n' % (j + 1, G.PP['Fe1']) for j in range(4)) + 'P 30.974 %s\nS 32.060 %s\n' % (G.PP['P'], G.PP['S'])
    t = re.sub(r'ATOMIC_SPECIES\n.*?CELL_PARAMETERS', 'ATOMIC_SPECIES\n' + sp + 'CELL_PARAMETERS', t, flags=re.S)
    t = re.sub(r'  ntyp = \d+', '  ntyp = 6', t); t = re.sub(r'  starting_magnetization\(\d\) = [-\d.]+\n', '', t)
    mag = ''.join('  starting_magnetization(%d) = %s\n' % (j + 1, '0.8' if s[j] > 0 else '-0.8') for j in range(4))
    ns = ''.join('  starting_ns_eigenvalue(%d,%d,%d) = %.1f\n' % (i, 2 if s[j] > 0 else 1, j + 1, 1.0 if i == int(ms[j]) else 0.0) for j in range(4) for i in range(1, 6))
    t = t.replace('  nspin = 2\n', '  nspin = 2\n' + mag + ns)
    t = t.split('HUBBARD {ortho-atomic}\n')[0] + 'HUBBARD {ortho-atomic}\n' + ''.join('U Fe%d-3d %.2f\n' % (j + 1, U) for j in range(4))
    assert t.count('starting_ns_eigenvalue') == 20 and t.count('U Fe') == 4 and 'Fe2 ' in t and "prefix = '%s'" % pf in t
    open(p, 'w').write(t); print(p, 'spin', s, 'm', ms); return pf
if __name__ == '__main__':
    fam = sys.argv[1]; print(' '.join(make(c, fam, m) for c, m in JOBS[fam]))
