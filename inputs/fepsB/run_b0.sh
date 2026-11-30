#!/bin/bash
export OMP_NUM_THREADS=1
ulimit -s unlimited
module purge
module load comp/oneapi/2023
module load lib/hdf5/1.14.3-oneapi-2023.0
module load apps/espresso/7.2-oneapi-2023.0
f=$1
cd $SLURM_SUBMIT_DIR/p0 || exit 1
[ -f $f.in ] || { echo "girdi yok: p0/$f.in"; exit 1; }
echo "Basladi: $(date) $(hostname) $f"
t0=$(date +%s)
mpirun pw.x -npool 8 -in $f.in > $f.out 2>&1
grep -q 'JOB DONE' $f.out && echo "pw tamam $(( $(date +%s) - t0 )) s" || { echo "PW COKTU"; exit 1; }
[ -f $f.hp.in ] || exit 0
mpirun hp.x -npool 8 -in $f.hp.in > $f.hp.out 2>&1
grep -q 'JOB DONE' $f.hp.out && echo "hp tamam $(( $(date +%s) - t0 )) s" || echo "HP COKTU"
