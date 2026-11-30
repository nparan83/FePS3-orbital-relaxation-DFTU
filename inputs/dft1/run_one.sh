#!/bin/bash
# run_one.sh - tek SCF, kisa is (backfill icin). Kullanim: sbatch -J <ad> run_one.sh <klasor> <girdi_adi_uzantisiz>
#SBATCH -p orfoz
#SBATCH -A nparan
#SBATCH -N 1
#SBATCH -n 56
#SBATCH --mem-per-cpu=2000
#SBATCH --time=0-00:50:00
#SBATCH --output=one_%x_%j.out

export OMP_NUM_THREADS=1
ulimit -s unlimited
module purge
module load comp/oneapi/2023
module load lib/hdf5/1.14.3-oneapi-2023.0
module load apps/espresso/7.2-oneapi-2023.0
d=$1; f=$2
cd $SLURM_SUBMIT_DIR/$d || { echo "### klasor yok: $d"; exit 1; }
[ -f $f.in ] || { echo "### girdi yok: $d/$f.in"; exit 1; }
echo "Basladi: $(date) $(hostname) $d/$f"
t0=$(date +%s)
mpirun pw.x -npool 4 -in $f.in > $f.out 2>&1
if [ $(grep -c 'JOB DONE' $f.out) -eq 1 ]; then echo "$f tamam $(( $(date +%s) - t0 )) s"; else echo "### $f COKTU"; fi
