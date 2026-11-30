# read_orb.py - orb_U*/ ciktilari: E, JOB DONE, iterasyon, Fe momentleri, metal/yalitkan (diag_gap), dE (metalik referansa gore), ham ns. ASCII-only.
import os, re, glob, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from read_conv import read_out
from diag_gap import diag
RYMEV = 13605.693122994

def ns_raw(t):
    L = t.splitlines(); idx = [i for i, l in enumerate(L) if 'Tr[ns' in l]
    if not idx: return [l for l in L if re.search(r'hubbard|occupation', l, re.I)][-10:]
    last = idx[-4:]; return [L[i] for i in last] + ['  -- ilk atom blogu --'] + L[last[0]:last[0] + 40]

if __name__ == '__main__':
    d = sys.argv[1] if len(sys.argv) > 1 else 'orb_U3.0'
    ref = read_out('conv/ec70_zigzag.out')['E'] if (d == 'orb_U3.0' and os.path.exists('conv/ec70_zigzag.out')) else None
    fs = sorted(glob.glob(d + '/*.out')); assert fs, d + '/*.out YOK (K7)'
    for f in fs:
        t = open(f).read(); r = read_out(f); p = f[:-4]
        it = re.findall(r'convergence has been achieved in\s+(\d+)', t)
        pf = re.search(r"prefix\s*=\s*'([^']+)'", open(p + '.in').read()).group(1)
        print('=' * 100); print('%s  DONE %s  iter %s  E %s Ry  m_Fe %s' % (p, 'ok' if r['done'] else 'YOK', it[-1] if it else '-',
              '%.6f' % r['E'] if r['E'] else '-', ' '.join('%+.2f' % v for v in r['mFe'])))
        if ref and r['E']: print('  E - E(metalik zigzag U3) = %+.2f meV/Fe' % ((r['E'] - ref) * RYMEV / 4))
        sn = [l.strip() for l in t.splitlines() if re.search(r'starting.?ns|modif', l, re.I)]
        print('  starting_ns satirlari:', sn[:3] if sn else 'YOK')
        x = glob.glob('%s/out_%s/%s.save/data-file-schema.xml' % (d, pf, pf))
        if x: diag(x[0])
        else: print('  XML yok')
        print('  ns (ham):'); print('\n'.join('    ' + l for l in ns_raw(t)))
