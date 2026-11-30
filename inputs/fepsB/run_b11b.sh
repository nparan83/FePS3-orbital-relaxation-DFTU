#!/bin/bash
export OMP_NUM_THREADS=1
ulimit -s unlimited
module purge
module load apps/espresso/7.5-epw-5.9-oneapi-2024
S=$1; NP=4; [ "$S" = col ] && NP=8
cd $SLURM_SUBMIT_DIR || exit 1
t0=$(date +%s); echo "Basladi: $(date) $(hostname) P11b $S"
L=$(python3 gen_b11b.py $S | tail -1) || exit 1
for q in $L; do
  d=${q%%/*}; pf=${q#*/}
  (cd $d && mpirun pw.x -npool $NP -in $pf.in > $pf.out 2>&1)
  if grep -q 'convergence has been achieved' $d/$pf.out; then echo "$q tamam $(( $(date +%s) - t0 )) s"; else echo "$q YAKINSAMADI"; fi
done
echo "bitti $(( $(date +%s) - t0 )) s"
