"""gen_b2.py - FePS3-B P2. u: p2/ 20 atom zigzag U 5.10, aile m2 (A) ve m3 (B), smearing + hp.x girdisi (oz-tutarlilik turu).
fx D PF: D/PF.in + D/PF.out -> D/PF_fx.in (fixed, tot_mag 0, dosyadan devam) + hp girdisi. nscf D PF: D/PF_fx.in -> D/PF_nscf.in
(nosym, 6x4x6 tam kafes, kristal listesi) + D/PF.proj.in (projwfc). ASCII-only."""
import sys, os, re, shutil
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gen_inputs as G
NS = re.compile(r'  starting_ns_eigenvalue\([^\n]*\n')
HP = "&inputhp\n  prefix = '%s'\n  outdir = './out_%s'\n  nq1 = 1\n  nq2 = 1\n  nq3 = 1\n  conv_thr_chi = 1.0d-5\n  iverbosity = 2\n/\n"
def fx(d, pf):
    t = open('%s/%s.in' % (d, pf)).read(); nb = int(re.search(r'number of Kohn-Sham states=\s*(\d+)', open('%s/%s.out' % (d, pf)).read()).group(1))
    t = t.replace("  occupations = 'smearing'\n  smearing = 'gaussian'\n  degauss = 0.005\n", "  occupations = 'fixed'\n  tot_magnetization = 0\n  nbnd = %d\n" % nb)
    t = NS.sub('', t).replace('  electron_maxstep = 300\n', "  electron_maxstep = 300\n  startingpot = 'file'\n  startingwfc = 'file'\n")
    assert "occupations = 'fixed'" in t and 'starting_ns' not in t; open('%s/%s_fx.in' % (d, pf), 'w').write(t)
    pre = re.search(r"prefix = '([^']+)'", t).group(1); open('%s/%s_fx.hp.in' % (d, pf), 'w').write(HP % (pre, pre)); print(d, pf + '_fx nbnd', nb)
def nscf(d, pf, k=(6, 4, 6)):
    t = open('%s/%s_fx.in' % (d, pf)).read().replace("calculation = 'scf'", "calculation = 'nscf'")
    t = re.sub(r"  (tprnfor|tstress) = \.true\.\n|  startingpot = 'file'\n|  startingwfc = 'file'\n", '', t).replace('  nspin = 2\n', '  nspin = 2\n  nosym = .true.\n  noinv = .true.\n')
    kl = ['%12.8f %12.8f %12.8f %14.6e' % (i / k[0], j / k[1], l / k[2], 1.0 / (k[0] * k[1] * k[2])) for i in range(k[0]) for j in range(k[1]) for l in range(k[2])]
    t = re.sub(r'K_POINTS automatic\n[^\n]*\n', 'K_POINTS crystal\n%d\n%s\n' % (len(kl), '\n'.join(kl)), t)
    assert "'nscf'" in t and 'nosym' in t and 'startingpot' not in t and t.count('e-03') + t.count('e-02') >= len(kl)
    open('%s/%s_nscf.in' % (d, pf), 'w').write(t); pre = re.search(r"prefix = '([^']+)'", t).group(1)
    open('%s/%s.proj.in' % (d, pf), 'w').write("&projwfc\n  prefix = '%s'\n  outdir = './out_%s'\n  filpdos = '%s'\n  DeltaE = 0.05\n  degauss = 0.01\n/\n" % (pre, pre, pf))
    print(d, pf + '_nscf', len(kl), 'k noktasi')
if __name__ == '__main__':
    a = sys.argv[1:]
    if a[0] == 'u':
        os.makedirs('p2', exist_ok=True)
        for m in (2, 3):
            pf = 'zzU5.10m%d' % m; G.write_pw('p2/%s.in' % pf, pf, 'zigzag', 5.10, 70.0, (6, 4, 6), extra=G.ns_extra('zigzag', m)); print('p2', pf)
    elif a[0] == 'fx': fx(a[1], a[2])
    elif a[0] == 'nscf': nscf(a[1], a[2])
