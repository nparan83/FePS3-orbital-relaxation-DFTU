"""read_sc.py - 40 atom (2a x b) J esleme: her konfig icin E, JOB DONE, 8 Fe moment isareti, metal/yalitkan + gap, referans orbitale ortusme;
gecerli konfiglerden en kucuk kareler E0, J1a, J1b, J2, J3 (|S| = 2, H = -sum J S.S) + artik; 20 atom ile tutarlilik. ASCII-only.
Kullanim: python3 read_sc.py 2.25 jmapo_U2.25_atom/zigzag jmapo_U2.25_atom   (U, referans kosu, 20 atom klasoru)"""
import sys, os, re, csv
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gen_sc as S
from read_orb import gap_xml
RY = 13605.693122994

def one(p, s, ref):
    t = open(p + '.out').read() if os.path.exists(p + '.out') else ''
    e = re.findall(r'^!\s+total energy\s+=\s+([-\d.]+)\s+Ry', t, re.M); E = float(e[-1]) if e else None
    bl = S.nsblocks(p + '.out', 8)[1] if t else None; g, kind = gap_xml(p) if t else (None, 'cikti yok')
    sg = [1 if b[0] > 0 else -1 for b in bl] if bl else []
    ov = min(abs(float(S.minority(bl[k]) @ S.minority(ref[k % 4]))) for k in range(8)) if bl else 0.0
    ok = bool('JOB DONE' in t and E and tuple(sg) == s and kind == 'yalitkan' and ov > 0.95)
    return E, ok, sg, g, kind, ov

if __name__ == '__main__':
    U = float(sys.argv[1]); ref = S.nsblocks(sys.argv[2] + '.out', 4)[1]; d20 = sys.argv[3]; dd = 'sc_U%.2f' % U; rows = []
    for c, s in S.CFG.items():
        E, ok, sg, g, kind, ov = one('%s/%s' % (dd, c), s, ref); rows.append((c, s, E, ok))
        print('  %-6s E %14s  isaret %-3s %-22s ortusme %.3f -> %s' % (c, '%.6f' % E if E else '-', 'ok' if tuple(sg) == s else 'YOK',
              kind + (' %.3f eV' % g if g is not None else ''), ov, 'GECERLI' if ok else 'DISLANDI'))
    v = [(c, s, E) for c, s, E, ok in rows if ok]
    if len(v) < 5: print('gecerli %d < 5 -> J COZULEMEZ (DUR, sor)' % len(v)); sys.exit()
    A = np.array([[1.0] + list(4.0 * S.coeffs(s)) for c, s, E in v]); b = np.array([E * RY / 8 for c, s, E in v])
    x, *_ = np.linalg.lstsq(A, b, rcond=None); r = b - A @ x
    print('J1a = %+.3f  J1b = %+.3f  J2 = %+.3f  J3 = %+.3f meV  (%d konfig, serbestlik %d)' % (x[1], x[2], x[3], x[4], len(v), len(v) - 5))
    print('artik meV/Fe: ' + '  '.join('%s %+.3f' % (c, e) for (c, s, E), e in zip(v, r)) + '   RMS %.3f' % np.sqrt(np.mean(r ** 2)))
    print('20 atom esdegeri: J1 = J1a = %+.3f, J3_etkin = J3 + (J1b - J1a)/3 = %+.3f' % (x[1], x[4] + (x[2] - x[1]) / 3))
    for c in ('zigzag', 'FM'):
        f = '%s/%s.out' % (d20, c); e20 = re.findall(r'^!\s+total energy\s+=\s+([-\d.]+)', open(f).read(), re.M) if os.path.exists(f) else []
        E40 = dict((c_, E) for c_, s, E, ok in rows)[c]
        if e20 and E40: print('  %s: E40/8 - E20/4 = %+.3f meV/Fe' % (c, (E40 / 8 - float(e20[-1]) / 4) * RY))
    with open('jsc_U%.2f.csv' % U, 'w', newline='') as fh:
        w = csv.writer(fh); w.writerow(['U_eV', 'J1a', 'J1b', 'J2', 'J3', 'RMS_meV_Fe', 'n_konfig']); w.writerow([U] + [round(q, 4) for q in x[1:]] + [round(float(np.sqrt(np.mean(r ** 2))), 4), len(v)])
    print('yazildi: jsc_U%.2f.csv' % U)
