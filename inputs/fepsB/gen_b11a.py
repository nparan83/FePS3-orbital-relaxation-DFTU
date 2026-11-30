"""gen_b11a.py - FePS3-B P11a: SOC on kosulu, PseudoDojo FR NC (v0.4 PBE standard). zigzag, U 4.85, k 4x3x4, ecut 90/360 Ry,
electron_maxstep 15, beta 0.2, momentler z. n0 noncollinear SOC yok (FR->SR ortalama) U ortho-atomic; n1 SOC U yok; n2 SOC U ortho-atomic. ASCII-only."""
import sys, os, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gen_inputs as G
PD = '/arf/scratch/nparan/FePS3/pseudo_nc'
PP = {'Fe': 'Fe-sp_r.upf', 'P': 'P_r.upf', 'S': 'S_r.upf'}
T = {'n0': ('false', 1), 'n1': ('true', 0), 'n2': ('true', 1)}
def make(tag, U=4.85, dd='p11a'):
    so, hub = T[tag]; pf = 'zz_' + tag; p = '%s/%s.in' % (dd, pf); os.makedirs(dd, exist_ok=True)
    G.write_pw(p, pf, 'zigzag', U, 90.0, (4, 3, 4)); t = open(p).read()
    t = re.sub(r"pseudo_dir = '[^']*'", "pseudo_dir = '%s'" % PD, t); t = re.sub(r'(tprnfor|tstress) = \.true\.', r'\1 = .false.', t)
    t = re.sub(r'ecutrho = [\d.]+', 'ecutrho = 360.0', t); n = len(re.findall(r'starting_magnetization\(\d\)', t))
    t = re.sub(r'^(Fe1|Fe2|P|S)(\s+[\d.]+\s+)\S+\.UPF$', lambda m: m.group(1) + m.group(2) + PP[m.group(1).rstrip('12')], t, flags=re.M)
    ang = ''.join('  angle1(%d) = 0.0\n  angle2(%d) = 0.0\n' % (i + 1, i + 1) for i in range(n))
    t = t.replace('  nspin = 2\n', '  noncolin = .true.\n  lspinorb = .%s.\n' % so + ang)
    t = t.replace('  mixing_beta = 0.3\n', '  mixing_beta = 0.2\n').replace('  electron_maxstep = 300\n', '  electron_maxstep = 15\n')
    t = t.split('HUBBARD {ortho-atomic}\n')[0] + ('HUBBARD {ortho-atomic}\nU Fe1-3d %.2f\nU Fe2-3d %.2f\n' % (U, U) if hub else '')
    assert 'electron_maxstep = 15' in t and PD in t and 'ecutrho = 360.0' in t and t.count('_r.upf') == n and 'nspin' not in t, p
    open(p, 'w').write(t); print(p, 'lspinorb', so, 'U', hub); return pf
if __name__ == '__main__':
    print(' '.join(make(k) for k in sys.argv[1:]))
