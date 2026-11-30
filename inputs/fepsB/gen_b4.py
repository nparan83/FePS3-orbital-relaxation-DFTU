"""gen_b4.py - FePS3-B P4. w D PF: gen_b3.w + PDOS'tan uyarlanan dis_win_max (bos Fe d agirliginin %95'i + 0.5 eV, en az HOMO+4)
ve TB2J emin = HOMO - 8.5 eV (E_F orta bosluga gore, w_PF.emin). Ayrica en ust hesaplanan bandin HOMO'ya gore en dusuk degeri yazilir. ASCII-only."""
import sys, os, re, glob
import xml.etree.ElementTree as ET
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gen_b3 as W
def w(d, pf):
    W.w(d, pf)
    ho = float(re.findall(r'highest occupied, lowest unoccupied level \(ev\):\s+([-\d.]+)', open('%s/%s_nscf.out' % (d, pf)).read())[-1])
    fs = glob.glob('%s/%s.pdos_atm*(Fe*)_wfc*(d)' % (d, pf)); assert fs, 'Fe d PDOS yok'
    D = 0
    for f in fs:
        x = np.loadtxt(f); E = x[:, 0]; D = D + x[:, 1] + x[:, 2]
    m = (E > ho + 0.1) & (E < ho + 10); c = np.cumsum(D[m]); e95 = E[m][np.searchsorted(c, 0.95 * c[-1])] - ho
    bs = next(ET.parse('%s/out_%s/%s.save/data-file-schema.xml' % (d, pf, pf)).getroot().iter('band_structure')); nu = int(bs.findtext('nbnd_up'))
    ev = np.array([[float(v) * W.HA for v in x.find('eigenvalues').text.split()] for x in bs.iter('ks_energies')])
    top = min(ev[:, nu - 1].min(), ev[:, -1].min()) - ho; wmax = max(4.0, e95 + 0.5); ef = float(open('%s/w_%s.ef' % (d, pf)).read())
    for s in ('up', 'dn'):
        p = '%s/w_%s_%s.win' % (d, pf, s); t = re.sub(r'dis_win_max = [-\d.]+', 'dis_win_max = %.4f' % (ho + wmax), open(p).read()); open(p, 'w').write(t)
    open('%s/w_%s.emin' % (d, pf), 'w').write('%.2f\n' % (ho - 8.5 - ef))
    print(d, pf, 'Fe d bos %%95: HOMO+%.2f -> dis_win_max HOMO+%.2f; en ust bant >= HOMO+%.2f; TB2J emin %.2f' % (e95, wmax, top, ho - 8.5 - ef))
if __name__ == '__main__':
    a = sys.argv[1:]
    if a[0] == 'w': w(a[1], a[2])
