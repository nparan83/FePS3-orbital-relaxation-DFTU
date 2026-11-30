import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.chdir(os.path.dirname(os.path.abspath(__file__)))
import matplotlib
matplotlib.use('Agg')
import matplotlib as mpl
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from style import apply_figure_style
apply_figure_style(sizes=(8,7,6))

p7 = pd.read_csv('../data/P7_spin_orbital_enerjiler_U485.csv', comment='#')
p7 = p7[p7['k'].astype(str).str.strip() == 'k646'].copy()
p7['E'] = p7['dE_vs_zzA_meV_Fe'].astype(float)

cols = {'zigzag': 0, 'neel': 1, 'FM': 2}
FOC = '#1f5fa8'
GR = '#8c8c8c'

plt.close('all')
fig, ax = plt.subplots(figsize=(3.5, 3.6))

ypos = {('zigzag', 'AAAA'): -0.35, ('zigzag', 'ABBA'): 0.95, ('neel', 'AAAA'): 2.75, ('neel', 'BBBB'): 3.75}

low = {s: g['E'].min() for s, g in p7.groupby('spin')}

for _, r in p7.iterrows():
    s = r['spin'].strip()
    o = r['orbital_deseni'].strip()
    x = cols[s]
    E = r['E']
    if s == 'neel' and o == 'BAAB':
        continue
    uni = o in ('AAAA', 'BBBB')
    c = GR if uni else FOC
    lw = 2.2 if abs(E - low[s]) < 1e-9 else 1.4
    ax.plot([x - 0.22, x + 0.22], [E, E], color=c, lw=lw, solid_capstyle='butt', zorder=3)
    ax.text(x + 0.26, ypos.get((s, o), E), f"{o}  {E:.2f}", ha='left', va='center', fontsize=6, color=c)

for s, (a, bv) in {'neel': (3.108900879262244, 0.200684), 'FM': (21.745299, 15.779203)}.items():
    x = cols[s] - 0.12
    ax.annotate('', xy=(x, bv + 0.25), xytext=(x, a - 0.25),
                arrowprops=dict(arrowstyle='->', color=FOC, lw=0.9), zorder=2)
    ax.text(x - 0.04, (a + bv) / 2, f"−{a - bv:.1f}", ha='right', va='center', fontsize=6, color=FOC)

Eexp = 2 * 0.0578838 * (39.35 + 41.3)
ax.plot([1.6, 2.4], [Eexp, Eexp], ls='--', lw=0.9, color='k', zorder=2)
ax.text(2.42, Eexp, 'experiment\n(spin-flip fields)', ha='left', va='center', fontsize=6)

ax.set_xticks([0, 1, 2])
ax.set_xticklabels(['zigzag', 'Néel', 'FM'])
ax.set_xlim(-0.45, 3.25)
ax.set_ylim(-1.2, 26.5)
ax.set_ylabel(r'$E - E_\mathrm{zz}^\mathrm{AAAA}$ (meV/Fe)')
ax.set_title('Orbital relaxation lowers the Néel and FM states', loc='left', fontsize=8)
ax.text(-0.4, 25.6, 'uniform orbital pattern', color=GR, fontsize=6, ha='left')
ax.text(-0.4, 24.3, 'mixed orbital pattern', color=FOC, fontsize=6, ha='left')

fig.tight_layout()

# Fix Neel arrow (remove old, add corrected one)
for t in list(ax.texts):
    if t.get_text() == '−2.9':
        t.remove()
for a in list(ax.patches) + [c for c in ax.get_children() if isinstance(c, mpl.text.Annotation)]:
    try:
        if isinstance(a, mpl.text.Annotation) and abs(a.xy[1] - 0.450684) < 1e-3:
            a.remove()
    except Exception:
        pass

ax.annotate('', xy=(1.0, 0.200684 + 0.25), xytext=(1.0, 3.108900879262244 - 0.25),
            arrowprops=dict(arrowstyle='->', color=FOC, lw=0.9), zorder=4)
ax.text(1.04, 1.65, '−2.9', ha='left', va='center', fontsize=6, color=FOC)
fig.savefig('Fig1.png', dpi=300, bbox_inches='tight')
fig.savefig('Fig1.pdf', bbox_inches='tight')
