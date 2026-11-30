#!/bin/bash
export OMP_NUM_THREADS=1
ulimit -s unlimited
module purge
module load comp/oneapi/2023
module load lib/hdf5/1.14.3-oneapi-2023.0
module load apps/espresso/7.2-oneapi-2023.0
d=$1; shift
cd $SLURM_SUBMIT_DIR/$d || exit 1
t0=$(date +%s)
for f in "$@"; do
  echo "Basladi: $(date) $(hostname) $d/$f"
  mpirun pw.x -npool 8 -in $f.in > $f.out 2>&1
  grep -q 'JOB DONE' $f.out || { echo "PW $f COKTU"; exit 1; }
  grep -q 'convergence has been achieved' $f.out && echo "$f yakinsadi $(( $(date +%s) - t0 )) s" || echo "$f YAKINSAMADI $(( $(date +%s) - t0 )) s"
  [ -f $f.hp.in ] || continue
  mpirun hp.x -npool 8 -in $f.hp.in > $f.hp.out 2>&1
  echo "hp $f bitti $(( $(date +%s) - t0 )) s"
done
