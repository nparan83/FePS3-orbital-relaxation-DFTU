"""gen_sc.py - FePS3 2a x b supercell (40 atom, 8 Fe; J1a, J1b, J2, J3 ayrisir). Her Fe ayri tur (Fe1..Fe8). ASCII-only.
s1  U ECUT K1 K2 K3          -> sc_U<U>/<cfg>_s1.in (electron_maxstep 2, sahte m=1: ilk iterasyon ns'si icin)
pick U ECUT K1 K2 K3 cfg REF -> <cfg>_s1.out'tan atom basina m (REF son blogundaki azinlik orbitaline ortusme), sc_U<U>/<cfg>.in"""
import sys, os, re
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gen_inputs as G
CFG = {'zigzag': (1, -1, -1, 1, 1, -1, -1, 1), 'FM': (1,) * 8, 'x1': (1, 1, 1, 1, 1, -1, 1, -1), 'x2': (1, 1, 1, 1, -1, -1, -1, -1),
       'x3': (1, 1, 1, -1, 1, 1, -1, -1), 'x4': (1, 1, -1, -1, 1, -1, -1, 1), 'x5': (1, 1, -1, -1, -1, -1, 1, 1)}

def cell(): return np.diag([2, 1, 1]) @ G.cell()
def atoms():
    a = G.atoms(); fe = [p for e, p in a if e == 'Fe']; ot = [(e, p) for e, p in a if e != 'Fe']
    sh = lambda p, i: np.array([(p[0] + i) / 2, p[1], p[2]])
    return [sh(p, i) for i in (0, 1) for p in fe], [(e, sh(p, i)) for i in (0, 1) for e, p in ot]

def coeffs(s):
    fe, _ = atoms(); L = cell(); c = np.zeros(4)
    for i, pi in enumerate(fe):
        for j, pj in enumerate(fe):
            for n in np.array(np.meshgrid([-1, 0, 1], [-1, 0, 1], [0])).T.reshape(-1, 3):
                dv = (pj + n - pi) @ L; d = np.linalg.norm(dv)
                if d < 0.1 or d > 7.2: continue
                k = (1 if abs(dv[0]) < 0.3 else 0) if d < 4.0 else (2 if d < 6.3 else 3)
                c[k] += -0.5 * s[i] * s[j]
    return c / 8

def write(path, prefix, s, U, ec, kk, ms, maxstep):
    fe, ot = atoms(); L = cell()
    sp = ''.join('Fe%d 55.845 %s\n' % (j + 1, G.PP['Fe1']) for j in range(8)) + 'P 30.974 %s\nS 32.060 %s\n' % (G.PP['P'], G.PP['S'])
    mag = ''.join('  starting_magnetization(%d) = %s\n' % (j + 1, '0.8' if s[j] > 0 else '-0.8') for j in range(8))
    ns = ''.join('  starting_ns_eigenvalue(%d,%d,%d) = %.1f\n' % (i, 2 if s[j] > 0 else 1, j + 1, 1.0 if i == ms[j] else 0.0) for j in range(8) for i in range(1, 6))
    t = ("&CONTROL\n  calculation = 'scf'\n  prefix = '%s'\n  outdir = './out_%s'\n  pseudo_dir = '%s'\n  tprnfor = .true.\n  tstress = .true.\n/\n"
         "&SYSTEM\n  ibrav = 0\n  nat = 40\n  ntyp = 10\n  ecutwfc = %.1f\n  ecutrho = %.1f\n  occupations = 'smearing'\n  smearing = 'gaussian'\n"
         "  degauss = 0.005\n  nspin = 2\n%s%s/\n&ELECTRONS\n  conv_thr = 1.0d-8\n  mixing_beta = 0.3\n  electron_maxstep = %d\n/\n"
         % (prefix, prefix, G.PSEUDO_DIR, ec, 8 * ec, mag, ns, maxstep))
    t += 'ATOMIC_SPECIES\n' + sp + 'CELL_PARAMETERS angstrom\n' + ''.join('  %14.8f %14.8f %14.8f\n' % tuple(v) for v in L)
    t += 'ATOMIC_POSITIONS crystal\n' + ''.join('%-4s %12.8f %12.8f %12.8f\n' % (('Fe%d' % (j + 1),) + tuple(p)) for j, p in enumerate(fe))
    t += ''.join('%-4s %12.8f %12.8f %12.8f\n' % ((e,) + tuple(p)) for e, p in ot)
    t += 'K_POINTS automatic\n  %d %d %d 0 0 0\nHUBBARD {ortho-atomic}\n' % tuple(kk) + ''.join('U Fe%d-3d %.2f\n' % (j + 1, U) for j in range(8))
    os.makedirs(os.path.dirname(path), exist_ok=True); open(path, 'w').write(t)

