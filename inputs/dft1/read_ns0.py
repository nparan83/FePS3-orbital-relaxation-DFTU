"""read_ns0.py - orbital durum teshisi (0 maliyet): her kosunun Modifying ONCESI (ilk iterasyon), SONRASI ve SON Hubbard ns bloklarindan, her Fe icin azinlik spininin
ozvektorlerini referans durumun (orb_U3.0/zz_m4, son blok) ayni Fe'deki azinlik orbitaliyle karsilastirir.
BASLANGIC: m = 1..5 ozvektorlerinin referansa ortusmesi -> hangi m dogru orbitali secer. SON: kosunun vardigi durum referansla ayni mi.
Azinlik spini turden: Fe1 (+) -> spin 2, Fe2 (-) -> spin 1. Kullanim: python3 read_ns0.py --ref orb_U3.0/zz_m4 KOSU1 KOSU2 ... (uzantisiz)"""
import re, sys
LAB = ['z2', 'xz', 'yz', 'x2-y2', 'xy']

def species(p):
    L = open(p + '.in').read().split('ATOMIC_POSITIONS')[1].splitlines()[1:]
    return [l.split()[0] for l in L if l.split() and l.split()[0].startswith('Fe')][:4]

def atom(L, i):
    sp = {}
    for j in range(i + 1, min(i + 40, len(L))):
        if re.search(r'Tr\[ns\(|ATOM\s+\d', L[j]): break
        s = re.match(r'\s*SPIN\s+(\d)', L[j])
        if s:
            try:
                evl = [float(v) for v in L[j + 2].split()]; vec = [[float(v) for v in L[j + 4 + r].split()] for r in range(5)]
                if len(evl) == 5 and all(len(x) == 5 for x in vec): sp[int(s.group(1))] = (evl, vec)
            except (IndexError, ValueError): pass
    return sp

def blocks(p):
    """QE 7.2 sirasi: [atomik baslangic] [ilk iterasyon ns] -> 'Modifying starting ns' -> [degistirilmis ns] ... [son ns].
    once = Modifying'den onceki son 4 atom (m sirasi BUNA gore), sonra = Modifying'den sonraki ilk 4, son = dosyadaki son 4."""
    L = open(p + '.out').read().splitlines(); idx = [i for i, l in enumerate(L) if re.search(r'Tr\[ns\(\s*\d+\)\]', l)]
    wi = [i for i, l in enumerate(L) if 'Modifying starting ns' in l]; w = wi[0] if wi else None
    pre = [i for i in idx if w is not None and i < w][-4:]; post = [i for i in idx if w is not None and i > w][:4]
    last = idx[-4:] if (len(idx) >= 4 and (not post or idx[-1] > post[-1])) else []
    g = lambda ii: [atom(L, i) for i in ii] if len(ii) == 4 else None
    return g(pre), g(post), g(last), len(idx), w

def col(vec, c): return [vec[r][c] for r in range(5)]
def ov(a, b): return abs(sum(x * y for x, y in zip(a, b)))
def mvec(sp, ms):
    evl, vec = sp[ms]; c = max(range(5), key=lambda q: evl[q]); return evl[c], col(vec, c)

if __name__ == '__main__':
    a = sys.argv[1:]; refp = a[a.index('--ref') + 1]; runs = [x for i, x in enumerate(a) if x != '--ref' and (i == 0 or a[i - 1] != '--ref')]
    rsp = species(refp); _, _, rl, _, _ = blocks(refp)
    ref = [mvec(rl[k], 2 if rsp[k] == 'Fe1' else 1)[1] for k in range(4)]
    for p in runs:
        sp = species(p); pre, post, last, n, w = blocks(p); m_in = re.findall(r'starting_ns_eigenvalue\((\d),(\d),(\d)\)\s*=\s*1\.0', open(p + '.in').read())
        print('=' * 100); print('%s  (Tr[ns satiri %d, Modifying satiri %s; girdide 1.0 olan: %s)' % (p, n, w, ' '.join('m%s/spin%s/tur%s' % x for x in m_in)))
        if not pre: print('  Modifying oncesi ns blogu YOK -> ham cikti gerekli'); continue
        best = {}
        for k in range(4):
            ms = 2 if sp[k] == 'Fe1' else 1
            if ms not in pre[k]: print('  Fe%d %s: blok AYRISTIRILAMADI' % (k + 1, sp[k])); continue
            evl, vec = pre[k][ms]; o = [ov(col(vec, c), ref[k]) for c in range(5)]; b = max(range(5), key=lambda c: o[c]) + 1
            best.setdefault(sp[k], []).append((b, o[b - 1]))
            s = '  Fe%d %s s%d ONCE ozdeger %s | ref ortusme m1..5 %s -> en iyi m %d (%.2f)' % (k + 1, sp[k], ms,
                ' '.join('%.3f' % e for e in evl), ' '.join('%.2f' % x for x in o), b, o[b - 1])
            if post and ms in post[k]: lam, v = mvec(post[k], ms); s += ' | SONRA dolan ref %.2f' % ov(v, ref[k])
            if last and ms in last[k]: lam, v = mvec(last[k], ms); s += ' | SON %s ref %.2f' % (' '.join('%s %.2f' % (LAB[q], v[q] ** 2) for q in range(5) if v[q] ** 2 > 0.05), ov(v, ref[k]))
            print(s)
        for t, lst in best.items():
            ms_ = sorted(set(b for b, o in lst)); ok = len(ms_) == 1 and min(o for b, o in lst) > 0.9
            print('  ONERI %s: m = %s  %s' % (t, ','.join(map(str, ms_)), 'NET' if ok else 'BELIRSIZ (atomlar farkli m / ortusme < 0.9) -> sor'))
