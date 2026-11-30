"""gen_b7.py - FePS3-B P7: U 4.85'te karisik orbital durumlari ve aile B Neel. P6'da Neel'de m->aile eslesmesi zigzag'in tersi
cikti (Neel: m3 = A, m2 = B). z: zigzag 2A+2B (uc bolunme); n: Neel saf B (2222) ve FM karisik; k: zzA ve karisik Neel k 8x5x8. ASCII-only."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gen_b6 import make
JOBS = {'z': [('zigzag', 'X', '2332', 'p7'), ('zigzag', 'X', '2233', 'p7'), ('zigzag', 'X', '2323', 'p7')],
        'n': [('neel', 'B', '2222', 'p7'), ('FM', 'X', '2332', 'p7')],
        'k': [('zigzag', 'A', '2222', 'p7k'), ('neel', 'X', '2332', 'p7k')]}
if __name__ == '__main__':
    g = sys.argv[1]; kk = (8, 5, 8) if g == 'k' else (6, 4, 6)
    print(' '.join('%s/%s' % (d, make(c, f, m, kk=kk, dd=d)) for c, f, m, d in JOBS[g]))
