# FePS3-orbital-relaxation-DFTU

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.24708827.svg)](https://doi.org/10.5281/zenodo.24708827)

Data and code for

> N. Paran, *Spin-order-dependent orbital relaxation and the exchange energy scale of FePS₃ from linear-response DFT+U*, submitted to Journal of Physics and Chemistry of Solids.

The version used for the article (v1.0.0) is archived on Zenodo: https://doi.org/10.5281/zenodo.24708827.

The article studies bulk FePS₃ (C2/m, zigzag antiferromagnet) with collinear DFT+U and a self-consistent linear-response Hubbard parameter (U_LR = 4.88 eV). It maps the spin–orbital energy landscape of the 20-atom magnetic cell, compares direct DFT+U energies with fixed-orbital magnetic-force-theorem (TB2J) predictions, and follows the lowest states as a function of U (3.00, 4.85, 5.40, 6.00 eV).

Every number in the tables and figures is stored in this repository or in the raw-output archive `raw/feB_ciktilar.tar.gz`. `data/B_sayi_kaynak.csv` maps each quoted number to the file it comes from.

## Codes

| Step | Code |
|---|---|
| DFT+U (PAW), linear-response U | Quantum ESPRESSO 7.2 (pw.x, hp.x, projwfc.x) on TRUBA (TÜBİTAK ULAKBİM) |
| Norm-conserving check and spin–orbit attempts | Quantum ESPRESSO 7.5 / 7.2 |
| Wannier functions | Wannier90 3.1.0, pw2wannier90.x |
| Force-theorem exchange | TB2J 0.9.22 |
| Post-processing, figures | Python ≥ 3.10, NumPy, pandas, Matplotlib (`requirements.txt`) |

Pseudopotentials are not redistributed. PAW: PSlibrary Fe.pbe-spn-kjpaw_psl.0.2.1, P.pbe-n-kjpaw_psl.1.0.0, S.pbe-n-kjpaw_psl.1.0.0. Norm-conserving: PseudoDojo v0.4 PBE standard (scalar-relativistic and fully relativistic).

## Layout

| Folder | Contents |
|---|---|
| `data/` | CSV tables behind every figure and table (see below) |
| `figures/` | `fig1_spin_orbital_landscape.py`, `fig2_mft_vs_direct.py`, `fig3_U_scan.py` and their outputs `Fig1–3.png/.pdf`; `style.py` sets fonts and sizes |
| `inputs/fepsB/` | Input generators (`gen_b*.py`), SLURM scripts (`run_b*.sh`), readers (`read_b*.py`, `wsp_b.py`, `tb2j_fe.py`), pw.x/hp.x/projwfc.x/Wannier90/TB2J inputs, `Hubbard_parameters.dat` files, by package (p0–p11c) |
| `inputs/dft1/` | Earlier 20-atom calculations at U = 3.0 eV: convergence tests (`conv/`, Table S2), orbital states (`orb_U3.0/`, `orbgap_m4/`) and pilot runs not used in the article (`jmapo_*`, `sc_U2.25`, `ugap`) |
| `raw/` | `feB_girdiler.tar.gz` (all inputs as collected on TRUBA) and `feB_ciktilar.tar.gz` (pw.x, hp.x, projwfc.x, Wannier90 and TB2J outputs and SLURM logs; 281 files, 160 MB unpacked) |

QE scratch directories (`out*/`, `*.save`) and Wannier matrices are not included.

## Data files and where they are used

| File | Used in |
|---|---|
| `B_kaynak_ham.txt` | Sec. 2.3, Table S3: hp.x U values, gaps, energies, moments |
| `P7_spin_orbital_enerjiler_U485.csv` | Fig. 1, Sec. 3.2 |
| `P6_dogrudan_enerjiler_U485.csv`, `Ising_durum_enerjileri_MFT_U485.csv`, `J_TB2J84_U485.csv` | Fig. 2, Sec. 3.3 |
| `P9_U_taramasi.csv`, `P10_ozet_en_dusuk.csv` | Fig. 3, Sec. 3.4, Table S5 |
| `Sekil2_veri.csv` | Orbital composition of families A and B at U = 3 eV (Sec. 2.4) |
| `p5_wannier_spreads.csv`, `p5_tb2j_fe.csv` | Sec. S4 |
| `P11b_col_NC_vs_PAW.csv` | Sec. 3.5, Table S6 |
| `P8_iraksama_teshis.csv`, `P8d_teshis.csv`, `P11a_teshis.csv`, `P11c_sonuc.csv`, `P11c2_sonuc.csv` | Sec. 4.3, Table S7 (spin–orbit attempts) |
| `B_sayi_kaynak.csv` | Number-to-source map for the whole article |

Column names are partly in Turkish: `hesap` = run, `orbital_deseni` = orbital pattern (A/B per Fe1–Fe4), `aile` = orbital family, `durum` = spin state, `dE_vs_zzA_meV_Fe` = energy relative to zigzag AAAA in meV per Fe, `nicelik/deger/tur/kaynak` = quantity/value/type/source.

The Yang et al. values in Fig. 3 (monolayer, SOC+U; PRB 110, 024427 (2024), Table I and Supplemental Material) and the experimental E_FM − E_zz = 9.34 meV/Fe (2μB × (39.35 + 41.3) T; Wildes et al., PRB 101, 024415 (2020) and erratum PRB 113, 019902 (2026)) are entered in the figure scripts.

## Reproducing the figures

```
pip install -r requirements.txt
cd figures
python fig1_spin_orbital_landscape.py
python fig2_mft_vs_direct.py
python fig3_U_scan.py
```

## License

MIT (see `LICENSE`). If you use these data, please cite the article and this archive (`CITATION.cff`).
