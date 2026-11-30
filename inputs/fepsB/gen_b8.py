"""gen_b8.py - FePS3-B P8: SOC testi. QE 7.5 noncollinear Dudarev DFT+U (U 4.85, ortho-atomic), FR PAW (pseudo_fr), momentler z (c*)
boyunca. Her konfig icin SOC kapali (lspinorb false) ve acik: ayni PP, ayni kod yolu. p8/<cfg>_<nso|so>.in. ASCII-only."""
import sys, os, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gen_inputs as G
FR = {'Fe': 'Fe.rel-pbe-spn-kjpaw_psl.1.0.0.UPF', 'P': 'P.rel-pbe-n-kjpaw_psl.1.0.0.UPF', 'S': 'S.rel-pbe-n-kjpaw_psl.1.0.0.UPF'}
PD = '/arf/scratch/nparan/FePS3/pseudo_fr'
JOBS = {'z': [('zigzag', False), ('zigzag', True)], 'f': [('FM', False), ('FM', True)]}
def make(cfg, so, U=4.85, ec=75.0, kk=(6, 4, 6), dd='p8'):
    pf = '%s_%s' % (cfg, 'so' if so else 'nso'); p = '%s/%s.in' % (dd, pf); G.write_pw(p, pf, cfg, U, ec, kk); t = open(p).read()
    t = re.sub(r"pseudo_dir = '[^']*'", "pseudo_dir = '%s'" % PD, t); t = re.sub(r'(tprnfor|tstress) = \.true\.', r'\1 = .false.', t)
    n = len(re.findall(r'starting_magnetization\(\d\)', t))
    ang = ''.join('  angle1(%d) = 0.0\n  angle2(%d) = 0.0\n' % (i + 1, i + 1) for i in range(n))
    t = t.replace('  nspin = 2\n', '  noncolin = .true.\n  lspinorb = .%s.\n' % ('true' if so else 'false') + ang)
    t = re.sub(r'^(Fe1|Fe2|P|S)(\s+[\d.]+\s+)\S+\.UPF$', lambda m: m.group(1) + m.group(2) + FR[m.group(1).rstrip('12')], t, flags=re.M)
    t = t.replace('  mixing_beta = 0.3\n', '  mixing_beta = 0.2\n')
    assert t.count('.rel-pbe') == n and 'nspin' not in t and PD in t and 'noncolin' in t and 'mixing_beta = 0.2' in t, p
    open(p, 'w').write(t); print(p, 'SOC', so, 'tur', n); return pf
if __name__ == '__main__':
    print(' '.join(make(c, s) for c, s in JOBS[sys.argv[1]]))
