"""gen_b11b.py - FePS3-B P11b: SOC etkisi, U 4.85, k 6x4x6, ecut 90/360, PseudoDojo v0.4 NC (SR ve FR ayni uretim girdisi).
col: kolinear SR NC (pseudo_nc_sr), orbital kontrollu P9 seti (6 hesap) -> p11b_col/. s1/s2: noncollinear FR NC (pseudo_nc), lspinorb,
momentler z, orbital kontrolu yok; s1 atomic+random, s2 random baslangic; zigzag, neel, FM -> p11b_soc/. ASCII-only."""
import sys, os, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gen_b6 import make
from gen_b9 import CF
SR = ('/arf/scratch/nparan/FePS3/pseudo_nc_sr', {'Fe': 'Fe.upf', 'P': 'P.upf', 'S': 'S.upf'})
FR = ('/arf/scratch/nparan/FePS3/pseudo_nc', {'Fe': 'Fe-sp_r.upf', 'P': 'P_r.upf', 'S': 'S_r.upf'})
SOC = [('zigzag', 'A', '2222'), ('neel', 'X', '2332'), ('FM', 'X', '2332')]
def fix(t, pp):
    t = re.sub(r"pseudo_dir = '[^']*'", "pseudo_dir = '%s'" % pp[0], t); t = re.sub(r'ecutrho = [\d.]+', 'ecutrho = 360.0', t)
    t = re.sub(r'(tprnfor|tstress) = \.true\.', r'\1 = .false.', t)
    t = re.sub(r'^(Fe\d|P|S)(\s+[\d.]+\s+)\S+$', lambda m: m.group(1) + m.group(2) + pp[1][re.sub(r'\d', '', m.group(1))], t, flags=re.M)
    assert t.count('.upf') == 6 and 'ecutrho = 360.0' in t and pp[0] in t; return t
def col():
    out = []
    for c, f, m in CF:
        pf = make(c, f, m, U=4.85, ec=90.0, dd='p11b_col'); p = 'p11b_col/%s.in' % pf
        t = fix(open(p).read(), SR); assert 'nspin = 2' in t and t.count('starting_ns_eigenvalue') == 20; open(p, 'w').write(t); out.append('p11b_col/' + pf)
    return out
def soc(st):
    out = []
    for c, f, m in SOC:
        pf = make(c, f, m, U=4.85, ec=90.0, dd='p11b_soc'); p = 'p11b_soc/%s.in' % pf; t = fix(open(p).read(), FR); os.remove(p)
        t = re.sub(r'  starting_ns_eigenvalue\([^)]*\) = [\d.]+\n', '', t)
        ang = ''.join('  angle1(%d) = 0.0\n  angle2(%d) = 0.0\n' % (i, i) for i in range(1, 7))
        t = t.replace('  nspin = 2\n', '  noncolin = .true.\n  lspinorb = .true.\n' + ang).replace('  mixing_beta = 0.3\n', '  mixing_beta = 0.2\n')
        if st == 's2': t = t.replace('  mixing_beta = 0.2\n', "  mixing_beta = 0.2\n  startingwfc = 'random'\n")
        q = '%s_%s' % (c, st); t = t.replace("prefix = '%s'" % pf, "prefix = '%s'" % q)
        assert 'nspin' not in t and 'starting_ns' not in t and t.count('angle1') == 6 and "prefix = '%s'" % q in t and ('random' in t) == (st == 's2')
        open('p11b_soc/%s.in' % q, 'w').write(t); print('p11b_soc/%s.in' % q, 'SOC', st); out.append('p11b_soc/' + q)
    return out
if __name__ == '__main__':
    print(' '.join(col() if sys.argv[1] == 'col' else soc(sys.argv[1])))
