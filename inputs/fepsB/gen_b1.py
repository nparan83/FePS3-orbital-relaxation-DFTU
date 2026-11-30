"""gen_b1.py - FePS3-B P1. (a) p0/ 20 atom A/B: ikinci adim occupations fixed, tot_magnetization 0, ayni outdir'den devam, ns zorlamasi yok,
sonra hp.x (QE HP/example02 iki adim yontemi). (b) p1/ 40 atom zigzag U-ramp: asama 1 U 4.0 m2 (conv 1e-6, 150 iter); asama 2 U 2.25
ayni outdir'den devam, ns zorlamasi yok, beta 0.1 local-TF. Kullanim: python3 gen_b1.py (fepsB/ icinde). ASCII-only."""
import sys, os, re, shutil
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gen_sc as S
NS = re.compile(r'  starting_ns_eigenvalue\([^\n]*\n')
def fixed(pf):
    t = open('p0/%s.in' % pf).read(); o = open('p0/%s.out' % pf).read()
    nb = int(re.search(r'number of Kohn-Sham states=\s*(\d+)', o).group(1))
    t = t.replace("  occupations = 'smearing'\n  smearing = 'gaussian'\n  degauss = 0.005\n", "  occupations = 'fixed'\n  tot_magnetization = 0\n  nbnd = %d\n" % nb)
    t = NS.sub('', t).replace('  electron_maxstep = 300\n', "  electron_maxstep = 300\n  startingpot = 'file'\n  startingwfc = 'file'\n")
    assert "occupations = 'fixed'" in t and 'starting_ns' not in t and "startingwfc = 'file'" in t
    open('p0/%s_fx.in' % pf, 'w').write(t); shutil.copy('p0/%s.hp.in' % pf, 'p0/%s_fx.hp.in' % pf); return nb
def ramp():
    os.makedirs('p1', exist_ok=True); z = S.CFG['zigzag']
    S.write('p1/scR1.in', 'sczzR', z, 4.0, 70.0, (3, 4, 6), [2] * 8, 150)
    t = open('p1/scR1.in').read().replace('conv_thr = 1.0d-8', 'conv_thr = 1.0d-6'); open('p1/scR1.in', 'w').write(t)
    S.write('p1/scR2.in', 'sczzR', z, 2.25, 70.0, (3, 4, 6), [2] * 8, 300)
    t = NS.sub('', open('p1/scR2.in').read()).replace('  mixing_beta = 0.3\n', "  mixing_beta = 0.1\n  mixing_mode = 'local-TF'\n  startingpot = 'file'\n  startingwfc = 'file'\n")
    assert 'starting_ns' not in t and "local-TF" in t and 'U Fe8-3d 2.25' in t; open('p1/scR2.in', 'w').write(t)
if __name__ == '__main__':
    for pf in ('zzU2.25m2', 'zzU2.25m3'): print(pf + '_fx', 'nbnd', fixed(pf))
    ramp(); print('p1/scR1.in U 4.00 m2 conv 1e-6 maxstep 150; p1/scR2.in U 2.25 beta 0.1 local-TF dosyadan')
