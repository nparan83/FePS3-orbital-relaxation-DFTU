#!/bin/bash
export OMP_NUM_THREADS=1
ulimit -s unlimited
module purge
module load apps/espresso/7.5-epw-5.9-oneapi-2024
cd $SLURM_SUBMIT_DIR || exit 1
t0=$(date +%s); echo "Basladi: $(date) $(hostname) P8d"
L=$(python3 gen_b8d.py d5 d4 d1 d2 d3 | tail -1) || exit 1
for pf in $L; do
  (cd p8d && mpirun pw.x -npool 4 -in $pf.in > $pf.out 2>&1)
  echo "$pf bitti $(( $(date +%s) - t0 )) s"
done
