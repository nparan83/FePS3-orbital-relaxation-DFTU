"""gen_b5.py - FePS3-B P5: 84 WF/spin (Fe d, S s+p, P s+p; tum S/P degerlik kabugu). n D PF NB: D/PF_nscf.in nbnd -> NB
(eski girdi/cikti PF_nscf94.*). w D PF: XML'den pencereler: semicore (max < HOMO-30) disarida; dis_win_min = froz_min = HOMO-20;
froz_max = min_k E[nlow+84] - 0.01 (k basina <= 84); dis_win_max = max_k E[nlow+87] + 0.01 (k basina >= 88). Seed x_PF_up/dn. ASCII-only."""
import sys, os, re
import xml.etree.ElementTree as ET
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gen_inputs as G
HA = 27.211386245988; NW = 84
def n(d, pf, nb):
    p = '%s/%s_nscf' % (d, pf)
    for x in ('.in', '.out'):
        if os.path.exists(p + x) and not os.path.exists(p + '94' + x): os.replace(p + x, p + '94' + x)
    t = open(p + '94.in').read(); assert re.search(r'nbnd = \d+', t); open(p + '.in', 'w').write(re.sub(r'nbnd = \d+', 'nbnd = %d' % nb, t)); print(d, pf, 'nscf nbnd', nb)
def w(d, pf, k=(6, 4, 6)):
    t = open('%s/%s_nscf.in' % (d, pf)).read(); o = open('%s/%s_nscf.out' % (d, pf)).read()
    ho, lu = [float(v) for v in re.findall(r'highest occupied, lowest unoccupied level \(ev\):\s+([-\d.]+)\s+([-\d.]+)', o)[-1]]; ef = 0.5 * (ho + lu)
    bs = next(ET.parse('%s/out_%s/%s.save/data-file-schema.xml' % (d, pf, pf)).getroot().iter('band_structure')); nu = int(bs.findtext('nbnd_up'))
    ev = np.array([[float(v) * HA for v in x.find('eigenvalues').text.split()] for x in bs.iter('ks_energies')])
    E = np.concatenate([ev[:, :nu], ev[:, nu:]]) - ho; nlow = int((E.max(0) < -30).sum())
    assert E[:, nlow].min() > -20 and nu - nlow >= NW + 4, (nlow, E[:, nlow].min(), nu)
    fz = E[:, nlow + NW].min() - 0.01; wx = E[:, nlow + NW + 3].max() + 0.01
    pos = re.search(r'ATOMIC_POSITIONS crystal\n(.*?)K_POINTS', t, re.S).group(1).strip().splitlines(); L = G.cell()
    kl = ['%12.8f %12.8f %12.8f' % (i / k[0], j / k[1], l / k[2]) for i in range(k[0]) for j in range(k[1]) for l in range(k[2])]
    for s, sc in (('up', 'up'), ('dn', 'down')):
        sd = 'x_%s_%s' % (pf, s)
        win = ('num_wann = %d\nnum_bands = %d\nexclude_bands = 1-%d\nnum_iter = 1000\ndis_num_iter = 5000\ndis_mix_ratio = 0.5\nguiding_centres = .true.\nwrite_hr = .true.\n'
               'write_xyz = .true.\ntranslate_home_cell = .false.\ndis_win_min = %.4f\ndis_win_max = %.4f\ndis_froz_min = %.4f\ndis_froz_max = %.4f\n') % (
               NW, nu - nlow, nlow, ho - 20.0, ho + wx, ho - 20.0, ho + fz)
        win += 'begin projections\nFe1:d\nFe2:d\nS:s;p\nP:s;p\nend projections\nbegin unit_cell_cart\nang\n' + ''.join('%14.8f %14.8f %14.8f\n' % tuple(v) for v in L) + 'end unit_cell_cart\n'
        win += 'begin atoms_frac\n' + '\n'.join(pos) + '\nend atoms_frac\nmp_grid = %d %d %d\nbegin kpoints\n%s\nend kpoints\n' % (k + ('\n'.join(kl),))
        open('%s/%s.win' % (d, sd), 'w').write(win)
        open('%s/%s.p2w.in' % (d, sd), 'w').write("&inputpp\n  outdir = './out_%s'\n  prefix = '%s'\n  seedname = '%s'\n  spin_component = '%s'\n  write_mmn = .true.\n  write_amn = .true.\n  write_unk = .false.\n/\n" % (pf, pf, sd, sc))
    el = [p.split()[0].rstrip('0123456789') for p in pos]; sp = ['Fe', 'P', 'S']
    po = 'FePS3\n1.0\n' + ''.join('%14.8f %14.8f %14.8f\n' % tuple(v) for v in L) + ' '.join(sp) + '\n' + ' '.join(str(el.count(x)) for x in sp) + '\nDirect\n'
    po += ''.join(' '.join(p.split()[1:4]) + '\n' for x in sp for p in pos if p.split()[0].rstrip('0123456789') == x)
    open('%s/x_%s.vasp' % (d, pf), 'w').write(po); open('%s/x_%s.ef' % (d, pf), 'w').write('%.4f\n' % ef); open('%s/x_%s.emin' % (d, pf), 'w').write('%.2f\n' % (E[:, nlow].min() - 1.0 - (ef - ho)))
    print(d, pf, 'E_F(orta) %.4f HOMO %.4f LUMO %.4f exclude 1-%d num_bands %d froz [-20, +%.2f] dis [-20, +%.2f] en alt bant %.2f emin %.2f' % (ef, ho, lu, nlow, nu - nlow, fz, wx, E[:, nlow].min(), E[:, nlow].min() - 1.0 - (ef - ho)))
if __name__ == '__main__':
    a = sys.argv[1:]
    if a[0] == 'n': n(a[1], a[2], int(a[3]))
    elif a[0] == 'w': w(a[1], a[2])
