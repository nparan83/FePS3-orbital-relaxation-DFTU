# gen_inputs.py - FePS3 yigin (C2/m, 20 atom geleneksel hucre) QE girdileri. ASCII-only, yalniz numpy.
# Yapi: Jena ve ark. PRB 113, 064429 (2026) Tablo I (tek kristal XRD) + metin: a=5.931 b=10.309 c=6.730 A, beta=107.20.
# Kullanim: python3 gen_inputs.py conv    -> conv/ altinda ecut ve k testleri (zigzag + FM, U=3.0)
#           python3 gen_inputs.py ugap U1 U2 U3 ECUT K1 K2 K3   -> ugap/ altinda zigzag SCF (gap(U))
#           python3 gen_inputs.py jmap U ECUT K1 K2 K3          -> jmap_U/ altinda 5 konfig
#           python3 gen_inputs.py orb U ECUT K1 K2 K3 m...      -> orb_U/ zigzag, azinlik elektronu m. ozdegere
#           python3 gen_inputs.py orbu m ECUT K1 K2 K3 U...     -> orbgap_m/ ayni orbital durumda gap(U)
#           python3 gen_inputs.py jmapo U ECUT K1 K2 K3 m       -> jmapo_U_m/ 5 konfig, orbital kontrollu (J esleme)
import sys, os
import numpy as np
A_, B_, C_, BETA = 5.931, 10.309, 6.730, 107.20
WY = [('Fe', (0.50000, 0.16745, 0.50000)), ('S', (0.25060, 0.50000, 0.74720)),
      ('S', (0.74810, 0.33436, 0.74820)), ('P', (0.55700, 0.50000, 0.66990))]
OPS = [lambda x, y, z: (x, y, z), lambda x, y, z: (-x, y, -z), lambda x, y, z: (-x, -y, -z), lambda x, y, z: (x, -y, z)]
PP = {'Fe1': 'Fe.pbe-spn-kjpaw_psl.0.2.1.UPF', 'Fe2': 'Fe.pbe-spn-kjpaw_psl.0.2.1.UPF',
      'P': 'P.pbe-n-kjpaw_psl.1.0.0.UPF', 'S': 'S.pbe-n-kjpaw_psl.1.0.0.UPF'}
MASS = {'Fe1': 55.845, 'Fe2': 55.845, 'P': 30.974, 'S': 32.06}
PSEUDO_DIR = '/arf/scratch/nparan/FePS3/pseudo'

def cell():
    b = np.radians(BETA)
    return np.array([[A_, 0, 0], [0, B_, 0], [C_ * np.cos(b), 0, C_ * np.sin(b)]])

def atoms():
    out = []
    for el, (x, y, z) in WY:
        for op in OPS:
            for t in ((0, 0, 0), (0.5, 0.5, 0)):
                p = np.mod(np.array(op(x, y, z)) + t, 1.0)
                if not any(e == el and np.allclose(np.mod(p - q + 0.5, 1) - 0.5, 0, atol=1e-4) for e, q in out):
                    out.append((el, p))
    return out

def fe_spins(cfg, fe):
    """fe: Fe kesirli konumlari. Zigzag (Lancon k=(0,1,1/2), k_z=0 ile): FM zincirler a boyunca."""
    s = []
    for p in fe:
        x = round(p[0] * 2) % 2  # 1 -> x=1/2, 0 -> x=0
        y = p[1] % 1.0
        lo = y < 0.5
        if cfg == 'FM': s.append(1)
        elif cfg == 'zigzag': s.append(1 if lo else -1)
        elif cfg == 'neel': s.append(1 if (x == 1) == lo else -1)
        elif cfg == 'stripy': s.append(1 if x == 1 else -1)
        elif cfg == 'f3u1d': s.append(-1 if (x == 1 and y < 0.5) else 1)
    return s

def shells(fe, cart):
    """Fe-Fe kabuklari (periyodik) ve konfig katsayilari; tekduze J1-J3 icin."""
    L = cell(); ds = []
    for i, pi in enumerate(fe):
        for j, pj in enumerate(fe):
            for n in np.array(np.meshgrid([-1, 0, 1], [-1, 0, 1], [-1, 0, 1])).T.reshape(-1, 3):
                d = np.linalg.norm((pj + n - pi) @ L)
                if d > 0.1 and d < 7.2: ds.append((i, j, d, n[2]))
    return ds

