u=$1; p=$2
case $p in
  orfoz|hamsi) opt="-p $p -n 56 --mem-per-cpu=2000 --time=01:15:00";;
  barbun) opt="-p barbun -n 40 --mem-per-cpu=2000 --time=01:15:00";;
  *) echo "kuyruk: orfoz | hamsi | barbun"; exit 1;;
esac
case $u in
  gap) names="fe_gap_U2.25";;
  j3.00|j3.50) U=${u#j}
    if squeue -u nparan -h -t R -o "%j" | grep -q "^fe_j${U}_"; then echo "set $u kismen basladi -> TASINMADI (tek mimari kurali)"; exit 1; fi
    names=$(for c in FM zigzag neel stripy f3u1d; do echo fe_j${U}_$c; done);;
  *) echo "birim: gap | j3.00 | j3.50"; exit 1;;
esac
squeue -u nparan -h -t PD -o "%i %j" > pd_$u.txt
for nm in $names; do
  id=$(awk -v n=$nm '$2==n{print $1}' pd_$u.txt)
  if [ -z "$id" ]; then echo "$nm beklemede degil -> atlandi"; continue; fi
  case $nm in
    fe_gap_U*) d=orbgap_m4; f=zz_U${nm#fe_gap_U};;
    fe_j*) t=${nm#fe_j}; d=jmapo_U${t%%_*}_m4; f=${t#*_};;
  esac
  [ -f $d/$f.in ] || { echo "girdi yok: $d/$f.in -> atlandi"; continue; }
  scancel $id && sbatch $opt -J $nm run_one.sh $d $f
done
