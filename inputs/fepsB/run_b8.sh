#!/bin/bash
export OMP_NUM_THREADS=1
ulimit -s unlimited
module purge
module load apps/espresso/7.5-epw-5.9-oneapi-2024
g=$1
cd $SLURM_SUBMIT_DIR || exit 1
t0=$(date +%s); echo "Basladi: $(date) $(hostname) P8 grup $g $(which pw.x)"
L=$(python3 gen_b8.py $g | tail -1) || exit 1
for pf in $L; do
  (cd p8 && mpirun pw.x -npool 8 -in $pf.in > $pf.out 2>&1)
  if grep -q 'convergence has been achieved' p8/$pf.out; then echo "$pf tamam $(( $(date +%s) - t0 )) s"; else echo "$pf YAKINSAMADI"; grep -m3 -iE "error|not implemented|not allowed" p8/$pf.out; fi
done
echo "bitti $(( $(date +%s) - t0 )) s"