def nsblocks(f, n):
    """(pre, last): 'Modifying' oncesi son n ve dosyadaki son n atom blogu; her biri {spin: (ozdeger, ozvektorler)}, moment."""
    L = open(f).read().splitlines(); idx = [i for i, l in enumerate(L) if re.search(r'Tr\[ns\(\s*\d+\)\]', l)]
    w = [i for i, l in enumerate(L) if 'Modifying starting ns' in l]; out = []
    for ii in ([i for i in idx if w and i < w[0]][-n:], idx[-n:]):
        bl = []
        for i in ii:
            mm = re.search(r'moment for atom\s+\d+\s*=\s*([-\d.]+)', L[i + 1]); sp = {}
            for j in range(i + 1, min(i + 40, len(L))):
                if re.search(r'Tr\[ns\(|ATOM\s+\d', L[j]): break
                s = re.match(r'\s*SPIN\s+(\d)', L[j])
                if s:
                    try:
                        e = [float(v) for v in L[j + 2].split()]; v = np.array([[float(x) for x in L[j + 4 + r].split()] for r in range(5)])
                        if len(e) == 5 and v.shape == (5, 5): sp[int(s.group(1))] = (e, v)
                    except (IndexError, ValueError): pass
            bl.append((float(mm.group(1)) if mm else 0.0, sp))
        out.append(bl if len(bl) == n else None)
    return out
def minority(b):
    mom, sp = b; e, v = sp[2 if mom > 0 else 1]; return v[:, int(np.argmax(e))]

if __name__ == '__main__':
    a = sys.argv[1:]; mode = a[0]; U = float(a[1]); ec = float(a[2]); kk = tuple(int(v) for v in a[3:6]); dd = 'sc_U%.2f' % U
    if mode == 's1':
        A = np.array([[1.0] + list(coeffs(s)) for s in CFG.values()]); sv = np.linalg.svd(A, compute_uv=False)
        print('rank', np.linalg.matrix_rank(A), 'kosul %.2f' % (sv[0] / sv[-1]))
        for c, s in CFG.items(): write('%s/%s_s1.in' % (dd, c), '%sU%.2fS1' % (c, U), s, U, ec, kk, [1] * 8, 2); print(c, s, coeffs(s))
    elif mode == 'pick':
        c = a[6]; s = CFG[c]; ref = nsblocks(a[7] + '.out', 4)[1]; pre = nsblocks('%s/%s_s1.out' % (dd, c), 8)[0]
        assert ref and pre, 'ns bloklari bulunamadi'
        ms, ov = [], []
        for k in range(8):
            r = minority(ref[k % 4]); mom, sp = pre[k]; e, v = sp[2 if s[k] > 0 else 1]
            o = [abs(float(v[:, q] @ r)) for q in range(5)]; ms.append(int(np.argmax(o)) + 1); ov.append(max(o))
        write('%s/%s.in' % (dd, c), '%sU%.2fS' % (c, U), s, U, ec, kk, ms, 300)
        print(c, 'm =', ms, 'ortusme min %.2f' % min(ov), 'UYARI: < 0.9' if min(ov) < 0.9 else 'ok')
