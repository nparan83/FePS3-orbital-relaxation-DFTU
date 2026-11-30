"""gen_b0.py - FePS3-B pilot P0 (U 2.25, ecut 70). 20 atom zigzag iki orbital ailesi: m2 (xy/yz), m3 (x2-y2/xz) + hp.x (nq 1 1 1).
40 atom 2a x b zigzag, tum Fe m2 (20 atom ile ayni secim), dogrudan (pick yok). Cikti p0/. ASCII-only."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import gen_inputs as G
import gen_sc as S
U, EC = 2.25, 70.0
HP = "&inputhp\n  prefix = '%s'\n  outdir = './out_%s'\n  nq1 = 1\n  nq2 = 1\n  nq3 = 1\n  conv_thr_chi = 1.0d-5\n  iverbosity = 2\n/\n"
if __name__ == '__main__':
    G.check(); fe = [p for e, p in G.atoms() if e == 'Fe']; s20 = G.fe_spins('zigzag', fe)
    assert tuple(s20) * 2 == S.CFG['zigzag'], (s20, S.CFG['zigzag'])
    os.makedirs('p0', exist_ok=True)
    for m in (2, 3):
        pf = 'zzU2.25m%d' % m
        G.write_pw('p0/%s.in' % pf, pf, 'zigzag', U, EC, (6, 4, 6), extra=G.ns_extra('zigzag', m))
        open('p0/%s.hp.in' % pf, 'w').write(HP % (pf, pf)); print(pf, 'spin', s20, 'ns satiri', open('p0/%s.in' % pf).read().count(') = 1.0\n'))
    S.write('p0/sczzU2.25m2.in', 'sczzU2.25m2', S.CFG['zigzag'], U, EC, (3, 4, 6), [2] * 8, 300)
    t = open('p0/sczzU2.25m2.in').read(); assert t.count(') = 1.0\n') == 8 and 'nat = 40' in t
    print('sczzU2.25m2 spin', S.CFG['zigzag'], 'katsayi (J1a,J1b,J2,J3)', np.round(S.coeffs(S.CFG['zigzag']), 3))
