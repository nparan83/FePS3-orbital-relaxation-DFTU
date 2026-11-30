"""read_b8.py - FePS3-B P8 ozeti: p8/*.out yakinsama, E (Ry), toplam/mutlak manyetizasyon, sure, hata satirlari; E_FM - E_zz (meV/Fe)
SOC kapali ve acik. E_so - E_nso ayni konfigde sabit atomik SOC kaymasini da icerir; anlamli olan konfigler arasi farktir. ASCII-only."""
import glob, re, os
RYMEV = 13605.693122994
E = {}
for p in sorted(glob.glob('p8/*.out')):
    t = open(p).read(); pf = os.path.basename(p)[:-4]; ok = 'convergence has been achieved' in t
    e = re.findall(r'^!\s+total energy\s+=\s+(-?[\d.]+)', t, re.M); E[pf] = float(e[-1]) if (ok and e) else None
    tm = re.findall(r'total magnetization\s+=\s+([-\d.\s]+?)\s+Bohr', t); am = re.findall(r'absolute magnetization\s+=\s+([-\d.]+)', t)
    w = re.findall(r'PWSCF\s+:.*CPU\s+(.*)WALL', t); er = re.findall(r'.*(?:Error|not implemented|not allowed).*', t)
    print('%-12s %s E %s  tot_mag %s  abs_mag %s  wall %s %s' % (pf, 'EVET' if ok else 'HAYIR', E[pf], tm[-1].split() if tm else '-', am[-1] if am else '-', w[-1].strip() if w else '-', er[:2]))
for c in ('zigzag', 'FM'):
    a, b = E.get(c + '_so'), E.get(c + '_nso')
    if a and b: print('%s E_so - E_nso %+.2f meV/Fe' % (c, (a - b) / 4 * RYMEV))
for s in ('nso', 'so'):
    a, b = E.get('FM_' + s), E.get('zigzag_' + s)
    if a and b: print('%s E_FM - E_zz %+.2f meV/Fe (P7 kolinear: AAAA 21.75, gevsemis 15.78; deney 9.34)' % (s, (a - b) / 4 * RYMEV))
