#!/bin/bash
export OMP_NUM_THREADS=1
ulimit -s unlimited
module purge
module load comp/oneapi/2023
module load lib/hdf5/1.14.3-oneapi-2023.0
module load apps/espresso/7.2-oneapi-2023.0
d=$1; pf=$2
cd $SLURM_SUBMIT_DIR || exit 1
t0=$(date +%s); echo "Basladi: $(date) $(hostname) wannier+TB2J $d/$pf"
python3 gen_b3.py w $d $pf || exit 1
cd $d || exit 1
for s in up dn; do
  sd=w_${pf}_$s
  wannier90.x -pp $sd || { echo "W90 pp $s COKTU"; exit 1; }
  mpirun pw2wannier90.x -in $sd.p2w.in > $sd.p2w.out 2>&1 || { echo "P2W $s COKTU"; exit 1; }
  wannier90.x $sd || { echo "W90 $s COKTU"; exit 1; }
  echo "wannier $s bitti $(( $(date +%s) - t0 )) s"
done
$HOME/venv_tb2j/bin/wann2J.py --posfile w_$pf.vasp --efermi $(cat w_$pf.ef) --kmesh 8 6 8 --elements Fe --prefix_up w_${pf}_up --prefix_down w_${pf}_dn --emin -9.5 --emax 0 --output_path TB2J_$pf --np 56 > tb2j_$pf.log 2>&1
echo "TB2J bitti (kod $?) $(( $(date +%s) - t0 )) s"
