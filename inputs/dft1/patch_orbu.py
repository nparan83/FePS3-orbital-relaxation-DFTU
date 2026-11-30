# patch_orbu.py - gen_inputs.py v2 -> v3: 'orbu' kipi (secilen orbital durumda gap(U)). Kendini dogrular; ASCII-only.
import hashlib, shutil
f = 'gen_inputs.py'; t = open(f).read()
assert hashlib.sha256(t.encode()).hexdigest()[:12] == 'bb2e3df6a477', 'v2 degil - DUR'
H = '''#           python3 gen_inputs.py jmap U ECUT K1 K2 K3          -> jmap_U/ altinda 5 konfig
'''
H2 = H + '''#           python3 gen_inputs.py orb U ECUT K1 K2 K3 m...      -> orb_U/ zigzag, azinlik elektronu m. ozdegere
#           python3 gen_inputs.py orbu m ECUT K1 K2 K3 U...     -> orbgap_m/ ayni orbital durumda gap(U)
'''
B = r'''    elif mode == 'orbu':
        m = int(sys.argv[2]); ec = float(sys.argv[3]); kk = tuple(int(v) for v in sys.argv[4:7]); Us = [float(v) for v in sys.argv[7:]]
        for U in Us: write_pw('orbgap_m%d/zz_U%.1f.in' % (m, U), 'zzU%.1fm%d' % (U, m), 'zigzag', U, ec, kk, extra=ns_extra('zigzag', m))
        print('orbgap_m%d/ yazildi' % m, Us)
'''
shutil.copyfile(f, 'gen_inputs_v2.py')
t = t.replace(H, H2, 1).replace("    elif mode == 'jmap':", B + "    elif mode == 'jmap':", 1)
open(f, 'w').write(t)
print('yamandi; sha256[:12] =', hashlib.sha256(t.encode()).hexdigest()[:12], '(beklenen 5f39b2ce47d0)')
