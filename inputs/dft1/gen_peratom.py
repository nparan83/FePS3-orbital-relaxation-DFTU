"""gen_peratom.py - her Fe ayri tur (Fe1..Fe4, ayni PP ve U) + atom basina starting_ns_eigenvalue m. gen_inputs.write_pw ciktisini donusturur.
Kullanim: python3 gen_peratom.py U ECUT K1 K2 K3 cfg m1 m2 m3 m4 [cfg m1 m2 m3 m4 ...] -> jmapo_U<U>_atom/<cfg>.in. ASCII-only."""
import sys, os, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gen_inputs as G

def make(cfg, U, ec, kk, ms, dd):
    p = '%s/%s.in' % (dd, cfg); pf = '%sU%.2fA' % (cfg, U); G.write_pw(p, pf, cfg, U, ec, kk); t = open(p).read()
    s = G.fe_spins(cfg, [q for e, q in G.atoms() if e == 'Fe'])
    head, pos = t.split('ATOMIC_POSITIONS crystal\n'); L = pos.split('\n'); k = 0
    for i, l in enumerate(L):
        if l.startswith('Fe') and k < 4: L[i] = '%-4s' % ('Fe%d' % (k + 1)) + l[4:]; k += 1
    assert k == 4; t = head + 'ATOMIC_POSITIONS crystal\n' + '\n'.join(L)
    sp = ''.join('Fe%d 55.845 %s\n' % (j + 1, G.PP['Fe1']) for j in range(4)) + 'P 30.974 %s\nS 32.060 %s\n' % (G.PP['P'], G.PP['S'])
    t = re.sub(r'ATOMIC_SPECIES\n.*?CELL_PARAMETERS', 'ATOMIC_SPECIES\n' + sp + 'CELL_PARAMETERS', t, flags=re.S)
    t = re.sub(r'  ntyp = \d+', '  ntyp = 6', t); t = re.sub(r'  starting_magnetization\(\d\) = [-\d.]+\n', '', t)
    mag = ''.join('  starting_magnetization(%d) = %s\n' % (j + 1, '0.8' if s[j] > 0 else '-0.8') for j in range(4))
    ns = ''.join('  starting_ns_eigenvalue(%d,%d,%d) = %.1f\n' % (i, 2 if s[j] > 0 else 1, j + 1, 1.0 if i == ms[j] else 0.0) for j in range(4) for i in range(1, 6))
    t = t.replace('  nspin = 2\n', '  nspin = 2\n' + mag + ns)
    t = t.split('HUBBARD {ortho-atomic}\n')[0] + 'HUBBARD {ortho-atomic}\n' + ''.join('U Fe%d-3d %.2f\n' % (j + 1, U) for j in range(4))
    assert t.count('starting_ns_eigenvalue') == 20 and t.count('U Fe') == 4 and 'Fe2 ' in t
    open(p, 'w').write(t); return p

if __name__ == '__main__':
    a = sys.argv[1:]; U = float(a[0]); ec = float(a[1]); kk = tuple(int(v) for v in a[2:5]); r = a[5:]; dd = 'jmapo_U%.2f_atom' % U
    assert len(r) % 5 == 0, 'cfg m1 m2 m3 m4 gruplari'
    for i in range(0, len(r), 5):
        cfg = r[i]; ms = [int(v) for v in r[i + 1:i + 5]]; print(make(cfg, U, ec, kk, ms, dd), 'm =', ms)
