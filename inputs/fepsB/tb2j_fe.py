import re
o = open('p5_tb2j_fe.csv', 'w'); o.write('aile,atom,x,y,z,w_charge,w_magmom\n')
for fam, pf in (('A', 'zzU4.85m2'), ('B', 'zzU4.85m3')):
    for l in open('p3/TB2J84_%s/exchange.out' % pf).read().splitlines():
        m = re.match(r'^\s*(Fe\d+)((?:\s+-?\d+\.\d+){4,7})\s*$', l)
        if m:
            v = m.group(2).split(); o.write('%s,%s,%s\n' % (fam, m.group(1), ','.join(v))); print(fam, m.group(1), ' '.join(v))
o.close()