def coeffs(cfg, fe):
    s = fe_spins(cfg, fe); ds = shells(fe, None); c = np.zeros(3)
    for i, j, d, nz in ds:
        if nz != 0: continue   # yalniz duzlem ici
        k = 0 if d < 4.0 else (1 if d < 6.3 else 2)
        c[k] += -0.5 * s[i] * s[j]
    return c / len(fe)

def write_pw(path, prefix, cfg, U, ecut, kpts, calc='scf', extra=''):
    at = atoms(); fe = [p for e, p in at if e == 'Fe']; s = fe_spins(cfg, fe); k = 0; lines = []
    for e, p in at:
        if e == 'Fe':
            sp = 'Fe1' if s[k] > 0 else 'Fe2'; k += 1
        else: sp = e
        lines.append('%-4s %12.8f %12.8f %12.8f' % (sp, p[0], p[1], p[2]))
    species = ['Fe1', 'P', 'S'] + (['Fe2'] if any(v < 0 for v in s) else [])
    L = cell()
    txt = """&CONTROL
  calculation = '%s'
  prefix = '%s'
  outdir = './out_%s'
  pseudo_dir = '%s'
  tprnfor = .true.
  tstress = .true.
/
&SYSTEM
  ibrav = 0
  nat = %d
  ntyp = %d
  ecutwfc = %.1f
  ecutrho = %.1f
  occupations = 'smearing'
  smearing = 'gaussian'
  degauss = 0.005
  nspin = 2
%s%s/
&ELECTRONS
  conv_thr = 1.0d-8
  mixing_beta = 0.3
  electron_maxstep = 300
/
""" % (calc, prefix, prefix, PSEUDO_DIR, len(at), len(species), ecut, 8 * ecut,
       ''.join("  starting_magnetization(%d) = %s\n" % (i + 1, {'Fe1': '0.8', 'Fe2': '-0.8', 'P': '0.0', 'S': '0.0'}[sp]) for i, sp in enumerate(species)),
       extra)
    if calc == 'vc-relax': txt += "&IONS\n/\n&CELL\n  cell_dofree = 'all'\n/\n"
    txt += "ATOMIC_SPECIES\n" + ''.join('%s %.3f %s\n' % (sp, MASS[sp], PP[sp]) for sp in species)
    txt += "CELL_PARAMETERS angstrom\n" + ''.join('  %14.8f %14.8f %14.8f\n' % tuple(v) for v in L)
    txt += "ATOMIC_POSITIONS crystal\n" + '\n'.join(lines) + '\n'
    txt += "K_POINTS automatic\n  %d %d %d 0 0 0\n" % tuple(kpts)
    txt += "HUBBARD {ortho-atomic}\n" + ''.join('U %s-3d %.2f\n' % (sp, U) for sp in species if sp.startswith('Fe'))
    os.makedirs(os.path.dirname(path), exist_ok=True); open(path, 'w').write(txt)

def ns_extra(cfg, m):
    """Azinlik-spin d elektronu m. ozdegere (1..5): Fe1 (+) azinlik = spin 2, Fe2 (-) azinlik = spin 1. Tur sirasi Fe1 P S Fe2."""
    s = fe_spins(cfg, [p for e, p in atoms() if e == 'Fe']); out = ''
    sets = [(2, 1)] + ([(1, 4)] if any(v < 0 for v in s) else [])
    for isp, ity in sets:
        for i in range(1, 6): out += '  starting_ns_eigenvalue(%d,%d,%d) = %.1f\n' % (i, isp, ity, 1.0 if i == m else 0.0)
    return out

