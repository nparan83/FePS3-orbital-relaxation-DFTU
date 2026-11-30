"""gen_b11c.py - FePS3-B P11c: SOC kapi testi, QE 7.2. zigzag, 2 Fe turu (Fe1 yukari, Fe2 asagi; P11a gibi), U 4.85 ortho-atomic,
k 4x3x4, conv_thr 1e-8, momentler z. cc kolinear SR PAW; nc noncollinear SOC yok SR PAW; so SOC FR PAW (Fe.rel 0.2.1, P/S.rel 1.0.0),
70/560; sn SOC FR NC PseudoDojo 90/360 (yalniz so bozuksa). MAXSEC ortam degiskeni so/sn'ye max_seconds yazar. ASCII-only."""
import sys, os, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gen_inputs as G
B = '/arf/scratch/nparan/FePS3/'
PPS = {'so': (B + 'pseudo_rel021', {'Fe': 'Fe.rel-pbe-spn-kjpaw_psl.0.2.1.UPF', 'P': 'P.rel-pbe-n-kjpaw_psl.1.0.0.UPF', 'S': 'S.rel-pbe-n-kjpaw_psl.1.0.0.UPF'}),
       'sn': (B + 'pseudo_nc', {'Fe': 'Fe-sp_r.upf', 'P': 'P_r.upf', 'S': 'S_r.upf'})}
T = {'cc': (0, 0, 70.0, 560.0), 'nc': (1, 0, 70.0, 560.0), 'so': (1, 1, 70.0, 560.0), 'sn': (1, 1, 90.0, 360.0)}
def make(tag, U=4.85, dd='p11c'):
    nc, so, ec, er = T[tag]; pf = 'g_' + tag; p = '%s/%s.in' % (dd, pf); os.makedirs(dd, exist_ok=True)
    G.write_pw(p, pf, 'zigzag', U, ec, (4, 3, 4)); t = open(p).read(); n = len(re.findall(r'starting_magnetization\(\d\)', t))
    t = re.sub(r'(tprnfor|tstress) = \.true\.', r'\1 = .false.', t); t = re.sub(r'ecutrho = [\d.]+', 'ecutrho = %.1f' % er, t)
    if so:
        d, pp = PPS[tag]; t = re.sub(r"pseudo_dir = '[^']*'", "pseudo_dir = '%s'" % d, t)
        t = re.sub(r'^(Fe1|Fe2|P|S)(\s+[\d.]+\s+)\S+\.UPF$', lambda m: m.group(1) + m.group(2) + pp[m.group(1).rstrip('12')], t, flags=re.M)
        if os.environ.get('MAXSEC'): t = t.replace('&CONTROL\n', '&CONTROL\n  max_seconds = %d\n' % int(os.environ['MAXSEC']), 1)
    if nc:
        ang = ''.join('  angle1(%d) = 0.0\n  angle2(%d) = 0.0\n' % (i + 1, i + 1) for i in range(n))
        t = t.replace('  nspin = 2\n', '  noncolin = .true.\n  lspinorb = .%s.\n' % ('true' if so else 'false') + ang).replace('  mixing_beta = 0.3\n', '  mixing_beta = 0.2\n')
    assert ('ecutrho = %.1f' % er) in t and ('noncolin' in t) == bool(nc) and ('nspin' in t) == (not nc), p
    assert (t.count('rel-pbe') + t.count('_r.upf')) == (n if so else 0) and t.count('kjpaw_psl.0.2.1') == (0 if tag == 'sn' else 2), p
    open(p, 'w').write(t); print(p, 'noncolin', nc, 'SOC', so); return pf
if __name__ == '__main__':
    print(' '.join(make(k) for k in sys.argv[1:]))
