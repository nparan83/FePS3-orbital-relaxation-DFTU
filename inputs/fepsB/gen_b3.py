"""gen_b3.py - FePS3-B P3. u U: p3/ 20 atom zigzag U, aile m2 (A) ve m3 (B), smearing girdisi (sonra gen_b2 fx/nscf).
w D PF: D/PF_nscf.in + nscf XML -> Wannier90 (Fe d + S p, 56 WF/spin, up/dn), pw2wannier90 girdileri, POSCAR, E_F (orta bosluk).
Pencereler XML'den: dis [E_F-8, E_F+4] (k basina >= 56 bant), froz [E_F-6, ust] (k basina <= 56; ust 3.0'dan asagi). ASCII-only."""
import sys, os, re, glob
import xml.etree.ElementTree as ET
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gen_inputs as G
HA = 27.211386245988; NW = 56
def u(U):
    os.makedirs('p3', exist_ok=True)
    for m in (2, 3):
        pf = 'zzU%.2fm%d' % (U, m); G.write_pw('p3/%s.in' % pf, pf, 'zigzag', U, 70.0, (6, 4, 6), extra=G.ns_extra('zigzag', m)); print('p3', pf)
def w(d, pf, k=(6, 4, 6)):
    t = open('%s/%s_nscf.in' % (d, pf)).read(); o = open('%s/%s_nscf.out' % (d, pf)).read()
    ho, lu = [float(v) for v in re.findall(r'highest occupied, lowest unoccupied level \(ev\):\s+([-\d.]+)\s+([-\d.]+)', o)[-1]]; ef = 0.5 * (ho + lu)
    bs = next(ET.parse('%s/out_%s/%s.save/data-file-schema.xml' % (d, pf, pf)).getroot().iter('band_structure')); nu = int(bs.findtext('nbnd_up'))
    ev = np.array([[float(v) * HA for v in x.find('eigenvalues').text.split()] for x in bs.iter('ks_energies')])
    E = np.concatenate([ev[:, :nu], ev[:, nu:]]) - ho
    nlow = int((E.max(0) < -8.5).sum()); assert (E[:, :nlow] < -8.0).all() and ((E > -8) & (E < 4)).sum(1).min() >= NW
    top = 3.0
    while ((E > -6) & (E < top)).sum(1).max() > NW: top -= 0.25
    pos = re.search(r'ATOMIC_POSITIONS crystal\n(.*?)K_POINTS', t, re.S).group(1).strip().splitlines(); L = G.cell()
    kl = ['%12.8f %12.8f %12.8f' % (i / k[0], j / k[1], l / k[2]) for i in range(k[0]) for j in range(k[1]) for l in range(k[2])]
    for s, sc in (('up', 'up'), ('dn', 'down')):
        sd = 'w_%s_%s' % (pf, s)
        win = ('num_wann = %d\nnum_bands = %d\nexclude_bands = 1-%d\nnum_iter = 300\ndis_num_iter = 800\nguiding_centres = .true.\nwrite_hr = .true.\nwrite_xyz = .true.\n'
               'translate_home_cell = .false.\ndis_win_min = %.4f\ndis_win_max = %.4f\ndis_froz_min = %.4f\ndis_froz_max = %.4f\n') % (
               NW, nu - nlow, nlow, ho - 8.0, ho + 4.0, ho - 6.0, ho + top)
        win += 'begin projections\nFe1:d\nFe2:d\nS:p\nend projections\nbegin unit_cell_cart\nang\n' + ''.join('%14.8f %14.8f %14.8f\n' % tuple(v) for v in L) + 'end unit_cell_cart\n'
        win += 'begin atoms_frac\n' + '\n'.join(pos) + '\nend atoms_frac\nmp_grid = %d %d %d\nbegin kpoints\n%s\nend kpoints\n' % (k + ('\n'.join(kl),))
        open('%s/%s.win' % (d, sd), 'w').write(win)
        open('%s/%s.p2w.in' % (d, sd), 'w').write("&inputpp\n  outdir = './out_%s'\n  prefix = '%s'\n  seedname = '%s'\n  spin_component = '%s'\n  write_mmn = .true.\n  write_amn = .true.\n  write_unk = .false.\n/\n" % (pf, pf, sd, sc))
    el = [p.split()[0].rstrip('0123456789') for p in pos]; sp = ['Fe', 'P', 'S']
    po = 'FePS3\n1.0\n' + ''.join('%14.8f %14.8f %14.8f\n' % tuple(v) for v in L) + ' '.join(sp) + '\n' + ' '.join(str(el.count(x)) for x in sp) + '\nDirect\n'
    po += ''.join(' '.join(p.split()[1:4]) + '\n' for x in sp for p in pos if p.split()[0].rstrip('0123456789') == x)
    open('%s/w_%s.vasp' % (d, pf), 'w').write(po); open('%s/w_%s.ef' % (d, pf), 'w').write('%.4f\n' % ef)
    print(d, pf, 'E_F(orta) %.4f HOMO %.4f LUMO %.4f exclude 1-%d num_bands %d froz ust +%.2f' % (ef, ho, lu, nlow, nu - nlow, top))
if __name__ == '__main__':
    a = sys.argv[1:]
    if a[0] == 'u': u(float(a[1]))
    elif a[0] == 'w': w(a[1], a[2])
