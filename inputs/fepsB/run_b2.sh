#!/bin/bash
export OMP_NUM_THREADS=1
ulimit -s unlimited
module purge
module load comp/oneapi/2023
module load lib/hdf5/1.14.3-oneapi-2023.0
module load apps/espresso/7.2-oneapi-2023.0
d=$1; m=$2; pf=$3
cd $SLURM_SUBMIT_DIR || exit 1
t0=$(date +%s); echo "Basladi: $(date) $(hostname) $m $d/$pf"
if [ "$m" = u ]; then
  (cd $d && mpirun pw.x -npool 8 -in $pf.in > $pf.out 2>&1)
  grep -q 'convergence has been achieved' $d/$pf.out || { echo "$pf SCF YAKINSAMADI"; exit 1; }
  python3 gen_b2.py fx $d $pf || exit 1
  (cd $d && mpirun pw.x -npool 8 -in ${pf}_fx.in > ${pf}_fx.out 2>&1 && mpirun hp.x -npool 8 -in ${pf}_fx.hp.in > ${pf}_fx.hp.out 2>&1)
else
  python3 gen_b2.py nscf $d $pf || exit 1
  (cd $d && mpirun pw.x -npool 8 -in ${pf}_nscf.in > ${pf}_nscf.out 2>&1 && mpirun projwfc.x -npool 8 -in $pf.proj.in > $pf.proj.out 2>&1)
fi
echo "bitti $(( $(date +%s) - t0 )) s"
