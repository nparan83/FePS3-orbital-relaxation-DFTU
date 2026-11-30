# read_orb.py v2 - orbital kontrollu kosular: E, iterasyon, Fe momentleri, metal/yalitkan + gap (XML), azinlik orbitali (Hubbard ns,
# QE 7.2 bicimi), referans duruma ortusme, istege bagli U0 (deneysel gap) ara degeri. ASCII-only.
# Kullanim: python3 read_orb.py KLASOR [--ref KLASOR/DOSYA_uzantisiz] [--u0 1.23]
import os, re, glob, sys
import xml.etree.ElementTree as ET
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from read_conv import read_out
RYMEV = 13605.693122994; HA = 27.211386245988
LAB = ['z2', 'xz', 'yz', 'x2-y2', 'xy']   # QE l=2 gercek kuresel harmonik sirasi; kartezyen hucre ekseni (z dik katmana)

def gap_xml(p):
    pf = re.search(r"prefix\s*=\s*'([^']+)'", open(p + '.in').read()).group(1)
    x = glob.glob('%s/out_%s/%s.save/data-file-schema.xml' % (os.path.dirname(p), pf, pf))
    if not x: return None, 'XML yok'
    bs = next(ET.parse(x[0]).getroot().iter('band_structure')); ef = float(bs.findtext('fermi_energy')) * HA
    ev, oc = [], []
    for ks in bs.iter('ks_energies'):
        ev += [float(v) * HA for v in ks.find('eigenvalues').text.split()]; oc += [float(v) for v in ks.find('occupations').text.split()]
    if any(0.01 < f < 0.99 for f in oc): return None, 'METAL (kesirli isgal)'
    return min(e for e in ev if e > ef) - max(e for e in ev if e < ef), 'yalitkan'

def u_of(p):
    m = re.search(r'U Fe1-3d\s+([\d.]+)', open(p + '.in').read()); return float(m.group(1)) if m else None

def minority(t):
    """Son ns blogu: her Fe icin (moment, azinlik en buyuk ozdeger, ozvektor)."""
    L = t.splitlines(); idx = [i for i, l in enumerate(L) if re.search(r'Tr\[ns\(\s*\d+\)\]', l)][-4:]; out = []
    for i in idx:
        mm = re.search(r'magnetic moment for atom\s+\d+\s*=\s*([-\d.]+)', L[i + 1]); mom = float(mm.group(1)) if mm else 0.0
        sp = {}
        for j in range(i + 1, min(i + 40, len(L))):
            if re.search(r'Tr\[ns\(|ATOM\s+\d', L[j]): break
            s = re.match(r'\s*SPIN\s+(\d)', L[j])
            if s:
                try:
                    k = int(s.group(1)); evl = [float(v) for v in L[j + 2].split()]
                    vec = [[float(v) for v in L[j + 4 + r].split()] for r in range(5)]
                    if len(evl) == 5 and all(len(x) == 5 for x in vec): sp[k] = (evl, vec)
                except (IndexError, ValueError): pass
        ms = 2 if mom > 0 else 1
        if ms not in sp: out.append(None); continue
        evl, vec = sp[ms]; c = max(range(5), key=lambda q: evl[q])
        out.append((mom, evl[c], [vec[r][c] for r in range(5)]))
    return out

def show(p, ref=None):
    t = open(p + '.out').read(); r = read_out(p + '.out'); it = re.findall(r'convergence has been achieved in\s+(\d+)', t)
    g, kind = gap_xml(p); mn = minority(t)
    print('%-22s U %s  DONE %s  iter %3s  E %s Ry  m_Fe %s  -> %s%s' % (p, u_of(p), 'ok' if r['done'] else 'YOK', it[-1] if it else '-',
          '%.6f' % r['E'] if r['E'] else '-', ' '.join('%+.2f' % v for v in r['mFe']), kind, ', gap %.3f eV' % g if g is not None else ''))
    if mn and mn[0]:
        mom, lam, v = mn[0]
        print('    Fe1 azinlik: ozdeger %.3f, agirlik %s' % (lam, ' '.join('%s %.2f' % (LAB[q], v[q] ** 2) for q in range(5))))
    if ref and mn and all(mn) and all(ref):
        ov = [abs(sum(a * b for a, b in zip(x[2], y[2]))) for x, y in zip(mn, ref)]
        same = min(ov) > 0.95
        print('    referansa ortusme (4 Fe, en kucuk) %.3f -> %s' % (min(ov), 'AYNI durum' if same else 'FARKLI durum (U0 hesabina girmez)'))
    else: same = ref is None
    return u_of(p), g, r['E'], same

if __name__ == '__main__':
    a = sys.argv[1:]; d = a[0]
    refp = a[a.index('--ref') + 1] if '--ref' in a else None; u0 = float(a[a.index('--u0') + 1]) if '--u0' in a else None
    ref = minority(open(refp + '.out').read()) if refp else None
    pts = []
    if refp: print('referans:'); pts.append(show(refp, ref)); print('-' * 100)
    for f in sorted(glob.glob(d + '/*.out')):
        if os.path.exists(f[:-4] + '.in'): pts.append(show(f[:-4], ref))
    if u0:
        pts = sorted((U, g) for U, g, E, s in pts if s and U is not None and g is not None)
        print('gap(U):', '  '.join('U %.1f: %.3f' % q for q in pts))
        br = [(a1, b1) for a1, b1 in zip(pts, pts[1:]) if (a1[1] - u0) * (b1[1] - u0) <= 0]
        if br:
            (U1, g1), (U2, g2) = br[0]; print('U0 (gap = %.2f eV, dogrusal ara deger) = %.2f eV' % (u0, U1 + (u0 - g1) * (U2 - U1) / (g2 - g1)))
        else: print('U0 araligin DISINDA -> DUR, sor')
