"""gen_b10.py - FePS3-B P10: (a) U 6.00'da ek zigzag baslangiclari (en dusuk zigzag ve AAAA arayisi); (b) U 5.40'ta P9 seti + 2 ek zigzag.
Cikti P9 ile ayni dizinler (p9_U6.00, p9_U5.40); ozet read_b9.py ile (her spin duzeni icin en dusuk desen). ASCII-only."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gen_b6 import make
from gen_b9 import CF
EX = {'6.0': [('zigzag', 'X', m) for m in ('3333', '3223', '2323', '3322')], '5.4': CF + [('zigzag', 'X', '3333'), ('zigzag', 'X', '3223')]}
if __name__ == '__main__':
    U = float(sys.argv[1]); d = 'p9_U%.2f' % U
    print(' '.join('%s/%s' % (d, make(c, f, m, U=U, dd=d)) for c, f, m in EX[sys.argv[1]]))
