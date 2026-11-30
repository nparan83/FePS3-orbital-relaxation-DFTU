#!/bin/bash
#SBATCH -J feps3_conv
#SBATCH -p hamsi
#SBATCH -A nparan
#SBATCH -N 1
#SBATCH -n 56
#SBATCH --time=0-12:00:00
#SBATCH --output=conv_%j.out

export OMP_NUM_THREADS=1
ulimit -s unlimited
module purge
module load comp/oneapi/2023
module load lib/hdf5/1.14.3-oneapi-2023.0
module load apps/espresso/7.2-oneapi-2023.0
cd $SLURM_SUBMIT_DIR/conv
echo "Basladi: $(date)"
for f in ec50_zigzag ec50_FM ec60_zigzag ec60_FM ec70_zigzag ec70_FM ec80_zigzag ec80_FM ec90_zigzag ec90_FM k424_zigzag k424_FM k646_zigzag k646_FM k848_zigzag k848_FM; do
  t0=$(date +%s)
  mpirun pw.x -npool 4 -in $f.in > $f.out 2>&1
  if [ $(grep -c 'JOB DONE' $f.out) -eq 1 ]; then echo "$f tamam $(( $(date +%s) - t0 )) s"; else echo "### $f COKTU"; fi
done
echo "Bitti: $(date)"
