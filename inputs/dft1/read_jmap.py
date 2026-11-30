"""read_jmap.py - orbital kontrollu J esleme (jmapo_U*_m*/): her konfig icin E, DONE, Fe moment isaretleri (beklenen desen),
metal/yalitkan + gap, referans orbital duruma ortusme; gecerli konfiglerden en kucuk kareler J1, J2, J3 (+E0) ve artik. ASCII-only.
Konvansiyon: H = -sum_<ij> J_ij S_i.S_j, her bag bir kez, |S| = 2 (S^2 = 4); J > 0 FM. E/Fe = E0 + S^2 * sum_k c_k J_k (gen_inputs.coeffs).
Kullanim: python3 read_jmap.py jmapo_U3.00_m4 [jmapo_U3.50_m4 ...] --ref orb_U3.0/zz_m4"""
import os, sys, csv
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from read_conv import read_out
from read_orb import gap_xml, minority, u_of
import gen_inputs as G
RYMEV = 13605.693122994; S2 = 4.0; CFG = ('FM', 'zigzag', 'neel', 'stripy', 'f3u1d')

def one(d, ref, fe):
    rows = []
    for c in CFG:
        p = '%s/%s' % (d, c)
        if not os.path.exists(p + '.out'): print('  %-7s cikti YOK' % c); continue
        r = read_out(p + '.out'); g, kind = gap_xml(p); mn = minority(open(p + '.out').read())
        exp = G.fe_spins(c, fe); sgn = [1 if v > 0 else -1 for v in r['mFe']]
        ok_s = len(sgn) == 4 and sgn == exp
        ov = min(abs(float(np.dot(x[2], y[2]))) for x, y in zip(mn, ref)) if (mn and ref and all(mn) and all(ref)) else float('nan')
        ok = bool(r['done'] and r['E'] and ok_s and kind == 'yalitkan' and ov > 0.95)
        print('  %-7s DONE %-3s E %14s  m_Fe %-23s desen %-3s %-22s ortusme %.3f -> %s' % (c, 'ok' if r['done'] else 'YOK',
              '%.6f' % r['E'] if r['E'] else '-', ' '.join('%+.2f' % v for v in r['mFe']), 'ok' if ok_s else 'YOK',
              kind + (' %.3f eV' % g if g is not None else ''), ov, 'GECERLI' if ok else 'DISLANDI'))
        rows.append((c, r['E'], ok, g))
    return rows

def fit(rows, fe):
    v = [(c, E) for c, E, ok, g in rows if ok]
    if len(v) < 4: print('  gecerli konfig %d < 4 -> J COZULEMEZ (DUR, sor)' % len(v)); return None
    A = np.array([[1.0] + list(S2 * G.coeffs(c, fe)) for c, E in v]); Emev = np.array([E * RYMEV / 4 for c, E in v])
    x, *_ = np.linalg.lstsq(A, Emev, rcond=None); res = Emev - A @ x
    print('  J1 = %+.3f  J2 = %+.3f  J3 = %+.3f meV  (J2/J1 = %+.3f, J3/J1 = %+.3f; %d konfig, serbestlik %d)' % (x[1], x[2], x[3],
          x[2] / x[1], x[3] / x[1], len(v), len(v) - 4))
    print('  artik (meV/Fe): ' + '  '.join('%s %+.3f' % (c, e) for (c, E), e in zip(v, res)) + '   RMS %.3f' % np.sqrt(np.mean(res ** 2)))
    print('  dE(konfig - zigzag) meV/Fe: ' + '  '.join('%s %+.2f' % (c, (E - dict(v).get('zigzag', E)) * RYMEV / 4) for c, E in v))
    return x, float(np.sqrt(np.mean(res ** 2))), len(v)

if __name__ == '__main__':
    a = sys.argv[1:]; refp = a[a.index('--ref') + 1]; dirs = [x for x in a if x.startswith('jmapo')]
    ref = minority(open(refp + '.out').read()); fe = [p for e, p in G.atoms() if e == 'Fe']; out = []
    for d in dirs:
        U = u_of('%s/zigzag' % d) if os.path.exists('%s/zigzag.in' % d) else None
        print('=' * 110); print('%s  (U = %s eV)' % (d, U)); rows = one(d, ref, fe); f = fit(rows, fe)
        if f: x, rms, n = f; out.append([d, U, round(x[1], 4), round(x[2], 4), round(x[3], 4), round(rms, 4), n])
    with open('jmap_ozet.csv', 'w', newline='') as fh:
        w = csv.writer(fh); w.writerow(['klasor', 'U_eV', 'J1_meV', 'J2_meV', 'J3_meV', 'RMS_meV_Fe', 'n_konfig']); w.writerows(out)
    print('yazildi: jmap_ozet.csv (%d satir)' % len(out))
