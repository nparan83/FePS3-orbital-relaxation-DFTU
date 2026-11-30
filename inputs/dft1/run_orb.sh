#!/bin/bash
#SBATCH -J feps3_orb
#SBATCH -p orfoz
#SBATCH -A nparan
#SBATCH -N 1
#SBATCH -n 56
#SBATCH --mem-per-cpu=2000
#SBATCH --time=0-02:30:00
#SBATCH --output=orb_%j.out

export OMP_NUM_THREADS=1
ulimit -s unlimited
module purge
module load comp/oneapi/2023
module load lib/hdf5/1.14.3-oneapi-2023.0
module load apps/espresso/7.2-oneapi-2023.0
cd $SLURM_SUBMIT_DIR/orb_U3.0
echo "Basladi: $(date)"
for f in zz_m3 zz_m4 zz_m5; do
  t0=$(date +%s)
  mpirun pw.x -npool 4 -in $f.in > $f.out 2>&1
  if [ $(grep -c 'JOB DONE' $f.out) -eq 1 ]; then echo "$f tamam $(( $(date +%s) - t0 )) s"; else echo "### $f COKTU"; fi
done
echo "Bitti: $(date)"
