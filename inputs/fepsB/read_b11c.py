"""read_b11c.py - P11c ozeti: test basina yakinsama, iterasyon, scf accuracy (ilk, son), E, abs_mag, toplam m, Fe Tr[ns] (up, down;
son 4), sure, s/it, hata. Son satir: E(nc) - E(cc) meV/Fe (0 beklenir: noncollinear U (QE 7.2, Liechtenstein J=0) = kolinear Dudarev). ASCII-only."""
import re
RYMEV = 13605.693122994; E = {}
for k in ('cc', 'nc', 'so', 'sn'):
    try:
        t = open('p11c/g_%s.out' % k).read()
    except IOError:
        print('%-3s cikti yok' % k); continue
    acc = re.findall(r'estimated scf accuracy\s+<\s*([\d.Ee+-]+)', t); e = re.findall(r'^!\s+total energy\s+=\s+([-\d.]+)\s+Ry', t, re.M)
    am = re.findall(r'absolute magnetization\s+=\s+([-\d.]+)', t); tm = re.findall(r'total magnetization\s+=\s+(.*?)\s+Bohr', t)
    tr = re.findall(r'Tr\[ns\(\s*\d+\)\] \(up, down, total\) =\s+(\S+)\s+(\S+)', t)[-4:]; w = re.findall(r'PWSCF\s+:.*CPU\s+(.*)WALL', t)
    it = re.findall(r'total cpu time spent up to now is\s+([\d.]+)', t); er = re.findall(r'.*Error in routine.*|.*Maximum CPU time.*', t)
    ok = 'convergence has been achieved' in t; E[k] = float(e[-1]) if (ok and e) else None
    print('%-3s %s it %3d acc %s .. %s  E %s  absmag %s  mtot %s  Tr %s  wall %s  s/it %s %s' % (k, 'EVET' if ok else 'HAYIR', len(acc), acc[:1], acc[-1:], e[-1] if e else '-', am[-1:], tm[-1:], ' '.join('%s/%s' % x for x in tr), w[-1].strip() if w else '-', '%.0f' % (float(it[-1]) / len(it)) if it else '-', er[:1]))
if E.get('cc') and E.get('nc'):
    print('E(nc) - E(cc) = %+.4f meV/Fe' % ((E['nc'] - E['cc']) / 4 * RYMEV))
