import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.chdir(os.path.dirname(os.path.abspath(__file__)))
import matplotlib
matplotlib.use('Agg')
from style import apply_figure_style
apply_figure_style(sizes=(8,7,6))
import pandas as pd
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

FOC = '#1f5fa8'
YC = '#7a7a7a'

mu = 0.0578838
Eexp = 2 * mu * (39.35 + 41.3)

p9 = pd.read_csv('../data/P9_U_taramasi.csv', comment='#')
p9['spin'] = p9.spin.str.strip()

lowt = p9.groupby(['U_eV', 'spin']).E_minus_Eref_meV_Fe.min().unstack()
nz = (lowt['neel'] - lowt['zigzag'])
fz = (lowt['FM'] - lowt['zigzag'])

U = lowt.index.values

def panel_letter(ax, letter):
    ax.text(0.03, 0.97, letter, transform=ax.transAxes, fontsize=8, fontweight='bold', va='top', ha='left')

plt.close('all')
fig = plt.figure(figsize=(3.5, 4.2))
gs = fig.add_gridspec(2, 2, width_ratios=[4, 1.05], hspace=0.12, wspace=0.06)
a = fig.add_subplot(gs[0, 0])
b_ = fig.add_subplot(gs[1, 0], sharex=a)
ar = fig.add_subplot(gs[0, 1], sharey=a)
br = fig.add_subplot(gs[1, 1], sharey=b_)

for ax in (a, b_):
    ax.axvline(4.88, color='#bbb', lw=0.8, ls=':', zorder=0)

a.axhline(0, color='#999', lw=0.7)
a.fill_between([2.8, 6.2], 0, 8, color='#e6eef7', lw=0, zorder=0)
a.text(5.25, 7.4, 'zigzag lowest', fontsize=6, color=FOC, va='top')
a.plot(U, nz.values, 'o-', color=FOC, ms=4, lw=1.2, zorder=3)
a.text(4.92, -7.6, r'$U_\mathrm{LR}$', fontsize=6, color='#777', va='bottom')
a.set_ylabel('Néel − zz (meV/Fe)')
a.set_ylim(-8, 8)
a.set_xlim(2.8, 6.2)
a.set_title('No sampled $U$ gives both the zigzag ground state and the measured scale', loc='left', fontsize=7)

b_.plot(U, fz.values, 'o-', color=FOC, ms=4, lw=1.2, zorder=3)
b_.axhline(Eexp, color='k', ls='--', lw=0.9)
b_.text(2.85, Eexp - 0.4, 'experiment', fontsize=6, va='top')
b_.set_ylabel('FM − zz (meV/Fe)')
b_.set_xlabel('$U$ (eV)')
b_.set_ylim(7, 25)

plt.setp(a.get_xticklabels(), visible=False)

for xx, v in ((0, 30.5), (1, 24.4)):
    ar.annotate('', xy=(xx, 7.6), xytext=(xx, 4.6),
                arrowprops=dict(arrowstyle='->', color=YC, lw=0.9))
    ar.text(xx, 4.2, f'+{v:.1f}', fontsize=6, color=YC, ha='center', va='top')

ar.text(0.5, -1.0, 'off scale', fontsize=6, color=YC, ha='center', va='center')

br.plot([0, 1], [17.1, 15.6], 'D', mfc='white', mec=YC, ms=4, mew=1.0, ls='none')
br.axhline(Eexp, color='k', ls='--', lw=0.9)
br.text(0.5, 23.8, 'Yang 2024\nmonolayer,\nSOC+U', fontsize=6, color=YC, ha='center', va='top')

for ax in (ar, br):
    ax.set_xlim(-0.6, 1.6)
    ax.set_xticks([0, 1])
    ax.set_xticklabels(['3.6', '4.0'])
    plt.setp(ax.get_yticklabels(), visible=False)
    ax.spines['left'].set_visible(False)
    ax.tick_params(axis='y', length=0)

plt.setp(ar.get_xticklabels(), visible=False)
br.set_xlabel('$U$ (eV)', color=YC)

panel_letter(a, 'a')
panel_letter(b_, 'b')

for t in list(ar.texts):
    if t.get_text() == '+24.4':
        t.set_position((1, 3.0))
fig.savefig('Fig3.png', dpi=300, bbox_inches='tight')
fig.savefig('Fig3.pdf', bbox_inches='tight')
