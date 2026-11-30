import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.chdir(os.path.dirname(os.path.abspath(__file__)))
import matplotlib
matplotlib.use('Agg')
from matplotlib.lines import Line2D
from style import apply_figure_style
apply_figure_style(sizes=(8,7,6))
import pandas as pd
import matplotlib
import matplotlib.pyplot as plt

mft = pd.read_csv('../data/Ising_durum_enerjileri_MFT_U485.csv')
p6 = pd.read_csv('../data/P6_dogrudan_enerjiler_U485.csv', comment='#')
p7 = pd.read_csv('../data/P7_spin_orbital_enerjiler_U485.csv', comment='#')

g = lambda f, s: float(mft[(mft.aile == f) & (mft.durum == s)].E_minus_zz.iloc[0])
d = {('A', 'FM'): float(p6[p6.hesap == 'FMA_2222'].dE_vs_kendi_aile_zz.iloc[0]),
     ('A', 'Neel'): float(p6[p6.hesap == 'neelB_3333'].dE_vs_kendi_aile_zz.iloc[0]),
     ('B', 'FM'): float(p6[p6.hesap == 'FMB_3333'].dE_vs_kendi_aile_zz.iloc[0]),
     ('B', 'Neel'): float(p7[(p7.spin.str.strip() == 'neel') & (p7.orbital_deseni.str.strip() == 'BBBB')].dE_vs_zzA_meV_Fe.iloc[0]) - float(p7[(p7.spin.str.strip() == 'zigzag') & (p7.orbital_deseni.str.strip() == 'BBBB')].dE_vs_zzA_meV_Fe.iloc[0])}
pts = [(f, s, g(f, s), d[(f, s)]) for f in 'AB' for s in ('FM', 'Neel')]

CA, CB = '#1f5fa8', '#d9730d'
fig, ax = plt.subplots(figsize=(3.4, 3.3))
ax.axhspan(0, 40, xmin=0, xmax=1, color='none')
ax.fill_between([-14, 0], 0, 35, color='#f2d7d5', alpha=0.6, lw=0, zorder=0)
ax.text(-13.3, 33.5, 'sign wrong', fontsize=6, color='#a33b2f', va='top')
ax.plot([-14, 35], [-14, 35], color='#999', lw=0.8, ls='--', zorder=1)
ax.text(29, 31.5, 'MFT = direct', fontsize=6, color='#777', rotation=45, ha='center', va='center')
ax.axhline(0, color='#bbb', lw=0.6, zorder=1)
ax.axvline(0, color='#bbb', lw=0.6, zorder=1)
for f, s, x, y in pts:
    c = CA if f == 'A' else CB
    mk = 'o' if s == 'FM' else 's'
    ax.plot(x, y, mk, color=c, ms=6, mec='white', mew=0.6, zorder=3)
ax.set_xlim(-14, 35)
ax.set_ylim(-14, 35)
ax.set_xlabel('fixed-orbital MFT (TB2J) energy (meV/Fe)')
ax.set_ylabel('direct DFT+U energy (meV/Fe)')
ax.set_title('Fixed-orbital MFT misses the direct energies', loc='left', fontsize=8)
ax.set_aspect('equal')
hs=[Line2D([],[],marker='o' if s=='FM' else 's',ls='',color=(CA if f=='A' else CB),ms=5,mec='white',mew=0.6,
     label=f"{'FM' if s=='FM' else 'Néel'} − zz, family {f}") for f in 'AB' for s in ('FM','Neel')]
ax.legend(handles=hs,loc='lower right',fontsize=6,frameon=False,handletextpad=0.3,borderaxespad=0.4)
fig.tight_layout()
fig.savefig('Fig2.png', dpi=300, bbox_inches='tight')
fig.savefig('Fig2.pdf', bbox_inches='tight')
