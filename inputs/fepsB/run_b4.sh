#!/bin/bash
export OMP_NUM_THREADS=1
ulimit -s unlimited
module purge
module load comp/oneapi/2023
module load lib/hdf5/1.14.3-oneapi-2023.0
module load apps/espresso/7.2-oneapi-2023.0
m=$1; d=$2; pf=$3
cd $SLURM_SUBMIT_DIR || exit 1
t0=$(date +%s); echo "Basladi: $(date) $(hostname) $m $d/$pf"
if [ "$m" = q ]; then
  mkdir -p $d && cp p3/$pf.in $d/ || exit 1
  (cd $d && mpirun pw.x -npool 8 -in $pf.in > $pf.out 2>&1)
  grep -q 'convergence has been achieved' $d/$pf.out || { echo "$pf SCF YAKINSAMADI"; exit 1; }
  python3 gen_b2.py fx $d $pf || exit 1
  sed -i 's/nq1 = 1/nq1 = 2/; s/nq3 = 1/nq3 = 2/' $d/${pf}_fx.hp.in
  (cd $d && mpirun pw.x -npool 8 -in ${pf}_fx.in > ${pf}_fx.out 2>&1 && mpirun hp.x -npool 8 -in ${pf}_fx.hp.in > ${pf}_fx.hp.out 2>&1)
  echo "bitti $(( $(date +%s) - t0 )) s"; exit 0
fi
python3 gen_b4.py w $d $pf || exit 1
cd $d || exit 1
for s in up dn; do
  sd=w_${pf}_$s
  wannier90.x -pp $sd || { echo "W90 pp $s COKTU"; exit 1; }
  mpirun pw2wannier90.x -in $sd.p2w.in > $sd.p2w.out 2>&1 || { echo "P2W $s COKTU"; exit 1; }
  wannier90.x $sd || { echo "W90 $s COKTU"; exit 1; }
  echo "wannier $s bitti $(( $(date +%s) - t0 )) s"
done
$HOME/env_tb2j/bin/wann2J.py --posfile w_$pf.vasp --efermi $(cat w_$pf.ef) --kmesh 8 6 8 --elements Fe --prefix_up w_${pf}_up --prefix_down w_${pf}_dn --emin $(cat w_$pf.emin) --emax 0 --output_path TB2J_$pf --np 56 > tb2j_$pf.log 2>&1
echo "TB2J bitti (kod $?) $(( $(date +%s) - t0 )) s"
