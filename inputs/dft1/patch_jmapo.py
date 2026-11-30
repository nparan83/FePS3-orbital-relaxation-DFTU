"""patch_jmapo.py - gen_inputs.py v3 -> v4: 'jmapo' kipi (orbital kontrollu 5 konfig) + orbu dosya adlarinda %.2f. Kendini dogrular; ASCII-only."""
import hashlib, shutil
f = 'gen_inputs.py'; t = open(f).read()
assert hashlib.sha256(t.encode()).hexdigest()[:12] == '5f39b2ce47d0', 'v3 degil - DUR'
A_old = r"""write_pw('orbgap_m%d/zz_U%.1f.in' % (m, U), 'zzU%.1fm%d' % (U, m),"""
A_new = r"""write_pw('orbgap_m%d/zz_U%.2f.in' % (m, U), 'zzU%.2fm%d' % (U, m),"""
H_old = r"""#           python3 gen_inputs.py orbu m ECUT K1 K2 K3 U...     -> orbgap_m/ ayni orbital durumda gap(U)""" + "\n"
H_new = H_old + r"""#           python3 gen_inputs.py jmapo U ECUT K1 K2 K3 m       -> jmapo_U_m/ 5 konfig, orbital kontrollu (J esleme)""" + "\n"
B = r"""    elif mode == 'jmapo':
        U = float(sys.argv[2]); ec = float(sys.argv[3]); kk = tuple(int(v) for v in sys.argv[4:7]); m = int(sys.argv[7]); dd = 'jmapo_U%.2f_m%d' % (U, m)
        for c in ('FM', 'zigzag', 'neel', 'stripy', 'f3u1d'): write_pw('%s/%s.in' % (dd, c), '%sU%.2fm%d' % (c, U, m), c, U, ec, kk, extra=ns_extra(c, m))
        print(dd, 'yazildi')
"""
J = "    elif mode == 'jmap':"
assert t.count(A_old) == 1 and t.count(H_old) == 1 and t.count(J) == 1, 'v3 beklenen bicimde degil'
shutil.copyfile(f, 'gen_inputs_v3.py')
t = t.replace(A_old, A_new).replace(H_old, H_new).replace(J, B + J)
open(f, 'w').write(t)
print('yamandi; sha256[:12] =', hashlib.sha256(t.encode()).hexdigest()[:12], '(beklenen 55a7620da66e)')
