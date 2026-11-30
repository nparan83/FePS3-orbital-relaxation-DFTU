#!/bin/bash
#SBATCH -J feps3_ugap
#SBATCH -p hamsi
#SBATCH -A nparan
#SBATCH -N 1
#SBATCH -n 56
#SBATCH --time=0-03:00:00
#SBATCH --output=ugap_%j.out

export OMP_NUM_THREADS=1
ulimit -s unlimited
module purge
module load comp/oneapi/2023
module load lib/hdf5/1.14.3-oneapi-2023.0
module load apps/espresso/7.2-oneapi-2023.0
cd $SLURM_SUBMIT_DIR/ugap
echo "Basladi: $(date)"
for f in zz_U2.0 zz_U4.0 zz_U6.0; do
  t0=$(date +%s)
  mpirun pw.x -npool 4 -in $f.in > $f.out 2>&1
  if [ $(grep -c 'JOB DONE' $f.out) -eq 1 ]; then echo "$f tamam $(( $(date +%s) - t0 )) s"; else echo "### $f COKTU"; fi
done
echo "Bitti: $(date)"
