# read_conv.py - conv/ ciktilarini okur: E, JOB DONE, M_tot, |M|, Fe momentleri, gap (XML), dE(zigzag-FM). ASCII-only.
# Kurallar: K1 (JOB DONE + '!' yoksa kullanilmaz), K2 (gap bant enerjilerinden, DOS'tan degil), K4 (Fe momenti kontrolu), K7 (bos -> dur).
import os, re, glob
import xml.etree.ElementTree as ET
RY = 13.605693122994; HA = 27.211386245988

def read_out(f):
    t = open(f).read(); r = {}
    r['done'] = 'JOB DONE' in t
    e = re.findall(r'^!\s+total energy\s+=\s+([-\d.]+)\s+Ry', t, re.M); r['E'] = float(e[-1]) if e else None
    m = re.findall(r'total magnetization\s+=\s+([-\d.]+)', t); r['Mtot'] = float(m[-1]) if m else None
    a = re.findall(r'absolute magnetization\s+=\s+([-\d.]+)', t); r['Mabs'] = float(a[-1]) if a else None
    st = re.findall(r'atom\s+(\d+)\s+\(R=[\d.]+\)\s+charge=\s*([-+\d.]+)\s+magn=\s*([-+\d.]+)', t)
    nat = int(re.search(r'number of atoms/cell\s+=\s+(\d+)', t).group(1)) if re.search(r'number of atoms/cell\s+=\s+(\d+)', t) else 0
    last = st[-nat:] if nat and len(st) >= nat else []
    r['mFe'] = [float(x[2]) for x in last[:4]]
    return r

def gap(prefix):
    x = glob.glob('out_%s/%s.save/data-file-schema.xml' % (prefix, prefix))
    if not x: return None
    root = ET.parse(x[0]).getroot(); occ_e, emp_e = [], []
    for ks in root.iter('ks_energies'):
        ev = [float(v) * HA for v in ks.find('eigenvalues').text.split()]
        oc = [float(v) for v in ks.find('occupations').text.split()]
        occ_e += [e for e, o in zip(ev, oc) if o > 0.99]; emp_e += [e for e, o in zip(ev, oc) if o < 0.01]
    if not occ_e or not emp_e: return None
    return min(emp_e) - max(occ_e)

if __name__ == '__main__':
    os.chdir('conv'); rows = {}
    for f in sorted(glob.glob('*.out')):
        p = f[:-4]; r = read_out(f); r['gap'] = gap(p); rows[p] = r
    assert rows, 'conv/*.out YOK (K7) - DURULDU'
    print('%-14s %4s %14s %7s %7s %22s %7s' % ('kosu', 'DONE', 'E (Ry)', 'Mtot', '|M|', 'm_Fe (mu_B)', 'gap eV'))
    for p, r in rows.items():
        mf = ' '.join('%+.2f' % v for v in r['mFe']) if r['mFe'] else 'YOK'
        print('%-14s %4s %14s %7s %7s %22s %7s' % (p, 'ok' if r['done'] else 'YOK',
              '%.6f' % r['E'] if r['E'] else '-', '%.2f' % r['Mtot'] if r['Mtot'] is not None else '-',
              '%.2f' % r['Mabs'] if r['Mabs'] is not None else '-', mf, '%.3f' % r['gap'] if r['gap'] is not None else '-'))
    print('--- yakinsama (20 atom, 4 Fe): dE = E(zigzag) - E(FM), meV/Fe ; Ezz farki son noktaya gore, mRy/atom')
    for grp, keys in (('ecut', ['ec50', 'ec60', 'ec70', 'ec80', 'ec90']), ('k', ['k424', 'k646', 'k848'])):
        ref = rows.get(keys[-1] + '_zigzag', {}).get('E')
        for k in keys:
            z, fm = rows.get(k + '_zigzag', {}), rows.get(k + '_FM', {})
            if not (z.get('done') and fm.get('done') and z.get('E') and fm.get('E')):
                print('%-6s %s' % (k, 'EKSIK/COKMUS - kullanilmaz (K1)')); continue
            dE = (z['E'] - fm['E']) * RY * 1000 / 4
            dr = (z['E'] - ref) * 1000 / 20 if ref else float('nan')
            print('%-6s dE(zz-FM) = %9.2f meV/Fe   Ezz-Eref = %8.3f mRy/atom   gap_zz = %s eV' % (k, dE, dr, '%.3f' % z['gap'] if z['gap'] else '-'))
    print('kriter: |Ezz-Eref| < 1 mRy/atom, dE degisimi < 0.5 meV/Fe, gap degisimi < 0.02 eV, |m_Fe| ~ 3.4-3.7 ve isaretler konfige uygun (K4)')
