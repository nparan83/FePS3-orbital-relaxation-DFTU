"""gen_b9.py - FePS3-B P9: SOC'suz U taramasi. Her U icin P6-P7'deki en dusuk desenler: zigzag AAAA/ABBA, Neel karisik/AAAA, FM AAAA/ABBA.
m->aile: zigzag/FM m2=A m3=B, Neel m3=A m2=B (P6). Cikti p9_U<U>/. ASCII-only."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gen_b6 import make
CF = [('zigzag', 'A', '2222'), ('zigzag', 'X', '2332'), ('neel', 'X', '2332'), ('neel', 'A', '3333'), ('FM', 'A', '2222'), ('FM', 'X', '2332')]
if __name__ == '__main__':
    U = float(sys.argv[1]); d = 'p9_U%.2f' % U
    print(' '.join('%s/%s' % (d, make(c, f, m, U=U, dd=d)) for c, f, m in CF))
