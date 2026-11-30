# diag_gap.py - metal mi yalitkan mi? Kesirli isgal + Fermi duzeyini kesen bantlar, spin ayrik. ASCII-only, 0 maliyet.
# Neden: read_conv.gap() 0.01<f<0.99 durumlari disarida birakir; metalde de ~0.2-0.3 eV sahte "gap" verebilir.
import sys, glob
import xml.etree.ElementTree as ET
HA = 27.211386245988

def diag(xmlf):
    r = ET.parse(xmlf).getroot(); bs = next(r.iter('band_structure'))
    lsda = bs.findtext('lsda', 'false').strip() == 'true'
    nup = int(bs.findtext('nbnd_up') or bs.findtext('nbnd')); ef = float(bs.findtext('fermi_energy')) * HA
    E = {0: [], 1: []}; F = {0: [], 1: []}; W = []
    for ks in bs.iter('ks_energies'):
        W.append(float(ks.find('k_point').get('weight')))
        ev = [float(v) * HA for v in ks.find('eigenvalues').text.split()]; oc = [float(v) for v in ks.find('occupations').text.split()]
        sp = [(0, slice(0, nup)), (1, slice(nup, None))] if lsda else [(0, slice(None))]
        for s, sl in sp: E[s].append(ev[sl]); F[s].append(oc[sl])
    wn = [w / sum(W) for w in W]
    print('  E_F = %.4f eV, lsda %s, nk %d' % (ef, lsda, len(W)))
    for s in E:
        if not E[s]: continue
        nb = len(E[s][0]); frac = sum(wn[k] * min(f, 1 - f) for k in range(len(W)) for f in F[s][k] if 0.01 < f < 0.99)
        cross = [b for b in range(nb) if min(E[s][k][b] for k in range(len(W))) < ef < max(E[s][k][b] for k in range(len(W)))]
        vbm = max(e for k in range(len(W)) for e in E[s][k] if e < ef); cbm = min(e for k in range(len(W)) for e in E[s][k] if e > ef)
        print('  spin %s: E_F-kesen bant %d %s | kesirli isgal (k-agirlikli) %.4f | VBM %.3f CBM %.3f (E_F referans) -> %s'
              % ('up' if s == 0 else 'dn', len(cross), cross[:6], frac, vbm - ef, cbm - ef,
                 'METAL' if cross else ('METAL? E_F duz banda kilitli (kesirli isgal)' if frac > 0.01 else 'yalitkan, gap %.3f eV' % (cbm - vbm))))

if __name__ == '__main__':
    fs = sys.argv[1:] or sorted(glob.glob('ugap/out_*/*.save/data-file-schema.xml'))
    assert fs, 'XML yok (K7)'
    for f in fs: print(f); diag(f)
