"""gen_b8d.py - FePS3-B P8d: P8 SOC iraksama teshisi. zigzag, k 4x3x4, electron_maxstep 15, U 4.85; her test tek etken degistirir:
d1 SOC FR U yok; d2 SOC FR U atomic; d3 SOC FR U ortho-atomic nosym; d4 noncollinear SOC yok SR psl1.0.0; d5 kolinear SR psl1.0.0. ASCII-only."""
import sys, os, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gen_inputs as G
PD = '/arf/scratch/nparan/FePS3/pseudo_fr'
FR = {'Fe': 'Fe.rel-pbe-spn-kjpaw_psl.1.0.0.UPF', 'P': 'P.rel-pbe-n-kjpaw_psl.1.0.0.UPF', 'S': 'S.rel-pbe-n-kjpaw_psl.1.0.0.UPF'}
SR = {'Fe': 'Fe.pbe-spn-kjpaw_psl.1.0.0.UPF', 'P': 'P.pbe-n-kjpaw_psl.1.0.0.UPF', 'S': 'S.pbe-n-kjpaw_psl.1.0.0.UPF'}
T = {'d1': ('so', 'none', 0), 'd2': ('so', 'atomic', 0), 'd3': ('so', 'ortho-atomic', 1), 'd4': ('nc', 'ortho-atomic', 0), 'd5': ('col', 'ortho-atomic', 0)}
def make(tag, U=4.85, dd='p8d'):
    mode, proj, nosym = T[tag]; pf = 'zz_' + tag; p = '%s/%s.in' % (dd, pf); G.write_pw(p, pf, 'zigzag', U, 75.0, (4, 3, 4)); t = open(p).read()
    t = re.sub(r"pseudo_dir = '[^']*'", "pseudo_dir = '%s'" % PD, t); t = re.sub(r'(tprnfor|tstress) = \.true\.', r'\1 = .false.', t)
    n = len(re.findall(r'starting_magnetization\(\d\)', t)); pp = SR if mode in ('nc', 'col') else FR
    t = re.sub(r'^(Fe1|Fe2|P|S)(\s+[\d.]+\s+)\S+\.UPF$', lambda m: m.group(1) + m.group(2) + pp[m.group(1).rstrip('12')], t, flags=re.M)
    if mode != 'col':
        ang = ''.join('  angle1(%d) = 0.0\n  angle2(%d) = 0.0\n' % (i + 1, i + 1) for i in range(n))
        t = t.replace('  nspin = 2\n', '  noncolin = .true.\n  lspinorb = .%s.\n' % ('true' if mode == 'so' else 'false') + ang + ('  nosym = .true.\n' if nosym else ''))
    t = t.replace('  mixing_beta = 0.3\n', '  mixing_beta = 0.2\n').replace('  electron_maxstep = 300\n', '  electron_maxstep = 15\n')
    t = t.split('HUBBARD {ortho-atomic}\n')[0] + ('' if proj == 'none' else 'HUBBARD {%s}\nU Fe1-3d %.2f\nU Fe2-3d %.2f\n' % (proj, U, U))
    assert 'electron_maxstep = 15' in t and PD in t and t.count('kjpaw_psl.1.0.0') == n, p
    open(p, 'w').write(t); print(p, mode, proj, 'nosym', nosym); return pf
if __name__ == '__main__':
    print(' '.join(make(k) for k in sys.argv[1:]))
