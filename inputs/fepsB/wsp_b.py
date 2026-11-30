import re, csv
def inv3(m):
    a, b, c = m[0]; d, e, f = m[1]; g, h, i = m[2]
    det = a*(e*i-f*h) - b*(d*i-f*g) + c*(d*h-e*g)
    return [[(e*i-f*h)/det, (c*h-b*i)/det, (b*f-c*e)/det], [(f*g-d*i)/det, (a*i-c*g)/det, (c*d-a*f)/det], [(d*h-e*g)/det, (b*g-a*h)/det, (a*e-b*d)/det]]
o = open('p5_wannier_spreads.csv', 'w', newline=''); wr = csv.writer(o)
wr.writerow(['aile', 'spin', 'wf', 'x_A', 'y_A', 'z_A', 'spread_A2', 'en_yakin_atom', 'd_A'])
for fam, pf in (('A', 'zzU4.85m2'), ('B', 'zzU4.85m3')):
    for s in ('up', 'dn'):
        w = open('p3/x_%s_%s.win' % (pf, s)).read(); t = open('p3/x_%s_%s.wout' % (pf, s)).read()
        L = [[float(x) for x in l.split()] for l in re.search(r'ang\s*\n(.*?)end unit_cell_cart', w, re.S | re.I).group(1).strip().splitlines()]
        A = [l.split() for l in re.search(r'begin atoms_frac\s*\n(.*?)end atoms_frac', w, re.S | re.I).group(1).strip().splitlines()]
        Li = inv3(L); el = [a[0].rstrip('0123456789') for a in A]; F = [[float(x) for x in a[1:4]] for a in A]
        fs = t[t.rfind('Final State'):]
        W = re.findall(r'WF centre and spread\s+(\d+)\s+\(\s*([-\d.]+),\s*([-\d.]+),\s*([-\d.]+)\s*\)\s+([\d.]+)', fs)
        fe = []; big = []
        for n, c1, c2, c3, sp in W:
            c = [float(c1), float(c2), float(c3)]
            fc = [sum(c[k]*Li[k][j] for k in range(3)) for j in range(3)]
            best = (1e9, '')
            for ia in range(len(F)):
                d0 = [fc[j]-F[ia][j] for j in range(3)]; d0 = [x-round(x) for x in d0]
                for n1 in (-1, 0, 1):
                    for n2 in (-1, 0, 1):
                        for n3 in (-1, 0, 1):
                            df = [d0[0]+n1, d0[1]+n2, d0[2]+n3]
                            dc = [sum(df[k]*L[k][j] for k in range(3)) for j in range(3)]
                            dd = sum(x*x for x in dc)**0.5
                            if dd < best[0]: best = (dd, '%s%d' % (el[ia], ia+1))
            wr.writerow([fam, s, n, c1, c2, c3, sp, best[1], '%.3f' % best[0]])
            if best[1].startswith('Fe') and best[0] < 0.5: fe.append(float(sp))
            elif best[1].startswith('Fe'): big.append('WF%s %.2f A2 %s %.2f A' % (n, float(sp), best[1], best[0]))
        om = re.findall(r'Omega Total\s*=\s*([-\d.]+)', t)
        ds = [l.strip() for l in t.splitlines() if re.search(r'satisf', l, re.I)]
        print('%s %s nWF=%d Fe(d<0.5A) n=%d ort=%.3f max=%.3f OmegaTot=%s' % (fam, s, len(W), len(fe), sum(fe)/max(len(fe), 1), max(fe) if fe else 0, om[-1] if om else '?'))
        print('   Fe-yakin d>0.5A:', '; '.join(big) if big else 'yok')
        print('   dis:', ds[-1] if ds else 'satir yok')
o.close()
o = open('p5_tb2j_fe.csv', 'w'); o.write('aile,satir\n')
for fam, pf in (('A', 'zzU4.85m2'), ('B', 'zzU4.85m3')):
    T = open('p3/TB2J84_%s/exchange.out' % pf).read(); T = T[:T.find('Exchange')]
    for l in T.splitlines():
        if re.match(r'^\s*Fe\d+\s+-?\d', l): o.write('%s,%s\n' % (fam, ' '.join(l.split()))); print(fam, ' '.join(l.split()))
o.close()
