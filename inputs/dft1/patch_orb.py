# patch_orb.py - gen_inputs.py v1 -> v2: ns_extra() + 'orb' kipi ekler. Kendini dogrular; ASCII-only.
import hashlib, shutil
f = 'gen_inputs.py'; t = open(f).read()
assert 'def ns_extra' not in t, 'zaten yamali'
A = r'''def ns_extra(cfg, m):
    """Azinlik-spin d elektronu m. ozdegere (1..5): Fe1 (+) azinlik = spin 2, Fe2 (-) azinlik = spin 1. Tur sirasi Fe1 P S Fe2."""
    s = fe_spins(cfg, [p for e, p in atoms() if e == 'Fe']); out = ''
    sets = [(2, 1)] + ([(1, 4)] if any(v < 0 for v in s) else [])
    for isp, ity in sets:
        for i in range(1, 6): out += '  starting_ns_eigenvalue(%d,%d,%d) = %.1f\n' % (i, isp, ity, 1.0 if i == m else 0.0)
    return out

'''
B = r'''    elif mode == 'orb':
        U = float(sys.argv[2]); ec = float(sys.argv[3]); kk = tuple(int(v) for v in sys.argv[4:7]); ms = [int(v) for v in sys.argv[7:]]
        for m in ms: write_pw('orb_U%.1f/zz_m%d.in' % (U, m), 'zzU%.1fm%d' % (U, m), 'zigzag', U, ec, kk, extra=ns_extra('zigzag', m))
        print('orb_U%.1f/ yazildi' % U, ms)
'''
assert t.count('def check():') == 1 and t.count("    elif mode == 'jmap':") == 1, 'v1 beklenen bicimde degil'
shutil.copyfile(f, 'gen_inputs_v1.py')
t = t.replace('def check():', A + 'def check():').replace("    elif mode == 'jmap':", B + "    elif mode == 'jmap':")
open(f, 'w').write(t)
print('yamandi; sha256[:12] =', hashlib.sha256(t.encode()).hexdigest()[:12], '(beklenen bb2e3df6a477)')
