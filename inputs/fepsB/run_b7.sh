#!/bin/bash
export OMP_NUM_THREADS=1
ulimit -s unlimited
module purge
module load comp/oneapi/2023
module load lib/hdf5/1.14.3-oneapi-2023.0
module load apps/espresso/7.2-oneapi-2023.0
g=$1
cd $SLURM_SUBMIT_DIR || exit 1
t0=$(date +%s); echo "Basladi: $(date) $(hostname) P7 grup $g"
L=$(python3 gen_b7.py $g | tail -1) || exit 1
for q in $L; do
  d=${q%%/*}; pf=${q#*/}
  (cd $d && mpirun pw.x -npool 8 -in $pf.in > $pf.out 2>&1)
  if grep -q 'convergence has been achieved' $d/$pf.out; then echo "$q tamam $(( $(date +%s) - t0 )) s"; else echo "$q YAKINSAMADI"; fi
done
echo "bitti $(( $(date +%s) - t0 )) s"
