#!/bin/bash
export OMP_NUM_THREADS=1
ulimit -s unlimited
module purge
module load comp/oneapi/2023
module load lib/hdf5/1.14.3-oneapi-2023.0
module load apps/espresso/7.2-oneapi-2023.0
cd $SLURM_SUBMIT_DIR || exit 1
t0=$(date +%s); LIM=10800; echo "Basladi: $(date) $(hostname) P11c"
python3 gen_b11c.py cc nc > /dev/null || exit 1
for pf in g_cc g_nc; do
  (cd p11c && mpirun pw.x -npool 4 -in $pf.in > $pf.out 2>&1)
  if grep -q 'convergence has been achieved' p11c/$pf.out; then echo "$pf tamam $(( $(date +%s) - t0 )) s"; else echo "$pf YAKINSAMADI"; fi
done
for s in so sn; do
  MAXSEC=$(( LIM - $(date +%s) + t0 - 1200 )) python3 gen_b11c.py $s > /dev/null || exit 1
  cd p11c; mpirun pw.x -npool 4 -in g_$s.in > g_$s.out 2>&1 &
  P=$!; bad=0
  while kill -0 $P 2>/dev/null; do
    sleep 30; n=$(grep -s -c 'scf accuracy' g_$s.out)
    if [ "${n:-0}" -ge 3 ]; then
      a=$(grep -m1 'scf accuracy' g_$s.out | awk '{print $5}')
      if awk -v a=$a 'BEGIN{exit !(a > 1000)}'; then echo "g_$s BOZUK (1. iterasyon acc $a Ry), durduruldu"; kill $P; bad=1; fi
      break
    fi
  done
  wait $P; grep -q 'Error in routine' g_$s.out && { echo "g_$s HATA: $(grep -m1 'Error in routine' g_$s.out)"; bad=1; }
  if grep -q 'convergence has been achieved' g_$s.out; then
    echo "g_$s tamam $(( $(date +%s) - t0 )) s"
    printf "&projwfc\n  prefix = 'g_%s'\n  outdir = './out_g_%s'\n  filpdos = 'pj_g_%s'\n  degauss = 0.002\n  DeltaE = 0.01\n/\n" $s $s $s > pj_g_$s.in
    mpirun projwfc.x -in pj_g_$s.in > pj_g_$s.out 2>&1
    grep -q 'JOB DONE' pj_g_$s.out && python3 ../lz_b11c.py g_$s.out pj_g_$s > lz_g_$s.txt && cat lz_g_$s.txt
  elif [ $bad = 0 ]; then echo "g_$s YAKINSAMADI (max_seconds: restart out_g_$s icinde)"; fi
  cd ..; [ $bad = 1 ] || break
done
echo "bitti $(( $(date +%s) - t0 )) s"