def check():
    at = atoms(); cnt = {}
    for e, p in at: cnt[e] = cnt.get(e, 0) + 1
    assert cnt == {'Fe': 4, 'S': 12, 'P': 4}, cnt
    L = cell(); fe = [p for e, p in at if e == 'Fe']
    dmin = {}
    for e1, p1 in at:
        for e2, p2 in at:
            for n in np.array(np.meshgrid([-1, 0, 1], [-1, 0, 1], [-1, 0, 1])).T.reshape(-1, 3):
                d = np.linalg.norm((p2 + n - p1) @ L)
                if d > 0.1:
                    k = tuple(sorted((e1, e2))); dmin[k] = min(dmin.get(k, 9), d)
    ref = {'zigzag': [-0.5, 1, 1.5], 'FM': [-1.5, -3, -1.5], 'neel': [1.5, -3, 1.5], 'stripy': [0.5, 1, -1.5], 'f3u1d': [0, -1, 0]}
    for c, r in ref.items():
        assert np.allclose(coeffs(c, fe), r), (c, coeffs(c, fe))
    return cnt, {'-'.join(k): round(v, 3) for k, v in dmin.items()}

if __name__ == '__main__':
    cnt, dm = check(); print('atom sayilari', cnt); print('en kisa mesafeler (A)', dm); print('konfig katsayilari = orgu modeli: OK')
    mode = sys.argv[1] if len(sys.argv) > 1 else 'check'
    if mode == 'conv':
        for e in (50, 60, 70, 80, 90):
            for c in ('zigzag', 'FM'): write_pw('conv/ec%d_%s.in' % (e, c), 'ec%d_%s' % (e, c), c, 3.0, e, (6, 4, 6))
        for kk in ((4, 2, 4), (6, 4, 6), (8, 4, 8)):
            for c in ('zigzag', 'FM'): write_pw('conv/k%d%d%d_%s.in' % (kk + (c,)), 'k%d%d%d_%s' % (kk + (c,)), c, 3.0, 70, kk)
        print('conv/ yazildi:', len(os.listdir('conv')), 'girdi')
    elif mode == 'ugap':
        Us = [float(u) for u in sys.argv[2:5]]; ec = float(sys.argv[5]); kk = tuple(int(v) for v in sys.argv[6:9])
        for U in Us: write_pw('ugap/zz_U%.1f.in' % U, 'zzU%.1f' % U, 'zigzag', U, ec, kk)
        print('ugap/ yazildi')
    elif mode == 'orb':
        U = float(sys.argv[2]); ec = float(sys.argv[3]); kk = tuple(int(v) for v in sys.argv[4:7]); ms = [int(v) for v in sys.argv[7:]]
        for m in ms: write_pw('orb_U%.1f/zz_m%d.in' % (U, m), 'zzU%.1fm%d' % (U, m), 'zigzag', U, ec, kk, extra=ns_extra('zigzag', m))
        print('orb_U%.1f/ yazildi' % U, ms)
    elif mode == 'orbu':
        m = int(sys.argv[2]); ec = float(sys.argv[3]); kk = tuple(int(v) for v in sys.argv[4:7]); Us = [float(v) for v in sys.argv[7:]]
        for U in Us: write_pw('orbgap_m%d/zz_U%.2f.in' % (m, U), 'zzU%.2fm%d' % (U, m), 'zigzag', U, ec, kk, extra=ns_extra('zigzag', m))
        print('orbgap_m%d/ yazildi' % m, Us)
    elif mode == 'jmapo':
        U = float(sys.argv[2]); ec = float(sys.argv[3]); kk = tuple(int(v) for v in sys.argv[4:7]); m = int(sys.argv[7]); dd = 'jmapo_U%.2f_m%d' % (U, m)
        for c in ('FM', 'zigzag', 'neel', 'stripy', 'f3u1d'): write_pw('%s/%s.in' % (dd, c), '%sU%.2fm%d' % (c, U, m), c, U, ec, kk, extra=ns_extra(c, m))
        print(dd, 'yazildi')
    elif mode == 'jmap':
        U = float(sys.argv[2]); ec = float(sys.argv[3]); kk = tuple(int(v) for v in sys.argv[4:7]); dd = 'jmap_U%.1f' % U
        for c in ('FM', 'zigzag', 'neel', 'stripy', 'f3u1d'): write_pw('%s/%s.in' % (dd, c), '%s_U%.1f' % (c, U), c, U, ec, kk)
        print(dd, 'yazildi')
