"""read_b11a.py - P11a ozeti: test basina iterasyon, scf accuracy (ilk 3 ve son), en buyuk negatif rho, abs_mag (ilk, son),
toplam m (son), atom 1 Tr[ns] (son), sure, iterasyon basina sure, hata. Saglikli: 1. iterasyonda accuracy < ~10 Ry, negatif rho < 0.1,
abs_mag ~15-20 ve dusen accuracy. ASCII-only."""
import glob, re
for p in sorted(glob.glob('p11a/*.out')):
    t = open(p).read(); acc = re.findall(r'estimated scf accuracy\s+<\s*([\d.Ee+-]+)', t)
    nr = [float(x) for x in re.findall(r'negative rho \(up, down\):\s+([\d.Ee+-]+)', t)]
    am = re.findall(r'absolute magnetization\s+=\s+([-\d.]+)', t); tm = re.findall(r'total magnetization\s+=\s+(.*?)\s+Bohr', t)
    tr = re.findall(r'Tr\[ns\(\s*1\)\].*?=\s+([-\d.]+)', t); er = re.findall(r'.*Error in routine.*|.*not implemented.*', t)
    w = re.findall(r'PWSCF\s+:.*CPU\s+(.*)WALL', t); it = re.findall(r'total cpu time spent up to now is\s+([\d.]+)', t)
    tpi = '%.0f' % (float(it[-1]) / len(it)) if it else '-'
    print('%-6s it %2d acc %s .. %s  negrho %s  absmag %s -> %s  mtot %s  Tr1 %s  wall %s  s/it %s %s' % (p[5:-4], len(acc), acc[:3], acc[-1:], max(nr) if nr else 0, am[:1], am[-1:], tm[-1:], tr[-1] if tr else '-', w[-1].strip() if w else '-', tpi, er[:1]))
