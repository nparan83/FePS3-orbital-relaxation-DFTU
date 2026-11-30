#!/bin/bash
export OMP_NUM_THREADS=1
ulimit -s unlimited
module purge
module load comp/oneapi/2023
module load lib/hdf5/1.14.3-oneapi-2023.0
module load apps/espresso/7.2-oneapi-2023.0
U=$1; c=$2; ref=$3; d=sc_U$U
cd $SLURM_SUBMIT_DIR/$d || exit 1
echo "Basladi: $(date) $(hostname) $d/$c"
t0=$(date +%s)
mpirun pw.x -npool 4 -in ${c}_s1.in > ${c}_s1.out 2>&1
echo "asama1 bitti $(( $(date +%s) - t0 )) s"
(cd $SLURM_SUBMIT_DIR && python3 gen_sc.py pick $U 70 3 4 6 $c $ref) || { echo "PICK COKTU"; exit 1; }
[ -f $c.in ] || { echo "PICK girdi yazmadi"; exit 1; }
mpirun pw.x -npool 4 -in $c.in > $c.out 2>&1
if [ $(grep -c 'JOB DONE' $c.out) -eq 1 ]; then echo "$c tamam $(( $(date +%s) - t0 )) s"; else echo "$c COKTU"; fi
