# read_ugap.py - ugap/ ciktilari: E, JOB DONE, Fe momentleri, gap (XML), Fe 3d isgal (Hubbard ns) teshisi. ASCII-only.
# Amac: gap(U) egrisi + kucuk gap'in orbital durumdan mi geldigini GORMEK (orbital secimi YAPILMAZ, kural 2).
import os, re, glob, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from read_conv import read_out, gap

def ns_diag(f):
    """Son write_ns blogundan her Fe icin Tr(up, down) ve azinlik-spin ozdegerleri."""
    t = open(f).read(); i = t.rfind('enter write_ns')
    if i < 0: return None
    blk = t[i:i + 20000]; out = []
    for m in re.finditer(r'atom\s+(\d+)\s+Tr\[ns\(na\)\][^=]*=\s*([-\d.]+)\s+([-\d.]+)\s+([-\d.]+)', blk):
        a = int(m.group(1)); up, dn = float(m.group(2)), float(m.group(3))
        sub = blk[m.end():m.end() + 4000]
        ev = re.findall(r'eigenvalues:\s*\n\s*([-\d.\s]+?)\n\s*(?:eigenvectors|occupation)', sub)
        evs = [[float(x) for x in e.split()] for e in ev[:2]]
        out.append((a, up, dn, evs))
        if len(out) == 4: break
    return out

if __name__ == '__main__':
    os.chdir('ugap'); fs = sorted(glob.glob('*.out')); assert fs, 'ugap/*.out YOK (K7)'
    print('%-12s %4s %14s %22s %7s' % ('kosu', 'DONE', 'E (Ry)', 'm_Fe (mu_B)', 'gap eV'))
    for f in fs:
        p = f[:-4]; r = read_out(f)
        pf = re.search(r"prefix\s*=\s*'([^']+)'", open(p + '.in').read()).group(1); g = gap(pf)
        mf = ' '.join('%+.2f' % v for v in r['mFe']) if r['mFe'] else 'YOK'
        print('%-12s %4s %14s %22s %7s' % (p, 'ok' if r['done'] else 'YOK', '%.6f' % r['E'] if r['E'] else '-', mf, '%.3f' % g if g is not None else '-'))
        ns = ns_diag(f)
        if not ns: print('   ns ayristirilamadi -> grep -A14 "Tr\\[ns" ugap/%s | head -40 ciktisini gonder' % f); continue
        for a, up, dn, evs in ns[:1]:
            print('   Fe%d Tr(ns) up %.3f dn %.3f ; ozdegerler: %s' % (a, up, dn, ' | '.join(' '.join('%.2f' % x for x in e) for e in evs)))
    print('yorum: azinlik spininde tek ozdeger ~1, digerleri ~0 -> orbital kutuplanmis (gap acik); ~0.2-0.4 dagilmis -> orbital dejenere (kucuk gap)')
